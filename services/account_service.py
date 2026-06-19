# services/account_service.py
from db import get_db_connection

CURRENCY_WHITELIST = ["TRY", "USD", "EUR"]

def create_account(user_id, name, currency, initial_balance):
    if currency not in CURRENCY_WHITELIST:
        return {"error": f"Geçersiz para birimi. Desteklenenler: {CURRENCY_WHITELIST}"}, 400
    
    try:
        initial_balance = float(initial_balance)
        if initial_balance < 0:
            return {"error": "Başlangıç bakiyesi negatif olamaz"}, 400
    except (ValueError, TypeError):
        return {"error": "Geçersiz bakiye formatı"}, 400

    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Hesap oluştur ve ilk transaction'ı (Eğer bakiye > 0 ise) ekle
    with conn:
        cursor.execute(
            "INSERT INTO accounts (user_id, name, currency, balance) VALUES (?, ?, ?, ?)",
            (user_id, name, currency, initial_balance)
        )
        account_id = cursor.lastrowid
        
        if initial_balance > 0:
            cursor.execute(
                "INSERT INTO transactions (account_id, type, amount) VALUES (?, 'deposit', ?)",
                (account_id, initial_balance)
            )
            
    conn.close()
    return {"message": "Hesap başarıyla oluşturuldu", "account_id": account_id}, 201

def list_accounts(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, currency, balance, created_at FROM accounts WHERE user_id = ?", (user_id,))
    accounts = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return accounts, 200

def get_account_detail(user_id, account_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE id = ?", (account_id,))
    account = cursor.fetchone()
    conn.close()

    if not account:
        return {"error": "Hesap bulunamadı"}, 404
    
    # Güvenlik Kontrolü: Hesap bu kullanıcıya mı ait?
    if account['user_id'] != user_id:
        return {"error": "Bu hesaba erişim yetkiniz yok"}, 403

    return dict(account), 200