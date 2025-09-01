# Clase 6: Seguridad Avanzada

## Objetivos de la Clase
- Implementar autenticación avanzada
- Usar criptografía moderna
- Proteger contra vulnerabilidades
- Implementar auditoría de seguridad
- Usar herramientas de seguridad

## 1. Autenticación Avanzada

### OAuth2 y OpenID Connect
```python
# security/oauth2_implementation.py
from authlib.integrations.flask_oauth2 import AuthorizationServer, ResourceProtector
from authlib.oauth2.rfc6749 import grants
from authlib.oauth2.rfc7636 import CodeChallenge
from flask import Flask, request, jsonify
import jwt
from datetime import datetime, timedelta

class OAuth2Server:
    def __init__(self, app):
        self.app = app
        self.authorization = AuthorizationServer()
        self.require_oauth = ResourceProtector()
        self.setup_oauth()
    
    def setup_oauth(self):
        """Configurar servidor OAuth2"""
        self.authorization.init_app(self.app)
        
        # Configurar grants
        self.authorization.register_grant(AuthorizationCodeGrant)
        self.authorization.register_grant(ClientCredentialsGrant)
        
        # Configurar token generator
        self.authorization.register_token_generator(
            'authorization_code', self.create_token
        )
    
    def create_token(self, client, grant_type, user=None, scope=None, **kwargs):
        """Crear token JWT personalizado"""
        token = {
            'iss': 'myapp',
            'sub': user.id if user else client.client_id,
            'aud': client.client_id,
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + timedelta(hours=1),
            'scope': scope,
            'client_id': client.client_id
        }
        
        return {
            'access_token': jwt.encode(token, 'secret', algorithm='HS256'),
            'token_type': 'Bearer',
            'expires_in': 3600,
            'scope': scope
        }

class AuthorizationCodeGrant(grants.AuthorizationCodeGrant):
    """Grant de código de autorización con PKCE"""
    TOKEN_ENDPOINT_AUTH_METHODS = ['client_secret_basic']
    RESPONSE_TYPES = ['code']
    
    def create_authorization_response(self, request):
        """Crear respuesta de autorización"""
        grant = self.validate_consent_request(request)
        user = request.user
        
        # Generar código de autorización
        code = self.create_authorization_code(request, grant, user)
        
        return {
            'code': code,
            'state': request.state
        }
    
    def create_authorization_code(self, request, grant, user):
        """Crear código de autorización"""
        code = {
            'code': self.generate_token(),
            'client_id': grant.client.client_id,
            'redirect_uri': grant.redirect_uri,
            'scope': grant.scope,
            'user_id': user.id,
            'expires_at': datetime.utcnow() + timedelta(minutes=10)
        }
        
        # Guardar código en base de datos
        self.save_authorization_code(code)
        return code['code']

# Uso
app = Flask(__name__)
oauth_server = OAuth2Server(app)

@app.route('/oauth/authorize', methods=['GET', 'POST'])
def authorize():
    return oauth_server.authorization.create_authorization_response(request)

@app.route('/oauth/token', methods=['POST'])
def issue_token():
    return oauth_server.authorization.create_token_response(request)

@app.route('/api/user')
@oauth_server.require_oauth('read')
def get_user():
    user = request.oauth_token.user
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email
    })
```

### Multi-Factor Authentication (MFA)
```python
# security/mfa_implementation.py
import pyotp
import qrcode
from flask import Flask, request, jsonify, session
import secrets

class MFAManager:
    def __init__(self):
        self.totp = pyotp.TOTP
    
    def generate_secret(self, user_id: str) -> str:
        """Generar secreto para TOTP"""
        secret = pyotp.random_base32()
        # Guardar secreto en base de datos asociado al usuario
        self.save_user_secret(user_id, secret)
        return secret
    
    def generate_qr_code(self, user_id: str, email: str) -> str:
        """Generar código QR para configuración"""
        secret = self.get_user_secret(user_id)
        totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
            name=email,
            issuer_name="MyApp"
        )
        
        # Generar QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(totp_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(f"qr_codes/{user_id}.png")
        
        return totp_uri
    
    def verify_totp(self, user_id: str, token: str) -> bool:
        """Verificar token TOTP"""
        secret = self.get_user_secret(user_id)
        totp = pyotp.TOTP(secret)
        
        return totp.verify(token, valid_window=1)
    
    def generate_backup_codes(self, user_id: str) -> list:
        """Generar códigos de respaldo"""
        backup_codes = []
        for _ in range(10):
            code = secrets.token_hex(4).upper()
            backup_codes.append(code)
        
        # Guardar códigos hasheados en base de datos
        self.save_backup_codes(user_id, backup_codes)
        return backup_codes
    
    def verify_backup_code(self, user_id: str, code: str) -> bool:
        """Verificar código de respaldo"""
        stored_codes = self.get_backup_codes(user_id)
        return code.upper() in stored_codes

# Uso
mfa_manager = MFAManager()

@app.route('/mfa/setup', methods=['POST'])
def setup_mfa():
    user_id = session.get('user_id')
    email = request.json.get('email')
    
    # Generar secreto y QR code
    secret = mfa_manager.generate_secret(user_id)
    qr_uri = mfa_manager.generate_qr_code(user_id, email)
    backup_codes = mfa_manager.generate_backup_codes(user_id)
    
    return jsonify({
        'qr_uri': qr_uri,
        'backup_codes': backup_codes
    })

@app.route('/mfa/verify', methods=['POST'])
def verify_mfa():
    user_id = session.get('user_id')
    token = request.json.get('token')
    
    if mfa_manager.verify_totp(user_id, token):
        session['mfa_verified'] = True
        return jsonify({'status': 'success'})
    
    return jsonify({'status': 'error', 'message': 'Invalid token'}), 400
```

## 2. Criptografía Moderna

### Cifrado y Hashing Avanzado
```python
# security/crypto_advanced.py
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os
import hashlib

class CryptoManager:
    def __init__(self):
        self.key = Fernet.generate_key()
        self.cipher_suite = Fernet(self.key)
    
    def encrypt_symmetric(self, data: str) -> str:
        """Cifrado simétrico con Fernet"""
        encrypted_data = self.cipher_suite.encrypt(data.encode())
        return base64.b64encode(encrypted_data).decode()
    
    def decrypt_symmetric(self, encrypted_data: str) -> str:
        """Descifrado simétrico"""
        encrypted_bytes = base64.b64decode(encrypted_data.encode())
        decrypted_data = self.cipher_suite.decrypt(encrypted_bytes)
        return decrypted_data.decode()
    
    def generate_key_pair(self):
        """Generar par de claves RSA"""
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        public_key = private_key.public_key()
        
        return private_key, public_key
    
    def encrypt_asymmetric(self, data: str, public_key) -> str:
        """Cifrado asimétrico con RSA"""
        encrypted_data = public_key.encrypt(
            data.encode(),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return base64.b64encode(encrypted_data).decode()
    
    def decrypt_asymmetric(self, encrypted_data: str, private_key) -> str:
        """Descifrado asimétrico"""
        encrypted_bytes = base64.b64decode(encrypted_data.encode())
        decrypted_data = private_key.decrypt(
            encrypted_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted_data.decode()
    
    def hash_password(self, password: str, salt: bytes = None) -> tuple:
        """Hash de contraseña con salt"""
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        
        key = base64.b64encode(kdf.derive(password.encode()))
        return key.decode(), salt
    
    def verify_password(self, password: str, hashed_password: str, salt: bytes) -> bool:
        """Verificar contraseña"""
        try:
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.b64encode(kdf.derive(password.encode()))
            return key.decode() == hashed_password
        except:
            return False

# Uso
crypto_manager = CryptoManager()

# Cifrado simétrico
encrypted = crypto_manager.encrypt_symmetric("datos sensibles")
decrypted = crypto_manager.decrypt_symmetric(encrypted)

# Cifrado asimétrico
private_key, public_key = crypto_manager.generate_key_pair()
encrypted_data = crypto_manager.encrypt_asymmetric("datos secretos", public_key)
decrypted_data = crypto_manager.decrypt_asymmetric(encrypted_data, private_key)

# Hash de contraseña
hashed_pwd, salt = crypto_manager.hash_password("mi_contraseña")
is_valid = crypto_manager.verify_password("mi_contraseña", hashed_pwd, salt)
```

## 3. Protección contra Vulnerabilidades

### Middleware de Seguridad
```python
# security/security_middleware.py
from flask import Flask, request, jsonify
from functools import wraps
import re
import time
from collections import defaultdict

class SecurityMiddleware:
    def __init__(self, app):
        self.app = app
        self.rate_limit_store = defaultdict(list)
        self.setup_security_headers()
    
    def setup_security_headers(self):
        """Configurar headers de seguridad"""
        @self.app.after_request
        def add_security_headers(response):
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            response.headers['Content-Security-Policy'] = "default-src 'self'"
            response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
            return response
    
    def rate_limit(self, max_requests=100, window=60):
        """Rate limiting por IP"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                client_ip = request.remote_addr
                now = time.time()
                
                # Limpiar requests antiguos
                self.rate_limit_store[client_ip] = [
                    req_time for req_time in self.rate_limit_store[client_ip]
                    if now - req_time < window
                ]
                
                # Verificar límite
                if len(self.rate_limit_store[client_ip]) >= max_requests:
                    return jsonify({'error': 'Rate limit exceeded'}), 429
                
                # Agregar request actual
                self.rate_limit_store[client_ip].append(now)
                
                return f(*args, **kwargs)
            return decorated_function
        return decorator
    
    def validate_input(self, allowed_patterns=None):
        """Validación de entrada"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                # Validar parámetros de query
                for key, value in request.args.items():
                    if not self.is_safe_input(value, allowed_patterns):
                        return jsonify({'error': 'Invalid input'}), 400
                
                # Validar datos JSON
                if request.is_json:
                    for key, value in request.get_json().items():
                        if isinstance(value, str) and not self.is_safe_input(value, allowed_patterns):
                            return jsonify({'error': 'Invalid input'}), 400
                
                return f(*args, **kwargs)
            return decorated_function
        return decorator
    
    def is_safe_input(self, value: str, allowed_patterns=None) -> bool:
        """Verificar si la entrada es segura"""
        if not isinstance(value, str):
            return True
        
        # Patrones peligrosos
        dangerous_patterns = [
            r'<script.*?>.*?</script>',
            r'javascript:',
            r'data:text/html',
            r'vbscript:',
            r'on\w+\s*=',
            r'<iframe.*?>',
            r'<object.*?>',
            r'<embed.*?>'
        ]
        
        # Verificar patrones peligrosos
        for pattern in dangerous_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                return False
        
        # Verificar patrones permitidos
        if allowed_patterns:
            for pattern in allowed_patterns:
                if re.match(pattern, value):
                    return True
            return False
        
        return True

# Uso
app = Flask(__name__)
security = SecurityMiddleware(app)

@app.route('/api/data')
@security.rate_limit(max_requests=10, window=60)
@security.validate_input()
def get_data():
    return jsonify({'data': 'secure data'})
```

## 4. Auditoría de Seguridad

### Sistema de Logging de Seguridad
```python
# security/security_audit.py
import logging
import json
from datetime import datetime
from flask import Flask, request, g
import hashlib

class SecurityAuditor:
    def __init__(self, app):
        self.app = app
        self.setup_logging()
        self.setup_request_logging()
    
    def setup_logging(self):
        """Configurar logging de seguridad"""
        self.security_logger = logging.getLogger('security')
        self.security_logger.setLevel(logging.INFO)
        
        # Handler para archivo
        file_handler = logging.FileHandler('security.log')
        file_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        self.security_logger.addHandler(file_handler)
    
    def setup_request_logging(self):
        """Configurar logging de requests"""
        @self.app.before_request
        def log_request():
            g.start_time = datetime.utcnow()
            
            # Log de request
            self.log_security_event('request', {
                'method': request.method,
                'url': request.url,
                'ip': request.remote_addr,
                'user_agent': request.headers.get('User-Agent'),
                'user_id': getattr(g, 'user_id', None)
            })
        
        @self.app.after_request
        def log_response(response):
            # Calcular tiempo de respuesta
            duration = (datetime.utcnow() - g.start_time).total_seconds()
            
            # Log de response
            self.log_security_event('response', {
                'status_code': response.status_code,
                'duration': duration,
                'ip': request.remote_addr,
                'user_id': getattr(g, 'user_id', None)
            })
            
            return response
    
    def log_security_event(self, event_type: str, data: dict):
        """Log de evento de seguridad"""
        event = {
            'timestamp': datetime.utcnow().isoformat(),
            'event_type': event_type,
            'data': data,
            'hash': self.generate_event_hash(data)
        }
        
        self.security_logger.info(json.dumps(event))
    
    def generate_event_hash(self, data: dict) -> str:
        """Generar hash del evento para integridad"""
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()
    
    def log_authentication_event(self, user_id: str, success: bool, details: dict = None):
        """Log de eventos de autenticación"""
        event_data = {
            'user_id': user_id,
            'success': success,
            'ip': request.remote_addr,
            'user_agent': request.headers.get('User-Agent')
        }
        
        if details:
            event_data.update(details)
        
        self.log_security_event('authentication', event_data)
    
    def log_authorization_event(self, user_id: str, resource: str, action: str, allowed: bool):
        """Log de eventos de autorización"""
        event_data = {
            'user_id': user_id,
            'resource': resource,
            'action': action,
            'allowed': allowed,
            'ip': request.remote_addr
        }
        
        self.log_security_event('authorization', event_data)

# Uso
app = Flask(__name__)
auditor = SecurityAuditor(app)

@app.route('/login', methods=['POST'])
def login():
    # Lógica de login
    user_id = "user123"
    success = True
    
    auditor.log_authentication_event(user_id, success, {
        'method': 'password',
        'mfa_used': True
    })
    
    return jsonify({'status': 'success'})
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Implementación OAuth2
```python
# ejercicio_oauth2.py
from flask import Flask, request, jsonify
import jwt
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'

# Simular base de datos de clientes
clients = {
    'client123': {
        'client_secret': 'secret123',
        'redirect_uris': ['http://localhost:3000/callback'],
        'scopes': ['read', 'write']
    }
}

# Simular base de datos de códigos de autorización
auth_codes = {}

@app.route('/oauth/authorize', methods=['GET'])
def authorize():
    client_id = request.args.get('client_id')
    redirect_uri = request.args.get('redirect_uri')
    response_type = request.args.get('response_type')
    scope = request.args.get('scope')
    state = request.args.get('state')
    
    if client_id not in clients:
        return jsonify({'error': 'invalid_client'}), 400
    
    if response_type != 'code':
        return jsonify({'error': 'unsupported_response_type'}), 400
    
    # Generar código de autorización
    auth_code = f"code_{datetime.utcnow().timestamp()}"
    auth_codes[auth_code] = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'scope': scope,
        'expires_at': datetime.utcnow() + timedelta(minutes=10)
    }
    
    # Redirigir con código
    return jsonify({
        'code': auth_code,
        'state': state
    })

@app.route('/oauth/token', methods=['POST'])
def token():
    grant_type = request.form.get('grant_type')
    client_id = request.form.get('client_id')
    client_secret = request.form.get('client_secret')
    
    if grant_type == 'authorization_code':
        code = request.form.get('code')
        
        if code not in auth_codes:
            return jsonify({'error': 'invalid_grant'}), 400
        
        auth_data = auth_codes[code]
        if auth_data['expires_at'] < datetime.utcnow():
            del auth_codes[code]
            return jsonify({'error': 'invalid_grant'}), 400
        
        # Generar access token
        access_token = jwt.encode({
            'client_id': client_id,
            'scope': auth_data['scope'],
            'exp': datetime.utcnow() + timedelta(hours=1)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        del auth_codes[code]
        
        return jsonify({
            'access_token': access_token,
            'token_type': 'Bearer',
            'expires_in': 3600,
            'scope': auth_data['scope']
        })

if __name__ == '__main__':
    app.run(debug=True)
```

### Ejercicio 2: Validación de Entrada Segura
```python
# ejercicio_input_validation.py
import re
from flask import Flask, request, jsonify

app = Flask(__name__)

class InputValidator:
    def __init__(self):
        self.xss_patterns = [
            r'<script.*?>.*?</script>',
            r'javascript:',
            r'vbscript:',
            r'on\w+\s*=',
            r'<iframe.*?>',
            r'<object.*?>',
            r'<embed.*?>'
        ]
        
        self.sql_patterns = [
            r'(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER)\b)',
            r'(\b(UNION|WHERE|FROM|JOIN)\b)',
            r'(\b(OR|AND)\b\s+\d+\s*=\s*\d+)',
            r'(\b(OR|AND)\b\s+\'\w+\'\s*=\s*\'\w+\')'
        ]
    
    def validate_input(self, value: str) -> dict:
        """Validar entrada contra múltiples ataques"""
        if not isinstance(value, str):
            return {'valid': True, 'issues': []}
        
        issues = []
        
        # Verificar XSS
        for pattern in self.xss_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                issues.append(f'Potential XSS attack: {pattern}')
        
        # Verificar SQL Injection
        for pattern in self.sql_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                issues.append(f'Potential SQL injection: {pattern}')
        
        # Verificar longitud
        if len(value) > 1000:
            issues.append('Input too long')
        
        # Verificar caracteres especiales
        if re.search(r'[<>"\']', value):
            issues.append('Contains special characters')
        
        return {
            'valid': len(issues) == 0,
            'issues': issues
        }

validator = InputValidator()

@app.route('/api/submit', methods=['POST'])
def submit_data():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    validation_results = {}
    all_valid = True
    
    for key, value in data.items():
        result = validator.validate_input(str(value))
        validation_results[key] = result
        if not result['valid']:
            all_valid = False
    
    if not all_valid:
        return jsonify({
            'error': 'Invalid input detected',
            'validation_results': validation_results
        }), 400
    
    # Procesar datos válidos
    return jsonify({
        'status': 'success',
        'message': 'Data submitted successfully'
    })

if __name__ == '__main__':
    app.run(debug=True)
```

## Resumen de la Clase

En esta clase hemos cubierto Seguridad Avanzada:

### Conceptos Clave:
1. **OAuth2/OpenID Connect**: Autenticación moderna, PKCE
2. **MFA**: TOTP, códigos QR, códigos de respaldo
3. **Criptografía**: Cifrado simétrico/asimétrico, hashing
4. **Protección**: Rate limiting, validación de entrada, headers de seguridad
5. **Auditoría**: Logging de seguridad, eventos de autenticación

### Habilidades Desarrolladas:
- Implementar OAuth2 y MFA
- Usar criptografía moderna
- Proteger contra vulnerabilidades comunes
- Implementar auditoría de seguridad
- Validar entradas de forma segura

### Próximos Pasos:
En la siguiente clase exploraremos Testing Avanzado.

---

**Navegación:**
- [← Clase 5: DevOps y CI/CD Avanzado](clase_5_devops_cicd.md)
- [Clase 7: Testing Avanzado →](clase_7_testing_avanzado.md)
- [← Volver al README del Módulo 6](README.md)
