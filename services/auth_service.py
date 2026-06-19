# services/auth_service.py
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db_connection

def register_user(email, password):
    if not email or not password:
        return {"error": "Email ve şifre zorunludur"}, 400
    if len(password) < 6:
        return {"error": "Şifre en az 6 karakter olmalıdır"}, 400

    conn = get_db_connection()
    cursor = conn.cursor()
    
    hashed_password = generate_password_hash(password)
    
    try:
        cursor.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email, hashed_password)
        )
        conn.commit()
        user_id = cursor.lastrowid
        return {"message": "Kullanıcı başarıyla oluşturuldu", "user": {"id": user_id, "email": email}}, 201
    except sqlite3.IntegrityError:
        return {"error": "Bu email adresi zaten kullanımda"}, 409
    finally:
        conn.close()

def login_user(email, password):
    if not email or not password:
        return {"error": "Email ve şifre zorunludur"}, 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user['password_hash'], password):
        return {"message": "Giriş başarılı", "user_id": user['id']}, 200
    
    return {"error": "Hatalı email veya şifre"}, 401