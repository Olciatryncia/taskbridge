from flask import Flask, render_template, jsonify, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv
import os
import logging
from datetime import datetime

from modules.sync_engine import SyncEngine

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')

# ─── IP WHITELIST ─────────────────────────────────────────────────────────────
ALLOWED_IPS = [
    '127.0.0.1',       # localhost (testowanie lokalne)
    '::1',             # localhost IPv6
    '192.168.1.',      # sieć LAN firmy
    '10.0.0.',
    '10.10.',         # sieć VPN
]

@app.before_request
def check_ip():
    """Sprawdza czy IP klienta jest na liście dozwolonych"""
    client_ip = request.remote_addr
    allowed = any(client_ip.startswith(ip) for ip in ALLOWED_IPS)
    if not allowed:
        logger.warning(f"Zablokowano dostęp z IP: {client_ip}")
        return jsonify({'error': 'Dostęp zabroniony - niedozwolony adres IP'}), 403

# ─── FLASK-LOGIN ──────────────────────────────────────────────────────────────
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Zaloguj się aby uzyskać dostęp.'

# Użytkownicy (w produkcji byłaby baza danych)
USERS = {
    'admin': {'password': 'admin123', 'role': 'admin'},
    'produkcja': {'password': 'produkcja123', 'role': 'user'},
    'finanse': {'password': 'finanse123', 'role': 'user'},
}

class User(UserMixin):
    def __init__(self, username, role):
        self.id = username
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    if user_id in USERS:
        return User(user_id, USERS[user_id]['role'])
    return None

# ─── KONFIGURACJA ─────────────────────────────────────────────────────────────
JIRA_PROJECT_KEY = "KAN"
TRELLO_BOARD_ID = "6a22d968eb217a66973b91db"
sync_history = []

# ─── TRASY ────────────────────────────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Strona logowania"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username in USERS and USERS[username]['password'] == password:
            user = User(username, USERS[username]['role'])
            login_user(user)
            logger.info(f"Zalogowano użytkownika: {username}")
            return redirect(url_for('index'))
        flash('Nieprawidłowy login lub hasło')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Wylogowanie"""
    logger.info(f"Wylogowano użytkownika: {current_user.id}")
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    """Strona główna - Dashboard"""
    return render_template('index.html', history=sync_history[-5:], user=current_user)

@app.route('/sync/jira-to-trello', methods=['POST'])
@login_required
def sync_jira_to_trello():
    """Synchronizacja Jira -> Trello"""
    try:
        engine = SyncEngine(
            jira_project_key=JIRA_PROJECT_KEY,
            trello_board_name=TRELLO_BOARD_ID
        )
        engine.sync_jira_to_trello()
        sync_history.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'direction': 'Jira → Trello',
            'status': 'OK',
            'user': current_user.id
        })
        return jsonify({'status': 'ok', 'message': 'Synchronizacja Jira → Trello zakończona'})
    except Exception as e:
        logger.error(f"Błąd synchronizacji: {e}")
        sync_history.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'direction': 'Jira → Trello',
            'status': 'ERROR',
            'user': current_user.id
        })
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/sync/trello-to-jira', methods=['POST'])
@login_required
def sync_trello_to_jira():
    """Synchronizacja Trello -> Jira"""
    try:
        engine = SyncEngine(
            jira_project_key=JIRA_PROJECT_KEY,
            trello_board_name=TRELLO_BOARD_ID
        )
        engine.sync_trello_to_jira()
        sync_history.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'direction': 'Trello → Jira',
            'status': 'OK',
            'user': current_user.id
        })
        return jsonify({'status': 'ok', 'message': 'Synchronizacja Trello → Jira zakończona'})
    except Exception as e:
        logger.error(f"Błąd synchronizacji: {e}")
        sync_history.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'direction': 'Trello → Jira',
            'status': 'ERROR',
            'user': current_user.id
        })
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/status')
def status():
    """Sprawdzenie statusu aplikacji"""
    return jsonify({'status': 'ok', 'message': 'Aplikacja działa prawidłowo!'})

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5001, ssl_context='adhoc')
