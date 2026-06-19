from flask import Flask, request, jsonify, render_template, session
import os
from functools import wraps
from db import init_db
from services.auth_service import register_user, login_user
from services.account_service import create_account, list_accounts, get_account_detail
from services.transfer_service import make_transfer, get_transactions

app = Flask(__name__)
app.secret_key = "senior_developer_secret_key_123"

# bank.db mevcut değilse otomatik initialize et
if not os.path.exists("bank.db"):
    init_db()

# Yetki Kontrol Decorator'ı
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"error": "Yetkisiz erişim. Lütfen giriş yapın."}), 401
        return f(*args, **kwargs)
    return decorated_function

# --- TEMPLATE ROUTE ---
@app.route('/')
def index_page():
    return render_template('index.html')

# --- AUTH ENDPOINTS ---
@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json() or request.form
    email = data.get('email')
    password = data.get('password')
    res, status = register_user(email, password)
    return jsonify(res), status

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json() or request.form
    email = data.get('email')
    password = data.get('password')
    res, status = login_user(email, password)
    
    if status == 200:
        session['user_id'] = res['user_id']
    return jsonify(res), status

@app.route('/api/auth/logout', methods=['POST', 'GET'])
def api_logout():
    session.pop('user_id', None)
    return jsonify({"message": "Çıkış yapıldı"}), 200

# --- ACCOUNTS ENDPOINTS ---
@app.route('/api/accounts', methods=['GET', 'POST'])
@login_required
def api_accounts():
    user_id = session['user_id']
    if request.method == 'POST':
        data = request.get_json() or request.form
        name = data.get('name')
        currency = data.get('currency')
        initial_balance = data.get('initial_balance', 0)
        res, status = create_account(user_id, name, currency, initial_balance)
        return jsonify(res), status
    else:
        res, status = list_accounts(user_id)
        return jsonify(res), status

@app.route('/api/accounts/<int:account_id>', methods=['GET'])
@login_required
def api_account_detail(account_id):
    user_id = session['user_id']
    res, status = get_account_detail(user_id, account_id)
    return jsonify(res), status

# --- TRANSFERS ENDPOINT ---
@app.route('/api/transfers', methods=['POST'])
@login_required
def api_transfer():
    user_id = session['user_id']
    data = request.get_json() or request.form
    from_acc = data.get('from_account')
    to_acc = data.get('to_account')
    amount = data.get('amount')
    
    res, status = make_transfer(user_id, from_acc, to_acc, amount)
    return jsonify(res), status

# --- TRANSACTIONS ENDPOINT ---
@app.route('/api/accounts/<int:account_id>/transactions', methods=['GET'])
@login_required
def api_transactions(account_id):
    user_id = session['user_id']
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    res, status = get_transactions(user_id, account_id, start_date, end_date)
    return jsonify(res), status

if __name__ == '__main__':
    app.run(debug=True, port=5000)