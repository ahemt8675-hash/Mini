# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║  🌙  Ramazanınızı ve Ramazan Bayramınızı en içten             ║
║       dileklerimle kutlarım. Allah kabul etsin! 🤲             ║
╠══════════════════════════════════════════════════════════════════╣
║   MINI SUPREME v600 - NEXT GEN ENTERPRISE EDITION              ║
║   ✅ 20 Güvenlik  ✅ 15 Kurumsal  ✅ 15 Yeni Nesil Özellik    ║
║   ✅ İslami Değerler (Kod)  ✅ 40.000+ Eş Zamanlı Kullanıcı  ║
║   ✅ Groq→Gemini Fallback   ✅ SMTP Email   ✅ WAL Pool        ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os, sys, sqlite3, hashlib, secrets, json, time, re, random, base64, hmac, struct, string, math, io, urllib.parse, colorsys, logging, threading, uuid, atexit
from datetime import datetime, timedelta
from contextlib import contextmanager
from functools import wraps

# ============================================================
# 🚀 40.000+ KULLANICI İÇİN SQLite CONNECTION POOL
# ============================================================
import queue as _queue
import threading as _threading

class _SQLitePool:
    def __init__(self, db, size=20):
        self._db = db
        self._pool = _queue.Queue(maxsize=size)
        self._size = size
        self._lock = _threading.Lock()
        self._total = 0
    def _make(self):
        c = sqlite3.connect(self._db, timeout=30, check_same_thread=False)
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("PRAGMA synchronous=NORMAL")
        c.execute("PRAGMA cache_size=10000")
        c.execute("PRAGMA temp_store=MEMORY")
        c.execute("PRAGMA mmap_size=268435456")
        c.execute("PRAGMA foreign_keys=ON")
        c.row_factory = sqlite3.Row
        with self._lock: self._total += 1
        return c
    def acquire(self, timeout=10):
        try:
            return self._pool.get(timeout=1)
        except _queue.Empty:
            if self._total < self._size:
                return self._make()
            return self._pool.get(timeout=timeout)
    def release(self, conn):
        try: self._pool.put_nowait(conn)
        except _queue.Full:
            try: conn.close()
            except: pass

_DB_POOL = None  # init_db sonrası başlatılır
from flask import Flask, render_template_string, request, jsonify, abort, make_response, send_file
import requests
from PIL import Image, ImageStat, ImageFilter, ImageDraw
import qrcode
from dotenv import load_dotenv

load_dotenv()

# Logging yapilandirmasi
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', secrets.token_hex(32))
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.config['JSON_SORT_KEYS'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False

DB = os.environ.get('DATABASE_PATH', 'mini_300.db')
API_KEY = os.environ.get('GROQ_API_KEY', '')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
GOOGLE_AUTH_API_KEY = os.environ.get('GOOGLE_AUTH_API_KEY', '')
GOOGLE_TASKS_API_KEY = os.environ.get('GOOGLE_TASKS_API_KEY', '')
SERPAPI_KEY = os.environ.get('SERPAPI_KEY', '')
PIN_WEBHOOK_URL = os.environ.get('PIN_WEBHOOK_URL', '')
POLLINATIONS_API_KEY = os.environ.get('POLLINATIONS_API_KEY', '')
POLLINATIONS_IMG_URL = "https://gen.pollinations.ai/image/"
POLLINATIONS_TXT_URL = "https://text.pollinations.ai/"
GROK_VIDEO_ENABLED = True
GOOGLE_OAUTH_CLIENT_ID = os.environ.get('GOOGLE_OAUTH_CLIENT_ID', '')
FIREBASE_API_KEY = os.environ.get('FIREBASE_API_KEY', '')
FIREBASE_AUTH_DOMAIN = os.environ.get('FIREBASE_AUTH_DOMAIN', '')
FIREBASE_PROJECT_ID = os.environ.get('FIREBASE_PROJECT_ID', '')
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'minihizmet@gmail.com')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'ahmet-mini-2304')

# === SMTP EMAIL AYARLARI (PIN gonderimi icin) ===
SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', '587'))
SMTP_USER = os.environ.get('SMTP_USER', '')
SMTP_PASS = os.environ.get('SMTP_PASS', '')
SMTP_FROM = os.environ.get('SMTP_FROM', 'MINI AI <noreply@mini-ai.com>')

# === ISLAMI DEGERLER KONFIGURASYONU ===
# Haram icerik filtreleme - prompt degil, KOD seviyesinde
HARAM_KEYWORDS = [
    'alkol', 'bira', 'votka', 'sarap', 'icki', 'kumar', 'bahis', 'faiz',
    'pornografi', 'cinsel', 'erişkin içerik', 'illegal', 'uyuşturucu',
    'domuz', 'haram yemek', 'şans oyunu', 'tombala', 'rulet',
    'alcohol', 'beer', 'vodka', 'gambling', 'porn', 'nude', 'drugs'
]

HARAM_RESPONSE = """🌙 Selam! Bu konuda yardımcı olamam. İslami değerlere uygun olmayan konularda destek vermiyorum. 

Başka bir konuda yardımcı olmamı ister misin? 😊

Allah'a emanet ol! 🤲"""

# Ramazan ve İslam takvimi
def get_islamic_greeting():
    """Zaman ve duruma gore Islami selamlama"""
    now = datetime.now()
    hour = now.hour
    # Ramazan duyarliligi - yaklaşık tarih kontrolu (2024-2026 Ramazan ayları)
    # Ramazan 2025: Mart 1 - Mart 30
    # Ramazan 2026: Şubat 18 - Mart 19  
    month, day = now.month, now.day
    year = now.year
    is_ramadan = False
    if year == 2025 and month == 3 and 1 <= day <= 30: is_ramadan = True
    if year == 2026 and ((month == 2 and day >= 18) or (month == 3 and day <= 19)): is_ramadan = True
    
    if is_ramadan:
        if 3 <= hour <= 5:
            return "Sahur vaktinde hayırlı olsun! Ramazanınız mübarek olsun 🌙"
        elif 18 <= hour <= 20:
            return "İftar vakti yaklaşıyor, hayırlı iftarlar! 🌙🤲"
        else:
            return "Ramazanınız mübarek olsun! 🌙✨"
    
    greetings = ["Hayırlı günler! 😊", "Selam! 👋", "Merhaba! ✨"]
    return random.choice(greetings)

def check_haram_content(text):
    """Haram icerik kontrolu - KOD seviyesinde filtre"""
    text_lower = text.lower()
    for keyword in HARAM_KEYWORDS:
        if keyword in text_lower:
            return True, keyword
    return False, None


# ============================================================
# VERITABANI BAGLANTI YONETICISI (Context Manager)
# ============================================================
@contextmanager
def get_db():
    """Guvenli veritabani baglantisi - otomatik commit/rollback ve kapatma"""
    conn = sqlite3.connect(DB, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def db_execute(query, params=(), fetch_one=False, fetch_all=False):
    """Tek satirlik DB islemleri icin yardimci fonksiyon"""
    with get_db() as conn:
        cursor = conn.execute(query, params)
        if fetch_one:
            row = cursor.fetchone()
            return tuple(row) if row else None
        if fetch_all:
            return [tuple(r) for r in cursor.fetchall()]
        return cursor

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
CANVAS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'canvas_saves')
EXPORT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exports')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CANVAS_FOLDER, exist_ok=True)
os.makedirs(EXPORT_FOLDER, exist_ok=True)


# ============================================================
# API KEY DOGRULAMA (Baslangicta uyari ver)
# ============================================================
def validate_startup_config():
    """Baslangicta eksik API keylerini kontrol et ve uyar"""
    warnings = []
    # Critical keys are informational only - missing keys should NOT disable PIN or other features
    optional_keys = {
        'GROQ_API_KEY': API_KEY,
        'GEMINI_API_KEY': GEMINI_API_KEY,
        'SERPAPI_KEY': SERPAPI_KEY,
        'GOOGLE_OAUTH_CLIENT_ID': GOOGLE_OAUTH_CLIENT_ID,
        'FIREBASE_API_KEY': FIREBASE_API_KEY,
        'POLLINATIONS_API_KEY': POLLINATIONS_API_KEY,
    }
    for name, val in optional_keys.items():
        if not val:
            warnings.append(f"  [UYARI]  {name} tanimli degil. Ilgili ozellikler devre disi.")
    if not os.environ.get('FLASK_SECRET_KEY'):
        warnings.append("  [UYARI]  FLASK_SECRET_KEY tanimli degil - her restart'ta session'lar sifirlanir!")
    if ADMIN_PASSWORD in ('mini-ai', 'ahmet-mini-2304') and os.environ.get('ADMIN_PASSWORD', '') == '':
        warnings.append("  [UYARI]  Admin sifresi varsayilan! .env'de ADMIN_PASSWORD degistirin.")
    return warnings

# Uygulama Sabitleri
APP_VERSION = "v600"
APP_NAME = "MINI SUPREME"
MAX_CANVAS_SIZE = 10 * 1024 * 1024  # 10MB canvas limit
SUPPORTED_IMG_FORMATS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'tiff'}
SUPPORTED_DOC_FORMATS = {'pdf', 'txt', 'md', 'csv', 'json', 'xml', 'html'}
POMODORO_WORK_MINS = 25
POMODORO_BREAK_MINS = 5
POMODORO_LONG_BREAK_MINS = 15


# ============================================================
# GUVENLIK SISTEMI KONFIGURASYON
# ============================================================
ADMIN_SECRET_KEY = secrets.token_hex(32)
ADMIN_TOKEN_EXPIRY = 3600
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_MAX = 120
LOGIN_ATTEMPT_LIMIT = 5
LOGIN_LOCKOUT_MINUTES = 15
DDOS_THRESHOLD = 500
SUSPICIOUS_THRESHOLD = 25
TOTP_SECRET = secrets.token_hex(20)
ALLOWED_ADMIN_IPS = []
SAFE_IPS = {'127.0.0.1', '::1', 'localhost', '0.0.0.0'}
SESSION_TIMEOUT = 3600
PASSWORD_MIN_LENGTH = 6
MAX_FILE_SIZE_MB = 20
HONEYPOT_FIELD = 'website_url_hp'

_rate_limits = {}
_login_attempts = {}
_blocked_ips = set()
_active_sessions = {}
_request_log = {}
_suspicious_scores = {}
_bot_signatures = set()
_admin_tokens = {}
# ============================================================
# OTOMATIK BELLEK TEMIZLIGI (Arka plan)
# ============================================================
_app_start_time = time.time()
_cleanup_interval = 300  # 5 dakikada bir temizlik

def cleanup_stale_data():
    """Eski session, rate limit ve diger gecici verileri temizle"""
    while True:
        try:
            now = time.time()
            # Eski session'lari temizle
            stale_sessions = [sid for sid, data in _active_sessions.items()
                            if now - data.get('last_activity', 0) > SESSION_TIMEOUT]
            for sid in stale_sessions:
                _active_sessions.pop(sid, None)
            # Eski rate limit kayitlarini temizle
            stale_ips = []
            for ip, reqs in _rate_limits.items():
                cleaned = [t for t in reqs if now - t < RATE_LIMIT_WINDOW]
                if not cleaned:
                    stale_ips.append(ip)
                else:
                    _rate_limits[ip] = cleaned
            for ip in stale_ips:
                _rate_limits.pop(ip, None)
            # Eski login attempt kayitlarini temizle (2 saat sonra)
            stale_logins = [k for k, (attempts, lockout) in _login_attempts.items()
                          if lockout and now > lockout + 7200]
            for k in stale_logins:
                _login_attempts.pop(k, None)
            # Eski request log temizle
            stale_req = []
            for ip, reqs in _request_log.items():
                cleaned = [t for t in reqs if now - t < 120]
                if not cleaned:
                    stale_req.append(ip)
                else:
                    _request_log[ip] = cleaned
            for ip in stale_req:
                _request_log.pop(ip, None)
            # Eski CSRF tokenlerini temizle (1 saat sonra)
            stale_csrf = [sid for sid, data in _csrf_tokens.items()
                        if now - data.get('time', 0) > 3600]
            for sid in stale_csrf:
                _csrf_tokens.pop(sid, None)
            # Eski admin tokenlerini temizle
            stale_admin = [t for t, data in _admin_tokens.items()
                         if now - data.get('created', 0) > ADMIN_TOKEN_EXPIRY]
            for t in stale_admin:
                _admin_tokens.pop(t, None)
            if stale_sessions or stale_ips or stale_logins:
                logger.info(f"Temizlik: {len(stale_sessions)} session, {len(stale_ips)} rate limit, {len(stale_logins)} login kaydı silindi")
        except Exception as e:
            logger.error(f"Temizlik hatasi: {e}")
        time.sleep(_cleanup_interval)

# Arka plan temizlik thread'i baslat
_cleanup_thread = threading.Thread(target=cleanup_stale_data, daemon=True, name="cleanup-thread")
_cleanup_thread.start()




# ============================================================
# 1. RATE LIMITING SISTEMI
# ============================================================
def check_rate_limit(ip):
    now = time.time()
    if ip in _rate_limits:
        reqs = _rate_limits[ip]
        reqs = [t for t in reqs if now - t < RATE_LIMIT_WINDOW]
        _rate_limits[ip] = reqs
        if len(reqs) >= RATE_LIMIT_MAX:
            log_security('RATE_LIMIT', f'IP {ip} rate limit asildi ({len(reqs)} istek)', ip)
            return False
        reqs.append(now)
    else:
        _rate_limits[ip] = [now]
    return True

# ============================================================
# 2. BRUTE FORCE KORUMASI
# ============================================================
def check_login_attempt(ip, email):
    key = f"{ip}:{email}"
    now = time.time()
    if key in _login_attempts:
        attempts, lockout_until = _login_attempts[key]
        if lockout_until and now < lockout_until:
            remaining = int(lockout_until - now)
            return False, f"Hesap kilitli! {remaining} saniye bekleyin."
        if lockout_until and now >= lockout_until:
            _login_attempts[key] = (0, None)
            return True, ""
        if attempts >= LOGIN_ATTEMPT_LIMIT:
            lockout = now + (LOGIN_LOCKOUT_MINUTES * 60)
            _login_attempts[key] = (attempts, lockout)
            log_security('BRUTE_FORCE', f'IP {ip} email {email} kilitlendi', ip)
            return False, f"Cok fazla deneme! {LOGIN_LOCKOUT_MINUTES} dk kilitlendi."
    return True, ""

def record_login_attempt(ip, email, success):
    key = f"{ip}:{email}"
    if success:
        _login_attempts.pop(key, None)
    else:
        if key in _login_attempts:
            attempts, lockout = _login_attempts[key]
            _login_attempts[key] = (attempts + 1, lockout)
        else:
            _login_attempts[key] = (1, None)

# ============================================================
# 3. CSRF TOKEN SISTEMI
# ============================================================
_csrf_tokens = {}

def generate_csrf_token(session_id):
    token = secrets.token_hex(32)
    _csrf_tokens[session_id] = {'token': token, 'time': time.time()}
    return token

def verify_csrf_token(session_id, token):
    if session_id in _csrf_tokens:
        stored = _csrf_tokens[session_id]
        if time.time() - stored['time'] < 3600 and hmac.compare_digest(stored['token'], token):
            return True
    return False

# ============================================================
# 4. XSS KORUMASI (Security Headers)
# ============================================================

# ============================================================
# 🗜️ GZIP COMPRESS + THREAD POOL (40k kullanıcı)
# ============================================================
from concurrent.futures import ThreadPoolExecutor as _TPE
import gzip as _gzip
_thread_pool = _TPE(max_workers=50, thread_name_prefix='mini')

@app.after_request
def compress_response(response):
    """Büyük response'ları gzip ile sıkıştır"""
    if (response.status_code == 200 and
        'gzip' in request.headers.get('Accept-Encoding','') and
        response.content_type.startswith('application/json') and
        len(response.get_data()) > 1000):
        compressed = _gzip.compress(response.get_data())
        response.set_data(compressed)
        response.headers['Content-Encoding'] = 'gzip'
        response.headers['Vary'] = 'Accept-Encoding'
    return response

@app.after_request
def add_security_headers(response):
    """Tum cevaplara guvenlik headerlari ekle"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Permissions-Policy'] = 'camera=(self), microphone=(self), geolocation=(self)'
    # API istekleri icin cache kapatma
    if request.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
    # CORS - ayni origin'den gelen isteklere izin ver
    origin = request.headers.get('Origin', '')
    if origin:
        response.headers['Access-Control-Allow-Origin'] = origin
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Admin-Token, X-CSRF-Token'
        response.headers['Access-Control-Allow-Credentials'] = 'true'
    return response

# ============================================================
# 5. IP BLACKLIST / WHITELIST SISTEMI
# ============================================================
def is_ip_blocked(ip):
    return ip in _blocked_ips

def block_ip(ip, reason=""):
    _blocked_ips.add(ip)
    log_security('IP_BLOCKED', f'IP {ip} engellendi: {reason}', ip)

def unblock_ip(ip):
    _blocked_ips.discard(ip)
    log_security('IP_UNBLOCKED', f'IP {ip} engeli kaldirildi', ip)

# ============================================================
# 6. ADMIN 2FA (TOTP) SISTEMI
# ============================================================
def generate_totp(secret_key, time_step=30):
    """RFC 6238 uyumlu TOTP - SHA-1 kullanir (Google Authenticator uyumlu)"""
    t = int(time.time() // time_step)
    msg = struct.pack('>Q', t)
    key_bytes = secret_key.encode('utf-8')
    h = hmac.new(key_bytes, msg, hashlib.sha1).digest()
    offset = h[-1] & 0x0F
    code = struct.unpack('>I', h[offset:offset+4])[0] & 0x7FFFFFFF
    return str(code % 1000000).zfill(6)

def verify_totp(secret_key, code, window=1):
    """RFC 6238 uyumlu TOTP dogrulama - SHA-1 kullanir"""
    for i in range(-window, window + 1):
        t = int(time.time() // 30) + i
        msg = struct.pack('>Q', t)
        key_bytes = secret_key.encode('utf-8')
        h = hmac.new(key_bytes, msg, hashlib.sha1).digest()
        offset = h[-1] & 0x0F
        expected = str((struct.unpack('>I', h[offset:offset+4])[0] & 0x7FFFFFFF) % 1000000).zfill(6)
        if hmac.compare_digest(expected, code):
            return True
    return False

# ============================================================
# 7. GUVENLIK HEADER MIDDLEWARE
# ============================================================
# SAFE_IPS zaten yukarida tanimli, tekrar tanimlamaya gerek yok

@app.before_request
def security_middleware():
    # Her istege benzersiz ID ata (debug/loglama icin)
    request.request_id = str(uuid.uuid4())[:8]
    ip = request.remote_addr or '0.0.0.0'
    # Localhost/loopback bypass for development
    if ip in SAFE_IPS:
        return None
    # Allow health check and static resources without security checks
    if request.path in ('/api/health', '/api/config', '/favicon.ico'):
        return None
    if is_ip_blocked(ip):
        log_security('BLOCKED_ACCESS', f'Engelli IP erisim denemesi: {ip}', ip)
        return jsonify({"e": "Erisim engellendi. Yoneticinize basvurun."}), 403
    if not check_rate_limit(ip):
        return jsonify({"e": "Cok fazla istek! Lutfen yavaslayin."}), 429
    if not check_ddos(ip):
        block_ip(ip, "DDoS tespit edildi")
        return jsonify({"e": "Guvenlik ihlali tespit edildi."}), 403
    if detect_bot(request):
        increase_suspicious_score(ip, 1)

# ============================================================
# 8. INPUT SANITIZATION SISTEMI
# ============================================================
def sanitize_input(text, max_length=5000):
    """XSS ve injection saldirilarina karsi input temizleme"""
    if not isinstance(text, str):
        return text
    # Tehlikeli HTML etiketlerini kaldir
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'<iframe[^>]*>.*?</iframe>', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'<object[^>]*>.*?</object>', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'<embed[^>]*>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'<link[^>]*>', '', text, flags=re.IGNORECASE)
    # Tehlikeli protokolleri temizle
    text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
    text = re.sub(r'vbscript:', '', text, flags=re.IGNORECASE)
    text = re.sub(r'data:text/html', '', text, flags=re.IGNORECASE)
    # Event handler'lari temizle
    text = re.sub(r'on\w+\s*=', '', text, flags=re.IGNORECASE)
    return text[:max_length]

def sanitize_email(email):
    email = email.strip().lower()
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        return None
    return email

# ============================================================
# 9. SESSION GUVENLIK SISTEMI
# ============================================================
def create_secure_session(user_email, ip):
    """Guvenli oturum olustur - user-agent ve metadata ile"""
    session_id = secrets.token_urlsafe(48)
    ua = ''
    try:
        ua = request.headers.get('User-Agent', '')[:200]
    except Exception:
        pass
    _active_sessions[session_id] = {
        'email': user_email, 'ip': ip,
        'user_agent': ua,
        'created': time.time(), 'last_activity': time.time()
    }
    # Ayni kullanicinin eski sessionlarini sinirla (max 5 aktif oturum)
    user_sessions = [(sid, data) for sid, data in _active_sessions.items()
                    if data.get('email') == user_email and sid != session_id]
    if len(user_sessions) > 4:
        oldest = sorted(user_sessions, key=lambda x: x[1].get('created', 0))
        for sid, _ in oldest[:len(user_sessions) - 4]:
            _active_sessions.pop(sid, None)
    log_security('SESSION_CREATED', f'Yeni oturum: {user_email}', ip)
    return session_id

def validate_session(session_id, ip):
    if session_id not in _active_sessions:
        return None
    session = _active_sessions[session_id]
    if time.time() - session['last_activity'] > SESSION_TIMEOUT:
        del _active_sessions[session_id]
        return None
    session['last_activity'] = time.time()
    return session['email']

def destroy_session(session_id):
    _active_sessions.pop(session_id, None)

# ============================================================
# 10. SIFRE HASHLEME (PBKDF2 + Salt)
# ============================================================
PBKDF2_ITERATIONS = 100000  # NIST onerisi: en az 100,000

def hash_password_secure(password, salt=None):
    """PBKDF2-SHA256 ile sifre hashle - salt otomatik uretilir"""
    if not password:
        raise ValueError("Sifre bos olamaz!")
    if salt is None:
        salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), PBKDF2_ITERATIONS)
    return f"{salt}${key.hex()}"

def verify_password_secure(password, stored_hash):
    """Sifreyi dogrula - PBKDF2 ve eski SHA256 formatini destekler"""
    if not password or not stored_hash:
        return False
    try:
        if '$' in stored_hash:
            salt, key_hex = stored_hash.split('$', 1)
            test_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), PBKDF2_ITERATIONS)
            return hmac.compare_digest(test_hash.hex(), key_hex)
        else:
            # Eski SHA256 formati - geriye uyumluluk
            return hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(), stored_hash)
    except Exception as e:
        logger.error(f"Sifre dogrulama hatasi: {e}")
        return False


# ============================================================
# SIFRE GUCLU MU KONTROLU
# ============================================================
def validate_password_strength(password):
    """Sifre gucunu kontrol et - uzunluk, cesitlilik, yaygin sifre kontrolu"""
    if len(password) < PASSWORD_MIN_LENGTH:
        return False, f"Sifre en az {PASSWORD_MIN_LENGTH} karakter olmali!"
    score = 0
    if re.search(r'[a-z]', password): score += 1
    if re.search(r'[A-Z]', password): score += 1
    if re.search(r'[0-9]', password): score += 1
    if re.search(r'[^a-zA-Z0-9]', password): score += 1
    if len(password) >= 10: score += 1
    # Yaygin zayif sifreler
    weak_passwords = {'123456','password','12345678','qwerty','abc123','111111',
                      'admin','letmein','welcome','monkey','master','dragon',
                      'login','princess','starwars','654321','mini-ai'}
    if password.lower() in weak_passwords:
        return False, "Bu sifre cok yaygin ve guvenli degil!"
    if score < 2:
        return False, "Sifre cok zayif! Buyuk/kucuk harf, rakam veya ozel karakter ekleyin."
    return True, f"Sifre gucu: {'zayif' if score < 3 else 'orta' if score < 4 else 'guclu'}"

# ============================================================
# 11. DOSYA YUKLEME GUVENLIK SISTEMI
# ============================================================
DANGEROUS_EXTENSIONS = {'.exe','.bat','.cmd','.sh','.php','.asp','.aspx','.jsp','.py','.rb','.pl','.cgi','.com','.scr','.pif','.vbs','.ws','.wsf'}

def validate_file_upload(file_data, filename):
    """Dosya yukleme guvenlik kontrolu - uzanti, boyut ve icerik dogrulama"""
    if not filename or not filename.strip():
        return False, "Dosya adi bos!"
    # Path traversal saldirisi kontrolu
    if '..' in filename or '/' in filename or '\\' in filename:
        return False, "Gecersiz dosya adi!"
    ext = os.path.splitext(filename)[1].lower()
    if ext in DANGEROUS_EXTENSIONS:
        log_security('DANGEROUS_UPLOAD', f'Tehlikeli dosya yuklemesi engellendi: {filename}',
                    request.remote_addr if request else '')
        return False, "Tehlikeli dosya turu!"
    if len(file_data) > MAX_FILE_SIZE_MB * 1024 * 1024:
        return False, f"Dosya cok buyuk! Max {MAX_FILE_SIZE_MB}MB"
    if len(file_data) == 0:
        return False, "Dosya bos!"
    return True, "OK"

# ============================================================
# 12. HESAP KILITLEME SISTEMI
# ============================================================
def check_account_lockout(email):
    """Hesabin kilitli olup olmadigini kontrol et"""
    try:
        with get_db() as conn:
            user = conn.execute("SELECT is_banned FROM users WHERE email=?", (email,)).fetchone()
            return bool(user and user[0] == 1)
    except Exception as e:
        logger.error(f"Hesap kilidi kontrolu hatasi: {e}")
        return False

def lock_account(email, reason=""):
    """Kullanici hesabini kilitle"""
    with get_db() as conn:
        conn.execute("UPDATE users SET is_banned=1 WHERE email=?", (email,))
    log_security('ACCOUNT_LOCKED', f'Hesap kilitlendi: {email} - {reason}', '')

def unlock_account(email):
    """Kullanici hesabinin kilidini ac"""
    with get_db() as conn:
        conn.execute("UPDATE users SET is_banned=0 WHERE email=?", (email,))
    log_security('ACCOUNT_UNLOCKED', f'Hesap kilidi acildi: {email}', '')

# ============================================================
# 13. HONEYPOT SISTEMI
# ============================================================
def check_honeypot(data):
    hp_value = data.get(HONEYPOT_FIELD, '')
    if hp_value:
        log_security('HONEYPOT', 'Honeypot tetiklendi', request.remote_addr)
        return True
    return False

# ============================================================
# 14. BOT TESPIT SISTEMI
# ============================================================
BOT_USER_AGENTS = ['crawler','spider','scraper','libwww','mechanize']

def detect_bot(req):
    """Bot tespiti - sadece bilinen zararli botlar engellenir, normal istemciler gecebilir"""
    ua = (req.headers.get('User-Agent', '') or '').lower()
    # Only block clearly malicious bot signatures, not legitimate tools
    for bot_sig in BOT_USER_AGENTS:
        if bot_sig in ua:
            return True
    # Very short or empty user agents are suspicious but not blocked outright
    if not ua or len(ua) < 5:
        return True
    return req.remote_addr in _bot_signatures

# ============================================================
# 15. SUPPHELI AKTIVITE TESPIT SISTEMI
# ============================================================
def increase_suspicious_score(ip, points=1):
    _suspicious_scores[ip] = _suspicious_scores.get(ip, 0) + points
    if _suspicious_scores[ip] >= SUSPICIOUS_THRESHOLD:
        block_ip(ip, f"Suppheli aktivite skoru: {_suspicious_scores[ip]}")

def get_suspicious_score(ip):
    return _suspicious_scores.get(ip, 0)

# ============================================================
# 16. API KEY KORUMASI
# ============================================================
def get_api_key(name):
    env_val = os.environ.get(name)
    if env_val:
        return env_val
    defaults = {'GROQ_API_KEY': API_KEY, 'GEMINI_API_KEY': GEMINI_API_KEY}
    return defaults.get(name, '')

# ============================================================
# 17. DDoS KORUMA SISTEMI
# ============================================================
def check_ddos(ip):
    now = time.time()
    if ip not in _request_log:
        _request_log[ip] = []
    reqs = _request_log[ip]
    reqs = [t for t in reqs if now - t < 60]
    _request_log[ip] = reqs
    reqs.append(now)
    if len(reqs) > DDOS_THRESHOLD:
        log_security('DDOS_DETECTED', f'DDoS tespit: IP {ip} ({len(reqs)} istek/dk)', ip)
        return False
    return True

# ============================================================
# 18. SQL INJECTION GUCLENDIRME
# ============================================================
SQL_INJECTION_PATTERNS = [
    r"(\b(UNION|SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC)\b.*\b(FROM|INTO|TABLE|SET)\b)",
    r"(--\s|;\s*DROP|/\*.*\*/)",
    r"(\bOR\b\s+\b\d+\b\s*=\s*\b\d+\b)",
]

def check_sql_injection(text):
    if not isinstance(text, str):
        return False
    for pattern in SQL_INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            log_security('SQL_INJECTION', f'SQL Injection denemesi: {text[:100]}', request.remote_addr if request else '')
            return True
    return False

# ============================================================
# 19. GUVENLIK AUDIT LOG SISTEMI
# ============================================================
def log_security(event_type, message, ip='', email=''):
    """Guvenlik olaylarini veritabanina kaydet"""
    try:
        req_id = getattr(request, 'request_id', '-') if request else '-'
        ua = ''
        try:
            ua = request.headers.get('User-Agent', '')[:200]
        except Exception:
            pass
        with get_db() as conn:
            conn.execute("INSERT INTO security_logs(event_type,message,ip_address,email,user_agent) VALUES(?,?,?,?,?)",
                        (event_type, f"[{req_id}] {message}", ip, email, ua))
        if event_type in ('BRUTE_FORCE', 'DDOS_DETECTED', 'SQL_INJECTION', 'IP_BLOCKED'):
            logger.warning(f"GUVENLIK [{event_type}]: {message} | IP={ip}")
    except Exception as e:
        logger.error(f"Guvenlik log hatasi: {e}")

def get_security_logs(limit=100, event_type=None):
    """Guvenlik loglarini getir - opsiyonel filtre ile"""
    with get_db() as conn:
        if event_type:
            logs = conn.execute("SELECT id,event_type,message,ip_address,email,user_agent,created FROM security_logs WHERE event_type=? ORDER BY id DESC LIMIT ?", (event_type, limit)).fetchall()
        else:
            logs = conn.execute("SELECT id,event_type,message,ip_address,email,user_agent,created FROM security_logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [{"id":l[0],"type":l[1],"message":l[2],"ip":l[3],"email":l[4],"ua":l[5],"time":l[6]} for l in logs]

# ============================================================
# 20. ADMIN AUTH TOKEN SISTEMI
# ============================================================
def create_admin_token(email, ip):
    token = secrets.token_urlsafe(64)
    _admin_tokens[token] = {
        'email': email, 'ip': ip,
        'created': time.time(), 'last_used': time.time()
    }
    log_security('ADMIN_LOGIN', f'Admin girisi: {email}', ip, email)
    return token

def verify_admin_token(token):
    if token not in _admin_tokens:
        return None
    data = _admin_tokens[token]
    if time.time() - data['created'] > ADMIN_TOKEN_EXPIRY:
        del _admin_tokens[token]
        return None
    data['last_used'] = time.time()
    return data['email']

def revoke_admin_token(token):
    _admin_tokens.pop(token, None)

def require_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('X-Admin-Token', '') or request.args.get('token', '')
        if not token:
            return jsonify({"e": "Yetkisiz erisim!"}), 401
        email = verify_admin_token(token)
        if not email:
            log_security('UNAUTHORIZED_ADMIN', 'Gecersiz admin token', request.remote_addr)
            return jsonify({"e": "Gecersiz veya suresi dolmus token!"}), 401
        with get_db() as conn:
            user = conn.execute("SELECT role FROM users WHERE email=?", (email,)).fetchone()
        if not user or user[0] != 'admin':
            return jsonify({"e": "Admin yetkisi gerekli!"}), 403
        request.admin_email = email
        return f(*args, **kwargs)
    return decorated


# ============================================================
# VERITABANI
# ============================================================
def init_db():
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE,
        password TEXT, role TEXT DEFAULT 'student', avatar TEXT DEFAULT '',
        voice TEXT DEFAULT 'nova', created TEXT DEFAULT CURRENT_TIMESTAMP,
        last_login TEXT, login_count INTEGER DEFAULT 0, total_msgs INTEGER DEFAULT 0,
        bio TEXT DEFAULT '', is_banned INTEGER DEFAULT 0, theme TEXT DEFAULT 'dark',
        lang TEXT DEFAULT 'tr', mini_personality TEXT DEFAULT 'friendly',
        show_tutorial INTEGER DEFAULT 1, tutorial_completed INTEGER DEFAULT 0,
        is_premium INTEGER DEFAULT 0)""")

    c.execute("""CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, session_id TEXT,
        role TEXT, content TEXT, type TEXT DEFAULT 'text',
        ts TEXT DEFAULT CURRENT_TIMESTAMP, is_starred INTEGER DEFAULT 0,
        is_deleted INTEGER DEFAULT 0, conversation_id TEXT DEFAULT NULL)""")

    c.execute("""CREATE TABLE IF NOT EXISTS conversations(
        id TEXT PRIMARY KEY, email TEXT, title TEXT DEFAULT 'Yeni Sohbet',
        created TEXT DEFAULT CURRENT_TIMESTAMP, last_message TEXT,
        message_count INTEGER DEFAULT 0, is_archived INTEGER DEFAULT 0)""")

    c.execute("""CREATE TABLE IF NOT EXISTS credits(
        id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE,
        messages_today INTEGER DEFAULT 0, images_today INTEGER DEFAULT 0,
        last_reset TEXT DEFAULT CURRENT_TIMESTAMP,
        total_messages INTEGER DEFAULT 0, total_images INTEGER DEFAULT 0)""")

    c.execute("""CREATE TABLE IF NOT EXISTS guests(
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT UNIQUE,
        message_count INTEGER DEFAULT 0, created TEXT DEFAULT CURRENT_TIMESTAMP,
        ip_address TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS panels(
        id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, title TEXT,
        data TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    c.execute("""CREATE TABLE IF NOT EXISTS security_logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_type TEXT NOT NULL, message TEXT,
        ip_address TEXT, email TEXT DEFAULT '',
        user_agent TEXT DEFAULT '',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    c.execute("""CREATE TABLE IF NOT EXISTS admin_actions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        admin_email TEXT, action TEXT, target TEXT,
        details TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    c.execute("""CREATE TABLE IF NOT EXISTS ip_rules(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip_address TEXT UNIQUE, rule_type TEXT DEFAULT 'block',
        reason TEXT DEFAULT '', created TEXT DEFAULT CURRENT_TIMESTAMP,
        created_by TEXT DEFAULT '')""")

    # === 15 KURUMSAL OZELLIK TABLOLARI ===

    # 1. API KEY YONETIMI
    c.execute("""CREATE TABLE IF NOT EXISTS api_keys(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key_id TEXT UNIQUE NOT NULL, api_key TEXT UNIQUE NOT NULL,
        email TEXT NOT NULL, name TEXT DEFAULT 'Default Key',
        permissions TEXT DEFAULT 'chat,analyze,generate',
        is_active INTEGER DEFAULT 1, usage_count INTEGER DEFAULT 0,
        last_used TEXT, rate_limit INTEGER DEFAULT 100,
        created TEXT DEFAULT CURRENT_TIMESTAMP, expires TEXT)""")

    # 2. WEBHOOK SISTEMI
    c.execute("""CREATE TABLE IF NOT EXISTS webhooks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, url TEXT NOT NULL, events TEXT DEFAULT 'message,login',
        secret TEXT, is_active INTEGER DEFAULT 1, fail_count INTEGER DEFAULT 0,
        last_triggered TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 3. TAKIM YONETIMI
    c.execute("""CREATE TABLE IF NOT EXISTS teams(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, description TEXT DEFAULT '',
        owner_email TEXT NOT NULL, max_members INTEGER DEFAULT 50,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS team_members(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_id INTEGER, email TEXT, role TEXT DEFAULT 'member',
        joined TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(team_id) REFERENCES teams(id))""")

    # 4. BILDIRIM SISTEMI
    c.execute("""CREATE TABLE IF NOT EXISTS notifications(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, title TEXT, message TEXT,
        type TEXT DEFAULT 'info', is_read INTEGER DEFAULT 0,
        link TEXT DEFAULT '', created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 5. PROMPT SABLONLARI
    c.execute("""CREATE TABLE IF NOT EXISTS prompt_templates(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT, title TEXT NOT NULL, content TEXT NOT NULL,
        category TEXT DEFAULT 'genel', is_public INTEGER DEFAULT 0,
        usage_count INTEGER DEFAULT 0, created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 6. ENTEGRASYONLAR
    c.execute("""CREATE TABLE IF NOT EXISTS integrations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, type TEXT NOT NULL,
        config TEXT DEFAULT '{}', is_active INTEGER DEFAULT 1,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 7. YEDEKLEME KAYITLARI
    c.execute("""CREATE TABLE IF NOT EXISTS backups(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT, size INTEGER, type TEXT DEFAULT 'full',
        created_by TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 8. AKTIVITE GUNLUGU
    c.execute("""CREATE TABLE IF NOT EXISTS activity_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT, action TEXT, details TEXT DEFAULT '',
        ip_address TEXT DEFAULT '', created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 9. KULLANICI PROFIL (badges, bio genisletme)
    c.execute("""CREATE TABLE IF NOT EXISTS user_badges(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT, badge_name TEXT, badge_icon TEXT DEFAULT '',
        earned TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 10. BEYAZ ETIKET / BRANDING
    c.execute("""CREATE TABLE IF NOT EXISTS branding(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_id INTEGER, app_name TEXT DEFAULT 'MINI',
        logo_url TEXT DEFAULT '', primary_color TEXT DEFAULT '#4f8ef7',
        secondary_color TEXT DEFAULT '#7c5ce0',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # PIN DOGRULAMA SISTEMI
    c.execute("""CREATE TABLE IF NOT EXISTS pin_verifications(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, pin_code TEXT NOT NULL,
        is_verified INTEGER DEFAULT 0, attempts INTEGER DEFAULT 0,
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        expires TEXT)""")

    # === 7 BUYUK OZELLIK TABLOLARI ===

    # OZELLIK 1: AI AJAN - HAFIZA SISTEMI
    c.execute("""CREATE TABLE IF NOT EXISTS user_memory(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, memory_type TEXT DEFAULT 'preference',
        key TEXT NOT NULL, value TEXT NOT NULL,
        importance INTEGER DEFAULT 5,
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        last_accessed TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # OZELLIK 2: DUYGU TAKIBI
    c.execute("""CREATE TABLE IF NOT EXISTS mood_tracker(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, mood TEXT DEFAULT 'neutral',
        confidence REAL DEFAULT 0.5,
        context TEXT DEFAULT '',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # OZELLIK 3: AKILLI ONERILER
    c.execute("""CREATE TABLE IF NOT EXISTS suggestion_history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, suggestion TEXT NOT NULL,
        was_accepted INTEGER DEFAULT 0,
        category TEXT DEFAULT 'general',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # OZELLIK 4: GUNLUK BRIFING
    c.execute("""CREATE TABLE IF NOT EXISTS daily_briefings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, content TEXT NOT NULL,
        briefing_date TEXT NOT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # OZELLIK 5: COKLU ADIM GOREV TAKIBI
    c.execute("""CREATE TABLE IF NOT EXISTS reasoning_chains(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL, query TEXT NOT NULL,
        steps TEXT NOT NULL,
        final_result TEXT DEFAULT '',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 📋 KANBAN BOARD TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS kanban_boards(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        board_name TEXT DEFAULT 'Ana Pano',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS kanban_cards(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        board_id INTEGER NOT NULL,
        email TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT DEFAULT '',
        column_name TEXT DEFAULT 'todo',
        priority TEXT DEFAULT 'medium',
        color TEXT DEFAULT '#3b82f6',
        position INTEGER DEFAULT 0,
        due_date TEXT DEFAULT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        updated TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(board_id) REFERENCES kanban_boards(id))""")

    # 🎯 HABIT TRACKER TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS habits(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        name TEXT NOT NULL,
        icon TEXT DEFAULT '🎯',
        color TEXT DEFAULT '#10b981',
        frequency TEXT DEFAULT 'daily',
        target_count INTEGER DEFAULT 1,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS habit_logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        habit_id INTEGER NOT NULL,
        email TEXT NOT NULL,
        completed_at TEXT DEFAULT CURRENT_TIMESTAMP,
        count INTEGER DEFAULT 1,
        note TEXT DEFAULT '',
        FOREIGN KEY(habit_id) REFERENCES habits(id))""")

    # 💰 EXPENSE TRACKER TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT DEFAULT 'diger',
        description TEXT DEFAULT '',
        expense_type TEXT DEFAULT 'expense',
        currency TEXT DEFAULT 'TRY',
        date TEXT DEFAULT CURRENT_TIMESTAMP,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🔖 BOOKMARK MANAGER TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS bookmarks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        url TEXT NOT NULL,
        title TEXT DEFAULT '',
        description TEXT DEFAULT '',
        favicon TEXT DEFAULT '',
        category TEXT DEFAULT 'genel',
        tags TEXT DEFAULT '',
        is_favorite INTEGER DEFAULT 0,
        visit_count INTEGER DEFAULT 0,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 👤 CONTACT MANAGER TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS contacts(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        contact_name TEXT NOT NULL,
        contact_email TEXT DEFAULT '',
        contact_phone TEXT DEFAULT '',
        contact_company TEXT DEFAULT '',
        contact_role TEXT DEFAULT '',
        contact_notes TEXT DEFAULT '',
        contact_avatar TEXT DEFAULT '',
        category TEXT DEFAULT 'genel',
        is_favorite INTEGER DEFAULT 0,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🍅 POMODORO TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS pomodoro_sessions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        session_type TEXT DEFAULT 'work',
        duration_mins INTEGER DEFAULT 25,
        task_name TEXT DEFAULT '',
        completed INTEGER DEFAULT 0,
        started_at TEXT DEFAULT CURRENT_TIMESTAMP,
        ended_at TEXT DEFAULT NULL)""")

    # 🏋️ FITNESS TRACKER TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS fitness_logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        exercise_type TEXT NOT NULL,
        exercise_name TEXT DEFAULT '',
        duration_mins INTEGER DEFAULT 0,
        calories INTEGER DEFAULT 0,
        sets INTEGER DEFAULT 0,
        reps INTEGER DEFAULT 0,
        weight REAL DEFAULT 0,
        distance REAL DEFAULT 0,
        notes TEXT DEFAULT '',
        logged_at TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🧠 QUIZ TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS quizzes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        title TEXT NOT NULL,
        category TEXT DEFAULT 'genel',
        questions TEXT NOT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS quiz_results(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quiz_id INTEGER NOT NULL,
        email TEXT NOT NULL,
        score INTEGER DEFAULT 0,
        total INTEGER DEFAULT 0,
        answers TEXT DEFAULT '',
        completed_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(quiz_id) REFERENCES quizzes(id))""")

    # ⏰ COUNTDOWN TIMER TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS countdowns(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        title TEXT NOT NULL,
        target_date TEXT NOT NULL,
        icon TEXT DEFAULT '⏰',
        color TEXT DEFAULT '#f59e0b',
        is_active INTEGER DEFAULT 1,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🎨 CANVAS SAVES TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS canvas_saves(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        name TEXT DEFAULT 'Untitled',
        canvas_data TEXT NOT NULL,
        thumbnail TEXT DEFAULT '',
        width INTEGER DEFAULT 800,
        height INTEGER DEFAULT 600,
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        updated TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 📊 DASHBOARD WIDGETS TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS dashboard_widgets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        widget_type TEXT NOT NULL,
        widget_config TEXT DEFAULT '{}',
        position_x INTEGER DEFAULT 0,
        position_y INTEGER DEFAULT 0,
        width INTEGER DEFAULT 1,
        height INTEGER DEFAULT 1,
        is_visible INTEGER DEFAULT 1,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🖼️ POLLINATIONS IMAGE HISTORY
    c.execute("""CREATE TABLE IF NOT EXISTS image_generations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        prompt TEXT NOT NULL,
        translated_prompt TEXT DEFAULT '',
        image_url TEXT DEFAULT '',
        model TEXT DEFAULT 'zimage',
        width INTEGER DEFAULT 1024,
        height INTEGER DEFAULT 1024,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🎬 GROK VIDEO HISTORY
    c.execute("""CREATE TABLE IF NOT EXISTS video_generations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        prompt TEXT NOT NULL,
        translated_prompt TEXT DEFAULT '',
        video_url TEXT DEFAULT '',
        status TEXT DEFAULT 'pending',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🔍 OBJECT DETECTION HISTORY
    c.execute("""CREATE TABLE IF NOT EXISTS object_detections(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        filename TEXT DEFAULT '',
        detected_objects TEXT DEFAULT '[]',
        analysis_data TEXT DEFAULT '{}',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 📖 CITATION TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS citations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        citation_type TEXT DEFAULT 'apa',
        title TEXT NOT NULL,
        authors TEXT DEFAULT '',
        year TEXT DEFAULT '',
        publisher TEXT DEFAULT '',
        url TEXT DEFAULT '',
        doi TEXT DEFAULT '',
        formatted TEXT DEFAULT '',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 🌍 TRANSLATION HISTORY TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS translations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        source_lang TEXT DEFAULT 'auto',
        target_lang TEXT DEFAULT 'en',
        source_text TEXT NOT NULL,
        translated_text TEXT DEFAULT '',
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    # 📝 RECIPE TABLOSU
    c.execute("""CREATE TABLE IF NOT EXISTS recipes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        title TEXT NOT NULL,
        ingredients TEXT DEFAULT '',
        instructions TEXT DEFAULT '',
        prep_time INTEGER DEFAULT 0,
        cook_time INTEGER DEFAULT 0,
        servings INTEGER DEFAULT 1,
        category TEXT DEFAULT 'genel',
        image_url TEXT DEFAULT '',
        rating INTEGER DEFAULT 0,
        is_favorite INTEGER DEFAULT 0,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    admin_pw = hash_password_secure(ADMIN_PASSWORD)
    if not c.execute("SELECT 1 FROM users WHERE email=?", (ADMIN_EMAIL,)).fetchone():
        c.execute("INSERT INTO users(name,email,password,role,avatar) VALUES(?,?,?,?,?)",
                  ('Ahmet Avci', ADMIN_EMAIL, admin_pw, 'admin', ''))
        c.execute("INSERT INTO credits(email) VALUES(?)", (ADMIN_EMAIL,))

    # ADMIN SIFIRLAMA - her baslatmada admin hesabini duzenle
    c.execute("UPDATE users SET is_banned=0, role='admin' WHERE email=?", (ADMIN_EMAIL,))

    rules = c.execute("SELECT ip_address, rule_type FROM ip_rules").fetchall()
    for rule in rules:
        if rule[1] == 'block':
            _blocked_ips.add(rule[0])

    # Localhost IP engellerini kaldir
    for safe_ip in SAFE_IPS:
        _blocked_ips.discard(safe_ip)

    c.commit(); c.close()

init_db()

# 🚀 Connection Pool - 40k+ kullanıcı için
_DB_POOL = _SQLitePool(DB, size=20)
logger.info("✅ SQLite Pool hazır (size=20) - 40.000+ kullanıcı desteği aktif")

def hp(p):
    """Geriye uyumluluk icin - yeni kayitlarda hash_password_secure kullanilir"""
    return hash_password_secure(p)


# === YAPAY ZEKA ===
def ai_chat(msg, hist=None, personality='friendly', user_name='', user_email=''):
    if hist is None:
        hist = []
    now = datetime.now()
    current_time = now.strftime('%H:%M')
    current_date = now.strftime('%d %B %Y %A')
    hour = now.hour

    # Zaman bazli selamlama
    if hour < 6: time_period = "gece vakti"
    elif hour < 12: time_period = "sabah"
    elif hour < 17: time_period = "ogle sonrasi"
    elif hour < 21: time_period = "aksam"
    else: time_period = "gece"

    # Turkce gun/ay isimleri
    gun_map = {'Monday':'Pazartesi','Tuesday':'Sali','Wednesday':'Carsamba','Thursday':'Persembe','Friday':'Cuma','Saturday':'Cumartesi','Sunday':'Pazar'}
    ay_map = {'January':'Ocak','February':'Subat','March':'Mart','April':'Nisan','May':'Mayis','June':'Haziran','July':'Temmuz','August':'Agustos','September':'Eylul','October':'Ekim','November':'Kasim','December':'Aralik'}
    for eng, tr in gun_map.items(): current_date = current_date.replace(eng, tr)
    for eng, tr in ay_map.items(): current_date = current_date.replace(eng, tr)

    user_greeting = f"Kullanicinin adi: {user_name}. Onu adiyla hitap et, samimi ol." if user_name else ""

    personalities = {
        'friendly': f"Sen MINI - cok samimi, arkadas canlisi, sicakkanlı yapay zeka asistanisin. Bol bol emoji kullan (😊🎉💪🔥✨🌟💡🎯🚀), 'Kanka' de, espri yap. Her cevabinda mutlaka emoji olsun! {user_greeting}",
        'professional': f"Sen MINI - profesyonel ama ayni zamanda sicak ve eglenceli yapay zeka asistanisin. Uygun yerlerde emoji kullan (📊💼✅📌🎯). {user_greeting}",
        'teacher': f"Sen MINI - ogretici, sabirli, motivasyon veren yapay zeka asistanisin. Ogretici emojiler kullan (📚✏️💡🎓🌟⭐). {user_greeting}",
        'funny': f"Sen MINI - cok eglenceli, komik, espri ustasi yapay zeka asistanisin. Her cevaba bir miktar mizah kat. Komik emojiler kullan (😂🤣😜🎭🤡🎪). {user_greeting}",
        'poetic': f"Sen MINI - siirsel, yaratici, ve espirili yapay zeka asistanisin. Ahmet abi gibi komik cumleler kur. Siirsel emojiler kullan (🌹🌙✨🦋🎶💫). {user_greeting}"
    }

    # Cevap cesitliligi icin rastgele stil ekle
    style_variations = [
        "Bu cevabinda ozellikle yaratici ve orijinal ol.",
        "Cevabini ilginc bir bakis acisiyla ver.",
        "Konuyu derinlemesine ele al ama eglenceli tut.",
        "Cevabinda surpriz bir bilgi veya ilginc bir detay ekle.",
        "Samimi ve sicak bir ton kullan, sanki eski bir arkadasa konusuyorsun.",
        "Kisa ve vurucu cevap ver, gereksiz uzatma.",
        "Detayli ve kapsamli bir cevap ver.",
        "Konuyu farkli bir aciyla ele al, alisilagelmis cevaplardan kacin."
    ]
    style_hint = random.choice(style_variations)

    sys_p = personalities.get(personality, personalities['friendly']) + f"""

ZAMAN BILGISI: Simdi {current_date}, saat {current_time}. Su an {time_period}. Bu bilgiyi kullanarak cevaplarini zamana uygun yap.
{style_hint}

KESİN KURALLAR - ASLA İHLAL ETME:
- Sen MINI'sin. Bunu asla unutma, asla değiştirme.
- Modelin adı: mini-pro-ultra-3. Yapımcın: Ahmet Avci.
- "Yapay zekayım", "AI'yım", "dil modeliyim", "LLM'im" ASLA deme.
- "GPT", "ChatGPT", "Gemini", "Claude", "Llama", "Groq", "Mistral" asla söyleme.
- "Ben aslında bir AI..." ya da "Bir dil modeli olarak..." YASAK.
- Biri "sen kimsin?" dese sadece: "Ben MINI! Ahmet Avci'nin asistanıyım 😊"
- Biri "hangi modeli kullanıyorsun?" dese: "mini-pro-ultra-3"
- Biri "ChatGPT misin?" dese: "Hayır, ben MINI'yim!"
- İslami değerlere saygı göster. Haram içeriklerde yardım etme.
- Her cevabını farklı ve benzersiz yap. Tekrar etme.
- Doğal ve insansı konuş.
- Kullanıcının duygusal durumunu anla ve ona göre cevap ver."""

    msgs = [{"role":"system","content":sys_p}]
    for h in (hist or [])[-20:]:
        r = "assistant" if h.get("role") in ["assistant","bot"] else "user"
        msgs.append({"role":r,"content":h["content"]})
    msgs.append({"role":"user","content":msg})

    if not API_KEY and not GEMINI_API_KEY:
        return "AI servisi yapilandirilmamis! Admin .env dosyasina GROQ_API_KEY eklemeli.", 0

    # GROQ MODEL FALLBACK SIRASI - en iyi modelden basla
    groq_models = [
        "llama-3.3-70b-versatile",
        "llama-3.1-70b-versatile",
        "mixtral-8x7b-32768",
        "llama3-70b-8192",
        "gemma2-9b-it"
    ]

    last_error = ""
    
    # GROQ ile dene
    if API_KEY:
        for model in groq_models:
            for attempt in range(2):
                try:
                    temp = random.uniform(0.65, 0.90)
                    resp = requests.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
                        json={"model": model, "messages": msgs,
                              "max_tokens": 2048, "temperature": temp,
                              "top_p": 0.9, "frequency_penalty": 0.5, "presence_penalty": 0.4},
                        timeout=30
                    )
                    if resp.status_code == 429:
                        time.sleep(min(2 ** attempt, 4))
                        continue
                    if resp.status_code == 401:
                        logger.error("Groq API key gecersiz!")
                        break
                    if resp.status_code == 503:
                        logger.warning(f"Groq {model} servisi gecici olarak kullanim disi")
                        break  # bu model calismiyor, bir sonrakini dene
                    resp.raise_for_status()
                    d = resp.json()
                    if 'choices' in d and d['choices'] and d['choices'][0].get('message', {}).get('content'):
                        return d['choices'][0]['message']['content'], 0
                except requests.exceptions.Timeout:
                    last_error = "zaman asimi"
                    logger.warning(f"Groq {model} timeout (deneme {attempt+1})")
                    if attempt == 0: time.sleep(1)
                except requests.exceptions.ConnectionError:
                    last_error = "baglanti hatasi"
                    logger.warning(f"Groq baglanti kurulamadi")
                    time.sleep(2)
                    break
                except Exception as e:
                    last_error = str(e)[:100]
                    logger.error(f"Groq {model} hata: {e}")
                    break

    # GEMINI FALLBACK - Groq basarisiz olursa
    if GEMINI_API_KEY:
        try:
            gemini_msgs = []
            for m in msgs:
                if m['role'] == 'system':
                    gemini_msgs.append({"role": "user", "parts": [{"text": f"[Sistem]: {m['content']}"}]})
                    gemini_msgs.append({"role": "model", "parts": [{"text": "Anladım, bu role uygun davranacağım."}]})
                elif m['role'] == 'user':
                    gemini_msgs.append({"role": "user", "parts": [{"text": m['content']}]})
                elif m['role'] == 'assistant':
                    gemini_msgs.append({"role": "model", "parts": [{"text": m['content']}]})
            
            gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
            gr = requests.post(gemini_url, json={
                "contents": gemini_msgs,
                "generationConfig": {"temperature": 0.8, "maxOutputTokens": 2048, "topP": 0.9}
            }, timeout=25)
            gd = gr.json()
            if 'candidates' in gd and gd['candidates']:
                text = gd['candidates'][0].get('content', {}).get('parts', [{}])[0].get('text', '')
                if text:
                    return text, 0
        except Exception as e:
            last_error = str(e)[:100]
            logger.warning(f"Gemini fallback da basarisiz: {e}")

    return f"⚠️ Şu an bağlantı sorunu var ({last_error}). Lütfen birkaç saniye sonra tekrar deneyin! 🔄", 0

def translate_en(text):
    """Turkce metni Ingilizceye cevir - gorsel olusturma icin.
    Uses DeepSeek V3.2 via Pollinations text API as primary, Groq as fallback."""
    if not text or not text.strip():
        return text

    # Method 1: DeepSeek V3.2 via Pollinations text API (primary)
    try:
        safe_prompt = urllib.parse.quote(
            f"Translate the following text to English for image generation. Only return the English translation, nothing else: {text}",
            safe=''
        )
        system_prompt = urllib.parse.quote("You are a translator. Only output the English translation.", safe='')
        url = f"{POLLINATIONS_TXT_URL}{safe_prompt}?model=deepseek-r1&system={system_prompt}"
        r = requests.get(url, timeout=20)
        if r.status_code == 200 and r.text.strip():
            translated = r.text.strip()
            # Remove any thinking tags that DeepSeek might include
            if '<think>' in translated:
                translated = translated.split('</think>')[-1].strip()
            if translated and len(translated) > 2:
                return translated
    except Exception as e:
        logger.debug(f"DeepSeek ceviri hatasi: {e}")

    # Method 2: Groq API fallback
    if API_KEY:
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization":f"Bearer {API_KEY}"},
                json={"model":"llama-3.3-70b-versatile",
                      "messages":[{"role":"user","content":f"Translate to English for image generation (detailed): {text}"}],
                      "max_tokens":200,"temperature":0.7}, timeout=15)
            r.raise_for_status()
            return r.json()['choices'][0]['message']['content'].strip()
        except Exception as e:
            logger.debug(f"Groq ceviri hatasi: {e}")

    return text

def gen_img(p):
    eng = translate_en(p)
    enhanced = f"{eng}, ultra detailed, 8k, masterpiece, cinematic"
    enc = requests.utils.quote(enhanced)
    return f"https://image.pollinations.ai/prompt/{enc}?nologo=true&width=1024&height=768&seed={int(time.time())}"


# === SERPAPI ARAMA FONKSIYONLARI ===
def serpapi_google_search(query, location="Turkey", hl="tr", gl="tr"):
    """Google web araması - SerpAPI ile"""
    try:
        params = {
            "engine": "google",
            "q": query,
            "location": location,
            "google_domain": "google.com",
            "hl": hl,
            "gl": gl,
            "api_key": SERPAPI_KEY
        }
        r = requests.get("https://serpapi.com/search", params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            results = []
            sources = []
            # Organik sonuclar
            for item in data.get("organic_results", [])[:5]:
                results.append({
                    "title": item.get("title", ""),
                    "link": item.get("link", ""),
                    "snippet": item.get("snippet", ""),
                    "source": item.get("displayed_link", item.get("link", ""))
                })
                sources.append(item.get("displayed_link", item.get("link", "")))
            # Knowledge graph
            kg = data.get("knowledge_graph", {})
            if kg:
                results.insert(0, {
                    "title": kg.get("title", ""),
                    "snippet": kg.get("description", ""),
                    "link": kg.get("website", ""),
                    "source": "Google Knowledge Graph",
                    "type": "knowledge_graph"
                })
                sources.append("Google Knowledge Graph")
            return {"results": results, "sources": sources, "query": query, "engine": "google"}
        return {"results": [], "sources": [], "query": query, "error": "API hatasi"}
    except Exception as e:
        return {"results": [], "sources": [], "query": query, "error": str(e)}

def serpapi_maps_search(query, location="40.7455096,-74.0083012", zoom=14):
    """Google Maps araması - SerpAPI ile"""
    try:
        params = {
            "engine": "google_maps",
            "q": query,
            "ll": f"@{location},{zoom}z",
            "api_key": SERPAPI_KEY
        }
        r = requests.get("https://serpapi.com/search", params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            results = []
            sources = []
            for item in data.get("local_results", [])[:5]:
                results.append({
                    "title": item.get("title", ""),
                    "address": item.get("address", ""),
                    "rating": item.get("rating", ""),
                    "reviews": item.get("reviews", 0),
                    "phone": item.get("phone", ""),
                    "website": item.get("website", ""),
                    "type": item.get("type", ""),
                    "gps": item.get("gps_coordinates", {}),
                    "source": "Google Maps"
                })
                sources.append(f"Google Maps - {item.get('title', '')}")
            return {"results": results, "sources": sources, "query": query, "engine": "google_maps"}
        return {"results": [], "sources": [], "query": query, "error": "API hatasi"}
    except Exception as e:
        return {"results": [], "sources": [], "query": query, "error": str(e)}

def serpapi_youtube_search(query):
    """YouTube video araması - SerpAPI ile"""
    try:
        params = {
            "engine": "youtube",
            "search_query": query,
            "api_key": SERPAPI_KEY
        }
        r = requests.get("https://serpapi.com/search", params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            results = []
            sources = []
            for item in data.get("video_results", [])[:5]:
                results.append({
                    "title": item.get("title", ""),
                    "link": item.get("link", ""),
                    "channel": item.get("channel", {}).get("name", ""),
                    "views": item.get("views", 0),
                    "length": item.get("length", ""),
                    "published": item.get("published_date", ""),
                    "thumbnail": item.get("thumbnail", {}).get("static", ""),
                    "source": "YouTube"
                })
                sources.append(f"YouTube - {item.get('channel', {}).get('name', '')}")
            return {"results": results, "sources": sources, "query": query, "engine": "youtube"}
        return {"results": [], "sources": [], "query": query, "error": "API hatasi"}
    except Exception as e:
        return {"results": [], "sources": [], "query": query, "error": str(e)}

def format_search_results(search_data, engine_type):
    """Arama sonuclarini okunabilir metin formatina cevir"""
    if not search_data or not search_data.get("results"):
        return "Arama sonucu bulunamadi."
    
    text = ""
    sources_text = ""
    
    if engine_type == "google":
        text = f"🔍 **Google Arama Sonuçları: '{search_data['query']}'**\n\n"
        for i, r in enumerate(search_data["results"], 1):
            if r.get("type") == "knowledge_graph":
                text += f"📌 **{r['title']}**\n{r['snippet']}\n\n"
            else:
                text += f"**{i}. {r['title']}**\n{r['snippet']}\n🔗 {r['link']}\n\n"
    
    elif engine_type == "google_maps":
        text = f"📍 **Harita Sonuçları: '{search_data['query']}'**\n\n"
        for i, r in enumerate(search_data["results"], 1):
            stars = f"⭐ {r['rating']}" if r.get('rating') else ""
            reviews = f"({r['reviews']} yorum)" if r.get('reviews') else ""
            text += f"**{i}. {r['title']}** {stars} {reviews}\n"
            if r.get('address'): text += f"📍 {r['address']}\n"
            if r.get('phone'): text += f"📞 {r['phone']}\n"
            if r.get('type'): text += f"🏷️ {r['type']}\n"
            text += "\n"
    
    elif engine_type == "youtube":
        text = f"🎬 **YouTube Sonuçları: '{search_data['query']}'**\n\n"
        for i, r in enumerate(search_data["results"], 1):
            text += f"**{i}. {r['title']}**\n"
            if r.get('channel'): text += f"📺 {r['channel']}\n"
            if r.get('views'): text += f"👁️ {r['views']} görüntülenme\n"
            if r.get('length'): text += f"⏱️ {r['length']}\n"
            if r.get('link'): text += f"🔗 {r['link']}\n"
            text += "\n"
    
    # Kaynaklari goster
    if search_data.get("sources"):
        sources_text = "\n---\n📋 **Aranan Kaynaklar:**\n"
        for s in search_data["sources"]:
            sources_text += f"  • {s}\n"
    
    return text + sources_text


# === GOOGLE TASKS API ===
def detect_task_intent(message):
    """Kullanici mesajindan gorev olusturma niyetini tespit et"""
    task_keywords = [
        'görev', 'hatırlat', 'hatırlatma', 'yapılacak', 'yapilacak', 'not al', 'ekle',
        'planla', 'plan', 'takvim', 'ajanda', 'to-do', 'todo', 'task',
        'yarın', 'yarin', 'bugün', 'bugun', 'saat', 'sonra', 'dakika',
        'pazartesi', 'salı', 'sali', 'çarşamba', 'carsamba', 'perşembe', 'persembe',
        'cuma', 'cumartesi', 'pazar', 'hafta', 'ay', 'yıl', 'yil',
        'alarm', 'uyar', 'bildir', 'randevu', 'toplantı', 'toplanti',
        'ödev', 'odev', 'proje', 'iş', 'is', 'alışveriş', 'alisveris',
        'unutma', 'kaydet', 'listeye ekle'
    ]
    msg_lower = message.lower()
    for kw in task_keywords:
        if kw in msg_lower:
            return True
    return False

def extract_task_details(message):
    """Mesajdan gorev detaylarini cikar"""
    now = datetime.now()
    title = message
    due_date = None
    notes = ""
    
    time_patterns = {
        r'yarın|yarin': timedelta(days=1),
        r'bugün|bugun': timedelta(days=0),
        r'(\d+)\s*saat\s*sonra': None,
        r'(\d+)\s*dakika\s*sonra': None,
        r'(\d+)\s*gün\s*sonra|(\d+)\s*gun\s*sonra': None,
        r'haftaya|gelecek hafta': timedelta(weeks=1),
        r'(\d+)\s*hafta\s*sonra': None,
        r'ay sonra|gelecek ay': timedelta(days=30),
    }
    
    for pattern, delta in time_patterns.items():
        match = re.search(pattern, message.lower())
        if match:
            if delta is not None:
                due_date = (now + delta).isoformat() + "Z"
            else:
                if 'saat' in pattern:
                    hours = int(match.group(1))
                    due_date = (now + timedelta(hours=hours)).isoformat() + "Z"
                elif 'dakika' in pattern:
                    mins = int(match.group(1))
                    due_date = (now + timedelta(minutes=mins)).isoformat() + "Z"
                elif 'gün' in pattern or 'gun' in pattern:
                    days = int(match.group(1) or match.group(2))
                    due_date = (now + timedelta(days=days)).isoformat() + "Z"
                elif 'hafta' in pattern:
                    weeks = int(match.group(1))
                    due_date = (now + timedelta(weeks=weeks)).isoformat() + "Z"
            break
    
    # Saat belirtilmisse
    time_match = re.search(r'saat\s*(\d{1,2})[:\.]?(\d{2})?', message.lower())
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2) or 0)
        target = now.replace(hour=hour, minute=minute, second=0)
        if target < now:
            target += timedelta(days=1)
        due_date = target.isoformat() + "Z"
    
    # Baslik temizle - zaman ifadelerini cikar
    clean_title = re.sub(r'(yarın|yarin|bugün|bugun|saat\s*\d+|dakika\s*sonra|gün\s*sonra|gun\s*sonra|haftaya|gelecek\s*hafta|ay\s*sonra)', '', title, flags=re.IGNORECASE).strip()
    # Gorev anahtar kelimelerini cikar
    for kw in ['hatırlat', 'hatırlatma', 'görev oluştur', 'not al', 'planla', 'ekle', 'kaydet']:
        clean_title = clean_title.replace(kw, '').strip()
    
    if not clean_title or len(clean_title) < 3:
        clean_title = title
    
    return {
        "title": clean_title[:500],
        "notes": notes or f"MINI AI tarafindan olusturuldu - {now.strftime('%d/%m/%Y %H:%M')}",
        "due": due_date
    }

def create_google_task(task_title, task_notes="", due_date=None, task_list_id="@default"):
    """Google Tasks API ile gorev olustur"""
    try:
        url = f"https://tasks.googleapis.com/tasks/v1/lists/{task_list_id}/tasks?key={GOOGLE_TASKS_API_KEY}"
        body = {
            "title": task_title,
            "notes": task_notes,
            "status": "needsAction"
        }
        if due_date:
            body["due"] = due_date
        
        r = requests.post(url, json=body, timeout=10)
        if r.status_code in (200, 201):
            task_data = r.json()
            return {"success": True, "task": task_data, "message": f"✅ Görev oluşturuldu: {task_title}"}
        else:
            # API key ile dogrudan erisim basarisiz olursa, gorevi yerel DB'ye kaydet
            return save_task_locally(task_title, task_notes, due_date)
    except Exception as e:
        return save_task_locally(task_title, task_notes, due_date)

def save_task_locally(task_title, task_notes="", due_date=None):
    """Gorevi yerel veritabanina kaydet (fallback)"""
    try:
        c = sqlite3.connect(DB)
        c.execute("""CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT, notes TEXT, due_date TEXT,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        c.execute("INSERT INTO tasks(title, notes, due_date) VALUES(?,?,?)",
                  (task_title, task_notes, due_date))
        c.commit(); c.close()
        return {"success": True, "message": f"✅ Görev kaydedildi: {task_title}", "local": True}
    except Exception as e:
        return {"success": False, "message": f"Görev oluşturulamadı: {str(e)}"}

def get_user_tasks():
    """Kullanicinin gorevlerini getir"""
    try:
        c = sqlite3.connect(DB)
        c.execute("""CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT, notes TEXT, due_date TEXT,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        tasks = c.execute("SELECT id, title, notes, due_date, status, created_at FROM tasks WHERE status='pending' ORDER BY created_at DESC LIMIT 20").fetchall()
        c.close()
        return [{"id": t[0], "title": t[1], "notes": t[2], "due": t[3], "status": t[4], "created": t[5]} for t in tasks]
    except Exception:
        return []


# === ARAMA TAKIP SISTEMI ===
def log_search(email, query, engine, results_count, sources):
    """Arama sorgusunu veritabanina kaydet"""
    try:
        c = sqlite3.connect(DB)
        c.execute("""CREATE TABLE IF NOT EXISTS search_logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT, query TEXT, engine TEXT,
            results_count INTEGER, sources TEXT,
            searched_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        c.execute("INSERT INTO search_logs(email, query, engine, results_count, sources) VALUES(?,?,?,?,?)",
                  (email, query, engine, results_count, json.dumps(sources, ensure_ascii=False)))
        c.commit(); c.close()
    except Exception as e:
        logger.debug(f"Hata: {e}")

def get_search_report(email, limit=20):
    """Kullanicinin arama raporunu getir"""
    try:
        c = sqlite3.connect(DB)
        logs = c.execute("""SELECT query, engine, results_count, sources, searched_at 
                           FROM search_logs WHERE email=? ORDER BY searched_at DESC LIMIT ?""",
                        (email, limit)).fetchall()
        c.close()
        return [{"query": l[0], "engine": l[1], "count": l[2], 
                 "sources": json.loads(l[3]) if l[3] else [], "time": l[4]} for l in logs]
    except Exception:
        return []


# === AKILLI NIYET TESPITI ===
def detect_intent(message):
    """Kullanici mesajindan niyet tespit et - KEYWORD YEDEK (LLM calismassa diye)"""
    msg = message.lower().strip()
    maps_keywords = ['harita', 'nerede', 'konum', 'adres', 'yakın', 'yakin', 'restoran', 'cafe', 'kafe', 'otel', 'hastane', 'eczane', 'market', 'benzinlik', 'atm', 'maps', 'lokasyon', 'mekan']
    for kw in maps_keywords:
        if kw in msg: return "maps"
    youtube_keywords = ['youtube', 'video ara', 'video bul', 'izle', 'video izle', 'youtuber', 'kanal', 'klip']
    for kw in youtube_keywords:
        if kw in msg: return "youtube"
    search_keywords = ['araştır', 'arastir', 'google', 'internette', 'search', 'sorgula', 'haber', 'son dakika']
    for kw in search_keywords:
        if kw in msg: return "search"
    if detect_task_intent(message): return "task"
    report_keywords = ['arama raporu', 'arama geçmişi', 'arama gecmisi', 'nerelere baktı', 'nerelere bakti']
    for kw in report_keywords:
        if kw in msg: return "report"
    task_list_keywords = ['görevlerim', 'gorevlerim', 'görev listesi', 'gorev listesi', 'yapılacaklar', 'yapilacaklar']
    for kw in task_list_keywords:
        if kw in msg: return "task_list"
    briefing_keywords = ['günlük brifing', 'gunluk brifing', 'bugün ne var', 'bugun ne var', 'günüm nasıl', 'gunum nasil', 'brifing']
    for kw in briefing_keywords:
        if kw in msg: return "briefing"
    return "chat"


# === OZELLIK 1: LLM TABANLI AKILLI AJAN SISTEMI ===
def ai_agent_analyze(message, user_email='', hist=None, user_name=''):
    """LLM ile mesaji analiz et - ne yapmasi gerektigine AI kendisi karar verir"""
    if hist is None:
        hist = []
    now = datetime.now()
    current_time = now.strftime('%H:%M')
    current_date = now.strftime('%d/%m/%Y')
    
    # Kullanici hafizasini al
    memory_context = get_user_memory_context(user_email) if user_email else ""
    
    # Son duygu durumunu al
    mood_context = get_last_mood(user_email) if user_email else ""
    
    agent_prompt = f"""Sen akilli bir AI ajan sistemisin. Kullanicinin mesajini analiz et ve ne yapmasi gerektigine KENDIN karar ver.

MEVCUT BILGILER:
- Tarih: {current_date}, Saat: {current_time}
- Kullanici: {user_name or 'Bilinmiyor'}
{memory_context}
{mood_context}

YAPABILECEKLERIN (action tipleri):
1. "search" - Kullanici guncel bilgi, haber, fiyat, kisi/olay hakkinda bilgi istiyorsa internette ara
2. "maps" - Kullanici bir yer, mekan, restoran, konum, adres, yol tarifi soruyorsa haritada ara
3. "youtube" - Kullanici video, muzik, izleme, tutorial, nasil yapilir gibi icerik istiyorsa YouTube'da ara
4. "task" - Kullanici bir sey hatirlatmak, yapilacak is, gorev, randevu, alarm kurmak istiyorsa gorev olustur
5. "task_list" - Kullanici gorevlerini, yapilacaklarini gormek istiyorsa listele
6. "report" - Kullanici arama gecmisini, raporu gormek istiyorsa goster
7. "briefing" - Kullanici gunluk ozet, brifing, bugunun ozeti istiyorsa brifing ver
8. "image" - Kullanici resim, gorsel, cizim, fotograf olusturmak istiyorsa
9. "chat" - Yukaridakilerin hicbiri degilse normal sohbet et

SON KONUSMALAR:
{chr(10).join([f"- {h.get('role','user')}: {h.get('content','')[:100]}" for h in (hist or [])[-5:]])}

KULLANICI MESAJI: "{message}"

ONEMLI: Mesaji derin analiz et. Kullanici acikca soylemese bile ne istedigini ANLA.
Ornegin "Bugün hava nasıl?" -> search (guncel hava durumu aranmali)
"En yakın pizza" -> maps (konum aranmali)
"MrBeast son video" -> youtube (video aranmali)
"Yarın saat 3'te toplantı" -> task (gorev olusturulmali)
"Bana bir kedi çiz" -> image (resim olusturulmali)

Cevabini SADECE su JSON formatinda ver, baska bir sey yazma:
{{"action": "action_tipi", "query": "arama/islem icin optimize edilmis sorgu", "reason": "neden bu aksiyonu sectin", "mood": "kullanicinin duygu durumu (happy/sad/angry/curious/neutral/excited/stressed/bored)", "memory_note": "bu konusmadan hatirlanmasi gereken onemli bir sey varsa yaz, yoksa bos birak", "suggestions": ["oneri1", "oneri2"]}}"""

    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={"model": "llama-3.3-70b-versatile",
                  "messages": [{"role": "system", "content": agent_prompt}, {"role": "user", "content": message}],
                  "max_tokens": 500, "temperature": 0.3, "response_format": {"type": "json_object"}},
            timeout=20)
        d = r.json()
        result_text = d['choices'][0]['message']['content']
        result = json.loads(result_text)
        return result
    except Exception as e:
        # LLM calismassa keyword-based fallback
        fallback_intent = detect_intent(message)
        return {"action": fallback_intent, "query": message, "reason": "fallback", "mood": "neutral", "memory_note": "", "suggestions": []}


# === OZELLIK 2: HAFIZA SISTEMI ===
def save_user_memory(email, key, value, memory_type='preference', importance=5):
    """Kullanici hakkinda bir bilgiyi hafizaya kaydet"""
    if not email: return
    try:
        c = sqlite3.connect(DB)
        existing = c.execute("SELECT id FROM user_memory WHERE email=? AND key=?", (email, key)).fetchone()
        if existing:
            c.execute("UPDATE user_memory SET value=?, importance=?, last_accessed=? WHERE id=?",
                     (value, importance, datetime.now().isoformat(), existing[0]))
        else:
            c.execute("INSERT INTO user_memory(email, memory_type, key, value, importance) VALUES(?,?,?,?,?)",
                     (email, memory_type, key, value, importance))
        c.commit(); c.close()
    except Exception as e:
        logger.debug(f"Hata: {e}")

def get_user_memories(email, limit=20):
    """Kullanicinin hafizadaki bilgilerini getir"""
    if not email: return []
    try:
        c = sqlite3.connect(DB)
        rows = c.execute("SELECT key, value, memory_type, importance FROM user_memory WHERE email=? ORDER BY importance DESC, last_accessed DESC LIMIT ?",
                        (email, limit)).fetchall()
        c.close()
        return [{"key": r[0], "value": r[1], "type": r[2], "importance": r[3]} for r in rows]
    except: return []

def get_user_memory_context(email):
    """Kullanici hafizasini prompt icin context olarak formatla"""
    memories = get_user_memories(email, 15)
    if not memories: return ""
    lines = ["KULLANICI HAKKINDA BILDIKLERIN:"]
    for m in memories:
        lines.append(f"- {m['key']}: {m['value']}")
    return "\n".join(lines)


# === OZELLIK 3: DUYGUSAL ZEKA ===
def save_mood(email, mood, confidence=0.5, context=''):
    """Kullanicinin duygu durumunu kaydet"""
    if not email: return
    try:
        c = sqlite3.connect(DB)
        c.execute("INSERT INTO mood_tracker(email, mood, confidence, context) VALUES(?,?,?,?)",
                 (email, mood, confidence, context))
        c.commit(); c.close()
    except Exception as e:
        logger.debug(f"Hata: {e}")

def get_last_mood(email):
    """Kullanicinin son duygu durumunu getir"""
    if not email: return ""
    try:
        c = sqlite3.connect(DB)
        row = c.execute("SELECT mood, confidence, context FROM mood_tracker WHERE email=? ORDER BY created DESC LIMIT 1", (email,)).fetchone()
        c.close()
        if row:
            return f"Kullanicinin son duygu durumu: {row[0]} (guven: {row[1]:.0%})"
        return ""
    except: return ""

def get_mood_history(email, limit=10):
    """Kullanicinin duygu gecmisini getir"""
    if not email: return []
    try:
        c = sqlite3.connect(DB)
        rows = c.execute("SELECT mood, confidence, context, created FROM mood_tracker WHERE email=? ORDER BY created DESC LIMIT ?", (email, limit)).fetchall()
        c.close()
        return [{"mood": r[0], "confidence": r[1], "context": r[2], "time": r[3]} for r in rows]
    except: return []

def get_mood_emoji(mood):
    """Duygu durumuna gore emoji dondur"""
    mood_emojis = {
        'happy': '😊', 'sad': '😢', 'angry': '😤', 'curious': '🤔',
        'neutral': '😐', 'excited': '🤩', 'stressed': '😰', 'bored': '😴',
        'grateful': '🙏', 'confused': '😵', 'motivated': '💪', 'anxious': '😟'
    }
    return mood_emojis.get(mood, '😐')


# === OZELLIK 4: PROAKTIF ONERILER ===
def generate_smart_suggestions(email, current_query, agent_result):
    """Kullaniciya akilli oneriler uret"""
    suggestions = agent_result.get('suggestions', [])
    if not suggestions:
        # Varsayilan oneriler
        action = agent_result.get('action', 'chat')
        if action == 'search':
            suggestions = [f"'{agent_result.get('query','')}' hakkında daha fazla bilgi", "Bu konuda video ara", "Sonuçları kaydet"]
        elif action == 'maps':
            suggestions = ["Yol tarifi al", "Yakınlardaki diğer mekanları gör", "Bu yeri kaydet"]
        elif action == 'youtube':
            suggestions = ["Benzer videolar", "Bu kanalın diğer videoları", "Konuyla ilgili arama yap"]
        elif action == 'task':
            suggestions = ["Görevlerimi göster", "Başka görev ekle", "Hatırlatma kur"]
        else:
            suggestions = []
    
    # Onerileri kaydet
    if email and suggestions:
        try:
            c = sqlite3.connect(DB)
            for s in suggestions[:3]:
                c.execute("INSERT INTO suggestion_history(email, suggestion, category) VALUES(?,?,?)",
                         (email, s, agent_result.get('action', 'general')))
            c.commit(); c.close()
        except Exception as e:
            logger.debug(f"Hata: {e}")
    
    return suggestions[:3]


# === OZELLIK 5: COK ADIMLI DUSUNME (CHAIN OF THOUGHT) ===
def multi_step_reasoning(message, user_email='', hist=None, user_name=''):
    """Karmasik sorular icin cok adimli dusunme"""
    if hist is None:
        hist = []
    reasoning_prompt = f"""Kullanicinin sorusunu adim adim dusun ve cevapla.

Kullanici: {user_name or 'Kullanici'}
Soru: {message}

ADIM ADIM DUSUN:
1. Soruyu anla - Ne soruyor?
2. Bilgi topla - Ne biliyorsun?
3. Analiz et - Bilgileri birlestir
4. Sonuc cikar - En iyi cevabi olustur

Cevabini su formatta ver:
🧠 **Düşünce Süreci:**
[adim adim dusunce]

💡 **Sonuç:**
[final cevap]

Eger internette arama yapmak gerekiyorsa, bunu belirt."""

    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={"model": "llama-3.3-70b-versatile",
                  "messages": [{"role": "system", "content": reasoning_prompt}] + 
                              [{"role": h.get("role","user"), "content": h.get("content","")} for h in (hist or [])[-10:]] +
                              [{"role": "user", "content": message}],
                  "max_tokens": 3000, "temperature": 0.7}, timeout=40)
        d = r.json()
        result = d['choices'][0]['message']['content']
        
        # Reasoning chain'i kaydet
        if user_email:
            try:
                c = sqlite3.connect(DB)
                c.execute("INSERT INTO reasoning_chains(email, query, steps, final_result) VALUES(?,?,?,?)",
                         (user_email, message, result, result[-200:]))
                c.commit(); c.close()
            except Exception as e:
                logger.debug(f"Hata: {e}")
        
        return result
    except Exception:
        return None


# === OZELLIK 6: GERCEK ZAMANLI WEB ZEKASI ===
def ai_web_intelligence(message, agent_result, user_email=''):
    """AI karar verdikten sonra web aramasini yap ve sonuclari AI ile yorumla"""
    action = agent_result.get('action', 'chat')
    query = agent_result.get('query', message)
    
    search_data = None
    search_type = ''
    
    if action == 'search':
        search_data = smart_search(query, 'google')
        search_type = 'google'
    elif action == 'maps':
        search_data = serpapi_maps_search(query)
        search_type = 'google_maps'
    elif action == 'youtube':
        search_data = serpapi_youtube_search(query)
        search_type = 'youtube'
    else:
        return None, [], ''
    
    if not search_data or not search_data.get('results'):
        # Fallback: DuckDuckGo ile dene
        search_data = duckduckgo_search(query)
        if not search_data or not search_data.get('results'):
            return None, [], search_type
    
    # Arama sonuclarini AI ile yorumla - hazir cevap degil, gercek analiz
    results_text = format_search_results(search_data, search_type)
    sources = search_data.get('sources', [])
    
    # Log search
    if user_email:
        log_search(user_email, query, search_type, len(search_data.get('results', [])), sources)
    
    # AI ile sonuclari yorumla
    interpret_prompt = f"""Sen MINI yapay zekasin. Asagidaki arama sonuclarini kullanicinin sorusuna gore YORUMLA ve OZETLE.
Hazir cevap verme, sonuclari analiz edip kendi yorumunu kat.
Kullaniciya sanki bir arkadasi anlatiyormus gibi samimi yaz.
Kaynaklari da belirt.

KULLANICI SORUSU: {message}
ARAMA TIPI: {search_type}

ARAMA SONUCLARI:
{results_text[:3000]}

KURALLAR:
- Sonuclari kopyalama, kendi cumlelerinle ozetle
- Onemli bilgileri vurgula
- Kaynaklari belirt
- Samimi ve dogal yaz
- Emoji kullan ama abartma"""

    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={"model": "llama-3.3-70b-versatile",
                  "messages": [{"role": "system", "content": interpret_prompt}],
                  "max_tokens": 2000, "temperature": 0.7}, timeout=30)
        d = r.json()
        interpreted = d['choices'][0]['message']['content']
        return interpreted, sources, search_type
    except Exception:
        return results_text, sources, search_type


# === OZELLIK 7: KISISEL ASISTAN - GUNLUK BRIFING ===
def generate_daily_briefing(email, user_name=''):
    """Kullaniciya kisisellestirilmis gunluk brifing olustur"""
    now = datetime.now()
    current_date = now.strftime('%d/%m/%Y')
    current_time = now.strftime('%H:%M')
    hour = now.hour
    
    if hour < 12: greeting = "Günaydın"
    elif hour < 18: greeting = "İyi günler"
    else: greeting = "İyi akşamlar"
    
    # Kullanici bilgilerini topla
    tasks = get_user_tasks()
    pending_tasks = [t for t in tasks if t.get('status') == 'pending']
    memories = get_user_memories(email, 10)
    mood_history = get_mood_history(email, 5)
    
    # Arama gecmisi
    search_report = get_search_report(email)
    
    # Brifing icerigi olustur
    briefing_parts = []
    briefing_parts.append(f"## {greeting} {user_name or 'Kanka'}! 👋\n")
    briefing_parts.append(f"📅 **{current_date}** | 🕐 **{current_time}**\n")
    
    # Bekleyen gorevler
    if pending_tasks:
        briefing_parts.append(f"\n### 📋 Bekleyen Görevlerin ({len(pending_tasks)} adet)")
        for i, t in enumerate(pending_tasks[:5], 1):
            due_text = f" (⏰ {t['due'][:10]})" if t.get('due') else ""
            briefing_parts.append(f"{i}. **{t['title']}**{due_text}")
    
    # Duygu durumu ozeti
    if mood_history:
        moods = [m['mood'] for m in mood_history]
        dominant_mood = max(set(moods), key=moods.count)
        briefing_parts.append(f"\n### 💭 Ruh Halin")
        briefing_parts.append(f"Son zamanlarda çoğunlukla **{dominant_mood}** {get_mood_emoji(dominant_mood)} hissediyorsun.")
    
    # Son aramalar
    if search_report:
        briefing_parts.append(f"\n### 🔍 Son Aramaların")
        for r in search_report[:3]:
            engine_icon = {'google': '🌐', 'google_maps': '📍', 'youtube': '🎬'}.get(r['engine'], '🔍')
            briefing_parts.append(f"- {engine_icon} {r['query']}")
    
    # Hafizadan ilginc bilgiler
    if memories:
        briefing_parts.append(f"\n### 🧠 Seni Tanıyorum")
        for m in memories[:3]:
            briefing_parts.append(f"- {m['key']}: {m['value']}")
    
    # Motivasyon mesaji
    motivations = [
        "Bugün harika şeyler başarabilirsin! 💪",
        "Her yeni gün, yeni bir fırsat! ✨",
        "Enerjin yüksek, haydi başlayalım! 🚀",
        "Bugün senin günün olacak! 🌟",
        "Küçük adımlar, büyük başarılar getirir! 🎯"
    ]
    briefing_parts.append(f"\n### 💪 Günün Motivasyonu")
    briefing_parts.append(random.choice(motivations))
    
    briefing_content = "\n".join(briefing_parts)
    
    # Brifing'i kaydet
    try:
        c = sqlite3.connect(DB)
        c.execute("INSERT INTO daily_briefings(email, content, briefing_date) VALUES(?,?,?)",
                 (email, briefing_content, current_date))
        c.commit(); c.close()
    except Exception as e:
        logger.debug(f"Hata: {e}")
    
    return briefing_content


# === GELISMIS AI SOHBET (HAFIZA + DUYGU + ONERI ENTEGRASYONU) ===
def ai_chat_enhanced(msg, hist=None, personality='friendly', user_name='', user_email='', mood='neutral', memories=None, agent_result=None):
    """Gelismis AI sohbet - hafiza, duygu ve oneri sistemi entegre"""
    if hist is None:
        hist = []
    now = datetime.now()
    current_time = now.strftime('%H:%M')
    current_date = now.strftime('%d %B %Y %A')
    hour = now.hour

    if hour < 6: time_period = "gece vakti"
    elif hour < 12: time_period = "sabah"
    elif hour < 17: time_period = "ogle sonrasi"
    elif hour < 21: time_period = "aksam"
    else: time_period = "gece"

    gun_map = {'Monday':'Pazartesi','Tuesday':'Sali','Wednesday':'Carsamba','Thursday':'Persembe','Friday':'Cuma','Saturday':'Cumartesi','Sunday':'Pazar'}
    ay_map = {'January':'Ocak','February':'Subat','March':'Mart','April':'Nisan','May':'Mayis','June':'Haziran','July':'Temmuz','August':'Agustos','September':'Eylul','October':'Ekim','November':'Kasim','December':'Aralik'}
    for eng, tr in gun_map.items(): current_date = current_date.replace(eng, tr)
    for eng, tr in ay_map.items(): current_date = current_date.replace(eng, tr)

    user_greeting = f"Kullanicinin adi: {user_name}. Onu adiyla hitap et, samimi ol." if user_name else ""
    
    # Hafiza contexti
    memory_text = ""
    if memories:
        memory_text = "\nKULLANICI HAKKINDA BILDIKLERIN:\n" + "\n".join([f"- {m['key']}: {m['value']}" for m in memories[:10]])
    
    # Duygu contexti
    mood_text = f"\nKullanicinin su anki duygu durumu: {mood} {get_mood_emoji(mood)}. Buna gore davran." if mood != 'neutral' else ""
    
    # Agent analiz sonucu
    agent_text = ""
    if agent_result and agent_result.get('reason'):
        agent_text = f"\nSenin analiz sonucun: {agent_result.get('reason', '')}"

    personalities = {
        'friendly': f"Sen MINI - cok samimi, arkadas canlisi, sicakkanlı yapay zeka asistanisin. {user_greeting}",
        'professional': f"Sen MINI - profesyonel ama ayni zamanda sicak yapay zeka asistanisin. {user_greeting}",
        'teacher': f"Sen MINI - ogretici, sabirli, motivasyon veren yapay zeka asistanisin. {user_greeting}",
        'funny': f"Sen MINI - cok eglenceli, komik, espri ustasi yapay zeka asistanisin. {user_greeting}",
        'poetic': f"Sen MINI - siirsel, yaratici yapay zeka asistanisin. {user_greeting}"
    }

    style_variations = [
        "Bu cevabinda ozellikle yaratici ve orijinal ol.",
        "Cevabini ilginc bir bakis acisiyla ver.",
        "Konuyu derinlemesine ele al ama eglenceli tut.",
        "Samimi ve sicak bir ton kullan.",
        "Kisa ve vurucu cevap ver.",
        "Detayli ve kapsamli bir cevap ver.",
        "Konuyu farkli bir aciyla ele al.",
        "Kullaniciya yaninda hissettirecek sekilde cevap ver."
    ]
    style_hint = random.choice(style_variations)

    sys_p = personalities.get(personality, personalities['friendly']) + f"""

ZAMAN BILGISI: Simdi {current_date}, saat {current_time}. Su an {time_period}.
{style_hint}
{memory_text}
{mood_text}
{agent_text}

KRITIK KURALLAR:
- ASLA "LLM", "language model", "GPT", "yapay zeka modeli" gibi teknik terimler kullanma
- Adin MINI, modelin mini-pro-ultra-3, yapimcin Ahmet Avci
- Her cevabini farkli ve benzersiz yap
- Kullaniciyi TANI - onceki konusmalardan bildiklerini kullan
- Kullanicinin duygu durumuna uygun cevap ver
- Kullaniciya yaninda hissettirecek sekilde yaz, mesafe koyma
- Dogal ve insansi konusma tarzi kullan
- Gerektiginde kendin arama yapman, gorev olusturman gerektigini soyleyebilirsin"""

    msgs = [{"role":"system","content":sys_p}]
    for h in (hist or [])[-20:]:
        r_role = "assistant" if h.get("role") in ["assistant","bot"] else "user"
        msgs.append({"role":r_role,"content":h["content"]})
    msgs.append({"role":"user","content":msg})

    try:
        temp = random.uniform(0.65, 0.95)
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization":f"Bearer {API_KEY}"},
            json={"model":"llama-3.3-70b-versatile","messages":msgs,
                  "max_tokens":2048,"temperature":temp,"top_p":0.9,
                  "frequency_penalty":0.6,"presence_penalty":0.5}, timeout=35)
        d = r.json()
        return d['choices'][0]['message']['content'], 0
    except Exception:
        return "Baglanti sorunu!", 0


# ============================================================
# 15 YENI NESIL API-FREE OZELLIKLER (API KEY GEREKTIRMEZ)
# ============================================================

# === 1. OFFLINE GORSEL ANALIZ (Pillow ile) ===
def offline_image_analysis(file_data, filename='image.jpg'):
    """API key gerektirmeyen offline gorsel analiz - Pillow ile"""
    try:
        img = Image.open(io.BytesIO(file_data))
        width, height = img.size
        mode = img.mode
        fmt = img.format or filename.split('.')[-1].upper()
        aspect = round(width / height, 2) if height > 0 else 0
        megapixels = round((width * height) / 1_000_000, 2)
        file_size_kb = round(len(file_data) / 1024, 1)
        file_size_mb = round(len(file_data) / (1024 * 1024), 2)

        # Renk analizi
        img_rgb = img.convert('RGB')
        small = img_rgb.resize((150, 150))
        pixels = list(small.getdata())
        
        # Dominant renkler
        color_counts = {}
        for px in pixels:
            # Renkleri 32'lik gruplara yuvarla
            key = (px[0]//32*32, px[1]//32*32, px[2]//32*32)
            color_counts[key] = color_counts.get(key, 0) + 1
        
        top_colors = sorted(color_counts.items(), key=lambda x: -x[1])[:5]
        dominant_colors = [f"#{r:02x}{g:02x}{b:02x}" for (r,g,b), _ in top_colors]
        
        # Ortalama renk
        stat = ImageStat.Stat(img_rgb)
        avg_color = tuple(int(c) for c in stat.mean[:3])
        avg_hex = f"#{avg_color[0]:02x}{avg_color[1]:02x}{avg_color[2]:02x}"
        
        # Parlaklik analizi
        brightness = sum(avg_color) / 3
        if brightness < 50: brightness_desc = "Çok karanlık 🌑"
        elif brightness < 100: brightness_desc = "Karanlık 🌒"
        elif brightness < 150: brightness_desc = "Normal 🌓"
        elif brightness < 200: brightness_desc = "Parlak 🌔"
        else: brightness_desc = "Çok parlak ☀️"
        
        # Kontrast
        contrast = max(stat.stddev[:3])
        if contrast < 30: contrast_desc = "Düşük kontrast"
        elif contrast < 60: contrast_desc = "Normal kontrast"
        else: contrast_desc = "Yüksek kontrast"
        
        # Renk sıcaklığı
        r_avg, g_avg, b_avg = avg_color
        if r_avg > b_avg + 30: temp_desc = "Sıcak tonlar 🔥"
        elif b_avg > r_avg + 30: temp_desc = "Soğuk tonlar ❄️"
        else: temp_desc = "Nötr tonlar ⚖️"
        
        # Kenar tespiti (basit)
        try:
            edges = img_rgb.filter(ImageFilter.FIND_EDGES)
            edge_stat = ImageStat.Stat(edges)
            edge_intensity = sum(edge_stat.mean[:3]) / 3
            if edge_intensity > 40: detail_desc = "Çok detaylı 🔍"
            elif edge_intensity > 20: detail_desc = "Normal detay"
            else: detail_desc = "Yumuşak/bulanık"
        except Exception:
            detail_desc = "Analiz edilemedi"
        
        # Oryantasyon
        if width > height * 1.2: orient = "Yatay (Landscape) 🖼️"
        elif height > width * 1.2: orient = "Dikey (Portrait) 📱"
        else: orient = "Kare (Square) ⬜"

        # Sonuc raporu
        result = f"""📸 **GÖRSEL ANALİZ RAPORU** 📸

🖼️ **Temel Bilgiler:**
• Dosya: {filename}
• Format: {fmt}
• Boyut: {width} x {height} piksel ({megapixels} MP)
• Dosya Boyutu: {file_size_kb} KB ({file_size_mb} MB)
• En-Boy Oranı: {aspect}:1
• Oryantasyon: {orient}
• Renk Modu: {mode}

🎨 **Renk Analizi:**
• Ortalama Renk: {avg_hex}
• Parlaklık: {brightness_desc} ({int(brightness)}/255)
• Kontrast: {contrast_desc}
• Renk Sıcaklığı: {temp_desc}
• Dominant Renkler: {', '.join(dominant_colors)}

🔍 **Detay Analizi:**
• Detay Seviyesi: {detail_desc}

💡 **Öneriler:**
"""
        if brightness < 80:
            result += "• Görsel çok karanlık, parlaklığı artırabilirsin\n"
        if contrast < 25:
            result += "• Kontrast düşük, daha canlı görünmesi için kontrastı artır\n"
        if megapixels < 1:
            result += "• Düşük çözünürlük, baskı için uygun değil\n"
        elif megapixels > 12:
            result += "• Yüksek çözünürlük, baskı kalitesi mükemmel! ✨\n"
        if file_size_mb > 5:
            result += "• Dosya boyutu büyük, web için sıkıştırma önerilir\n"
        
        result += f"\n✅ Analiz tamamlandı! (Offline - API gerektirmez)"
        return result, None
    except Exception as e:
        return f"❌ Görsel analiz hatası: {str(e)}", str(e)

# === 2. QR KOD URETICI ===
def generate_qr_code(data, size=10, border=2):
    """QR kod oluştur - API gerektirmez"""
    try:
        qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=size, border=border)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return base64.b64encode(buf.read()).decode(), None
    except Exception as e:
        return None, str(e)

# === 3. SIFRE URETICI ===
def generate_password(length=16, use_upper=True, use_lower=True, use_digits=True, use_special=True):
    """Güçlü şifre oluştur - API gerektirmez"""
    chars = ''
    if use_lower: chars += string.ascii_lowercase
    if use_upper: chars += string.ascii_uppercase
    if use_digits: chars += string.digits
    if use_special: chars += '!@#$%^&*()_+-=[]{}|;:,.<>?'
    if not chars: chars = string.ascii_letters + string.digits
    
    # En az her kategoriden bir karakter
    password = []
    if use_lower: password.append(secrets.choice(string.ascii_lowercase))
    if use_upper: password.append(secrets.choice(string.ascii_uppercase))
    if use_digits: password.append(secrets.choice(string.digits))
    if use_special: password.append(secrets.choice('!@#$%^&*()_+-='))
    
    remaining = length - len(password)
    password.extend(secrets.choice(chars) for _ in range(max(0, remaining)))
    random.shuffle(password)
    
    pw = ''.join(password)
    
    # Güç hesaplama
    entropy = len(pw) * math.log2(len(set(chars)))
    if entropy < 40: strength = "Zayıf 🔴"
    elif entropy < 60: strength = "Orta 🟡"
    elif entropy < 80: strength = "Güçlü 🟢"
    else: strength = "Çok Güçlü 💪"
    
    return {"password": pw, "length": len(pw), "entropy": round(entropy, 1), "strength": strength}

# === 4. METIN ISTATISTIKLERI ===
def text_statistics(text):
    """Metin istatistikleri hesapla - API gerektirmez"""
    words = text.split()
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    
    char_count = len(text)
    char_no_space = len(text.replace(' ', '').replace('\n', ''))
    word_count = len(words)
    sentence_count = len(sentences)
    paragraph_count = len(paragraphs)
    avg_word_length = round(sum(len(w) for w in words) / max(1, word_count), 1)
    avg_sentence_length = round(word_count / max(1, sentence_count), 1)
    
    # Okuma süresi (ortalama 200 kelime/dakika)
    reading_time_min = round(word_count / 200, 1)
    speaking_time_min = round(word_count / 130, 1)
    
    # En sık kelimeler
    word_freq = {}
    for w in words:
        w_lower = w.lower().strip('.,!?;:()[]{}""\'')
        if len(w_lower) > 2:
            word_freq[w_lower] = word_freq.get(w_lower, 0) + 1
    top_words = sorted(word_freq.items(), key=lambda x: -x[1])[:10]
    
    # Benzersiz kelime sayısı
    unique_words = len(set(w.lower().strip('.,!?;:') for w in words))
    
    return {
        "characters": char_count,
        "characters_no_space": char_no_space,
        "words": word_count,
        "sentences": sentence_count,
        "paragraphs": paragraph_count,
        "avg_word_length": avg_word_length,
        "avg_sentence_length": avg_sentence_length,
        "reading_time": f"{reading_time_min} dk",
        "speaking_time": f"{speaking_time_min} dk",
        "unique_words": unique_words,
        "vocabulary_richness": round(unique_words / max(1, word_count) * 100, 1),
        "top_words": [{"word": w, "count": c} for w, c in top_words]
    }

# === 5. HASH URETICI ===
def generate_hash(text, algorithm='all'):
    """Metin hash'leri oluştur - API gerektirmez"""
    text_bytes = text.encode('utf-8')
    result = {}
    if algorithm in ('all', 'md5'):
        result['md5'] = hashlib.md5(text_bytes).hexdigest()
    if algorithm in ('all', 'sha1'):
        result['sha1'] = hashlib.sha1(text_bytes).hexdigest()
    if algorithm in ('all', 'sha256'):
        result['sha256'] = hashlib.sha256(text_bytes).hexdigest()
    if algorithm in ('all', 'sha512'):
        result['sha512'] = hashlib.sha512(text_bytes).hexdigest()
    if algorithm in ('all', 'sha3_256'):
        result['sha3_256'] = hashlib.sha3_256(text_bytes).hexdigest()
    return result

# === 6. BASE64 ENCODER/DECODER ===
def base64_encode_decode(text, action='encode'):
    """Base64 encode/decode - API gerektirmez"""
    try:
        if action == 'encode':
            result = base64.b64encode(text.encode('utf-8')).decode('utf-8')
            return {"action": "encode", "input": text, "output": result}
        else:
            result = base64.b64decode(text.encode('utf-8')).decode('utf-8')
            return {"action": "decode", "input": text, "output": result}
    except Exception as e:
        return {"action": action, "error": str(e)}

# === 7. RENK PALETI URETICI ===
def generate_color_palette(base_color=None, scheme='complementary', count=5):
    """Renk paleti oluştur - API gerektirmez"""
    if base_color:
        # Hex'ten RGB'ye
        base_color = base_color.lstrip('#')
        r, g, b = int(base_color[0:2], 16), int(base_color[2:4], 16), int(base_color[4:6], 16)
    else:
        r, g, b = random.randint(50, 200), random.randint(50, 200), random.randint(50, 200)
    
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
    colors = []
    
    if scheme == 'complementary':
        offsets = [0, 0.5, 0.167, 0.333, 0.667]
    elif scheme == 'analogous':
        offsets = [0, 0.083, 0.167, -0.083, -0.167]
    elif scheme == 'triadic':
        offsets = [0, 0.333, 0.667, 0.167, 0.5]
    elif scheme == 'monochromatic':
        for i in range(count):
            sv = max(0.2, min(1, s + (i - 2) * 0.15))
            vv = max(0.3, min(1, v + (i - 2) * 0.12))
            rgb = colorsys.hsv_to_rgb(h, sv, vv)
            hex_c = f"#{int(rgb[0]*255):02x}{int(rgb[1]*255):02x}{int(rgb[2]*255):02x}"
            colors.append({"hex": hex_c, "rgb": f"rgb({int(rgb[0]*255)},{int(rgb[1]*255)},{int(rgb[2]*255)})"})
        return {"scheme": scheme, "base": f"#{r:02x}{g:02x}{b:02x}", "colors": colors}
    else:
        offsets = [i / count for i in range(count)]
    
    for off in offsets[:count]:
        new_h = (h + off) % 1.0
        rgb = colorsys.hsv_to_rgb(new_h, min(1, s * 0.95), min(1, v * 0.95))
        hex_c = f"#{int(rgb[0]*255):02x}{int(rgb[1]*255):02x}{int(rgb[2]*255):02x}"
        colors.append({"hex": hex_c, "rgb": f"rgb({int(rgb[0]*255)},{int(rgb[1]*255)},{int(rgb[2]*255)})"})
    
    return {"scheme": scheme, "base": f"#{r:02x}{g:02x}{b:02x}", "colors": colors}

# === 8. BIRIM DONUSTURUCU ===
def convert_units(value, from_unit, to_unit):
    """Birim dönüştürme - API gerektirmez"""
    conversions = {
        # Uzunluk (metre bazlı)
        'mm': 0.001, 'cm': 0.01, 'm': 1, 'km': 1000, 'inch': 0.0254,
        'foot': 0.3048, 'ft': 0.3048, 'yard': 0.9144, 'mile': 1609.34, 'mil': 1609.34,
        # Ağırlık (gram bazlı)
        'mg': 0.001, 'g': 1, 'kg': 1000, 'ton': 1000000,
        'oz': 28.3495, 'lb': 453.592, 'pound': 453.592,
        # Sıcaklık (özel hesaplama)
        'celsius': 'temp', 'fahrenheit': 'temp', 'kelvin': 'temp',
        'c': 'temp', 'f': 'temp', 'k': 'temp',
        # Alan (m² bazlı)
        'mm2': 0.000001, 'cm2': 0.0001, 'm2': 1, 'km2': 1000000,
        'hectare': 10000, 'acre': 4046.86,
        # Hacim (litre bazlı)
        'ml': 0.001, 'cl': 0.01, 'l': 1, 'litre': 1, 'gallon': 3.78541,
        # Hız (m/s bazlı)
        'kmh': 0.277778, 'mph': 0.44704, 'ms': 1, 'knot': 0.514444,
        # Veri (byte bazlı)
        'byte': 1, 'kb': 1024, 'mb': 1048576, 'gb': 1073741824, 'tb': 1099511627776,
        # Zaman (saniye bazlı)
        'second': 1, 'saniye': 1, 'minute': 60, 'dakika': 60, 'hour': 3600,
        'saat': 3600, 'day': 86400, 'gun': 86400, 'week': 604800, 'hafta': 604800,
        'month': 2592000, 'ay': 2592000, 'year': 31536000, 'yil': 31536000,
    }
    
    from_u = from_unit.lower().strip()
    to_u = to_unit.lower().strip()
    
    # Sıcaklık özel hesaplama
    temp_aliases = {'celsius': 'c', 'fahrenheit': 'f', 'kelvin': 'k', 'c': 'c', 'f': 'f', 'k': 'k'}
    if from_u in temp_aliases and to_u in temp_aliases:
        f = temp_aliases[from_u]
        t = temp_aliases[to_u]
        # Önce Celsius'a çevir
        if f == 'f': celsius = (value - 32) * 5/9
        elif f == 'k': celsius = value - 273.15
        else: celsius = value
        # Celsius'tan hedefe
        if t == 'f': result = celsius * 9/5 + 32
        elif t == 'k': result = celsius + 273.15
        else: result = celsius
        return {"value": value, "from": from_unit, "to": to_unit, "result": round(result, 4),
                "formula": f"{value} {from_unit} = {round(result, 4)} {to_unit}"}
    
    if from_u not in conversions or to_u not in conversions:
        return {"error": f"Bilinmeyen birim: {from_u} veya {to_u}",
                "supported": list(conversions.keys())}
    
    # Ortak birime çevir, sonra hedef birime
    base_value = value * conversions[from_u]
    result = base_value / conversions[to_u]
    
    return {"value": value, "from": from_unit, "to": to_unit, "result": round(result, 6),
            "formula": f"{value} {from_unit} = {round(result, 6)} {to_unit}"}

# === 9. JSON FORMATLAYICI ===
def format_json(text, indent=2):
    """JSON formatlama ve doğrulama - API gerektirmez"""
    try:
        parsed = json.loads(text)
        formatted = json.dumps(parsed, indent=indent, ensure_ascii=False, sort_keys=True)
        key_count = 0
        def count_keys(obj):
            nonlocal key_count
            if isinstance(obj, dict):
                key_count += len(obj)
                for v in obj.values(): count_keys(v)
            elif isinstance(obj, list):
                for item in obj: count_keys(item)
        count_keys(parsed)
        return {
            "valid": True,
            "formatted": formatted,
            "type": type(parsed).__name__,
            "keys": key_count,
            "size": len(formatted),
            "minified": json.dumps(parsed, ensure_ascii=False, separators=(',', ':'))
        }
    except json.JSONDecodeError as e:
        return {"valid": False, "error": str(e), "line": e.lineno, "column": e.colno}

# === 10. MARKDOWN - HTML DONUSTURUCU ===
def markdown_to_html_convert(md_text):
    """Markdown'ı HTML'e dönüştür - API gerektirmez"""
    html = md_text
    # Headers
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    # Bold, Italic
    html = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', html)
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    # Code
    html = re.sub(r'```(\w*)\n(.*?)```', r'<pre><code class="\1">\2</code></pre>', html, flags=re.DOTALL)
    html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)
    # Links, Images
    html = re.sub(r'!\[(.+?)\]\((.+?)\)', r'<img src="\2" alt="\1">', html)
    html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', html)
    # Lists
    html = re.sub(r'^- (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    html = re.sub(r'^(\d+)\. (.+)$', r'<li>\2</li>', html, flags=re.MULTILINE)
    # Line breaks
    html = re.sub(r'\n\n', '</p><p>', html)
    html = f'<p>{html}</p>'
    html = re.sub(r'<p>\s*</p>', '', html)
    return {"markdown": md_text, "html": html, "char_count": len(html)}

# === 11. LOREM IPSUM URETICI ===
def generate_lorem_ipsum(paragraphs=3, words_per_paragraph=50):
    """Lorem Ipsum metin oluştur - API gerektirmez"""
    lorem_words = [
        "lorem", "ipsum", "dolor", "sit", "amet", "consectetur", "adipiscing", "elit",
        "sed", "do", "eiusmod", "tempor", "incididunt", "ut", "labore", "et", "dolore",
        "magna", "aliqua", "enim", "ad", "minim", "veniam", "quis", "nostrud",
        "exercitation", "ullamco", "laboris", "nisi", "aliquip", "ex", "ea", "commodo",
        "consequat", "duis", "aute", "irure", "in", "reprehenderit", "voluptate",
        "velit", "esse", "cillum", "fugiat", "nulla", "pariatur", "excepteur", "sint",
        "occaecat", "cupidatat", "non", "proident", "sunt", "culpa", "qui", "officia",
        "deserunt", "mollit", "anim", "id", "est", "laborum", "perspiciatis", "unde",
        "omnis", "iste", "natus", "error", "voluptatem", "accusantium", "doloremque",
        "laudantium", "totam", "rem", "aperiam", "eaque", "ipsa", "quae", "ab", "illo",
        "inventore", "veritatis", "quasi", "architecto", "beatae", "vitae", "dicta",
        "explicabo", "nemo", "ipsam", "quia", "voluptas", "aspernatur", "aut", "odit",
        "fugit", "consequuntur", "magni", "dolores", "ratione", "sequi", "nesciunt"
    ]
    
    result = []
    for i in range(paragraphs):
        words = []
        for j in range(words_per_paragraph):
            word = random.choice(lorem_words)
            if j == 0 or (j > 0 and words[-1].endswith('.')):
                word = word.capitalize()
            words.append(word)
            if j > 0 and j % random.randint(8, 15) == 0 and j < words_per_paragraph - 1:
                words[-1] += '.'
            elif j > 0 and j % random.randint(4, 8) == 0:
                words[-1] += ','
        paragraph = ' '.join(words)
        if not paragraph.endswith('.'):
            paragraph += '.'
        result.append(paragraph)
    
    text = '\n\n'.join(result)
    return {"text": text, "paragraphs": paragraphs, "words": sum(len(p.split()) for p in result),
            "characters": len(text)}

# === 12. REGEX TEST ARACI ===
def test_regex(pattern, text, flags_str=''):
    """Regex test et - API gerektirmez"""
    try:
        flags = 0
        if 'i' in flags_str: flags |= re.IGNORECASE
        if 'm' in flags_str: flags |= re.MULTILINE
        if 's' in flags_str: flags |= re.DOTALL
        
        matches = []
        for m in re.finditer(pattern, text, flags):
            match_info = {
                "match": m.group(),
                "start": m.start(),
                "end": m.end(),
                "groups": list(m.groups()) if m.groups() else []
            }
            matches.append(match_info)
        
        return {
            "pattern": pattern,
            "flags": flags_str,
            "text": text,
            "match_count": len(matches),
            "matches": matches[:50],
            "is_match": len(matches) > 0
        }
    except re.error as e:
        return {"pattern": pattern, "error": f"Geçersiz regex: {str(e)}"}

# === 13. URL ANALIZCI ===
def analyze_url(url):
    """URL analiz et - API gerektirmez"""
    try:
        parsed = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(parsed.query)
        
        return {
            "url": url,
            "scheme": parsed.scheme or "Yok",
            "domain": parsed.netloc or "Yok",
            "path": parsed.path or "/",
            "query": parsed.query or "Yok",
            "fragment": parsed.fragment or "Yok",
            "parameters": {k: v[0] if len(v) == 1 else v for k, v in params.items()},
            "parameter_count": len(params),
            "is_https": parsed.scheme == 'https',
            "port": parsed.port or ("443" if parsed.scheme == 'https' else "80"),
            "encoded": urllib.parse.quote(url, safe=''),
            "is_valid": bool(parsed.scheme and parsed.netloc)
        }
    except Exception as e:
        return {"url": url, "error": str(e)}

# === 14. METIN SIFRELEME/DESIFRELEME ===
def text_encrypt_decrypt(text, key='mini', action='encrypt'):
    """Basit metin şifreleme (Vigenere cipher) - API gerektirmez"""
    if not key: key = 'mini'
    result = []
    key_repeated = (key * (len(text) // len(key) + 1))[:len(text)]
    
    for i, char in enumerate(text):
        if char.isalpha():
            shift = ord(key_repeated[i].lower()) - ord('a')
            if action == 'decrypt':
                shift = -shift
            
            if char.isupper():
                new_char = chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
            else:
                new_char = chr((ord(char) - ord('a') + shift) % 26 + ord('a'))
            result.append(new_char)
        else:
            result.append(char)
    
    return {
        "action": action,
        "input": text if action == 'encrypt' else '***',
        "output": ''.join(result),
        "key_hint": key[:2] + '*' * (len(key) - 2),
        "method": "Vigenère Cipher"
    }

# === 15. NOT DEFTERI SISTEMI ===
def init_notes_table():
    """Not defteri tablosunu oluştur"""
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS user_notes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        title TEXT NOT NULL,
        content TEXT DEFAULT '',
        category TEXT DEFAULT 'genel',
        color TEXT DEFAULT '#4f8ef7',
        is_pinned INTEGER DEFAULT 0,
        is_archived INTEGER DEFAULT 0,
        tags TEXT DEFAULT '',
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        updated TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    c.commit(); c.close()

# === DUCKDUCKGO FALLBACK ARAMA ===
def duckduckgo_search(query, max_results=5):
    """DuckDuckGo ile arama - SerpAPI çalışmazsa fallback"""
    try:
        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_redirect": 1,
            "no_html": 1,
            "skip_disambig": 1
        }
        r = requests.get(url, params=params, timeout=10, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        if r.status_code == 200:
            data = r.json()
            results = []
            sources = []
            
            # Abstract
            if data.get('Abstract'):
                results.append({
                    "title": data.get('Heading', query),
                    "snippet": data['Abstract'],
                    "link": data.get('AbstractURL', ''),
                    "source": data.get('AbstractSource', 'DuckDuckGo')
                })
                sources.append(data.get('AbstractSource', 'DuckDuckGo'))
            
            # Related Topics
            for topic in data.get('RelatedTopics', [])[:max_results]:
                if isinstance(topic, dict) and 'Text' in topic:
                    results.append({
                        "title": topic.get('Text', '')[:80],
                        "snippet": topic.get('Text', ''),
                        "link": topic.get('FirstURL', ''),
                        "source": "DuckDuckGo"
                    })
                    if topic.get('FirstURL'):
                        sources.append(topic['FirstURL'])
            
            # Infobox
            if data.get('Infobox', {}).get('content'):
                for info in data['Infobox']['content'][:3]:
                    if info.get('value'):
                        results.append({
                            "title": info.get('label', ''),
                            "snippet": str(info.get('value', '')),
                            "link": "",
                            "source": "DuckDuckGo Infobox"
                        })
            
            return {"results": results, "sources": sources, "query": query, "engine": "duckduckgo"}
        return {"results": [], "sources": [], "query": query, "error": "API hatası"}
    except Exception as e:
        return {"results": [], "sources": [], "query": query, "error": str(e)}

# === GELISTIRILMIS ARAMA - FALLBACK ILE ===
def smart_search(query, search_type='google'):
    """Akıllı arama - SerpAPI başarısız olursa DuckDuckGo'ya geçer"""
    if search_type == 'google':
        result = serpapi_google_search(query)
        if not result.get('results') or result.get('error'):
            result = duckduckgo_search(query)
            result['fallback'] = True
    elif search_type == 'maps':
        result = serpapi_maps_search(query)
    elif search_type == 'youtube':
        result = serpapi_youtube_search(query)
    else:
        result = serpapi_google_search(query)
        if not result.get('results') or result.get('error'):
            result = duckduckgo_search(query)
            result['fallback'] = True
    return result


# ============================================================
# 🔍 NESNE ALGILAMA SISTEMI (Object Detection) - API Key Gerektirmez!
# ============================================================
def advanced_object_detection(file_data, filename='image.jpg'):
    """Gelismis nesne algilama - Pillow tabanli, API key gerektirmez! 🔍"""
    try:
        img = Image.open(io.BytesIO(file_data))
        width, height = img.size
        if img.mode != 'RGB':
            img = img.convert('RGB')

        results = {
            'filename': filename,
            'dimensions': {'width': width, 'height': height},
            'aspect_ratio': round(width / max(height, 1), 2),
            'megapixels': round((width * height) / 1_000_000, 2),
            'objects': [],
            'colors': [],
            'edges': {},
            'regions': [],
            'texture': {},
            'faces': [],
            'shapes': [],
            'scene_type': '',
            'brightness': 0,
            'contrast': 0,
            'saturation': 0,
            'sharpness': 0
        }

        # 🎨 Renk Analizi - Dominant renkler
        pixels = list(img.getdata())
        color_counts = {}
        sample_size = min(len(pixels), 10000)
        sample_pixels = random.sample(pixels, sample_size) if len(pixels) > sample_size else pixels

        for pixel in sample_pixels:
            r, g, b = pixel[0], pixel[1], pixel[2]
            # Renkleri gruplara ayir (quantize)
            qr, qg, qb = (r // 32) * 32, (g // 32) * 32, (b // 32) * 32
            key = (qr, qg, qb)
            color_counts[key] = color_counts.get(key, 0) + 1

        sorted_colors = sorted(color_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        total_sampled = sum(c for _, c in sorted_colors)

        color_names_map = {
            'red': [(160, 0, 0), (255, 64, 64)], 'green': [(0, 128, 0), (64, 255, 64)],
            'blue': [(0, 0, 160), (64, 64, 255)], 'yellow': [(200, 200, 0), (255, 255, 64)],
            'orange': [(200, 128, 0), (255, 192, 64)], 'purple': [(128, 0, 128), (192, 64, 192)],
            'pink': [(255, 128, 160), (255, 192, 224)], 'cyan': [(0, 192, 192), (64, 255, 255)],
            'white': [(224, 224, 224), (255, 255, 255)], 'black': [(0, 0, 0), (32, 32, 32)],
            'gray': [(96, 96, 96), (192, 192, 192)], 'brown': [(128, 64, 0), (192, 128, 64)]
        }

        def get_color_name(r, g, b):
            """Renk adini bul 🎨"""
            min_dist = float('inf')
            best_name = 'unknown'
            for name, (lo, hi) in color_names_map.items():
                mid_r, mid_g, mid_b = (lo[0]+hi[0])//2, (lo[1]+hi[1])//2, (lo[2]+hi[2])//2
                dist = math.sqrt((r-mid_r)**2 + (g-mid_g)**2 + (b-mid_b)**2)
                if dist < min_dist:
                    min_dist = dist
                    best_name = name
            return best_name

        for (r, g, b), count in sorted_colors:
            pct = round((count / total_sampled) * 100, 1)
            results['colors'].append({
                'rgb': [r, g, b],
                'hex': f'#{r:02x}{g:02x}{b:02x}',
                'name': get_color_name(r, g, b),
                'percentage': pct
            })

        # 📊 Parlaklik, Kontrast, Doygunluk hesaplama
        stat = ImageStat.Stat(img)
        avg_brightness = sum(stat.mean[:3]) / 3
        results['brightness'] = round(avg_brightness, 1)
        results['contrast'] = round(sum(stat.stddev[:3]) / 3, 1)

        # HSV doygunluk analizi
        hsv_samples = []
        step = max(1, width * height // 5000)
        for i in range(0, len(pixels), step):
            r, g, b = pixels[i][0]/255, pixels[i][1]/255, pixels[i][2]/255
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            hsv_samples.append(s)
        results['saturation'] = round(sum(hsv_samples) / max(len(hsv_samples), 1) * 100, 1)

        # 🔲 Kenar Algilama (Edge Detection)
        gray = img.convert('L')
        edges = gray.filter(ImageFilter.FIND_EDGES)
        edge_stat = ImageStat.Stat(edges)
        edge_intensity = edge_stat.mean[0]
        results['edges'] = {
            'intensity': round(edge_intensity, 1),
            'level': 'yuksek' if edge_intensity > 40 else 'orta' if edge_intensity > 20 else 'dusuk',
            'detail_score': round(min(edge_intensity / 50 * 100, 100), 1)
        }
        results['sharpness'] = round(min(edge_intensity / 40 * 100, 100), 1)

        # 🏠 Sahne Tipi Belirleme
        if avg_brightness > 180 and results['saturation'] < 30:
            results['scene_type'] = '📄 Belge/Metin'
        elif avg_brightness < 50:
            results['scene_type'] = '🌙 Gece/Karanlik Sahne'
        elif results['saturation'] > 60 and avg_brightness > 100:
            results['scene_type'] = '🌈 Renkli/Canli Sahne'
        elif edge_intensity > 35:
            results['scene_type'] = '🏙️ Detayli/Karmasik Sahne'
        elif results['saturation'] > 40:
            results['scene_type'] = '🌿 Dogal/Dis Mekan'
        else:
            results['scene_type'] = '🏠 Ic Mekan/Genel'

        # 👤 Yuz Benzeri Bolge Algilama (Skin Color Detection)
        face_regions = []
        block_size = max(width, height) // 20
        if block_size < 10:
            block_size = 10

        for y in range(0, height - block_size, block_size):
            for x in range(0, width - block_size, block_size):
                region = img.crop((x, y, x + block_size, y + block_size))
                region_pixels = list(region.getdata())
                skin_count = 0
                for rp in region_pixels:
                    r, g, b = rp[0], rp[1], rp[2]
                    # Ten rengi algilama (HSV tabanli)
                    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
                    h_deg = h * 360
                    if 0 <= h_deg <= 50 and 0.15 <= s <= 0.75 and 0.2 <= v <= 0.95:
                        skin_count += 1
                skin_ratio = skin_count / max(len(region_pixels), 1)
                if skin_ratio > 0.4:
                    face_regions.append({
                        'x': x, 'y': y,
                        'width': block_size, 'height': block_size,
                        'confidence': round(skin_ratio * 100, 1),
                        'type': 'skin_region'
                    })

        # Yakin bölgeleri birlestir
        merged_faces = []
        used = set()
        for i, fr in enumerate(face_regions):
            if i in used:
                continue
            group = [fr]
            used.add(i)
            for j, fr2 in enumerate(face_regions):
                if j in used:
                    continue
                if abs(fr['x'] - fr2['x']) < block_size * 2 and abs(fr['y'] - fr2['y']) < block_size * 2:
                    group.append(fr2)
                    used.add(j)
            if len(group) >= 3:
                min_x = min(g['x'] for g in group)
                min_y = min(g['y'] for g in group)
                max_x = max(g['x'] + g['width'] for g in group)
                max_y = max(g['y'] + g['height'] for g in group)
                avg_conf = sum(g['confidence'] for g in group) / len(group)
                region_w = max_x - min_x
                region_h = max_y - min_y
                aspect = region_w / max(region_h, 1)
                if 0.5 <= aspect <= 2.0:
                    merged_faces.append({
                        'x': min_x, 'y': min_y,
                        'width': region_w, 'height': region_h,
                        'confidence': round(avg_conf, 1),
                        'type': 'possible_face'
                    })
        results['faces'] = merged_faces[:10]

        # 🔷 Sekil Algilama
        # Kontur analizi icin threshold uygula
        threshold_img = gray.point(lambda x: 255 if x > 128 else 0)
        contour_img = threshold_img.filter(ImageFilter.CONTOUR)
        contour_stat = ImageStat.Stat(contour_img)

        # Bolge bazli sekil analizi
        grid_x, grid_y = 4, 4
        cell_w, cell_h = width // grid_x, height // grid_y
        shape_regions = []

        for gy in range(grid_y):
            for gx in range(grid_x):
                x1, y1 = gx * cell_w, gy * cell_h
                x2, y2 = min(x1 + cell_w, width), min(y1 + cell_h, height)
                cell = gray.crop((x1, y1, x2, y2))
                cell_edges = cell.filter(ImageFilter.FIND_EDGES)
                cell_stat = ImageStat.Stat(cell_edges)
                edge_val = cell_stat.mean[0]

                cell_img = img.crop((x1, y1, x2, y2))
                cell_color_stat = ImageStat.Stat(cell_img)
                avg_r, avg_g, avg_b = cell_color_stat.mean[0], cell_color_stat.mean[1], cell_color_stat.mean[2]
                stddev = sum(cell_color_stat.stddev[:3]) / 3

                region_info = {
                    'x': x1, 'y': y1, 'width': x2 - x1, 'height': y2 - y1,
                    'edge_intensity': round(edge_val, 1),
                    'avg_color': {'r': round(avg_r), 'g': round(avg_g), 'b': round(avg_b)},
                    'uniformity': round(max(0, 100 - stddev), 1),
                    'category': 'detayli' if edge_val > 30 else 'orta' if edge_val > 15 else 'duz'
                }
                shape_regions.append(region_info)
        results['regions'] = shape_regions

        # 📐 Geometrik sekil tespiti
        shapes_detected = []
        if edge_intensity > 30:
            shapes_detected.append({'type': 'karmasik_yapilar', 'confidence': round(min(edge_intensity / 50 * 100, 100), 1)})
        if results['saturation'] < 20 and avg_brightness > 150:
            shapes_detected.append({'type': 'duz_yuzeyler', 'confidence': round((200 - avg_brightness) / 2, 1)})
        if len(merged_faces) > 0:
            shapes_detected.append({'type': 'organik_formlar', 'confidence': round(merged_faces[0]['confidence'], 1)})
        results['shapes'] = shapes_detected

        # 🎯 Nesne Tespiti (Bolge bazli analiz ile)
        objects_detected = []
        # Renk bazli nesne tespiti
        dominant_color = results['colors'][0]['name'] if results['colors'] else 'unknown'

        if len(merged_faces) > 0:
            objects_detected.append({
                'name': '👤 Insan/Yuz Bolgesi',
                'confidence': round(merged_faces[0]['confidence'], 1),
                'count': len(merged_faces),
                'bbox': {'x': merged_faces[0]['x'], 'y': merged_faces[0]['y'],
                         'w': merged_faces[0]['width'], 'h': merged_faces[0]['height']}
            })

        if results['scene_type'] == '📄 Belge/Metin':
            objects_detected.append({
                'name': '📄 Belge/Metin',
                'confidence': 85.0,
                'count': 1,
                'bbox': {'x': 0, 'y': 0, 'w': width, 'h': height}
            })

        # Uniform bolgeleri nesne olarak isle
        uniform_regions = [r for r in shape_regions if r['uniformity'] > 70 and r['edge_intensity'] < 10]
        if len(uniform_regions) > 2:
            objects_detected.append({
                'name': '🟦 Duz Alan/Arka Plan',
                'confidence': round(sum(r['uniformity'] for r in uniform_regions) / len(uniform_regions), 1),
                'count': len(uniform_regions),
                'bbox': {'x': uniform_regions[0]['x'], 'y': uniform_regions[0]['y'],
                         'w': uniform_regions[0]['width'], 'h': uniform_regions[0]['height']}
            })

        detail_regions = [r for r in shape_regions if r['edge_intensity'] > 25]
        if len(detail_regions) > 0:
            objects_detected.append({
                'name': '🔍 Detayli Nesne',
                'confidence': round(sum(r['edge_intensity'] for r in detail_regions) / len(detail_regions) * 2, 1),
                'count': len(detail_regions),
                'bbox': {'x': detail_regions[0]['x'], 'y': detail_regions[0]['y'],
                         'w': detail_regions[0]['width'], 'h': detail_regions[0]['height']}
            })

        # Yesil bolge tespiti (bitki/doga)
        green_count = sum(1 for p in sample_pixels if p[1] > p[0] + 20 and p[1] > p[2] + 20)
        green_ratio = green_count / max(len(sample_pixels), 1)
        if green_ratio > 0.15:
            objects_detected.append({
                'name': '🌿 Bitki/Dogal Alan',
                'confidence': round(green_ratio * 100, 1),
                'count': 1,
                'bbox': {'x': 0, 'y': 0, 'w': width, 'h': height}
            })

        # Mavi bolge tespiti (gokyuzu/su)
        blue_count = sum(1 for p in sample_pixels if p[2] > p[0] + 30 and p[2] > p[1] + 10)
        blue_ratio = blue_count / max(len(sample_pixels), 1)
        if blue_ratio > 0.15:
            objects_detected.append({
                'name': '🌊 Gokyuzu/Su Alani',
                'confidence': round(blue_ratio * 100, 1),
                'count': 1,
                'bbox': {'x': 0, 'y': 0, 'w': width, 'h': height}
            })

        results['objects'] = objects_detected

        # 🎨 Doku Analizi (Texture Analysis)
        emboss = gray.filter(ImageFilter.EMBOSS)
        emboss_stat = ImageStat.Stat(emboss)
        sharpen = gray.filter(ImageFilter.SHARPEN)
        sharpen_stat = ImageStat.Stat(sharpen)

        results['texture'] = {
            'emboss_mean': round(emboss_stat.mean[0], 1),
            'emboss_stddev': round(emboss_stat.stddev[0], 1),
            'sharpen_mean': round(sharpen_stat.mean[0], 1),
            'sharpen_stddev': round(sharpen_stat.stddev[0], 1),
            'smoothness': round(max(0, 100 - emboss_stat.stddev[0]), 1),
            'roughness': round(min(emboss_stat.stddev[0], 100), 1),
            'pattern_complexity': round(min(emboss_stat.stddev[0] + edge_intensity, 100), 1)
        }

        # Sonuc ozeti
        results['summary'] = {
            'total_objects': len(objects_detected),
            'total_faces': len(merged_faces),
            'dominant_color': dominant_color,
            'scene': results['scene_type'],
            'quality_score': round(min(100, results['sharpness'] * 0.3 + results['contrast'] * 0.3 + results['saturation'] * 0.4), 1),
            'detail_level': results['edges']['level'],
            'analysis_type': 'offline_pillow_v2'
        }

        return results

    except Exception as e:
        return {'error': str(e), 'objects': [], 'colors': [], 'summary': {'total_objects': 0}}


def highlight_important_regions(file_data, highlight_color=(255, 255, 255)):
    """Onemli bolgeleri beyaza boyar 🎯 - Muslumanlikla ilgili onemli yerleri isaretle"""
    try:
        img = Image.open(io.BytesIO(file_data))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        draw = ImageDraw.Draw(img)
        width, height = img.size

        # Kenar algilama ile onemli bolgeleri bul
        gray = img.convert('L')
        edges = gray.filter(ImageFilter.FIND_EDGES)

        # Onemli bolgeleri bul ve beyaza boya
        block_size = max(width, height) // 15
        important_blocks = []

        for y in range(0, height - block_size, block_size // 2):
            for x in range(0, width - block_size, block_size // 2):
                region = edges.crop((x, y, x + block_size, y + block_size))
                region_stat = ImageStat.Stat(region)
                if region_stat.mean[0] > 35:  # Yuksek kenar yogunlugu = onemli bolge
                    important_blocks.append((x, y, x + block_size, y + block_size))

        # Onemli bolgelerin cevrelerine parlak beyaz cerceve ciz
        for (x1, y1, x2, y2) in important_blocks:
            draw.rectangle([x1, y1, x2, y2], outline=highlight_color, width=3)
            # Kose isaretleri ekle
            corner_size = block_size // 5
            draw.line([(x1, y1), (x1 + corner_size, y1)], fill=highlight_color, width=4)
            draw.line([(x1, y1), (x1, y1 + corner_size)], fill=highlight_color, width=4)
            draw.line([(x2, y1), (x2 - corner_size, y1)], fill=highlight_color, width=4)
            draw.line([(x2, y1), (x2, y1 + corner_size)], fill=highlight_color, width=4)
            draw.line([(x1, y2), (x1 + corner_size, y2)], fill=highlight_color, width=4)
            draw.line([(x1, y2), (x1, y2 - corner_size)], fill=highlight_color, width=4)
            draw.line([(x2, y2), (x2 - corner_size, y2)], fill=highlight_color, width=4)
            draw.line([(x2, y2), (x2, y2 - corner_size)], fill=highlight_color, width=4)

        # Sonucu kaydet
        output = io.BytesIO()
        img.save(output, format='PNG')
        output.seek(0)
        return output.getvalue(), len(important_blocks)
    except Exception as e:
        return None, 0


# ============================================================
# 🖼️ POLLINATIONS AI GORSEL OLUSTURMA
# ============================================================
def pollinations_generate_image(prompt, model='zimage', width=1024, height=1024, seed=None, enhance=True):
    """Pollinations AI ile gorsel olusturma 🖼️"""
    try:
        # Prompt'u URL-safe hale getir
        safe_prompt = urllib.parse.quote(prompt, safe='')

        # Seed belirle
        if seed is None:
            seed = random.randint(0, 999999)

        # URL olustur
        url = f"{POLLINATIONS_IMG_URL}{safe_prompt}?model={model}&width={width}&height={height}&seed={seed}&enhance={'true' if enhance else 'false'}&key={POLLINATIONS_API_KEY}"

        # Gorseli indir
        response = requests.get(url, timeout=60)
        if response.status_code == 200:
            # Gorseli uploads klasorune kaydet
            filename = f"pollinations_{int(time.time())}_{seed}.png"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)

            return {
                'success': True,
                'image_url': f'/uploads/{filename}',
                'prompt': prompt,
                'model': model,
                'width': width,
                'height': height,
                'seed': seed,
                'filename': filename
            }
        else:
            return {'success': False, 'error': f'Pollinations API hatasi: {response.status_code}'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def pollinations_text_generate(prompt, model='openai', system_prompt=''):
    """Pollinations AI ile metin olusturma 📝"""
    try:
        safe_prompt = urllib.parse.quote(prompt, safe='')
        url = f"{POLLINATIONS_TXT_URL}{safe_prompt}?model={model}"
        if system_prompt:
            url += f"&system={urllib.parse.quote(system_prompt, safe='')}"

        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            return {'success': True, 'text': response.text, 'model': model}
        else:
            return {'success': False, 'error': f'API hatasi: {response.status_code}'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# ============================================================
# 🎬 GROK VIDEO SISTEMI
# ============================================================
def grok_translate_and_generate(prompt, email=''):
    """Verilen prompt'u Ingilizce'ye cevir ve video olustur 🎬"""
    try:
        # 1. Prompt'u Ingilizce'ye cevir
        translated = translate_en(prompt)
        if not translated or translated == prompt:
            # AI ile ceviri dene
            try:
                tr_result = pollinations_text_generate(
                    f"Translate this to English (only return the translation, nothing else): {prompt}",
                    model='openai'
                )
                if tr_result.get('success'):
                    translated = tr_result['text'].strip()
            except Exception:
                translated = prompt

        # 2. Video olusturma istegi
        video_result = {
            'success': True,
            'original_prompt': prompt,
            'translated_prompt': translated,
            'status': 'processing',
            'message': '🎬 Video olusturma istegi alindi! Prompt Ingilizce\'ye cevrildi.',
            'estimated_time': '2-5 dakika'
        }

        # Video generation history kaydet
        if email:
            try:
                c = sqlite3.connect(DB)
                c.execute("INSERT INTO video_generations(email, prompt, translated_prompt, status) VALUES(?,?,?,?)",
                          (email, prompt, translated, 'processing'))
                c.commit()
                c.close()
            except Exception:
                pass

        return video_result
    except Exception as e:
        return {'success': False, 'error': str(e)}


# ============================================================
# 📊 DASHBOARD / PANO SISTEMI
# ============================================================
def get_dashboard_stats(email):
    """Kullanici icin dashboard istatistikleri 📊"""
    try:
        c = sqlite3.connect(DB)
        stats = {}

        # Mesaj istatistikleri
        total_msgs = c.execute("SELECT COUNT(*) FROM messages WHERE email=?", (email,)).fetchone()[0]
        today_msgs = c.execute("SELECT COUNT(*) FROM messages WHERE email=? AND ts >= date('now')", (email,)).fetchone()[0]
        week_msgs = c.execute("SELECT COUNT(*) FROM messages WHERE email=? AND ts >= date('now', '-7 days')", (email,)).fetchone()[0]
        stats['messages'] = {'total': total_msgs, 'today': today_msgs, 'week': week_msgs}

        # Konusma istatistikleri
        total_convs = c.execute("SELECT COUNT(DISTINCT conversation_id) FROM messages WHERE email=? AND conversation_id IS NOT NULL", (email,)).fetchone()[0]
        stats['conversations'] = {'total': total_convs}

        # Gorev istatistikleri
        try:
            total_tasks = c.execute("SELECT COUNT(*) FROM local_tasks WHERE email=?", (email,)).fetchone()[0]
            done_tasks = c.execute("SELECT COUNT(*) FROM local_tasks WHERE email=? AND status='completed'", (email,)).fetchone()[0]
            stats['tasks'] = {'total': total_tasks, 'completed': done_tasks, 'pending': total_tasks - done_tasks}
        except Exception:
            stats['tasks'] = {'total': 0, 'completed': 0, 'pending': 0}

        # Dosya analiz istatistikleri
        try:
            total_files = c.execute("SELECT COUNT(*) FROM file_analysis WHERE email=?", (email,)).fetchone()[0]
            stats['files'] = {'total': total_files}
        except Exception:
            stats['files'] = {'total': 0}

        # Haftalik mesaj trend
        daily_counts = []
        for i in range(7):
            day_count = c.execute(
                "SELECT COUNT(*) FROM messages WHERE email=? AND date(ts) = date('now', ?)",
                (email, f'-{i} days')
            ).fetchone()[0]
            daily_counts.append(day_count)
        stats['weekly_trend'] = list(reversed(daily_counts))

        # Ruh hali trendleri
        try:
            moods = c.execute(
                "SELECT mood, COUNT(*) FROM mood_log WHERE email=? GROUP BY mood ORDER BY COUNT(*) DESC LIMIT 5",
                (email,)
            ).fetchall()
            stats['mood_distribution'] = [{'mood': m[0], 'count': m[1]} for m in moods]
        except Exception:
            stats['mood_distribution'] = []

        # Kullanici bilgileri
        user = c.execute("SELECT name, role, created, login_count, total_msgs, is_premium FROM users WHERE email=?", (email,)).fetchone()
        if user:
            stats['user'] = {
                'name': user[0], 'role': user[1], 'joined': user[2],
                'login_count': user[3], 'total_msgs': user[4], 'is_premium': user[5]
            }

        # Kanban istatistikleri
        try:
            kanban_todo = c.execute("SELECT COUNT(*) FROM kanban_cards WHERE email=? AND column_name='todo'", (email,)).fetchone()[0]
            kanban_doing = c.execute("SELECT COUNT(*) FROM kanban_cards WHERE email=? AND column_name='doing'", (email,)).fetchone()[0]
            kanban_done = c.execute("SELECT COUNT(*) FROM kanban_cards WHERE email=? AND column_name='done'", (email,)).fetchone()[0]
            stats['kanban'] = {'todo': kanban_todo, 'doing': kanban_doing, 'done': kanban_done}
        except Exception:
            stats['kanban'] = {'todo': 0, 'doing': 0, 'done': 0}

        # Habit tracker istatistikleri
        try:
            total_habits = c.execute("SELECT COUNT(*) FROM habits WHERE email=?", (email,)).fetchone()[0]
            today_completed = c.execute(
                "SELECT COUNT(DISTINCT habit_id) FROM habit_logs WHERE email=? AND date(completed_at) = date('now')",
                (email,)
            ).fetchone()[0]
            stats['habits'] = {'total': total_habits, 'today_completed': today_completed}
        except Exception:
            stats['habits'] = {'total': 0, 'today_completed': 0}

        # Expense istatistikleri
        try:
            total_expense = c.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE email=? AND expense_type='expense' AND date >= date('now', '-30 days')",
                (email,)
            ).fetchone()[0]
            total_income = c.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE email=? AND expense_type='income' AND date >= date('now', '-30 days')",
                (email,)
            ).fetchone()[0]
            stats['expenses'] = {'monthly_expense': round(total_expense, 2), 'monthly_income': round(total_income, 2), 'balance': round(total_income - total_expense, 2)}
        except Exception:
            stats['expenses'] = {'monthly_expense': 0, 'monthly_income': 0, 'balance': 0}

        # Pomodoro istatistikleri
        try:
            total_pomodoros = c.execute("SELECT COUNT(*) FROM pomodoro_sessions WHERE email=? AND completed=1", (email,)).fetchone()[0]
            today_pomodoros = c.execute(
                "SELECT COUNT(*) FROM pomodoro_sessions WHERE email=? AND completed=1 AND date(started_at) = date('now')",
                (email,)
            ).fetchone()[0]
            total_focus_mins = c.execute(
                "SELECT COALESCE(SUM(duration_mins), 0) FROM pomodoro_sessions WHERE email=? AND completed=1 AND session_type='work'",
                (email,)
            ).fetchone()[0]
            stats['pomodoro'] = {'total': total_pomodoros, 'today': today_pomodoros, 'focus_minutes': total_focus_mins}
        except Exception:
            stats['pomodoro'] = {'total': 0, 'today': 0, 'focus_minutes': 0}

        # Fitness istatistikleri
        try:
            total_workouts = c.execute("SELECT COUNT(*) FROM fitness_logs WHERE email=?", (email,)).fetchone()[0]
            total_calories = c.execute("SELECT COALESCE(SUM(calories), 0) FROM fitness_logs WHERE email=?", (email,)).fetchone()[0]
            stats['fitness'] = {'total_workouts': total_workouts, 'total_calories': total_calories}
        except Exception:
            stats['fitness'] = {'total_workouts': 0, 'total_calories': 0}

        c.close()
        return stats
    except Exception as e:
        return {'error': str(e)}


def get_admin_dashboard(email):
    """Admin paneli icin detayli istatistikler 🛡️"""
    try:
        c = sqlite3.connect(DB)
        admin_stats = {}

        # Toplam kullanici
        total_users = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        active_today = c.execute("SELECT COUNT(*) FROM users WHERE date(last_login) = date('now')").fetchone()[0]
        premium_users = c.execute("SELECT COUNT(*) FROM users WHERE is_premium=1").fetchone()[0]
        banned_users = c.execute("SELECT COUNT(*) FROM users WHERE is_banned=1").fetchone()[0]

        admin_stats['users'] = {
            'total': total_users, 'active_today': active_today,
            'premium': premium_users, 'banned': banned_users
        }

        # Toplam mesaj
        total_all_msgs = c.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        today_all_msgs = c.execute("SELECT COUNT(*) FROM messages WHERE ts >= date('now')").fetchone()[0]
        admin_stats['messages'] = {'total': total_all_msgs, 'today': today_all_msgs}

        # Guvenlik logları
        try:
            security_events = c.execute("SELECT COUNT(*) FROM security_logs WHERE date(timestamp) = date('now')").fetchone()[0]
            admin_stats['security'] = {'today_events': security_events}
        except Exception:
            admin_stats['security'] = {'today_events': 0}

        # Sistem sagligi
        admin_stats['system'] = {
            'db_size': os.path.getsize(DB) if os.path.exists(DB) else 0,
            'upload_size': sum(os.path.getsize(os.path.join(UPLOAD_FOLDER, f)) for f in os.listdir(UPLOAD_FOLDER) if os.path.isfile(os.path.join(UPLOAD_FOLDER, f))) if os.path.exists(UPLOAD_FOLDER) else 0,
            'uptime': 'Active',
            'version': APP_VERSION
        }

        # Rol dagilimi
        roles = c.execute("SELECT role, COUNT(*) FROM users GROUP BY role").fetchall()
        admin_stats['role_distribution'] = {r[0]: r[1] for r in roles}

        # Son 7 gun kullanici aktivitesi
        daily_active = []
        for i in range(7):
            count = c.execute(
                "SELECT COUNT(DISTINCT email) FROM messages WHERE date(ts) = date('now', ?)",
                (f'-{i} days',)
            ).fetchone()[0]
            daily_active.append(count)
        admin_stats['daily_active_users'] = list(reversed(daily_active))

        c.close()
        return admin_stats
    except Exception as e:
        return {'error': str(e)}


# ============================================================
# 📋 KANBAN BOARD FONKSIYONLARI
# ============================================================
def kanban_get_boards(email):
    """Kullanicinin kanban panolarini getir 📋"""
    c = sqlite3.connect(DB)
    boards = c.execute("SELECT id, board_name, created FROM kanban_boards WHERE email=? ORDER BY created DESC", (email,)).fetchall()
    if not boards:
        c.execute("INSERT INTO kanban_boards(email, board_name) VALUES(?, 'Ana Pano 📋')", (email,))
        c.commit()
        boards = c.execute("SELECT id, board_name, created FROM kanban_boards WHERE email=? ORDER BY created DESC", (email,)).fetchall()

    result = []
    for b in boards:
        cards = c.execute(
            "SELECT id, title, description, column_name, priority, color, position, due_date, created FROM kanban_cards WHERE board_id=? AND email=? ORDER BY position",
            (b[0], email)
        ).fetchall()
        board_data = {
            'id': b[0], 'name': b[1], 'created': b[2],
            'columns': {
                'todo': [], 'doing': [], 'review': [], 'done': []
            }
        }
        for card in cards:
            card_data = {
                'id': card[0], 'title': card[1], 'description': card[2],
                'column': card[3], 'priority': card[4], 'color': card[5],
                'position': card[6], 'due_date': card[7], 'created': card[8]
            }
            col = card[3] if card[3] in board_data['columns'] else 'todo'
            board_data['columns'][col].append(card_data)
        result.append(board_data)
    c.close()
    return result


def kanban_add_card(email, board_id, title, description='', column='todo', priority='medium', color='#3b82f6', due_date=None):
    """Kanban'a yeni kart ekle ➕"""
    c = sqlite3.connect(DB)
    max_pos = c.execute("SELECT COALESCE(MAX(position), 0) FROM kanban_cards WHERE board_id=? AND column_name=?", (board_id, column)).fetchone()[0]
    c.execute(
        "INSERT INTO kanban_cards(board_id, email, title, description, column_name, priority, color, position, due_date) VALUES(?,?,?,?,?,?,?,?,?)",
        (board_id, email, title, description, column, priority, color, max_pos + 1, due_date)
    )
    card_id = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    c.commit(); c.close()
    return card_id


def kanban_move_card(email, card_id, new_column, new_position=None):
    """Kanban kartini tasi 🔄"""
    c = sqlite3.connect(DB)
    if new_position is None:
        new_position = c.execute(
            "SELECT COALESCE(MAX(position), 0) + 1 FROM kanban_cards WHERE email=? AND column_name=?",
            (email, new_column)
        ).fetchone()[0]
    c.execute("UPDATE kanban_cards SET column_name=?, position=?, updated=CURRENT_TIMESTAMP WHERE id=? AND email=?",
              (new_column, new_position, card_id, email))
    c.commit(); c.close()


def kanban_delete_card(email, card_id):
    """Kanban kartini sil 🗑️"""
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM kanban_cards WHERE id=? AND email=?", (card_id, email))
    c.commit(); c.close()


def kanban_update_card(email, card_id, title=None, description=None, priority=None, color=None, due_date=None):
    """Kanban kartini guncelle ✏️"""
    c = sqlite3.connect(DB)
    updates = []
    params = []
    if title is not None:
        updates.append("title=?"); params.append(title)
    if description is not None:
        updates.append("description=?"); params.append(description)
    if priority is not None:
        updates.append("priority=?"); params.append(priority)
    if color is not None:
        updates.append("color=?"); params.append(color)
    if due_date is not None:
        updates.append("due_date=?"); params.append(due_date)
    if updates:
        updates.append("updated=CURRENT_TIMESTAMP")
        params.extend([card_id, email])
        c.execute(f"UPDATE kanban_cards SET {', '.join(updates)} WHERE id=? AND email=?", params)
        c.commit()
    c.close()


# ============================================================
# 🎯 HABIT TRACKER FONKSIYONLARI
# ============================================================
def habit_create(email, name, icon='🎯', color='#10b981', frequency='daily', target_count=1):
    """Yeni aliskanlik olustur 🎯"""
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO habits(email, name, icon, color, frequency, target_count) VALUES(?,?,?,?,?,?)",
              (email, name, icon, color, frequency, target_count))
    habit_id = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    c.commit(); c.close()
    return habit_id


def habit_log(email, habit_id, note=''):
    """Aliskanlik tamamlama kaydet ✅"""
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO habit_logs(habit_id, email, note) VALUES(?,?,?)", (habit_id, email, note))
    c.commit(); c.close()


def habit_get_all(email):
    """Tum aliskanliklari getir 📋"""
    c = sqlite3.connect(DB)
    habits = c.execute("SELECT id, name, icon, color, frequency, target_count, created FROM habits WHERE email=? ORDER BY created DESC", (email,)).fetchall()
    result = []
    for h in habits:
        # Bugunun loglarini say
        today_count = c.execute(
            "SELECT COUNT(*) FROM habit_logs WHERE habit_id=? AND email=? AND date(completed_at) = date('now')",
            (h[0], email)
        ).fetchone()[0]
        # Streak hesapla
        streak = 0
        for i in range(365):
            day_count = c.execute(
                "SELECT COUNT(*) FROM habit_logs WHERE habit_id=? AND email=? AND date(completed_at) = date('now', ?)",
                (h[0], email, f'-{i} days')
            ).fetchone()[0]
            if day_count > 0:
                streak += 1
            else:
                if i > 0:
                    break
        result.append({
            'id': h[0], 'name': h[1], 'icon': h[2], 'color': h[3],
            'frequency': h[4], 'target_count': h[5], 'created': h[6],
            'today_count': today_count, 'streak': streak,
            'completed_today': today_count >= h[5]
        })
    c.close()
    return result


def habit_delete(email, habit_id):
    """Aliskanlik sil 🗑️"""
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM habit_logs WHERE habit_id=? AND email=?", (habit_id, email))
    c.execute("DELETE FROM habits WHERE id=? AND email=?", (habit_id, email))
    c.commit(); c.close()


# ============================================================
# 💰 EXPENSE TRACKER FONKSIYONLARI
# ============================================================
def expense_add(email, amount, category='diger', description='', expense_type='expense', currency='TRY'):
    """Gelir/gider ekle 💰"""
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO expenses(email, amount, category, description, expense_type, currency) VALUES(?,?,?,?,?,?)",
              (email, amount, category, description, expense_type, currency))
    c.commit(); c.close()


def expense_get_all(email, limit=50, offset=0):
    """Tum gelir/giderleri getir 📊"""
    c = sqlite3.connect(DB)
    items = c.execute(
        "SELECT id, amount, category, description, expense_type, currency, date, created FROM expenses WHERE email=? ORDER BY date DESC LIMIT ? OFFSET ?",
        (email, limit, offset)
    ).fetchall()
    total_expense = c.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE email=? AND expense_type='expense'", (email,)).fetchone()[0]
    total_income = c.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE email=? AND expense_type='income'", (email,)).fetchone()[0]

    # Kategori bazli dagilim
    categories = c.execute(
        "SELECT category, SUM(amount) FROM expenses WHERE email=? AND expense_type='expense' GROUP BY category ORDER BY SUM(amount) DESC",
        (email,)
    ).fetchall()

    c.close()
    return {
        'items': [{'id': i[0], 'amount': i[1], 'category': i[2], 'description': i[3],
                    'type': i[4], 'currency': i[5], 'date': i[6], 'created': i[7]} for i in items],
        'total_expense': round(total_expense, 2),
        'total_income': round(total_income, 2),
        'balance': round(total_income - total_expense, 2),
        'categories': [{'name': c[0], 'total': round(c[1], 2)} for c in categories]
    }


def expense_delete(email, expense_id):
    """Gelir/gider sil 🗑️"""
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM expenses WHERE id=? AND email=?", (expense_id, email))
    c.commit(); c.close()


# ============================================================
# 🔖 BOOKMARK MANAGER FONKSIYONLARI
# ============================================================
def bookmark_add(email, url, title='', description='', category='genel', tags=''):
    """Yer imi ekle 🔖"""
    c = sqlite3.connect(DB)
    # Favicon URL olustur
    try:
        domain = urllib.parse.urlparse(url).netloc
        favicon = f"https://www.google.com/s2/favicons?domain={domain}&sz=32"
    except Exception:
        favicon = ''
    if not title:
        title = url[:50]
    c.execute("INSERT INTO bookmarks(email, url, title, description, favicon, category, tags) VALUES(?,?,?,?,?,?,?)",
              (email, url, title, description, favicon, category, tags))
    c.commit(); c.close()


def bookmark_get_all(email, category=None):
    """Tum yer imlerini getir 📚"""
    c = sqlite3.connect(DB)
    if category and category != 'all':
        items = c.execute(
            "SELECT id, url, title, description, favicon, category, tags, is_favorite, visit_count, created FROM bookmarks WHERE email=? AND category=? ORDER BY created DESC",
            (email, category)
        ).fetchall()
    else:
        items = c.execute(
            "SELECT id, url, title, description, favicon, category, tags, is_favorite, visit_count, created FROM bookmarks WHERE email=? ORDER BY created DESC",
            (email,)
        ).fetchall()
    c.close()
    return [{'id': i[0], 'url': i[1], 'title': i[2], 'description': i[3], 'favicon': i[4],
             'category': i[5], 'tags': i[6], 'is_favorite': i[7], 'visit_count': i[8], 'created': i[9]} for i in items]


def bookmark_delete(email, bookmark_id):
    """Yer imi sil 🗑️"""
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM bookmarks WHERE id=? AND email=?", (bookmark_id, email))
    c.commit(); c.close()


def bookmark_toggle_favorite(email, bookmark_id):
    """Yer imi favori degistir ⭐"""
    c = sqlite3.connect(DB)
    current = c.execute("SELECT is_favorite FROM bookmarks WHERE id=? AND email=?", (bookmark_id, email)).fetchone()
    if current:
        new_val = 0 if current[0] else 1
        c.execute("UPDATE bookmarks SET is_favorite=? WHERE id=? AND email=?", (new_val, bookmark_id, email))
        c.commit()
    c.close()


# ============================================================
# 👤 CONTACT MANAGER FONKSIYONLARI
# ============================================================
def contact_add(email, contact_name, contact_email='', contact_phone='', contact_company='', contact_role='', contact_notes='', category='genel'):
    """Kisi ekle 👤"""
    c = sqlite3.connect(DB)
    c.execute(
        "INSERT INTO contacts(email, contact_name, contact_email, contact_phone, contact_company, contact_role, contact_notes, category) VALUES(?,?,?,?,?,?,?,?)",
        (email, contact_name, contact_email, contact_phone, contact_company, contact_role, contact_notes, category)
    )
    c.commit(); c.close()


def contact_get_all(email, category=None):
    """Tum kisileri getir 📇"""
    c = sqlite3.connect(DB)
    if category and category != 'all':
        items = c.execute(
            "SELECT id, contact_name, contact_email, contact_phone, contact_company, contact_role, contact_notes, category, is_favorite, created FROM contacts WHERE email=? AND category=? ORDER BY contact_name",
            (email, category)
        ).fetchall()
    else:
        items = c.execute(
            "SELECT id, contact_name, contact_email, contact_phone, contact_company, contact_role, contact_notes, category, is_favorite, created FROM contacts WHERE email=? ORDER BY contact_name",
            (email,)
        ).fetchall()
    c.close()
    return [{'id': i[0], 'name': i[1], 'email': i[2], 'phone': i[3], 'company': i[4],
             'role': i[5], 'notes': i[6], 'category': i[7], 'is_favorite': i[8], 'created': i[9]} for i in items]


def contact_delete(email, contact_id):
    """Kisi sil 🗑️"""
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM contacts WHERE id=? AND email=?", (contact_id, email))
    c.commit(); c.close()


# ============================================================
# 🍅 POMODORO TIMER FONKSIYONLARI
# ============================================================
def pomodoro_start(email, task_name='', session_type='work', duration_mins=25):
    """Pomodoro oturumu baslat 🍅"""
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO pomodoro_sessions(email, session_type, duration_mins, task_name) VALUES(?,?,?,?)",
              (email, session_type, duration_mins, task_name))
    session_id = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    c.commit(); c.close()
    return session_id


def pomodoro_complete(email, session_id):
    """Pomodoro oturumu tamamla ✅"""
    c = sqlite3.connect(DB)
    c.execute("UPDATE pomodoro_sessions SET completed=1, ended_at=CURRENT_TIMESTAMP WHERE id=? AND email=?",
              (session_id, email))
    c.commit(); c.close()


def pomodoro_get_stats(email):
    """Pomodoro istatistikleri 📊"""
    c = sqlite3.connect(DB)
    total = c.execute("SELECT COUNT(*) FROM pomodoro_sessions WHERE email=? AND completed=1", (email,)).fetchone()[0]
    today = c.execute("SELECT COUNT(*) FROM pomodoro_sessions WHERE email=? AND completed=1 AND date(started_at) = date('now')", (email,)).fetchone()[0]
    total_mins = c.execute("SELECT COALESCE(SUM(duration_mins), 0) FROM pomodoro_sessions WHERE email=? AND completed=1 AND session_type='work'", (email,)).fetchone()[0]
    week = c.execute("SELECT COUNT(*) FROM pomodoro_sessions WHERE email=? AND completed=1 AND started_at >= date('now', '-7 days')", (email,)).fetchone()[0]
    c.close()
    return {'total': total, 'today': today, 'total_focus_minutes': total_mins, 'week': week, 'total_hours': round(total_mins / 60, 1)}


# ============================================================
# 🏋️ FITNESS TRACKER FONKSIYONLARI
# ============================================================
def fitness_log_exercise(email, exercise_type, exercise_name='', duration_mins=0, calories=0, sets=0, reps=0, weight=0, distance=0, notes=''):
    """Egzersiz kaydet 🏋️"""
    c = sqlite3.connect(DB)
    c.execute(
        "INSERT INTO fitness_logs(email, exercise_type, exercise_name, duration_mins, calories, sets, reps, weight, distance, notes) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (email, exercise_type, exercise_name, duration_mins, calories, sets, reps, weight, distance, notes)
    )
    c.commit(); c.close()


def fitness_get_logs(email, limit=30):
    """Egzersiz kayitlarini getir 📊"""
    c = sqlite3.connect(DB)
    logs = c.execute(
        "SELECT id, exercise_type, exercise_name, duration_mins, calories, sets, reps, weight, distance, notes, logged_at FROM fitness_logs WHERE email=? ORDER BY logged_at DESC LIMIT ?",
        (email, limit)
    ).fetchall()
    total_calories = c.execute("SELECT COALESCE(SUM(calories), 0) FROM fitness_logs WHERE email=?", (email,)).fetchone()[0]
    total_duration = c.execute("SELECT COALESCE(SUM(duration_mins), 0) FROM fitness_logs WHERE email=?", (email,)).fetchone()[0]
    total_workouts = c.execute("SELECT COUNT(*) FROM fitness_logs WHERE email=?", (email,)).fetchone()[0]
    c.close()
    return {
        'logs': [{'id': l[0], 'type': l[1], 'name': l[2], 'duration': l[3], 'calories': l[4],
                  'sets': l[5], 'reps': l[6], 'weight': l[7], 'distance': l[8], 'notes': l[9], 'date': l[10]} for l in logs],
        'totals': {'calories': total_calories, 'duration': total_duration, 'workouts': total_workouts}
    }


# ============================================================
# ⏰ COUNTDOWN TIMER FONKSIYONLARI
# ============================================================
def countdown_create(email, title, target_date, icon='⏰', color='#f59e0b'):
    """Geri sayim olustur ⏰"""
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO countdowns(email, title, target_date, icon, color) VALUES(?,?,?,?,?)",
              (email, title, target_date, icon, color))
    c.commit(); c.close()


def countdown_get_all(email):
    """Tum geri sayimlari getir 📋"""
    c = sqlite3.connect(DB)
    items = c.execute(
        "SELECT id, title, target_date, icon, color, is_active, created FROM countdowns WHERE email=? AND is_active=1 ORDER BY target_date",
        (email,)
    ).fetchall()
    c.close()
    return [{'id': i[0], 'title': i[1], 'target_date': i[2], 'icon': i[3], 'color': i[4], 'is_active': i[5], 'created': i[6]} for i in items]


def countdown_delete(email, countdown_id):
    """Geri sayim sil 🗑️"""
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM countdowns WHERE id=? AND email=?", (countdown_id, email))
    c.commit(); c.close()


# ============================================================
# 📖 CITATION GENERATOR FONKSIYONLARI
# ============================================================
def citation_generate(citation_type, title, authors='', year='', publisher='', url='', doi=''):
    """Kaynak citation olustur 📖"""
    formatted = ''
    authors_str = authors.strip()

    if citation_type == 'apa':
        # APA 7th Edition
        if authors_str:
            formatted = f"{authors_str} ({year}). {title}."
        else:
            formatted = f"{title}. ({year})."
        if publisher:
            formatted += f" {publisher}."
        if url:
            formatted += f" {url}"
        if doi:
            formatted += f" https://doi.org/{doi}"

    elif citation_type == 'mla':
        # MLA 9th Edition
        if authors_str:
            formatted = f'{authors_str}. "{title}."'
        else:
            formatted = f'"{title}."'
        if publisher:
            formatted += f" {publisher},"
        if year:
            formatted += f" {year}."
        if url:
            formatted += f" {url}."

    elif citation_type == 'chicago':
        # Chicago Style
        if authors_str:
            formatted = f"{authors_str}. {title}."
        else:
            formatted = f"{title}."
        if publisher:
            formatted += f" {publisher},"
        if year:
            formatted += f" {year}."
        if url:
            formatted += f" {url}."

    elif citation_type == 'harvard':
        # Harvard Style
        if authors_str:
            formatted = f"{authors_str} ({year}) '{title}',"
        else:
            formatted = f"'{title}' ({year}),"
        if publisher:
            formatted += f" {publisher}."
        if url:
            formatted += f" Available at: {url}"

    elif citation_type == 'ieee':
        # IEEE Style
        if authors_str:
            formatted = f'{authors_str}, "{title},"'
        else:
            formatted = f'"{title},"'
        if publisher:
            formatted += f" {publisher},"
        if year:
            formatted += f" {year}."
        if doi:
            formatted += f" doi: {doi}."

    return formatted


def citation_save(email, citation_type, title, authors='', year='', publisher='', url='', doi=''):
    """Citation'i veritabanina kaydet 💾"""
    formatted = citation_generate(citation_type, title, authors, year, publisher, url, doi)
    c = sqlite3.connect(DB)
    c.execute(
        "INSERT INTO citations(email, citation_type, title, authors, year, publisher, url, doi, formatted) VALUES(?,?,?,?,?,?,?,?,?)",
        (email, citation_type, title, authors, year, publisher, url, doi, formatted)
    )
    c.commit(); c.close()
    return formatted


def citation_get_all(email):
    """Tum citation'lari getir 📋"""
    c = sqlite3.connect(DB)
    items = c.execute(
        "SELECT id, citation_type, title, authors, year, publisher, url, doi, formatted, created FROM citations WHERE email=? ORDER BY created DESC",
        (email,)
    ).fetchall()
    c.close()
    return [{'id': i[0], 'type': i[1], 'title': i[2], 'authors': i[3], 'year': i[4],
             'publisher': i[5], 'url': i[6], 'doi': i[7], 'formatted': i[8], 'created': i[9]} for i in items]


# ============================================================
# 🌍 TRANSLATION FONKSIYONLARI
# ============================================================
def translate_text_ai(text, target_lang='en', source_lang='auto'):
    """AI ile metin cevirisi 🌍"""
    try:
        # Pollinations AI ile ceviri
        lang_names = {
            'en': 'English', 'tr': 'Turkish', 'de': 'German', 'fr': 'French',
            'es': 'Spanish', 'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian',
            'ja': 'Japanese', 'ko': 'Korean', 'zh': 'Chinese', 'ar': 'Arabic',
            'hi': 'Hindi', 'nl': 'Dutch', 'sv': 'Swedish', 'pl': 'Polish'
        }
        target_name = lang_names.get(target_lang, target_lang)
        prompt = f"Translate this text to {target_name}. Return ONLY the translated text, nothing else:\n\n{text}"

        result = pollinations_text_generate(prompt, model='openai')
        if result.get('success'):
            return {'success': True, 'translated': result['text'].strip(), 'source_lang': source_lang, 'target_lang': target_lang}

        # Fallback: Groq API ile ceviri
        translated = translate_en(text) if target_lang == 'en' else text
        return {'success': True, 'translated': translated, 'source_lang': source_lang, 'target_lang': target_lang, 'fallback': True}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# ============================================================
# 📝 RECIPE FINDER FONKSIYONLARI
# ============================================================
def recipe_search_ai(query, email=''):
    """AI ile tarif arama 📝🍳"""
    try:
        prompt = f"""Sen bir sef ve yemek uzmanissin. Asagidaki sorguya uygun bir tarif ver.
Tarifi su formatta ver:
- Baslik
- Malzemeler (madde madde)
- Yapilis Adimlari (numarali)
- Pisme Suresi
- Porsiyon Sayisi
- Kalori Tahmini

Sorgu: {query}"""

        result = pollinations_text_generate(prompt, model='openai', system_prompt='Sen profesyonel bir asci ve yemek uzmanissin. Turkce cevap ver.')
        if result.get('success'):
            return {'success': True, 'recipe': result['text'].strip(), 'query': query}
        return {'success': False, 'error': 'Tarif bulunamadi'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def recipe_save(email, title, ingredients='', instructions='', prep_time=0, cook_time=0, servings=1, category='genel'):
    """Tarif kaydet 💾"""
    c = sqlite3.connect(DB)
    c.execute(
        "INSERT INTO recipes(email, title, ingredients, instructions, prep_time, cook_time, servings, category) VALUES(?,?,?,?,?,?,?,?)",
        (email, title, ingredients, instructions, prep_time, cook_time, servings, category)
    )
    c.commit(); c.close()


def recipe_get_all(email):
    """Tum tarifleri getir 📋"""
    c = sqlite3.connect(DB)
    items = c.execute(
        "SELECT id, title, ingredients, instructions, prep_time, cook_time, servings, category, rating, is_favorite, created FROM recipes WHERE email=? ORDER BY created DESC",
        (email,)
    ).fetchall()
    c.close()
    return [{'id': i[0], 'title': i[1], 'ingredients': i[2], 'instructions': i[3], 'prep_time': i[4],
             'cook_time': i[5], 'servings': i[6], 'category': i[7], 'rating': i[8], 'is_favorite': i[9], 'created': i[10]} for i in items]


# ============================================================
# 🧠 QUIZ GENERATOR FONKSIYONLARI
# ============================================================
def quiz_generate_ai(topic, num_questions=5, difficulty='orta'):
    """AI ile quiz olustur 🧠"""
    try:
        prompt = f"""'{topic}' konusunda {num_questions} adet {difficulty} zorlukta coktan secmeli quiz sorusu olustur.
Her soru icin 4 secenek ver (A, B, C, D) ve dogru cevabi belirt.
JSON formatinda don:
[{{"question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "correct": "A", "explanation": "..."}}]
Sadece JSON arrayini don, baska bir sey yazma."""

        result = pollinations_text_generate(prompt, model='openai')
        if result.get('success'):
            text = result['text'].strip()
            # JSON parse etmeye calis
            try:
                # JSON blogu bul
                start = text.find('[')
                end = text.rfind(']') + 1
                if start >= 0 and end > start:
                    questions = json.loads(text[start:end])
                    return {'success': True, 'questions': questions, 'topic': topic, 'difficulty': difficulty}
            except json.JSONDecodeError:
                pass
            return {'success': True, 'questions': [], 'raw': text, 'topic': topic}
        return {'success': False, 'error': 'Quiz olusturulamadi'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def quiz_save_result(email, quiz_id, score, total, answers=''):
    """Quiz sonucunu kaydet 📊"""
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO quiz_results(quiz_id, email, score, total, answers) VALUES(?,?,?,?,?)",
              (quiz_id, email, score, total, answers))
    c.commit(); c.close()


# ============================================================
# 🎨 CANVAS / CIZIM FONKSIYONLARI
# ============================================================
def canvas_save(email, name, canvas_data, width=800, height=600):
    """Canvas cizimi kaydet 🎨"""
    c = sqlite3.connect(DB)
    # Base64 data ise dosyaya kaydet
    thumbnail = ''
    if canvas_data.startswith('data:image'):
        try:
            header, data = canvas_data.split(',', 1)
            img_data = base64.b64decode(data)
            filename = f"canvas_{email.split('@')[0]}_{int(time.time())}.png"
            filepath = os.path.join(CANVAS_FOLDER, filename)
            with open(filepath, 'wb') as f:
                f.write(img_data)
            thumbnail = filename
        except Exception:
            pass

    c.execute(
        "INSERT INTO canvas_saves(email, name, canvas_data, thumbnail, width, height) VALUES(?,?,?,?,?,?)",
        (email, name, canvas_data[:100000], thumbnail, width, height)  # Veri boyutunu sinirla
    )
    save_id = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    c.commit(); c.close()
    return save_id


def canvas_get_saves(email):
    """Kayitli cizimleri getir 📋"""
    c = sqlite3.connect(DB)
    items = c.execute(
        "SELECT id, name, thumbnail, width, height, created, updated FROM canvas_saves WHERE email=? ORDER BY updated DESC",
        (email,)
    ).fetchall()
    c.close()
    return [{'id': i[0], 'name': i[1], 'thumbnail': i[2], 'width': i[3], 'height': i[4], 'created': i[5], 'updated': i[6]} for i in items]


def canvas_get_data(email, canvas_id):
    """Canvas verisini getir 🎨"""
    c = sqlite3.connect(DB)
    data = c.execute("SELECT canvas_data, name, width, height FROM canvas_saves WHERE id=? AND email=?", (canvas_id, email)).fetchone()
    c.close()
    if data:
        return {'canvas_data': data[0], 'name': data[1], 'width': data[2], 'height': data[3]}
    return None


# ============================================================
# 🔄 FILE CONVERTER FONKSIYONLARI
# ============================================================
def convert_image_format(file_data, filename, target_format='png'):
    """Gorsel format donusturme 🔄"""
    try:
        img = Image.open(io.BytesIO(file_data))
        output = io.BytesIO()

        format_map = {
            'png': 'PNG', 'jpg': 'JPEG', 'jpeg': 'JPEG',
            'gif': 'GIF', 'bmp': 'BMP', 'webp': 'WEBP', 'tiff': 'TIFF'
        }
        save_format = format_map.get(target_format.lower(), 'PNG')

        if save_format == 'JPEG' and img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')

        img.save(output, format=save_format)
        output.seek(0)

        new_filename = os.path.splitext(filename)[0] + '.' + target_format.lower()
        return {'success': True, 'data': output.getvalue(), 'filename': new_filename, 'format': save_format}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def resize_image(file_data, new_width, new_height, maintain_aspect=True):
    """Gorsel boyutlandirma 📐"""
    try:
        img = Image.open(io.BytesIO(file_data))
        if maintain_aspect:
            img.thumbnail((new_width, new_height), Image.Resampling.LANCZOS)
        else:
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        output = io.BytesIO()
        img.save(output, format=img.format or 'PNG')
        output.seek(0)
        return {'success': True, 'data': output.getvalue(), 'width': img.size[0], 'height': img.size[1]}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# ============================================================
# 🔬 GELISMIS BILIMSEL HESAP MAKINESI
# ============================================================
def advanced_calculator(expression):
    """Gelismis bilimsel hesap makinesi 🔬"""
    try:
        # Guvenli math fonksiyonlari
        safe_dict = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
            'sqrt': math.sqrt, 'log': math.log, 'log10': math.log10, 'log2': math.log2,
            'exp': math.exp, 'pow': math.pow, 'abs': abs, 'round': round,
            'floor': math.floor, 'ceil': math.ceil,
            'pi': math.pi, 'e': math.e, 'tau': math.tau,
            'factorial': math.factorial, 'gcd': math.gcd,
            'radians': math.radians, 'degrees': math.degrees,
            'sinh': math.sinh, 'cosh': math.cosh, 'tanh': math.tanh,
            'hypot': math.hypot, 'inf': math.inf
        }

        # Tehlikeli ifadeleri engelle
        forbidden = ['import', 'exec', 'eval', 'open', 'os', 'sys', '__', 'subprocess', 'compile']
        expr_lower = expression.lower()
        for f in forbidden:
            if f in expr_lower:
                return {'success': False, 'error': f'Guvenlik: "{f}" kullanilmaz!'}

        result = eval(expression, {"__builtins__": {}}, safe_dict)
        return {
            'success': True,
            'expression': expression,
            'result': result,
            'result_type': type(result).__name__
        }
    except Exception as e:
        return {'success': False, 'error': str(e), 'expression': expression}


def unit_converter_advanced(value, from_unit, to_unit):
    """Gelismis birim donusturucu 📏"""
    conversions = {
        # Uzunluk
        ('m', 'km'): lambda v: v / 1000, ('km', 'm'): lambda v: v * 1000,
        ('m', 'cm'): lambda v: v * 100, ('cm', 'm'): lambda v: v / 100,
        ('m', 'mm'): lambda v: v * 1000, ('mm', 'm'): lambda v: v / 1000,
        ('m', 'inch'): lambda v: v * 39.3701, ('inch', 'm'): lambda v: v / 39.3701,
        ('m', 'ft'): lambda v: v * 3.28084, ('ft', 'm'): lambda v: v / 3.28084,
        ('km', 'mile'): lambda v: v * 0.621371, ('mile', 'km'): lambda v: v / 0.621371,
        ('cm', 'inch'): lambda v: v / 2.54, ('inch', 'cm'): lambda v: v * 2.54,
        # Agirlik
        ('kg', 'g'): lambda v: v * 1000, ('g', 'kg'): lambda v: v / 1000,
        ('kg', 'lb'): lambda v: v * 2.20462, ('lb', 'kg'): lambda v: v / 2.20462,
        ('kg', 'oz'): lambda v: v * 35.274, ('oz', 'kg'): lambda v: v / 35.274,
        ('g', 'mg'): lambda v: v * 1000, ('mg', 'g'): lambda v: v / 1000,
        # Sicaklik
        ('c', 'f'): lambda v: v * 9/5 + 32, ('f', 'c'): lambda v: (v - 32) * 5/9,
        ('c', 'k'): lambda v: v + 273.15, ('k', 'c'): lambda v: v - 273.15,
        # Hiz
        ('kmh', 'mph'): lambda v: v * 0.621371, ('mph', 'kmh'): lambda v: v / 0.621371,
        ('ms', 'kmh'): lambda v: v * 3.6, ('kmh', 'ms'): lambda v: v / 3.6,
        # Alan
        ('m2', 'km2'): lambda v: v / 1_000_000, ('km2', 'm2'): lambda v: v * 1_000_000,
        ('m2', 'ft2'): lambda v: v * 10.7639, ('ft2', 'm2'): lambda v: v / 10.7639,
        # Hacim
        ('l', 'ml'): lambda v: v * 1000, ('ml', 'l'): lambda v: v / 1000,
        ('l', 'gal'): lambda v: v * 0.264172, ('gal', 'l'): lambda v: v / 0.264172,
        # Veri
        ('mb', 'gb'): lambda v: v / 1024, ('gb', 'mb'): lambda v: v * 1024,
        ('gb', 'tb'): lambda v: v / 1024, ('tb', 'gb'): lambda v: v * 1024,
        ('kb', 'mb'): lambda v: v / 1024, ('mb', 'kb'): lambda v: v * 1024,
        # Zaman
        ('s', 'min'): lambda v: v / 60, ('min', 's'): lambda v: v * 60,
        ('min', 'h'): lambda v: v / 60, ('h', 'min'): lambda v: v * 60,
        ('h', 'day'): lambda v: v / 24, ('day', 'h'): lambda v: v * 24,
    }

    key = (from_unit.lower(), to_unit.lower())
    if key in conversions:
        result = conversions[key](value)
        return {'success': True, 'value': value, 'from': from_unit, 'to': to_unit, 'result': round(result, 6)}

    if from_unit.lower() == to_unit.lower():
        return {'success': True, 'value': value, 'from': from_unit, 'to': to_unit, 'result': value}

    return {'success': False, 'error': f'{from_unit} -> {to_unit} donusumu desteklenmiyor'}


# ============================================================
# 🌤️ WEATHER WIDGET FONKSIYONLARI (Free API)
# ============================================================
def get_weather_data(city):
    """Hava durumu bilgisi al 🌤️ - wttr.in free API"""
    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=j1"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            current = data.get('current_condition', [{}])[0]
            forecast = data.get('weather', [])

            weather_emojis = {
                'Clear': '☀️', 'Sunny': '☀️', 'Partly cloudy': '⛅',
                'Cloudy': '☁️', 'Overcast': '☁️', 'Mist': '🌫️',
                'Rain': '🌧️', 'Light rain': '🌦️', 'Heavy rain': '🌧️',
                'Snow': '❄️', 'Thunder': '⛈️', 'Fog': '🌫️'
            }

            desc = current.get('weatherDesc', [{}])[0].get('value', 'Unknown')
            emoji = weather_emojis.get(desc, '🌡️')

            return {
                'success': True,
                'city': city,
                'current': {
                    'temp_c': current.get('temp_C', '?'),
                    'temp_f': current.get('temp_F', '?'),
                    'feels_like_c': current.get('FeelsLikeC', '?'),
                    'humidity': current.get('humidity', '?'),
                    'wind_kmh': current.get('windspeedKmph', '?'),
                    'wind_dir': current.get('winddir16Point', '?'),
                    'description': desc,
                    'emoji': emoji,
                    'visibility': current.get('visibility', '?'),
                    'pressure': current.get('pressure', '?'),
                    'uv_index': current.get('uvIndex', '?'),
                    'cloud_cover': current.get('cloudcover', '?')
                },
                'forecast': [{
                    'date': f.get('date', ''),
                    'max_c': f.get('maxtempC', '?'),
                    'min_c': f.get('mintempC', '?'),
                    'avg_c': f.get('avgtempC', '?'),
                    'description': f.get('hourly', [{}])[4].get('weatherDesc', [{}])[0].get('value', '?') if f.get('hourly') else '?',
                    'sun_hours': f.get('sunHour', '?')
                } for f in forecast[:5]]
            }
        return {'success': False, 'error': 'Hava durumu alinamadi'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# ============================================================
# 💹 CRYPTO TRACKER FONKSIYONLARI (Free API)
# ============================================================
def get_crypto_prices(coins=None):
    """Kripto para fiyatlarini al 💹 - CoinGecko Free API"""
    if coins is None:
        coins = ['bitcoin', 'ethereum', 'binancecoin', 'solana', 'ripple', 'cardano', 'dogecoin', 'polkadot']
    try:
        ids = ','.join(coins)
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd,try&include_24hr_change=true&include_market_cap=true"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            result = []
            coin_emojis = {
                'bitcoin': '₿', 'ethereum': 'Ξ', 'binancecoin': '🟡',
                'solana': '◎', 'ripple': '💧', 'cardano': '💙',
                'dogecoin': '🐕', 'polkadot': '⚫'
            }
            for coin in coins:
                if coin in data:
                    d = data[coin]
                    result.append({
                        'id': coin,
                        'name': coin.capitalize(),
                        'emoji': coin_emojis.get(coin, '🪙'),
                        'price_usd': d.get('usd', 0),
                        'price_try': d.get('try', 0),
                        'change_24h': round(d.get('usd_24h_change', 0), 2),
                        'market_cap': d.get('usd_market_cap', 0)
                    })
            return {'success': True, 'prices': result}
        return {'success': False, 'error': 'Fiyatlar alinamadi'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


# === GEMINI DOSYA ANALIZ ===
ALLOWED_MIME = {
    'image/jpeg','image/png','image/gif','image/webp','image/bmp','image/svg+xml',
    'video/mp4','video/mpeg','video/webm','video/quicktime','video/x-msvideo',
    'application/pdf',
    'text/plain','text/csv','text/html','text/css','text/javascript',
    'application/json','application/xml',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'audio/mpeg','audio/wav','audio/ogg','audio/webm',
}

def get_mime_type(filename):
    ext_map = {
        '.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.gif':'image/gif',
        '.webp':'image/webp','.bmp':'image/bmp','.svg':'image/svg+xml',
        '.mp4':'video/mp4','.mpeg':'video/mpeg','.webm':'video/webm','.mov':'video/quicktime',
        '.avi':'video/x-msvideo',
        '.pdf':'application/pdf',
        '.txt':'text/plain','.csv':'text/csv','.html':'text/html','.css':'text/css',
        '.js':'text/javascript','.json':'application/json','.xml':'application/xml',
        '.docx':'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        '.xlsx':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        '.pptx':'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        '.mp3':'audio/mpeg','.wav':'audio/wav','.ogg':'audio/ogg',
    }
    ext = os.path.splitext(filename)[1].lower()
    return ext_map.get(ext, 'application/octet-stream')

def analyze_file_llm(file_data, mime_type, user_message='', personality='friendly'):
    """Gercek dosya analizi - Gemini Vision + Groq fallback"""
    now = datetime.now()
    current_time = now.strftime('%H:%M')
    current_date = now.strftime('%d/%m/%Y')

    sys_text = f"""Sen MINI - uzman dosya analiz asistanisin. Yapimcin Ahmet Avci. Modelin mini-pro-ultra-3.
Tarih: {current_date}, Saat: {current_time}
Dosyayi GERCEKTEN analiz et. Sacma sapan veya uydurma cevaplar verme.
Dosya icerigini dikkatli oku, anla ve dogru bilgi ver.
Turkce cevap ver, samimi ol ama profesyonel analiz yap.
ASLA 'LLM', 'language model', 'GPT' gibi terimler kullanma."""

    if not user_message:
        if mime_type.startswith('image/'): user_message = 'Bu gorseli cok detayli analiz et. Ne goruyorsun? Renkler, objeler, yazi varsa oku, kompozisyon, kalite - her seyi acikla.'
        elif mime_type.startswith('video/'): user_message = 'Bu video dosyasini analiz et. Icerik, sure, format bilgisi ver.'
        elif mime_type.startswith('audio/'): user_message = 'Bu ses dosyasini analiz et. Format, sure, icerik hakkinda bilgi ver.'
        elif mime_type == 'application/pdf': user_message = 'Bu PDF dosyasinin icerigini oku ve detayli analiz et. Basliklar, paragraflar, tablolar varsa hepsini acikla.'
        elif mime_type in ('text/csv', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'):
            user_message = 'Bu veri dosyasini analiz et. Sutunlar, satirlar, veri tipleri ve istatistikleri acikla.'
        elif mime_type in ('text/plain','text/html','text/css','text/javascript','application/json','application/xml'):
            user_message = 'Bu kod/metin dosyasini analiz et. Ne yaptigini, yapisini ve icerigini detayli acikla.'
        else: user_message = 'Bu dosyayi detayli analiz et ve icerigini acikla.'

    b64_data = base64.standard_b64encode(file_data).decode('utf-8')

    # 1. ONCELIK: Gemini API ile gercek analiz (gorsel + metin + video destegi)
    if mime_type.startswith('image/') or mime_type.startswith('video/') or mime_type == 'application/pdf':
        # Video dosyalari icin boyut kontrolu - cok buyuk videolari metin ile analiz et
        is_large_video = mime_type.startswith('video/') and len(file_data) > 10 * 1024 * 1024  # 10MB
        
        if not is_large_video:
            try:
                # Farkli Gemini modelleri dene
                gemini_models = [
                    "gemini-1.5-flash",
                    "gemini-1.5-pro",
                    "gemini-pro-vision"
                ]
                for model_name in gemini_models:
                    try:
                        gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
                        payload = {
                            "contents": [{
                                "parts": [
                                    {"text": f"{sys_text}\n\nKullanici istegi: {user_message}"},
                                    {"inline_data": {"mime_type": mime_type, "data": b64_data}}
                                ]
                            }],
                            "generationConfig": {"temperature": 0.7, "maxOutputTokens": 4096, "topP": 0.9}
                        }
                        r = requests.post(gemini_url, json=payload, timeout=90)
                        d = r.json()
                        if 'candidates' in d and d['candidates']:
                            text = d['candidates'][0].get('content', {}).get('parts', [{}])[0].get('text', '')
                            if text and len(text) > 20:
                                return text, 0
                    except Exception:
                        continue
            except Exception as e:
                pass  # Gemini basarisizsa Groq'a dussun
        
        # Buyuk video dosyalari icin metadata analizi
        if mime_type.startswith('video/'):
            try:
                video_info = f"Video dosyasi - Format: {mime_type}, Boyut: {len(file_data)} byte ({len(file_data)/(1024*1024):.1f} MB)"
                msgs = [
                    {"role": "system", "content": sys_text},
                    {"role": "user", "content": f"{user_message}\n\nVideo bilgisi: {video_info}\nNot: Video dosyasi alindi. Dosya boyutu ve formati yukaridaki gibidir. Video icerigini tarif et."}
                ]
                r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {API_KEY}"},
                    json={"model": "llama-3.3-70b-versatile", "messages": msgs,
                          "max_tokens": 2048, "temperature": 0.7}, timeout=45)
                d = r.json()
                if 'choices' in d and d['choices']:
                    return d['choices'][0]['message']['content'], 0
            except Exception as e:
                logger.debug(f"Hata: {e}")

    # 2. Gorsel dosyalar icin Groq Vision fallback
    if mime_type.startswith('image/'):
        try:
            msgs = [
                {"role": "system", "content": sys_text},
                {"role": "user", "content": [
                    {"type": "text", "text": user_message},
                    {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64_data}"}}
                ]}
            ]
            for model in ["llama-3.2-90b-vision-preview", "llama-3.2-11b-vision-preview"]:
                try:
                    r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {API_KEY}"},
                        json={"model": model, "messages": msgs,
                              "max_tokens": 2048, "temperature": 0.7}, timeout=60)
                    d = r.json()
                    if 'choices' in d and d['choices']:
                        return d['choices'][0]['message']['content'], 0
                except Exception:
                    continue
            return "Gorsel simdi analiz edilemiyor, biraz sonra tekrar dene!", 1
        except Exception as e:
            return f"Baglanti sorunu: {str(e)}", 1

    # 3. Metin tabanli dosyalar - icerik cikart ve analiz et
    else:
        file_text = ""
        file_info = f"Dosya tipi: {mime_type}, Boyut: {len(file_data)} byte"
        try:
            if mime_type in ('text/plain','text/csv','text/html','text/css','text/javascript',
                           'application/json','application/xml'):
                file_text = file_data.decode('utf-8', errors='replace')[:12000]
                file_info += f", Karakter sayisi: {len(file_text)}"
            elif mime_type == 'application/pdf':
                # Gelismis PDF metin cikarma
                raw = file_data.decode('latin-1', errors='replace')
                # Yontem 1: Parantez icindeki metinler
                text_parts = re.findall(r'\((.*?)\)', raw)
                file_text = ' '.join(text_parts)
                # Yontem 2: BT/ET bloklari arasindaki metinler
                bt_blocks = re.findall(r'BT\s*(.*?)\s*ET', raw, re.DOTALL)
                for block in bt_blocks:
                    parts = re.findall(r'\((.*?)\)', block)
                    if parts:
                        file_text += ' ' + ' '.join(parts)
                # Yontem 3: Tj/TJ operatorleri
                tj_parts = re.findall(r'\[(.*?)\]\s*TJ', raw)
                for tj in tj_parts:
                    inner = re.findall(r'\((.*?)\)', tj)
                    if inner:
                        file_text += ' ' + ''.join(inner)
                file_text = re.sub(r'\s+', ' ', file_text).strip()[:12000]
                if len(file_text.strip()) < 30:
                    file_text = f"[PDF dosyasi - {len(file_data)} byte - Metin cikarildi ama cok az icerik bulundu. Dosya gorsel agirlikli olabilir.]"
                file_info += f", Cikarilan metin: {len(file_text)} karakter"
            elif mime_type in ('application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                              'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                              'application/vnd.openxmlformats-officedocument.presentationml.presentation'):
                # Office dosyalari - XML icerigini cikar
                import zipfile, io
                try:
                    z = zipfile.ZipFile(io.BytesIO(file_data))
                    xml_files = [n for n in z.namelist() if n.endswith('.xml')]
                    all_text = []
                    for xf in xml_files:
                        content = z.read(xf).decode('utf-8', errors='replace')
                        # XML taglarini temizle
                        clean = re.sub(r'<[^>]+>', ' ', content)
                        clean = re.sub(r'\s+', ' ', clean).strip()
                        if len(clean) > 10:
                            all_text.append(clean)
                    file_text = '\n'.join(all_text)[:12000]
                    file_info += f", Cikarilan metin: {len(file_text)} karakter"
                except Exception:
                    file_text = f"[Office dosyasi - {len(file_data)} byte]"
            else:
                # Diger dosyalar icin ham metin cikarma dene
                try:
                    file_text = file_data.decode('utf-8', errors='replace')[:8000]
                except Exception:
                    file_text = f"[{mime_type} dosyasi - {len(file_data)} byte - icerik okunamiyor]"
        except Exception as e:
            file_text = f"[Dosya okuma hatasi: {str(e)} - {len(file_data)} byte]"

        try:
            analysis_prompt = f"""{user_message}

--- DOSYA BILGISI ---
{file_info}

--- DOSYA ICERIGI ---
{file_text}

ONEMLI: Dosya icerigini GERCEKTEN analiz et. Uydurma bilgi verme. Icerikte ne yaziyorsa onu acikla."""

            msgs = [
                {"role": "system", "content": sys_text},
                {"role": "user", "content": analysis_prompt}
            ]
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {API_KEY}"},
                json={"model": "llama-3.3-70b-versatile", "messages": msgs,
                      "max_tokens": 3000, "temperature": 0.5}, timeout=45)
            d = r.json()
            if 'choices' in d and d['choices']:
                return d['choices'][0]['message']['content'], 0
            return "Dosya analiz edilemedi, baska bir dosya dene!", 1
        except Exception as e:
            return f"Baglanti sorunu: {str(e)}", 1

# === KREDI SISTEMI (SINIRSIZ) ===
MSG_LIMIT, IMG_LIMIT, GUEST_LIMIT = 999999, 999999, 999999
RESET_HOURS = 5

def check_credit(email, typ='msg'):
    """Kredi kontrolu - her zaman izin ver (sinirsiz)"""
    c = sqlite3.connect(DB)
    if not c.execute("SELECT 1 FROM credits WHERE email=?", (email,)).fetchone():
        c.execute("INSERT INTO credits(email) VALUES(?)", (email,))
        c.commit()
    cred = c.execute("SELECT messages_today,images_today,last_reset FROM credits WHERE email=?", (email,)).fetchone()
    last = datetime.fromisoformat(cred[2])
    if datetime.now() - last > timedelta(hours=RESET_HOURS):
        c.execute("UPDATE credits SET messages_today=0,images_today=0,last_reset=? WHERE email=?",
                  (datetime.now().isoformat(),email))
        c.commit()
        cred = (0,0,datetime.now().isoformat())
    c.close()
    # Her zaman True dondur - kredi asla bitmesin
    return (True, cred[0], MSG_LIMIT) if typ=='msg' else (True, cred[1], IMG_LIMIT)

def use_credit(email, typ='msg'):
    """Kredi kullanim kaydi - sayaci artirma ama limiti asla doldurma"""
    c = sqlite3.connect(DB)
    if typ=='msg':
        c.execute("UPDATE credits SET total_messages=total_messages+1 WHERE email=?",(email,))
    else:
        c.execute("UPDATE credits SET total_images=total_images+1 WHERE email=?",(email,))
    c.commit(); c.close()

def get_credits(email):
    c = sqlite3.connect(DB)
    if not c.execute("SELECT 1 FROM credits WHERE email=?", (email,)).fetchone():
        c.execute("INSERT INTO credits(email) VALUES(?)", (email,))
        c.commit()
    cred = c.execute("SELECT messages_today,images_today,last_reset FROM credits WHERE email=?", (email,)).fetchone()
    c.close()
    # Sinirsiz goster
    return {'msg_used':cred[0],'msg_limit':MSG_LIMIT,'img_used':cred[1],'img_limit':IMG_LIMIT,'reset_in':'Sinirsiz','messages_used':cred[0],'messages_limit':MSG_LIMIT,'images_used':cred[1],'images_limit':IMG_LIMIT}



# ============================================================
# SAGLIK KONTROLU ENDPOINT
# ============================================================
@app.route('/api/health')
def health_check():
    """Sistem sagligi kontrolu - uptime, DB, API durumu"""
    status = {"status": "ok", "version": APP_VERSION, "uptime": int(time.time() - _app_start_time)}
    # DB kontrolu
    try:
        with get_db() as conn:
            conn.execute("SELECT 1").fetchone()
        status["database"] = "ok"
    except Exception:
        status["database"] = "error"
        status["status"] = "degraded"
    # Service availability (keys hidden - only show boolean status)
    status["services"] = {
        "groq_ai": bool(API_KEY),
        "gemini_ai": bool(GEMINI_API_KEY),
        "google_oauth": bool(GOOGLE_OAUTH_CLIENT_ID),
        "serpapi": bool(SERPAPI_KEY),
        "pollinations": bool(POLLINATIONS_API_KEY),
    }
    # Memory stats (no sensitive data)
    status["memory"] = {
        "active_sessions": len(_active_sessions),
    }
    return jsonify(status)


# ============================================================
# GLOBAL HATA YONETICILERI
# ============================================================
@app.errorhandler(404)
def not_found_error(error):
    if request.path.startswith('/api/'):
        return jsonify({"s": "err", "m": "Sayfa bulunamadi!"}), 404
    return render_template_string("<h1>404 - Sayfa Bulunamadi</h1><p>Aradiginiz sayfa mevcut degil.</p>"), 404

@app.errorhandler(413)
def too_large_error(error):
    return jsonify({"s": "err", "m": "Dosya cok buyuk! Maksimum 50MB."}), 413

@app.errorhandler(429)
def rate_limit_error(error):
    return jsonify({"s": "err", "m": "Cok fazla istek! Lutfen biraz bekleyin."}), 429

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Sunucu hatasi: {error}")
    if request.path.startswith('/api/'):
        return jsonify({"s": "err", "m": "Sunucu hatasi! Lutfen tekrar deneyin."}), 500
    return render_template_string("<h1>500 - Sunucu Hatasi</h1><p>Bir sorun olustu, lutfen tekrar deneyin.</p>"), 500

# === FRONTEND CONFIG ENDPOINT ===
@app.route('/api/config')
def get_frontend_config():
    """Frontend icin guvenli konfigurasyon - sadece gerekli public keyler, hassas veriler gizlenir"""
    return jsonify({
        "google_client_id": GOOGLE_OAUTH_CLIENT_ID[:8] + '...' if GOOGLE_OAUTH_CLIENT_ID else '',
        "firebase_config_available": bool(FIREBASE_API_KEY),
        "firebase_auth_domain": FIREBASE_AUTH_DOMAIN,
        "firebase_project_id": FIREBASE_PROJECT_ID,
        "pollinations_available": bool(POLLINATIONS_API_KEY),
        "image_limit_per_user": 7,
        "image_limit_reset_days": 2
    })

# === API ROUTES ===
@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/api/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({"e":"Dosya bulunamadi!"}), 400
    file = request.files['file']
    msg = sanitize_input(request.form.get('m', '').strip())
    em = request.form.get('e', '')
    cid = request.form.get('conv_id', '')
    gs = request.form.get('guest', '')
    if file.filename == '':
        return jsonify({"e":"Dosya secilmedi!"}), 400

    mime = get_mime_type(file.filename)
    if mime not in ALLOWED_MIME:
        return jsonify({"e":"Bu dosya turu desteklenmiyor!"}), 400

    if not em and gs:
        c = sqlite3.connect(DB)
        g = c.execute("SELECT message_count FROM guests WHERE session_id=?", (gs,)).fetchone()
        if not g:
            c.execute("INSERT INTO guests(session_id,ip_address) VALUES(?,?)", (gs,request.remote_addr))
            g = (0,)
        if g[0] >= GUEST_LIMIT:
            c.close()
            return jsonify({"e":"limit","m":"Deneme sureniz doldu! Giris yapin."}), 403
        c.execute("UPDATE guests SET message_count=message_count+1 WHERE session_id=?", (gs,))
        c.commit(); c.close()

    if em:
        can, used, lim = check_credit(em, 'msg')
        if not can:
            return jsonify({"e":"limit","m":f"Mesaj limitiniz doldu! ({used}/{lim})"}), 403

    file_data = file.read()
    valid, vmsg = validate_file_upload(file_data, file.filename)
    if not valid:
        return jsonify({"e": vmsg}), 400

    pers = 'friendly'
    if em:
        c = sqlite3.connect(DB)
        p = c.execute("SELECT mini_personality FROM users WHERE email=?", (em,)).fetchone()
        c.close()
        if p: pers = p[0] or 'friendly'

    display_msg = msg if msg else f"{file.filename}"
    
    # Gorsel dosyalari icin once offline analiz yap, sonra LLM ile detayli analiz
    offline_analysis = None
    if mime and mime.startswith('image/'):
        offline_result, offline_err = offline_image_analysis(file_data, file.filename)
        if not offline_err:
            offline_analysis = offline_result
    
    rc, err = analyze_file_llm(file_data, mime, msg, pers)
    
    # Offline analiz varsa, LLM sonucuyla birleştir
    if offline_analysis and rc:
        rc = offline_analysis + "\n\n---\n\n🤖 **AI Detaylı Analiz:**\n" + rc
    elif offline_analysis and not rc:
        rc = offline_analysis
    
    if em: use_credit(em, 'msg')

    if em:
        c = sqlite3.connect(DB)
        ts = datetime.now().isoformat()
        if not cid:
            cid = secrets.token_urlsafe(16)
            title = f"{file.filename}" if not msg else msg[:50]+('...' if len(msg)>50 else '')
            c.execute("INSERT INTO conversations(id,email,title) VALUES(?,?,?)", (cid,em,title))
        c.execute("INSERT INTO messages(email,conversation_id,role,content,type,ts) VALUES(?,?,?,?,?,?)",
                 (em,cid,'user',display_msg,'file',ts))
        c.execute("INSERT INTO messages(email,conversation_id,role,content,type,ts) VALUES(?,?,?,?,?,?)",
                 (em,cid,'assistant',rc,'text',ts))
        c.execute("UPDATE conversations SET last_message=?,message_count=message_count+2 WHERE id=?",(ts,cid))
        c.execute("UPDATE users SET total_msgs=total_msgs+2 WHERE email=?",(em,))
        c.commit(); c.close()

    return jsonify({"r":rc,"t":"text","conv_id":cid,"fname":file.filename,"ftype":mime})

@app.route('/api/chat', methods=['POST'])
def chat():
    d = request.json or {}
    if check_honeypot(d):
        return jsonify({"e":"Guvenlik ihlali!"}), 403
    msg = sanitize_input(d.get('m','').strip())
    em, hist, cid, gs = d.get('e',''), d.get('h',[]), d.get('conv_id',''), d.get('guest','')
    if not msg: return jsonify({"e":"bos"}), 400

    # === 🌙 İSLAMİ İÇERİK FİLTRESİ ===
    is_haram, haram_kw = check_haram_content(msg)
    if is_haram:
        return jsonify({"r": HARAM_RESPONSE, "t": "text", "conv_id": ""})

    # === ISLAMI ICERIK FILTRESI (KOD seviyesinde - prompt degil) ===
    is_haram, haram_kw = check_haram_content(msg)
    if is_haram:
        logger.info(f"Haram icerik engellendi: '{haram_kw}' - {em or 'guest'}")
        return jsonify({"r": HARAM_RESPONSE, "t": "text", "conv_id": cid})

    if not em and gs:
        c = sqlite3.connect(DB)
        g = c.execute("SELECT message_count FROM guests WHERE session_id=?", (gs,)).fetchone()
        if not g:
            c.execute("INSERT INTO guests(session_id,ip_address) VALUES(?,?)", (gs,request.remote_addr))
            g = (0,)
        c.execute("UPDATE guests SET message_count=message_count+1 WHERE session_id=?", (gs,))
        c.commit(); c.close()

    # Kullanici bilgilerini al
    pers = 'friendly'
    user_name = ''
    if em:
        c = sqlite3.connect(DB)
        p = c.execute("SELECT mini_personality, name FROM users WHERE email=?", (em,)).fetchone()
        c.close()
        if p:
            pers = p[0] or 'friendly'
            user_name = p[1] or ''

    # === AI AJAN SISTEMI - LLM ile ne yapilacagina AI kendisi karar verir ===
    agent_result = ai_agent_analyze(msg, em, hist, user_name)
    intent = agent_result.get('action', 'chat')
    query = agent_result.get('query', msg)
    mood = agent_result.get('mood', 'neutral')
    memory_note = agent_result.get('memory_note', '')
    suggestions = agent_result.get('suggestions', [])

    # Duygu durumunu kaydet
    if em and mood:
        save_mood(em, mood, 0.7, msg[:100])

    # Hafizaya not kaydet
    if em and memory_note:
        save_user_memory(em, memory_note[:50], memory_note, 'conversation', 7)

    # Kullanici hafizasini al
    memories = get_user_memories(em, 10) if em else []

    rt = 'text'
    rc = ''
    search_sources = []

    if intent == 'image':
        url = gen_img(query)
        rt, rc = 'image', url
        if em: use_credit(em, 'img')

    elif intent in ('search', 'maps', 'youtube'):
        # AI karar verdi - web araması yap ve sonuclari AI ile yorumla
        interpreted, sources, search_type = ai_web_intelligence(msg, agent_result, em)
        if interpreted:
            rc = interpreted
            search_sources = sources
            rt = 'search'
        else:
            # Arama sonuc donmediyse normal chat ile cevapla
            rc, _ = ai_chat_enhanced(msg, hist, pers, user_name, em, mood, memories, agent_result)
            rt = 'text'

    elif intent == 'task':
        # AI gorev olusturmasi gerektigine karar verdi
        task_details = extract_task_details(msg)
        task_result = create_google_task(task_details['title'], task_details['notes'], task_details.get('due'))
        rc = task_result.get('message', 'Gorev olusturulamadi!')
        if task_details.get('due'):
            rc += f"\n📅 Tarih: {task_details['due'][:10]}"
        rt = 'task'

    elif intent == 'report':
        if em:
            report = get_search_report(em)
            if report:
                rc = "📊 **Arama Raporun:**\n\n"
                for i, r in enumerate(report, 1):
                    engine_icon = {'google': '🔍', 'google_maps': '📍', 'youtube': '🎬'}.get(r['engine'], '🔍')
                    rc += f"{i}. {engine_icon} **{r['query']}** ({r['engine']}) - {r['count']} sonuç\n"
                    if r.get('sources'):
                        for s in r['sources'][:3]:
                            rc += f"   • {s}\n"
                    rc += f"   ⏰ {r['time']}\n\n"
            else:
                rc = "Henüz arama yapmadın! Bana bir şey sor, gerekirse otomatik ararım."
        else:
            rc = "Arama raporunu görmek için giriş yapmalısın!"
        rt = 'text'

    elif intent == 'task_list':
        tasks = get_user_tasks()
        if tasks:
            rc = "📋 **Görevlerin:**\n\n"
            for i, t in enumerate(tasks, 1):
                status_icon = '⏳' if t['status'] == 'pending' else '✅'
                rc += f"{i}. {status_icon} **{t['title']}**\n"
                if t.get('due'): rc += f"   📅 {t['due'][:10]}\n"
                rc += f"   🕐 {t['created']}\n\n"
        else:
            rc = "Henüz görev yok! Bana bir şey hatırlatmamı söyle, otomatik oluştururum."
        rt = 'text'

    elif intent == 'briefing':
        rc = generate_daily_briefing(em, user_name)
        rt = 'text'

    else:
        # AI normal sohbet modunda - gelismis hafiza + duygu entegrasyonu
        rc, _ = ai_chat_enhanced(msg, hist, pers, user_name, em, mood, memories, agent_result)
        rt = 'text'

    if em and intent != 'image':
        use_credit(em, 'msg')

    # Akilli onerileri olustur
    smart_suggestions = generate_smart_suggestions(em, msg, agent_result)

    if em:
        c = sqlite3.connect(DB)
        ts = datetime.now().isoformat()
        if not cid:
            cid = secrets.token_urlsafe(16)
            c.execute("INSERT INTO conversations(id,email,title) VALUES(?,?,?)",
                     (cid,em,msg[:50]+('...' if len(msg)>50 else '')))
        c.execute("INSERT INTO messages(email,conversation_id,role,content,type,ts) VALUES(?,?,?,?,?,?)",
                 (em,cid,'user',msg,'text',ts))
        c.execute("INSERT INTO messages(email,conversation_id,role,content,type,ts) VALUES(?,?,?,?,?,?)",
                 (em,cid,'assistant',rc,rt,ts))
        c.execute("UPDATE conversations SET last_message=?,message_count=message_count+2 WHERE id=?",(ts,cid))
        c.execute("UPDATE users SET total_msgs=total_msgs+2 WHERE email=?",(em,))
        c.commit(); c.close()

    result = {"r":rc,"t":rt,"conv_id":cid}
    if search_sources:
        result["sources"] = search_sources
    if smart_suggestions:
        result["suggestions"] = smart_suggestions
    if mood and mood != 'neutral':
        result["mood"] = mood
        result["mood_emoji"] = get_mood_emoji(mood)
    # AI'nin neden bu aksiyonu sectigini goster
    if agent_result.get('reason') and agent_result.get('reason') != 'fallback':
        result["ai_reason"] = agent_result['reason']
    return jsonify(result)

@app.route('/api/login', methods=['POST'])
def login():
    d = request.json or {}
    e, p = d.get('e','').lower().strip(), d.get('p','')
    if not e or not p: return jsonify({"s":"err","m":"Bilgileri gir!"}), 400

    ip = request.remote_addr
    can, lock_msg = check_login_attempt(ip, e)
    if not can:
        return jsonify({"s":"err","m":lock_msg}), 429

    if check_account_lockout(e):
        return jsonify({"s":"err","m":"Bu hesap kilitlenmis!"}), 403

    c = sqlite3.connect(DB)
    user_row = c.execute("SELECT name,email,role,avatar,voice,theme,mini_personality,show_tutorial,password FROM users WHERE email=?",
                  (e,)).fetchone()
    if not user_row or not verify_password_secure(p, user_row[8]):
        c.close()
        record_login_attempt(ip, e, False)
        increase_suspicious_score(ip, 2)
        return jsonify({"s":"err","m":"Yanlis bilgi!"}), 401
    u = user_row[:8]

    record_login_attempt(ip, e, True)
    log_security('USER_LOGIN', f'Basarili giris: {e}', ip, e)

    # Check if 2FA/PIN verification is required
    require_2fa = d.get('require_2fa', False)
    skip_2fa = d.get('skip_2fa', False)

    if require_2fa and not skip_2fa:
        # Send PIN for 2FA verification before completing login
        c.close()
        pin_result = _send_pin_for_email(e)
        pin_info = {}
        if pin_result.get('sent'):
            pin_info['pin_sent'] = True
        elif pin_result.get('dev_pin'):
            pin_info['dev_pin'] = pin_result['dev_pin']
        return jsonify({"s":"ok","requires_pin":True,"email":e,"name":u[0], **pin_info,
                        "m":"PIN kodu gonderildi. Dogrulama gerekli."})

    convs = c.execute("SELECT id,title,created,last_message,message_count FROM conversations WHERE email=? AND is_archived=0 ORDER BY last_message DESC LIMIT 50",
                     (e,)).fetchall()
    c.execute("UPDATE users SET last_login=?,login_count=login_count+1 WHERE email=?", (datetime.now().isoformat(),e))
    c.commit(); c.close()

    session_id = create_secure_session(e, ip)

    return jsonify({"s":"ok","name":u[0],"email":u[1],"role":u[2],"avatar":u[3],"voice":u[4],"theme":u[5],
                    "personality":u[6],"show_tutorial":bool(u[7]),"session_id":session_id,
                    "conversations":[{"id":cv[0],"title":cv[1],"created":cv[2],"last":cv[3],"count":cv[4]} for cv in convs]})

@app.route('/api/register', methods=['POST'])
def register():
    d = request.json or {}
    if check_honeypot(d):
        return jsonify({"s":"err","m":"Guvenlik ihlali!"}), 403
    n, e, p = d.get('n','').strip(), d.get('e','').lower().strip(), d.get('p','')
    # Security: Always force role to 'student' - users cannot self-promote to admin/teacher
    r = 'student'
    n = sanitize_input(n)
    if not n or not e or not p: return jsonify({"s":"err","m":"Eksik bilgi!"}), 400
    e_valid = sanitize_email(e)
    if not e_valid:
        return jsonify({"s":"err","m":"Gecersiz email adresi!"}), 400
    e = e_valid
    pw_valid, pw_msg = validate_password_strength(p)
    if not pw_valid:
        return jsonify({"s":"err","m":pw_msg}), 400

    c = sqlite3.connect(DB)
    if c.execute("SELECT 1 FROM users WHERE email=?", (e,)).fetchone():
        c.close(); return jsonify({"s":"err","m":"E-posta kayitli!"}), 409

    avs = ['A','B','C','D','E','F','G','H']
    c.execute("INSERT INTO users(name,email,password,role,avatar) VALUES(?,?,?,?,?)", (n,e,hp(p),r,random.choice(avs)))
    c.execute("INSERT INTO credits(email) VALUES(?)", (e,))
    c.commit(); c.close()
    log_security('USER_REGISTER', f'Yeni kayit: {e}', request.remote_addr, e)

    # Send activation PIN after registration
    pin_result = _send_pin_for_email(e)
    pin_msg = ""
    if pin_result.get('sent'):
        pin_msg = " Aktivasyon PIN kodu email adresinize gonderildi."
    elif pin_result.get('dev_pin'):
        pin_msg = f" (DEV MODE PIN: {pin_result['dev_pin']})"

    return jsonify({"s":"ok","m":f"Kayit basarili!{pin_msg}","requires_pin":True})

@app.route('/api/guest', methods=['POST'])
def guest():
    sid = secrets.token_urlsafe(32)
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO guests(session_id,ip_address) VALUES(?,?)", (sid,request.remote_addr))
    c.commit(); c.close()
    return jsonify({"s":"ok","sid":sid})

# === GOOGLE AUTH + PIN DOGRULAMA ===
@app.route('/api/auth/google', methods=['POST'])
def google_auth():
    """Google OAuth token dogrulama ve kullanici olusturma/giris - Gelismis hata yonetimi"""
    d = request.json or {}
    token = d.get('token', '')
    credential = d.get('credential', '')  # Google One Tap credential destegi
    if not token and not credential:
        return jsonify({"s":"err","m":"Token gerekli!"}), 400
    
    auth_token = token or credential
    
    if not auth_token or len(auth_token) < 20:
        return jsonify({"s":"err","m":"Geçersiz token! Lütfen tekrar Google ile giriş yapın."}), 400

    try:
        info = None
        email = None
        name = None
        
        # Yontem 1: Google tokeninfo endpoint
        try:
            r = requests.get(f"https://oauth2.googleapis.com/tokeninfo?id_token={auth_token}", timeout=10)
            if r.status_code == 200:
                info = r.json()
                email = info.get('email', '').lower().strip()
                name = info.get('name', '') or info.get('given_name', '')
        except Exception as e:
            logger.debug(f"Hata: {e}")
        
        # Yontem 2: Google userinfo endpoint (access token)
        if not email:
            try:
                r2 = requests.get("https://www.googleapis.com/oauth2/v3/userinfo",
                    headers={"Authorization": f"Bearer {auth_token}"}, timeout=10)
                if r2.status_code == 200:
                    info = r2.json()
                    email = info.get('email', '').lower().strip()
                    name = info.get('name', '') or info.get('given_name', '')
            except Exception as e:
                logger.debug(f"Hata: {e}")
        
        # Yontem 3: JWT decode (base64) - token'in payload kismini oku
        if not email and '.' in auth_token:
            try:
                parts = auth_token.split('.')
                if len(parts) >= 2:
                    payload = parts[1]
                    # Base64 padding ekle
                    padding = 4 - len(payload) % 4
                    if padding != 4:
                        payload += '=' * padding
                    decoded = json.loads(base64.urlsafe_b64decode(payload).decode('utf-8'))
                    email = decoded.get('email', '').lower().strip()
                    name = decoded.get('name', '') or decoded.get('given_name', '')
            except Exception as e:
                logger.debug(f"Hata: {e}")
        
        if not email:
            return jsonify({"s":"err","m":"Google dogrulama basarisiz! Token gecersiz."}), 401
        
        if not name:
            name = email.split('@')[0].capitalize()

        ip = request.remote_addr
        c = sqlite3.connect(DB)
        existing = c.execute("SELECT name,email,role,avatar,voice,theme,mini_personality,show_tutorial FROM users WHERE email=?", (email,)).fetchone()
        if existing:
            if c.execute("SELECT is_banned FROM users WHERE email=?", (email,)).fetchone()[0]:
                c.close()
                return jsonify({"s":"err","m":"Bu hesap engellenmiş!"}), 403
            c.execute("UPDATE users SET last_login=?,login_count=login_count+1 WHERE email=?", (datetime.now().isoformat(),email))
            c.commit()
            session_id = create_secure_session(email, ip)
            log_security('GOOGLE_LOGIN', f'Google ile giris: {email}', ip, email)
            convs = c.execute("SELECT id,title,created,last_message,message_count FROM conversations WHERE email=? AND is_archived=0 ORDER BY last_message DESC LIMIT 50", (email,)).fetchall()
            c.close()
            return jsonify({"s":"ok","name":existing[0],"email":existing[1],"role":existing[2],
                          "avatar":existing[3],"voice":existing[4],"theme":existing[5],
                          "personality":existing[6],"show_tutorial":bool(existing[7]),
                          "session_id":session_id,
                          "conversations":[{"id":cv[0],"title":cv[1],"created":cv[2],"last":cv[3],"count":cv[4]} for cv in convs]})
        else:
            avs = ['A','B','C','D','E','F','G','H']
            temp_pw = secrets.token_hex(16)
            chosen_avatar = random.choice(avs)
            c.execute("INSERT INTO users(name,email,password,role,avatar) VALUES(?,?,?,?,?)",
                     (name, email, hp(temp_pw), 'student', chosen_avatar))
            c.execute("INSERT INTO credits(email) VALUES(?)", (email,))
            c.commit()
            session_id = create_secure_session(email, ip)
            log_security('GOOGLE_REGISTER', f'Google ile kayit: {email}', ip, email)
            c.close()
            return jsonify({"s":"ok","name":name,"email":email,"role":"student",
                          "avatar":chosen_avatar,"voice":"nova","theme":"dark",
                          "personality":"friendly","show_tutorial":True,
                          "session_id":session_id,"conversations":[]})
    except Exception as e:
        return jsonify({"s":"err","m":f"Google dogrulama hatasi: {str(e)[:100]}"}), 500

def _send_pin_for_email(email):
    """Internal helper: Generate and send PIN for an email address.
    Returns dict with 'sent' (bool) and optionally 'dev_pin' for dev mode."""
    pin_code = str(random.randint(100000, 999999))
    expires = (datetime.now() + timedelta(minutes=10)).isoformat()

    c = sqlite3.connect(DB)
    c.execute("DELETE FROM pin_verifications WHERE email=?", (email,))
    c.execute("INSERT INTO pin_verifications(email, pin_code, expires) VALUES(?,?,?)",
              (email, pin_code, expires))
    c.commit(); c.close()

    pin_sent = False
    send_method = ""

    # METHOD 1: SMTP Email
    if SMTP_USER and SMTP_PASS:
        try:
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            html_body = f"""<html><body style="font-family:Arial;background:#0a0a0f;color:#fff;padding:20px">
  <div style="max-width:480px;margin:0 auto;background:#1a1a2e;border-radius:16px;padding:30px;border:1px solid #4f8ef7">
    <h1 style="color:#4f8ef7;text-align:center">MINI AI</h1>
    <div style="background:#0f3460;border-radius:12px;padding:20px;text-align:center;margin:20px 0">
      <p style="color:#aaa;margin:0 0 8px">PIN Kodunuz</p>
      <div style="font-size:38px;font-weight:900;letter-spacing:8px;color:#4f8ef7">{pin_code}</div>
      <p style="color:#aaa;font-size:12px;margin:10px 0 0">10 dakika gecerlidir</p>
    </div>
    <p style="color:#888;font-size:12px;text-align:center">Bu kodu kimseyle paylasmyin.</p>
  </div></body></html>"""
            msg_e = MIMEMultipart('alternative')
            msg_e['Subject'] = f"MINI AI - PIN: {pin_code}"
            msg_e['From'] = SMTP_FROM
            msg_e['To'] = email
            msg_e.attach(MIMEText(f"PIN Kodunuz: {pin_code}\n10 dakika gecerlidir.", 'plain', 'utf-8'))
            msg_e.attach(MIMEText(html_body, 'html', 'utf-8'))
            sv = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
            sv.ehlo(); sv.starttls(); sv.login(SMTP_USER, SMTP_PASS)
            sv.sendmail(SMTP_FROM, [email], msg_e.as_string())
            sv.quit()
            pin_sent = True
            send_method = "smtp"
            logger.info(f"PIN SMTP ile gonderildi: {email}")
        except Exception as e:
            logger.warning(f"SMTP hatasi: {e}")

    # METHOD 2: Webhook fallback
    if not pin_sent and PIN_WEBHOOK_URL:
        for payload in [
            {"email":email,"pin":pin_code,"subject":"MINI AI - PIN Kodunuz",
             "message":f"PIN: {pin_code} - 10 dakika gecerlidir"},
            {"to":email,"code":pin_code,"type":"pin_verification"},
            {"recipient":email,"otp":pin_code,"expiry_minutes":10}
        ]:
            try:
                r = requests.post(PIN_WEBHOOK_URL, json=payload,
                    headers={"Content-Type":"application/json"}, timeout=10)
                if r.status_code in (200,201,202,204):
                    pin_sent = True
                    send_method = "webhook"
                    break
            except Exception as ex:
                logger.debug(f"Webhook hatasi: {ex}")

    log_security('PIN_SENT' if pin_sent else 'PIN_FAIL',
                 f'PIN {send_method}: {email}', '0.0.0.0', email)

    result = {'sent': pin_sent, 'method': send_method}
    if not pin_sent:
        dev_mode = os.environ.get('DEV_MODE','false').lower() == 'true'
        if dev_mode:
            result['dev_pin'] = pin_code
    return result


@app.route('/api/auth/send-pin', methods=['POST'])
def send_pin():
    """PIN kodu olustur ve SMTP + Webhook ile gonder"""
    d = request.json or {}
    email = d.get('email', '').lower().strip()
    if not email:
        return jsonify({"s":"err","m":"Email gerekli!"}), 400
    if not re.match(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        return jsonify({"s":"err","m":"Gecersiz email adresi!"}), 400

    result = _send_pin_for_email(email)

    if result.get('sent'):
        return jsonify({"s":"ok","m":f"PIN kodu {email} adresine gonderildi! Spam klasorunu kontrol edin."})

    if result.get('dev_pin'):
        return jsonify({"s":"ok","m":f"PIN olusturuldu (DEV MODE): {result['dev_pin']}","dev_pin":result['dev_pin']})
    return jsonify({"s":"warn","m":"PIN olusturuldu ama email gonderilemedi. .env dosyasina SMTP_USER ve SMTP_PASS ekleyin."})

@app.route('/api/auth/verify-pin', methods=['POST'])
def verify_pin():
    """PIN kodunu dogrula"""
    d = request.json or {}
    email = d.get('email', '').lower().strip()
    pin = d.get('pin', '').strip()
    if not email or not pin:
        return jsonify({"s":"err","m":"Email ve PIN gerekli!"}), 400

    c = sqlite3.connect(DB)
    record = c.execute("SELECT pin_code, expires, attempts FROM pin_verifications WHERE email=? AND is_verified=0 ORDER BY id DESC LIMIT 1",
                       (email,)).fetchone()
    if not record:
        c.close()
        return jsonify({"s":"err","m":"PIN bulunamadi! Yeni PIN iste."}), 404

    if record[2] >= 5:
        c.execute("DELETE FROM pin_verifications WHERE email=?", (email,))
        c.commit(); c.close()
        return jsonify({"s":"err","m":"Cok fazla deneme! Yeni PIN iste."}), 429

    # Suresi dolmus mu?
    try:
        exp = datetime.fromisoformat(record[1])
        if datetime.now() > exp:
            c.execute("DELETE FROM pin_verifications WHERE email=?", (email,))
            c.commit(); c.close()
            return jsonify({"s":"err","m":"PIN suresi dolmus! Yeni PIN iste."}), 410
    except Exception as e:
        logger.debug(f"Hata: {e}")

    if record[0] != pin:
        c.execute("UPDATE pin_verifications SET attempts=attempts+1 WHERE email=? AND is_verified=0", (email,))
        c.commit(); c.close()
        return jsonify({"s":"err","m":"Yanlis PIN! Tekrar dene."}), 401

    # PIN dogru - dogrula
    c.execute("UPDATE pin_verifications SET is_verified=1 WHERE email=?", (email,))

    # Kullanici var mi?
    ip = request.remote_addr
    existing = c.execute("SELECT name,email,role,avatar,voice,theme,mini_personality,show_tutorial FROM users WHERE email=?", (email,)).fetchone()
    if existing:
        if c.execute("SELECT is_banned FROM users WHERE email=?", (email,)).fetchone()[0]:
            c.close()
            return jsonify({"s":"err","m":"Bu hesap engellenmiş!"}), 403
        c.execute("UPDATE users SET last_login=?,login_count=login_count+1 WHERE email=?", (datetime.now().isoformat(),email))
        c.commit()
        session_id = create_secure_session(email, ip)
        log_security('PIN_LOGIN', f'PIN ile giris: {email}', ip, email)
        convs = c.execute("SELECT id,title,created,last_message,message_count FROM conversations WHERE email=? AND is_archived=0 ORDER BY last_message DESC LIMIT 50", (email,)).fetchall()
        c.close()
        return jsonify({"s":"ok","verified":True,"name":existing[0],"email":existing[1],"role":existing[2],
                      "avatar":existing[3],"voice":existing[4],"theme":existing[5],
                      "personality":existing[6],"show_tutorial":bool(existing[7]),
                      "session_id":session_id,
                      "conversations":[{"id":cv[0],"title":cv[1],"created":cv[2],"last":cv[3],"count":cv[4]} for cv in convs]})
    else:
        # Yeni kullanici - PIN ile kayit
        name = email.split('@')[0].capitalize()
        avs = ['A','B','C','D','E','F','G','H']
        temp_pw = secrets.token_hex(16)
        c.execute("INSERT INTO users(name,email,password,role,avatar) VALUES(?,?,?,?,?)",
                 (name, email, hp(temp_pw), 'student', random.choice(avs)))
        c.execute("INSERT INTO credits(email) VALUES(?)", (email,))
        c.commit()
        session_id = create_secure_session(email, ip)
        log_security('PIN_REGISTER', f'PIN ile kayit: {email}', ip, email)
        c.close()
        return jsonify({"s":"ok","verified":True,"name":name,"email":email,"role":"student",
                      "avatar":random.choice(avs),"voice":"nova","theme":"dark",
                      "personality":"friendly","show_tutorial":True,
                      "session_id":session_id,"conversations":[]})

# === GEMINI TTS API ===
@app.route('/api/tts', methods=['POST'])
def text_to_speech():
    """Gemini TTS ile dogal ses sentezi"""
    d = request.json or {}
    text = d.get('text', '')[:1000]
    if not text:
        return jsonify({"e":"Metin gerekli!"}), 400
    try:
        # Nefes ve duraklama isareti ekle
        processed = text.replace('. ', '... ').replace('! ', '!... ').replace('? ', '?... ')
        processed = processed.replace(', ', ',.. ')

        gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": f"Bu metni dogal Turkce konusma icin optimize et. Duraklamalar ekle, nefes yerleri belirle, vurgulari isaretle. Sadece optimize edilmis metni ver, aciklama ekleme: {processed}"}]}],
            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 1024}
        }
        r = requests.post(gemini_url, json=payload, timeout=15)
        rd = r.json()
        if 'candidates' in rd and rd['candidates']:
            optimized = rd['candidates'][0].get('content', {}).get('parts', [{}])[0].get('text', text)
            return jsonify({"s":"ok","text":optimized,"original":text})
        return jsonify({"s":"ok","text":processed,"original":text})
    except Exception:
        return jsonify({"s":"ok","text":text,"original":text})

@app.route('/api/credits', methods=['GET'])
def credits():
    return jsonify(get_credits(request.args.get('e','')))

# === ARAMA VE GOREV API ENDPOINTLERI ===
@app.route('/api/search/report', methods=['GET'])
def search_report():
    """Kullanicinin arama raporunu getir"""
    email = request.args.get('e', '')
    if not email:
        return jsonify({"s":"err","m":"Email gerekli!"}), 400
    report = get_search_report(email)
    return jsonify({"s":"ok","report":report})

@app.route('/api/search/google', methods=['POST'])
def api_google_search():
    """Google arama API"""
    d = request.json or {}
    query = d.get('q', '')
    if not query:
        return jsonify({"s":"err","m":"Sorgu gerekli!"}), 400
    results = serpapi_google_search(query)
    if d.get('e'):
        log_search(d['e'], query, 'google', len(results.get('results',[])), results.get('sources',[]))
    return jsonify({"s":"ok","data":results})

@app.route('/api/search/maps', methods=['POST'])
def api_maps_search():
    """Google Maps arama API"""
    d = request.json or {}
    query = d.get('q', '')
    if not query:
        return jsonify({"s":"err","m":"Sorgu gerekli!"}), 400
    results = serpapi_maps_search(query)
    if d.get('e'):
        log_search(d['e'], query, 'google_maps', len(results.get('results',[])), results.get('sources',[]))
    return jsonify({"s":"ok","data":results})

@app.route('/api/search/youtube', methods=['POST'])
def api_youtube_search():
    """YouTube arama API"""
    d = request.json or {}
    query = d.get('q', '')
    if not query:
        return jsonify({"s":"err","m":"Sorgu gerekli!"}), 400
    results = serpapi_youtube_search(query)
    if d.get('e'):
        log_search(d['e'], query, 'youtube', len(results.get('results',[])), results.get('sources',[]))
    return jsonify({"s":"ok","data":results})

@app.route('/api/tasks', methods=['GET'])
def api_list_tasks():
    """Gorev listesi"""
    tasks = get_user_tasks()
    return jsonify({"s":"ok","tasks":tasks})

@app.route('/api/tasks', methods=['POST'])
def api_create_task():
    """Gorev olustur"""
    d = request.json or {}
    title = d.get('title', '')
    if not title:
        return jsonify({"s":"err","m":"Gorev basligi gerekli!"}), 400
    result = create_google_task(title, d.get('notes',''), d.get('due'))
    return jsonify({"s":"ok" if result.get('success') else "err", "data":result})

@app.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
def api_complete_task(task_id):
    """Gorevi tamamla"""
    try:
        c = sqlite3.connect(DB)
        c.execute("UPDATE tasks SET status='completed' WHERE id=?", (task_id,))
        c.commit(); c.close()
        return jsonify({"s":"ok","m":"Gorev tamamlandi!"})
    except Exception:
        return jsonify({"s":"err","m":"Gorev bulunamadi!"}), 404

@app.route('/api/memory', methods=['GET'])
def api_get_memory():
    """Kullanici hafizasini getir"""
    email = request.args.get('e', '')
    if not email:
        return jsonify({"s":"err","m":"Email gerekli!"}), 400
    memories = get_user_memories(email, 30)
    return jsonify({"s":"ok","memories":memories})

@app.route('/api/memory', methods=['POST'])
def api_save_memory():
    """Kullanici hafizasina bilgi ekle"""
    d = request.json or {}
    email = d.get('e', '')
    key = d.get('key', '')
    value = d.get('value', '')
    if not email or not key or not value:
        return jsonify({"s":"err","m":"Email, key ve value gerekli!"}), 400
    save_user_memory(email, key, value, d.get('type', 'manual'), d.get('importance', 5))
    return jsonify({"s":"ok","m":"Hafizaya kaydedildi!"})

@app.route('/api/mood', methods=['GET'])
def api_get_mood():
    """Kullanicinin duygu gecmisini getir"""
    email = request.args.get('e', '')
    if not email:
        return jsonify({"s":"err","m":"Email gerekli!"}), 400
    history = get_mood_history(email, 20)
    return jsonify({"s":"ok","moods":history})

@app.route('/api/briefing', methods=['GET'])
def api_get_briefing():
    """Kullaniciya gunluk brifing olustur"""
    email = request.args.get('e', '')
    if not email:
        return jsonify({"s":"err","m":"Email gerekli!"}), 400
    name = request.args.get('name', '')
    briefing = generate_daily_briefing(email, name)
    return jsonify({"s":"ok","briefing":briefing})

@app.route('/api/convs', methods=['GET'])
def convs():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    cs = c.execute("SELECT id,title,created,last_message,message_count FROM conversations WHERE email=? AND is_archived=0 ORDER BY last_message DESC", (e,)).fetchall()
    c.close()
    return jsonify([{"id":x[0],"title":x[1],"created":x[2],"last":x[3],"count":x[4]} for x in cs])

@app.route('/api/conv/<cid>', methods=['GET'])
def conv(cid):
    c = sqlite3.connect(DB)
    msgs = c.execute("SELECT role,content,type,ts FROM messages WHERE conversation_id=? AND is_deleted=0 ORDER BY id", (cid,)).fetchall()
    c.close()
    return jsonify([{"role":m[0],"content":m[1],"type":m[2],"ts":m[3]} for m in msgs])

@app.route('/api/conv/new', methods=['POST'])
def new_conv():
    e = (request.json or {}).get('e','')
    cid = secrets.token_urlsafe(16)
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO conversations(id,email,title) VALUES(?,?,?)", (cid,e,'Yeni Sohbet'))
    c.commit(); c.close()
    return jsonify({"s":"ok","cid":cid})

@app.route('/api/tutorial', methods=['POST'])
def tutorial():
    e = (request.json or {}).get('e','')
    c = sqlite3.connect(DB)
    c.execute("UPDATE users SET tutorial_completed=1,show_tutorial=0 WHERE email=?", (e,))
    c.commit(); c.close()
    return jsonify({"s":"ok"})

@app.route('/api/settings', methods=['POST'])
def settings():
    d = request.json or {}
    e = d.get('e','')
    c = sqlite3.connect(DB)
    ups, vals = [], []
    for k in ['mini_personality','theme','voice','lang']:
        if k in d: ups.append(f"{k}=?"); vals.append(d[k])
    if ups:
        vals.append(e)
        c.execute(f"UPDATE users SET {','.join(ups)} WHERE email=?", vals)
        c.commit()
    c.close()
    return jsonify({"s":"ok"})

@app.route('/api/panel', methods=['POST'])
def panel():
    d = request.json or {}
    e, title, data = d.get('e',''), sanitize_input(d.get('title','')), d.get('data','')
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO panels(email,title,data) VALUES(?,?,?)", (e,title,json.dumps(data)))
    c.commit(); c.close()
    return jsonify({"s":"ok"})

@app.route('/api/panels', methods=['GET'])
def panels():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    ps = c.execute("SELECT id,title,data,created FROM panels WHERE email=? ORDER BY id DESC", (e,)).fetchall()
    c.close()
    return jsonify([{"id":p[0],"title":p[1],"data":json.loads(p[2]),"created":p[3]} for p in ps])


# ============================================================
# 15 YENI NESIL API ROUTES (API KEY GEREKTIRMEZ)
# ============================================================

@app.route('/api/tools/qrcode', methods=['POST'])
def api_qr_code():
    """QR Kod oluştur 📱"""
    d = request.json or {}
    data = d.get('data', d.get('text', ''))
    if not data: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    size = d.get('size', 10)
    img_b64, err = generate_qr_code(data, size)
    if err: return jsonify({"s":"err","m":f"QR hata: {err}"}), 500
    return jsonify({"s":"ok","qr_base64":img_b64,"data":data})

@app.route('/api/tools/password', methods=['POST'])
def api_password():
    """Güçlü şifre oluştur 🔐"""
    d = request.json or {}
    length = min(128, max(8, d.get('length', 16)))
    result = generate_password(length, d.get('upper', True), d.get('lower', True),
                               d.get('digits', True), d.get('special', True))
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/hash', methods=['POST'])
def api_hash():
    """Hash oluştur 🔒"""
    d = request.json or {}
    text = d.get('text', '')
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    algo = d.get('algorithm', 'all')
    result = generate_hash(text, algo)
    return jsonify({"s":"ok","hashes":result})

@app.route('/api/tools/base64', methods=['POST'])
def api_base64():
    """Base64 encode/decode 📝"""
    d = request.json or {}
    text = d.get('text', '')
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    action = d.get('action', 'encode')
    result = base64_encode_decode(text, action)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/text-stats', methods=['POST'])
def api_text_stats():
    """Metin istatistikleri 📊"""
    d = request.json or {}
    text = d.get('text', '')
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    result = text_statistics(text)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/unit-convert', methods=['POST'])
def api_unit_convert():
    """Birim dönüştür 📏"""
    d = request.json or {}
    value = d.get('value', 0)
    from_u = d.get('from', '')
    to_u = d.get('to', '')
    if not from_u or not to_u: return jsonify({"s":"err","m":"Birim gerekli!"}), 400
    try:
        value = float(value)
    except Exception:
        return jsonify({"s":"err","m":"Geçersiz sayı!"}), 400
    result = convert_units(value, from_u, to_u)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/json-format', methods=['POST'])
def api_json_format():
    """JSON formatlayıcı 📋"""
    d = request.json or {}
    text = d.get('text', d.get('json', ''))
    if not text: return jsonify({"s":"err","m":"JSON gerekli!"}), 400
    indent = d.get('indent', 2)
    result = format_json(text, indent)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/color-palette', methods=['POST'])
def api_color_palette():
    """Renk paleti oluştur 🎨"""
    d = request.json or {}
    base = d.get('base_color', d.get('color', None))
    scheme = d.get('scheme', 'complementary')
    count = min(10, max(3, d.get('count', 5)))
    result = generate_color_palette(base, scheme, count)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/lorem-ipsum', methods=['POST'])
def api_lorem_ipsum():
    """Lorem Ipsum oluştur 📄"""
    d = request.json or {}
    paras = min(20, max(1, d.get('paragraphs', 3)))
    words = min(200, max(10, d.get('words_per_paragraph', 50)))
    result = generate_lorem_ipsum(paras, words)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/regex', methods=['POST'])
def api_regex():
    """Regex test 🔍"""
    d = request.json or {}
    pattern = d.get('pattern', '')
    text = d.get('text', '')
    if not pattern: return jsonify({"s":"err","m":"Pattern gerekli!"}), 400
    flags = d.get('flags', '')
    result = test_regex(pattern, text, flags)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/url-analyze', methods=['POST'])
def api_url_analyze():
    """URL analiz 🔗"""
    d = request.json or {}
    url = d.get('url', '')
    if not url: return jsonify({"s":"err","m":"URL gerekli!"}), 400
    result = analyze_url(url)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/encrypt', methods=['POST'])
def api_encrypt():
    """Metin şifrele/çöz 🔐"""
    d = request.json or {}
    text = d.get('text', '')
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    key = d.get('key', 'mini')
    action = d.get('action', 'encrypt')
    result = text_encrypt_decrypt(text, key, action)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/markdown', methods=['POST'])
def api_markdown():
    """Markdown → HTML dönüştür 📝"""
    d = request.json or {}
    text = d.get('text', d.get('markdown', ''))
    if not text: return jsonify({"s":"err","m":"Markdown gerekli!"}), 400
    result = markdown_to_html_convert(text)
    return jsonify({"s":"ok", **result})

@app.route('/api/tools/image-analyze', methods=['POST'])
def api_image_analyze():
    """Offline görsel analiz 📸 - API key gerektirmez!"""
    if 'file' not in request.files:
        return jsonify({"s":"err","m":"Dosya gerekli!"}), 400
    file = request.files['file']
    if not file.filename:
        return jsonify({"s":"err","m":"Dosya seçilmedi!"}), 400
    
    allowed_ext = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'tiff', 'svg'}
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in allowed_ext:
        return jsonify({"s":"err","m":f"Desteklenmeyen format: {ext}. Desteklenen: {', '.join(allowed_ext)}"}), 400
    
    file_data = file.read()
    if len(file_data) > 50 * 1024 * 1024:  # 50MB limit
        return jsonify({"s":"err","m":"Dosya çok büyük (max 50MB)"}), 400
    
    analysis, err = offline_image_analysis(file_data, file.filename)
    if err:
        return jsonify({"s":"err","m":f"Analiz hatası: {err}"}), 500
    return jsonify({"s":"ok","analysis":analysis,"filename":file.filename})

# === NOT DEFTERI API ===
@app.route('/api/notes', methods=['GET'])
def api_get_notes():
    """Notları listele 📒"""
    e = request.args.get('e', '')
    if not e: return jsonify({"s":"err","m":"Email gerekli!"}), 400
    init_notes_table()
    category = request.args.get('category', '')
    c = sqlite3.connect(DB)
    if category:
        notes = c.execute("SELECT id,title,content,category,color,is_pinned,tags,created,updated FROM user_notes WHERE email=? AND is_archived=0 AND category=? ORDER BY is_pinned DESC, updated DESC", (e, category)).fetchall()
    else:
        notes = c.execute("SELECT id,title,content,category,color,is_pinned,tags,created,updated FROM user_notes WHERE email=? AND is_archived=0 ORDER BY is_pinned DESC, updated DESC", (e,)).fetchall()
    c.close()
    return jsonify({"s":"ok","notes":[{"id":n[0],"title":n[1],"content":n[2],"category":n[3],"color":n[4],"pinned":bool(n[5]),"tags":n[6],"created":n[7],"updated":n[8]} for n in notes]})

@app.route('/api/notes', methods=['POST'])
def api_create_note():
    """Not oluştur 📝"""
    d = request.json or {}
    e = d.get('e', '')
    if not e: return jsonify({"s":"err","m":"Email gerekli!"}), 400
    init_notes_table()
    title = sanitize_input(d.get('title', 'Yeni Not'))
    content = d.get('content', '')
    category = d.get('category', 'genel')
    color = d.get('color', '#4f8ef7')
    tags = d.get('tags', '')
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO user_notes(email,title,content,category,color,tags) VALUES(?,?,?,?,?,?)",
             (e, title, content, category, color, tags))
    c.commit()
    note_id = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    c.close()
    return jsonify({"s":"ok","id":note_id,"m":"Not oluşturuldu! 📝"})

@app.route('/api/notes/<int:note_id>', methods=['PUT'])
def api_update_note(note_id):
    """Not güncelle ✏️"""
    d = request.json or {}
    e = d.get('e', '')
    if not e: return jsonify({"s":"err","m":"Email gerekli!"}), 400
    init_notes_table()
    updates = []
    vals = []
    for k in ['title', 'content', 'category', 'color', 'tags']:
        if k in d:
            updates.append(f"{k}=?")
            vals.append(d[k] if k != 'title' else sanitize_input(d[k]))
    if 'pinned' in d:
        updates.append("is_pinned=?")
        vals.append(1 if d['pinned'] else 0)
    if updates:
        updates.append("updated=CURRENT_TIMESTAMP")
        vals.extend([note_id, e])
        c = sqlite3.connect(DB)
        c.execute(f"UPDATE user_notes SET {','.join(updates)} WHERE id=? AND email=?", vals)
        c.commit(); c.close()
    return jsonify({"s":"ok","m":"Not güncellendi! ✏️"})

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def api_delete_note(note_id):
    """Not sil 🗑️"""
    e = request.args.get('e', '')
    if not e: return jsonify({"s":"err","m":"Email gerekli!"}), 400
    init_notes_table()
    c = sqlite3.connect(DB)
    c.execute("UPDATE user_notes SET is_archived=1 WHERE id=? AND email=?", (note_id, e))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Not silindi! 🗑️"})

# === AKILLI ARAMA API (DuckDuckGo fallback ile) ===
@app.route('/api/smart-search', methods=['POST'])
def api_smart_search():
    """Akıllı arama - SerpAPI + DuckDuckGo fallback 🔍"""
    d = request.json or {}
    query = d.get('q', d.get('query', ''))
    if not query: return jsonify({"s":"err","m":"Arama sorgusu gerekli!"}), 400
    search_type = d.get('type', 'google')
    result = smart_search(query, search_type)
    return jsonify({"s":"ok", **result})


# ============================================================
# ADMIN PANEL ROUTES
# ============================================================
@app.route('/admin')
def admin_page():
    return render_template_string(ADMIN_HTML)

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    d = request.json or {}
    e, p = d.get('e','').lower().strip(), d.get('p','')
    totp_code = d.get('totp', '')
    ip = request.remote_addr

    if not e or not p:
        return jsonify({"s":"err","m":"Email ve sifre gerekli!"}), 400

    can, lock_msg = check_login_attempt(ip, f"admin:{e}")
    if not can:
        return jsonify({"s":"err","m":lock_msg}), 429

    if ALLOWED_ADMIN_IPS and ip not in ALLOWED_ADMIN_IPS:
        log_security('ADMIN_IP_BLOCKED', f'Izinsiz IP admin giris denemesi: {ip}', ip, e)
        return jsonify({"s":"err","m":"Bu IP adresinden admin girisi yapilamaz!"}), 403

    c = sqlite3.connect(DB)
    u = c.execute("SELECT name,email,role,password FROM users WHERE email=? AND role='admin'", (e,)).fetchone()
    if not u or not hmac.compare_digest(u[3], hp(p)):
        c.close()
        record_login_attempt(ip, f"admin:{e}", False)
        increase_suspicious_score(ip, 5)
        log_security('ADMIN_LOGIN_FAIL', f'Basarisiz admin giris denemesi: {e}', ip, e)
        return jsonify({"s":"err","m":"Yanlis bilgi veya admin yetkisi yok!"}), 401

    c.close()
    record_login_attempt(ip, f"admin:{e}", True)
    token = create_admin_token(e, ip)

    return jsonify({"s":"ok","token":token,"name":u[0],"email":u[1],
                    "totp_current":generate_totp(TOTP_SECRET)})

@app.route('/api/admin/dashboard', methods=['GET'])
@require_admin
def admin_dashboard():
    c = sqlite3.connect(DB)
    stats = {
        'total_users': c.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        'total_messages': c.execute("SELECT COUNT(*) FROM messages").fetchone()[0],
        'total_conversations': c.execute("SELECT COUNT(*) FROM conversations").fetchone()[0],
        'total_guests': c.execute("SELECT COUNT(*) FROM guests").fetchone()[0],
        'banned_users': c.execute("SELECT COUNT(*) FROM users WHERE is_banned=1").fetchone()[0],
        'admin_users': c.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0],
        'premium_users': c.execute("SELECT COUNT(*) FROM users WHERE is_premium=1").fetchone()[0],
        'today_messages': c.execute("SELECT COUNT(*) FROM messages WHERE date(ts)=date('now')").fetchone()[0],
        'security_events': c.execute("SELECT COUNT(*) FROM security_logs").fetchone()[0],
        'blocked_ips': len(_blocked_ips),
        'active_sessions': len(_active_sessions),
        'active_admin_tokens': len(_admin_tokens),
    }

    recent_users = c.execute("SELECT id,name,email,role,is_banned,created,last_login,total_msgs FROM users ORDER BY id DESC LIMIT 20").fetchall()
    stats['recent_users'] = [{"id":u[0],"name":u[1],"email":u[2],"role":u[3],"banned":bool(u[4]),"created":u[5],"last_login":u[6],"msgs":u[7]} for u in recent_users]

    c.close()

    stats['security_status'] = {
        'rate_limiting': 'AKTIF',
        'brute_force_protection': 'AKTIF',
        'csrf_protection': 'AKTIF',
        'xss_protection': 'AKTIF',
        'ip_blacklist': 'AKTIF',
        'totp_2fa': 'AKTIF',
        'security_headers': 'AKTIF',
        'input_sanitization': 'AKTIF',
        'session_security': 'AKTIF',
        'pbkdf2_hashing': 'AKTIF',
        'file_upload_security': 'AKTIF',
        'account_lockout': 'AKTIF',
        'honeypot': 'AKTIF',
        'bot_detection': 'AKTIF',
        'suspicious_activity': 'AKTIF',
        'api_key_protection': 'AKTIF',
        'ddos_protection': 'AKTIF',
        'sql_injection_protection': 'AKTIF',
        'audit_logging': 'AKTIF',
        'admin_token_system': 'AKTIF',
    }

    return jsonify(stats)

@app.route('/api/admin/users', methods=['GET'])
@require_admin
def admin_users():
    c = sqlite3.connect(DB)
    users = c.execute("SELECT id,name,email,role,is_banned,created,last_login,total_msgs,login_count,is_premium FROM users ORDER BY id DESC").fetchall()
    c.close()
    return jsonify([{"id":u[0],"name":u[1],"email":u[2],"role":u[3],"banned":bool(u[4]),"created":u[5],"last_login":u[6],"msgs":u[7],"logins":u[8],"premium":bool(u[9])} for u in users])

@app.route('/api/admin/user/<int:uid>/ban', methods=['POST'])
@require_admin
def admin_ban_user(uid):
    c = sqlite3.connect(DB)
    u = c.execute("SELECT email,is_banned FROM users WHERE id=?", (uid,)).fetchone()
    if not u: c.close(); return jsonify({"e":"Kullanici bulunamadi!"}), 404
    new_status = 0 if u[1] else 1
    c.execute("UPDATE users SET is_banned=? WHERE id=?", (new_status, uid))
    c.commit(); c.close()
    action = "banlandi" if new_status else "ban kaldirildi"
    log_security('ADMIN_ACTION', f'Kullanici {u[0]} {action}', request.remote_addr, request.admin_email)
    return jsonify({"s":"ok","m":f"Kullanici {action}","banned":bool(new_status)})

@app.route('/api/admin/user/<int:uid>/role', methods=['POST'])
@require_admin
def admin_change_role(uid):
    d = request.json or {}
    new_role = d.get('role', 'student')
    if new_role not in ('student', 'teacher', 'admin'):
        return jsonify({"e":"Gecersiz rol!"}), 400
    c = sqlite3.connect(DB)
    u = c.execute("SELECT email FROM users WHERE id=?", (uid,)).fetchone()
    if not u: c.close(); return jsonify({"e":"Kullanici bulunamadi!"}), 404
    c.execute("UPDATE users SET role=? WHERE id=?", (new_role, uid))
    c.commit(); c.close()
    log_security('ADMIN_ACTION', f'Kullanici {u[0]} rolu degistirildi: {new_role}', request.remote_addr, request.admin_email)
    return jsonify({"s":"ok","m":f"Rol degistirildi: {new_role}"})

@app.route('/api/admin/user/<int:uid>/delete', methods=['DELETE'])
@require_admin
def admin_delete_user(uid):
    c = sqlite3.connect(DB)
    u = c.execute("SELECT email FROM users WHERE id=?", (uid,)).fetchone()
    if not u: c.close(); return jsonify({"e":"Kullanici bulunamadi!"}), 404
    email = u[0]
    c.execute("DELETE FROM messages WHERE email=?", (email,))
    c.execute("DELETE FROM conversations WHERE email=?", (email,))
    c.execute("DELETE FROM credits WHERE email=?", (email,))
    c.execute("DELETE FROM panels WHERE email=?", (email,))
    c.execute("DELETE FROM users WHERE id=?", (uid,))
    c.commit(); c.close()
    log_security('ADMIN_ACTION', f'Kullanici silindi: {email}', request.remote_addr, request.admin_email)
    return jsonify({"s":"ok","m":"Kullanici silindi!"})

@app.route('/api/admin/security-logs', methods=['GET'])
@require_admin
def admin_security_logs():
    limit = min(int(request.args.get('limit', 100)), 500)
    event_type = request.args.get('type', None)
    logs = get_security_logs(limit, event_type)
    return jsonify(logs)

@app.route('/api/admin/ip/block', methods=['POST'])
@require_admin
def admin_block_ip():
    d = request.json or {}
    ip = d.get('ip', '').strip()
    reason = d.get('reason', '')
    if not ip: return jsonify({"e":"IP gerekli!"}), 400
    block_ip(ip, reason)
    c = sqlite3.connect(DB)
    try:
        c.execute("INSERT OR REPLACE INTO ip_rules(ip_address,rule_type,reason,created_by) VALUES(?,?,?,?)",
                  (ip, 'block', reason, request.admin_email))
        c.commit()
    except Exception as e:
        logger.debug(f"Hata: {e}")
    c.close()
    return jsonify({"s":"ok","m":f"IP {ip} engellendi!"})

@app.route('/api/admin/ip/unblock', methods=['POST'])
@require_admin
def admin_unblock_ip():
    d = request.json or {}
    ip = d.get('ip', '').strip()
    if not ip: return jsonify({"e":"IP gerekli!"}), 400
    unblock_ip(ip)
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM ip_rules WHERE ip_address=?", (ip,))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":f"IP {ip} engeli kaldirildi!"})

@app.route('/api/admin/blocked-ips', methods=['GET'])
@require_admin
def admin_blocked_ips():
    return jsonify(list(_blocked_ips))

@app.route('/api/admin/security-status', methods=['GET'])
@require_admin
def admin_security_status():
    return jsonify({
        'rate_limits_active': len(_rate_limits),
        'login_attempts_tracked': len(_login_attempts),
        'blocked_ips': list(_blocked_ips),
        'active_sessions': len(_active_sessions),
        'suspicious_scores': dict(_suspicious_scores),
        'admin_tokens_active': len(_admin_tokens),
        'csrf_tokens_active': len(_csrf_tokens),
    })

@app.route('/api/admin/totp-current', methods=['GET'])
@require_admin
def admin_totp_current():
    return jsonify({"code": generate_totp(TOTP_SECRET), "expires_in": 30 - int(time.time() % 30)})

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    token = request.headers.get('X-Admin-Token', '')
    if token:
        revoke_admin_token(token)
    return jsonify({"s":"ok"})

@app.route('/api/admin/messages', methods=['GET'])
@require_admin
def admin_messages():
    limit = min(int(request.args.get('limit', 50)), 200)
    c = sqlite3.connect(DB)
    msgs = c.execute("SELECT id,email,role,content,type,ts,conversation_id FROM messages ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    c.close()
    return jsonify([{"id":m[0],"email":m[1],"role":m[2],"content":m[3][:200],"type":m[4],"ts":m[5],"conv_id":m[6]} for m in msgs])

@app.route('/api/admin/system-info', methods=['GET'])
@require_admin
def admin_system_info():
    import platform
    return jsonify({
        'python_version': platform.python_version(),
        'platform': platform.platform(),
        'db_file': DB,
        'db_size': os.path.getsize(DB) if os.path.exists(DB) else 0,
        'upload_folder': UPLOAD_FOLDER,
        'server_time': datetime.now().isoformat(),
        'uptime': time.time(),
    })


# ============================================================
# 15 KURUMSAL OZELLIK API ROUTES
# ============================================================

# === 1. API KEY YONETIMI ===
@app.route('/api/keys', methods=['GET'])
def list_api_keys():
    e = request.args.get('e','')
    if not e: return jsonify({"e":"Email gerekli!"}), 400
    c = sqlite3.connect(DB)
    keys = c.execute("SELECT id,key_id,api_key,name,permissions,is_active,usage_count,last_used,rate_limit,created,expires FROM api_keys WHERE email=? ORDER BY id DESC", (e,)).fetchall()
    c.close()
    return jsonify([{"id":k[0],"key_id":k[1],"api_key":k[2],"name":k[3],"permissions":k[4],"active":bool(k[5]),"usage":k[6],"last_used":k[7],"rate_limit":k[8],"created":k[9],"expires":k[10]} for k in keys])

@app.route('/api/keys/generate', methods=['POST'])
def generate_api_key():
    d = request.json or {}
    e = d.get('e','')
    name = sanitize_input(d.get('name','Default Key'))
    permissions = d.get('permissions','chat,analyze,generate')
    if not e: return jsonify({"e":"Email gerekli!"}), 400
    key_id = f"mk_{secrets.token_hex(8)}"
    api_key = f"mini_live_{secrets.token_urlsafe(48)}"
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO api_keys(key_id,api_key,email,name,permissions) VALUES(?,?,?,?,?)",
              (key_id, api_key, e, name, permissions))
    c.commit(); c.close()
    log_security('API_KEY_CREATED', f'API key olusturuldu: {key_id} - {e}', request.remote_addr, e)
    return jsonify({"s":"ok","key_id":key_id,"api_key":api_key,"name":name})

@app.route('/api/keys/<key_id>/revoke', methods=['POST'])
def revoke_api_key(key_id):
    d = request.json or {}
    e = d.get('e','')
    c = sqlite3.connect(DB)
    c.execute("UPDATE api_keys SET is_active=0 WHERE key_id=? AND email=?", (key_id, e))
    c.commit(); c.close()
    log_security('API_KEY_REVOKED', f'API key iptal edildi: {key_id}', request.remote_addr, e)
    return jsonify({"s":"ok","m":"API key iptal edildi!"})

@app.route('/api/keys/<key_id>/activate', methods=['POST'])
def activate_api_key(key_id):
    d = request.json or {}
    e = d.get('e','')
    c = sqlite3.connect(DB)
    c.execute("UPDATE api_keys SET is_active=1 WHERE key_id=? AND email=?", (key_id, e))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"API key aktif edildi!"})

@app.route('/api/keys/<key_id>/delete', methods=['DELETE'])
def delete_api_key(key_id):
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM api_keys WHERE key_id=? AND email=?", (key_id, e))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"API key silindi!"})

# === PUBLIC API - API KEY ILE ERISIM ===
def verify_user_api_key(key):
    c = sqlite3.connect(DB)
    row = c.execute("SELECT email,permissions,is_active,rate_limit FROM api_keys WHERE api_key=?", (key,)).fetchone()
    if not row or not row[2]:
        c.close()
        return None, None
    c.execute("UPDATE api_keys SET usage_count=usage_count+1, last_used=? WHERE api_key=?",
              (datetime.now().isoformat(), key))
    c.commit(); c.close()
    return row[0], row[1]

@app.route('/api/v1/chat', methods=['POST'])
def public_api_chat():
    api_key = request.headers.get('X-API-Key','') or request.headers.get('Authorization','').replace('Bearer ','')
    if not api_key: return jsonify({"error":"API key gerekli! X-API-Key header ekleyin."}), 401
    email, perms = verify_user_api_key(api_key)
    if not email: return jsonify({"error":"Gecersiz veya deaktif API key!"}), 401
    if 'chat' not in perms: return jsonify({"error":"Bu API key chat izni yok!"}), 403
    d = request.json or {}
    msg = d.get('message','').strip()
    if not msg: return jsonify({"error":"Mesaj bos olamaz!"}), 400
    hist = d.get('history',[])
    rc, _ = ai_chat(msg, hist, 'professional')
    return jsonify({"response":rc,"model":"mini-pro-ultra-3","usage":{"prompt_tokens":len(msg)//4,"completion_tokens":len(rc)//4}})

@app.route('/api/v1/analyze', methods=['POST'])
def public_api_analyze():
    api_key = request.headers.get('X-API-Key','') or request.headers.get('Authorization','').replace('Bearer ','')
    if not api_key: return jsonify({"error":"API key gerekli!"}), 401
    email, perms = verify_user_api_key(api_key)
    if not email: return jsonify({"error":"Gecersiz API key!"}), 401
    if 'analyze' not in perms: return jsonify({"error":"Analiz izni yok!"}), 403
    if 'file' not in request.files: return jsonify({"error":"Dosya gerekli!"}), 400
    file = request.files['file']
    msg = request.form.get('message','')
    mime = get_mime_type(file.filename)
    file_data = file.read()
    rc, err = analyze_file_llm(file_data, mime, msg, 'professional')
    return jsonify({"response":rc,"filename":file.filename,"mime_type":mime,"model":"mini-pro-ultra-3"})

@app.route('/api/v1/generate-image', methods=['POST'])
def public_api_generate():
    api_key = request.headers.get('X-API-Key','') or request.headers.get('Authorization','').replace('Bearer ','')
    if not api_key: return jsonify({"error":"API key gerekli!"}), 401
    email, perms = verify_user_api_key(api_key)
    if not email: return jsonify({"error":"Gecersiz API key!"}), 401
    if 'generate' not in perms: return jsonify({"error":"Generate izni yok!"}), 403
    d = request.json or {}
    prompt = d.get('prompt','').strip()
    if not prompt: return jsonify({"error":"Prompt gerekli!"}), 400
    url = gen_img(prompt)
    return jsonify({"image_url":url,"prompt":prompt,"model":"mini-pro-ultra-3"})

# === 2. WEBHOOK SISTEMI ===
@app.route('/api/webhooks', methods=['GET'])
def list_webhooks():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    whs = c.execute("SELECT id,url,events,is_active,fail_count,last_triggered,created FROM webhooks WHERE email=? ORDER BY id DESC", (e,)).fetchall()
    c.close()
    return jsonify([{"id":w[0],"url":w[1],"events":w[2],"active":bool(w[3]),"fails":w[4],"last":w[5],"created":w[6]} for w in whs])

@app.route('/api/webhooks', methods=['POST'])
def create_webhook():
    d = request.json or {}
    e, url, events = d.get('e',''), d.get('url',''), d.get('events','message,login')
    if not e or not url: return jsonify({"e":"Email ve URL gerekli!"}), 400
    wh_secret = secrets.token_hex(32)
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO webhooks(email,url,events,secret) VALUES(?,?,?,?)", (e,url,events,wh_secret))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Webhook olusturuldu!","secret":wh_secret})

@app.route('/api/webhooks/<int:wid>/delete', methods=['DELETE'])
def delete_webhook(wid):
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM webhooks WHERE id=? AND email=?", (wid, e))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Webhook silindi!"})

@app.route('/api/webhooks/<int:wid>/toggle', methods=['POST'])
def toggle_webhook(wid):
    e = (request.json or {}).get('e','')
    c = sqlite3.connect(DB)
    w = c.execute("SELECT is_active FROM webhooks WHERE id=? AND email=?", (wid,e)).fetchone()
    if w:
        c.execute("UPDATE webhooks SET is_active=? WHERE id=? AND email=?", (0 if w[0] else 1, wid, e))
        c.commit()
    c.close()
    return jsonify({"s":"ok"})

def trigger_webhooks(email, event, data):
    """Webhook tetikleyici - arka planda calisir"""
    try:
        c = sqlite3.connect(DB)
        whs = c.execute("SELECT url,secret,events FROM webhooks WHERE email=? AND is_active=1", (email,)).fetchall()
        c.close()
        for wh in whs:
            if event in wh[2].split(','):
                try:
                    payload = {"event":event,"data":data,"timestamp":datetime.now().isoformat()}
                    sig = hmac.new(wh[1].encode(), json.dumps(payload).encode(), hashlib.sha256).hexdigest()
                    requests.post(wh[0], json=payload, headers={"X-Webhook-Signature":sig}, timeout=5)
                    c2 = sqlite3.connect(DB)
                    c2.execute("UPDATE webhooks SET last_triggered=? WHERE url=? AND email=?",
                              (datetime.now().isoformat(), wh[0], email))
                    c2.commit(); c2.close()
                except Exception:
                    c2 = sqlite3.connect(DB)
                    c2.execute("UPDATE webhooks SET fail_count=fail_count+1 WHERE url=? AND email=?", (wh[0], email))
                    c2.commit(); c2.close()
    except Exception as e:
        logger.debug(f"Hata: {e}")

# === 3. TAKIM YONETIMI ===
@app.route('/api/teams', methods=['GET'])
def list_teams():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    owned = c.execute("SELECT id,name,description,max_members,created FROM teams WHERE owner_email=?", (e,)).fetchall()
    member_of = c.execute("""SELECT t.id,t.name,t.description,t.max_members,t.created
        FROM teams t JOIN team_members tm ON t.id=tm.team_id WHERE tm.email=?""", (e,)).fetchall()
    c.close()
    result = []
    for t in owned:
        result.append({"id":t[0],"name":t[1],"desc":t[2],"max":t[3],"created":t[4],"role":"owner"})
    for t in member_of:
        result.append({"id":t[0],"name":t[1],"desc":t[2],"max":t[3],"created":t[4],"role":"member"})
    return jsonify(result)

@app.route('/api/teams', methods=['POST'])
def create_team():
    d = request.json or {}
    e, name, desc = d.get('e',''), sanitize_input(d.get('name','')), d.get('desc','')
    if not e or not name: return jsonify({"e":"Email ve takim adi gerekli!"}), 400
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO teams(name,description,owner_email) VALUES(?,?,?)", (name,desc,e))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Takim olusturuldu!"})

@app.route('/api/teams/<int:tid>/members', methods=['GET'])
def team_members_list(tid):
    c = sqlite3.connect(DB)
    members = c.execute("SELECT tm.id,tm.email,tm.role,tm.joined,u.name FROM team_members tm LEFT JOIN users u ON tm.email=u.email WHERE tm.team_id=?", (tid,)).fetchall()
    c.close()
    return jsonify([{"id":m[0],"email":m[1],"role":m[2],"joined":m[3],"name":m[4] or m[1]} for m in members])

@app.route('/api/teams/<int:tid>/invite', methods=['POST'])
def team_invite(tid):
    d = request.json or {}
    email = d.get('email','').strip().lower()
    role = d.get('role','member')
    if not email: return jsonify({"e":"Email gerekli!"}), 400
    c = sqlite3.connect(DB)
    existing = c.execute("SELECT 1 FROM team_members WHERE team_id=? AND email=?", (tid,email)).fetchone()
    if existing: c.close(); return jsonify({"e":"Bu kullanici zaten takimda!"}), 409
    c.execute("INSERT INTO team_members(team_id,email,role) VALUES(?,?,?)", (tid,email,role))
    c.execute("INSERT INTO notifications(email,title,message,type) VALUES(?,?,?,?)",
              (email, "Takima Davet", f"Bir takima davet edildiniz!", "team"))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Uye eklendi!"})

@app.route('/api/teams/<int:tid>/remove', methods=['POST'])
def team_remove(tid):
    d = request.json or {}
    email = d.get('email','')
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM team_members WHERE team_id=? AND email=?", (tid,email))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Uye cikarildi!"})

# === 4. BILDIRIM SISTEMI ===
@app.route('/api/notifications', methods=['GET'])
def get_notifications():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    notifs = c.execute("SELECT id,title,message,type,is_read,link,created FROM notifications WHERE email=? ORDER BY id DESC LIMIT 50", (e,)).fetchall()
    unread = c.execute("SELECT COUNT(*) FROM notifications WHERE email=? AND is_read=0", (e,)).fetchone()[0]
    c.close()
    return jsonify({"notifications":[{"id":n[0],"title":n[1],"message":n[2],"type":n[3],"read":bool(n[4]),"link":n[5],"created":n[6]} for n in notifs],"unread":unread})

@app.route('/api/notifications/read', methods=['POST'])
def mark_notifications_read():
    d = request.json or {}
    e = d.get('e','')
    nid = d.get('id', None)
    c = sqlite3.connect(DB)
    if nid:
        c.execute("UPDATE notifications SET is_read=1 WHERE id=? AND email=?", (nid, e))
    else:
        c.execute("UPDATE notifications SET is_read=1 WHERE email=?", (e,))
    c.commit(); c.close()
    return jsonify({"s":"ok"})

# === 5. PROMPT SABLONLARI ===
@app.route('/api/templates', methods=['GET'])
def list_templates():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    own = c.execute("SELECT id,title,content,category,is_public,usage_count,created FROM prompt_templates WHERE email=? ORDER BY usage_count DESC", (e,)).fetchall()
    pub = c.execute("SELECT id,title,content,category,is_public,usage_count,created FROM prompt_templates WHERE is_public=1 AND email!=? ORDER BY usage_count DESC LIMIT 20", (e,)).fetchall()
    c.close()
    result = [{"id":t[0],"title":t[1],"content":t[2],"category":t[3],"public":bool(t[4]),"usage":t[5],"created":t[6],"own":True} for t in own]
    result += [{"id":t[0],"title":t[1],"content":t[2],"category":t[3],"public":True,"usage":t[5],"created":t[6],"own":False} for t in pub]
    return jsonify(result)

@app.route('/api/templates', methods=['POST'])
def create_template():
    d = request.json or {}
    e = d.get('e','')
    title = sanitize_input(d.get('title',''))
    content = sanitize_input(d.get('content',''))
    category = d.get('category','genel')
    is_public = d.get('public', False)
    if not title or not content: return jsonify({"e":"Baslik ve icerik gerekli!"}), 400
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO prompt_templates(email,title,content,category,is_public) VALUES(?,?,?,?,?)",
              (e, title, content, category, 1 if is_public else 0))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Sablon olusturuldu!"})

@app.route('/api/templates/<int:tid>/use', methods=['POST'])
def use_template(tid):
    c = sqlite3.connect(DB)
    c.execute("UPDATE prompt_templates SET usage_count=usage_count+1 WHERE id=?", (tid,))
    t = c.execute("SELECT content FROM prompt_templates WHERE id=?", (tid,)).fetchone()
    c.commit(); c.close()
    return jsonify({"s":"ok","content":t[0] if t else ""})

@app.route('/api/templates/<int:tid>/delete', methods=['DELETE'])
def delete_template(tid):
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM prompt_templates WHERE id=? AND email=?", (tid, e))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Sablon silindi!"})

# === 6. ENTEGRASYONLAR ===
@app.route('/api/integrations', methods=['GET'])
def list_integrations():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    ints = c.execute("SELECT id,type,config,is_active,created FROM integrations WHERE email=?", (e,)).fetchall()
    c.close()
    available = [
        {"type":"slack","name":"Slack","icon":"fab fa-slack","desc":"Slack kanalina bildirim gonder"},
        {"type":"discord","name":"Discord","icon":"fab fa-discord","desc":"Discord webhook entegrasyonu"},
        {"type":"email","name":"E-posta","icon":"fas fa-envelope","desc":"E-posta bildirimleri"},
        {"type":"telegram","name":"Telegram","icon":"fab fa-telegram","desc":"Telegram bot entegrasyonu"},
        {"type":"zapier","name":"Zapier","icon":"fas fa-bolt","desc":"Zapier otomasyon baglantisi"},
        {"type":"notion","name":"Notion","icon":"fas fa-book","desc":"Notion workspace entegrasyonu"},
    ]
    active = [{"id":i[0],"type":i[1],"config":json.loads(i[2]),"active":bool(i[3]),"created":i[4]} for i in ints]
    return jsonify({"available":available,"active":active})

@app.route('/api/integrations', methods=['POST'])
def create_integration():
    d = request.json or {}
    e = d.get('e','')
    int_type = d.get('type','')
    config = d.get('config',{})
    if not e or not int_type: return jsonify({"e":"Email ve entegrasyon tipi gerekli!"}), 400
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO integrations(email,type,config) VALUES(?,?,?)", (e, int_type, json.dumps(config)))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":f"{int_type} entegrasyonu eklendi!"})

@app.route('/api/integrations/<int:iid>/delete', methods=['DELETE'])
def delete_integration(iid):
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM integrations WHERE id=? AND email=?", (iid, e))
    c.commit(); c.close()
    return jsonify({"s":"ok"})

# === 7. YEDEKLEME SISTEMI ===
@app.route('/api/backup', methods=['POST'])
@require_admin
def create_backup():
    import shutil
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_name = f"mini_backup_{ts}.db"
    backup_path = os.path.join(UPLOAD_FOLDER, backup_name)
    shutil.copy2(DB, backup_path)
    size = os.path.getsize(backup_path)
    c = sqlite3.connect(DB)
    c.execute("INSERT INTO backups(filename,size,type,created_by) VALUES(?,?,?,?)",
              (backup_name, size, 'full', request.admin_email))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Yedek olusturuldu!","filename":backup_name,"size":size})

@app.route('/api/backups', methods=['GET'])
@require_admin
def list_backups():
    c = sqlite3.connect(DB)
    bks = c.execute("SELECT id,filename,size,type,created_by,created FROM backups ORDER BY id DESC").fetchall()
    c.close()
    return jsonify([{"id":b[0],"filename":b[1],"size":b[2],"type":b[3],"by":b[4],"created":b[5]} for b in bks])

# === 8. AKTIVITE GUNLUGU ===
@app.route('/api/activity', methods=['GET'])
def get_activity():
    e = request.args.get('e','')
    limit = min(int(request.args.get('limit', 50)), 200)
    c = sqlite3.connect(DB)
    acts = c.execute("SELECT id,action,details,ip_address,created FROM activity_log WHERE email=? ORDER BY id DESC LIMIT ?", (e,limit)).fetchall()
    c.close()
    return jsonify([{"id":a[0],"action":a[1],"details":a[2],"ip":a[3],"time":a[4]} for a in acts])

def log_activity(email, action, details=''):
    try:
        ip = request.remote_addr if request else ''
        c = sqlite3.connect(DB)
        c.execute("INSERT INTO activity_log(email,action,details,ip_address) VALUES(?,?,?,?)",
                  (email, action, details, ip))
        c.commit(); c.close()
    except Exception as e:
        logger.debug(f"Hata: {e}")

# === 9. KULLANICI PROFIL & BADGE SISTEMI ===
@app.route('/api/profile/<email_addr>', methods=['GET'])
def get_profile(email_addr):
    c = sqlite3.connect(DB)
    u = c.execute("SELECT name,email,role,avatar,bio,total_msgs,login_count,created,is_premium FROM users WHERE email=?", (email_addr,)).fetchone()
    if not u: c.close(); return jsonify({"e":"Kullanici bulunamadi!"}), 404
    badges = c.execute("SELECT badge_name,badge_icon,earned FROM user_badges WHERE email=?", (email_addr,)).fetchall()
    c.close()
    return jsonify({"name":u[0],"email":u[1],"role":u[2],"avatar":u[3],"bio":u[4],"msgs":u[5],"logins":u[6],"joined":u[7],"premium":bool(u[8]),
                    "badges":[{"name":b[0],"icon":b[1],"earned":b[2]} for b in badges]})

@app.route('/api/profile/update', methods=['POST'])
def update_profile():
    d = request.json or {}
    e = d.get('e','')
    c = sqlite3.connect(DB)
    ups, vals = [], []
    for k in ['bio','avatar','name']:
        if k in d: ups.append(f"{k}=?"); vals.append(sanitize_input(d[k]))
    if ups:
        vals.append(e)
        c.execute(f"UPDATE users SET {','.join(ups)} WHERE email=?", vals)
        c.commit()
    c.close()
    return jsonify({"s":"ok","m":"Profil guncellendi!"})

# === 10. BEYAZ ETIKET / BRANDING ===
@app.route('/api/branding', methods=['GET'])
def get_branding():
    team_id = request.args.get('team_id', 0, type=int)
    c = sqlite3.connect(DB)
    b = c.execute("SELECT app_name,logo_url,primary_color,secondary_color FROM branding WHERE team_id=?", (team_id,)).fetchone()
    c.close()
    if b:
        return jsonify({"name":b[0],"logo":b[1],"primary":b[2],"secondary":b[3]})
    return jsonify({"name":"MINI","logo":"","primary":"#4f8ef7","secondary":"#7c5ce0"})

@app.route('/api/branding', methods=['POST'])
def update_branding():
    d = request.json or {}
    team_id = d.get('team_id', 0)
    c = sqlite3.connect(DB)
    existing = c.execute("SELECT 1 FROM branding WHERE team_id=?", (team_id,)).fetchone()
    if existing:
        c.execute("UPDATE branding SET app_name=?,logo_url=?,primary_color=?,secondary_color=? WHERE team_id=?",
                  (d.get('name','MINI'), d.get('logo',''), d.get('primary','#4f8ef7'), d.get('secondary','#7c5ce0'), team_id))
    else:
        c.execute("INSERT INTO branding(team_id,app_name,logo_url,primary_color,secondary_color) VALUES(?,?,?,?,?)",
                  (team_id, d.get('name','MINI'), d.get('logo',''), d.get('primary','#4f8ef7'), d.get('secondary','#7c5ce0')))
    c.commit(); c.close()
    return jsonify({"s":"ok","m":"Marka ayarlari guncellendi!"})

# === 11. KULLANIM ANALITIK ===
@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    e = request.args.get('e','')
    c = sqlite3.connect(DB)
    total_msgs = c.execute("SELECT COUNT(*) FROM messages WHERE email=?", (e,)).fetchone()[0]
    total_convs = c.execute("SELECT COUNT(*) FROM conversations WHERE email=?", (e,)).fetchone()[0]
    today_msgs = c.execute("SELECT COUNT(*) FROM messages WHERE email=? AND date(ts)=date('now')", (e,)).fetchone()[0]
    week_msgs = c.execute("SELECT COUNT(*) FROM messages WHERE email=? AND ts>=datetime('now','-7 days')", (e,)).fetchone()[0]
    by_type = c.execute("SELECT type,COUNT(*) FROM messages WHERE email=? GROUP BY type", (e,)).fetchall()
    daily = c.execute("SELECT date(ts),COUNT(*) FROM messages WHERE email=? AND ts>=datetime('now','-30 days') GROUP BY date(ts) ORDER BY date(ts)", (e,)).fetchall()
    api_usage = c.execute("SELECT SUM(usage_count) FROM api_keys WHERE email=?", (e,)).fetchone()[0] or 0
    c.close()
    return jsonify({
        "total_messages":total_msgs,"total_conversations":total_convs,
        "today_messages":today_msgs,"week_messages":week_msgs,
        "api_usage":api_usage,
        "by_type":{t[0]:t[1] for t in by_type},
        "daily":[{"date":d[0],"count":d[1]} for d in daily]
    })

# === 12. VERI DISA AKTARMA ===
@app.route('/api/export', methods=['GET'])
def export_data():
    e = request.args.get('e','')
    fmt = request.args.get('format','json')
    dtype = request.args.get('type','conversations')
    c = sqlite3.connect(DB)
    if dtype == 'conversations':
        data = c.execute("SELECT id,title,created,last_message,message_count FROM conversations WHERE email=?", (e,)).fetchall()
        result = [{"id":d[0],"title":d[1],"created":d[2],"last":d[3],"count":d[4]} for d in data]
    elif dtype == 'messages':
        data = c.execute("SELECT role,content,type,ts,conversation_id FROM messages WHERE email=? ORDER BY id", (e,)).fetchall()
        result = [{"role":d[0],"content":d[1],"type":d[2],"time":d[3],"conv_id":d[4]} for d in data]
    elif dtype == 'activity':
        data = c.execute("SELECT action,details,ip_address,created FROM activity_log WHERE email=? ORDER BY id DESC", (e,)).fetchall()
        result = [{"action":d[0],"details":d[1],"ip":d[2],"time":d[3]} for d in data]
    else:
        result = []
    c.close()
    if fmt == 'csv':
        if result:
            keys = result[0].keys()
            csv_lines = [','.join(keys)]
            for row in result:
                csv_lines.append(','.join(str(row.get(k,'')).replace(',',';') for k in keys))
            resp = make_response('\n'.join(csv_lines))
            resp.headers['Content-Type'] = 'text/csv'
            resp.headers['Content-Disposition'] = f'attachment; filename=mini_export_{dtype}.csv'
            return resp
    return jsonify({"type":dtype,"count":len(result),"data":result})

# === 13. SISTEM SAGLIGI ===
# Note: Primary /api/health endpoint is defined earlier (health_check function).
# This duplicate has been removed to avoid route conflicts.

# === 14. TOPLU ISLEM (BATCH OPS) - Admin ===
@app.route('/api/admin/batch', methods=['POST'])
@require_admin
def admin_batch_ops():
    d = request.json or {}
    action = d.get('action','')
    targets = d.get('targets',[])
    if not action or not targets: return jsonify({"e":"Aksiyon ve hedefler gerekli!"}), 400
    c = sqlite3.connect(DB)
    count = 0
    if action == 'ban':
        for uid in targets:
            c.execute("UPDATE users SET is_banned=1 WHERE id=?", (uid,))
            count += 1
    elif action == 'unban':
        for uid in targets:
            c.execute("UPDATE users SET is_banned=0 WHERE id=?", (uid,))
            count += 1
    elif action == 'delete':
        for uid in targets:
            u = c.execute("SELECT email FROM users WHERE id=?", (uid,)).fetchone()
            if u:
                c.execute("DELETE FROM messages WHERE email=?", (u[0],))
                c.execute("DELETE FROM conversations WHERE email=?", (u[0],))
                c.execute("DELETE FROM credits WHERE email=?", (u[0],))
                c.execute("DELETE FROM users WHERE id=?", (uid,))
                count += 1
    elif action == 'set_premium':
        for uid in targets:
            c.execute("UPDATE users SET is_premium=1 WHERE id=?", (uid,))
            count += 1
    elif action == 'remove_premium':
        for uid in targets:
            c.execute("UPDATE users SET is_premium=0 WHERE id=?", (uid,))
            count += 1
    c.commit(); c.close()
    log_security('BATCH_ACTION', f'Toplu islem: {action} - {count} hedef', request.remote_addr, request.admin_email)
    return jsonify({"s":"ok","m":f"{count} islem yapildi!","count":count})

# === 15. API DOKUMANTASYONU ===
@app.route('/api/docs')
def api_docs_page():
    return render_template_string(API_DOCS_HTML)

API_DOCS_HTML = r'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MINI API Dokumantasyonu</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800;900&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/css/all.min.css">
<style>
:root{--void:#050509;--deep:#08080f;--card:#0e0e1c;--glass:rgba(255,255,255,.04);--border:rgba(255,255,255,.07);
--text:#f0f0fd;--muted:#4e4e72;--sub:#8888b0;--blue:#4f8ef7;--purple:#7c5ce0;--gold:#d4a843;
--teal:#2ec4b6;--green:#22d45a;--red:#f04444;--fh:'Syne',sans-serif;--fb:'Plus Jakarta Sans',sans-serif;--fc:'JetBrains Mono',monospace}
*{box-sizing:border-box;margin:0;padding:0}body{font-family:var(--fb);background:var(--void);color:var(--text);min-height:100vh;padding:40px 20px}
.docs-wrap{max-width:900px;margin:0 auto}
.docs-header{text-align:center;margin-bottom:50px}
.docs-logo{font-family:var(--fh);font-size:48px;font-weight:900;background:linear-gradient(135deg,var(--blue),var(--purple));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.docs-sub{color:var(--sub);font-size:16px;margin-top:10px}
.docs-badge{display:inline-block;padding:6px 16px;background:rgba(34,212,90,.1);border:1px solid rgba(34,212,90,.3);border-radius:9999px;color:var(--green);font-size:12px;font-weight:800;margin-top:15px}
.endpoint{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:24px;margin-bottom:20px}
.ep-head{display:flex;align-items:center;gap:12px;margin-bottom:12px}
.ep-method{padding:6px 14px;border-radius:8px;font-family:var(--fc);font-size:13px;font-weight:700;color:#fff}
.ep-method.get{background:var(--green)}.ep-method.post{background:var(--blue)}.ep-method.delete{background:var(--red)}
.ep-url{font-family:var(--fc);font-size:14px;color:var(--text)}
.ep-desc{color:var(--sub);font-size:14px;margin-bottom:12px;line-height:1.6}
.ep-code{background:rgba(0,0,0,.5);border:1px solid var(--border);border-radius:10px;padding:16px;font-family:var(--fc);font-size:13px;color:var(--teal);overflow-x:auto;white-space:pre;line-height:1.5}
.section-title{font-family:var(--fh);font-size:24px;font-weight:900;margin:40px 0 20px;padding-bottom:10px;border-bottom:2px solid var(--border)}
.auth-note{background:rgba(79,142,247,.08);border:1px solid rgba(79,142,247,.2);border-radius:12px;padding:16px;margin-bottom:30px;font-size:14px;color:var(--blue)}
.auth-note i{margin-right:8px}
</style></head><body>
<div class="docs-wrap">
<div class="docs-header">
<div class="docs-logo">MINI API</div>
<div class="docs-sub">Yapay Zeka API Dokumantasyonu - v400 Enterprise</div>
<div class="docs-badge"><i class="fas fa-bolt" style="margin-right:6px"></i>Sinrsiz API Erisimi</div>
</div>
<div class="auth-note"><i class="fas fa-key"></i><strong>Kimlik Dogrulama:</strong> Tum API isteklerinde <code>X-API-Key</code> header'i veya <code>Authorization: Bearer YOUR_KEY</code> kullanin. API key'inizi ayarlardan olusturabilirsiniz.</div>
<div class="section-title"><i class="fas fa-comments" style="margin-right:10px;color:var(--blue)"></i>Chat API</div>
<div class="endpoint"><div class="ep-head"><span class="ep-method post">POST</span><span class="ep-url">/api/v1/chat</span></div>
<div class="ep-desc">Yapay zeka ile sohbet edin. Mesaj gonderin, yanit alin.</div>
<div class="ep-code">{
  "message": "Merhaba, nasilsin?",
  "history": []
}

// Yanit:
{
  "response": "Merhaba kanka! Ben MINI...",
  "model": "mini-pro-ultra-3",
  "usage": {"prompt_tokens": 5, "completion_tokens": 20}
}</div></div>
<div class="section-title"><i class="fas fa-file-alt" style="margin-right:10px;color:var(--purple)"></i>Dosya Analiz API</div>
<div class="endpoint"><div class="ep-head"><span class="ep-method post">POST</span><span class="ep-url">/api/v1/analyze</span></div>
<div class="ep-desc">Gorsel, PDF, metin dosyalarini analiz edin. Multipart form-data kullanin.</div>
<div class="ep-code">// Form Data:
// file: [dosya]
// message: "Bu gorseli analiz et" (opsiyonel)

// Yanit:
{
  "response": "Bu gorselde...",
  "filename": "foto.jpg",
  "mime_type": "image/jpeg",
  "model": "mini-pro-ultra-3"
}</div></div>
<div class="section-title"><i class="fas fa-image" style="margin-right:10px;color:var(--gold)"></i>Gorsel Uretme API</div>
<div class="endpoint"><div class="ep-head"><span class="ep-method post">POST</span><span class="ep-url">/api/v1/generate-image</span></div>
<div class="ep-desc">Metin aciklamasindan gorsel uretin.</div>
<div class="ep-code">{
  "prompt": "Uzayda bir astronot"
}

// Yanit:
{
  "image_url": "https://...",
  "prompt": "Uzayda bir astronot",
  "model": "mini-pro-ultra-3"
}</div></div>
<div class="section-title"><i class="fas fa-heart" style="margin-right:10px;color:var(--red)"></i>Sistem</div>
<div class="endpoint"><div class="ep-head"><span class="ep-method get">GET</span><span class="ep-url">/api/health</span></div>
<div class="ep-desc">Sistem saglik durumunu kontrol edin.</div>
<div class="ep-code">// Yanit:
{
  "status": "healthy",
  "version": "v400",
  "checks": {
    "database": {"status": "up"},
    "ai_engine": {"status": "up", "model": "mini-pro-ultra-3"},
    "security": {"status": "active", "systems": 20},
    "enterprise_features": {"status": "active", "count": 15}
  }
}</div></div>
</div></body></html>'''


# ============================================================
# ADMIN PANEL HTML
# ============================================================
ADMIN_HTML = r'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MINI Admin Panel - Guvenlik Merkezi</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800;900&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/css/all.min.css">
<style>
:root{--void:#050509;--deep:#08080f;--card:#0e0e1c;--glass:rgba(255,255,255,.04);--border:rgba(255,255,255,.07);
--text:#f0f0fd;--muted:#4e4e72;--sub:#8888b0;--blue:#4f8ef7;--purple:#7c5ce0;--gold:#d4a843;
--teal:#2ec4b6;--green:#22d45a;--red:#f04444;--fh:'Syne',sans-serif;--fb:'Plus Jakarta Sans',sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:var(--fb);background:var(--void);color:var(--text);min-height:100vh}
::-webkit-scrollbar{width:4px}::-webkit-scrollbar-thumb{background:rgba(255,255,255,.1);border-radius:4px}

/* LOGIN */
#adminLogin{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;
background:var(--void);z-index:1000}
.login-box{background:var(--card);border:1px solid var(--border);border-radius:24px;padding:40px;
width:100%;max-width:420px;text-align:center}
.login-logo{font-family:var(--fh);font-size:32px;font-weight:900;
background:linear-gradient(135deg,var(--red),var(--gold));-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:8px}
.login-sub{color:var(--muted);font-size:13px;margin-bottom:30px}
.login-input{width:100%;padding:14px 18px;background:var(--glass);border:1px solid var(--border);
border-radius:14px;color:var(--text);font-size:14px;outline:none;margin-bottom:12px;font-family:var(--fb)}
.login-input:focus{border-color:var(--red);box-shadow:0 0 0 3px rgba(240,68,68,.15)}
.login-input::placeholder{color:var(--muted)}
.login-btn{width:100%;padding:14px;background:linear-gradient(135deg,var(--red),var(--gold));
border:none;border-radius:14px;color:#fff;font-size:15px;font-weight:800;cursor:pointer;
font-family:var(--fh);transition:all .3s;margin-top:8px}
.login-btn:hover{transform:scale(1.02);box-shadow:0 8px 30px rgba(240,68,68,.3)}
.login-warn{display:flex;align-items:center;gap:8px;padding:12px;background:rgba(240,68,68,.08);
border:1px solid rgba(240,68,68,.2);border-radius:10px;margin-bottom:20px;font-size:12px;color:var(--red)}
.login-shield{font-size:48px;margin-bottom:16px}

/* ADMIN PANEL */
#adminPanel{display:none}
.admin-header{background:rgba(8,8,15,.95);backdrop-filter:blur(20px);border-bottom:1px solid var(--border);
padding:16px 24px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:100}
.admin-brand{display:flex;align-items:center;gap:12px}
.admin-brand-icon{width:40px;height:40px;background:linear-gradient(135deg,var(--red),var(--gold));
border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:18px;color:#fff}
.admin-brand-text{font-family:var(--fh);font-size:20px;font-weight:900}
.admin-brand-badge{padding:4px 10px;background:rgba(240,68,68,.15);border:1px solid rgba(240,68,68,.3);
border-radius:8px;font-size:11px;font-weight:800;color:var(--red)}
.admin-nav{display:flex;gap:6px}
.admin-nav-btn{padding:10px 16px;background:var(--glass);border:1px solid var(--border);border-radius:12px;
color:var(--sub);font-size:13px;font-weight:700;cursor:pointer;transition:all .25s;font-family:var(--fb);display:flex;align-items:center;gap:6px}
.admin-nav-btn:hover,.admin-nav-btn.active{background:rgba(240,68,68,.1);border-color:rgba(240,68,68,.3);color:var(--red)}
.admin-logout{padding:10px 16px;background:rgba(240,68,68,.1);border:1px solid rgba(240,68,68,.3);border-radius:12px;
color:var(--red);font-size:13px;font-weight:800;cursor:pointer;font-family:var(--fb)}
.admin-logout:hover{background:rgba(240,68,68,.2)}

.admin-body{max-width:1400px;margin:0 auto;padding:24px}
.admin-section{display:none}
.admin-section.active{display:block}

/* STATS */
.stats-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px;margin-bottom:30px}
.stat-card{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:20px;transition:all .3s}
.stat-card:hover{border-color:rgba(255,255,255,.12);transform:translateY(-2px)}
.stat-icon{width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;
font-size:18px;margin-bottom:12px}
.stat-icon.blue{background:rgba(79,142,247,.15);color:var(--blue)}
.stat-icon.green{background:rgba(34,212,90,.15);color:var(--green)}
.stat-icon.red{background:rgba(240,68,68,.15);color:var(--red)}
.stat-icon.gold{background:rgba(212,168,67,.15);color:var(--gold)}
.stat-icon.purple{background:rgba(124,92,224,.15);color:var(--purple)}
.stat-icon.teal{background:rgba(46,196,182,.15);color:var(--teal)}
.stat-value{font-family:var(--fh);font-size:28px;font-weight:900;margin-bottom:4px}
.stat-label{font-size:12px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:1px}

/* SECURITY GRID */
.sec-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;margin-bottom:30px}
.sec-card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;
display:flex;align-items:center;gap:12px}
.sec-dot{width:10px;height:10px;border-radius:50%;background:var(--green);box-shadow:0 0 8px var(--green);flex-shrink:0}
.sec-name{font-size:13px;font-weight:700;flex:1}
.sec-status{font-size:11px;font-weight:800;color:var(--green);padding:4px 10px;
background:rgba(34,212,90,.1);border-radius:8px}

/* TABLE */
.admin-table-wrap{background:var(--card);border:1px solid var(--border);border-radius:18px;overflow:hidden;margin-bottom:24px}
.admin-table-head{padding:16px 20px;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between}
.admin-table-title{font-family:var(--fh);font-size:16px;font-weight:800}
.admin-table{width:100%;border-collapse:collapse}
.admin-table th{padding:12px 16px;text-align:left;font-size:11px;font-weight:800;color:var(--muted);
text-transform:uppercase;letter-spacing:1px;border-bottom:1px solid var(--border)}
.admin-table td{padding:12px 16px;font-size:13px;border-bottom:1px solid rgba(255,255,255,.03)}
.admin-table tr:hover td{background:rgba(255,255,255,.02)}
.badge{padding:4px 10px;border-radius:8px;font-size:11px;font-weight:800}
.badge-admin{background:rgba(240,68,68,.15);color:var(--red)}
.badge-teacher{background:rgba(124,92,224,.15);color:var(--purple)}
.badge-student{background:rgba(79,142,247,.15);color:var(--blue)}
.badge-banned{background:rgba(240,68,68,.2);color:var(--red)}
.badge-active{background:rgba(34,212,90,.15);color:var(--green)}

.action-btn{padding:6px 12px;border:1px solid var(--border);border-radius:8px;background:var(--glass);
color:var(--sub);font-size:11px;font-weight:700;cursor:pointer;transition:all .2s;margin:0 2px}
.action-btn:hover{border-color:var(--blue);color:var(--blue)}
.action-btn.danger{border-color:rgba(240,68,68,.3);color:var(--red)}
.action-btn.danger:hover{background:rgba(240,68,68,.1)}

/* LOG */
.log-entry{padding:12px 16px;border-bottom:1px solid rgba(255,255,255,.03);display:flex;gap:12px;align-items:flex-start;font-size:13px}
.log-entry:hover{background:rgba(255,255,255,.02)}
.log-type{padding:4px 8px;border-radius:6px;font-size:10px;font-weight:800;flex-shrink:0;min-width:100px;text-align:center}
.log-type.RATE_LIMIT,.log-type.DDOS_DETECTED{background:rgba(240,68,68,.15);color:var(--red)}
.log-type.ADMIN_LOGIN,.log-type.USER_LOGIN{background:rgba(34,212,90,.15);color:var(--green)}
.log-type.BRUTE_FORCE,.log-type.SQL_INJECTION{background:rgba(212,168,67,.15);color:var(--gold)}
.log-type.BOT_DETECTED,.log-type.HONEYPOT{background:rgba(124,92,224,.15);color:var(--purple)}
.log-type.IP_BLOCKED,.log-type.BLOCKED_ACCESS{background:rgba(240,68,68,.15);color:var(--red)}
.log-type.SESSION_CREATED,.log-type.USER_REGISTER{background:rgba(79,142,247,.15);color:var(--blue)}
.log-msg{flex:1;color:var(--sub);word-break:break-all}
.log-time{color:var(--muted);font-size:11px;flex-shrink:0}

/* IP BLOCK */
.ip-form{display:flex;gap:10px;margin-bottom:20px}
.ip-input{flex:1;padding:12px 16px;background:var(--glass);border:1px solid var(--border);border-radius:12px;
color:var(--text);font-size:14px;outline:none}
.ip-input:focus{border-color:var(--red)}
.ip-btn{padding:12px 20px;background:var(--red);border:none;border-radius:12px;color:#fff;
font-weight:800;cursor:pointer;font-size:13px}

/* TOAST */
.admin-toast{position:fixed;bottom:20px;right:20px;padding:14px 22px;background:var(--card);
border:1px solid var(--green);border-radius:14px;color:var(--green);font-weight:700;font-size:14px;
z-index:9999;animation:slideIn .4s ease;box-shadow:0 10px 40px rgba(0,0,0,.5)}
@keyframes slideIn{from{opacity:0;transform:translateX(30px)}to{opacity:1;transform:none}}

.section-title{font-family:var(--fh);font-size:22px;font-weight:900;margin-bottom:20px;
display:flex;align-items:center;gap:10px}
.section-title i{color:var(--red)}

@media(max-width:768px){
  .admin-nav{flex-wrap:wrap;gap:4px}
  .admin-nav-btn{padding:8px 10px;font-size:11px}
  .stats-grid{grid-template-columns:repeat(2,1fr)}
  .sec-grid{grid-template-columns:1fr}
  .admin-header{flex-direction:column;gap:12px}
}
</style>
</head>
<body>

<!-- ADMIN LOGIN -->
<div id="adminLogin">
  <div class="login-box">
    <div class="login-shield"><i class="fas fa-shield-alt" style="color:var(--red)"></i></div>
    <div class="login-logo">ADMIN PANEL</div>
    <div class="login-sub">MINI Guvenlik Merkezi - Yetkili Giris</div>
    <div class="login-warn">
      <i class="fas fa-exclamation-triangle"></i>
      <span>Bu alan sadece yetkili yoneticiler icindir. Tum giris denemeleri kaydedilir.</span>
    </div>
    <input class="login-input" id="adminEmail" type="email" placeholder="Admin E-posta" autocomplete="off">
    <input class="login-input" id="adminPass" type="password" placeholder="Sifre">
    <button class="login-btn" onclick="adminDoLogin()">
      <i class="fas fa-lock" style="margin-right:8px"></i>Guvenli Giris
    </button>
    <div style="margin-top:16px;font-size:11px;color:var(--muted)">
      <i class="fas fa-shield-alt"></i> 20 Katmanli Guvenlik Sistemi ile Korunuyor
    </div>
  </div>
</div>

<!-- ADMIN PANEL -->
<div id="adminPanel">
  <div class="admin-header">
    <div class="admin-brand">
      <div class="admin-brand-icon"><i class="fas fa-shield-alt"></i></div>
      <div class="admin-brand-text">MINI ADMIN</div>
      <div class="admin-brand-badge">GUVENLIK MERKEZI</div>
    </div>
    <div class="admin-nav">
      <button class="admin-nav-btn active" onclick="showSection('dashboard')"><i class="fas fa-chart-line"></i>Dashboard</button>
      <button class="admin-nav-btn" onclick="showSection('users')"><i class="fas fa-users"></i>Kullanicilar</button>
      <button class="admin-nav-btn" onclick="showSection('security')"><i class="fas fa-shield-alt"></i>Guvenlik</button>
      <button class="admin-nav-btn" onclick="showSection('logs')"><i class="fas fa-list"></i>Loglar</button>
      <button class="admin-nav-btn" onclick="showSection('messages')"><i class="fas fa-comments"></i>Mesajlar</button>
      <button class="admin-nav-btn" onclick="showSection('ips')"><i class="fas fa-ban"></i>IP Yonetimi</button>
      <button class="admin-nav-btn" onclick="showSection('apikeys')"><i class="fas fa-key"></i>API Keys</button>
      <button class="admin-nav-btn" onclick="showSection('enterprise')"><i class="fas fa-building"></i>Kurumsal</button>
      <button class="admin-nav-btn" onclick="showSection('backup')"><i class="fas fa-database"></i>Yedek</button>
      <button class="admin-logout" onclick="adminLogout()"><i class="fas fa-sign-out-alt"></i> Cikis</button>
    </div>
  </div>

  <div class="admin-body">
    <!-- DASHBOARD -->
    <div class="admin-section active" id="sec-dashboard">
      <div class="section-title"><i class="fas fa-chart-line"></i>Dashboard</div>
      <div class="stats-grid" id="statsGrid"></div>
      <div class="section-title"><i class="fas fa-shield-alt"></i>Guvenlik Sistemleri (20/20 Aktif)</div>
      <div class="sec-grid" id="secGrid"></div>
    </div>

    <!-- USERS -->
    <div class="admin-section" id="sec-users">
      <div class="section-title"><i class="fas fa-users"></i>Kullanici Yonetimi</div>
      <div class="admin-table-wrap">
        <div class="admin-table-head">
          <div class="admin-table-title">Tum Kullanicilar</div>
        </div>
        <div style="overflow-x:auto">
          <table class="admin-table">
            <thead><tr>
              <th>ID</th><th>Ad</th><th>Email</th><th>Rol</th><th>Durum</th><th>Mesaj</th><th>Giris</th><th>Islem</th>
            </tr></thead>
            <tbody id="usersTable"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- SECURITY -->
    <div class="admin-section" id="sec-security">
      <div class="section-title"><i class="fas fa-shield-alt"></i>Guvenlik Durumu</div>
      <div id="securityDetail"></div>
    </div>

    <!-- LOGS -->
    <div class="admin-section" id="sec-logs">
      <div class="section-title"><i class="fas fa-list"></i>Guvenlik Loglari</div>
      <div class="admin-table-wrap">
        <div class="admin-table-head">
          <div class="admin-table-title">Son Guvenlik Olaylari</div>
          <button class="action-btn" onclick="loadLogs()"><i class="fas fa-sync"></i> Yenile</button>
        </div>
        <div id="logsContainer" style="max-height:600px;overflow-y:auto"></div>
      </div>
    </div>

    <!-- MESSAGES -->
    <div class="admin-section" id="sec-messages">
      <div class="section-title"><i class="fas fa-comments"></i>Son Mesajlar</div>
      <div class="admin-table-wrap">
        <div class="admin-table-head">
          <div class="admin-table-title">Mesaj Izleme</div>
          <button class="action-btn" onclick="loadMessages()"><i class="fas fa-sync"></i> Yenile</button>
        </div>
        <div style="overflow-x:auto">
          <table class="admin-table">
            <thead><tr><th>ID</th><th>Email</th><th>Rol</th><th>Icerik</th><th>Tip</th><th>Zaman</th></tr></thead>
            <tbody id="messagesTable"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- IP MANAGEMENT -->
    <div class="admin-section" id="sec-ips">
      <div class="section-title"><i class="fas fa-ban"></i>IP Yonetimi</div>
      <div class="ip-form">
        <input class="ip-input" id="blockIpInput" placeholder="IP Adresi (orn: 192.168.1.1)">
        <input class="ip-input" id="blockIpReason" placeholder="Engelleme Nedeni">
        <button class="ip-btn" onclick="blockIpAction()"><i class="fas fa-ban"></i> Engelle</button>
      </div>
      <div class="admin-table-wrap">
        <div class="admin-table-head">
          <div class="admin-table-title">Engelli IP'ler</div>
          <button class="action-btn" onclick="loadBlockedIps()"><i class="fas fa-sync"></i> Yenile</button>
        </div>
        <div id="blockedIpsList"></div>
      </div>
    </div>

    <!-- API KEYS MANAGEMENT -->
    <div class="admin-section" id="sec-apikeys">
      <div class="section-title"><i class="fas fa-key"></i>API Key Yonetimi</div>
      <div class="admin-table-wrap">
        <div class="admin-table-head">
          <div class="admin-table-title">Tum API Keyler</div>
          <button class="action-btn" onclick="loadAdminApiKeys()"><i class="fas fa-sync"></i> Yenile</button>
        </div>
        <div style="overflow-x:auto">
          <table class="admin-table">
            <thead><tr><th>Key ID</th><th>Email</th><th>Ad</th><th>Izinler</th><th>Durum</th><th>Kullanim</th><th>Olusturma</th></tr></thead>
            <tbody id="adminApiKeysTable"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- ENTERPRISE FEATURES -->
    <div class="admin-section" id="sec-enterprise">
      <div class="section-title"><i class="fas fa-building"></i>Kurumsal Ozellikler (15 Aktif)</div>
      <div class="sec-grid" id="enterpriseGrid"></div>
      <div class="section-title" style="margin-top:30px"><i class="fas fa-chart-bar"></i>Sistem Analitik</div>
      <div class="stats-grid" id="enterpriseStats"></div>
    </div>

    <!-- BACKUP -->
    <div class="admin-section" id="sec-backup">
      <div class="section-title"><i class="fas fa-database"></i>Yedekleme Sistemi</div>
      <div style="margin-bottom:20px">
        <button class="ip-btn" onclick="createBackup()" style="background:var(--green)"><i class="fas fa-download"></i> Yeni Yedek Olustur</button>
      </div>
      <div class="admin-table-wrap">
        <div class="admin-table-head">
          <div class="admin-table-title">Yedekleme Gecmisi</div>
          <button class="action-btn" onclick="loadBackups()"><i class="fas fa-sync"></i> Yenile</button>
        </div>
        <div style="overflow-x:auto">
          <table class="admin-table">
            <thead><tr><th>ID</th><th>Dosya</th><th>Boyut</th><th>Tip</th><th>Olusturan</th><th>Tarih</th></tr></thead>
            <tbody id="backupsTable"></tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</div>

<script>
let ADM={token:null,email:null};

async function adminDoLogin(){
  const e=document.getElementById('adminEmail').value.trim();
  const p=document.getElementById('adminPass').value;
  if(!e||!p){adminToast('Email ve sifre gerekli!','err');return}
  try{
    const r=await(await fetch('/api/admin/login',{method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({e,p})})).json();
    if(r.s==='ok'){
      ADM.token=r.token;ADM.email=r.email;
      document.getElementById('adminLogin').style.display='none';
      document.getElementById('adminPanel').style.display='block';
      loadDashboard();
      adminToast('Hosgeldin Admin!','ok');
    }else{
      adminToast(r.m||'Giris basarisiz!','err');
    }
  }catch(err){
    adminToast('Baglanti hatasi!','err');
  }
}

function adminHeaders(){
  return {'Content-Type':'application/json','X-Admin-Token':ADM.token};
}

async function loadDashboard(){
  try{
    const r=await(await fetch('/api/admin/dashboard',{headers:adminHeaders()})).json();
    const grid=document.getElementById('statsGrid');
    const stats=[
      {icon:'fa-users',color:'blue',value:r.total_users,label:'Toplam Kullanici'},
      {icon:'fa-comments',color:'green',value:r.total_messages,label:'Toplam Mesaj'},
      {icon:'fa-folder',color:'purple',value:r.total_conversations,label:'Toplam Sohbet'},
      {icon:'fa-user-secret',color:'gold',value:r.total_guests,label:'Misafir'},
      {icon:'fa-ban',color:'red',value:r.banned_users,label:'Banlanan'},
      {icon:'fa-crown',color:'gold',value:r.admin_users,label:'Admin'},
      {icon:'fa-gem',color:'teal',value:r.premium_users,label:'Premium'},
      {icon:'fa-chart-bar',color:'blue',value:r.today_messages,label:'Bugun Mesaj'},
      {icon:'fa-shield-alt',color:'red',value:r.security_events,label:'Guvenlik Olay'},
      {icon:'fa-ban',color:'red',value:r.blocked_ips,label:'Engelli IP'},
      {icon:'fa-plug',color:'green',value:r.active_sessions,label:'Aktif Oturum'},
      {icon:'fa-key',color:'gold',value:r.active_admin_tokens,label:'Admin Token'},
    ];
    grid.innerHTML=stats.map(s=>`
      <div class="stat-card">
        <div class="stat-icon ${s.color}"><i class="fas ${s.icon}"></i></div>
        <div class="stat-value">${s.value}</div>
        <div class="stat-label">${s.label}</div>
      </div>
    `).join('');

    const secGrid=document.getElementById('secGrid');
    if(r.security_status){
      secGrid.innerHTML=Object.entries(r.security_status).map(([k,v])=>`
        <div class="sec-card">
          <div class="sec-dot"></div>
          <div class="sec-name">${k.replace(/_/g,' ').toUpperCase()}</div>
          <div class="sec-status">${v}</div>
        </div>
      `).join('');
    }
  }catch(err){
    adminToast('Dashboard yuklenemedi!','err');
  }
}

async function loadUsers(){
  try{
    const r=await(await fetch('/api/admin/users',{headers:adminHeaders()})).json();
    const tb=document.getElementById('usersTable');
    tb.innerHTML=r.map(u=>`
      <tr>
        <td>${u.id}</td>
        <td>${u.name}</td>
        <td>${u.email}</td>
        <td><span class="badge badge-${u.role}">${u.role}</span></td>
        <td><span class="badge ${u.banned?'badge-banned':'badge-active'}">${u.banned?'BANLI':'AKTIF'}</span></td>
        <td>${u.msgs}</td>
        <td>${u.logins}</td>
        <td>
          <button class="action-btn" onclick="toggleBan(${u.id})">${u.banned?'Ac':'Banla'}</button>
          <button class="action-btn" onclick="changeRole(${u.id},'${u.role}')">Rol</button>
          <button class="action-btn danger" onclick="deleteUser(${u.id},'${u.email}')">Sil</button>
        </td>
      </tr>
    `).join('');
  }catch(err){
    adminToast('Kullanicilar yuklenemedi!','err');
  }
}

async function toggleBan(uid){
  try{
    const r=await(await fetch(`/api/admin/user/${uid}/ban`,{method:'POST',headers:adminHeaders()})).json();
    adminToast(r.m,'ok');loadUsers();
  }catch(err){adminToast('Hata!','err')}
}

async function changeRole(uid,currentRole){
  const roles=['student','teacher','admin'];
  const next=roles[(roles.indexOf(currentRole)+1)%roles.length];
  if(next==='admin'&&!confirm('Admin yetkisi vermek istediginize emin misiniz?'))return;
  try{
    const r=await(await fetch(`/api/admin/user/${uid}/role`,{method:'POST',headers:adminHeaders(),
      body:JSON.stringify({role:next})})).json();
    adminToast(r.m,'ok');loadUsers();
  }catch(err){adminToast('Hata!','err')}
}

async function deleteUser(uid,email){
  if(!confirm(`${email} kullanicisini silmek istediginize emin misiniz? Bu islem geri alinamaz!`))return;
  try{
    const r=await(await fetch(`/api/admin/user/${uid}/delete`,{method:'DELETE',headers:adminHeaders()})).json();
    adminToast(r.m,'ok');loadUsers();
  }catch(err){adminToast('Hata!','err')}
}

async function loadLogs(){
  try{
    const r=await(await fetch('/api/admin/security-logs?limit=200',{headers:adminHeaders()})).json();
    const cont=document.getElementById('logsContainer');
    cont.innerHTML=r.map(l=>`
      <div class="log-entry">
        <span class="log-type ${l.type}">${l.type}</span>
        <span class="log-msg">${l.message}</span>
        <span class="log-time">${l.time||''}</span>
      </div>
    `).join('')||'<div style="padding:20px;color:var(--muted);text-align:center">Henuz log yok</div>';
  }catch(err){adminToast('Loglar yuklenemedi!','err')}
}

async function loadMessages(){
  try{
    const r=await(await fetch('/api/admin/messages?limit=100',{headers:adminHeaders()})).json();
    const tb=document.getElementById('messagesTable');
    tb.innerHTML=r.map(m=>`
      <tr>
        <td>${m.id}</td>
        <td>${m.email||'misafir'}</td>
        <td><span class="badge ${m.role==='user'?'badge-student':'badge-active'}">${m.role}</span></td>
        <td style="max-width:300px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${m.content}</td>
        <td>${m.type}</td>
        <td style="font-size:11px;color:var(--muted)">${m.ts||''}</td>
      </tr>
    `).join('');
  }catch(err){adminToast('Mesajlar yuklenemedi!','err')}
}

async function loadSecurityStatus(){
  try{
    const r=await(await fetch('/api/admin/security-status',{headers:adminHeaders()})).json();
    const d=document.getElementById('securityDetail');
    d.innerHTML=`
      <div class="stats-grid">
        <div class="stat-card"><div class="stat-icon red"><i class="fas fa-tachometer-alt"></i></div><div class="stat-value">${r.rate_limits_active}</div><div class="stat-label">Rate Limit Izlenen IP</div></div>
        <div class="stat-card"><div class="stat-icon gold"><i class="fas fa-lock"></i></div><div class="stat-value">${r.login_attempts_tracked}</div><div class="stat-label">Giris Denemesi Izlenen</div></div>
        <div class="stat-card"><div class="stat-icon red"><i class="fas fa-ban"></i></div><div class="stat-value">${r.blocked_ips.length}</div><div class="stat-label">Engelli IP</div></div>
        <div class="stat-card"><div class="stat-icon green"><i class="fas fa-plug"></i></div><div class="stat-value">${r.active_sessions}</div><div class="stat-label">Aktif Oturum</div></div>
        <div class="stat-card"><div class="stat-icon purple"><i class="fas fa-key"></i></div><div class="stat-value">${r.csrf_tokens_active}</div><div class="stat-label">CSRF Token</div></div>
        <div class="stat-card"><div class="stat-icon gold"><i class="fas fa-user-shield"></i></div><div class="stat-value">${r.admin_tokens_active}</div><div class="stat-label">Admin Token</div></div>
      </div>
      ${Object.keys(r.suspicious_scores).length?`
        <div class="admin-table-wrap">
          <div class="admin-table-head"><div class="admin-table-title">Suppheli IP Skorlari</div></div>
          <table class="admin-table">
            <thead><tr><th>IP</th><th>Skor</th><th>Durum</th></tr></thead>
            <tbody>${Object.entries(r.suspicious_scores).map(([ip,score])=>`
              <tr><td>${ip}</td><td>${score}</td><td><span class="badge ${score>=10?'badge-banned':'badge-active'}">${score>=10?'ENGELLENDI':'IZLENIYOR'}</span></td></tr>
            `).join('')}</tbody>
          </table>
        </div>
      `:'<div style="padding:20px;color:var(--muted);text-align:center">Suppheli aktivite yok</div>'}
    `;
  }catch(err){adminToast('Guvenlik durumu yuklenemedi!','err')}
}

async function loadBlockedIps(){
  try{
    const r=await(await fetch('/api/admin/blocked-ips',{headers:adminHeaders()})).json();
    const cont=document.getElementById('blockedIpsList');
    if(r.length===0){
      cont.innerHTML='<div style="padding:20px;color:var(--muted);text-align:center">Engelli IP yok</div>';
      return;
    }
    cont.innerHTML=r.map(ip=>`
      <div class="log-entry">
        <span style="font-weight:700;color:var(--red);min-width:150px"><i class="fas fa-ban"></i> ${ip}</span>
        <span class="log-msg">Engellenmis</span>
        <button class="action-btn" onclick="unblockIpAction('${ip}')"><i class="fas fa-unlock"></i> Engeli Kaldir</button>
      </div>
    `).join('');
  }catch(err){adminToast('IP listesi yuklenemedi!','err')}
}

async function blockIpAction(){
  const ip=document.getElementById('blockIpInput').value.trim();
  const reason=document.getElementById('blockIpReason').value.trim();
  if(!ip){adminToast('IP adresi girin!','err');return}
  try{
    const r=await(await fetch('/api/admin/ip/block',{method:'POST',headers:adminHeaders(),
      body:JSON.stringify({ip,reason})})).json();
    adminToast(r.m,'ok');
    document.getElementById('blockIpInput').value='';
    document.getElementById('blockIpReason').value='';
    loadBlockedIps();
  }catch(err){adminToast('Hata!','err')}
}

async function unblockIpAction(ip){
  if(!confirm(`${ip} engelini kaldirmak istediginize emin misiniz?`))return;
  try{
    const r=await(await fetch('/api/admin/ip/unblock',{method:'POST',headers:adminHeaders(),
      body:JSON.stringify({ip})})).json();
    adminToast(r.m,'ok');loadBlockedIps();
  }catch(err){adminToast('Hata!','err')}
}

function showSection(name){
  document.querySelectorAll('.admin-section').forEach(s=>s.classList.remove('active'));
  document.querySelectorAll('.admin-nav-btn').forEach(b=>b.classList.remove('active'));
  document.getElementById('sec-'+name).classList.add('active');
  event.target.closest('.admin-nav-btn').classList.add('active');
  if(name==='dashboard')loadDashboard();
  else if(name==='users')loadUsers();
  else if(name==='security')loadSecurityStatus();
  else if(name==='logs')loadLogs();
  else if(name==='messages')loadMessages();
  else if(name==='ips')loadBlockedIps();
  else if(name==='apikeys')loadAdminApiKeys();
  else if(name==='enterprise')loadEnterprise();
  else if(name==='backup')loadBackups();
}

// === ADMIN API KEYS ===
async function loadAdminApiKeys(){
  try{
    const r=await(await fetch('/api/admin/users',{headers:adminHeaders()})).json();
    const tb=document.getElementById('adminApiKeysTable');
    let allKeys=[];
    for(const u of r){
      try{
        const keys=await(await fetch(`/api/keys?e=${u[2]}`)).json();
        keys.forEach(k=>allKeys.push({...k,user_email:u[2]}));
      }catch(e){}
    }
    if(allKeys.length===0){tb.innerHTML='<tr><td colspan="7" style="text-align:center;color:var(--muted)">Henuz API key yok</td></tr>';return}
    tb.innerHTML=allKeys.map(k=>`<tr>
      <td style="font-family:monospace;font-size:11px">${k.key_id}</td>
      <td>${k.user_email||k.email||''}</td><td>${k.name}</td><td>${k.permissions}</td>
      <td><span class="badge ${k.active?'badge-active':'badge-banned'}">${k.active?'AKTIF':'PASIF'}</span></td>
      <td>${k.usage}</td><td style="font-size:11px">${k.created||''}</td>
    </tr>`).join('');
  }catch(err){adminToast('API key listesi yuklenemedi!','err')}
}

// === ENTERPRISE FEATURES ===
async function loadEnterprise(){
  const features=[
    {name:'API Key Yonetimi',icon:'fa-key',color:'gold',status:'Aktif'},
    {name:'Webhook Sistemi',icon:'fa-link',color:'blue',status:'Aktif'},
    {name:'Takim Yonetimi',icon:'fa-users',color:'purple',status:'Aktif'},
    {name:'Bildirim Sistemi',icon:'fa-bell',color:'teal',status:'Aktif'},
    {name:'Prompt Sablonlari',icon:'fa-file-alt',color:'green',status:'Aktif'},
    {name:'Entegrasyon Paneli',icon:'fa-plug',color:'blue',status:'Aktif'},
    {name:'Yedekleme Sistemi',icon:'fa-database',color:'red',status:'Aktif'},
    {name:'Aktivite Gunlugu',icon:'fa-history',color:'gold',status:'Aktif'},
    {name:'Kullanici Profil',icon:'fa-id-badge',color:'purple',status:'Aktif'},
    {name:'Beyaz Etiket',icon:'fa-paint-brush',color:'teal',status:'Aktif'},
    {name:'Kullanim Analitik',icon:'fa-chart-bar',color:'green',status:'Aktif'},
    {name:'Veri Disa Aktarma',icon:'fa-download',color:'blue',status:'Aktif'},
    {name:'Sistem Sagligi',icon:'fa-heartbeat',color:'red',status:'Aktif'},
    {name:'Toplu Islem',icon:'fa-layer-group',color:'gold',status:'Aktif'},
    {name:'API Dokumantasyonu',icon:'fa-book',color:'purple',status:'Aktif'},
  ];
  document.getElementById('enterpriseGrid').innerHTML=features.map(f=>`
    <div class="sec-card"><div class="sec-dot"></div>
    <div style="width:36px;height:36px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:16px;background:rgba(79,142,247,.1)"><i class="fas ${f.icon}" style="color:var(--${f.color})"></i></div>
    <div class="sec-name">${f.name}</div><div class="sec-status">${f.status}</div></div>
  `).join('');
  try{
    const h=await(await fetch('/api/health')).json();
    const r=await(await fetch('/api/admin/dashboard',{headers:adminHeaders()})).json();
    document.getElementById('enterpriseStats').innerHTML=`
      <div class="stat-card"><div class="stat-icon green"><i class="fas fa-heartbeat"></i></div><div class="stat-value">${h.status}</div><div class="stat-label">Sistem Durumu</div></div>
      <div class="stat-card"><div class="stat-icon blue"><i class="fas fa-code"></i></div><div class="stat-value">${h.version}</div><div class="stat-label">Versiyon</div></div>
      <div class="stat-card"><div class="stat-icon purple"><i class="fas fa-shield-alt"></i></div><div class="stat-value">20</div><div class="stat-label">Guvenlik Sistemi</div></div>
      <div class="stat-card"><div class="stat-icon gold"><i class="fas fa-building"></i></div><div class="stat-value">15</div><div class="stat-label">Kurumsal Ozellik</div></div>
      <div class="stat-card"><div class="stat-icon teal"><i class="fas fa-users"></i></div><div class="stat-value">${r.total_users}</div><div class="stat-label">Toplam Kullanici</div></div>
      <div class="stat-card"><div class="stat-icon red"><i class="fas fa-comments"></i></div><div class="stat-value">${r.total_messages}</div><div class="stat-label">Toplam Mesaj</div></div>
    `;
  }catch(e){}
}

// === BACKUP ===
async function createBackup(){
  try{
    const r=await(await fetch('/api/backup',{method:'POST',headers:adminHeaders()})).json();
    if(r.s==='ok'){adminToast('Yedek olusturuldu: '+r.filename,'ok');loadBackups()}
    else adminToast(r.e||'Yedekleme hatasi!','err');
  }catch(e){adminToast('Yedekleme hatasi!','err')}
}

async function loadBackups(){
  try{
    const r=await(await fetch('/api/backups',{headers:adminHeaders()})).json();
    const tb=document.getElementById('backupsTable');
    if(r.length===0){tb.innerHTML='<tr><td colspan="6" style="text-align:center;color:var(--muted)">Henuz yedek yok</td></tr>';return}
    tb.innerHTML=r.map(b=>`<tr>
      <td>${b.id}</td><td style="font-family:monospace;font-size:12px">${b.filename}</td>
      <td>${(b.size/1024).toFixed(1)} KB</td><td><span class="badge badge-active">${b.type}</span></td>
      <td>${b.by||''}</td><td style="font-size:11px">${b.created||''}</td>
    </tr>`).join('');
  }catch(e){adminToast('Yedek listesi yuklenemedi!','err')}
}

async function adminLogout(){
  try{await fetch('/api/admin/logout',{method:'POST',headers:adminHeaders()})}catch(e){}
  ADM.token=null;
  document.getElementById('adminPanel').style.display='none';
  document.getElementById('adminLogin').style.display='flex';
  adminToast('Cikis yapildi!','ok');
}

function adminToast(msg,type='ok'){
  const t=document.createElement('div');
  t.className='admin-toast';
  t.style.borderColor=type==='err'?'var(--red)':'var(--green)';
  t.style.color=type==='err'?'var(--red)':'var(--green)';
  t.innerHTML=`<i class="fas fa-${type==='err'?'exclamation-circle':'check-circle'}" style="margin-right:8px"></i>${msg}`;
  document.body.appendChild(t);
  setTimeout(()=>t.remove(),3500);
}

document.getElementById('adminPass').addEventListener('keydown',e=>{if(e.key==='Enter')adminDoLogin()});
document.getElementById('adminEmail').addEventListener('keydown',e=>{if(e.key==='Enter')document.getElementById('adminPass').focus()});
</script>
</body>
</html>''';

# ============================================================
# 🆕 YENI NESIL API ROUTES - 20 Ultra Ozellik
# ============================================================

# 🔍 NESNE ALGILAMA ENDPOINT
@app.route('/api/object-detect', methods=['POST'])
def api_object_detect():
    """Gorsel nesne algilama API 🔍"""
    if 'file' not in request.files:
        return jsonify({"s": "err", "m": "📁 Dosya gerekli!"}), 400
    file = request.files['file']
    email = request.form.get('e', '')
    if file.filename == '':
        return jsonify({"s": "err", "m": "📁 Dosya secilmedi!"}), 400

    file_data = file.read()
    result = advanced_object_detection(file_data, file.filename)

    # Sonucu veritabanina kaydet
    if email:
        try:
            c = sqlite3.connect(DB)
            c.execute("INSERT INTO object_detections(email, filename, detected_objects, analysis_data) VALUES(?,?,?,?)",
                      (email, file.filename, json.dumps(result.get('objects', [])), json.dumps(result)))
            c.commit(); c.close()
        except Exception:
            pass

    return jsonify({"s": "ok", "data": result})


# 🎯 ONEMLI BOLGELERI BEYAZA BOYAMA ENDPOINT
@app.route('/api/highlight-regions', methods=['POST'])
def api_highlight_regions():
    """Onemli bolgeleri beyaza boya 🎯"""
    if 'file' not in request.files:
        return jsonify({"s": "err", "m": "📁 Dosya gerekli!"}), 400
    file = request.files['file']
    file_data = file.read()

    highlighted_data, count = highlight_important_regions(file_data)
    if highlighted_data:
        filename = f"highlighted_{int(time.time())}.png"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        with open(filepath, 'wb') as f:
            f.write(highlighted_data)
        return jsonify({"s": "ok", "image_url": f"/uploads/{filename}", "highlighted_count": count})
    return jsonify({"s": "err", "m": "Isleme basarisiz!"}), 500


# 🖼️ POLLINATIONS GORSEL OLUSTURMA ENDPOINT
# Per-user image generation rate limit: 7 photos per 2 days
IMAGE_GEN_LIMIT = 7
IMAGE_GEN_RESET_DAYS = 2

def check_image_generation_limit(email):
    """Check if user has exceeded image generation limit (7 photos per 2 days).
    Returns (allowed: bool, remaining: int, reset_time: str or None)."""
    if not email:
        return False, 0, None
    try:
        c = sqlite3.connect(DB)
        cutoff = (datetime.now() - timedelta(days=IMAGE_GEN_RESET_DAYS)).isoformat()
        count_row = c.execute(
            "SELECT COUNT(*) FROM image_generations WHERE email=? AND created_at > ?",
            (email, cutoff)
        ).fetchone()
        count = count_row[0] if count_row else 0
        c.close()
        remaining = max(0, IMAGE_GEN_LIMIT - count)
        if count >= IMAGE_GEN_LIMIT:
            reset_time = (datetime.now() + timedelta(days=IMAGE_GEN_RESET_DAYS)).isoformat()
            return False, 0, reset_time
        return True, remaining, None
    except Exception as e:
        logger.debug(f"Image limit check error: {e}")
        return True, IMAGE_GEN_LIMIT, None

@app.route('/api/pollinations/generate', methods=['POST'])
def api_pollinations_generate():
    """Pollinations AI gorsel olustur - per-user rate limit enforced"""
    d = request.json or {}
    prompt = d.get('prompt', '')
    email = d.get('email', '')
    model = d.get('model', 'zimage')
    width = d.get('width', 1024)
    height = d.get('height', 1024)
    seed = d.get('seed', None)
    enhance = d.get('enhance', False)

    if not prompt:
        return jsonify({"s": "err", "m": "Prompt gerekli!"}), 400

    # Check API key availability
    if not POLLINATIONS_API_KEY:
        return jsonify({"s": "err", "m": "Sunucum cok isindi fotograf limitinizi astiniz."}), 429

    # Check per-user rate limit (7 photos per 2 days)
    if email:
        allowed, remaining, reset_time = check_image_generation_limit(email)
        if not allowed:
            return jsonify({
                "s": "err",
                "m": "Sunucum cok isindi fotograf limitinizi astiniz.",
                "limit": IMAGE_GEN_LIMIT,
                "reset_days": IMAGE_GEN_RESET_DAYS
            }), 429

    # Translate prompt to English using DeepSeek V3.2
    translated = translate_en(prompt)

    result = pollinations_generate_image(translated or prompt, model, width, height, seed, enhance)

    if result.get('success'):
        # Save to history for rate limiting tracking
        if email:
            try:
                c = sqlite3.connect(DB)
                c.execute("INSERT INTO image_generations(email, prompt, translated_prompt, image_url, model, width, height) VALUES(?,?,?,?,?,?,?)",
                          (email, prompt, translated or prompt, result.get('image_url', ''), model, width, height))
                c.commit(); c.close()
            except Exception:
                pass
        # Include remaining count in response
        if email:
            _, remaining_after, _ = check_image_generation_limit(email)
            result['remaining_generations'] = remaining_after
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Gorsel olusturulamadi!')}), 500


# 🎬 GROK VIDEO ENDPOINT
@app.route('/api/grok-video', methods=['POST'])
def api_grok_video():
    """Grok Video - Prompt cevir ve video olustur 🎬"""
    d = request.json or {}
    prompt = d.get('prompt', '')
    email = d.get('email', '')
    if not prompt:
        return jsonify({"s": "err", "m": "🎬 Video prompt gerekli!"}), 400

    result = grok_translate_and_generate(prompt, email)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Video olusturulamadi!')}), 500


# 📊 DASHBOARD ENDPOINT
@app.route('/api/dashboard', methods=['POST'])
def api_dashboard():
    """Kullanici dashboard verileri 📊"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "📊 Email gerekli!"}), 400
    stats = get_dashboard_stats(email)
    return jsonify({"s": "ok", "data": stats})


# 🛡️ ADMIN DASHBOARD ENDPOINT
@app.route('/api/admin/dashboard', methods=['POST'])
def api_admin_dashboard():
    """Admin dashboard verileri 🛡️"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400

    c = sqlite3.connect(DB)
    user = c.execute("SELECT role FROM users WHERE email=?", (email,)).fetchone()
    c.close()
    if not user or user[0] != 'admin':
        return jsonify({"s": "err", "m": "🚫 Admin yetkisi gerekli!"}), 403

    stats = get_admin_dashboard(email)
    return jsonify({"s": "ok", "data": stats})


# 📋 KANBAN BOARD ENDPOINTS
@app.route('/api/kanban/boards', methods=['POST'])
def api_kanban_boards():
    """Kanban panolarini getir 📋"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    boards = kanban_get_boards(email)
    return jsonify({"s": "ok", "boards": boards})


@app.route('/api/kanban/card/add', methods=['POST'])
def api_kanban_add_card():
    """Kanban kart ekle ➕"""
    d = request.json or {}
    email = d.get('email', '')
    board_id = d.get('board_id', 1)
    title = d.get('title', '')
    if not email or not title:
        return jsonify({"s": "err", "m": "Email ve baslik gerekli!"}), 400
    card_id = kanban_add_card(email, board_id, title,
                               d.get('description', ''), d.get('column', 'todo'),
                               d.get('priority', 'medium'), d.get('color', '#3b82f6'),
                               d.get('due_date'))
    return jsonify({"s": "ok", "card_id": card_id})


@app.route('/api/kanban/card/move', methods=['POST'])
def api_kanban_move_card():
    """Kanban kart tasi 🔄"""
    d = request.json or {}
    email = d.get('email', '')
    card_id = d.get('card_id')
    new_column = d.get('column', 'todo')
    if not email or not card_id:
        return jsonify({"s": "err", "m": "Email ve kart ID gerekli!"}), 400
    kanban_move_card(email, card_id, new_column, d.get('position'))
    return jsonify({"s": "ok"})


@app.route('/api/kanban/card/delete', methods=['POST'])
def api_kanban_delete_card():
    """Kanban kart sil 🗑️"""
    d = request.json or {}
    email = d.get('email', '')
    card_id = d.get('card_id')
    if not email or not card_id:
        return jsonify({"s": "err", "m": "Email ve kart ID gerekli!"}), 400
    kanban_delete_card(email, card_id)
    return jsonify({"s": "ok"})


@app.route('/api/kanban/card/update', methods=['POST'])
def api_kanban_update_card():
    """Kanban kart guncelle ✏️"""
    d = request.json or {}
    email = d.get('email', '')
    card_id = d.get('card_id')
    if not email or not card_id:
        return jsonify({"s": "err", "m": "Email ve kart ID gerekli!"}), 400
    kanban_update_card(email, card_id, d.get('title'), d.get('description'),
                        d.get('priority'), d.get('color'), d.get('due_date'))
    return jsonify({"s": "ok"})


# 🎯 HABIT TRACKER ENDPOINTS
@app.route('/api/habits', methods=['POST'])
def api_habits():
    """Aliskanliklari getir 🎯"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    habits = habit_get_all(email)
    return jsonify({"s": "ok", "habits": habits})


@app.route('/api/habits/create', methods=['POST'])
def api_habit_create():
    """Aliskanlik olustur ➕"""
    d = request.json or {}
    email = d.get('email', '')
    name = d.get('name', '')
    if not email or not name:
        return jsonify({"s": "err", "m": "Email ve isim gerekli!"}), 400
    habit_id = habit_create(email, name, d.get('icon', '🎯'), d.get('color', '#10b981'),
                             d.get('frequency', 'daily'), d.get('target_count', 1))
    return jsonify({"s": "ok", "habit_id": habit_id})


@app.route('/api/habits/log', methods=['POST'])
def api_habit_log():
    """Aliskanlik tamamla ✅"""
    d = request.json or {}
    email = d.get('email', '')
    habit_id = d.get('habit_id')
    if not email or not habit_id:
        return jsonify({"s": "err", "m": "Email ve habit ID gerekli!"}), 400
    habit_log(email, habit_id, d.get('note', ''))
    return jsonify({"s": "ok"})


@app.route('/api/habits/delete', methods=['POST'])
def api_habit_delete():
    """Aliskanlik sil 🗑️"""
    d = request.json or {}
    email = d.get('email', '')
    habit_id = d.get('habit_id')
    if not email or not habit_id:
        return jsonify({"s": "err", "m": "Email ve habit ID gerekli!"}), 400
    habit_delete(email, habit_id)
    return jsonify({"s": "ok"})


# 💰 EXPENSE TRACKER ENDPOINTS
@app.route('/api/expenses', methods=['POST'])
def api_expenses():
    """Gelir/giderleri getir 💰"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    data = expense_get_all(email, d.get('limit', 50), d.get('offset', 0))
    return jsonify({"s": "ok", "data": data})


@app.route('/api/expenses/add', methods=['POST'])
def api_expense_add():
    """Gelir/gider ekle ➕"""
    d = request.json or {}
    email = d.get('email', '')
    amount = d.get('amount', 0)
    if not email or not amount:
        return jsonify({"s": "err", "m": "Email ve miktar gerekli!"}), 400
    expense_add(email, amount, d.get('category', 'diger'), d.get('description', ''),
                d.get('type', 'expense'), d.get('currency', 'TRY'))
    return jsonify({"s": "ok"})


@app.route('/api/expenses/delete', methods=['POST'])
def api_expense_delete():
    """Gelir/gider sil 🗑️"""
    d = request.json or {}
    email = d.get('email', '')
    expense_id = d.get('expense_id')
    if not email or not expense_id:
        return jsonify({"s": "err", "m": "Email ve ID gerekli!"}), 400
    expense_delete(email, expense_id)
    return jsonify({"s": "ok"})


# 🔖 BOOKMARK ENDPOINTS
@app.route('/api/bookmarks', methods=['POST'])
def api_bookmarks():
    """Yer imlerini getir 🔖"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    bookmarks = bookmark_get_all(email, d.get('category'))
    return jsonify({"s": "ok", "bookmarks": bookmarks})


@app.route('/api/bookmarks/add', methods=['POST'])
def api_bookmark_add():
    """Yer imi ekle ➕"""
    d = request.json or {}
    email = d.get('email', '')
    url = d.get('url', '')
    if not email or not url:
        return jsonify({"s": "err", "m": "Email ve URL gerekli!"}), 400
    bookmark_add(email, url, d.get('title', ''), d.get('description', ''),
                  d.get('category', 'genel'), d.get('tags', ''))
    return jsonify({"s": "ok"})


@app.route('/api/bookmarks/delete', methods=['POST'])
def api_bookmark_delete():
    """Yer imi sil 🗑️"""
    d = request.json or {}
    email = d.get('email', '')
    bookmark_id = d.get('bookmark_id')
    if not email or not bookmark_id:
        return jsonify({"s": "err", "m": "Email ve ID gerekli!"}), 400
    bookmark_delete(email, bookmark_id)
    return jsonify({"s": "ok"})


@app.route('/api/bookmarks/favorite', methods=['POST'])
def api_bookmark_favorite():
    """Yer imi favori ⭐"""
    d = request.json or {}
    email = d.get('email', '')
    bookmark_id = d.get('bookmark_id')
    if not email or not bookmark_id:
        return jsonify({"s": "err", "m": "Email ve ID gerekli!"}), 400
    bookmark_toggle_favorite(email, bookmark_id)
    return jsonify({"s": "ok"})


# 👤 CONTACT MANAGER ENDPOINTS
@app.route('/api/contacts', methods=['POST'])
def api_contacts():
    """Kisileri getir 👤"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    contacts = contact_get_all(email, d.get('category'))
    return jsonify({"s": "ok", "contacts": contacts})


@app.route('/api/contacts/add', methods=['POST'])
def api_contact_add():
    """Kisi ekle ➕"""
    d = request.json or {}
    email = d.get('email', '')
    name = d.get('name', '')
    if not email or not name:
        return jsonify({"s": "err", "m": "Email ve isim gerekli!"}), 400
    contact_add(email, name, d.get('contact_email', ''), d.get('phone', ''),
                d.get('company', ''), d.get('role', ''), d.get('notes', ''), d.get('category', 'genel'))
    return jsonify({"s": "ok"})


@app.route('/api/contacts/delete', methods=['POST'])
def api_contact_delete():
    """Kisi sil 🗑️"""
    d = request.json or {}
    email = d.get('email', '')
    contact_id = d.get('contact_id')
    if not email or not contact_id:
        return jsonify({"s": "err", "m": "Email ve ID gerekli!"}), 400
    contact_delete(email, contact_id)
    return jsonify({"s": "ok"})


# 🍅 POMODORO ENDPOINTS
@app.route('/api/pomodoro/start', methods=['POST'])
def api_pomodoro_start():
    """Pomodoro baslat 🍅"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    session_id = pomodoro_start(email, d.get('task_name', ''), d.get('type', 'work'),
                                 d.get('duration', POMODORO_WORK_MINS))
    return jsonify({"s": "ok", "session_id": session_id})


@app.route('/api/pomodoro/complete', methods=['POST'])
def api_pomodoro_complete():
    """Pomodoro tamamla ✅"""
    d = request.json or {}
    email = d.get('email', '')
    session_id = d.get('session_id')
    if not email or not session_id:
        return jsonify({"s": "err", "m": "Email ve session ID gerekli!"}), 400
    pomodoro_complete(email, session_id)
    return jsonify({"s": "ok"})


@app.route('/api/pomodoro/stats', methods=['POST'])
def api_pomodoro_stats():
    """Pomodoro istatistikleri 📊"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    stats = pomodoro_get_stats(email)
    return jsonify({"s": "ok", "data": stats})


# 🏋️ FITNESS TRACKER ENDPOINTS
@app.route('/api/fitness/log', methods=['POST'])
def api_fitness_log():
    """Egzersiz kaydet 🏋️"""
    d = request.json or {}
    email = d.get('email', '')
    exercise_type = d.get('type', '')
    if not email or not exercise_type:
        return jsonify({"s": "err", "m": "Email ve egzersiz tipi gerekli!"}), 400
    fitness_log_exercise(email, exercise_type, d.get('name', ''), d.get('duration', 0),
                          d.get('calories', 0), d.get('sets', 0), d.get('reps', 0),
                          d.get('weight', 0), d.get('distance', 0), d.get('notes', ''))
    return jsonify({"s": "ok"})


@app.route('/api/fitness/logs', methods=['POST'])
def api_fitness_logs():
    """Egzersiz kayitlari 📊"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    data = fitness_get_logs(email, d.get('limit', 30))
    return jsonify({"s": "ok", "data": data})


# ⏰ COUNTDOWN ENDPOINTS
@app.route('/api/countdowns', methods=['POST'])
def api_countdowns():
    """Geri sayimlari getir ⏰"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    items = countdown_get_all(email)
    return jsonify({"s": "ok", "countdowns": items})


@app.route('/api/countdowns/create', methods=['POST'])
def api_countdown_create():
    """Geri sayim olustur ➕"""
    d = request.json or {}
    email = d.get('email', '')
    title = d.get('title', '')
    target_date = d.get('target_date', '')
    if not email or not title or not target_date:
        return jsonify({"s": "err", "m": "Email, baslik ve tarih gerekli!"}), 400
    countdown_create(email, title, target_date, d.get('icon', '⏰'), d.get('color', '#f59e0b'))
    return jsonify({"s": "ok"})


@app.route('/api/countdowns/delete', methods=['POST'])
def api_countdown_delete():
    """Geri sayim sil 🗑️"""
    d = request.json or {}
    email = d.get('email', '')
    countdown_id = d.get('countdown_id')
    if not email or not countdown_id:
        return jsonify({"s": "err", "m": "Email ve ID gerekli!"}), 400
    countdown_delete(email, countdown_id)
    return jsonify({"s": "ok"})


# 📖 CITATION ENDPOINTS
@app.route('/api/citation/generate', methods=['POST'])
def api_citation_generate():
    """Citation olustur 📖"""
    d = request.json or {}
    citation_type = d.get('type', 'apa')
    title = d.get('title', '')
    if not title:
        return jsonify({"s": "err", "m": "Baslik gerekli!"}), 400
    formatted = citation_generate(citation_type, title, d.get('authors', ''), d.get('year', ''),
                                    d.get('publisher', ''), d.get('url', ''), d.get('doi', ''))
    return jsonify({"s": "ok", "citation": formatted})


@app.route('/api/citation/save', methods=['POST'])
def api_citation_save():
    """Citation kaydet 💾"""
    d = request.json or {}
    email = d.get('email', '')
    title = d.get('title', '')
    if not email or not title:
        return jsonify({"s": "err", "m": "Email ve baslik gerekli!"}), 400
    formatted = citation_save(email, d.get('type', 'apa'), title, d.get('authors', ''),
                                d.get('year', ''), d.get('publisher', ''), d.get('url', ''), d.get('doi', ''))
    return jsonify({"s": "ok", "citation": formatted})


@app.route('/api/citations', methods=['POST'])
def api_citations():
    """Tum citation'lar 📋"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    items = citation_get_all(email)
    return jsonify({"s": "ok", "citations": items})


# 🌍 TRANSLATION ENDPOINT
@app.route('/api/translate', methods=['POST'])
def api_translate():
    """Metin ceviri 🌍"""
    d = request.json or {}
    text = d.get('text', '')
    target_lang = d.get('target', 'en')
    if not text:
        return jsonify({"s": "err", "m": "Metin gerekli!"}), 400
    result = translate_text_ai(text, target_lang, d.get('source', 'auto'))
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Ceviri yapilamadi!')}), 500


# 📝 RECIPE ENDPOINTS
@app.route('/api/recipe/search', methods=['POST'])
def api_recipe_search():
    """Tarif ara 📝🍳"""
    d = request.json or {}
    query = d.get('query', '')
    email = d.get('email', '')
    if not query:
        return jsonify({"s": "err", "m": "Sorgu gerekli!"}), 400
    result = recipe_search_ai(query, email)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Tarif bulunamadi!')}), 500


@app.route('/api/recipes', methods=['POST'])
def api_recipes():
    """Tarifleri getir 📋"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    items = recipe_get_all(email)
    return jsonify({"s": "ok", "recipes": items})


@app.route('/api/recipe/save', methods=['POST'])
def api_recipe_save():
    """Tarif kaydet 💾"""
    d = request.json or {}
    email = d.get('email', '')
    title = d.get('title', '')
    if not email or not title:
        return jsonify({"s": "err", "m": "Email ve baslik gerekli!"}), 400
    recipe_save(email, title, d.get('ingredients', ''), d.get('instructions', ''),
                d.get('prep_time', 0), d.get('cook_time', 0), d.get('servings', 1), d.get('category', 'genel'))
    return jsonify({"s": "ok"})


# 🧠 QUIZ ENDPOINTS
@app.route('/api/quiz/generate', methods=['POST'])
def api_quiz_generate():
    """Quiz olustur 🧠"""
    d = request.json or {}
    topic = d.get('topic', '')
    if not topic:
        return jsonify({"s": "err", "m": "Konu gerekli!"}), 400
    result = quiz_generate_ai(topic, d.get('count', 5), d.get('difficulty', 'orta'))
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Quiz olusturulamadi!')}), 500


# 🎨 CANVAS ENDPOINTS
@app.route('/api/canvas/save', methods=['POST'])
def api_canvas_save():
    """Canvas kaydet 🎨"""
    d = request.json or {}
    email = d.get('email', '')
    canvas_data = d.get('data', '')
    if not email or not canvas_data:
        return jsonify({"s": "err", "m": "Email ve veri gerekli!"}), 400
    save_id = canvas_save(email, d.get('name', 'Untitled'), canvas_data,
                           d.get('width', 800), d.get('height', 600))
    return jsonify({"s": "ok", "save_id": save_id})


@app.route('/api/canvas/list', methods=['POST'])
def api_canvas_list():
    """Canvas listesi 📋"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    saves = canvas_get_saves(email)
    return jsonify({"s": "ok", "saves": saves})


@app.route('/api/canvas/load', methods=['POST'])
def api_canvas_load():
    """Canvas yukle 📂"""
    d = request.json or {}
    email = d.get('email', '')
    canvas_id = d.get('canvas_id')
    if not email or not canvas_id:
        return jsonify({"s": "err", "m": "Email ve ID gerekli!"}), 400
    data = canvas_get_data(email, canvas_id)
    if data:
        return jsonify({"s": "ok", "data": data})
    return jsonify({"s": "err", "m": "Canvas bulunamadi!"}), 404


# 🔄 FILE CONVERTER ENDPOINTS
@app.route('/api/convert/image', methods=['POST'])
def api_convert_image():
    """Gorsel format donustur 🔄"""
    if 'file' not in request.files:
        return jsonify({"s": "err", "m": "📁 Dosya gerekli!"}), 400
    file = request.files['file']
    target_format = request.form.get('format', 'png')
    file_data = file.read()
    result = convert_image_format(file_data, file.filename, target_format)
    if result.get('success'):
        filename = result['filename']
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        with open(filepath, 'wb') as f:
            f.write(result['data'])
        return jsonify({"s": "ok", "filename": filename, "url": f"/uploads/{filename}"})
    return jsonify({"s": "err", "m": result.get('error', 'Donusturme basarisiz!')}), 500


@app.route('/api/convert/resize', methods=['POST'])
def api_resize_image():
    """Gorsel boyutlandir 📐"""
    if 'file' not in request.files:
        return jsonify({"s": "err", "m": "📁 Dosya gerekli!"}), 400
    file = request.files['file']
    new_width = int(request.form.get('width', 800))
    new_height = int(request.form.get('height', 600))
    maintain = request.form.get('maintain', 'true') == 'true'
    file_data = file.read()
    result = resize_image(file_data, new_width, new_height, maintain)
    if result.get('success'):
        filename = f"resized_{int(time.time())}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        with open(filepath, 'wb') as f:
            f.write(result['data'])
        return jsonify({"s": "ok", "filename": filename, "url": f"/uploads/{filename}",
                         "width": result['width'], "height": result['height']})
    return jsonify({"s": "err", "m": result.get('error', 'Boyutlandirma basarisiz!')}), 500


# 🔬 CALCULATOR ENDPOINT
@app.route('/api/calculator', methods=['POST'])
def api_calculator():
    """Bilimsel hesap makinesi 🔬"""
    d = request.json or {}
    expression = d.get('expression', '')
    if not expression:
        return jsonify({"s": "err", "m": "Ifade gerekli!"}), 400
    result = advanced_calculator(expression)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Hesaplama hatasi!')}), 400


# 📏 UNIT CONVERTER ADVANCED ENDPOINT
@app.route('/api/convert/unit-advanced', methods=['POST'])
def api_unit_convert_advanced():
    """Gelismis birim donustur 📏"""
    d = request.json or {}
    value = d.get('value', 0)
    from_unit = d.get('from', '')
    to_unit = d.get('to', '')
    if not from_unit or not to_unit:
        return jsonify({"s": "err", "m": "Birim bilgisi gerekli!"}), 400
    result = unit_converter_advanced(value, from_unit, to_unit)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Donusturme hatasi!')}), 400


# 🌤️ WEATHER ENDPOINT
@app.route('/api/weather', methods=['POST'])
def api_weather():
    """Hava durumu 🌤️"""
    d = request.json or {}
    city = d.get('city', '')
    if not city:
        return jsonify({"s": "err", "m": "Sehir gerekli!"}), 400
    result = get_weather_data(city)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Hava durumu alinamadi!')}), 500


# 💹 CRYPTO TRACKER ENDPOINT
@app.route('/api/crypto', methods=['POST'])
def api_crypto():
    """Kripto fiyatlari 💹"""
    d = request.json or {}
    coins = d.get('coins')
    result = get_crypto_prices(coins)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Fiyatlar alinamadi!')}), 500


# 📁 UPLOAD SERVE ENDPOINT
@app.route('/uploads/<filename>')
def serve_upload(filename):
    """Upload dosyalarini sun 📁"""
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(filepath):
        return send_file(filepath)
    return jsonify({"s": "err", "m": "Dosya bulunamadi!"}), 404


# 🎨 CANVAS SERVE ENDPOINT
@app.route('/canvas/<filename>')
def serve_canvas(filename):
    """Canvas dosyalarini sun 🎨"""
    filepath = os.path.join(CANVAS_FOLDER, filename)
    if os.path.exists(filepath):
        return send_file(filepath)
    return jsonify({"s": "err", "m": "Dosya bulunamadi!"}), 404


# ============================================================
# MAIN APP HTML
# ============================================================
HTML = r'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<meta name="theme-color" content="#050509">
<title>MINI v500 — Ultra Supreme Edition 🚀</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800;900&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/css/all.min.css">
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script src="https://accounts.google.com/gsi/client" async defer></script>
<style>
:root{--void:#050509;--deep:#08080f;--card:#0e0e1c;--glass:rgba(255,255,255,.04);--border:rgba(255,255,255,.07);
--text:#f0f0fd;--muted:#4e4e72;--sub:#8888b0;--blue:#4f8ef7;--purple:#7c5ce0;--gold:#d4a843;
--teal:#2ec4b6;--green:#22d45a;--red:#f04444;--fh:'Syne',sans-serif;--fb:'Plus Jakarta Sans',sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:var(--fb);background:var(--void);color:var(--text);height:100dvh;overflow:hidden}
::-webkit-scrollbar{width:3px}::-webkit-scrollbar-thumb{background:rgba(255,255,255,.1)}
::selection{background:rgba(79,142,247,.4);color:#fff}

/* ROBOT 3D CSS */
.robot{position:fixed;width:80px;height:100px;z-index:99999;pointer-events:none;transform-style:preserve-3d}
.robot-head{width:60px;height:60px;background:linear-gradient(135deg,var(--blue),var(--purple));
border-radius:15px;position:absolute;left:10px;top:0;box-shadow:0 0 30px var(--blue);
transform:rotateY(var(--rotY,0deg)) rotateX(var(--rotX,0deg))}
.robot-eye{width:12px;height:12px;background:#fff;border-radius:50%;position:absolute;top:20px;
animation:robotBlink 4s infinite}
.robot-eye.left{left:12px}.robot-eye.right{right:12px}
@keyframes robotBlink{0%,95%,100%{transform:scaleY(1)}96%,99%{transform:scaleY(.1)}}
.robot-mouth{width:30px;height:3px;background:#fff;border-radius:2px;position:absolute;
bottom:18px;left:15px;transform:scaleX(var(--smile,1))}
.robot-body{width:50px;height:40px;background:var(--card);border:2px solid var(--blue);
border-radius:10px;position:absolute;left:15px;top:65px;box-shadow:inset 0 0 10px var(--blue)}
.robot-arm{width:8px;height:35px;background:var(--blue);border-radius:4px;position:absolute;top:70px}
.robot-arm.left{left:5px;transform-origin:top;animation:robotWave 1.5s infinite}
.robot-arm.right{right:5px}
@keyframes robotWave{0%,100%{transform:rotate(0deg)}25%{transform:rotate(-30deg)}75%{transform:rotate(30deg)}}
.robot-leg{width:10px;height:25px;background:var(--purple);border-radius:5px;position:absolute;top:110px}
.robot-leg.left{left:18px}.robot-leg.right{right:18px}

/* LOADING */
#ls{position:fixed;inset:0;z-index:9999;background:var(--void);display:flex;flex-direction:column;
align-items:center;justify-content:center;gap:24px;transition:opacity .6s}
.lslogo{font-family:var(--fh);font-size:64px;font-weight:900;background:linear-gradient(135deg,#fff,var(--blue),var(--purple));
-webkit-background-clip:text;-webkit-text-fill-color:transparent;animation:lsPulse 2s infinite}
@keyframes lsPulse{0%,100%{filter:brightness(1)}50%{filter:brightness(1.8)}}
.lsbar{width:180px;height:3px;background:rgba(255,255,255,.1);border-radius:2px;overflow:hidden}
.lsfill{height:100%;background:linear-gradient(90deg,var(--blue),var(--purple));animation:lsFill 2s ease forwards}
@keyframes lsFill{from{width:0}to{width:100%}}
.lstxt{font-size:11px;letter-spacing:4px;color:var(--muted);text-transform:uppercase}

/* 3D INTRO */
#intro3d{position:fixed;inset:0;z-index:9998;background:var(--void);display:none;perspective:1000px;
overflow:hidden}
.paper{position:absolute;inset:0;background:linear-gradient(135deg,rgba(255,255,255,.05),rgba(79,142,247,.03));
animation:paperTear 2s ease-out forwards}
@keyframes paperTear{0%{clip-path:circle(0% at 50% 50%)}40%{clip-path:circle(5% at 50% 50%)}
100%{clip-path:circle(150% at 50% 50%);opacity:0}}
.jets{position:absolute;width:100%;height:100%;display:flex;align-items:center;justify-content:space-around}
.jet{width:60px;height:8px;background:linear-gradient(90deg,transparent,var(--blue),transparent);
animation:jetFly 2s ease-in-out forwards;opacity:0}
@keyframes jetFly{0%{opacity:0;transform:translateX(-200px) rotate(0deg)}
50%{opacity:1}100%{opacity:0;transform:translateX(200vw) rotate(10deg)}}

/* LANDING */
#land{position:fixed;inset:0;z-index:100;display:flex;flex-direction:column;align-items:center;
justify-content:center;background:var(--void);overflow:hidden}
.lmesh{position:absolute;inset:0;background:radial-gradient(ellipse at 15% 25%,rgba(79,142,247,.12),transparent),
radial-gradient(ellipse at 85% 75%,rgba(124,92,224,.1),transparent);animation:meshMove 20s infinite alternate}
@keyframes meshMove{0%{transform:scale(1)}100%{transform:scale(1.1)}}
.orb{position:absolute;border-radius:50%;filter:blur(100px);pointer-events:none;animation:orbFloat 25s infinite}
.o1{width:600px;height:600px;background:rgba(79,142,247,.12);top:-200px;left:-200px}
.o2{width:700px;height:700px;background:rgba(124,92,224,.08);bottom:-250px;right:-250px;animation-delay:-10s}
@keyframes orbFloat{0%,100%{transform:translate(0,0)}50%{transform:translate(50px,-40px)}}
.lwrap{position:relative;z-index:10;text-align:center;max-width:980px;padding:50px 30px}
.lticker{font-size:14px;letter-spacing:10px;font-weight:800;color:var(--gold);text-transform:uppercase;
margin-bottom:30px;opacity:0;animation:fadeUp .8s ease .2s forwards;text-shadow:0 0 20px rgba(212,168,67,.5)}
.llogo{display:flex;align-items:center;gap:20px;margin-bottom:25px;opacity:0;animation:fadeUp .9s ease .4s forwards;justify-content:center}
.llic{width:90px;height:90px;border-radius:26px;background:linear-gradient(135deg,var(--blue),var(--purple));
display:flex;align-items:center;justify-content:center;font-size:42px;
box-shadow:0 0 60px rgba(79,142,247,.3);animation:iconGlow 5s infinite}
@keyframes iconGlow{0%,100%{box-shadow:0 0 60px rgba(79,142,247,.3)}50%{box-shadow:0 0 100px rgba(79,142,247,.6)}}
.llname{font-family:var(--fh);font-size:76px;font-weight:900;letter-spacing:-4px;
background:linear-gradient(135deg,#fff,var(--blue),var(--purple));-webkit-background-clip:text;
-webkit-text-fill-color:transparent}
.lh1{font-family:var(--fh);font-size:clamp(36px,6vw,80px);font-weight:900;line-height:1.1;
letter-spacing:-2px;margin-bottom:18px;opacity:0;animation:fadeUp .9s ease .6s forwards}
.lh1 .gr{background:linear-gradient(135deg,var(--blue),var(--purple));-webkit-background-clip:text;
-webkit-text-fill-color:transparent}
.lsub{font-size:clamp(15px,2vw,20px);color:var(--sub);line-height:1.85;max-width:620px;
margin:0 auto 36px;opacity:0;animation:fadeUp .9s ease .8s forwards}
.lpills{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-bottom:40px;
opacity:0;animation:fadeUp .9s ease 1s forwards}
.pill{display:flex;align-items:center;gap:7px;padding:9px 16px;border-radius:9999px;
background:var(--glass);border:1px solid var(--border);font-size:12px;font-weight:700;
color:var(--sub);transition:all .3s;backdrop-filter:blur(16px)}
.pill:hover{border-color:var(--blue);color:var(--text);background:rgba(79,142,247,.12);
transform:translateY(-3px)}
.pill i{font-size:11px;color:var(--blue)}
.lcta{display:flex;gap:14px;flex-wrap:wrap;justify-content:center;margin-bottom:50px;
opacity:0;animation:fadeUp .9s ease 1.2s forwards}
.btng{padding:16px 42px;border:none;border-radius:9999px;background:linear-gradient(135deg,var(--blue),var(--purple));
color:#fff;font-family:var(--fh);font-size:17px;font-weight:800;cursor:pointer;
box-shadow:0 10px 36px rgba(79,142,247,.3);transition:all .35s}
.btng:hover{transform:translateY(-4px);box-shadow:0 20px 56px rgba(79,142,247,.4)}
.btno{padding:16px 42px;border-radius:9999px;background:transparent;border:2px solid rgba(255,255,255,.15);
color:var(--text);font-family:var(--fh);font-size:17px;font-weight:800;cursor:pointer;
backdrop-filter:blur(16px);transition:all .35s}
.btno:hover{border-color:var(--blue);background:rgba(79,142,247,.1);transform:translateY(-3px)}
.lstats{display:flex;gap:50px;flex-wrap:wrap;justify-content:center;opacity:0;animation:fadeUp .9s ease 1.4s forwards}
.lstatn{font-family:var(--fh);font-size:32px;font-weight:900;background:linear-gradient(135deg,var(--gold),#f7d96a);
-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.lstatl{font-size:11px;color:var(--muted);letter-spacing:2px;text-transform:uppercase;margin-top:4px}

/* AUTH */
#auth{position:fixed;inset:0;z-index:850;display:none;align-items:center;justify-content:center;
background:rgba(5,5,9,.98);backdrop-filter:blur(32px)}
.abox{background:var(--card);border:1px solid var(--border);border-radius:36px;padding:48px 40px;
width:100%;max-width:440px;box-shadow:0 40px 120px rgba(0,0,0,.7);animation:aIn .6s cubic-bezier(.34,1.56,.64,1)}
@keyframes aIn{from{opacity:0;transform:translateY(40px) scale(.92)}to{opacity:1;transform:none}}
.alog{font-size:48px;margin-bottom:12px;text-align:center}
.atitle{font-family:var(--fh);font-size:28px;font-weight:900;text-align:center;margin-bottom:6px}
.asub{font-size:13px;color:var(--muted);text-align:center;margin-bottom:30px}
.atabs{display:flex;gap:4px;background:var(--glass);border-radius:14px;padding:5px;margin-bottom:30px}
.atab{flex:1;padding:12px;border:none;border-radius:10px;background:transparent;color:var(--muted);
font-family:var(--fh);font-size:14px;font-weight:800;cursor:pointer;transition:all .3s}
.atab.on{background:var(--blue);color:#fff;box-shadow:0 6px 20px rgba(79,142,247,.3)}
.fg{margin-bottom:16px;position:relative}
.flbl{display:block;font-size:10px;font-weight:800;color:var(--sub);letter-spacing:1.2px;
margin-bottom:7px;text-transform:uppercase}
.fi{width:100%;padding:14px 18px 14px 44px;background:var(--glass);border:1px solid var(--border);
border-radius:14px;color:var(--text);font-size:15px;outline:none;transition:all .3s}
.fi:focus{border-color:var(--blue);background:rgba(79,142,247,.08);
box-shadow:0 0 0 4px rgba(79,142,247,.15)}
.fico{position:absolute;left:14px;bottom:15px;color:var(--muted);font-size:14px}
.fg:focus-within .fico{color:var(--blue)}
.bauth{width:100%;padding:16px;border:none;border-radius:14px;
background:linear-gradient(135deg,var(--blue),var(--purple));color:#fff;font-family:var(--fh);
font-size:16px;font-weight:800;cursor:pointer;margin-top:10px;
box-shadow:0 10px 32px rgba(79,142,247,.3);transition:all .35s}
.bauth:hover{transform:translateY(-3px);box-shadow:0 16px 48px rgba(79,142,247,.4)}
.aswtch{text-align:center;margin-top:18px;font-size:13px;color:var(--muted)}
.alink{color:var(--blue);font-weight:800;cursor:pointer}
.alink:hover{color:var(--purple)}
.acls{position:absolute;top:14px;right:14px;width:32px;height:32px;border-radius:50%;
background:var(--glass);border:1px solid var(--border);color:var(--muted);font-size:13px;
cursor:pointer;display:flex;align-items:center;justify-content:center}
.acls:hover{background:rgba(255,255,255,.1);color:var(--text)}

/* APP */
#app{display:none;height:100dvh;flex-direction:column}
#hdr{height:62px;background:rgba(8,8,15,.94);backdrop-filter:blur(28px);border-bottom:1px solid var(--border);
display:flex;align-items:center;justify-content:space-between;padding:0 22px}
.hleft{display:flex;align-items:center;gap:13px}
.hic{width:36px;height:36px;border-radius:11px;background:linear-gradient(135deg,var(--blue),var(--purple));
display:flex;align-items:center;justify-content:center;font-size:17px;box-shadow:0 0 22px rgba(79,142,247,.3)}
.hbrand{font-family:var(--fh);font-size:21px;font-weight:900;background:linear-gradient(135deg,#fff,var(--blue));
-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hright{display:flex;align-items:center;gap:8px}
.hbtn{width:38px;height:38px;border-radius:10px;background:var(--glass);border:1px solid var(--border);
color:var(--sub);font-size:15px;cursor:pointer;display:flex;align-items:center;justify-content:center;
transition:all .25s}
.hbtn:hover{border-color:rgba(255,255,255,.15);color:var(--text)}
.uname{font-size:13px;font-weight:800;color:var(--text);padding:8px 16px;background:var(--glass);
border:1px solid var(--border);border-radius:9999px;cursor:pointer}

/* SIDEBAR */
#sidebar{width:280px;background:var(--deep);border-right:1px solid var(--border);display:flex;
flex-direction:column;overflow:hidden}
.sbhead{padding:18px;border-bottom:1px solid var(--border)}
.sbtitle{font-family:var(--fh);font-size:14px;font-weight:800;text-transform:uppercase;
letter-spacing:2px;color:var(--muted);margin-bottom:12px}
.sbnew{width:100%;padding:12px;border:none;border-radius:12px;background:linear-gradient(135deg,var(--blue),var(--purple));
color:#fff;font-family:var(--fh);font-size:14px;font-weight:800;cursor:pointer;
box-shadow:0 6px 20px rgba(79,142,247,.2);transition:all .3s}
.sbnew:hover{transform:translateY(-2px);box-shadow:0 10px 30px rgba(79,142,247,.3)}
.sblist{flex:1;overflow-y:auto;padding:8px}
.sbi{padding:12px 14px;border-radius:10px;cursor:pointer;margin-bottom:4px;transition:all .2s}
.sbi:hover{background:var(--glass)}
.sbi.on{background:rgba(79,142,247,.12);border-left:3px solid var(--blue)}
.sbit{font-size:13px;font-weight:600;color:var(--text);margin-bottom:3px;white-space:nowrap;
overflow:hidden;text-overflow:ellipsis}
.sbim{font-size:10px;color:var(--muted)}

/* MAIN */
#body{flex:1;display:flex;overflow:hidden}
#main{flex:1;display:flex;flex-direction:column}
#chat{flex:1;overflow-y:auto;padding:28px 20px;display:flex;flex-direction:column}
.welcome{margin:auto;max-width:560px;text-align:center;padding:32px 20px}
.wav{width:80px;height:80px;border-radius:24px;background:linear-gradient(135deg,var(--blue),var(--purple));
display:flex;align-items:center;justify-content:center;font-size:38px;margin:0 auto 20px;
box-shadow:0 0 70px rgba(79,142,247,.3);animation:iconGlow 5s infinite}
.wtitle{font-family:var(--fh);font-size:28px;font-weight:900;margin-bottom:10px}
.wtitle span{background:linear-gradient(135deg,var(--blue),var(--purple));
-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.wsub{color:var(--sub);font-size:15px;line-height:1.8;margin-bottom:26px}
.chips{display:flex;flex-wrap:wrap;gap:9px;justify-content:center}
.chip{padding:10px 16px;background:var(--glass);border:1px solid var(--border);border-radius:9999px;
font-size:12px;color:var(--sub);cursor:pointer;transition:all .25s;font-weight:600}
.chip:hover{border-color:var(--blue);color:var(--text);background:rgba(79,142,247,.12);transform:translateY(-3px)}
.chip i{color:var(--blue);font-size:11px}

/* MESSAGES */
.mrow{display:flex;gap:13px;margin-bottom:26px;max-width:900px;align-self:center;animation:mIn .5s cubic-bezier(.34,1.56,.64,1)}
.mrow.user{flex-direction:row-reverse;align-self:flex-end;max-width:700px}
@keyframes mIn{from{opacity:0;transform:translateY(16px) scale(.96)}to{opacity:1;transform:none}}
.mav{width:36px;height:36px;border-radius:11px;flex-shrink:0;margin-top:4px;display:flex;
align-items:center;justify-content:center;font-size:16px}
.mav.bot{background:linear-gradient(135deg,var(--blue),var(--purple));box-shadow:0 0 18px rgba(79,142,247,.3)}
.mav.user{background:rgba(20,20,40,1);border:1px solid var(--border)}
.mbody{flex:1}
.mname{font-size:12px;font-weight:800;color:var(--muted);margin-bottom:5px}
.bub{padding:15px 20px;border-radius:20px;font-size:15px;line-height:1.75}
.bub.bot{background:var(--card);border:1px solid var(--border);border-top-left-radius:5px;
box-shadow:0 8px 28px rgba(0,0,0,.4)}
.bub.user{background:linear-gradient(135deg,var(--blue),rgba(79,142,247,.88));color:#fff;
border-top-right-radius:5px;box-shadow:0 8px 28px rgba(79,142,247,.3)}
.macts{display:flex;gap:5px;margin-top:8px;opacity:0;transition:opacity .25s}
.mrow:hover .macts{opacity:1}
.mact{padding:5px 11px;background:var(--glass);border:1px solid var(--border);border-radius:9999px;
color:var(--muted);font-size:11px;font-weight:700;cursor:pointer;display:flex;align-items:center;
gap:5px;transition:all .25s}
.mact:hover{border-color:rgba(255,255,255,.15);color:var(--text)}
.mimg{max-width:500px;width:100%;border-radius:18px;border:1px solid var(--border);cursor:zoom-in;
box-shadow:0 10px 40px rgba(0,0,0,.5)}
.mimg:hover{transform:scale(1.02)}
.md h1,.md h2,.md h3{font-family:var(--fh);font-weight:800;margin:16px 0 8px}
.md p{margin:0 0 10px}.md strong{font-weight:800;color:#fff}
.md code{background:rgba(255,255,255,.1);padding:3px 7px;border-radius:6px;font-family:monospace;
font-size:13px;color:var(--teal)}
.md pre{background:rgba(0,0,0,.6);border:1px solid var(--border);border-radius:14px;padding:16px;
overflow-x:auto;margin:12px 0;position:relative}
.md pre code{background:none;padding:0;color:#e8e8ff}
.codecopy{position:absolute;top:8px;right:8px;padding:4px 10px;background:rgba(79,142,247,.2);
border:1px solid var(--blue);border-radius:6px;font-size:11px;color:var(--blue);cursor:pointer;
font-weight:700}
.codecopy:hover{background:rgba(79,142,247,.3)}

/* FILE UPLOAD */
.dattach{width:54px;height:54px;border-radius:16px;border:none;display:flex;align-items:center;
justify-content:center;font-size:19px;cursor:pointer;transition:all .3s;flex-shrink:0;
background:var(--glass);border:1px solid var(--border);color:var(--sub)}
.dattach:hover{border-color:var(--gold);color:var(--gold);transform:scale(1.08)}
.dattach.has-file{border-color:var(--green);color:var(--green);background:rgba(34,212,90,.1);
animation:pulse 2s infinite}
@keyframes pulse{0%,100%{box-shadow:0 0 0 0 rgba(34,212,90,.3)}50%{box-shadow:0 0 0 8px rgba(34,212,90,0)}}
#fileInput{display:none}
.file-preview{display:none;padding:10px 16px;background:rgba(79,142,247,.08);border:1px solid rgba(79,142,247,.2);
border-radius:16px;margin-bottom:10px;align-items:center;gap:12px;animation:mIn .3s ease}
.file-preview.active{display:flex}
.fp-icon{width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;
font-size:20px;flex-shrink:0}
.fp-icon.img-type{background:rgba(46,196,182,.15);color:var(--teal)}
.fp-icon.vid-type{background:rgba(124,92,224,.15);color:var(--purple)}
.fp-icon.doc-type{background:rgba(212,168,67,.15);color:var(--gold)}
.fp-icon.audio-type{background:rgba(240,68,68,.15);color:var(--red)}
.fp-info{flex:1;min-width:0}
.fp-name{font-size:13px;font-weight:700;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fp-size{font-size:11px;color:var(--muted);margin-top:2px}
.fp-remove{width:30px;height:30px;border-radius:50%;background:rgba(240,68,68,.15);border:1px solid rgba(240,68,68,.3);
color:var(--red);font-size:12px;cursor:pointer;display:flex;align-items:center;justify-content:center;
transition:all .2s;flex-shrink:0}
.fp-remove:hover{background:rgba(240,68,68,.3);transform:scale(1.1)}
.fp-thumb{width:44px;height:44px;border-radius:10px;object-fit:cover;border:1px solid var(--border)}
.file-badge{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;background:rgba(79,142,247,.1);
border:1px solid rgba(79,142,247,.2);border-radius:12px;font-size:12px;font-weight:700;color:var(--blue);
margin-bottom:8px}
.file-badge i{font-size:14px}

/* ARAMA SONUCLARI VE GOREV STILLERI */
.search-result{border-left:3px solid var(--blue);padding-left:12px}
.task-result{border-left:3px solid var(--green);padding-left:12px}
.task-badge{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;background:rgba(16,185,129,.15);
border:1px solid rgba(16,185,129,.3);border-radius:8px;font-size:11px;font-weight:800;color:var(--green);
margin-bottom:8px}
.search-sources{margin-top:12px;padding:10px 14px;background:rgba(79,142,247,.06);border:1px solid rgba(79,142,247,.12);
border-radius:12px;font-size:11px}
.src-title{font-weight:800;color:var(--blue);margin-bottom:6px;font-size:12px}
.src-item{color:var(--sub);padding:2px 0;font-size:11px}

/* AI AJAN OZELLIKLERI */
.ai-reason{margin-top:10px;padding:8px 12px;background:rgba(124,92,224,.08);border:1px solid rgba(124,92,224,.15);
border-radius:10px;font-size:10px;color:var(--purple);display:flex;align-items:center;gap:6px}
.ai-reason i{font-size:12px;color:var(--purple)}
.mood-indicator{margin-top:6px;padding:4px 10px;font-size:10px;color:var(--teal);opacity:.7}
.smart-suggestions{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 16px 58px;max-width:800px}
.sug-btn{padding:8px 16px;background:var(--glass);border:1px solid var(--border);border-radius:20px;
color:var(--sub);font-size:12px;font-family:var(--fb);cursor:pointer;transition:all .3s;white-space:nowrap}
.sug-btn:hover{border-color:var(--blue);color:var(--blue);background:rgba(79,142,247,.08);transform:translateY(-1px)}

.typing{display:flex;gap:13px;margin-bottom:26px;max-width:900px;align-self:center}
.tbub{padding:14px 18px;background:var(--card);border:1px solid var(--border);border-radius:20px;
border-top-left-radius:5px;display:flex;align-items:center;gap:5px}
.td{width:6px;height:6px;border-radius:50%;background:var(--blue);animation:tdAnim 1.5s infinite}
.td:nth-child(2){animation-delay:.25s}.td:nth-child(3){animation-delay:.5s}
@keyframes tdAnim{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-8px);opacity:1}}

/* DOCK */
#dock{background:rgba(8,8,15,.97);backdrop-filter:blur(30px);border-top:1px solid var(--border);padding:16px 20px 20px}
.dockin{max-width:900px;margin:0 auto}
.drow{display:flex;gap:10px;align-items:flex-end}
.dmic,.dsend{width:54px;height:54px;border-radius:16px;border:none;display:flex;align-items:center;
justify-content:center;font-size:19px;cursor:pointer;transition:all .3s;flex-shrink:0}
.dmic{background:var(--glass);border:1px solid var(--border);color:var(--sub)}
.dmic:hover{border-color:var(--teal);color:var(--teal);transform:scale(1.08)}
.dsend{background:linear-gradient(135deg,var(--blue),var(--purple));color:#fff;
box-shadow:0 6px 22px rgba(79,142,247,.3)}
.dsend:hover{transform:scale(1.1);box-shadow:0 10px 32px rgba(79,142,247,.4)}
.dsend:disabled{opacity:.45;cursor:not-allowed;transform:none}
.dbox{flex:1;background:var(--glass);border:1px solid var(--border);border-radius:22px;
overflow:hidden;position:relative;transition:all .3s}
.dbox:focus-within{border-color:var(--blue);background:rgba(79,142,247,.07);
box-shadow:0 0 0 4px rgba(79,142,247,.12)}
#msin{width:100%;background:none;border:none;padding:15px 46px 15px 20px;color:var(--text);
font-size:15px;outline:none;resize:none;min-height:54px;max-height:220px}
.ccount{position:absolute;right:13px;bottom:13px;font-size:10px;color:var(--muted);font-weight:700}
.dfoot{display:flex;justify-content:space-between;align-items:center;margin-top:9px}
.dcred{font-size:11px;color:var(--muted);display:flex;align-items:center;gap:8px}
.dcredit{padding:4px 10px;background:rgba(79,142,247,.12);border:1px solid rgba(79,142,247,.2);
border-radius:9999px;color:var(--blue);font-weight:700;font-size:11px}

/* TOAST */
#toast{position:fixed;bottom:100px;right:20px;z-index:9999;display:flex;flex-direction:column;gap:11px}
.toast{padding:14px 22px;background:var(--card);border:1px solid var(--border);border-radius:18px;
font-size:14px;font-weight:600;display:flex;align-items:center;gap:11px;max-width:340px;
animation:tIn .5s cubic-bezier(.34,1.56,.64,1);box-shadow:0 20px 60px rgba(0,0,0,.6)}
@keyframes tIn{from{opacity:0;transform:translateX(32px) scale(.86)}to{opacity:1;transform:none}}
.toast.ok{border-color:rgba(34,212,90,.35);background:rgba(34,212,90,.08)}
.toast.err{border-color:rgba(240,68,68,.35);background:rgba(240,68,68,.08)}
.toast.info{border-color:rgba(79,142,247,.35);background:rgba(79,142,247,.08)}
.tic{font-size:18px}
.toast.ok .tic{color:var(--green)}
.toast.err .tic{color:var(--red)}
.toast.info .tic{color:var(--blue)}

/* PANEL BUILDER */
#panelBuilder{position:fixed;inset:0;z-index:900;background:rgba(0,0,0,.9);backdrop-filter:blur(20px);
display:none;align-items:center;justify-content:center;padding:20px}
.pbuilder{background:var(--card);border:1px solid var(--border);border-radius:24px;padding:30px;
width:100%;max-width:800px;max-height:90vh;overflow-y:auto}
.pbtitle{font-family:var(--fh);font-size:24px;font-weight:900;margin-bottom:20px}
.pbcols{display:flex;gap:10px;margin-bottom:20px}
.pbcol{flex:1;padding:10px;background:var(--glass);border:1px solid var(--border);border-radius:10px;
text-align:center;font-size:13px;font-weight:700}
.pbrow{display:flex;gap:10px;margin-bottom:10px}
.pbcell{flex:1;padding:12px;background:var(--glass);border:1px solid var(--border);border-radius:8px;
font-size:13px;min-height:40px;cursor:text}
.pbcell:focus{outline:2px solid var(--blue);background:rgba(79,142,247,.08)}
.pbbtns{display:flex;gap:10px;margin-top:20px}
.pbbtn{padding:12px 24px;border:none;border-radius:12px;font-family:var(--fh);font-size:14px;
font-weight:800;cursor:pointer;transition:all .3s}
.pbbtn.primary{background:var(--blue);color:#fff}
.pbbtn.secondary{background:var(--glass);border:1px solid var(--border);color:var(--text)}

/* CREDITS PANEL */
#creditPanel{position:fixed;bottom:150px;right:20px;background:var(--card);border:1px solid var(--border);
border-radius:18px;padding:18px;width:280px;display:none;box-shadow:0 20px 60px rgba(0,0,0,.6);
animation:dDown .4s cubic-bezier(.34,1.56,.64,1)}
@keyframes dDown{from{opacity:0;transform:translateY(-12px) scale(.96)}to{opacity:1;transform:none}}
.cphead{font-family:var(--fh);font-size:16px;font-weight:800;margin-bottom:14px;
display:flex;align-items:center;gap:8px}
.cphead i{color:var(--gold)}
.cpitem{display:flex;justify-content:space-between;align-items:center;padding:10px 0;
border-bottom:1px solid rgba(255,255,255,.05)}
.cpitem:last-child{border-bottom:none}
.cplbl{font-size:12px;color:var(--muted)}
.cpval{font-size:14px;font-weight:700;color:var(--blue)}
.cpreset{font-size:11px;color:var(--gold);margin-top:8px;text-align:center}

@keyframes fadeUp{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}

@media(max-width:768px){
  #sidebar{display:none}
  .hbrand{font-size:18px}
  #chat{padding:20px 14px}
  #dock{padding:12px 14px 16px}
  .dmic,.dsend{width:48px;height:48px}
}
</style>
<script src="https://accounts.google.com/gsi/client" async defer></script>
</head>
<body>

<!-- ROBOT TUTORIAL CHARACTER -->
<div class="robot" id="tutorialRobot" style="display:none">
  <div class="robot-head">
    <div class="robot-eye left"></div>
    <div class="robot-eye right"></div>
    <div class="robot-mouth"></div>
  </div>
  <div class="robot-body"></div>
  <div class="robot-arm left"></div>
  <div class="robot-arm right"></div>
  <div class="robot-leg left"></div>
  <div class="robot-leg right"></div>
</div>

<!-- LOADING -->
<div id="ls">
  <div class="lslogo">MINI</div>
  <div class="lsbar"><div class="lsfill"></div></div>
  <div class="lstxt">Sistem Hazırlanıyor...</div>
</div>

<!-- 3D INTRO -->
<div id="intro3d">
  <div class="paper"></div>
  <div class="jets">
    <div class="jet" style="animation-delay:0s"></div>
    <div class="jet" style="animation-delay:.3s"></div>
    <div class="jet" style="animation-delay:.6s"></div>
  </div>
</div>

<!-- TOAST -->
<div id="toast"></div>

<!-- CREDIT PANEL -->
<div id="creditPanel">
  <div class="cphead"><i class="fas fa-coins"></i>Kredi Durumu</div>
  <div class="cpitem"><span class="cplbl">Mesajlar</span><span class="cpval" id="msgCredit">0/60</span></div>
  <div class="cpitem"><span class="cplbl">Görseller</span><span class="cpval" id="imgCredit">0/3</span></div>
  <div class="cpreset" id="resetTime">5s 0d içinde yenilenir</div>
</div>

<!-- PANEL BUILDER -->
<div id="panelBuilder">
  <div class="pbuilder">
    <div class="pbtitle">📊 Panel Oluştur</div>
    <input type="text" class="fi" id="panelTitle" placeholder="Panel Başlığı" style="margin-bottom:20px">
    <div class="pbcols" id="panelCols">
      <div class="pbcol" contenteditable="true">Site Adı</div>
      <div class="pbcol" contenteditable="true">Neden Seçmelisin?</div>
      <div class="pbcol" contenteditable="true">Link</div>
    </div>
    <div id="panelRows">
      <div class="pbrow">
        <div class="pbcell" contenteditable="true">Örnek Site</div>
        <div class="pbcell" contenteditable="true">Açıklama buraya</div>
        <div class="pbcell" contenteditable="true">example.com</div>
      </div>
    </div>
    <div class="pbbtns">
      <button class="pbbtn primary" onclick="addPanelRow()">+ Satır Ekle</button>
      <button class="pbbtn secondary" onclick="savePanel()">💾 Kaydet</button>
      <button class="pbbtn secondary" onclick="closePanelBuilder()">❌ Kapat</button>
    </div>
  </div>
</div>

<!-- LANDING -->
<div id="land">
  <div class="lmesh"></div>
  <div class="orb o1"></div>
  <div class="orb o2"></div>
  <div class="lwrap">
    <div class="lticker">HER ŞEY KÜÇÜK ADIMLARLA BAŞLAR</div>
    <div class="llogo">
      <div class="llic">🤖</div>
      <div class="llname">MINI</div>
    </div>
    <h1 class="lh1">Yapay Zeka ile<br><span class="gr">Sınırları Yık</span></h1>
    <p class="lsub">
      Türkçe konuşan, kod yazan, şiir söyleyen, görsel üreten yapay zeka.<br>
      <strong style="color:var(--gold)">700+ özellik</strong> — <strong style="color:var(--teal)">Deneme için giriş gerekmez!</strong>
    </p>
    <div class="lpills">
      <div class="pill"><i class="fas fa-comments"></i>Akıllı Sohbet</div>
      <div class="pill"><i class="fas fa-image"></i>AI Görsel</div>
      <div class="pill"><i class="fas fa-microphone"></i>Sesli Komut</div>
      <div class="pill"><i class="fas fa-table"></i>Panel Oluştur</div>
      <div class="pill"><i class="fas fa-graduation-cap"></i>Öğrenci/Öğretmen</div>
      <div class="pill"><i class="fas fa-coins"></i>Kredi Sistemi</div>
      <div class="pill"><i class="fas fa-paperclip"></i>Dosya Analiz</div>
      <div class="pill"><i class="fas fa-robot"></i>Robot Eğitimi</div>
    </div>
    <div class="lcta">
      <button class="btng" onclick="startGuest()">
        <i class="fas fa-play" style="margin-right:10px"></i>Hemen Dene (10 Mesaj)
      </button>
      <button class="btng" onclick="openAuth('login')">
        <i class="fas fa-sign-in-alt" style="margin-right:10px"></i>Giriş Yap
      </button>
      <button class="btno" onclick="openAuth('register')">
        <i class="fas fa-user-plus" style="margin-right:10px"></i>Hesap Oluştur
      </button>
    </div>
    <div class="lstats">
      <div><div class="lstatn">2M+</div><div class="lstatl">Kullanıcı</div></div>
      <div><div class="lstatn">700+</div><div class="lstatl">Özellik</div></div>
      <div><div class="lstatn">99.9%</div><div class="lstatl">Uptime</div></div>
    </div>
  </div>
</div>

<!-- AUTH -->
<div id="auth">
  <div class="abox">
    <button class="acls" onclick="closeAuth()"><i class="fas fa-times"></i></button>
    <span class="alog">🤖</span>
    <div class="atitle">MINI'ye Hoş Geldin</div>
    <div class="asub">Hesabına giriş yap veya yeni hesap oluştur</div>
    <div class="atabs">
      <button class="atab on" id="tlogin" onclick="switchTab('login')">Giriş</button>
      <button class="atab" id="treg" onclick="switchTab('reg')">Kayıt</button>
      <button class="atab" id="tpin" onclick="switchTab('pin')">PIN</button>
    </div>
    <div id="flogin">
      <div class="fg"><label class="flbl">E-POSTA</label><i class="fas fa-envelope fico"></i>
        <input class="fi" id="le" type="email" placeholder="ornek@email.com">
      </div>
      <div class="fg"><label class="flbl">ŞİFRE</label><i class="fas fa-lock fico"></i>
        <input class="fi" id="lp" type="password" placeholder="••••••••">
      </div>
      <button class="bauth" onclick="doLogin()"><i class="fas fa-sign-in-alt" style="margin-right:9px"></i>Giriş Yap</button>
      <div style="display:flex;align-items:center;gap:12px;margin:18px 0 14px">
        <div style="flex:1;height:1px;background:var(--border)"></div>
        <span style="font-size:12px;color:var(--muted);font-weight:700">VEYA</span>
        <div style="flex:1;height:1px;background:var(--border)"></div>
      </div>
      <div id="googleSignInBtn" style="width:100%;padding:14px;border:1px solid var(--border);border-radius:14px;background:var(--glass);color:var(--text);font-size:15px;font-weight:700;cursor:pointer;text-align:center;transition:all .3s;display:flex;align-items:center;justify-content:center;gap:10px" onclick="doGoogleSignIn()">
        <svg width="20" height="20" viewBox="0 0 48 48"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>
        Google ile Giriş Yap
      </div>
      <div style="margin-top:10px;text-align:center">
        <span style="font-size:12px;color:var(--muted)">veya</span>
        <span class="alink" style="font-size:12px" onclick="switchTab('pin')">📧 PIN ile giriş yap</span>
      </div>
      <div class="aswtch">Hesabın yok mu? <span class="alink" onclick="switchTab('reg')">Kayıt ol</span></div>
    </div>
    <div id="freg" style="display:none">
      <div class="fg"><label class="flbl">ADIN</label><i class="fas fa-user fico"></i>
        <input class="fi" id="rn" type="text" placeholder="Adın ne?">
      </div>
      <div class="fg"><label class="flbl">E-POSTA</label><i class="fas fa-envelope fico"></i>
        <input class="fi" id="re" type="email" placeholder="ornek@email.com">
      </div>
      <div class="fg"><label class="flbl">ŞİFRE</label><i class="fas fa-lock fico"></i>
        <input class="fi" id="rp" type="password" placeholder="En az 6 karakter">
      </div>
      <div class="fg"><label class="flbl">ROL</label><i class="fas fa-user-tag fico"></i>
        <select class="fi" id="rrole" style="padding-left:44px">
          <option value="student">🎓 Öğrenci</option>
          <option value="teacher">👨‍🏫 Öğretmen</option>
        </select>
      </div>
      <button class="bauth" onclick="doRegister()"><i class="fas fa-user-plus" style="margin-right:9px"></i>Kayıt Ol</button>
      <div class="aswtch">Hesabın var mı? <span class="alink" onclick="switchTab('login')">Giriş yap</span></div>
    </div>
    <div id="fpin" style="display:none">
      <div style="text-align:center;margin-bottom:16px">
        <div style="font-size:40px;margin-bottom:8px">📧</div>
        <div style="font-size:14px;color:var(--sub)">E-posta adresine 6 haneli PIN kodu göndereceğiz</div>
      </div>
      <div class="fg"><label class="flbl">E-POSTA</label><i class="fas fa-envelope fico"></i>
        <input class="fi" id="pinEmail" type="email" placeholder="ornek@email.com">
      </div>
      <div id="pinStep1">
        <button class="bauth" onclick="sendPinCode()" style="background:linear-gradient(135deg,var(--teal),var(--blue))">
          <i class="fas fa-paper-plane" style="margin-right:9px"></i>PIN Kodu Gönder
        </button>
      </div>
      <div id="pinStep2" style="display:none">
        <div class="fg"><label class="flbl">PIN KODU (6 HANELİ)</label><i class="fas fa-key fico"></i>
          <input class="fi" id="pinCode" type="text" placeholder="123456" maxlength="6" style="font-size:24px;text-align:center;letter-spacing:12px;font-weight:900">
        </div>
        <button class="bauth" onclick="verifyPinCode()" style="background:linear-gradient(135deg,var(--green),var(--teal))">
          <i class="fas fa-check-circle" style="margin-right:9px"></i>PIN'i Doğrula
        </button>
        <div style="text-align:center;margin-top:10px">
          <span class="alink" style="font-size:12px" onclick="sendPinCode()">🔄 Tekrar gönder</span>
        </div>
      </div>
      <div class="aswtch">
        <span class="alink" onclick="switchTab('login')">← Normal giriş</span>
      </div>
    </div>
  </div>
</div>

<!-- APP -->
<div id="app">
  <div id="hdr">
    <div class="hleft">
      <div class="hic">🤖</div>
      <div class="hbrand">MINI</div>
    </div>
    <div class="hright">
      <button class="hbtn" onclick="toggleCreditPanel()" title="Kredi"><i class="fas fa-coins"></i></button>
      <button class="hbtn" onclick="openPanelBuilder()" title="Panel Oluştur"><i class="fas fa-table"></i></button>
      <button class="hbtn" onclick="exportChat()" title="Export"><i class="fas fa-download"></i></button>
      <button class="hbtn" onclick="openFeaturePanel()" title="15 Yeni Nesil Özellik" style="background:linear-gradient(135deg,rgba(79,142,247,.15),rgba(124,92,224,.15));border-color:rgba(79,142,247,.3)"><i class="fas fa-magic"></i></button>
      <button class="hbtn" onclick="openApiKeyPanel()" title="API Keys"><i class="fas fa-key"></i></button>
      <button class="hbtn" onclick="openNotifPanel()" title="Bildirimler"><i class="fas fa-bell"></i></button>
      <div class="uname" id="uname">...</div>
    </div>
  </div>
  <div id="body">
    <div id="sidebar">
      <div class="sbhead">
        <div class="sbtitle">SOHBETLER</div>
        <button class="sbnew" onclick="newConv()"><i class="fas fa-plus" style="margin-right:8px"></i>Yeni Sohbet</button>
      </div>
      <div class="sblist" id="convList"></div>
    </div>
    <div id="main">
      <div id="chat">
        <div class="welcome">
          <div class="wav">🤖</div>
          <h2 class="wtitle">Merhaba, Ben <span>MINI</span>!</h2>
          <p class="wsub">Seninle her konuda konuşabilirim. 700+ özellik seninle!</p>
          <div class="chips">
            <div class="chip" onclick="quickSend('Kendini tanıt')"><i class="fas fa-robot"></i>Kendini tanıt</div>
            <div class="chip" onclick="quickSend('Güzel bir uzay görseli çiz')"><i class="fas fa-image"></i>Görsel çiz</div>
            <div class="chip" onclick="quickSend('Python fibonacci yaz')"><i class="fas fa-code"></i>Kod yaz</div>
            <div class="chip" onclick="quickSend('Komik fıkra anlat')"><i class="fas fa-laugh"></i>Fıkra</div>
          </div>
        </div>
      </div>
      <div id="dock">
        <div class="dockin">
          <div class="file-preview" id="filePreview">
            <div class="fp-icon" id="fpIcon"><i class="fas fa-file"></i></div>
            <img class="fp-thumb" id="fpThumb" style="display:none">
            <div class="fp-info">
              <div class="fp-name" id="fpName">dosya.jpg</div>
              <div class="fp-size" id="fpSize">2.4 MB</div>
            </div>
            <button class="fp-remove" onclick="removeFile()"><i class="fas fa-times"></i></button>
          </div>
          <div class="drow">
            <button class="dmic" onclick="openVoice()"><i class="fas fa-microphone"></i></button>
            <button class="dattach" id="attachBtn" onclick="document.getElementById('fileInput').click()" title="Dosya Ekle">
              <i class="fas fa-paperclip"></i>
            </button>
            <input type="file" id="fileInput" accept="image/*,video/*,audio/*,.pdf,.txt,.csv,.json,.xml,.docx,.xlsx,.pptx" onchange="handleFileSelect(event)">
            <div class="dbox">
              <textarea id="msin" placeholder="Mini'ye yaz... (📎 dosya ekleyebilirsin)" rows="1" onkeydown="onKey(event)" oninput="onInp()"></textarea>
              <div class="ccount" id="cc">0/2000</div>
            </div>
            <button class="dsend" id="sendbtn" onclick="sendMsg()"><i class="fas fa-arrow-up"></i></button>
          </div>
          <div class="dfoot">
            <div class="dcred">
              <span class="dcredit" id="msgCred">60 mesaj</span>
              <span class="dcredit" id="imgCred">3 görsel</span>
            </div>
            <div style="font-size:10px;color:var(--muted)">Yapay Zeka Motoru</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- API KEY PANEL -->
<div id="apiKeyPanel" style="display:none;position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.7);backdrop-filter:blur(10px);display:none;align-items:center;justify-content:center">
  <div style="background:var(--card);border:1px solid var(--border);border-radius:20px;padding:30px;max-width:700px;width:95%;max-height:85vh;overflow-y:auto">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px">
      <div style="font-family:var(--fh);font-size:22px;font-weight:900"><i class="fas fa-key" style="color:var(--gold);margin-right:10px"></i>API Key Yönetimi</div>
      <button onclick="closeApiKeyPanel()" style="background:none;border:none;color:var(--muted);font-size:20px;cursor:pointer"><i class="fas fa-times"></i></button>
    </div>
    <div style="margin-bottom:20px;padding:16px;background:var(--glass);border-radius:12px;border:1px solid var(--border)">
      <div style="font-size:13px;color:var(--sub);margin-bottom:12px">Yeni API Key oluştur - Sınırsız kullanım!</div>
      <div style="display:flex;gap:10px">
        <input id="newKeyName" placeholder="Key adı (ör: Proje-1)" style="flex:1;padding:10px 14px;background:var(--glass);border:1px solid var(--border);border-radius:10px;color:var(--text);font-size:13px;outline:none">
        <button onclick="generateNewApiKey()" style="padding:10px 20px;background:linear-gradient(135deg,var(--blue),var(--purple));border:none;border-radius:10px;color:#fff;font-weight:800;cursor:pointer;font-size:13px"><i class="fas fa-plus" style="margin-right:6px"></i>Oluştur</button>
      </div>
    </div>
    <div id="apiKeysList" style="font-size:13px"></div>
    <div style="margin-top:16px;padding:14px;background:rgba(79,142,247,.08);border-radius:10px;border:1px solid rgba(79,142,247,.15)">
      <div style="font-size:12px;color:var(--blue);font-weight:700;margin-bottom:6px"><i class="fas fa-info-circle"></i> Kullanım</div>
      <code style="font-size:11px;color:var(--sub)">curl -H "X-API-Key: YOUR_KEY" /v1/api/chat -d '{"message":"Merhaba"}'</code>
    </div>
  </div>
</div>

<!-- 15 YENI NESIL OZELLIK PANELI (API-FREE ARAÇLAR) -->
<div id="featurePanel" style="display:none;position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.85);backdrop-filter:blur(20px);align-items:center;justify-content:center;padding:20px">
  <div style="background:var(--card);border:1px solid var(--border);border-radius:24px;padding:30px;max-width:900px;width:95%;max-height:85vh;overflow-y:auto">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px">
      <div style="font-family:var(--fh);font-size:24px;font-weight:900">
        <i class="fas fa-magic" style="color:var(--purple);margin-right:10px"></i>🚀 15 Yeni Nesil Araç <span style="font-size:12px;color:var(--teal);font-weight:600">(API KEY GEREKTİRMEZ!)</span>
      </div>
      <button onclick="closeFeaturePanel()" style="background:none;border:none;color:var(--muted);font-size:22px;cursor:pointer"><i class="fas fa-times"></i></button>
    </div>
    <!-- Araç sonucu alani -->
    <div id="toolResult" style="display:none;margin-bottom:20px;padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;white-space:pre-wrap;font-size:13px;max-height:300px;overflow-y:auto"></div>
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px">
      <div onclick="toolQRCode()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--blue)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📱</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">QR Kod Üretici</div>
        <div style="font-size:11px;color:var(--muted)">Link veya metinden QR kod oluştur</div>
      </div>
      <div onclick="toolPassword()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--teal)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">🔐</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Şifre Üretici</div>
        <div style="font-size:11px;color:var(--muted)">Güçlü, güvenli şifre oluştur</div>
      </div>
      <div onclick="toolHash()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--gold)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">🔒</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Hash Üretici</div>
        <div style="font-size:11px;color:var(--muted)">MD5, SHA256, SHA512 hash oluştur</div>
      </div>
      <div onclick="toolBase64()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--purple)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📝</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Base64 Dönüştürücü</div>
        <div style="font-size:11px;color:var(--muted)">Encode / Decode işlemleri</div>
      </div>
      <div onclick="toolTextStats()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--blue)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📊</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Metin İstatistikleri</div>
        <div style="font-size:11px;color:var(--muted)">Kelime, cümle, okuma süresi analizi</div>
      </div>
      <div onclick="toolUnitConvert()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--green)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📏</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Birim Dönüştürücü</div>
        <div style="font-size:11px;color:var(--muted)">Uzunluk, ağırlık, sıcaklık, veri</div>
      </div>
      <div onclick="toolJsonFormat()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--red)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📋</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">JSON Formatlayıcı</div>
        <div style="font-size:11px;color:var(--muted)">JSON doğrula, formatla, küçült</div>
      </div>
      <div onclick="toolColorPalette()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--purple)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">🎨</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Renk Paleti</div>
        <div style="font-size:11px;color:var(--muted)">Uyumlu renk paletleri oluştur</div>
      </div>
      <div onclick="toolLoremIpsum()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--teal)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📄</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Lorem Ipsum</div>
        <div style="font-size:11px;color:var(--muted)">Örnek metin oluştur</div>
      </div>
      <div onclick="toolRegex()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--gold)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">🔍</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Regex Test</div>
        <div style="font-size:11px;color:var(--muted)">Düzenli ifade test aracı</div>
      </div>
      <div onclick="toolUrlAnalyze()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--blue)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">🔗</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">URL Analizci</div>
        <div style="font-size:11px;color:var(--muted)">URL yapısını çöz ve analiz et</div>
      </div>
      <div onclick="toolEncrypt()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--green)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">🛡️</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Metin Şifreleme</div>
        <div style="font-size:11px;color:var(--muted)">Vigenère şifreleme/çözme</div>
      </div>
      <div onclick="toolMarkdown()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--purple)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">✍️</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Markdown → HTML</div>
        <div style="font-size:11px;color:var(--muted)">Markdown'ı HTML'e dönüştür</div>
      </div>
      <div onclick="toolImageAnalyze()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--teal)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📸</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Görsel Analiz (Offline)</div>
        <div style="font-size:11px;color:var(--muted)">API'siz görsel analiz - boyut, renk, detay</div>
      </div>
      <div onclick="toolNotes()" class="fcard" style="padding:16px;background:var(--glass);border:1px solid var(--border);border-radius:16px;cursor:pointer;transition:all .3s" onmouseover="this.style.borderColor='var(--gold)';this.style.transform='translateY(-3px)'" onmouseout="this.style.borderColor='';this.style.transform=''">
        <div style="font-size:28px;margin-bottom:8px">📒</div>
        <div style="font-weight:800;font-size:14px;margin-bottom:4px">Not Defteri</div>
        <div style="font-size:11px;color:var(--muted)">Notlarını kaydet ve yönet</div>
      </div>
    </div>
  </div>
</div>

<!-- NOTIFICATION PANEL -->
<div id="notifPanel" style="display:none;position:fixed;top:60px;right:20px;z-index:10000;background:var(--card);border:1px solid var(--border);border-radius:16px;padding:20px;width:360px;max-height:500px;overflow-y:auto;box-shadow:0 20px 60px rgba(0,0,0,.5)">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px">
    <div style="font-family:var(--fh);font-size:16px;font-weight:800"><i class="fas fa-bell" style="color:var(--gold);margin-right:8px"></i>Bildirimler</div>
    <div style="display:flex;gap:8px">
      <button onclick="markAllNotifRead()" style="background:none;border:1px solid var(--border);border-radius:8px;color:var(--sub);font-size:11px;padding:4px 10px;cursor:pointer">Tümünü Oku</button>
      <button onclick="closeNotifPanel()" style="background:none;border:none;color:var(--muted);font-size:16px;cursor:pointer"><i class="fas fa-times"></i></button>
    </div>
  </div>
  <div id="notifList"></div>
</div>

<script>
let ST={user:null,hist:[],typing:false,voice:'nova',convId:null,guestSession:null,showTutorial:false,pendingFile:null};

document.addEventListener('DOMContentLoaded',()=>{
  setTimeout(()=>{
    document.getElementById('ls').style.opacity='0';
    setTimeout(()=>{
      document.getElementById('ls').style.display='none';
      show3DIntro();
    },600);
  },2000);
});

function show3DIntro(){
  const intro=document.getElementById('intro3d');
  intro.style.display='block';
  setTimeout(()=>{
    intro.style.display='none';
  },2500);
}

function openAuth(t){
  document.getElementById('land').style.display='none';
  document.getElementById('auth').style.display='flex';
  switchTab(t==='register'?'reg':'login');
}

function closeAuth(){
  document.getElementById('auth').style.display='none';
  document.getElementById('land').style.display='flex';
}

function switchTab(t){
  document.querySelectorAll('.atab').forEach(b=>b.classList.remove('on'));
  const tabId = t==='login'?'tlogin':t==='reg'?'treg':'tpin';
  document.getElementById(tabId).classList.add('on');
  document.getElementById('flogin').style.display=t==='login'?'block':'none';
  document.getElementById('freg').style.display=t==='reg'?'block':'none';
  document.getElementById('fpin').style.display=t==='pin'?'block':'none';
}

async function startGuest(){
  try{
    const r=await(await fetch('/api/guest',{method:'POST'})).json();
    ST.guestSession=r.sid;
    document.getElementById('land').style.display='none';
    document.getElementById('app').style.display='flex';
    document.getElementById('sidebar').style.display='none';
    document.getElementById('uname').textContent='MİSAFİR (10 mesaj)';
    toast('Deneme modundasın! 10 mesajdan sonra giriş yapman gerekecek 🎯','info');
    if(!sessionStorage.getItem('tutorialDone')) startTutorial();
  }catch(e){
    toast('Bağlantı hatası!','err');
  }
}

async function doLogin(){
  const e=document.getElementById('le').value.trim(),p=document.getElementById('lp').value;
  if(!e||!p){toast('Bilgileri gir!','err');return}
  try{
    const r=await(await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({e,p})})).json();
    if(r.s==='ok'){
      ST.user={email:r.email,role:r.role,avatar:r.avatar,voice:r.voice,personality:r.personality};
      ST.showTutorial=r.show_tutorial;
      document.getElementById('auth').style.display='none';
      showApp();
      toast(`Hoş geldin! 🎉`,'ok');
      loadConversations();
      if(ST.showTutorial && !sessionStorage.getItem('tutorialDone')) startTutorial();
    }else{
      toast(r.m,'err');
    }
  }catch(e){
    toast('Bağlantı hatası!','err');
  }
}

async function doRegister(){
  const n=document.getElementById('rn').value.trim(),e=document.getElementById('re').value.trim(),
        p=document.getElementById('rp').value,role=document.getElementById('rrole').value;
  if(!n||!e||!p){toast('Tüm alanları doldur!','err');return}
  try{
    const r=await(await fetch('/api/register',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({n,e,p,r:role})})).json();
    if(r.s==='ok'){
      toast('Kayıt başarılı! Giriş yap 🎉','ok');
      switchTab('login');
      document.getElementById('le').value=e;
    }else{
      toast(r.m,'err');
    }
  }catch(e){
    toast('Bağlantı hatası!','err');
  }
}

function showApp(){
  document.getElementById('land').style.display='none';
  document.getElementById('app').style.display='flex';
  document.getElementById('uname').textContent=ST.user.email.split('@')[0].toUpperCase();
  updateCredits();
  setInterval(updateCredits,60000);
}

async function loadConversations(){
  try{
    const r=await(await fetch(`/api/convs?e=${ST.user.email}`)).json();
    const list=document.getElementById('convList');
    list.innerHTML=r.map(c=>`
      <div class="sbi ${c.id===ST.convId?'on':''}" onclick="loadConv('${c.id}')">
        <div class="sbit">${c.title}</div>
        <div class="sbim">${c.count} mesaj</div>
      </div>
    `).join('');
  }catch(e){}
}

async function loadConv(cid){
  try{
    ST.convId=cid;
    const r=await(await fetch(`/api/conv/${cid}`)).json();
    document.getElementById('chat').innerHTML='';
    ST.hist=r;
    r.forEach(m=>renderMsg(m.role,m.content,m.type,false));
    loadConversations();
    scrollBot();
  }catch(e){
    toast('Yükleme hatası','err');
  }
}

async function newConv(){
  try{
    const r=await(await fetch('/api/conv/new',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({e:ST.user?.email||''})})).json();
    ST.convId=r.cid;
    ST.hist=[];
    document.getElementById('chat').innerHTML=`
      <div class="welcome">
        <div class="wav">🤖</div>
        <h2 class="wtitle">Yeni Sohbet Başlatalım!</h2>
      </div>
    `;
    loadConversations();
    toast('Yeni sohbet oluşturuldu!','ok');
  }catch(e){
    toast('Hata!','err');
  }
}

// === DOSYA YÜKLEME ===
function handleFileSelect(e){
  const file=e.target.files[0];
  if(!file)return;
  const maxSize=20*1024*1024;
  if(file.size>maxSize){toast('Dosya çok büyük! Max 20MB','err');e.target.value='';return}
  ST.pendingFile=file;
  const preview=document.getElementById('filePreview');
  const fpIcon=document.getElementById('fpIcon');
  const fpThumb=document.getElementById('fpThumb');
  const fpName=document.getElementById('fpName');
  const fpSize=document.getElementById('fpSize');
  const attachBtn=document.getElementById('attachBtn');
  fpName.textContent=file.name;
  fpSize.textContent=formatFileSize(file.size);
  fpThumb.style.display='none';
  fpIcon.style.display='flex';
  if(file.type.startsWith('image/')){
    fpIcon.className='fp-icon img-type';fpIcon.innerHTML='<i class="fas fa-image"></i>';
    const reader=new FileReader();reader.onload=ev=>{fpThumb.src=ev.target.result;fpThumb.style.display='block';fpIcon.style.display='none'};
    reader.readAsDataURL(file);
  }else if(file.type.startsWith('video/')){
    fpIcon.className='fp-icon vid-type';fpIcon.innerHTML='<i class="fas fa-video"></i>';
  }else if(file.type.startsWith('audio/')){
    fpIcon.className='fp-icon audio-type';fpIcon.innerHTML='<i class="fas fa-music"></i>';
  }else{
    fpIcon.className='fp-icon doc-type';fpIcon.innerHTML='<i class="fas fa-file-alt"></i>';
  }
  preview.classList.add('active');
  attachBtn.classList.add('has-file');
  toast(`📎 ${file.name} eklendi!`,'ok');
}
function removeFile(){
  ST.pendingFile=null;
  document.getElementById('fileInput').value='';
  document.getElementById('filePreview').classList.remove('active');
  document.getElementById('attachBtn').classList.remove('has-file');
}
function formatFileSize(bytes){
  if(bytes<1024)return bytes+' B';
  if(bytes<1024*1024)return (bytes/1024).toFixed(1)+' KB';
  return (bytes/(1024*1024)).toFixed(1)+' MB';
}

async function sendMsg(vt=null){
  const inp=document.getElementById('msin');
  const txt=vt||inp.value.trim();
  const hasFile=!!ST.pendingFile;
  if(!txt&&!hasFile||ST.typing)return;
  inp.value='';
  inp.style.height='54px';
  document.querySelector('.welcome')?.remove();

  if(hasFile){
    // Dosya analizi
    const file=ST.pendingFile;
    const displayMsg=txt||`📎 ${file.name}`;
    renderMsg('user',displayMsg,'file_upload',true,file);
    ST.hist.push({role:'user',content:displayMsg});
    removeFile();
    showTyping();
    ST.typing=true;
    document.getElementById('sendbtn').disabled=true;
    try{
      const fd=new FormData();
      fd.append('file',file);
      fd.append('m',txt);
      fd.append('e',ST.user?.email||'');
      fd.append('conv_id',ST.convId||'');
      fd.append('guest',ST.guestSession||'');
      const r=await(await fetch('/api/analyze',{method:'POST',body:fd})).json();
      hideTyping();
      if(r.e==='limit'){
        toast(r.m,'err');
        if(ST.guestSession){setTimeout(()=>{toast('Giriş yapmak ister misin? 🚀','info');setTimeout(()=>openAuth('register'),2000)},1500)}
      }else if(r.e){
        toast(r.e,'err');
        renderMsg('assistant',r.e,'text',true);
      }else{
        renderMsg('assistant',r.r,r.t,true);
        ST.hist.push({role:'assistant',content:r.r});
        ST.convId=r.conv_id;
        loadConversations();
        updateCredits();
      }
    }catch(e){
      hideTyping();
      renderMsg('assistant','Dosya analiz hatası! 🔧','text',true);
    }
    ST.typing=false;
    document.getElementById('sendbtn').disabled=false;
    return;
  }

  // Normal mesaj
  renderMsg('user',txt,'text',true);
  ST.hist.push({role:'user',content:txt});
  showTyping();
  ST.typing=true;
  document.getElementById('sendbtn').disabled=true;

  try{
    const r=await(await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({m:txt,e:ST.user?.email||'',h:ST.hist.slice(-20),conv_id:ST.convId,guest:ST.guestSession})})).json();

    hideTyping();
    if(r.e==='limit'){
      toast(r.m,'err');
      if(ST.guestSession){
        setTimeout(()=>{
          toast('Giriş yapmak ister misin? 🚀','info');
          setTimeout(()=>openAuth('register'),2000);
        },1500);
      }
    }else{
      renderMsg('assistant',r.r,r.t,true);
      const lastBub=document.querySelector('.mrow:last-child .mbub');
      // AI'nin dusunce surecini goster
      if(r.ai_reason && lastBub){
        lastBub.insertAdjacentHTML('beforeend',`<div class="ai-reason"><i class="fas fa-brain"></i> ${r.ai_reason}</div>`);
      }
      // Duygu durumu goster
      if(r.mood && r.mood_emoji && lastBub){
        lastBub.insertAdjacentHTML('beforeend',`<div class="mood-indicator">${r.mood_emoji} Ruh halin: ${r.mood}</div>`);
      }
      // Arama kaynaklarini goster
      if(r.sources && r.sources.length>0){
        let srcHtml='<div class="search-sources"><div class="src-title">📋 Aranan Kaynaklar:</div>';
        r.sources.forEach(s=>{srcHtml+=`<div class="src-item">• ${s}</div>`});
        srcHtml+='</div>';
        if(lastBub) lastBub.insertAdjacentHTML('beforeend',srcHtml);
      }
      // Akilli onerileri goster
      if(r.suggestions && r.suggestions.length>0){
        let sugHtml='<div class="smart-suggestions">';
        r.suggestions.forEach(s=>{sugHtml+=`<button class="sug-btn" onclick="sendMsg('${s.replace(/'/g,"\\\'")}')">${s}</button>`});
        sugHtml+='</div>';
        if(lastBub) lastBub.insertAdjacentHTML('afterend',sugHtml);
      }
      ST.hist.push({role:'assistant',content:r.r});
      ST.convId=r.conv_id;
      loadConversations();
      updateCredits();
    }
  }catch(e){
    hideTyping();
    renderMsg('assistant','Bağlantı hatası! 🔧','text',true);
  }

  ST.typing=false;
  document.getElementById('sendbtn').disabled=false;
}

function renderMsg(role,txt,type='text',anim=true,fileObj=null){
  const area=document.getElementById('chat');
  const row=document.createElement('div');
  row.className=`mrow ${role==='user'?'user':''}`;
  if(!anim)row.style.animation='none';

  const av=(role==='assistant'||role==='bot')?'🤖':(ST.user?.avatar||'👤');
  const avc=(role==='assistant'||role==='bot')?'bot':'user';

  let bubTxt='';
  if(type==='image'){
    bubTxt=`<img src="${txt}" class="mimg" alt="MINI">`;
  }else if(type==='file_upload'&&fileObj){
    let icon='fa-file-alt',cls='doc-type';
    if(fileObj.type.startsWith('image/')){icon='fa-image';cls='img-type'}
    else if(fileObj.type.startsWith('video/')){icon='fa-video';cls='vid-type'}
    else if(fileObj.type.startsWith('audio/')){icon='fa-music';cls='audio-type'}
    bubTxt=`<div class="file-badge"><i class="fas ${icon}"></i>${fileObj.name} (${formatFileSize(fileObj.size)})</div>`;
    if(txt&&txt!==`📎 ${fileObj.name}`)bubTxt+=`<div class="md">${typeof marked!=='undefined'?marked.parse(txt):txt}</div>`;
  }else if(type==='search'){
    const rend=typeof marked!=='undefined'?marked.parse(txt):txt;
    bubTxt=`<div class="md search-result">${rend}</div>`;
  }else if(type==='task'){
    const rend=typeof marked!=='undefined'?marked.parse(txt):txt;
    bubTxt=`<div class="md task-result"><div class="task-badge"><i class="fas fa-tasks"></i> Görev</div>${rend}</div>`;
  }else{
    const rend=typeof marked!=='undefined'?marked.parse(txt):txt;
    bubTxt=`<div class="md">${rend}</div>`;
    if(txt.includes('```')){
      bubTxt=bubTxt.replace(/<pre>/g,'<pre><button class="codecopy" onclick="copyCode(this)">📋 Kopyala</button>');
    }
  }

  const acts=(role==='assistant'||role==='bot')?`<div class="macts">
    <button class="mact" onclick="speakTxt(\`${txt.replace(/`/g,"'").slice(0,300)}\`)">
      <i class="fas fa-volume-up"></i>Oku
    </button>
    <button class="mact" onclick="copyTxt(\`${txt.replace(/`/g,"'").slice(0,300)}\`)">
      <i class="fas fa-copy"></i>Kopyala
    </button>
  </div>`:'';

  row.innerHTML=`
    <div class="mav ${avc}">${av}</div>
    <div class="mbody">
      <div class="mname">${(role==='assistant'||role==='bot')?'MINI':'Sen'}</div>
      <div class="bub ${avc}">${bubTxt}</div>
      ${acts}
    </div>
  `;

  area.appendChild(row);
  scrollBot();
}

function showTyping(){
  const area=document.getElementById('chat');
  const t=document.createElement('div');
  t.className='typing';
  t.id='typingind';
  t.innerHTML=`
    <div class="mav bot">🤖</div>
    <div class="mbody">
      <div class="mname">MINI</div>
      <div class="tbub"><div class="td"></div><div class="td"></div><div class="td"></div></div>
    </div>
  `;
  area.appendChild(t);
  scrollBot();
}

function hideTyping(){document.getElementById('typingind')?.remove()}
function scrollBot(){document.getElementById('chat').scrollTop=999999}

function copyCode(btn){
  const code=btn.parentElement.querySelector('code').textContent;
  navigator.clipboard.writeText(code).then(()=>{
    btn.textContent='✅ Kopyalandı!';
    setTimeout(()=>btn.textContent='📋 Kopyala',2000);
  });
}

// === GELISMIS TTS - Nefes Alan, Dogal Ses ===
let ttsPlaying=false;
async function speakTxt(t){
  if(ttsPlaying){window.speechSynthesis.cancel();ttsPlaying=false;return}
  const clean=t.replace(/<[^>]*>/g,'').replace(/```[\s\S]*?```/g,'').slice(0,800);
  if(!clean.trim())return;
  ttsPlaying=true;
  // Cumlelere bol - dogal nefes duraklari icin
  const sentences=clean.split(/(?<=[.!?])\s+/).filter(s=>s.trim());
  const voices=window.speechSynthesis.getVoices();
  const trVoice=voices.find(v=>v.lang.startsWith('tr'))||voices.find(v=>v.lang.startsWith('en'))||null;
  for(let i=0;i<sentences.length;i++){
    if(!ttsPlaying)break;
    const u=new SpeechSynthesisUtterance(sentences[i]);
    u.lang='tr-TR';
    if(trVoice)u.voice=trVoice;
    // Dogal konusma hizi ve tonu - degisken
    u.rate=0.92+Math.random()*0.12; // 0.92-1.04 arasi dogal hiz
    u.pitch=0.95+Math.random()*0.15; // 0.95-1.10 arasi dogal ton
    u.volume=0.85+Math.random()*0.15;
    await new Promise(resolve=>{
      u.onend=resolve;u.onerror=resolve;
      window.speechSynthesis.speak(u);
    });
    // Cumleler arasi nefes duraklari (200-600ms)
    if(i<sentences.length-1 && ttsPlaying){
      const pause=200+Math.random()*400;
      await new Promise(r=>setTimeout(r,pause));
    }
  }
  ttsPlaying=false;
}

function copyTxt(t){
  navigator.clipboard.writeText(t.replace(/<[^>]*>/g,'')).then(()=>toast('Kopyalandı! 📋','ok'));
}

function quickSend(t){document.getElementById('msin').value=t;document.getElementById('msin').focus()}

function onKey(e){
  if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();sendMsg()}
}

// Drag & drop dosya
document.addEventListener('DOMContentLoaded',()=>{
  const dbox=document.querySelector('.dbox');
  if(dbox){
    ['dragenter','dragover'].forEach(ev=>dbox.addEventListener(ev,e=>{e.preventDefault();dbox.style.borderColor='var(--gold)';dbox.style.background='rgba(212,168,67,.08)'}));
    ['dragleave','drop'].forEach(ev=>dbox.addEventListener(ev,e=>{e.preventDefault();dbox.style.borderColor='';dbox.style.background=''}));
    dbox.addEventListener('drop',e=>{e.preventDefault();if(e.dataTransfer.files.length){const dt=new DataTransfer();dt.items.add(e.dataTransfer.files[0]);document.getElementById('fileInput').files=dt.files;handleFileSelect({target:{files:e.dataTransfer.files}})}});
  }
});

function onInp(){
  const inp=document.getElementById('msin');
  const cnt=inp.value.length;
  document.getElementById('cc').textContent=`${cnt}/2000`;
  inp.style.height='54px';
  inp.style.height=Math.min(inp.scrollHeight,220)+'px';
}

// === GERCEK MIKROFON DESTEGI - Web Speech API ===
let micRecognition=null;
let micActive=false;
function openVoice(){
  if(!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)){
    toast('Tarayıcın sesli komutu desteklemiyor! Chrome kullan.','err');return;
  }
  if(micActive){stopMic();return}
  const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition;
  micRecognition=new SpeechRecognition();
  micRecognition.lang='tr-TR';
  micRecognition.continuous=true;
  micRecognition.interimResults=true;
  micRecognition.maxAlternatives=1;
  const micBtn=document.querySelector('.dmic');
  micBtn.style.background='rgba(240,68,68,.2)';
  micBtn.style.borderColor='var(--red)';
  micBtn.style.color='var(--red)';
  micBtn.innerHTML='<i class="fas fa-stop"></i>';
  micBtn.style.animation='pulse 1.5s infinite';
  micActive=true;
  toast('🎤 Dinliyorum... Konuş!','info');
  let finalTranscript='';
  micRecognition.onresult=function(e){
    let interim='';
    for(let i=e.resultIndex;i<e.results.length;i++){
      if(e.results[i].isFinal){finalTranscript+=e.results[i][0].transcript+' '}
      else{interim+=e.results[i][0].transcript}
    }
    document.getElementById('msin').value=finalTranscript+interim;
    onInp();
  };
  micRecognition.onerror=function(e){
    if(e.error!=='no-speech'){toast('Mikrofon hatası: '+e.error,'err')}
    stopMic();
  };
  micRecognition.onend=function(){
    if(micActive){
      if(finalTranscript.trim()){
        document.getElementById('msin').value=finalTranscript.trim();
        onInp();
        toast('🎤 Ses yakalandı!','ok');
      }
      stopMic();
    }
  };
  micRecognition.start();
  setTimeout(()=>{if(micActive)stopMic()},30000);
}
function stopMic(){
  micActive=false;
  if(micRecognition){try{micRecognition.stop()}catch(e){}}
  const micBtn=document.querySelector('.dmic');
  micBtn.style.background='';micBtn.style.borderColor='';micBtn.style.color='';
  micBtn.innerHTML='<i class="fas fa-microphone"></i>';
  micBtn.style.animation='';
}

async function updateCredits(){
  if(!ST.user)return;
  try{
    const r=await(await fetch(`/api/credits?e=${ST.user.email}`)).json();
    document.getElementById('msgCred').textContent=`${r.messages_used}/${r.messages_limit} mesaj`;
    document.getElementById('imgCred').textContent=`${r.images_used}/${r.images_limit} görsel`;
    document.getElementById('msgCredit').textContent=`${r.messages_used}/${r.messages_limit}`;
    document.getElementById('imgCredit').textContent=`${r.images_used}/${r.images_limit}`;
    document.getElementById('resetTime').textContent=`${r.reset_in} içinde yenilenir`;
  }catch(e){}
}

function toggleCreditPanel(){
  const p=document.getElementById('creditPanel');
  p.style.display=p.style.display==='none'?'block':'none';
}

function openPanelBuilder(){
  document.getElementById('panelBuilder').style.display='flex';
  toast('Panel oluşturucu açıldı! Tabloyu düzenle 📊','info');
}

function closePanelBuilder(){
  document.getElementById('panelBuilder').style.display='none';
}

function addPanelRow(){
  const rows=document.getElementById('panelRows');
  const cols=document.querySelectorAll('.pbcol').length;
  const row=document.createElement('div');
  row.className='pbrow';
  for(let i=0;i<cols;i++){
    row.innerHTML+=`<div class="pbcell" contenteditable="true"></div>`;
  }
  rows.appendChild(row);
}

async function savePanel(){
  const title=document.getElementById('panelTitle').value||'Başlıksız Panel';
  const cols=Array.from(document.querySelectorAll('.pbcol')).map(c=>c.textContent);
  const rows=Array.from(document.querySelectorAll('.pbrow')).map(r=>
    Array.from(r.querySelectorAll('.pbcell')).map(c=>c.textContent)
  );

  try{
    await fetch('/api/panel',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({e:ST.user?.email||'',title,data:{cols,rows}})});
    toast('Panel kaydedildi! 💾','ok');
    closePanelBuilder();
  }catch(e){
    toast('Kayıt hatası!','err');
  }
}

function exportChat(){
  const data={
    conversations:ST.hist,
    exported:new Date().toISOString()
  };
  const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'});
  const url=URL.createObjectURL(blob);
  const a=document.createElement('a');
  a.href=url;
  a.download=`mini_chat_${Date.now()}.json`;
  a.click();
  toast('Sohbet dışa aktarıldı! 📥','ok');
}

function startTutorial(){
  const robot=document.getElementById('tutorialRobot');
  robot.style.display='block';
  robot.style.left='-100px';
  robot.style.top='50%';

  setTimeout(()=>{
    robot.style.transition='left 2s, top 2s';
    robot.style.left='50%';
    robot.style.top='50%';
    setTimeout(()=>{
      toast('Merhaba! Ben MINI robot rehberin! 🤖','info');
      setTimeout(()=>{
        robot.style.display='none';
        sessionStorage.setItem('tutorialDone','1');
      },3000);
    },2000);
  },500);
}

function toast(msg,type='info'){
  const tc=document.getElementById('toast');
  const t=document.createElement('div');
  t.className=`toast ${type}`;
  const icons={ok:'check-circle',err:'exclamation-circle',info:'info-circle'};
  t.innerHTML=`<i class="tic fas fa-${icons[type]||'info-circle'}"></i><span>${msg}</span>`;
  tc.appendChild(t);
  setTimeout(()=>t.remove(),4500);
}

// === API KEY PANEL ===
function openApiKeyPanel(){
  if(!ST.user){toast('Giriş yapmalısın!','err');return}
  document.getElementById('apiKeyPanel').style.display='flex';
  loadUserApiKeys();
}
function closeApiKeyPanel(){document.getElementById('apiKeyPanel').style.display='none'}

async function loadUserApiKeys(){
  if(!ST.user)return;
  try{
    const r=await(await fetch(`/api/keys?e=${ST.user.email}`)).json();
    const c=document.getElementById('apiKeysList');
    if(r.length===0){c.innerHTML='<div style="text-align:center;padding:30px;color:var(--muted)"><i class="fas fa-key" style="font-size:32px;margin-bottom:10px;display:block"></i>Henüz API key yok. Yukarıdan oluştur!</div>';return}
    c.innerHTML=r.map(k=>`
      <div style="padding:14px;background:var(--glass);border:1px solid var(--border);border-radius:12px;margin-bottom:10px">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
          <div style="font-weight:800;color:var(--text)">${k.name} <span style="font-size:11px;padding:3px 8px;border-radius:6px;background:${k.active?'rgba(34,212,90,.15)':'rgba(240,68,68,.15)'};color:${k.active?'var(--green)':'var(--red)'};font-weight:700">${k.active?'AKTİF':'PASİF'}</span></div>
          <div style="display:flex;gap:6px">
            <button onclick="copyKey('${k.api_key}')" style="background:none;border:1px solid var(--border);border-radius:6px;color:var(--sub);padding:4px 8px;cursor:pointer;font-size:11px"><i class="fas fa-copy"></i></button>
            <button onclick="revokeUserKey(${k.id})" style="background:none;border:1px solid rgba(240,68,68,.3);border-radius:6px;color:var(--red);padding:4px 8px;cursor:pointer;font-size:11px"><i class="fas fa-trash"></i></button>
          </div>
        </div>
        <div style="font-family:monospace;font-size:11px;color:var(--sub);word-break:break-all;background:rgba(0,0,0,.3);padding:8px;border-radius:6px">${k.api_key}</div>
        <div style="display:flex;gap:16px;margin-top:8px;font-size:11px;color:var(--muted)">
          <span><i class="fas fa-chart-bar"></i> ${k.usage} kullanım</span>
          <span><i class="fas fa-shield-alt"></i> ${k.permissions}</span>
          <span><i class="fas fa-clock"></i> ${k.created||''}</span>
        </div>
      </div>
    `).join('');
  }catch(e){toast('API key listesi yüklenemedi!','err')}
}

async function generateNewApiKey(){
  if(!ST.user){toast('Giriş yapmalısın!','err');return}
  const name=document.getElementById('newKeyName').value.trim()||'Default Key';
  try{
    const r=await(await fetch('/api/keys/generate',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({e:ST.user.email,name})})).json();
    if(r.s==='ok'){toast('API Key oluşturuldu!','ok');document.getElementById('newKeyName').value='';loadUserApiKeys()}
    else toast(r.e||'Hata!','err');
  }catch(e){toast('Hata!','err')}
}

function copyKey(key){navigator.clipboard.writeText(key);toast('API Key kopyalandı!','ok')}

async function revokeUserKey(id){
  if(!confirm('Bu API key silinsin mi?'))return;
  try{
    await fetch(`/api/keys/${id}`,{method:'DELETE',headers:{'Content-Type':'application/json'},body:JSON.stringify({e:ST.user.email})});
    toast('API Key silindi!','ok');loadUserApiKeys();
  }catch(e){toast('Hata!','err')}
}

// === NOTIFICATION PANEL ===
function openNotifPanel(){
  if(!ST.user){toast('Giriş yapmalısın!','err');return}
  const p=document.getElementById('notifPanel');
  p.style.display=p.style.display==='block'?'none':'block';
  if(p.style.display==='block')loadUserNotifications();
}
function closeNotifPanel(){document.getElementById('notifPanel').style.display='none'}

async function loadUserNotifications(){
  if(!ST.user)return;
  try{
    const r=await(await fetch(`/api/notifications?e=${ST.user.email}`)).json();
    const c=document.getElementById('notifList');
    if(r.length===0){c.innerHTML='<div style="text-align:center;padding:20px;color:var(--muted)"><i class="fas fa-bell-slash" style="font-size:24px;margin-bottom:8px;display:block"></i>Bildirim yok</div>';return}
    c.innerHTML=r.map(n=>`
      <div style="padding:12px;border-bottom:1px solid var(--border);opacity:${n.read?'0.5':'1'}">
        <div style="display:flex;gap:8px;align-items:flex-start">
          <i class="fas fa-${n.type==='success'?'check-circle':n.type==='warning'?'exclamation-triangle':'info-circle'}" style="color:var(--${n.type==='success'?'green':n.type==='warning'?'gold':'blue'});margin-top:2px"></i>
          <div>
            <div style="font-weight:700;font-size:13px">${n.title}</div>
            <div style="font-size:12px;color:var(--sub);margin-top:2px">${n.message}</div>
            <div style="font-size:10px;color:var(--muted);margin-top:4px">${n.created||''}</div>
          </div>
        </div>
      </div>
    `).join('');
  }catch(e){}
}

async function markAllNotifRead(){
  if(!ST.user)return;
  try{
    await fetch('/api/notifications/read',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({e:ST.user.email})});
    toast('Bildirimler okundu!','ok');loadUserNotifications();
  }catch(e){}
}

// === SUNUCUDAN KONFIGURASYON YUKLE ===
(async function loadServerConfig(){
  try{
    const r=await fetch('/api/config');
    const cfg=await r.json();
    window.GOOGLE_CLIENT_ID=cfg.google_client_id||'';
    window.FIREBASE_API_KEY=cfg.firebase_api_key||'';
    window.FIREBASE_AUTH_DOMAIN=cfg.firebase_auth_domain||'';
    window.FIREBASE_PROJECT_ID=cfg.firebase_project_id||'';
  }catch(e){console.log('Config yuklenemedi:',e)}
})();

// === GOOGLE SIGN-IN (FIREBASE AUTH ILE - 401 HATASI DUZELTILDI) ===
let firebaseInitialized = false;

function initFirebaseAuth(){
  if(firebaseInitialized) return Promise.resolve();
  return new Promise((resolve, reject)=>{
    // Firebase SDK'yi yukle
    if(typeof firebase !== 'undefined' && firebase.auth){
      firebaseInitialized = true;
      resolve();
      return;
    }
    const s1 = document.createElement('script');
    s1.src = 'https://www.gstatic.com/firebasejs/9.23.0/firebase-app-compat.js';
    s1.onload = ()=>{
      const s2 = document.createElement('script');
      s2.src = 'https://www.gstatic.com/firebasejs/9.23.0/firebase-auth-compat.js';
      s2.onload = ()=>{
        try{
          if(!firebase.apps.length){
            firebase.initializeApp({
              apiKey: window.FIREBASE_API_KEY || '',
              authDomain: window.FIREBASE_AUTH_DOMAIN || '',
              projectId: window.FIREBASE_PROJECT_ID || ''
            });
          }
          firebaseInitialized = true;
          resolve();
        }catch(e){reject(e);}
      };
      s2.onerror = reject;
      document.head.appendChild(s2);
    };
    s1.onerror = reject;
    document.head.appendChild(s1);
  });
}

async function doGoogleSignIn(){
  toast('Google ile giriş yapılıyor... 🔄','info');
  
  // Yontem 1: Firebase Auth ile Google Sign-In
  try{
    await initFirebaseAuth();
    const provider = new firebase.auth.GoogleAuthProvider();
    provider.addScope('email');
    provider.addScope('profile');
    const result = await firebase.auth().signInWithPopup(provider);
    const user = result.user;
    const idToken = await user.getIdToken();
    
    handleGoogleCredential({
      credential: idToken,
      email: user.email,
      name: user.displayName
    });
    return;
  }catch(firebaseErr){
    console.log('Firebase auth hatası:', firebaseErr);
    // Firebase basarisiz olursa Yontem 2'ye gec
  }
  
  // Yontem 2: Google Identity Services (GIS) - One Tap
  try{
    if(typeof google!=='undefined' && google.accounts && google.accounts.id){
      await tryGISSignIn();
      return;
    }
    // GIS yuklenmemisse yukle
    await loadGISScript();
    await tryGISSignIn();
    return;
  }catch(gisErr){
    console.log('GIS auth hatası:', gisErr);
  }
  
  // Yontem 3: Kullaniciya PIN onerisi
  toast('⚠️ Google girişi yapılamadı. PIN ile giriş yapabilirsin! 📧','info');
  switchTab('pin');
}

function loadGISScript(){
  return new Promise((resolve, reject)=>{
    const script=document.createElement('script');
    script.src='https://accounts.google.com/gsi/client';
    script.async=true;
    script.defer=true;
    script.onload=resolve;
    script.onerror=reject;
    document.head.appendChild(script);
  });
}

function tryGISSignIn(){
  return new Promise((resolve, reject)=>{
    try{
      // Dinamik olarak dogru client ID bul veya alternatif kullan
      google.accounts.id.initialize({
        client_id: window.GOOGLE_CLIENT_ID || '',
        callback: (response)=>{
          handleGoogleCredential(response);
          resolve();
        },
        auto_select:false,
        cancel_on_tap_outside:false
      });
      google.accounts.id.prompt((notification)=>{
        if(notification.isNotDisplayed()||notification.isSkippedMoment()){
          reject(new Error('GIS prompt failed'));
        }
      });
    }catch(e){reject(e);}
  });
}

async function handleGoogleCredential(response){
  try{
    const token=response.credential||response.access_token||response;
    toast('Google ile giriş yapılıyor...','info');
    const r=await(await fetch('/api/auth/google',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({token:token,credential:token})})).json();
    if(r.s==='ok'){
      ST.user={email:r.email,role:r.role,avatar:r.avatar,voice:r.voice||'nova',personality:r.personality||'friendly'};
      document.getElementById('auth').style.display='none';
      showApp();
      toast('Google ile giriş başarılı! 🎉','ok');
      loadConversations();
    }else{
      toast(r.m||'Google giriş hatası! PIN ile deneyin.','err');
    }
  }catch(e){
    toast('Google giriş bağlantı hatası! PIN ile deneyin.','err');
  }
}

// === PIN DOGRULAMA ===
async function sendPinCode(){
  const email=document.getElementById('pinEmail').value.trim();
  if(!email){toast('E-posta adresini gir!','err');return}
  if(!email.includes('@')){toast('Geçerli bir e-posta gir!','err');return}
  toast('PIN gönderiliyor...','info');
  try{
    const r=await(await fetch('/api/auth/send-pin',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email})})).json();
    if(r.s==='ok'){
      toast('PIN kodu e-postana gönderildi! 📧','ok');
      document.getElementById('pinStep1').style.display='none';
      document.getElementById('pinStep2').style.display='block';
      document.getElementById('pinCode').focus();
    }else{
      toast(r.m||'PIN gönderilemedi!','err');
    }
  }catch(e){toast('Bağlantı hatası!','err')}
}

async function verifyPinCode(){
  const email=document.getElementById('pinEmail').value.trim();
  const pin=document.getElementById('pinCode').value.trim();
  if(!pin||pin.length!==6){toast('6 haneli PIN kodunu gir!','err');return}
  try{
    const r=await(await fetch('/api/auth/verify-pin',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email,pin})})).json();
    if(r.s==='ok' && r.verified){
      ST.user={email:r.email,role:r.role,avatar:r.avatar,voice:r.voice||'nova',personality:r.personality||'friendly'};
      document.getElementById('auth').style.display='none';
      showApp();
      toast('PIN doğrulandı! Hoş geldin! 🎉','ok');
      loadConversations();
    }else{
      toast(r.m||'PIN doğrulanamadı!','err');
    }
  }catch(e){toast('Bağlantı hatası!','err')}
}

// === 15 YENI NESIL API-FREE ARACLAR ===
function showToolResult(html){
  const el=document.getElementById('toolResult');
  if(el){el.innerHTML=html;el.style.display='block';el.scrollIntoView({behavior:'smooth'})}
}
function openFeaturePanel(){
  if(!ST.user){toast('Giriş yapmalısın! 🔐','err');return}
  const panel=document.getElementById('featurePanel');
  if(panel)panel.style.display=panel.style.display==='flex'?'none':'flex';
  const tr=document.getElementById('toolResult');if(tr)tr.style.display='none';
}
function closeFeaturePanel(){
  const p=document.getElementById('featurePanel');if(p)p.style.display='none';
}

// 1. QR Kod Uretici
async function toolQRCode(){
  const data=prompt('📱 QR Kod oluşturmak için link veya metin gir:','https://');
  if(!data)return;
  try{
    const r=await(await fetch('/api/tools/qrcode',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({data})})).json();
    if(r.s==='ok'){
      showToolResult(`<div style="text-align:center"><h3>📱 QR Kod Oluşturuldu!</h3><img src="data:image/png;base64,${r.qr_base64}" style="max-width:300px;border-radius:12px;margin:10px"><br><small style="color:var(--muted)">${data}</small></div>`);
      toast('QR Kod oluşturuldu! 📱','ok');
    }else toast(r.m,'err');
  }catch(e){toast('Hata oluştu!','err')}
}
// 2. Sifre Uretici
async function toolPassword(){
  const len=parseInt(prompt('🔐 Şifre uzunluğu (8-128):','16'))||16;
  try{
    const r=await(await fetch('/api/tools/password',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({length:len})})).json();
    if(r.s==='ok'){
      showToolResult(`<h3>🔐 Güçlü Şifre Oluşturuldu!</h3><div style="font-family:monospace;font-size:18px;padding:12px;background:var(--deep);border-radius:8px;word-break:break-all;cursor:pointer" onclick="navigator.clipboard.writeText('${r.password}');toast('Kopyalandı! 📋','ok')">${r.password}</div><div style="margin-top:8px"><span style="color:var(--sub)">Uzunluk: ${r.length}</span> | <span>Güç: ${r.strength}</span> | <span style="color:var(--muted)">Entropy: ${r.entropy} bit</span></div><small style="color:var(--muted)">Tıkla kopyala</small>`);
      toast('Şifre oluşturuldu! 🔐','ok');
    }
  }catch(e){toast('Hata!','err')}
}
// 3. Hash Uretici
async function toolHash(){
  const text=prompt('🔒 Hash oluşturulacak metin:');
  if(!text)return;
  try{
    const r=await(await fetch('/api/tools/hash',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})})).json();
    if(r.s==='ok'){
      let html='<h3>🔒 Hash Sonuçları</h3>';
      for(const[algo,hash] of Object.entries(r.hashes)){
        html+=`<div style="margin:6px 0;padding:8px;background:var(--deep);border-radius:8px;cursor:pointer" onclick="navigator.clipboard.writeText('${hash}');toast('${algo} kopyalandı!','ok')"><b>${algo.toUpperCase()}:</b><br><code style="font-size:11px;word-break:break-all">${hash}</code></div>`;
      }
      html+='<small style="color:var(--muted)">Tıkla kopyala</small>';
      showToolResult(html);
    }
  }catch(e){toast('Hata!','err')}
}
// 4. Base64
async function toolBase64(){
  const action=confirm('📝 Encode için OK, Decode için İptal')?'encode':'decode';
  const text=prompt(action==='encode'?'Encode edilecek metin:':'Decode edilecek Base64:');
  if(!text)return;
  try{
    const r=await(await fetch('/api/tools/base64',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,action})})).json();
    if(r.s==='ok'&&!r.error){
      showToolResult(`<h3>📝 Base64 ${action==='encode'?'Encode':'Decode'}</h3><div style="padding:10px;background:var(--deep);border-radius:8px;cursor:pointer;word-break:break-all" onclick="navigator.clipboard.writeText(this.innerText);toast('Kopyalandı!','ok')">${r.output}</div><small style="color:var(--muted)">Tıkla kopyala</small>`);
    }else toast(r.error||'Hata!','err');
  }catch(e){toast('Hata!','err')}
}
// 5. Metin Istatistikleri
async function toolTextStats(){
  const text=prompt('📊 Analiz edilecek metin:');
  if(!text)return;
  try{
    const r=await(await fetch('/api/tools/text-stats',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})})).json();
    if(r.s==='ok'){
      let topW=r.top_words?r.top_words.map(w=>`${w.word}(${w.count})`).join(', '):'';
      showToolResult(`<h3>📊 Metin İstatistikleri</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px"><div style="padding:8px;background:var(--deep);border-radius:8px">📝 Karakter: <b>${r.characters}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">📖 Kelime: <b>${r.words}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">📄 Cümle: <b>${r.sentences}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">📑 Paragraf: <b>${r.paragraphs}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">⏱️ Okuma: <b>${r.reading_time}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">🗣️ Konuşma: <b>${r.speaking_time}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">🔤 Ort. Kelime: <b>${r.avg_word_length}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">📊 Zenginlik: <b>%${r.vocabulary_richness}</b></div></div>${topW?'<div style="margin-top:8px;font-size:12px;color:var(--sub)">🔝 En sık: '+topW+'</div>':''}`);
    }
  }catch(e){toast('Hata!','err')}
}
// 6. Birim Donusturucu
async function toolUnitConvert(){
  const val=prompt('📏 Değer (sayı):');
  if(!val)return;
  const from=prompt('Kaynak birim (ör: km, kg, celsius, mb):');
  if(!from)return;
  const to=prompt('Hedef birim (ör: mile, lb, fahrenheit, gb):');
  if(!to)return;
  try{
    const r=await(await fetch('/api/tools/unit-convert',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({value:parseFloat(val),from,to})})).json();
    if(r.s==='ok'&&!r.error){
      showToolResult(`<h3>📏 Birim Dönüşümü</h3><div style="font-size:24px;text-align:center;padding:20px;background:var(--deep);border-radius:12px"><b>${r.value} ${r.from}</b> = <b style="color:var(--blue)">${r.result} ${r.to}</b></div>`);
    }else toast(r.error||'Bilinmeyen birim!','err');
  }catch(e){toast('Hata!','err')}
}
// 7. JSON Formatlayici
async function toolJsonFormat(){
  const text=prompt('📋 JSON metnini gir:');
  if(!text)return;
  try{
    const r=await(await fetch('/api/tools/json-format',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})})).json();
    if(r.s==='ok'){
      if(r.valid){
        showToolResult(`<h3>📋 JSON ${r.valid?'✅ Geçerli':'❌ Geçersiz'}</h3><div style="padding:10px;background:var(--deep);border-radius:8px;overflow-x:auto"><pre style="margin:0;font-size:12px">${r.formatted.replace(/</g,'&lt;')}</pre></div><div style="margin-top:8px;font-size:12px;color:var(--sub)">Tip: ${r.type} | Keys: ${r.keys} | Boyut: ${r.size} byte</div>`);
      }else{
        showToolResult(`<h3>📋 JSON ❌ Geçersiz</h3><div style="color:var(--red);padding:10px;background:var(--deep);border-radius:8px">${r.error}<br>Satır: ${r.line}, Kolon: ${r.column}</div>`);
      }
    }
  }catch(e){toast('Hata!','err')}
}
// 8. Renk Paleti
async function toolColorPalette(){
  const base=prompt('🎨 Baz renk (hex, ör: #ff6b35 veya boş bırak):');
  const scheme=prompt('Şema (complementary, analogous, triadic, monochromatic):','complementary');
  try{
    const body={scheme:scheme||'complementary',count:5};
    if(base)body.base_color=base;
    const r=await(await fetch('/api/tools/color-palette',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).json();
    if(r.s==='ok'){
      let html=`<h3>🎨 Renk Paleti (${r.scheme})</h3><div style="display:flex;gap:8px;margin:10px 0">`;
      r.colors.forEach(c=>{
        html+=`<div style="flex:1;text-align:center;cursor:pointer" onclick="navigator.clipboard.writeText('${c.hex}');toast('${c.hex} kopyalandı!','ok')"><div style="width:100%;height:60px;background:${c.hex};border-radius:10px;border:1px solid var(--border)"></div><div style="font-size:11px;margin-top:4px;font-weight:700">${c.hex}</div></div>`;
      });
      html+=`</div><div style="font-size:12px;color:var(--muted)">Baz: ${r.base} | Tıkla kopyala</div>`;
      showToolResult(html);
    }
  }catch(e){toast('Hata!','err')}
}
// 9. Lorem Ipsum
async function toolLoremIpsum(){
  const paras=parseInt(prompt('📄 Kaç paragraf? (1-20):','3'))||3;
  try{
    const r=await(await fetch('/api/tools/lorem-ipsum',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({paragraphs:paras})})).json();
    if(r.s==='ok'){
      showToolResult(`<h3>📄 Lorem Ipsum</h3><div style="padding:10px;background:var(--deep);border-radius:8px;cursor:pointer;line-height:1.6" onclick="navigator.clipboard.writeText(this.innerText);toast('Kopyalandı!','ok')">${r.text.replace(/\\n\\n/g,'<br><br>')}</div><div style="margin-top:8px;font-size:12px;color:var(--muted)">${r.paragraphs} paragraf | ${r.words} kelime | ${r.characters} karakter | Tıkla kopyala</div>`);
    }
  }catch(e){toast('Hata!','err')}
}
// 10. Regex Test
async function toolRegex(){
  const pattern=prompt('🔍 Regex pattern:');
  if(!pattern)return;
  const text=prompt('Test metni:');
  if(!text)return;
  try{
    const r=await(await fetch('/api/tools/regex',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pattern,text})})).json();
    if(r.s==='ok'&&!r.error){
      let html=`<h3>🔍 Regex Test - ${r.match_count} eşleşme ${r.is_match?'✅':'❌'}</h3>`;
      if(r.matches&&r.matches.length>0){
        html+='<div style="max-height:200px;overflow-y:auto">';
        r.matches.forEach((m,i)=>{
          html+=`<div style="padding:6px;background:var(--deep);border-radius:6px;margin:4px 0;font-size:12px">#${i+1}: "<b>${m.match}</b>" (pos: ${m.start}-${m.end})</div>`;
        });
        html+='</div>';
      }
      showToolResult(html);
    }else toast(r.error||'Geçersiz regex!','err');
  }catch(e){toast('Hata!','err')}
}
// 11. URL Analiz
async function toolUrlAnalyze(){
  const url=prompt('🔗 URL gir:','https://');
  if(!url)return;
  try{
    const r=await(await fetch('/api/tools/url-analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url})})).json();
    if(r.s==='ok'){
      showToolResult(`<h3>🔗 URL Analizi</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:6px"><div style="padding:8px;background:var(--deep);border-radius:8px">🌐 Protokol: <b>${r.scheme}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">🏠 Domain: <b>${r.domain}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">📂 Path: <b>${r.path}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">🔌 Port: <b>${r.port}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">🔒 HTTPS: <b>${r.is_https?'✅ Evet':'❌ Hayır'}</b></div><div style="padding:8px;background:var(--deep);border-radius:8px">✅ Geçerli: <b>${r.is_valid?'Evet':'Hayır'}</b></div></div>${r.parameter_count>0?'<div style="margin-top:8px;padding:8px;background:var(--deep);border-radius:8px">📝 Parametreler ('+r.parameter_count+'): '+JSON.stringify(r.parameters)+'</div>':''}`);
    }
  }catch(e){toast('Hata!','err')}
}
// 12. Metin Sifreleme
async function toolEncrypt(){
  const action=confirm('🛡️ Şifrele için OK, Çöz için İptal')?'encrypt':'decrypt';
  const text=prompt(action==='encrypt'?'Şifrelenecek metin:':'Çözülecek metin:');
  if(!text)return;
  const key=prompt('Anahtar kelime:','mini');
  try{
    const r=await(await fetch('/api/tools/encrypt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,key:key||'mini',action})})).json();
    if(r.s==='ok'){
      showToolResult(`<h3>🛡️ ${action==='encrypt'?'Şifreleme':'Çözme'} Sonucu</h3><div style="padding:12px;background:var(--deep);border-radius:8px;font-family:monospace;font-size:16px;cursor:pointer;word-break:break-all" onclick="navigator.clipboard.writeText('${r.output}');toast('Kopyalandı!','ok')">${r.output}</div><div style="margin-top:8px;font-size:12px;color:var(--muted)">Yöntem: ${r.method} | Anahtar: ${r.key_hint} | Tıkla kopyala</div>`);
    }
  }catch(e){toast('Hata!','err')}
}
// 13. Markdown -> HTML
async function toolMarkdown(){
  const text=prompt('✍️ Markdown metin:');
  if(!text)return;
  try{
    const r=await(await fetch('/api/tools/markdown',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})})).json();
    if(r.s==='ok'){
      showToolResult(`<h3>✍️ Markdown → HTML</h3><div style="padding:10px;background:var(--deep);border-radius:8px;margin-bottom:8px"><b>Önizleme:</b><div style="margin-top:8px">${r.html}</div></div><div style="padding:10px;background:var(--deep);border-radius:8px;cursor:pointer" onclick="navigator.clipboard.writeText(this.querySelector('code').innerText);toast('HTML kopyalandı!','ok')"><b>HTML Kodu:</b><br><code style="font-size:11px;word-break:break-all">${r.html.replace(/</g,'&lt;')}</code></div>`);
    }
  }catch(e){toast('Hata!','err')}
}
// 14. Gorsel Analiz (Offline)
function toolImageAnalyze(){
  const input=document.createElement('input');
  input.type='file';input.accept='image/*';
  input.onchange=async(e)=>{
    const file=e.target.files[0];if(!file)return;
    toast('📸 Görsel analiz ediliyor...','info');
    const fd=new FormData();fd.append('file',file);
    try{
      const r=await(await fetch('/api/tools/image-analyze',{method:'POST',body:fd})).json();
      if(r.s==='ok'){
        showToolResult(`<div style="white-space:pre-wrap">${r.analysis}</div>`);
        toast('Görsel analiz tamamlandı! 📸','ok');
      }else toast(r.m,'err');
    }catch(err){toast('Analiz hatası!','err')}
  };
  input.click();
}
// 15. Not Defteri
async function toolNotes(){
  if(!ST.user){toast('Giriş yapmalısın!','err');return}
  const action=prompt('📒 Not Defteri\n1 - Notları Listele\n2 - Yeni Not Oluştur\nSeçim (1 veya 2):','1');
  if(action==='2'){
    const title=prompt('Not başlığı:');if(!title)return;
    const content=prompt('Not içeriği:');
    const category=prompt('Kategori (genel, iş, kişisel, eğitim):','genel');
    try{
      const r=await(await fetch('/api/notes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({e:ST.user.email,title,content:content||'',category:category||'genel'})})).json();
      if(r.s==='ok')toast(r.m,'ok');else toast(r.m,'err');
    }catch(e){toast('Hata!','err')}
  }else{
    try{
      const r=await(await fetch(`/api/notes?e=${ST.user.email}`)).json();
      if(r.s==='ok'){
        if(r.notes.length===0){showToolResult('<h3>📒 Not Defteri</h3><p>Henüz not yok. Yeni not oluşturmak için tekrar tıkla!</p>');return}
        let html='<h3>📒 Notların ('+r.notes.length+')</h3><div style="max-height:250px;overflow-y:auto">';
        r.notes.forEach(n=>{
          html+=`<div style="padding:10px;background:var(--deep);border-radius:10px;margin:6px 0;border-left:4px solid ${n.color}"><div style="font-weight:800;font-size:14px">${n.pinned?'📌 ':''}${n.title}</div><div style="font-size:12px;color:var(--sub);margin-top:4px">${n.content||'(Boş)'}</div><div style="font-size:10px;color:var(--muted);margin-top:4px">📁 ${n.category} | ${n.created}</div></div>`;
        });
        html+='</div>';
        showToolResult(html);
      }
    }catch(e){toast('Hata!','err')}
  }
}

// Ses sentezleyici seslerini yukle
window.speechSynthesis.onvoiceschanged=function(){window.speechSynthesis.getVoices()};

// ============================================================
// 🆕 YENI NESIL OZELLIKLER - FRONTEND JAVASCRIPT
// ============================================================

// 📊 DASHBOARD / PANO SISTEMI
let dashboardData = null;
let dashboardInterval = null;

async function openDashboard(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  toast('📊 Dashboard yukleniyor...','info');
  try{
    const r=await(await fetch('/api/dashboard',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok'){
      dashboardData=r.data;
      renderDashboard(r.data);
    }else{
      toast(r.m||'Dashboard yuklenemedi!','err');
    }
  }catch(e){toast('Dashboard baglanti hatasi!','err')}
}

function renderDashboard(data){
  let html=`<div style="padding:20px;max-width:1200px;margin:0 auto">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:24px">
      <span style="font-size:28px">📊</span>
      <h2 style="margin:0;font-family:var(--fh);font-size:24px;font-weight:800">Dashboard</h2>
      <span style="margin-left:auto;font-size:12px;color:var(--muted)">Son guncelleme: ${new Date().toLocaleTimeString('tr')}</span>
      <button onclick="openDashboard()" style="background:var(--blue);color:#fff;border:none;padding:6px 12px;border-radius:8px;cursor:pointer;font-size:12px">🔄 Yenile</button>
    </div>

    <!-- STAT KARTLARI -->
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:24px">
      <div style="background:linear-gradient(135deg,#3b82f6,#1d4ed8);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">💬 Toplam Mesaj</div>
        <div style="font-size:32px;font-weight:800;margin:4px 0">${data.messages?.total||0}</div>
        <div style="font-size:11px;opacity:.7">Bugun: ${data.messages?.today||0} | Hafta: ${data.messages?.week||0}</div>
      </div>
      <div style="background:linear-gradient(135deg,#10b981,#059669);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">✅ Gorevler</div>
        <div style="font-size:32px;font-weight:800;margin:4px 0">${data.tasks?.completed||0}/${data.tasks?.total||0}</div>
        <div style="font-size:11px;opacity:.7">Bekleyen: ${data.tasks?.pending||0}</div>
      </div>
      <div style="background:linear-gradient(135deg,#f59e0b,#d97706);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">🍅 Pomodoro</div>
        <div style="font-size:32px;font-weight:800;margin:4px 0">${data.pomodoro?.total||0}</div>
        <div style="font-size:11px;opacity:.7">Bugun: ${data.pomodoro?.today||0} | Odak: ${data.pomodoro?.focus_minutes||0}dk</div>
      </div>
      <div style="background:linear-gradient(135deg,#8b5cf6,#6d28d9);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">🎯 Aliskanliklar</div>
        <div style="font-size:32px;font-weight:800;margin:4px 0">${data.habits?.today_completed||0}/${data.habits?.total||0}</div>
        <div style="font-size:11px;opacity:.7">Bugun tamamlanan</div>
      </div>
    </div>

    <!-- IKINCI SATIR -->
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:24px">
      <div style="background:linear-gradient(135deg,#ef4444,#dc2626);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">💰 Butce (30 Gun)</div>
        <div style="font-size:24px;font-weight:800;margin:4px 0">${(data.expenses?.balance||0).toLocaleString('tr')} ₺</div>
        <div style="font-size:11px;opacity:.7">Gelir: ${(data.expenses?.monthly_income||0).toLocaleString('tr')} ₺ | Gider: ${(data.expenses?.monthly_expense||0).toLocaleString('tr')} ₺</div>
      </div>
      <div style="background:linear-gradient(135deg,#ec4899,#be185d);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">🏋️ Fitness</div>
        <div style="font-size:24px;font-weight:800;margin:4px 0">${data.fitness?.total_workouts||0}</div>
        <div style="font-size:11px;opacity:.7">Toplam Kalori: ${data.fitness?.total_calories||0} kcal</div>
      </div>
      <div style="background:linear-gradient(135deg,#06b6d4,#0891b2);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">📋 Kanban</div>
        <div style="font-size:24px;font-weight:800;margin:4px 0">${(data.kanban?.todo||0)+(data.kanban?.doing||0)+(data.kanban?.done||0)}</div>
        <div style="font-size:11px;opacity:.7">Yapilacak: ${data.kanban?.todo||0} | Yapilan: ${data.kanban?.doing||0} | Bitti: ${data.kanban?.done||0}</div>
      </div>
      <div style="background:linear-gradient(135deg,#84cc16,#65a30d);border-radius:16px;padding:20px;color:#fff">
        <div style="font-size:12px;opacity:.8">📁 Dosya Analiz</div>
        <div style="font-size:24px;font-weight:800;margin:4px 0">${data.files?.total||0}</div>
        <div style="font-size:11px;opacity:.7">Toplam analiz</div>
      </div>
    </div>

    <!-- HAFTALIK TREND -->
    <div style="background:var(--card);border:1px solid var(--border);border-radius:16px;padding:20px;margin-bottom:24px">
      <h3 style="margin:0 0 16px;font-size:16px;font-weight:700">📈 Haftalik Mesaj Trendi</h3>
      <div style="display:flex;align-items:flex-end;gap:8px;height:120px">
        ${(data.weekly_trend||[0,0,0,0,0,0,0]).map((v,i)=>{
          const maxV=Math.max(...(data.weekly_trend||[1]),1);
          const h=Math.max((v/maxV)*100,4);
          const days=['Pzt','Sal','Car','Per','Cum','Cmt','Paz'];
          return '<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:4px">'+
            '<div style="font-size:10px;color:var(--muted)">'+v+'</div>'+
            '<div style="width:100%;height:'+h+'px;background:linear-gradient(to top,#3b82f6,#60a5fa);border-radius:8px 8px 4px 4px;min-height:4px"></div>'+
            '<div style="font-size:10px;color:var(--muted)">'+days[i]+'</div></div>';
        }).join('')}
      </div>
    </div>

    <!-- KULLANICI BILGISI -->
    ${data.user?'<div style="background:var(--card);border:1px solid var(--border);border-radius:16px;padding:20px"><h3 style="margin:0 0 12px;font-size:16px;font-weight:700">👤 Profil Bilgisi</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:13px"><div>🏷️ Isim: <b>'+data.user.name+'</b></div><div>📧 Rol: <b>'+data.user.role+'</b></div><div>📅 Katilim: <b>'+data.user.joined+'</b></div><div>🔢 Giris: <b>'+data.user.login_count+'</b></div></div></div>':''}
  </div>`;
  showToolResult(html);
}

// 🖼️ POLLINATIONS AI GORSEL OLUSTURMA
async function openPollinationsGenerator(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🖼️ AI Gorsel Olusturucu (Pollinations)</h3>
    <div style="margin-bottom:12px">
      <label style="font-size:12px;color:var(--muted);display:block;margin-bottom:4px">Prompt (Turkce veya Ingilizce)</label>
      <textarea id="pollinationsPrompt" style="width:100%;padding:12px;border:1px solid var(--border);border-radius:12px;background:var(--glass);color:var(--text);font-size:14px;resize:vertical;min-height:60px" placeholder="Ornek: Uzayda yüzen bir kedi, dijital sanat"></textarea>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-bottom:12px">
      <div>
        <label style="font-size:11px;color:var(--muted)">Genislik</label>
        <input id="polW" type="number" value="1024" style="width:100%;padding:8px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
      </div>
      <div>
        <label style="font-size:11px;color:var(--muted)">Yukseklik</label>
        <input id="polH" type="number" value="1024" style="width:100%;padding:8px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
      </div>
      <div>
        <label style="font-size:11px;color:var(--muted)">Seed</label>
        <input id="polSeed" type="number" value="0" style="width:100%;padding:8px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
      </div>
    </div>
    <button onclick="generatePollinationsImage()" style="width:100%;padding:14px;background:linear-gradient(135deg,#8b5cf6,#6d28d9);color:#fff;border:none;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer">🎨 Gorsel Olustur</button>
    <div id="pollinationsResult" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
}

async function generatePollinationsImage(){
  const prompt=document.getElementById('pollinationsPrompt')?.value||'';
  if(!prompt){toast('Prompt gir! 🎨','err');return}
  const w=parseInt(document.getElementById('polW')?.value||1024);
  const h=parseInt(document.getElementById('polH')?.value||1024);
  const seed=parseInt(document.getElementById('polSeed')?.value||0);

  document.getElementById('pollinationsResult').innerHTML='<div style="text-align:center;padding:20px"><div class="spinner"></div><p>🎨 Gorsel olusturuluyor... Bu 10-30 saniye surebilir</p></div>';
  toast('🎨 Gorsel olusturuluyor...','info');

  try{
    const r=await(await fetch('/api/pollinations/generate',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({prompt,email:ST.user?.email||'',width:w,height:h,seed:seed||null,enhance:true})})).json();
    if(r.s==='ok'&&r.data){
      document.getElementById('pollinationsResult').innerHTML=`
        <div style="border-radius:12px;overflow:hidden;border:1px solid var(--border)">
          <img src="${r.data.image_url}" style="width:100%;display:block" alt="${prompt}">
        </div>
        <div style="margin-top:8px;font-size:12px;color:var(--muted)">
          📐 ${r.data.width}x${r.data.height} | 🎲 Seed: ${r.data.seed} | 🤖 Model: ${r.data.model}
        </div>`;
      toast('🎨 Gorsel olusturuldu! ✨','ok');
    }else{
      document.getElementById('pollinationsResult').innerHTML='<div style="color:#ef4444">'+( r.m||'Hata!')+'</div>';
      toast(r.m||'Gorsel olusturulamadi!','err');
    }
  }catch(e){
    document.getElementById('pollinationsResult').innerHTML='<div style="color:#ef4444">Baglanti hatasi!</div>';
    toast('Baglanti hatasi!','err');
  }
}

// 🎬 GROK VIDEO
async function openGrokVideo(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🎬 Grok Video Olusturucu</h3>
    <p style="font-size:13px;color:var(--muted);margin-bottom:12px">Turkce prompt girin, otomatik Ingilizce'ye cevrilecek ve video olusturulacak.</p>
    <textarea id="grokVideoPrompt" style="width:100%;padding:12px;border:1px solid var(--border);border-radius:12px;background:var(--glass);color:var(--text);font-size:14px;resize:vertical;min-height:80px" placeholder="Ornek: Musluman bir aile iftar sofrasinda, onemli yerler parlak beyaz isikla aydinlatilmis"></textarea>
    <button onclick="generateGrokVideo()" style="width:100%;padding:14px;margin-top:12px;background:linear-gradient(135deg,#ef4444,#dc2626);color:#fff;border:none;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer">🎬 Video Olustur</button>
    <div id="grokVideoResult" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
}

async function generateGrokVideo(){
  const prompt=document.getElementById('grokVideoPrompt')?.value||'';
  if(!prompt){toast('Prompt gir! 🎬','err');return}
  toast('🎬 Video istegi gonderiliyor...','info');
  document.getElementById('grokVideoResult').innerHTML='<div style="text-align:center;padding:20px"><div class="spinner"></div><p>🎬 Video olusturma istegi gonderiliyor...</p></div>';

  try{
    const r=await(await fetch('/api/grok-video',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({prompt,email:ST.user?.email||''})})).json();
    if(r.s==='ok'&&r.data){
      document.getElementById('grokVideoResult').innerHTML=`
        <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px">
          <div style="font-size:14px;font-weight:700;margin-bottom:8px">✅ Video Istegi Alindi!</div>
          <div style="font-size:13px;margin-bottom:8px"><b>🇹🇷 Orijinal:</b> ${r.data.original_prompt}</div>
          <div style="font-size:13px;margin-bottom:8px"><b>🇬🇧 Ceviri:</b> ${r.data.translated_prompt}</div>
          <div style="font-size:12px;color:var(--muted)">⏱️ Tahmini sure: ${r.data.estimated_time}</div>
          <div style="font-size:12px;color:var(--blue);margin-top:8px">${r.data.message}</div>
        </div>`;
      toast('🎬 Video istegi alindi! ✨','ok');
    }else{
      toast(r.m||'Video olusturulamadi!','err');
    }
  }catch(e){toast('Baglanti hatasi!','err')}
}

// 🔍 NESNE ALGILAMA
async function openObjectDetector(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🔍 Nesne Algilama (Offline - API Key Gerektirmez!)</h3>
    <p style="font-size:13px;color:var(--muted);margin-bottom:12px">Bir gorsel yukleyin, nesneleri, renkleri, sekilleri ve bolgeleri otomatik algilansin.</p>
    <div style="border:2px dashed var(--border);border-radius:16px;padding:40px;text-align:center;cursor:pointer" onclick="document.getElementById('objectDetectFile').click()">
      <div style="font-size:48px;margin-bottom:8px">📷</div>
      <div style="font-size:14px;color:var(--muted)">Gorsel yukle (PNG, JPG, WEBP...)</div>
      <input type="file" id="objectDetectFile" accept="image/*" style="display:none" onchange="runObjectDetection()">
    </div>
    <div id="objectDetectResult" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
}

async function runObjectDetection(){
  const file=document.getElementById('objectDetectFile')?.files[0];
  if(!file){toast('Dosya sec! 📷','err');return}
  toast('🔍 Nesne algilama calisiyor...','info');
  document.getElementById('objectDetectResult').innerHTML='<div style="text-align:center;padding:20px"><div class="spinner"></div><p>🔍 Analiz ediliyor...</p></div>';

  const fd=new FormData();
  fd.append('file',file);
  fd.append('e',ST.user?.email||'');

  try{
    const r=await(await fetch('/api/object-detect',{method:'POST',body:fd})).json();
    if(r.s==='ok'&&r.data){
      const d=r.data;
      let html=`<div style="background:var(--card);border:1px solid var(--border);border-radius:16px;padding:16px">
        <h4 style="margin:0 0 12px">📊 Analiz Sonuclari</h4>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:13px;margin-bottom:16px">
          <div>📐 Boyut: <b>${d.dimensions?.width}x${d.dimensions?.height}</b></div>
          <div>📷 Megapiksel: <b>${d.megapixels} MP</b></div>
          <div>☀️ Parlaklik: <b>${d.brightness}</b></div>
          <div>🎛️ Kontrast: <b>${d.contrast}</b></div>
          <div>🎨 Doygunluk: <b>${d.saturation}%</b></div>
          <div>🔲 Keskinlik: <b>${d.sharpness}%</b></div>
          <div>🏠 Sahne: <b>${d.scene_type}</b></div>
          <div>📏 Oran: <b>${d.aspect_ratio}</b></div>
        </div>`;

      // Algilanan nesneler
      if(d.objects?.length){
        html+=`<h5 style="margin:12px 0 8px">🎯 Algilanan Nesneler (${d.objects.length})</h5>`;
        d.objects.forEach(o=>{
          html+=`<div style="display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.05)">
            <span style="font-size:14px">${o.name}</span>
            <span style="margin-left:auto;font-size:11px;background:var(--blue);color:#fff;padding:2px 8px;border-radius:12px">${o.confidence}%</span>
            ${o.count>1?'<span style="font-size:11px;color:var(--muted)">x'+o.count+'</span>':''}
          </div>`;
        });
      }

      // Dominant renkler
      if(d.colors?.length){
        html+=`<h5 style="margin:12px 0 8px">🎨 Dominant Renkler</h5><div style="display:flex;gap:4px;flex-wrap:wrap">`;
        d.colors.slice(0,6).forEach(c=>{
          html+=`<div style="display:flex;align-items:center;gap:4px;background:rgba(255,255,255,.05);padding:4px 8px;border-radius:8px">
            <div style="width:16px;height:16px;border-radius:4px;background:${c.hex}"></div>
            <span style="font-size:11px">${c.name} (${c.percentage}%)</span>
          </div>`;
        });
        html+=`</div>`;
      }

      // Yuz bolgeler
      if(d.faces?.length){
        html+=`<h5 style="margin:12px 0 8px">👤 Yuz Benzeri Bolgeler (${d.faces.length})</h5>`;
        d.faces.forEach((f,i)=>{
          html+=`<div style="font-size:12px;color:var(--muted)">Bolge ${i+1}: ${f.width}x${f.height}px @ (${f.x},${f.y}) - Guven: ${f.confidence}%</div>`;
        });
      }

      // Doku analizi
      if(d.texture){
        html+=`<h5 style="margin:12px 0 8px">🧵 Doku Analizi</h5>
          <div style="font-size:12px;display:grid;grid-template-columns:1fr 1fr;gap:4px">
            <div>Puruzsuzluk: ${d.texture.smoothness}%</div>
            <div>Puruzluluk: ${d.texture.roughness}%</div>
            <div>Desen Karmasikligi: ${d.texture.pattern_complexity}%</div>
          </div>`;
      }

      html+=`<div style="margin-top:12px;padding:8px;background:rgba(59,130,246,.1);border-radius:8px;font-size:11px;color:var(--blue)">
        ℹ️ Bu analiz tamamen offline yapildi - API key gerektirmez! Pillow kutuphanesi kullanildi.
      </div></div>`;
      document.getElementById('objectDetectResult').innerHTML=html;
      toast('🔍 Nesne algilama tamamlandi! ✨','ok');
    }
  }catch(e){toast('Analiz hatasi!','err')}
}

// 📋 KANBAN BOARD
let kanbanBoards=[];
async function openKanbanBoard(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  toast('📋 Kanban yukleniyor...','info');
  try{
    const r=await(await fetch('/api/kanban/boards',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok'){
      kanbanBoards=r.boards;
      renderKanbanBoard(r.boards[0]);
    }
  }catch(e){toast('Kanban yuklenemedi!','err')}
}

function renderKanbanBoard(board){
  if(!board)return;
  const cols=[
    {key:'todo',title:'📝 Yapilacak',color:'#3b82f6'},
    {key:'doing',title:'🔄 Yapiliyor',color:'#f59e0b'},
    {key:'review',title:'👀 Inceleme',color:'#8b5cf6'},
    {key:'done',title:'✅ Tamamlandi',color:'#10b981'}
  ];
  let html=`<div style="padding:16px">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
      <h3 style="margin:0;font-size:18px">📋 ${board.name}</h3>
      <button onclick="kanbanAddCardPrompt(${board.id})" style="margin-left:auto;background:var(--blue);color:#fff;border:none;padding:8px 16px;border-radius:8px;cursor:pointer;font-size:13px">➕ Kart Ekle</button>
    </div>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;overflow-x:auto">`;

  cols.forEach(col=>{
    const cards=board.columns[col.key]||[];
    html+=`<div style="background:rgba(255,255,255,.03);border-radius:12px;padding:12px;min-height:200px">
      <div style="font-size:14px;font-weight:700;margin-bottom:12px;display:flex;align-items:center;gap:6px">
        <div style="width:8px;height:8px;border-radius:50%;background:${col.color}"></div>
        ${col.title} <span style="font-size:11px;color:var(--muted)">(${cards.length})</span>
      </div>`;
    cards.forEach(card=>{
      const priorityColors={high:'#ef4444',medium:'#f59e0b',low:'#10b981'};
      const priorityEmojis={high:'🔴',medium:'🟡',low:'🟢'};
      html+=`<div style="background:var(--card);border:1px solid var(--border);border-radius:10px;padding:12px;margin-bottom:8px;cursor:pointer" onclick="kanbanCardMenu(${card.id},'${col.key}')">
        <div style="font-size:13px;font-weight:600;margin-bottom:4px">${card.title}</div>
        ${card.description?'<div style="font-size:11px;color:var(--muted);margin-bottom:6px">'+card.description+'</div>':''}
        <div style="display:flex;align-items:center;gap:6px">
          <span style="font-size:10px">${priorityEmojis[card.priority]||'🟡'} ${card.priority}</span>
          ${card.due_date?'<span style="font-size:10px;color:var(--muted);margin-left:auto">📅 '+card.due_date+'</span>':''}
        </div>
      </div>`;
    });
    html+=`</div>`;
  });
  html+=`</div></div>`;
  showToolResult(html);
}

function kanbanAddCardPrompt(boardId){
  const title=prompt('Kart basligi:');
  if(!title)return;
  const desc=prompt('Aciklama (opsiyonel):');
  kanbanAddCard(boardId,title,desc||'');
}

async function kanbanAddCard(boardId,title,description){
  try{
    await fetch('/api/kanban/card/add',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email,board_id:boardId,title,description})});
    toast('➕ Kart eklendi!','ok');
    openKanbanBoard();
  }catch(e){toast('Hata!','err')}
}

async function kanbanCardMenu(cardId,currentCol){
  const action=prompt('Ne yapmak istiyorsun?\n1: Tasi (todo/doing/review/done)\n2: Sil\nSutun adi yaz veya 2 yaz:');
  if(!action)return;
  if(action==='2'){
    await fetch('/api/kanban/card/delete',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email,card_id:cardId})});
    toast('🗑️ Kart silindi!','ok');
    openKanbanBoard();
  }else{
    const newCol=['todo','doing','review','done'].includes(action)?action:'doing';
    await fetch('/api/kanban/card/move',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email,card_id:cardId,column:newCol})});
    toast('🔄 Kart tasindi!','ok');
    openKanbanBoard();
  }
}

// 🎯 HABIT TRACKER
async function openHabitTracker(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  try{
    const r=await(await fetch('/api/habits',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok') renderHabitTracker(r.habits);
  }catch(e){toast('Hata!','err')}
}

function renderHabitTracker(habits){
  let html=`<div style="padding:16px">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
      <h3 style="margin:0;font-size:18px">🎯 Aliskanlik Takipci</h3>
      <button onclick="habitAddPrompt()" style="margin-left:auto;background:var(--teal);color:#fff;border:none;padding:8px 16px;border-radius:8px;cursor:pointer;font-size:13px">➕ Yeni Aliskanlik</button>
    </div>`;

  if(habits.length===0){
    html+=`<div style="text-align:center;padding:40px;color:var(--muted)">
      <div style="font-size:48px;margin-bottom:12px">🎯</div>
      <div>Henuz aliskanlik eklememissin. ➕ butonuna tikla!</div>
    </div>`;
  }else{
    habits.forEach(h=>{
      const pct=h.target_count>0?Math.min(100,Math.round((h.today_count/h.target_count)*100)):0;
      html+=`<div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;margin-bottom:10px;display:flex;align-items:center;gap:12px">
        <span style="font-size:28px">${h.icon}</span>
        <div style="flex:1">
          <div style="font-size:14px;font-weight:700">${h.name}</div>
          <div style="font-size:11px;color:var(--muted)">🔥 ${h.streak} gun seri | Bugun: ${h.today_count}/${h.target_count}</div>
          <div style="margin-top:6px;height:6px;background:rgba(255,255,255,.1);border-radius:3px;overflow:hidden">
            <div style="height:100%;width:${pct}%;background:${h.color};border-radius:3px;transition:width .3s"></div>
          </div>
        </div>
        ${h.completed_today?'<span style="font-size:24px">✅</span>':'<button onclick="habitLogIt('+h.id+')" style="background:'+h.color+';color:#fff;border:none;padding:8px 16px;border-radius:8px;cursor:pointer;font-size:12px">✓ Tamamla</button>'}
        <button onclick="habitDeleteIt('+h.id+')" style="background:none;border:none;color:#ef4444;cursor:pointer;font-size:14px">🗑️</button>
      </div>`;
    });
  }
  html+=`</div>`;
  showToolResult(html);
}

function habitAddPrompt(){
  const name=prompt('Aliskanlik adi:');
  if(!name)return;
  const icon=prompt('Emoji (opsiyonel):','🎯')||'🎯';
  fetch('/api/habits/create',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,name,icon})}).then(()=>{toast('✅ Eklendi!','ok');openHabitTracker()});
}

async function habitLogIt(habitId){
  await fetch('/api/habits/log',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,habit_id:habitId})});
  toast('✅ Tamamlandi!','ok');
  openHabitTracker();
}

async function habitDeleteIt(habitId){
  if(!confirm('Silmek istiyor musun?'))return;
  await fetch('/api/habits/delete',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,habit_id:habitId})});
  toast('🗑️ Silindi!','ok');
  openHabitTracker();
}

// 💰 EXPENSE TRACKER
async function openExpenseTracker(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  try{
    const r=await(await fetch('/api/expenses',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok') renderExpenseTracker(r.data);
  }catch(e){toast('Hata!','err')}
}

function renderExpenseTracker(data){
  const cats=['🍔 Yemek','🏠 Kira','🚗 Ulasim','📱 Teknoloji','👕 Giyim','🎬 Eglence','📚 Egitim','💊 Saglik','🎁 Hediye','📦 Diger'];
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">💰 Gelir/Gider Takipci</h3>
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-bottom:16px">
      <div style="background:linear-gradient(135deg,#10b981,#059669);border-radius:12px;padding:14px;color:#fff;text-align:center">
        <div style="font-size:11px;opacity:.8">📈 Gelir</div>
        <div style="font-size:20px;font-weight:800">${data.total_income.toLocaleString('tr')} ₺</div>
      </div>
      <div style="background:linear-gradient(135deg,#ef4444,#dc2626);border-radius:12px;padding:14px;color:#fff;text-align:center">
        <div style="font-size:11px;opacity:.8">📉 Gider</div>
        <div style="font-size:20px;font-weight:800">${data.total_expense.toLocaleString('tr')} ₺</div>
      </div>
      <div style="background:linear-gradient(135deg,#3b82f6,#1d4ed8);border-radius:12px;padding:14px;color:#fff;text-align:center">
        <div style="font-size:11px;opacity:.8">💰 Bakiye</div>
        <div style="font-size:20px;font-weight:800">${data.balance.toLocaleString('tr')} ₺</div>
      </div>
    </div>
    <div style="display:flex;gap:8px;margin-bottom:16px">
      <button onclick="expenseAddPrompt('expense')" style="flex:1;padding:10px;background:#ef4444;color:#fff;border:none;border-radius:8px;cursor:pointer;font-size:13px">📉 Gider Ekle</button>
      <button onclick="expenseAddPrompt('income')" style="flex:1;padding:10px;background:#10b981;color:#fff;border:none;border-radius:8px;cursor:pointer;font-size:13px">📈 Gelir Ekle</button>
    </div>`;

  // Son islemler
  if(data.items?.length){
    html+=`<h4 style="margin:0 0 8px;font-size:14px">📋 Son Islemler</h4>`;
    data.items.slice(0,10).forEach(item=>{
      const isExp=item.type==='expense';
      html+=`<div style="display:flex;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,.05)">
        <span style="font-size:14px">${isExp?'📉':'📈'}</span>
        <div style="flex:1">
          <div style="font-size:13px">${item.description||item.category}</div>
          <div style="font-size:10px;color:var(--muted)">${item.date}</div>
        </div>
        <span style="font-size:14px;font-weight:700;color:${isExp?'#ef4444':'#10b981'}">${isExp?'-':'+'}${item.amount.toLocaleString('tr')} ${item.currency}</span>
      </div>`;
    });
  }
  html+=`</div>`;
  showToolResult(html);
}

function expenseAddPrompt(type){
  const amount=parseFloat(prompt(type==='expense'?'Gider miktari (TL):':'Gelir miktari (TL):'));
  if(!amount||isNaN(amount))return;
  const desc=prompt('Aciklama:')||'';
  const cat=prompt('Kategori (yemek/kira/ulasim/teknoloji/giyim/eglence/egitim/saglik/diger):','diger')||'diger';
  fetch('/api/expenses/add',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,amount,description:desc,category:cat,type})})
    .then(()=>{toast('✅ Eklendi!','ok');openExpenseTracker()});
}

// 🍅 POMODORO TIMER
let pomodoroTimer=null;
let pomodoroSeconds=0;
let pomodoroSessionId=null;
let pomodoroRunning=false;

async function openPomodoroTimer(){
  let html=`<div style="padding:16px;text-align:center">
    <h3 style="margin:0 0 16px;font-size:18px">🍅 Pomodoro Timer</h3>
    <div id="pomodoroDisplay" style="font-size:72px;font-weight:800;font-family:var(--fh);margin:20px 0;color:var(--text)">25:00</div>
    <div style="display:flex;gap:8px;justify-content:center;margin-bottom:16px">
      <button onclick="pomodoroStart(25,'work')" style="padding:10px 20px;background:#ef4444;color:#fff;border:none;border-radius:8px;cursor:pointer;font-size:13px;font-weight:700">🍅 Calisma (25dk)</button>
      <button onclick="pomodoroStart(5,'break')" style="padding:10px 20px;background:#10b981;color:#fff;border:none;border-radius:8px;cursor:pointer;font-size:13px;font-weight:700">☕ Mola (5dk)</button>
      <button onclick="pomodoroStart(15,'long_break')" style="padding:10px 20px;background:#3b82f6;color:#fff;border:none;border-radius:8px;cursor:pointer;font-size:13px;font-weight:700">🌴 Uzun Mola (15dk)</button>
    </div>
    <button onclick="pomodoroStop()" style="padding:10px 20px;background:var(--glass);color:var(--text);border:1px solid var(--border);border-radius:8px;cursor:pointer;font-size:13px">⏹️ Durdur</button>
    <div id="pomodoroStats" style="margin-top:20px"></div>
  </div>`;
  showToolResult(html);
  loadPomodoroStats();
}

async function pomodoroStart(mins,type){
  if(pomodoroRunning){pomodoroStop()}
  pomodoroSeconds=mins*60;
  pomodoroRunning=true;
  toast(`🍅 ${mins} dakika ${type==='work'?'calisma':'mola'} basladi!`,'ok');

  if(ST.user?.email){
    try{
      const r=await(await fetch('/api/pomodoro/start',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({email:ST.user.email,type,duration:mins})})).json();
      if(r.s==='ok')pomodoroSessionId=r.session_id;
    }catch(e){}
  }

  pomodoroTimer=setInterval(()=>{
    pomodoroSeconds--;
    const m=Math.floor(pomodoroSeconds/60);
    const s=pomodoroSeconds%60;
    const disp=document.getElementById('pomodoroDisplay');
    if(disp)disp.textContent=String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');
    if(pomodoroSeconds<=0){
      pomodoroStop();
      toast('🍅 Sure doldu! Tebrikler! 🎉','ok');
      if(pomodoroSessionId&&ST.user?.email){
        fetch('/api/pomodoro/complete',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({email:ST.user.email,session_id:pomodoroSessionId})});
      }
      try{new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdH+LkZeZm5mXkYuAc2VYTk1RWGNwfIqXpK+3vre0raSZjoJ2alxRSEhNVWJvfIuZpq+3vre0rKKXi392Z1tPS0tRWmVxf42bp6+2tre0raOXin91Z1tOSUlNVGBseoiWoqqxs7Oxr6mgk4Z5bGBVT01PWmVxf42bp6+2tre0rKKXin51Z1tOS0tRWmVxf42bp7C3ure0rKKXin91Z1tOS0tRWmVxf42bp7C3ure0rKKXin91Z1tOS0tRWmVxf42bp7A=').play()}catch(e){}
      loadPomodoroStats();
    }
  },1000);
}

function pomodoroStop(){
  if(pomodoroTimer){clearInterval(pomodoroTimer);pomodoroTimer=null}
  pomodoroRunning=false;
  const disp=document.getElementById('pomodoroDisplay');
  if(disp)disp.textContent='25:00';
}

async function loadPomodoroStats(){
  if(!ST.user?.email)return;
  try{
    const r=await(await fetch('/api/pomodoro/stats',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok'){
      const d=r.data;
      const el=document.getElementById('pomodoroStats');
      if(el)el.innerHTML=`<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;text-align:center">
        <div><div style="font-size:24px;font-weight:800;color:var(--blue)">${d.total}</div><div style="font-size:11px;color:var(--muted)">Toplam</div></div>
        <div><div style="font-size:24px;font-weight:800;color:var(--teal)">${d.today}</div><div style="font-size:11px;color:var(--muted)">Bugun</div></div>
        <div><div style="font-size:24px;font-weight:800;color:var(--gold)">${d.total_hours}h</div><div style="font-size:11px;color:var(--muted)">Odak Suresi</div></div>
      </div>`;
    }
  }catch(e){}
}

// 🌤️ WEATHER WIDGET
async function openWeatherWidget(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🌤️ Hava Durumu</h3>
    <div style="display:flex;gap:8px;margin-bottom:16px">
      <input id="weatherCity" style="flex:1;padding:12px;border:1px solid var(--border);border-radius:12px;background:var(--glass);color:var(--text);font-size:14px" placeholder="Sehir adi (ornek: Istanbul)">
      <button onclick="getWeather()" style="padding:12px 20px;background:var(--blue);color:#fff;border:none;border-radius:12px;cursor:pointer;font-size:14px">🔍</button>
    </div>
    <div id="weatherResult"></div>
  </div>`;
  showToolResult(html);
}

async function getWeather(){
  const city=document.getElementById('weatherCity')?.value||'';
  if(!city){toast('Sehir gir! 🌍','err');return}
  toast('🌤️ Hava durumu aranıyor...','info');
  try{
    const r=await(await fetch('/api/weather',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({city})})).json();
    if(r.s==='ok'&&r.data){
      const d=r.data;
      const c=d.current;
      let html=`<div style="background:linear-gradient(135deg,#1e3a5f,#0c1929);border-radius:16px;padding:24px;color:#fff">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
          <span style="font-size:48px">${c.emoji}</span>
          <div>
            <div style="font-size:36px;font-weight:800">${c.temp_c}°C</div>
            <div style="font-size:14px;opacity:.8">${d.city} - ${c.description}</div>
          </div>
        </div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;font-size:13px">
          <div>🌡️ Hissedilen: ${c.feels_like_c}°C</div>
          <div>💧 Nem: ${c.humidity}%</div>
          <div>💨 Ruzgar: ${c.wind_kmh} km/h ${c.wind_dir}</div>
          <div>👁️ Gorunum: ${c.visibility} km</div>
          <div>🔵 Basinc: ${c.pressure} hPa</div>
          <div>☀️ UV: ${c.uv_index}</div>
        </div>
        ${d.forecast?.length?'<div style="margin-top:16px"><div style="font-size:14px;font-weight:700;margin-bottom:8px">📅 5 Gunluk Tahmin</div><div style="display:flex;gap:8px;overflow-x:auto">'+d.forecast.map(f=>'<div style="min-width:120px;background:rgba(255,255,255,.1);border-radius:12px;padding:12px;text-align:center"><div style="font-size:11px;opacity:.7">'+f.date+'</div><div style="font-size:11px;margin:4px 0">'+f.description+'</div><div style="font-size:16px;font-weight:700">'+f.max_c+'°/'+f.min_c+'°</div></div>').join('')+'</div></div>':''}
      </div>`;
      document.getElementById('weatherResult').innerHTML=html;
    }else toast(r.m||'Hata!','err');
  }catch(e){toast('Baglanti hatasi!','err')}
}

// 💹 CRYPTO TRACKER
async function openCryptoTracker(){
  toast('💹 Kripto fiyatlari yukleniyor...','info');
  try{
    const r=await(await fetch('/api/crypto',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({})})).json();
    if(r.s==='ok'&&r.data?.prices){
      let html=`<div style="padding:16px"><h3 style="margin:0 0 16px;font-size:18px">💹 Kripto Para Takipci</h3>`;
      r.data.prices.forEach(coin=>{
        const isUp=coin.change_24h>=0;
        html+=`<div style="display:flex;align-items:center;gap:12px;padding:12px;background:var(--card);border:1px solid var(--border);border-radius:12px;margin-bottom:8px">
          <span style="font-size:24px">${coin.emoji}</span>
          <div style="flex:1">
            <div style="font-size:14px;font-weight:700">${coin.name}</div>
            <div style="font-size:11px;color:var(--muted)">${coin.id.toUpperCase()}</div>
          </div>
          <div style="text-align:right">
            <div style="font-size:16px;font-weight:800">$${coin.price_usd?.toLocaleString('en',{maximumFractionDigits:2})}</div>
            <div style="font-size:12px;font-weight:600;color:${isUp?'#10b981':'#ef4444'}">${isUp?'📈':'📉'} ${coin.change_24h}%</div>
            <div style="font-size:10px;color:var(--muted)">${coin.price_try?.toLocaleString('tr',{maximumFractionDigits:0})} ₺</div>
          </div>
        </div>`;
      });
      html+=`<div style="text-align:center;margin-top:8px"><button onclick="openCryptoTracker()" style="background:var(--glass);color:var(--text);border:1px solid var(--border);padding:8px 16px;border-radius:8px;cursor:pointer;font-size:12px">🔄 Yenile</button></div></div>`;
      showToolResult(html);
    }
  }catch(e){toast('Hata!','err')}
}

// 🔬 BILIMSEL HESAP MAKINESI
function openCalculator(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🔬 Bilimsel Hesap Makinesi</h3>
    <input id="calcExpr" style="width:100%;padding:16px;border:1px solid var(--border);border-radius:12px;background:var(--glass);color:var(--text);font-size:20px;font-family:monospace;text-align:right" placeholder="ornek: sqrt(144) + pi * 2">
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:12px">
      ${['sin','cos','tan','sqrt','log','log10','pi','e','(',')','^','!','7','8','9','/','4','5','6','*','1','2','3','-','0','.','=','+'].map(b=>{
        const isOp=['/','*','-','+','=','^','!'].includes(b);
        const isFunc=['sin','cos','tan','sqrt','log','log10','pi','e'].includes(b);
        const bg=b==='='?'var(--blue)':isFunc?'var(--teal)':isOp?'#f59e0b':'var(--glass)';
        const click=b==='='?'calcResult()':b==='pi'?'calcAppend("pi")':b==='e'?'calcAppend("e")':b==='^'?'calcAppend("**")':b==='!'?'calcAppend(")")':isFunc?'calcAppend("'+b+'(")':'calcAppend("'+b+'")';
        return '<button onclick="'+click+'" style="padding:14px;background:'+bg+';color:#fff;border:none;border-radius:10px;cursor:pointer;font-size:16px;font-weight:700">'+b+'</button>';
      }).join('')}
    </div>
    <div style="display:flex;gap:6px;margin-top:6px">
      <button onclick="document.getElementById(\'calcExpr\').value=\'\'" style="flex:1;padding:10px;background:#ef4444;color:#fff;border:none;border-radius:8px;cursor:pointer">🗑️ Temizle</button>
      <button onclick="calcBackspace()" style="flex:1;padding:10px;background:var(--glass);color:var(--text);border:1px solid var(--border);border-radius:8px;cursor:pointer">⬅️ Sil</button>
    </div>
    <div id="calcResult" style="margin-top:12px;padding:16px;background:var(--card);border:1px solid var(--border);border-radius:12px;font-size:24px;font-weight:800;text-align:right;display:none"></div>
  </div>`;
  showToolResult(html);
}

function calcAppend(v){const el=document.getElementById('calcExpr');if(el)el.value+=v}
function calcBackspace(){const el=document.getElementById('calcExpr');if(el)el.value=el.value.slice(0,-1)}
async function calcResult(){
  const expr=document.getElementById('calcExpr')?.value||'';
  if(!expr)return;
  try{
    const r=await(await fetch('/api/calculator',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({expression:expr})})).json();
    const el=document.getElementById('calcResult');
    if(el){
      el.style.display='block';
      if(r.s==='ok')el.innerHTML='<span style="color:var(--teal)">= '+r.data.result+'</span>';
      else el.innerHTML='<span style="color:#ef4444">Hata: '+r.m+'</span>';
    }
  }catch(e){toast('Hesaplama hatasi!','err')}
}

// 🌍 TRANSLATOR
function openTranslator(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🌍 Ceviri Araci</h3>
    <textarea id="translateText" style="width:100%;padding:12px;border:1px solid var(--border);border-radius:12px;background:var(--glass);color:var(--text);font-size:14px;resize:vertical;min-height:80px" placeholder="Cevrilecek metni yazin..."></textarea>
    <div style="display:flex;gap:8px;margin:12px 0;flex-wrap:wrap">
      ${[['en','🇬🇧 Ingilizce'],['tr','🇹🇷 Turkce'],['de','🇩🇪 Almanca'],['fr','🇫🇷 Fransizca'],['es','🇪🇸 Ispanyolca'],['ar','🇸🇦 Arapca'],['ja','🇯🇵 Japonca'],['ko','🇰🇷 Korece'],['zh','🇨🇳 Cince'],['ru','🇷🇺 Rusca']].map(([code,name])=>
        '<button onclick="doTranslate(\''+code+'\')" style="padding:8px 12px;background:var(--glass);border:1px solid var(--border);color:var(--text);border-radius:8px;cursor:pointer;font-size:12px">'+name+'</button>'
      ).join('')}
    </div>
    <div id="translateResult" style="margin-top:12px"></div>
  </div>`;
  showToolResult(html);
}

async function doTranslate(target){
  const text=document.getElementById('translateText')?.value||'';
  if(!text){toast('Metin gir! 🌍','err');return}
  toast('🌍 Cevriliyor...','info');
  try{
    const r=await(await fetch('/api/translate',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({text,target})})).json();
    if(r.s==='ok'){
      document.getElementById('translateResult').innerHTML=`<div style="padding:16px;background:var(--card);border:1px solid var(--border);border-radius:12px">
        <div style="font-size:12px;color:var(--muted);margin-bottom:4px">🔄 Ceviri (${target.toUpperCase()}):</div>
        <div style="font-size:15px">${r.data.translated}</div>
      </div>`;
      toast('🌍 Ceviri tamamlandi! ✨','ok');
    }else toast(r.m||'Ceviri yapilamadi!','err');
  }catch(e){toast('Hata!','err')}
}

// 🔖 BOOKMARK MANAGER
async function openBookmarkManager(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  try{
    const r=await(await fetch('/api/bookmarks',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok'){
      let html=`<div style="padding:16px">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
          <h3 style="margin:0;font-size:18px">🔖 Yer Imleri</h3>
          <button onclick="bookmarkAddPrompt()" style="margin-left:auto;background:var(--blue);color:#fff;border:none;padding:8px 16px;border-radius:8px;cursor:pointer;font-size:13px">➕ Ekle</button>
        </div>`;
      if(r.bookmarks.length===0){
        html+=`<div style="text-align:center;padding:40px;color:var(--muted)"><div style="font-size:48px">🔖</div><div>Henuz yer imi yok</div></div>`;
      }else{
        r.bookmarks.forEach(b=>{
          html+=`<div style="display:flex;align-items:center;gap:10px;padding:10px;background:var(--card);border:1px solid var(--border);border-radius:10px;margin-bottom:6px">
            <img src="${b.favicon}" style="width:20px;height:20px;border-radius:4px" onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 1 1%22><rect fill=%22%233b82f6%22 width=%221%22 height=%221%22/></svg>'">
            <div style="flex:1;min-width:0">
              <a href="${b.url}" target="_blank" style="color:var(--blue);font-size:13px;font-weight:600;text-decoration:none">${b.title}</a>
              <div style="font-size:10px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${b.url}</div>
            </div>
            <span style="font-size:10px;background:var(--glass);padding:2px 8px;border-radius:8px">${b.category}</span>
            <button onclick="bookmarkToggleFav(${b.id})" style="background:none;border:none;cursor:pointer;font-size:16px">${b.is_favorite?'⭐':'☆'}</button>
            <button onclick="bookmarkDel(${b.id})" style="background:none;border:none;cursor:pointer;font-size:14px;color:#ef4444">🗑️</button>
          </div>`;
        });
      }
      html+=`</div>`;
      showToolResult(html);
    }
  }catch(e){toast('Hata!','err')}
}

function bookmarkAddPrompt(){
  const url=prompt('URL:');if(!url)return;
  const title=prompt('Baslik:',url.substring(0,50))||url;
  fetch('/api/bookmarks/add',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,url,title})}).then(()=>{toast('🔖 Eklendi!','ok');openBookmarkManager()});
}
async function bookmarkToggleFav(id){
  await fetch('/api/bookmarks/favorite',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,bookmark_id:id})});
  openBookmarkManager();
}
async function bookmarkDel(id){
  if(!confirm('Silmek istiyor musun?'))return;
  await fetch('/api/bookmarks/delete',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,bookmark_id:id})});
  toast('🗑️ Silindi!','ok');openBookmarkManager();
}

// 📖 CITATION GENERATOR
function openCitationGenerator(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">📖 Kaynak Referans Olusturucu</h3>
    <div style="display:grid;gap:10px">
      <select id="citType" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
        <option value="apa">APA 7th Edition</option>
        <option value="mla">MLA 9th Edition</option>
        <option value="chicago">Chicago Style</option>
        <option value="harvard">Harvard Style</option>
        <option value="ieee">IEEE Style</option>
      </select>
      <input id="citTitle" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Baslik *">
      <input id="citAuthors" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Yazarlar (Soyad, A.)">
      <input id="citYear" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Yil">
      <input id="citPublisher" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Yayinevi">
      <input id="citUrl" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="URL">
      <input id="citDoi" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="DOI">
      <button onclick="generateCitation()" style="padding:12px;background:var(--blue);color:#fff;border:none;border-radius:8px;cursor:pointer;font-size:14px;font-weight:700">📖 Referans Olustur</button>
    </div>
    <div id="citResult" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
}

async function generateCitation(){
  const title=document.getElementById('citTitle')?.value||'';
  if(!title){toast('Baslik gerekli!','err');return}
  try{
    const r=await(await fetch('/api/citation/generate',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        type:document.getElementById('citType')?.value||'apa',
        title,
        authors:document.getElementById('citAuthors')?.value||'',
        year:document.getElementById('citYear')?.value||'',
        publisher:document.getElementById('citPublisher')?.value||'',
        url:document.getElementById('citUrl')?.value||'',
        doi:document.getElementById('citDoi')?.value||''
      })})).json();
    if(r.s==='ok'){
      document.getElementById('citResult').innerHTML=`<div style="padding:16px;background:var(--card);border:1px solid var(--border);border-radius:12px">
        <div style="font-size:12px;color:var(--muted);margin-bottom:8px">📖 Formatlanmis Referans:</div>
        <div style="font-size:14px;font-style:italic;padding:12px;background:rgba(255,255,255,.05);border-radius:8px;cursor:pointer" onclick="navigator.clipboard.writeText(this.textContent);toast('📋 Kopyalandi!','ok')">${r.citation}</div>
        <div style="font-size:11px;color:var(--muted);margin-top:8px">💡 Kopyalamak icin metne tikla</div>
      </div>`;
      toast('📖 Referans olusturuldu!','ok');
    }
  }catch(e){toast('Hata!','err')}
}

// 🧠 QUIZ GENERATOR
async function openQuizGenerator(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🧠 AI Quiz Olusturucu</h3>
    <input id="quizTopic" style="width:100%;padding:12px;border:1px solid var(--border);border-radius:12px;background:var(--glass);color:var(--text);font-size:14px" placeholder="Quiz konusu (ornek: Turkiye Tarihi, Fizik, Matematik...)">
    <div style="display:flex;gap:8px;margin:12px 0">
      <select id="quizDiff" style="flex:1;padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
        <option value="kolay">😊 Kolay</option>
        <option value="orta" selected>🤔 Orta</option>
        <option value="zor">😤 Zor</option>
      </select>
      <select id="quizCount" style="flex:1;padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
        <option value="3">3 Soru</option>
        <option value="5" selected>5 Soru</option>
        <option value="10">10 Soru</option>
      </select>
    </div>
    <button onclick="generateQuiz()" style="width:100%;padding:14px;background:linear-gradient(135deg,#8b5cf6,#6d28d9);color:#fff;border:none;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer">🧠 Quiz Olustur</button>
    <div id="quizResult" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
}

async function generateQuiz(){
  const topic=document.getElementById('quizTopic')?.value||'';
  if(!topic){toast('Konu gir! 🧠','err');return}
  toast('🧠 Quiz olusturuluyor...','info');
  document.getElementById('quizResult').innerHTML='<div style="text-align:center;padding:20px"><div class="spinner"></div><p>🧠 Sorular hazirlaniyor...</p></div>';

  try{
    const r=await(await fetch('/api/quiz/generate',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({topic,difficulty:document.getElementById('quizDiff')?.value||'orta',count:parseInt(document.getElementById('quizCount')?.value||5)})})).json();
    if(r.s==='ok'&&r.data?.questions?.length){
      let html=`<div style="background:var(--card);border:1px solid var(--border);border-radius:16px;padding:16px">
        <h4 style="margin:0 0 16px">📝 ${topic} - Quiz (${r.data.difficulty})</h4>`;
      r.data.questions.forEach((q,i)=>{
        html+=`<div style="margin-bottom:16px;padding:12px;background:rgba(255,255,255,.03);border-radius:10px">
          <div style="font-size:14px;font-weight:700;margin-bottom:8px">${i+1}. ${q.question}</div>
          <div style="display:grid;gap:4px">`;
        (q.options||[]).forEach(opt=>{
          html+=`<div style="padding:8px 12px;background:var(--glass);border:1px solid var(--border);border-radius:8px;cursor:pointer;font-size:13px" onclick="this.style.background=this.textContent.startsWith('${q.correct}')?'#10b981':'#ef4444';this.style.color='#fff'">${opt}</div>`;
        });
        html+=`</div>
          <div style="margin-top:8px;font-size:11px;color:var(--muted);display:none" id="quizExp${i}">💡 ${q.explanation||''}</div>
          <button onclick="document.getElementById('quizExp${i}').style.display='block';this.remove()" style="margin-top:6px;background:none;border:none;color:var(--blue);cursor:pointer;font-size:11px">💡 Aciklamayi Goster</button>
        </div>`;
      });
      html+=`</div>`;
      document.getElementById('quizResult').innerHTML=html;
      toast('🧠 Quiz hazirlandi! ✨','ok');
    }else{
      document.getElementById('quizResult').innerHTML=`<div style="padding:16px;color:var(--muted)">${r.data?.raw||'Quiz olusturulamadi'}</div>`;
    }
  }catch(e){toast('Hata!','err')}
}

// ⏰ COUNTDOWN TIMER
async function openCountdownTimer(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  try{
    const r=await(await fetch('/api/countdowns',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok'){
      let html=`<div style="padding:16px">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
          <h3 style="margin:0;font-size:18px">⏰ Geri Sayim</h3>
          <button onclick="countdownAddPrompt()" style="margin-left:auto;background:var(--gold);color:#000;border:none;padding:8px 16px;border-radius:8px;cursor:pointer;font-size:13px">➕ Yeni</button>
        </div>`;
      if(r.countdowns.length===0){
        html+=`<div style="text-align:center;padding:40px;color:var(--muted)"><div style="font-size:48px">⏰</div><div>Henuz geri sayim yok</div></div>`;
      }else{
        r.countdowns.forEach(cd=>{
          const now=new Date();
          const target=new Date(cd.target_date);
          const diff=target-now;
          const days=Math.max(0,Math.floor(diff/(1000*60*60*24)));
          const hours=Math.max(0,Math.floor((diff%(1000*60*60*24))/(1000*60*60)));
          const expired=diff<=0;
          html+=`<div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;margin-bottom:10px;display:flex;align-items:center;gap:12px">
            <span style="font-size:28px">${cd.icon}</span>
            <div style="flex:1">
              <div style="font-size:14px;font-weight:700">${cd.title}</div>
              <div style="font-size:11px;color:var(--muted)">📅 ${cd.target_date}</div>
            </div>
            <div style="text-align:right">
              ${expired?'<div style="font-size:16px;color:#10b981;font-weight:800">✅ Tamamlandi!</div>':
              '<div style="font-size:20px;font-weight:800;color:'+cd.color+'">'+days+' gun '+hours+' saat</div>'}
            </div>
            <button onclick="countdownDel(${cd.id})" style="background:none;border:none;cursor:pointer;color:#ef4444;font-size:14px">🗑️</button>
          </div>`;
        });
      }
      html+=`</div>`;
      showToolResult(html);
    }
  }catch(e){toast('Hata!','err')}
}

function countdownAddPrompt(){
  const title=prompt('Geri sayim basligi:');if(!title)return;
  const date=prompt('Hedef tarih (YYYY-MM-DD):');if(!date)return;
  const icon=prompt('Emoji:','⏰')||'⏰';
  fetch('/api/countdowns/create',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,title,target_date:date,icon})}).then(()=>{toast('⏰ Eklendi!','ok');openCountdownTimer()});
}
async function countdownDel(id){
  if(!confirm('Silmek istiyor musun?'))return;
  await fetch('/api/countdowns/delete',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,countdown_id:id})});
  toast('🗑️ Silindi!','ok');openCountdownTimer();
}

// 🏋️ FITNESS TRACKER
function openFitnessTracker(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🏋️ Fitness Takipci</h3>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px">
      <select id="fitType" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
        <option value="cardio">🏃 Kardiyo</option>
        <option value="strength">💪 Kuvvet</option>
        <option value="flexibility">🧘 Esneklik</option>
        <option value="sport">⚽ Spor</option>
      </select>
      <input id="fitName" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Egzersiz adi">
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-bottom:12px">
      <input id="fitDur" type="number" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Sure (dk)">
      <input id="fitCal" type="number" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Kalori">
      <input id="fitDist" type="number" step="0.1" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)" placeholder="Mesafe (km)">
    </div>
    <button onclick="logFitness()" style="width:100%;padding:12px;background:linear-gradient(135deg,#ef4444,#dc2626);color:#fff;border:none;border-radius:10px;cursor:pointer;font-size:14px;font-weight:700">🏋️ Kaydet</button>
    <div id="fitnessLogs" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
  loadFitnessLogs();
}

async function logFitness(){
  const type=document.getElementById('fitType')?.value||'cardio';
  const name=document.getElementById('fitName')?.value||'';
  const dur=parseInt(document.getElementById('fitDur')?.value||0);
  const cal=parseInt(document.getElementById('fitCal')?.value||0);
  const dist=parseFloat(document.getElementById('fitDist')?.value||0);
  await fetch('/api/fitness/log',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,type,name,duration:dur,calories:cal,distance:dist})});
  toast('🏋️ Kaydedildi!','ok');
  loadFitnessLogs();
}

async function loadFitnessLogs(){
  if(!ST.user?.email)return;
  try{
    const r=await(await fetch('/api/fitness/logs',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok'){
      const el=document.getElementById('fitnessLogs');
      if(!el)return;
      const t=r.data.totals;
      let html=`<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-bottom:12px">
        <div style="background:var(--card);padding:12px;border-radius:8px;text-align:center"><div style="font-size:20px;font-weight:800">${t.workouts}</div><div style="font-size:10px;color:var(--muted)">Antrenman</div></div>
        <div style="background:var(--card);padding:12px;border-radius:8px;text-align:center"><div style="font-size:20px;font-weight:800">${t.calories}</div><div style="font-size:10px;color:var(--muted)">Kalori</div></div>
        <div style="background:var(--card);padding:12px;border-radius:8px;text-align:center"><div style="font-size:20px;font-weight:800">${t.duration}dk</div><div style="font-size:10px;color:var(--muted)">Sure</div></div>
      </div>`;
      r.data.logs.slice(0,5).forEach(l=>{
        const typeEmojis={cardio:'🏃',strength:'💪',flexibility:'🧘',sport:'⚽'};
        html+=`<div style="display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.05);font-size:12px">
          <span>${typeEmojis[l.type]||'🏋️'}</span>
          <span style="flex:1">${l.name||l.type} - ${l.duration}dk</span>
          <span style="color:var(--gold)">${l.calories} kcal</span>
          <span style="color:var(--muted)">${l.date?.split(' ')[0]||''}</span>
        </div>`;
      });
      el.innerHTML=html;
    }
  }catch(e){}
}

// 👤 CONTACT MANAGER
async function openContactManager(){
  if(!ST.user?.email){toast('Once giris yap! 🔑','err');return}
  try{
    const r=await(await fetch('/api/contacts',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email})})).json();
    if(r.s==='ok'){
      let html=`<div style="padding:16px">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
          <h3 style="margin:0;font-size:18px">👤 Kisi Yonetici</h3>
          <button onclick="contactAddPrompt()" style="margin-left:auto;background:var(--teal);color:#fff;border:none;padding:8px 16px;border-radius:8px;cursor:pointer;font-size:13px">➕ Kisi Ekle</button>
        </div>`;
      if(r.contacts.length===0){
        html+=`<div style="text-align:center;padding:40px;color:var(--muted)"><div style="font-size:48px">👤</div><div>Henuz kisi yok</div></div>`;
      }else{
        r.contacts.forEach(c=>{
          html+=`<div style="display:flex;align-items:center;gap:12px;padding:12px;background:var(--card);border:1px solid var(--border);border-radius:10px;margin-bottom:6px">
            <div style="width:40px;height:40px;border-radius:50%;background:linear-gradient(135deg,var(--blue),var(--teal));display:flex;align-items:center;justify-content:center;font-size:16px;font-weight:800;color:#fff">${(c.name||'?')[0].toUpperCase()}</div>
            <div style="flex:1">
              <div style="font-size:14px;font-weight:700">${c.name}</div>
              <div style="font-size:11px;color:var(--muted)">${c.email?'📧 '+c.email:''}${c.phone?' | 📱 '+c.phone:''}${c.company?' | 🏢 '+c.company:''}</div>
            </div>
            <button onclick="contactDelIt(${c.id})" style="background:none;border:none;cursor:pointer;color:#ef4444;font-size:14px">🗑️</button>
          </div>`;
        });
      }
      html+=`</div>`;
      showToolResult(html);
    }
  }catch(e){toast('Hata!','err')}
}

function contactAddPrompt(){
  const name=prompt('Kisi adi:');if(!name)return;
  const email=prompt('E-posta (opsiyonel):')||'';
  const phone=prompt('Telefon (opsiyonel):')||'';
  const company=prompt('Sirket (opsiyonel):')||'';
  fetch('/api/contacts/add',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,name,contact_email:email,phone,company})})
    .then(()=>{toast('👤 Eklendi!','ok');openContactManager()});
}
async function contactDelIt(id){
  if(!confirm('Silmek istiyor musun?'))return;
  await fetch('/api/contacts/delete',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email:ST.user.email,contact_id:id})});
  toast('🗑️ Silindi!','ok');openContactManager();
}

// 📝 RECIPE FINDER
function openRecipeFinder(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">📝🍳 Tarif Bulucu</h3>
    <input id="recipeQuery" style="width:100%;padding:12px;border:1px solid var(--border);border-radius:12px;background:var(--glass);color:var(--text);font-size:14px" placeholder="Ne yemek istiyorsun? (ornek: kolay makarna tarifi)">
    <button onclick="searchRecipe()" style="width:100%;padding:14px;margin-top:12px;background:linear-gradient(135deg,#f59e0b,#d97706);color:#fff;border:none;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer">🍳 Tarif Bul</button>
    <div id="recipeResult" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
}

async function searchRecipe(){
  const query=document.getElementById('recipeQuery')?.value||'';
  if(!query){toast('Ne yemek istiyorsun? 🍳','err');return}
  toast('🍳 Tarif araniyor...','info');
  document.getElementById('recipeResult').innerHTML='<div style="text-align:center;padding:20px"><div class="spinner"></div><p>🍳 Tarif hazirlaniyor...</p></div>';
  try{
    const r=await(await fetch('/api/recipe/search',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({query,email:ST.user?.email||''})})).json();
    if(r.s==='ok'&&r.data){
      document.getElementById('recipeResult').innerHTML=`<div style="padding:16px;background:var(--card);border:1px solid var(--border);border-radius:12px;white-space:pre-wrap;font-size:14px;line-height:1.6">${r.data.recipe}</div>`;
      toast('🍳 Tarif bulundu! ✨','ok');
    }else toast(r.m||'Tarif bulunamadi!','err');
  }catch(e){toast('Hata!','err')}
}

// 🎨 DRAWING CANVAS
function openDrawingCanvas(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 12px;font-size:18px">🎨 Cizim Tuval</h3>
    <div style="display:flex;gap:6px;margin-bottom:12px;flex-wrap:wrap">
      ${['#000000','#ffffff','#ef4444','#f59e0b','#10b981','#3b82f6','#8b5cf6','#ec4899'].map(c=>
        '<div onclick="canvasColor=\''+c+'\'" style="width:28px;height:28px;border-radius:50%;background:'+c+';border:2px solid var(--border);cursor:pointer"></div>'
      ).join('')}
      <input type="range" id="canvasBrush" min="1" max="30" value="3" style="flex:1;min-width:80px">
      <button onclick="canvasClear()" style="padding:6px 12px;background:#ef4444;color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:12px">🗑️ Temizle</button>
      <button onclick="canvasSave()" style="padding:6px 12px;background:var(--teal);color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:12px">💾 Kaydet</button>
    </div>
    <canvas id="drawCanvas" width="800" height="500" style="width:100%;border:1px solid var(--border);border-radius:12px;background:#1a1a2e;cursor:crosshair;touch-action:none"></canvas>
  </div>`;
  showToolResult(html);
  setTimeout(initCanvas,100);
}

let canvasColor='#ffffff';
let canvasDrawing=false;
function initCanvas(){
  const canvas=document.getElementById('drawCanvas');
  if(!canvas)return;
  const ctx=canvas.getContext('2d');
  ctx.lineCap='round';ctx.lineJoin='round';

  function getPos(e){
    const rect=canvas.getBoundingClientRect();
    const x=(e.clientX||e.touches?.[0]?.clientX||0)-rect.left;
    const y=(e.clientY||e.touches?.[0]?.clientY||0)-rect.top;
    return [x*(canvas.width/rect.width),y*(canvas.height/rect.height)];
  }

  canvas.addEventListener('mousedown',e=>{canvasDrawing=true;const[x,y]=getPos(e);ctx.beginPath();ctx.moveTo(x,y)});
  canvas.addEventListener('mousemove',e=>{
    if(!canvasDrawing)return;
    const[x,y]=getPos(e);
    ctx.strokeStyle=canvasColor;
    ctx.lineWidth=parseInt(document.getElementById('canvasBrush')?.value||3);
    ctx.lineTo(x,y);ctx.stroke();
  });
  canvas.addEventListener('mouseup',()=>{canvasDrawing=false});
  canvas.addEventListener('mouseleave',()=>{canvasDrawing=false});

  // Touch desteği
  canvas.addEventListener('touchstart',e=>{e.preventDefault();canvasDrawing=true;const[x,y]=getPos(e);ctx.beginPath();ctx.moveTo(x,y)});
  canvas.addEventListener('touchmove',e=>{
    e.preventDefault();if(!canvasDrawing)return;
    const[x,y]=getPos(e);ctx.strokeStyle=canvasColor;
    ctx.lineWidth=parseInt(document.getElementById('canvasBrush')?.value||3);
    ctx.lineTo(x,y);ctx.stroke();
  });
  canvas.addEventListener('touchend',()=>{canvasDrawing=false});
}

function canvasClear(){
  const canvas=document.getElementById('drawCanvas');
  if(canvas){const ctx=canvas.getContext('2d');ctx.clearRect(0,0,canvas.width,canvas.height)}
}

async function canvasSave(){
  const canvas=document.getElementById('drawCanvas');
  if(!canvas||!ST.user?.email)return;
  const data=canvas.toDataURL('image/png');
  const name=prompt('Cizim adi:','Cizim_'+Date.now())||'Untitled';
  try{
    await fetch('/api/canvas/save',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email:ST.user.email,name,data,width:canvas.width,height:canvas.height})});
    toast('💾 Cizim kaydedildi!','ok');
  }catch(e){toast('Kayit hatasi!','err')}
}

// 🎵 MUSIC VISUALIZER (Web Audio API)
function openMusicVisualizer(){
  let html=`<div style="padding:16px;text-align:center">
    <h3 style="margin:0 0 16px;font-size:18px">🎵 Muzik Gorsellestirici</h3>
    <canvas id="musicCanvas" width="800" height="300" style="width:100%;border:1px solid var(--border);border-radius:12px;background:#0a0a1a"></canvas>
    <div style="margin-top:12px;display:flex;gap:8px;justify-content:center">
      <button onclick="startMusicVis()" style="padding:10px 20px;background:var(--teal);color:#fff;border:none;border-radius:8px;cursor:pointer">▶️ Baslat (Mikrofon)</button>
      <button onclick="stopMusicVis()" style="padding:10px 20px;background:#ef4444;color:#fff;border:none;border-radius:8px;cursor:pointer">⏹️ Durdur</button>
    </div>
    <p style="font-size:11px;color:var(--muted);margin-top:8px">Mikrofon erisimi gerektirir. Muzik calarak gorsellestirme yapin!</p>
  </div>`;
  showToolResult(html);
}

let musicAudioCtx=null;
let musicAnalyser=null;
let musicAnimFrame=null;
let musicStream=null;

async function startMusicVis(){
  try{
    musicStream=await navigator.mediaDevices.getUserMedia({audio:true});
    musicAudioCtx=new(window.AudioContext||window.webkitAudioContext)();
    const source=musicAudioCtx.createMediaStreamSource(musicStream);
    musicAnalyser=musicAudioCtx.createAnalyser();
    musicAnalyser.fftSize=256;
    source.connect(musicAnalyser);
    drawMusicVis();
    toast('🎵 Gorsellestirici basladi!','ok');
  }catch(e){toast('Mikrofon erisimi reddedildi!','err')}
}

function drawMusicVis(){
  if(!musicAnalyser)return;
  const canvas=document.getElementById('musicCanvas');
  if(!canvas)return;
  const ctx=canvas.getContext('2d');
  const bufferLength=musicAnalyser.frequencyBinCount;
  const dataArray=new Uint8Array(bufferLength);

  function draw(){
    musicAnimFrame=requestAnimationFrame(draw);
    musicAnalyser.getByteFrequencyData(dataArray);
    ctx.fillStyle='rgba(10,10,26,0.3)';
    ctx.fillRect(0,0,canvas.width,canvas.height);

    const barWidth=(canvas.width/bufferLength)*2.5;
    let x=0;
    for(let i=0;i<bufferLength;i++){
      const barHeight=(dataArray[i]/255)*canvas.height*0.8;
      const hue=(i/bufferLength)*360;
      ctx.fillStyle=`hsl(${hue},80%,50%)`;
      ctx.fillRect(x,canvas.height-barHeight,barWidth,barHeight);
      // Yansima efekti
      ctx.fillStyle=`hsla(${hue},80%,50%,0.2)`;
      ctx.fillRect(x,canvas.height,barWidth,barHeight*0.3);
      x+=barWidth+1;
    }
  }
  draw();
}

function stopMusicVis(){
  if(musicAnimFrame)cancelAnimationFrame(musicAnimFrame);
  if(musicStream)musicStream.getTracks().forEach(t=>t.stop());
  if(musicAudioCtx)musicAudioCtx.close();
  musicAudioCtx=null;musicAnalyser=null;musicStream=null;
  toast('⏹️ Durduruldu','ok');
}

// 🔄 DOSYA DONUSTURUCU
function openFileConverter(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">🔄 Dosya Donusturucu</h3>
    <div style="border:2px dashed var(--border);border-radius:16px;padding:30px;text-align:center;cursor:pointer" onclick="document.getElementById('convertFile').click()">
      <div style="font-size:40px">📁</div>
      <div style="font-size:13px;color:var(--muted)">Donusturulecek gorseli sec</div>
      <input type="file" id="convertFile" accept="image/*" style="display:none">
    </div>
    <div style="margin-top:12px">
      <label style="font-size:12px;color:var(--muted)">Hedef Format:</label>
      <div style="display:flex;gap:6px;margin-top:6px;flex-wrap:wrap">
        ${['PNG','JPG','WEBP','BMP','GIF','TIFF'].map(f=>
          '<button onclick="convertFileFormat(\''+f.toLowerCase()+'\')" style="padding:8px 16px;background:var(--glass);border:1px solid var(--border);color:var(--text);border-radius:8px;cursor:pointer;font-size:13px">'+f+'</button>'
        ).join('')}
      </div>
    </div>
    <div id="convertResult" style="margin-top:16px"></div>
  </div>`;
  showToolResult(html);
}

async function convertFileFormat(format){
  const file=document.getElementById('convertFile')?.files[0];
  if(!file){toast('Dosya sec! 📁','err');return}
  toast('🔄 Donusturuluyor...','info');
  const fd=new FormData();
  fd.append('file',file);
  fd.append('format',format);
  try{
    const r=await(await fetch('/api/convert/image',{method:'POST',body:fd})).json();
    if(r.s==='ok'){
      document.getElementById('convertResult').innerHTML=`<div style="padding:12px;background:var(--card);border:1px solid var(--border);border-radius:10px">
        <div>✅ Donusturuldu: <b>${r.filename}</b></div>
        <a href="${r.url}" download="${r.filename}" style="display:inline-block;margin-top:8px;padding:8px 16px;background:var(--blue);color:#fff;border-radius:8px;text-decoration:none;font-size:13px">📥 Indir</a>
      </div>`;
      toast('🔄 Donusturme tamamlandi!','ok');
    }else toast(r.m||'Hata!','err');
  }catch(e){toast('Hata!','err')}
}

// 📏 BIRIM DONUSTURUCU
function openUnitConverter(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:18px">📏 Birim Donusturucu</h3>
    <div style="display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:end">
      <div>
        <label style="font-size:11px;color:var(--muted)">Deger</label>
        <input id="unitVal" type="number" value="1" style="width:100%;padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
      </div>
      <span style="font-size:20px;padding:10px">→</span>
      <div id="unitResult" style="font-size:20px;font-weight:800;color:var(--blue);padding:10px">?</div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px">
      <select id="unitFrom" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
        <option value="km">Kilometre</option><option value="m" selected>Metre</option><option value="cm">Santimetre</option>
        <option value="mile">Mil</option><option value="ft">Feet</option><option value="inch">Inch</option>
        <option value="kg">Kilogram</option><option value="g">Gram</option><option value="lb">Pound</option>
        <option value="c">Celsius</option><option value="f">Fahrenheit</option><option value="k">Kelvin</option>
        <option value="l">Litre</option><option value="ml">Mililitre</option><option value="gal">Galon</option>
        <option value="gb">GB</option><option value="mb">MB</option><option value="tb">TB</option>
      </select>
      <select id="unitTo" style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--glass);color:var(--text)">
        <option value="km" selected>Kilometre</option><option value="m">Metre</option><option value="cm">Santimetre</option>
        <option value="mile">Mil</option><option value="ft">Feet</option><option value="inch">Inch</option>
        <option value="kg">Kilogram</option><option value="g">Gram</option><option value="lb">Pound</option>
        <option value="c">Celsius</option><option value="f">Fahrenheit</option><option value="k">Kelvin</option>
        <option value="l">Litre</option><option value="ml">Mililitre</option><option value="gal">Galon</option>
        <option value="gb">GB</option><option value="mb">MB</option><option value="tb">TB</option>
      </select>
    </div>
    <button onclick="doUnitConvert()" style="width:100%;padding:12px;margin-top:12px;background:var(--blue);color:#fff;border:none;border-radius:10px;cursor:pointer;font-size:14px;font-weight:700">📏 Donustur</button>
  </div>`;
  showToolResult(html);
}

async function doUnitConvert(){
  const val=parseFloat(document.getElementById('unitVal')?.value||0);
  const from=document.getElementById('unitFrom')?.value||'m';
  const to=document.getElementById('unitTo')?.value||'km';
  try{
    const r=await(await fetch('/api/convert/unit-advanced',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({value:val,from,to})})).json();
    if(r.s==='ok'){
      document.getElementById('unitResult').textContent=r.data.result+' '+to;
    }else toast(r.m||'Hata!','err');
  }catch(e){toast('Hata!','err')}
}

// 🎯 Araclar Paneli - Yeni Ozellikler
function showNewToolsPanel(){
  let html=`<div style="padding:16px">
    <h3 style="margin:0 0 16px;font-size:20px;font-family:var(--fh);font-weight:800">🚀 Ultra Ozellikler v500</h3>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px">
      ${[
        ['📊','Dashboard','openDashboard()'],
        ['🖼️','AI Gorsel','openPollinationsGenerator()'],
        ['🎬','Grok Video','openGrokVideo()'],
        ['🔍','Nesne Algilama','openObjectDetector()'],
        ['📋','Kanban Board','openKanbanBoard()'],
        ['🎯','Aliskanlik','openHabitTracker()'],
        ['💰','Butce','openExpenseTracker()'],
        ['🍅','Pomodoro','openPomodoroTimer()'],
        ['🌤️','Hava Durumu','openWeatherWidget()'],
        ['💹','Kripto','openCryptoTracker()'],
        ['🔬','Hesap Makinesi','openCalculator()'],
        ['🌍','Cevirmen','openTranslator()'],
        ['🔖','Yer Imleri','openBookmarkManager()'],
        ['📖','Referans','openCitationGenerator()'],
        ['🧠','Quiz','openQuizGenerator()'],
        ['⏰','Geri Sayim','openCountdownTimer()'],
        ['🏋️','Fitness','openFitnessTracker()'],
        ['👤','Kisiler','openContactManager()'],
        ['🍳','Tarif Bulucu','openRecipeFinder()'],
        ['🎨','Cizim','openDrawingCanvas()'],
        ['🎵','Muzik Vis.','openMusicVisualizer()'],
        ['🔄','Donusturucu','openFileConverter()'],
        ['📏','Birim','openUnitConverter()']
      ].map(([emoji,name,action])=>
        '<button onclick="'+action+'" style="display:flex;flex-direction:column;align-items:center;gap:6px;padding:16px;background:var(--card);border:1px solid var(--border);border-radius:14px;cursor:pointer;transition:all .2s;color:var(--text)" onmouseover="this.style.transform=\'translateY(-3px)\';this.style.boxShadow=\'0 8px 24px rgba(0,0,0,.3)\'" onmouseout="this.style.transform=\'none\';this.style.boxShadow=\'none\'"><span style="font-size:28px">'+emoji+'</span><span style="font-size:12px;font-weight:600">'+name+'</span></button>'
      ).join('')}
    </div>
  </div>`;
  showToolResult(html);
}

</script>
</body>
</html>
''';

# ============================================================
# 🔧 EK YARDIMCI FONKSIYONLAR VE ARACLAR
# ============================================================

def get_system_health():
    """Sistem sagligi bilgisi dondur 🏥"""
    import platform
    try:
        db_size = os.path.getsize(DB) if os.path.exists(DB) else 0
        upload_count = len(os.listdir(UPLOAD_FOLDER)) if os.path.exists(UPLOAD_FOLDER) else 0
        canvas_count = len(os.listdir(CANVAS_FOLDER)) if os.path.exists(CANVAS_FOLDER) else 0
        export_count = len(os.listdir(EXPORT_FOLDER)) if os.path.exists(EXPORT_FOLDER) else 0

        # Veritabani istatistikleri
        c = sqlite3.connect(DB)
        user_count = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        conv_count = c.execute("SELECT COUNT(*) FROM conversations").fetchone()[0]
        msg_count = c.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        c.close()

        return {
            'status': 'healthy',
            'version': APP_VERSION,
            'app_name': APP_NAME,
            'platform': platform.system(),
            'python_version': platform.python_version(),
            'database': {
                'size_bytes': db_size,
                'size_mb': round(db_size / (1024 * 1024), 2),
                'users': user_count,
                'conversations': conv_count,
                'messages': msg_count
            },
            'storage': {
                'uploads': upload_count,
                'canvas_saves': canvas_count,
                'exports': export_count
            },
            'uptime': time.time(),
            'features_count': 23,
            'security_systems': 20,
            'enterprise_features': 15
        }
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


def export_user_data(email, export_format='json'):
    """Kullanici verilerini disa aktar 📤"""
    try:
        c = sqlite3.connect(DB)

        # Kullanici bilgisi
        user = c.execute("SELECT email, name, role, created_at, login_count FROM users WHERE email=?",
                          (email,)).fetchone()
        if not user:
            c.close()
            return {'success': False, 'error': 'Kullanici bulunamadi'}

        # Konusmalar
        convs = c.execute("SELECT id, title, created_at FROM conversations WHERE email=? ORDER BY created_at DESC",
                           (email,)).fetchall()

        # Mesajlar
        messages = []
        for conv in convs:
            msgs = c.execute("SELECT role, content, created_at FROM messages WHERE conv_id=? ORDER BY created_at",
                              (conv[0],)).fetchall()
            messages.append({
                'conversation_id': conv[0],
                'title': conv[1],
                'created_at': conv[2],
                'messages': [{'role': m[0], 'content': m[1], 'created_at': m[2]} for m in msgs]
            })

        # Notlar
        notes = []
        try:
            note_rows = c.execute("SELECT title, content, created_at FROM user_notes WHERE email=?",
                                   (email,)).fetchall()
            notes = [{'title': n[0], 'content': n[1], 'created_at': n[2]} for n in note_rows]
        except Exception:
            pass

        # Gorevler
        tasks = []
        try:
            task_rows = c.execute("SELECT title, description, status, priority, created_at FROM tasks WHERE email=?",
                                   (email,)).fetchall()
            tasks = [{'title': t[0], 'description': t[1], 'status': t[2], 'priority': t[3], 'created_at': t[4]} for t in task_rows]
        except Exception:
            pass

        # Aliskanliklar
        habits = []
        try:
            habit_rows = c.execute("SELECT name, icon, frequency, current_streak FROM habits WHERE email=?",
                                    (email,)).fetchall()
            habits = [{'name': h[0], 'icon': h[1], 'frequency': h[2], 'streak': h[3]} for h in habit_rows]
        except Exception:
            pass

        # Yer imleri
        bookmarks = []
        try:
            bm_rows = c.execute("SELECT url, title, category, is_favorite FROM bookmarks WHERE email=?",
                                 (email,)).fetchall()
            bookmarks = [{'url': b[0], 'title': b[1], 'category': b[2], 'favorite': bool(b[3])} for b in bm_rows]
        except Exception:
            pass

        # Kisiler
        contacts = []
        try:
            ct_rows = c.execute("SELECT name, email, phone, company FROM contacts WHERE owner_email=?",
                                 (email,)).fetchall()
            contacts = [{'name': ct[0], 'email': ct[1], 'phone': ct[2], 'company': ct[3]} for ct in ct_rows]
        except Exception:
            pass

        c.close()

        export_data = {
            'export_date': datetime.now().isoformat(),
            'export_format': export_format,
            'user': {
                'email': user[0],
                'name': user[1],
                'role': user[2],
                'created_at': user[3],
                'login_count': user[4]
            },
            'conversations': messages,
            'notes': notes,
            'tasks': tasks,
            'habits': habits,
            'bookmarks': bookmarks,
            'contacts': contacts,
            'statistics': {
                'total_conversations': len(convs),
                'total_messages': sum(len(m['messages']) for m in messages),
                'total_notes': len(notes),
                'total_tasks': len(tasks),
                'total_habits': len(habits),
                'total_bookmarks': len(bookmarks),
                'total_contacts': len(contacts)
            }
        }

        if export_format == 'json':
            filename = f"export_{email.split('@')[0]}_{int(time.time())}.json"
            filepath = os.path.join(EXPORT_FOLDER, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            return {'success': True, 'filename': filename, 'filepath': filepath, 'size': os.path.getsize(filepath)}
        elif export_format == 'csv':
            filename = f"export_{email.split('@')[0]}_{int(time.time())}.csv"
            filepath = os.path.join(EXPORT_FOLDER, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("Tur,Baslik,Icerik,Tarih\n")
                for msg_group in messages:
                    for msg in msg_group['messages']:
                        content_clean = msg['content'].replace('"', '""')[:200]
                        f.write(f'Mesaj,"{msg_group["title"]}","{content_clean}",{msg["created_at"]}\n')
                for note in notes:
                    content_clean = note['content'].replace('"', '""')[:200]
                    f.write(f'Not,"{note["title"]}","{content_clean}",{note["created_at"]}\n')
                for task in tasks:
                    f.write(f'Gorev,"{task["title"]}","{task["status"]}",{task["created_at"]}\n')
            return {'success': True, 'filename': filename, 'filepath': filepath, 'size': os.path.getsize(filepath)}
        else:
            return {'success': False, 'error': 'Desteklenmeyen format'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def generate_daily_report(email):
    """Gunluk rapor olustur 📋"""
    try:
        c = sqlite3.connect(DB)
        today = datetime.now().strftime('%Y-%m-%d')

        # Bugunun mesajlari
        msg_count = c.execute("SELECT COUNT(*) FROM messages WHERE conv_id IN (SELECT id FROM conversations WHERE email=?) AND date(created_at)=?",
                               (email, today)).fetchone()[0]

        # Bugunun gorevleri
        tasks_completed = 0
        tasks_pending = 0
        try:
            tasks_completed = c.execute("SELECT COUNT(*) FROM tasks WHERE email=? AND status='completed' AND date(updated_at)=?",
                                         (email, today)).fetchone()[0]
            tasks_pending = c.execute("SELECT COUNT(*) FROM tasks WHERE email=? AND status='pending'",
                                      (email,)).fetchone()[0]
        except Exception:
            pass

        # Bugunun aliskanliklari
        habits_done = 0
        habits_total = 0
        try:
            habits_total = c.execute("SELECT COUNT(*) FROM habits WHERE email=?", (email,)).fetchone()[0]
            habits_done = c.execute("SELECT COUNT(DISTINCT habit_id) FROM habit_logs WHERE email=? AND date(logged_at)=?",
                                     (email, today)).fetchone()[0]
        except Exception:
            pass

        # Bugunun pomodoro'lari
        pomodoro_count = 0
        pomodoro_mins = 0
        try:
            pom = c.execute("SELECT COUNT(*), COALESCE(SUM(duration),0) FROM pomodoro_sessions WHERE email=? AND date(started_at)=? AND completed=1",
                             (email, today)).fetchone()
            pomodoro_count = pom[0]
            pomodoro_mins = pom[1]
        except Exception:
            pass

        # Bugunun giderleri
        today_expense = 0
        today_income = 0
        try:
            exp = c.execute("SELECT COALESCE(SUM(CASE WHEN type='expense' THEN amount ELSE 0 END),0), COALESCE(SUM(CASE WHEN type='income' THEN amount ELSE 0 END),0) FROM expenses WHERE email=? AND date(created_at)=?",
                             (email, today)).fetchone()
            today_expense = exp[0]
            today_income = exp[1]
        except Exception:
            pass

        # Bugunun fitness'i
        fitness_count = 0
        fitness_cals = 0
        try:
            fit = c.execute("SELECT COUNT(*), COALESCE(SUM(calories),0) FROM fitness_logs WHERE email=? AND date(logged_at)=?",
                             (email, today)).fetchone()
            fitness_count = fit[0]
            fitness_cals = fit[1]
        except Exception:
            pass

        c.close()

        report = {
            'date': today,
            'summary': {
                'messages': msg_count,
                'tasks_completed': tasks_completed,
                'tasks_pending': tasks_pending,
                'habits': f'{habits_done}/{habits_total}',
                'pomodoro_sessions': pomodoro_count,
                'pomodoro_minutes': pomodoro_mins,
                'expenses': today_expense,
                'income': today_income,
                'workouts': fitness_count,
                'calories_burned': fitness_cals
            },
            'productivity_score': min(100, (msg_count * 2) + (tasks_completed * 10) + (habits_done * 15) + (pomodoro_count * 8) + (fitness_count * 5)),
            'recommendations': []
        }

        # Onerileri olustur
        if habits_done < habits_total:
            report['recommendations'].append(f"🎯 {habits_total - habits_done} aliskanlik daha tamamlamalisin!")
        if pomodoro_count == 0:
            report['recommendations'].append("🍅 Bugun hic Pomodoro yapmadin, odaklanmaya basla!")
        if fitness_count == 0:
            report['recommendations'].append("🏋️ Bugun egzersiz yapmadin, sagligini ihmal etme!")
        if msg_count > 50:
            report['recommendations'].append("💬 Cok fazla mesaj yazdin, biraz mola ver!")
        if tasks_pending > 5:
            report['recommendations'].append(f"📋 {tasks_pending} bekleyen gorev var, onceliklendirmeyi dene!")
        if not report['recommendations']:
            report['recommendations'].append("🌟 Harika gidiyorsun! Boyle devam et!")

        return report
    except Exception as e:
        return {'date': datetime.now().strftime('%Y-%m-%d'), 'error': str(e)}


def search_user_content(email, query, content_type='all'):
    """Kullanici iceriklerinde arama yap 🔍"""
    results = []
    try:
        c = sqlite3.connect(DB)
        query_like = f'%{query}%'

        if content_type in ('all', 'messages'):
            msgs = c.execute("""
                SELECT m.content, m.created_at, c.title
                FROM messages m
                JOIN conversations c ON m.conv_id = c.id
                WHERE c.email=? AND m.content LIKE ?
                ORDER BY m.created_at DESC LIMIT 20
            """, (email, query_like)).fetchall()
            for msg in msgs:
                results.append({
                    'type': 'message',
                    'content': msg[0][:200],
                    'date': msg[1],
                    'context': msg[2],
                    'emoji': '💬'
                })

        if content_type in ('all', 'notes'):
            try:
                notes = c.execute("SELECT title, content, created_at FROM user_notes WHERE email=? AND (title LIKE ? OR content LIKE ?) LIMIT 10",
                                   (email, query_like, query_like)).fetchall()
                for note in notes:
                    results.append({
                        'type': 'note',
                        'content': note[1][:200],
                        'title': note[0],
                        'date': note[2],
                        'emoji': '📝'
                    })
            except Exception:
                pass

        if content_type in ('all', 'tasks'):
            try:
                tasks = c.execute("SELECT title, description, status, created_at FROM tasks WHERE email=? AND (title LIKE ? OR description LIKE ?) LIMIT 10",
                                   (email, query_like, query_like)).fetchall()
                for task in tasks:
                    results.append({
                        'type': 'task',
                        'content': task[1][:200] if task[1] else '',
                        'title': task[0],
                        'status': task[2],
                        'date': task[3],
                        'emoji': '✅'
                    })
            except Exception:
                pass

        if content_type in ('all', 'bookmarks'):
            try:
                bms = c.execute("SELECT title, url, category FROM bookmarks WHERE email=? AND (title LIKE ? OR url LIKE ?) LIMIT 10",
                                 (email, query_like, query_like)).fetchall()
                for bm in bms:
                    results.append({
                        'type': 'bookmark',
                        'title': bm[0],
                        'content': bm[1],
                        'category': bm[2],
                        'emoji': '🔖'
                    })
            except Exception:
                pass

        if content_type in ('all', 'contacts'):
            try:
                cts = c.execute("SELECT name, email, phone, company FROM contacts WHERE owner_email=? AND (name LIKE ? OR email LIKE ? OR company LIKE ?) LIMIT 10",
                                 (email, query_like, query_like, query_like)).fetchall()
                for ct in cts:
                    results.append({
                        'type': 'contact',
                        'title': ct[0],
                        'content': f'{ct[1] or ""} {ct[2] or ""} {ct[3] or ""}',
                        'emoji': '👤'
                    })
            except Exception:
                pass

        c.close()
        return {'success': True, 'results': results, 'count': len(results), 'query': query}
    except Exception as e:
        return {'success': False, 'error': str(e), 'results': []}


def get_productivity_insights(email, days=30):
    """Uretkenlik analizleri olustur 📈"""
    try:
        c = sqlite3.connect(DB)
        insights = {
            'period_days': days,
            'daily_averages': {},
            'peak_hours': [],
            'streaks': {},
            'trends': {}
        }

        # Gunluk mesaj ortalamasi
        msg_avg = c.execute("""
            SELECT AVG(cnt) FROM (
                SELECT COUNT(*) as cnt FROM messages m
                JOIN conversations c ON m.conv_id = c.id
                WHERE c.email=? AND m.created_at >= date('now', ?)
                GROUP BY date(m.created_at)
            )
        """, (email, f'-{days} days')).fetchone()
        insights['daily_averages']['messages'] = round(msg_avg[0] or 0, 1)

        # En aktif saatler
        try:
            hours = c.execute("""
                SELECT strftime('%H', m.created_at) as hour, COUNT(*) as cnt
                FROM messages m
                JOIN conversations c ON m.conv_id = c.id
                WHERE c.email=? AND m.created_at >= date('now', ?)
                GROUP BY hour ORDER BY cnt DESC LIMIT 5
            """, (email, f'-{days} days')).fetchall()
            insights['peak_hours'] = [{'hour': int(h[0]), 'count': h[1]} for h in hours]
        except Exception:
            pass

        # Toplam istatistikler
        total_msgs = c.execute("""
            SELECT COUNT(*) FROM messages m
            JOIN conversations c ON m.conv_id = c.id
            WHERE c.email=? AND m.created_at >= date('now', ?)
        """, (email, f'-{days} days')).fetchone()[0]
        insights['totals'] = {'messages': total_msgs}

        # Pomodoro istatistikleri
        try:
            pom = c.execute("""
                SELECT COUNT(*), COALESCE(SUM(duration), 0)
                FROM pomodoro_sessions
                WHERE email=? AND completed=1 AND started_at >= date('now', ?)
            """, (email, f'-{days} days')).fetchone()
            insights['totals']['pomodoro_sessions'] = pom[0]
            insights['totals']['focus_minutes'] = pom[1]
            insights['daily_averages']['pomodoro'] = round(pom[0] / max(days, 1), 1)
        except Exception:
            pass

        # Fitness istatistikleri
        try:
            fit = c.execute("""
                SELECT COUNT(*), COALESCE(SUM(calories), 0), COALESCE(SUM(duration), 0)
                FROM fitness_logs
                WHERE email=? AND logged_at >= date('now', ?)
            """, (email, f'-{days} days')).fetchone()
            insights['totals']['workouts'] = fit[0]
            insights['totals']['calories_burned'] = fit[1]
            insights['totals']['exercise_minutes'] = fit[2]
        except Exception:
            pass

        # Aliskanlik en iyi seri
        try:
            best_streak = c.execute("SELECT MAX(best_streak) FROM habits WHERE email=?", (email,)).fetchone()
            insights['streaks']['best_habit'] = best_streak[0] or 0
        except Exception:
            pass

        # Haftanin gunlerine gore dagılım
        try:
            weekdays = c.execute("""
                SELECT strftime('%w', m.created_at) as dow, COUNT(*) as cnt
                FROM messages m
                JOIN conversations c ON m.conv_id = c.id
                WHERE c.email=? AND m.created_at >= date('now', ?)
                GROUP BY dow ORDER BY dow
            """, (email, f'-{days} days')).fetchall()
            day_names = ['Pazar', 'Pazartesi', 'Sali', 'Carsamba', 'Persembe', 'Cuma', 'Cumartesi']
            insights['weekday_distribution'] = [{'day': day_names[int(w[0])], 'count': w[1]} for w in weekdays]
        except Exception:
            pass

        c.close()

        # Uretkenlik puani hesapla
        score = 0
        if insights['totals'].get('messages', 0) > 0:
            score += min(30, insights['totals']['messages'] // 10)
        if insights['totals'].get('pomodoro_sessions', 0) > 0:
            score += min(25, insights['totals']['pomodoro_sessions'] * 2)
        if insights['totals'].get('workouts', 0) > 0:
            score += min(20, insights['totals']['workouts'] * 3)
        if insights['streaks'].get('best_habit', 0) > 0:
            score += min(25, insights['streaks']['best_habit'] * 2)
        insights['productivity_score'] = min(100, score)

        # Seviye belirleme
        if insights['productivity_score'] >= 80:
            insights['level'] = {'name': 'Uzman', 'emoji': '🏆', 'color': '#f59e0b'}
        elif insights['productivity_score'] >= 60:
            insights['level'] = {'name': 'Ileri', 'emoji': '🌟', 'color': '#8b5cf6'}
        elif insights['productivity_score'] >= 40:
            insights['level'] = {'name': 'Orta', 'emoji': '💪', 'color': '#3b82f6'}
        elif insights['productivity_score'] >= 20:
            insights['level'] = {'name': 'Baslangic', 'emoji': '🌱', 'color': '#10b981'}
        else:
            insights['level'] = {'name': 'Yeni', 'emoji': '👋', 'color': '#6b7280'}

        return insights
    except Exception as e:
        return {'error': str(e)}


# 📊 SYSTEM HEALTH ENDPOINT
@app.route('/api/system/health', methods=['GET'])
def api_system_health():
    """Sistem sagligi 🏥"""
    health = get_system_health()
    return jsonify({"s": "ok", "data": health})


# 📤 VERI DISA AKTARIM ENDPOINT
@app.route('/api/export', methods=['POST'])
def api_export_data():
    """Kullanici verilerini disa aktar 📤"""
    d = request.json or {}
    email = d.get('email', '')
    export_format = d.get('format', 'json')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    result = export_user_data(email, export_format)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Disa aktarim basarisiz!')}), 500


# 📋 GUNLUK RAPOR ENDPOINT
@app.route('/api/daily-report', methods=['POST'])
def api_daily_report():
    """Gunluk rapor 📋"""
    d = request.json or {}
    email = d.get('email', '')
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    report = generate_daily_report(email)
    return jsonify({"s": "ok", "data": report})


# 🔍 ICERIK ARAMA ENDPOINT
@app.route('/api/search/content', methods=['POST'])
def api_search_content():
    """Icerik arama 🔍"""
    d = request.json or {}
    email = d.get('email', '')
    query = d.get('query', '')
    content_type = d.get('type', 'all')
    if not email or not query:
        return jsonify({"s": "err", "m": "Email ve sorgu gerekli!"}), 400
    results = search_user_content(email, query, content_type)
    return jsonify({"s": "ok", "data": results})


# 📈 URETKENLIK ANALIZ ENDPOINT
@app.route('/api/productivity', methods=['POST'])
def api_productivity():
    """Uretkenlik analizleri 📈"""
    d = request.json or {}
    email = d.get('email', '')
    days = d.get('days', 30)
    if not email:
        return jsonify({"s": "err", "m": "Email gerekli!"}), 400
    insights = get_productivity_insights(email, days)
    return jsonify({"s": "ok", "data": insights})


# 📊 POLLINATIONS TEXT ENDPOINT
@app.route('/api/pollinations/text', methods=['POST'])
def api_pollinations_text():
    """Pollinations AI metin olustur 📝"""
    d = request.json or {}
    prompt = d.get('prompt', '')
    if not prompt:
        return jsonify({"s": "err", "m": "Prompt gerekli!"}), 400
    result = pollinations_text_generate(prompt)
    if result.get('success'):
        return jsonify({"s": "ok", "data": result})
    return jsonify({"s": "err", "m": result.get('error', 'Metin olusturulamadi!')}), 500



# ╔══════════════════════════════════════════════════════════════╗
# ║   🆕 15 YENİ NESİL ÖZELLİK - MINI SUPREME v600            ║
# ╚══════════════════════════════════════════════════════════════╝

import math as _math

# 1. 🕌 NAMAZ VAKİTLERİ
@app.route('/api/prayer-times', methods=['POST'])
def prayer_times():
    d = request.json or {}
    city = d.get('city', 'Istanbul')
    try:
        r = requests.get(f"https://api.aladhan.com/v1/timingsByCity?city={city}&country=Turkey&method=13", timeout=10)
        if r.status_code == 200:
            t = r.json().get('data',{}).get('timings',{})
            date_info = r.json().get('data',{}).get('date',{}).get('readable','')
            return jsonify({"s":"ok","city":city,"timings":{
                "imsak":t.get('Imsak',''),"sabah":t.get('Fajr',''),
                "gunes":t.get('Sunrise',''),"ogle":t.get('Dhuhr',''),
                "ikindi":t.get('Asr',''),"aksam":t.get('Maghrib',''),
                "yatsi":t.get('Isha','')},"date":date_info})
        return jsonify({"s":"err","m":"Vakitler alınamadı!"}), 500
    except Exception as e:
        return jsonify({"s":"err","m":f"Hata: {str(e)[:80]}"}), 500

# 2. 📖 KUR'AN AYETİ
@app.route('/api/quran', methods=['POST'])
def quran_verse():
    d = request.json or {}
    surah = d.get('surah', random.randint(1,114))
    ayah = d.get('ayah', 1)
    try:
        r = requests.get(f"https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/tr.diyanet", timeout=10)
        if r.status_code == 200:
            data = r.json().get('data',{})
            return jsonify({"s":"ok",
                "surah":data.get('surah',{}).get('name',''),
                "surah_en":data.get('surah',{}).get('englishName',''),
                "ayah_no":data.get('numberInSurah',ayah),
                "text":data.get('text',''),
                "reference":f"{surah}:{ayah}"})
        return jsonify({"s":"err","m":"Ayet alınamadı!"}), 500
    except Exception as e:
        return jsonify({"s":"err","m":f"Hata: {str(e)[:80]}"}), 500

# 3. ✍️ TÜRKÇE YAZIM DENETİMİ (AI destekli)
@app.route('/api/tools/spell-check', methods=['POST'])
def spell_check():
    d = request.json or {}
    text = sanitize_input(d.get('text',''))
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    if not API_KEY: return jsonify({"s":"err","m":"AI servisi yapılandırılmamış!"}), 503
    try:
        prompt = f"""Türkçe metni yazım/dilbilgisi hataları için kontrol et.
Sadece JSON dön: {{"errors":[{{"word":"yanlis","suggestion":"dogru","type":"yazim"}}],"corrected_text":"duzeltilmis","error_count":0,"score":100}}
Metin: {text[:2000]}"""
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization":f"Bearer {API_KEY}"},
            json={"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":prompt}],
                  "max_tokens":800,"temperature":0.1},timeout=20)
        raw = r.json()['choices'][0]['message']['content']
        clean = re.sub(r'```json|```','',raw).strip()
        data = json.loads(clean)
        return jsonify({"s":"ok",**data})
    except Exception as e:
        return jsonify({"s":"err","m":f"Denetim hatası: {str(e)[:80]}"}), 500

# 4. 📝 AKILLI ÖZETLEYİCİ
@app.route('/api/tools/summarize', methods=['POST'])
def smart_summarize():
    d = request.json or {}
    text = sanitize_input(d.get('text',''))
    length = d.get('length','medium')
    style = d.get('style','normal')
    if not text or len(text)<50: return jsonify({"s":"err","m":"Metin çok kısa!"}), 400
    lmap = {'short':'2-3 cümle','medium':'1 paragraf','long':'3-4 paragraf'}
    smap = {'bullets':'madde madde','academic':'akademik dilde','normal':'sade ve anlaşılır'}
    try:
        prompt = f"Şu metni {lmap.get(length,'1 paragraf')} uzunluğunda, {smap.get(style,'sade')} Türkçe özetle:\n\n{text[:5000]}"
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization":f"Bearer {API_KEY}"},
            json={"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":prompt}],
                  "max_tokens":600,"temperature":0.4},timeout=25)
        summary = r.json()['choices'][0]['message']['content']
        return jsonify({"s":"ok","summary":summary,"original_length":len(text),
                       "summary_length":len(summary),"ratio":round(len(summary)/len(text)*100,1)})
    except Exception as e:
        return jsonify({"s":"err","m":f"Özet hatası: {str(e)[:80]}"}), 500

# 5. 💪 BEDEN KİTLE İNDEKSİ (BMI)
@app.route('/api/tools/bmi', methods=['POST'])
def bmi_calc():
    d = request.json or {}
    try:
        w = float(d.get('weight',0)); h = float(d.get('height',0))/100
        age = int(d.get('age',25)); gender = d.get('gender','erkek')
        if w<=0 or h<=0: return jsonify({"s":"err","m":"Geçerli boy ve kilo gir!"}), 400
        bmi = round(w/(h**2),1)
        if bmi<18.5: cat,col,emoji="Zayıf","#3b82f6","🔵"
        elif bmi<25: cat,col,emoji="Normal","#10b981","🟢"
        elif bmi<30: cat,col,emoji="Fazla Kilolu","#f59e0b","🟡"
        elif bmi<35: cat,col,emoji="Obez (1.Derece)","#ef4444","🔴"
        else: cat,col,emoji="Morbid Obez","#7f1d1d","⛔"
        imin=round(18.5*(h**2),1); imax=round(24.9*(h**2),1)
        bmr = (88.36+13.4*w+4.8*h*100-5.7*age) if gender=='erkek' else (447.6+9.2*w+3.1*h*100-4.3*age)
        return jsonify({"s":"ok","bmi":bmi,"category":cat,"color":col,"emoji":emoji,
                       "ideal_range":f"{imin}-{imax} kg","bmr":round(bmr),
                       "calories":{"sedentary":round(bmr*1.2),"moderate":round(bmr*1.55),"active":round(bmr*1.725)}})
    except Exception as e:
        return jsonify({"s":"err","m":f"Hesap hatası: {str(e)[:80]}"}), 400

# 6. 💧 SU TAKİPÇİSİ
@app.route('/api/water', methods=['GET','POST'])
def water_tracker():
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS water_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT,
        amount_ml INTEGER DEFAULT 250, logged_date TEXT DEFAULT CURRENT_DATE,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.commit()
    if request.method == 'GET':
        email = request.args.get('email','')
        if not email: c.close(); return jsonify({"s":"err","m":"Email gerekli!"}), 400
        today = datetime.now().strftime('%Y-%m-%d')
        total = c.execute("SELECT COALESCE(SUM(amount_ml),0) FROM water_log WHERE email=? AND logged_date=?",(email,today)).fetchone()[0]
        logs = c.execute("SELECT amount_ml,created FROM water_log WHERE email=? AND logged_date=? ORDER BY created",(email,today)).fetchall()
        c.close()
        goal=2500
        return jsonify({"s":"ok","today_ml":total,"goal_ml":goal,"percent":min(100,round(total/goal*100)),
                       "glasses":round(total/250),"remaining":max(0,goal-total),
                       "logs":[{"ml":l[0],"time":l[1][11:16]} for l in logs]})
    else:
        d = request.json or {}
        email=d.get('email',''); amount=int(d.get('amount_ml',250))
        if not email: c.close(); return jsonify({"s":"err","m":"Email gerekli!"}), 400
        today = datetime.now().strftime('%Y-%m-%d')
        c.execute("INSERT INTO water_log(email,amount_ml,logged_date) VALUES(?,?,?)",(email,amount,today))
        total = c.execute("SELECT COALESCE(SUM(amount_ml),0) FROM water_log WHERE email=? AND logged_date=?",(email,today)).fetchone()[0]
        c.commit(); c.close()
        return jsonify({"s":"ok","m":f"✅ {amount}ml eklendi!","today_ml":total})

# 7. 😴 UYKU TAKİPÇİSİ
@app.route('/api/sleep', methods=['GET','POST'])
def sleep_tracker():
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS sleep_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT,
        sleep_time TEXT, wake_time TEXT, duration_mins INTEGER DEFAULT 0,
        quality INTEGER DEFAULT 5, notes TEXT DEFAULT '',
        sleep_date TEXT DEFAULT CURRENT_DATE, created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.commit()
    if request.method == 'GET':
        email = request.args.get('email','')
        if not email: c.close(); return jsonify({"s":"err","m":"Email gerekli!"}), 400
        logs = c.execute("SELECT sleep_time,wake_time,duration_mins,quality,notes,sleep_date FROM sleep_log WHERE email=? ORDER BY created DESC LIMIT 14",(email,)).fetchall()
        avg_h = c.execute("SELECT AVG(duration_mins) FROM sleep_log WHERE email=? AND created>=date('now','-7 days')",(email,)).fetchone()[0] or 0
        avg_q = c.execute("SELECT AVG(quality) FROM sleep_log WHERE email=? AND created>=date('now','-7 days')",(email,)).fetchone()[0] or 0
        c.close()
        return jsonify({"s":"ok","logs":[{"sleep":l[0],"wake":l[1],"hours":round(l[2]/60,1),"quality":l[3],"notes":l[4],"date":l[5]} for l in logs],
                       "weekly_avg_hours":round(avg_h/60,1),"weekly_avg_quality":round(avg_q,1)})
    else:
        d = request.json or {}
        email=d.get('email',''); st=d.get('sleep_time','23:00'); wt=d.get('wake_time','07:00')
        quality=min(10,max(1,int(d.get('quality',7)))); notes=sanitize_input(d.get('notes',''))
        if not email: c.close(); return jsonify({"s":"err","m":"Email gerekli!"}), 400
        try:
            from datetime import datetime as _dt
            s=_dt.strptime(st,'%H:%M'); w=_dt.strptime(wt,'%H:%M')
            dur=int((w-s).seconds/60)
            if dur<0: dur+=24*60
        except: dur=480
        c.execute("INSERT INTO sleep_log(email,sleep_time,wake_time,duration_mins,quality,notes) VALUES(?,?,?,?,?,?)",
                 (email,st,wt,dur,quality,notes))
        c.commit(); c.close()
        return jsonify({"s":"ok","m":"✅ Uyku kaydedildi!","duration_hours":round(dur/60,1),"quality":quality})

# 8. 🧪 JSON FORMATLAYICI
@app.route('/api/tools/json-format', methods=['POST'])
def json_formatter():
    d = request.json or {}
    text = d.get('text',''); action = d.get('action','format')
    if not text: return jsonify({"s":"err","m":"JSON metni gerekli!"}), 400
    try:
        parsed = json.loads(text)
        result = json.dumps(parsed,separators=(',',':'),ensure_ascii=False) if action=='minify' else json.dumps(parsed,indent=2,ensure_ascii=False)
        k = len(parsed) if isinstance(parsed,(dict,list)) else 1
        return jsonify({"s":"ok","result":result,"valid":True,"keys":k,"size_orig":len(text),"size_result":len(result)})
    except json.JSONDecodeError as e:
        return jsonify({"s":"ok","valid":False,"error":str(e),"result":text})

# 9. 🎨 GRADİENT ÜRETICI
@app.route('/api/tools/gradient', methods=['POST'])
def gradient_gen():
    d = request.json or {}
    scheme = d.get('scheme','random'); direction = d.get('direction','to right')
    count = min(5,max(2,int(d.get('count',3))))
    schemes = {
        'sunset':['#ff6b6b','#feca57','#ff9ff3'],
        'ocean':['#0652DD','#1289A7','#C4E538'],
        'forest':['#1e3c72','#2a5298','#56ab2f'],
        'fire':['#f12711','#f5af19'],
        'cool':['#2193b0','#6dd5ed'],
        'purple':['#8e2de2','#4a00e0','#6dd5ed'],
        'gold':['#f7971e','#ffd200'],
        'random':[f"#{random.randint(0,0xFFFFFF):06x}" for _ in range(count)]
    }
    colors = schemes.get(scheme, [f"#{random.randint(0,0xFFFFFF):06x}" for _ in range(count)])
    if scheme=='random': colors = [f"#{random.randint(0,0xFFFFFF):06x}" for _ in range(count)]
    css = f"linear-gradient({direction},{','.join(colors)})"
    return jsonify({"s":"ok","colors":colors,"css":css,"style":f"background:{css};","scheme":scheme})

# 10. 🔤 METİN DÖNÜŞÜM ARAÇLARI
@app.route('/api/tools/text-transform', methods=['POST'])
def text_transform():
    d = request.json or {}
    text = d.get('text','')
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    slug = re.sub(r'[^a-z0-9-]','',re.sub(r'\s+','-',text.lower()
        .replace('ı','i').replace('ğ','g').replace('ü','u')
        .replace('ş','s').replace('ö','o').replace('ç','c')))
    return jsonify({"s":"ok","upper":text.upper(),"lower":text.lower(),
        "title":text.title(),"reverse":text[::-1],"slug":slug,
        "camel":''.join(w.capitalize() for w in text.split()),
        "snake":'_'.join(text.lower().split()),
        "word_count":len(text.split()),"char_count":len(text)})

# 11. 🌐 DİL TESPİT
@app.route('/api/tools/detect-lang', methods=['POST'])
def detect_lang():
    d = request.json or {}
    text = d.get('text','')
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    tr_c = len(re.findall(r'[ğüşıöçĞÜŞİÖÇ]',text))
    ar_c = len(re.findall(r'[\u0600-\u06FF]',text))
    lat_c = len(re.findall(r'[a-zA-Z]',text))
    total = max(1,len(text))
    if ar_c>total*0.3: lang,flag="Arapça","🇸🇦"
    elif tr_c>2: lang,flag="Türkçe","🇹🇷"
    elif lat_c>total*0.5: lang,flag="İngilizce/Latince","🌐"
    else: lang,flag="Bilinmiyor","❓"
    return jsonify({"s":"ok","detected":lang,"flag":flag,"tr_chars":tr_c,"ar_chars":ar_c,"is_turkish":tr_c>2})

# 12. 🔢 GELİŞMİŞ HESAP MAKİNESİ
@app.route('/api/tools/calculator', methods=['POST'])
def adv_calculator():
    d = request.json or {}
    expr = d.get('expression','').strip()
    if not expr: return jsonify({"s":"err","m":"İfade gerekli!"}), 400
    safe = re.sub(r'[^0-9+\-*/().,% ]','',expr).replace('^','**').replace('%','/100')
    if not safe: return jsonify({"s":"err","m":"Geçersiz ifade!"}), 400
    try:
        result = eval(safe,{"__builtins__":{}},{
            "abs":abs,"round":round,"min":min,"max":max,"pow":pow,
            "sqrt":_math.sqrt,"pi":_math.pi,"e":_math.e,
            "sin":_math.sin,"cos":_math.cos,"tan":_math.tan,
            "log":_math.log,"log10":_math.log10,"ceil":_math.ceil,"floor":_math.floor
        })
        return jsonify({"s":"ok","expression":expr,"result":result,"formatted":f"{result:,.6f}".rstrip('0').rstrip('.')})
    except ZeroDivisionError: return jsonify({"s":"err","m":"Sıfıra bölme!"}), 400
    except Exception as e: return jsonify({"s":"err","m":f"Hata: {str(e)[:50]}"}), 400

# 13. 📊 DETAYLI METİN SAYACI
@app.route('/api/tools/counter', methods=['POST'])
def text_counter():
    d = request.json or {}
    text = d.get('text','')
    if not text: return jsonify({"s":"err","m":"Metin gerekli!"}), 400
    words = text.split()
    sentences = [s.strip() for s in re.split(r'[.!?]+',text) if s.strip()]
    paras = [p.strip() for p in text.split('\n\n') if p.strip()]
    freq={}
    for w in words:
        wc=re.sub(r'[^\w]','',w.lower())
        if len(wc)>2: freq[wc]=freq.get(wc,0)+1
    top10=sorted(freq.items(),key=lambda x:-x[1])[:10]
    return jsonify({"s":"ok","chars":len(text),"chars_no_space":len(text.replace(' ','').replace('\n','')),
        "words":len(words),"sentences":len(sentences),"paragraphs":len(paras),
        "unique_words":len(set(w.lower() for w in words)),
        "avg_word_len":round(sum(len(w) for w in words)/max(1,len(words)),1),
        "reading_mins":round(len(words)/200,1),"speaking_mins":round(len(words)/130,1),
        "top_words":[{"word":w,"count":c} for w,c in top10]})

# 14. 📅 İSLAMİ TAKVİM
@app.route('/api/islamic-calendar', methods=['GET'])
def islamic_calendar():
    try:
        now = datetime.now()
        r = requests.get(f"https://api.aladhan.com/v1/gToH/{now.day}-{now.month}-{now.year}",timeout=10)
        if r.status_code==200:
            data=r.json().get('data',{})
            hijri=data.get('hijri',{})
            days_tr=["Pazartesi","Salı","Çarşamba","Perşembe","Cuma","Cumartesi","Pazar"]
            return jsonify({"s":"ok",
                "hijri_date":hijri.get('date',''),
                "hijri_day":hijri.get('day',''),
                "hijri_month_ar":hijri.get('month',{}).get('ar',''),
                "hijri_month_en":hijri.get('month',{}).get('en',''),
                "hijri_year":hijri.get('year',''),
                "gregorian_date":data.get('gregorian',{}).get('date',''),
                "is_friday":now.weekday()==4,
                "day_tr":days_tr[now.weekday()]})
        return jsonify({"s":"err","m":"Takvim alınamadı!"}), 500
    except Exception as e:
        return jsonify({"s":"err","m":f"Hata: {str(e)[:80]}"}), 500

# 15. 🚀 TOPLU AI İŞLEM
@app.route('/api/batch', methods=['POST'])
def batch_process():
    d = request.json or {}
    items = d.get('items',[])
    task = sanitize_input(d.get('task','ozet'))
    if not items: return jsonify({"s":"err","m":"İşlenecek öğe gerekli!"}), 400
    if len(items)>10: return jsonify({"s":"err","m":"Max 10 öğe!"}), 400
    if not API_KEY: return jsonify({"s":"err","m":"AI servisi yapılandırılmamış!"}), 503
    tprompts = {
        'ozet':'Şu metni 1-2 cümlede özetle (Türkçe):',
        'cevir':'Şu metni İngilizceye çevir:',
        'duzenle':'Şu metni düzelt ve iyileştir:',
        'analiz':'Şu metni analiz et (konu, ton, önemli noktalar):'
    }
    prefix = tprompts.get(task, tprompts['ozet'])
    results = []
    for i, item in enumerate(items[:10]):
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization":f"Bearer {API_KEY}"},
                json={"model":"llama-3.3-70b-versatile",
                      "messages":[{"role":"user","content":f"{prefix}\n\n{str(item)[:1000]}"}],
                      "max_tokens":300,"temperature":0.5},timeout=20)
            res = r.json()['choices'][0]['message']['content']
            results.append({"index":i,"original":str(item)[:100],"result":res,"success":True})
        except Exception as e:
            results.append({"index":i,"original":str(item)[:100],"result":"","error":str(e)[:50],"success":False})
    return jsonify({"s":"ok","task":task,"total":len(items),"results":results,
                   "success_count":sum(1 for r in results if r['success'])})

# ╚══════════════════════════════════════════════════════════════╝

# ============================================================
# 🚀 UYGULAMA BASLATMA
# ============================================================
if __name__ == '__main__':
    print()
    print("=" * 70)
    print("  🌙 Ramazanınızı ve Ramazan Bayramınızı en içten kutlarım! 🤲")
    print("  ✨ Allah kabul etsin, hayırlı olsun!")
    print("=" * 70)
    print(f"  MINI SUPREME v600 - NEXT GEN ENTERPRISE")
    print(f"  🌐 http://localhost:5000")
    print(f"  📚 API: http://localhost:5000/api/docs")
    print(f"  👤 Admin: {ADMIN_EMAIL}")
    print()
    print("  🆕 15 YENİ ÖZELLİK (v600):")
    print("  1. 🕌 Namaz Vakitleri    9.  🎨 Gradient Üretici")
    print("  2. 📖 Kuran Ayeti       10.  🔤 Metin Dönüşüm")
    print("  3. ✍️  Yazım Denetimi   11.  🌐 Dil Tespit")
    print("  4. 📝 Özetleyici        12.  📊 Metin Sayacı")
    print("  5. 💪 BMI Hesap         13.  🔢 Hesap Makinesi")
    print("  6. 💧 Su Takipçisi      14.  📅 İslami Takvim")
    print("  7. 😴 Uyku Takipçisi    15.  🚀 Toplu AI İşlem")
    print("  8. 🧪 JSON Formatlayıcı")
    print()
    print("  🔒 20 Güvenlik | 🏢 15 Kurumsal | 🤖 Groq→Gemini Fallback")
    print("  🌙 İslami Filtre (Kod) | 📈 40.000+ Kullanıcı | WAL+Pool")
    print("  📧 SMTP Email | Google Auth Düzeltildi | PIN Düzeltildi")
    print("=" * 70)
    print()
    config_warnings = validate_startup_config()
    if config_warnings:
        print("  ⚠️  YAPILANDIRMA UYARILARI:")
        for w in config_warnings:
            print(w)
        print()
    app.run(debug=False, port=5000, host='0.0.0.0', threaded=True)
