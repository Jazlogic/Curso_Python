# Clase 4: Seguridad y Criptografía

## Objetivos de la Clase
- Implementar sistemas de autenticación seguros
- Gestionar autorización y control de acceso
- Aplicar técnicas de criptografía
- Configurar HTTPS/TLS
- Implementar prácticas de seguridad OWASP

## 1. Autenticación

### JWT (JSON Web Tokens)
```python
import jwt
import datetime
from typing import Optional

class JWTAuth:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.algorithm = "HS256"
    
    def create_token(self, user_id: int, username: str, 
                    expires_in: int = 3600) -> str:
        payload = {
            'user_id': user_id,
            'username': username,
            'exp': datetime.datetime.utcnow() + 
                   datetime.timedelta(seconds=expires_in),
            'iat': datetime.datetime.utcnow()
        }
        return jwt.encode(payload, self.secret_key, 
                         algorithm=self.algorithm)
    
    def verify_token(self, token: str) -> Optional[dict]:
        try:
            return jwt.decode(token, self.secret_key, 
                            algorithms=[self.algorithm])
        except:
            return None

# Uso
auth = JWTAuth("mi_clave_secreta")
token = auth.create_token(1, "usuario1")
payload = auth.verify_token(token)
```

### OAuth2 Implementation
```python
import secrets
from dataclasses import dataclass
from typing import Dict

@dataclass
class OAuth2Client:
    client_id: str
    client_secret: str
    redirect_uri: str

class OAuth2Provider:
    def __init__(self):
        self.clients: Dict[str, OAuth2Client] = {}
        self.authorization_codes: Dict[str, dict] = {}
    
    def register_client(self, client: OAuth2Client):
        self.clients[client.client_id] = client
    
    def generate_authorization_code(self, client_id: str, 
                                  user_id: str) -> str:
        code = secrets.token_urlsafe(32)
        self.authorization_codes[code] = {
            'client_id': client_id,
            'user_id': user_id,
            'expires_at': datetime.datetime.utcnow() + 
                         datetime.timedelta(minutes=10)
        }
        return code
```

### MFA (Multi-Factor Authentication)
```python
import pyotp
import qrcode

class MFAService:
    def __init__(self):
        self.user_secrets: Dict[str, str] = {}
    
    def generate_secret(self, user_id: str) -> str:
        secret = pyotp.random_base32()
        self.user_secrets[user_id] = secret
        return secret
    
    def verify_totp(self, user_id: str, token: str) -> bool:
        secret = self.user_secrets.get(user_id)
        if not secret:
            return False
        totp = pyotp.TOTP(secret)
        return totp.verify(token)
```

## 2. Autorización

### RBAC (Role-Based Access Control)
```python
from enum import Enum
from typing import Set, Dict

class Permission(Enum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"

class Role:
    def __init__(self, name: str, permissions: Set[Permission]):
        self.name = name
        self.permissions = permissions

class RBACSystem:
    def __init__(self):
        self.roles: Dict[str, Role] = {}
        self.user_roles: Dict[str, Set[str]] = {}
    
    def create_role(self, role_name: str, permissions: Set[Permission]):
        self.roles[role_name] = Role(role_name, permissions)
    
    def assign_role_to_user(self, user_id: str, role_name: str):
        if user_id not in self.user_roles:
            self.user_roles[user_id] = set()
        self.user_roles[user_id].add(role_name)
    
    def check_permission(self, user_id: str, resource: str, 
                        permission: Permission) -> bool:
        if user_id not in self.user_roles:
            return False
        
        user_permissions = set()
        for role_name in self.user_roles[user_id]:
            role = self.roles.get(role_name)
            if role:
                user_permissions.update(role.permissions)
        
        return permission in user_permissions
```

## 3. Criptografía

### Hashing y Salt
```python
import hashlib
import secrets
import bcrypt

class PasswordManager:
    def __init__(self):
        self.hash_algorithm = "sha256"
    
    def generate_salt(self, length: int = 16) -> str:
        return secrets.token_hex(length)
    
    def hash_password(self, password: str, salt: str = None) -> tuple:
        if salt is None:
            salt = self.generate_salt()
        
        salted_password = password + salt
        hash_obj = hashlib.new(self.hash_algorithm)
        hash_obj.update(salted_password.encode('utf-8'))
        password_hash = hash_obj.hexdigest()
        
        return password_hash, salt
    
    def verify_password(self, password: str, stored_hash: str, 
                       stored_salt: str) -> bool:
        password_hash, _ = self.hash_password(password, stored_salt)
        return password_hash == stored_hash
    
    def hash_with_bcrypt(self, password: str) -> str:
        return bcrypt.hashpw(password.encode('utf-8'), 
                            bcrypt.gensalt()).decode('utf-8')
    
    def verify_bcrypt(self, password: str, stored_hash: str) -> bool:
        return bcrypt.checkpw(password.encode('utf-8'), 
                             stored_hash.encode('utf-8'))
```

### Encriptación Simétrica y Asimétrica
```python
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
import base64

class CryptoManager:
    def __init__(self):
        self.symmetric_key = Fernet.generate_key()
        self.cipher_suite = Fernet(self.symmetric_key)
        
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        self.public_key = self.private_key.public_key()
    
    def encrypt_symmetric(self, data: str) -> str:
        encrypted_data = self.cipher_suite.encrypt(data.encode())
        return base64.b64encode(encrypted_data).decode()
    
    def decrypt_symmetric(self, encrypted_data: str) -> str:
        encrypted_bytes = base64.b64decode(encrypted_data.encode())
        decrypted_data = self.cipher_suite.decrypt(encrypted_bytes)
        return decrypted_data.decode()
    
    def sign_data(self, data: str) -> str:
        signature = self.private_key.sign(
            data.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return base64.b64encode(signature).decode()
```

## 4. HTTPS/TLS

### Configuración de Certificados SSL
```python
import ssl
import socket
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
import datetime

class SSLManager:
    def __init__(self):
        self.cert_file = "certificate.pem"
        self.key_file = "private_key.pem"
    
    def create_self_signed_cert(self, common_name: str = "localhost"):
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "ES"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Mi Empresa"),
            x509.NameAttribute(NameOID.COMMON_NAME, common_name),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.datetime.utcnow()
        ).not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=365)
        ).sign(private_key, hashes.SHA256())
        
        with open(self.cert_file, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        with open(self.key_file, "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ))
        
        return self.cert_file, self.key_file
```

## 5. OWASP Security Practices

### Protección contra OWASP Top 10
```python
import re
import html
from typing import Optional

class SecurityValidator:
    def __init__(self):
        self.sql_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER)\b)",
            r"(\b(UNION|OR|AND)\b)",
            r"(--|#|/\*|\*/)",
        ]
        
        self.xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"javascript:",
            r"on\w+\s*=",
        ]
    
    def sanitize_input(self, input_data: str) -> str:
        sanitized = html.escape(input_data)
        sanitized = re.sub(r"[<>\"']", "", sanitized)
        return sanitized
    
    def validate_sql_injection(self, query: str) -> bool:
        query_lower = query.lower()
        for pattern in self.sql_patterns:
            if re.search(pattern, query_lower, re.IGNORECASE):
                return False
        return True
    
    def validate_xss(self, content: str) -> bool:
        for pattern in self.xss_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return False
        return True
    
    def generate_csrf_token(self) -> str:
        return secrets.token_urlsafe(32)
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Autenticación Completo
```python
class SecureAuthSystem:
    def __init__(self):
        self.jwt_auth = JWTAuth("clave_super_secreta")
        self.password_mgr = PasswordManager()
        self.mfa = MFAService()
        self.rbac = RBACSystem()
        self.users = {}
    
    def register_user(self, username: str, password: str, 
                     email: str) -> bool:
        if username in self.users:
            return False
        
        password_hash, salt = self.password_mgr.hash_password(password)
        mfa_secret = self.mfa.generate_secret(username)
        
        self.users[username] = {
            'password_hash': password_hash,
            'salt': salt,
            'email': email,
            'mfa_secret': mfa_secret,
            'enabled': True
        }
        
        self.rbac.assign_role_to_user(username, "user")
        return True
    
    def authenticate(self, username: str, password: str, 
                    mfa_token: str = None) -> Optional[str]:
        if username not in self.users:
            return None
        
        user = self.users[username]
        
        if not self.password_mgr.verify_password(
            password, user['password_hash'], user['salt']
        ):
            return None
        
        if mfa_token and not self.mfa.verify_totp(username, mfa_token):
            return None
        
        return self.jwt_auth.create_token(
            user_id=hash(username), 
            username=username
        )

# Implementar sistema completo
auth_system = SecureAuthSystem()
auth_system.register_user("admin", "password123", "admin@email.com")
token = auth_system.authenticate("admin", "password123")
print(f"Token: {token}")
```

### Ejercicio 2: API Segura con Middleware
```python
from functools import wraps
from flask import Flask, request, jsonify, g

app = Flask(__name__)
security = SecurityValidator()
auth_system = SecureAuthSystem()

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token or not token.startswith('Bearer '):
            return jsonify({'error': 'Token requerido'}), 401
        
        token = token.split(' ')[1]
        payload = auth_system.jwt_auth.verify_token(token)
        if not payload:
            return jsonify({'error': 'Token inválido'}), 401
        
        g.user = payload
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/users', methods=['POST'])
@require_auth
def create_user():
    data = request.get_json()
    
    username = security.sanitize_input(data.get('username', ''))
    email = security.sanitize_input(data.get('email', ''))
    
    if not username or not email:
        return jsonify({'error': 'Datos requeridos'}), 400
    
    success = auth_system.register_user(
        username, data.get('password', ''), email
    )
    
    if success:
        return jsonify({'message': 'Usuario creado'}), 201
    else:
        return jsonify({'error': 'Usuario ya existe'}), 409

if __name__ == '__main__':
    app.run(debug=True, ssl_context='adhoc')
```

### Ejercicio 3: Sistema de Auditoría de Seguridad
```python
import logging
from datetime import datetime
from dataclasses import dataclass
from typing import List

@dataclass
class SecurityEvent:
    timestamp: datetime
    event_type: str
    user_id: str
    ip_address: str
    details: dict
    severity: str

class SecurityAuditor:
    def __init__(self):
        self.events: List[SecurityEvent] = []
        
        logging.basicConfig(
            filename='security_audit.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('security_auditor')
    
    def log_event(self, event_type: str, user_id: str, 
                  ip_address: str, details: dict, severity: str = "INFO"):
        event = SecurityEvent(
            timestamp=datetime.utcnow(),
            event_type=event_type,
            user_id=user_id,
            ip_address=ip_address,
            details=details,
            severity=severity
        )
        
        self.events.append(event)
        
        log_message = f"{event_type} - User: {user_id} - IP: {ip_address} - {details}"
        if severity == "ERROR":
            self.logger.error(log_message)
        elif severity == "WARNING":
            self.logger.warning(log_message)
        else:
            self.logger.info(log_message)
    
    def detect_suspicious_activity(self, user_id: str, 
                                 time_window_minutes: int = 5) -> bool:
        cutoff_time = datetime.utcnow() - datetime.timedelta(
            minutes=time_window_minutes
        )
        
        recent_events = [
            event for event in self.events
            if event.user_id == user_id and event.timestamp > cutoff_time
        ]
        
        failed_logins = [
            event for event in recent_events
            if event.event_type == "LOGIN_FAILED"
        ]
        
        if len(failed_logins) >= 3:
            return True
        
        unique_ips = set(event.ip_address for event in recent_events)
        if len(unique_ips) > 2:
            return True
        
        return False

# Uso del auditor
auditor = SecurityAuditor()
auditor.log_event("LOGIN_SUCCESS", "user1", "192.168.1.100", 
                  {"method": "password"}, "INFO")
auditor.log_event("LOGIN_FAILED", "user2", "192.168.1.101", 
                  {"reason": "invalid_password"}, "WARNING")

is_suspicious = auditor.detect_suspicious_activity("user2")
print(f"Actividad sospechosa: {is_suspicious}")
```

## Resumen de la Clase

En esta clase hemos cubierto los fundamentos de seguridad y criptografía en Python:

### Conceptos Clave:
1. **Autenticación**: JWT, OAuth2, MFA
2. **Autorización**: RBAC, control de acceso granular
3. **Criptografía**: Hashing, encriptación simétrica/asimétrica
4. **HTTPS/TLS**: Certificados SSL, servidores seguros
5. **OWASP**: Protección contra vulnerabilidades comunes

### Habilidades Desarrolladas:
- Implementar sistemas de autenticación seguros
- Gestionar permisos y roles de usuario
- Aplicar técnicas de criptografía
- Configurar conexiones HTTPS
- Implementar prácticas de seguridad OWASP
- Crear sistemas de auditoría de seguridad

### Próximos Pasos:
En la siguiente clase exploraremos **Testing de Integración** para asegurar la calidad y seguridad de nuestras aplicaciones empresariales.

---

**Navegación:**
- [← Clase 3: Bases de Datos Avanzadas](clase_3_bases_datos_avanzadas.md)
- [Clase 5: Testing de Integración →](clase_5_testing_integracion.md)
- [← Volver al README del Módulo 5](README.md)
