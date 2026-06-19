# services/transfer_service.py
from db import get_db_connection

def make_transfer(user_id, from_account_id, to_account_id, amount):
    try:
        amount = float(amount)
        if amount <= 0:
            return {"error": "Transfer tutarı 0'dan büyük olmalıdır"}, 400
        # Bankacılık kuralları gereği miktarı 2 ondalık basamağa yuvarlıyoruz (Float bug önlemi)
        amount = round(amount, 2)
    except (ValueError, TypeError):
        return {"error": "Geçersiz tutar"}, 400

    if int(from_account_id) == int(to_account_id):
        return {"error": "Aynı hesaba transfer yapılamaz"}, 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # --- ATOMİK İŞLEM BAŞLANGICI ---
        with conn:
            # 1. Gönderen hesap kontrolü ve bakiye okuma
            cursor.execute("SELECT * FROM accounts WHERE id = ?", (from_account_id,))
            from_acc = cursor.fetchone()
            if not from_acc or from_acc['user_id'] != user_id:
                return {"error": "Gönderen hesap bulunamadı veya yetkiniz yok"}, 400

            # 2. Bakiye kontrolü
            if from_acc['balance'] < amount:
                return {"error": "Yetersiz bakiye"}, 400

            # 3. Alıcı hesap kontrolü
            cursor.execute("SELECT * FROM accounts WHERE id = ?", (to_account_id,))
            to_acc = cursor.fetchone()
            if not to_acc:
                return {"error": "Alıcı hesap bulunamadı"}, 400

            # 4. Döviz kontrolü
            if from_acc['currency'] != to_acc['currency']:
                return {"error": "Farklı para birimleri arasında transfer desteklenmiyor"}, 400

            # Bakiyeleri güncelle
            new_from_balance = round(from_acc['balance'] - amount, 2)
            
            cursor.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_from_balance, from_account_id))
            cursor.execute("UPDATE accounts SET balance = round(balance + ?, 2) WHERE id = ?", (amount, to_account_id))
            
            # Çift Kayıt Yaklaşımı (Double-entry)
            cursor.execute(
                "INSERT INTO transactions (account_id, type, amount, counterparty_account_id) VALUES (?, 'transfer_out', ?, ?)",
                (from_account_id, amount, to_account_id)
            )
            cursor.execute(
                "INSERT INTO transactions (account_id, type, amount, counterparty_account_id) VALUES (?, 'transfer_in', ?, ?)",
                (to_account_id, amount, from_account_id)
            )
            
            # Güncel bakiyeyi direkt DB'den okuyup dönüyoruz
            cursor.execute("SELECT balance FROM accounts WHERE id = ?", (from_account_id,))
            updated_from_acc = cursor.fetchone()
            actual_balance = updated_from_acc['balance'] if updated_from_acc else new_from_balance

        # --- ATOMİK İŞLEM BİTİŞİ ---
        return {
            "message": "Transfer başarıyla tamamlandı", 
            "from_account_id": from_account_id, 
            "new_balance": actual_balance
        }, 201

    except Exception as e:
        return {"error": "Sistemsel bir hata oluştu, işlem gerçekleştirilemedi."}, 500
    finally:
        conn.close()

def get_transactions(user_id, account_id, start_date=None, end_date=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT user_id FROM accounts WHERE id = ?", (account_id,))
    acc = cursor.fetchone()
    if not acc or acc['user_id'] != user_id:
        conn.close()
        return {"error": "Hesap bulunamadı veya yetkiniz yok"}, 403

    query = "SELECT id, type, amount, counterparty_account_id, created_at FROM transactions WHERE account_id = ?"
    params = [account_id]

    if start_date:
        query += " AND date(created_at) >= date(?)"
        params.append(start_date)
    if end_date:
        query += " AND date(created_at) <= date(?)"
        params.append(end_date)

    query += " ORDER BY created_at DESC"
    
    cursor.execute(query, params)
    txs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return txs, 200