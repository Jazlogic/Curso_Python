# Clase 8: Seguridad Avanzada

## Objetivos de la Clase
- Implementar autenticación OAuth2 y JWT
- Crear sistemas de autorización RBAC
- Implementar encriptación y hashing seguro
- Crear sistemas de detección de intrusiones
- Implementar auditoría de seguridad

## 1. OAuth2 y JWT

### OAuth2 Implementation
```python
# security/oauth2/oauth2_client.py
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional, List
import secrets

class OAuth2Service:
    def __init__(self):
        self.secret_key = secrets.token_urlsafe(32)
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
        
        # Simular base de datos de usuarios
        self.users_db = {
            "admin": {
                "username": "admin",
                "email": "admin@example.com",
                "hashed_password": self.pwd_context.hash("admin123"),
                "roles": ["admin", "user"],
                "permissions": ["read", "write", "delete"]
            },
            "user1": {
                "username": "user1",
                "email": "user1@example.com",
                "hashed_password": self.pwd_context.hash("user123"),
                "roles": ["user"],
                "permissions": ["read"]
            }
        }
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verificar contraseña"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def get_user(self, username: str):
        """Obtener usuario de la BD"""
        if username in self.users_db:
            return self.users_db[username]
        return None
    
    def authenticate_user(self, username: str, password: str):
        """Autenticar usuario"""
        user = self.get_user(username)
        if not user:
            return False
        if not self.verify_password(password, user["hashed_password"]):
            return False
        return user
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """Crear token de acceso"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str):
        """Verificar token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            username: str = payload.get("sub")
            if username is None:
                return None
            return self.get_user(username)
        except JWTError:
            return None
    
    def get_current_user(self, token: str = Depends(OAuth2PasswordBearer(tokenUrl="token"))):
        """Obtener usuario actual"""
        user = self.verify_token(token)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user

# Ejemplo de uso
oauth2_service = OAuth2Service()

# Crear token
user = oauth2_service.authenticate_user("admin", "admin123")
if user:
    access_token = oauth2_service.create_access_token(
        data={"sub": user["username"]},
        expires_delta=timedelta(minutes=30)
    )
    print(f"Access Token: {access_token}")

# Verificar token
current_user = oauth2_service.get_current_user(access_token)
print(f"Current User: {current_user['username']}")
```

## 2. RBAC (Role-Based Access Control)

### RBAC Implementation
```python
# security/rbac/rbac_system.py
from typing import Dict, List, Set, Optional
from enum import Enum
import json

class Permission(Enum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"

class Resource(Enum):
    USERS = "users"
    PRODUCTS = "products"
    ORDERS = "orders"
    REPORTS = "reports"

class RBACSystem:
    def __init__(self):
        self.roles = {}
        self.user_roles = {}
        self.resource_permissions = {}
        self.setup_default_roles()
    
    def setup_default_roles(self):
        """Configurar roles por defecto"""
        # Rol Admin
        self.roles["admin"] = {
            "name": "admin",
            "description": "Administrator with full access",
            "permissions": {
                Resource.USERS: [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN],
                Resource.PRODUCTS: [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN],
                Resource.ORDERS: [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN],
                Resource.REPORTS: [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN]
            }
        }
        
        # Rol Manager
        self.roles["manager"] = {
            "name": "manager",
            "description": "Manager with limited admin access",
            "permissions": {
                Resource.USERS: [Permission.READ, Permission.WRITE],
                Resource.PRODUCTS: [Permission.READ, Permission.WRITE, Permission.DELETE],
                Resource.ORDERS: [Permission.READ, Permission.WRITE],
                Resource.REPORTS: [Permission.READ, Permission.WRITE]
            }
        }
        
        # Rol User
        self.roles["user"] = {
            "name": "user",
            "description": "Regular user with basic access",
            "permissions": {
                Resource.USERS: [Permission.READ],
                Resource.PRODUCTS: [Permission.READ],
                Resource.ORDERS: [Permission.READ, Permission.WRITE],
                Resource.REPORTS: [Permission.READ]
            }
        }
    
    def assign_role_to_user(self, user_id: str, role_name: str) -> bool:
        """Asignar rol a usuario"""
        if role_name not in self.roles:
            return False
        
        if user_id not in self.user_roles:
            self.user_roles[user_id] = []
        
        if role_name not in self.user_roles[user_id]:
            self.user_roles[user_id].append(role_name)
        
        return True
    
    def remove_role_from_user(self, user_id: str, role_name: str) -> bool:
        """Remover rol de usuario"""
        if user_id in self.user_roles and role_name in self.user_roles[user_id]:
            self.user_roles[user_id].remove(role_name)
            return True
        return False
    
    def get_user_roles(self, user_id: str) -> List[str]:
        """Obtener roles de usuario"""
        return self.user_roles.get(user_id, [])
    
    def check_permission(self, user_id: str, resource: Resource, permission: Permission) -> bool:
        """Verificar permiso de usuario"""
        user_roles = self.get_user_roles(user_id)
        
        for role_name in user_roles:
            if role_name in self.roles:
                role = self.roles[role_name]
                if resource in role["permissions"]:
                    if permission in role["permissions"][resource]:
                        return True
        
        return False
    
    def add_custom_role(self, role_name: str, description: str, permissions: Dict[Resource, List[Permission]]):
        """Agregar rol personalizado"""
        self.roles[role_name] = {
            "name": role_name,
            "description": description,
            "permissions": permissions
        }
    
    def get_user_permissions(self, user_id: str) -> Dict[Resource, List[Permission]]:
        """Obtener todos los permisos de un usuario"""
        user_roles = self.get_user_roles(user_id)
        all_permissions = {}
        
        for role_name in user_roles:
            if role_name in self.roles:
                role = self.roles[role_name]
                for resource, permissions in role["permissions"].items():
                    if resource not in all_permissions:
                        all_permissions[resource] = []
                    for permission in permissions:
                        if permission not in all_permissions[resource]:
                            all_permissions[resource].append(permission)
        
        return all_permissions

# Ejemplo de uso
rbac_system = RBACSystem()

# Asignar roles
rbac_system.assign_role_to_user("user123", "admin")
rbac_system.assign_role_to_user("user456", "manager")
rbac_system.assign_role_to_user("user789", "user")

# Verificar permisos
print(f"User123 can delete users: {rbac_system.check_permission('user123', Resource.USERS, Permission.DELETE)}")
print(f"User456 can delete users: {rbac_system.check_permission('user456', Resource.USERS, Permission.DELETE)}")
print(f"User789 can delete users: {rbac_system.check_permission('user789', Resource.USERS, Permission.DELETE)}")

# Obtener permisos completos
user_permissions = rbac_system.get_user_permissions("user123")
print(f"User123 permissions: {user_permissions}")
```

## 3. Encriptación y Hashing

### Security Implementation
```python
# security/encryption/security_utils.py
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
import base64
import os
import hashlib
import secrets

class SecurityUtils:
    def __init__(self):
        self.symmetric_key = Fernet.generate_key()
        self.cipher_suite = Fernet(self.symmetric_key)
        
        # Generar par de claves RSA
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        self.public_key = self.private_key.public_key()
    
    def hash_password(self, password: str) -> str:
        """Hash seguro de contraseña"""
        salt = os.urandom(32)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return base64.urlsafe_b64encode(salt + key).decode()
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verificar contraseña hasheada"""
        try:
            decoded = base64.urlsafe_b64decode(hashed.encode())
            salt = decoded[:32]
            stored_key = decoded[32:]
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            return key == stored_key
        except:
            return False
    
    def encrypt_symmetric(self, data: str) -> str:
        """Encriptar datos simétricamente"""
        return self.cipher_suite.encrypt(data.encode()).decode()
    
    def decrypt_symmetric(self, encrypted_data: str) -> str:
        """Desencriptar datos simétricamente"""
        return self.cipher_suite.decrypt(encrypted_data.encode()).decode()
    
    def encrypt_asymmetric(self, data: str) -> str:
        """Encriptar datos asimétricamente"""
        encrypted = self.public_key.encrypt(
            data.encode(),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return base64.b64encode(encrypted).decode()
    
    def decrypt_asymmetric(self, encrypted_data: str) -> str:
        """Desencriptar datos asimétricamente"""
        encrypted_bytes = base64.b64decode(encrypted_data.encode())
        decrypted = self.private_key.decrypt(
            encrypted_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted.decode()
    
    def generate_secure_token(self, length: int = 32) -> str:
        """Generar token seguro"""
        return secrets.token_urlsafe(length)
    
    def hash_file(self, file_path: str) -> str:
        """Calcular hash SHA-256 de archivo"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()

# Ejemplo de uso
security_utils = SecurityUtils()

# Hash de contraseña
password = "my_secure_password"
hashed_password = security_utils.hash_password(password)
print(f"Hashed password: {hashed_password}")
print(f"Password verification: {security_utils.verify_password(password, hashed_password)}")

# Encriptación simétrica
data = "sensitive data"
encrypted = security_utils.encrypt_symmetric(data)
decrypted = security_utils.decrypt_symmetric(encrypted)
print(f"Original: {data}")
print(f"Encrypted: {encrypted}")
print(f"Decrypted: {decrypted}")

# Encriptación asimétrica
encrypted_asym = security_utils.encrypt_asymmetric(data)
decrypted_asym = security_utils.decrypt_asymmetric(encrypted_asym)
print(f"Asymmetric encrypted: {encrypted_asym}")
print(f"Asymmetric decrypted: {decrypted_asym}")

# Token seguro
secure_token = security_utils.generate_secure_token()
print(f"Secure token: {secure_token}")
```

## 4. Detección de Intrusiones

### IDS Implementation
```python
# security/ids/intrusion_detection.py
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Set
import re
import ipaddress

class IntrusionDetectionSystem:
    def __init__(self):
        self.failed_attempts = {}
        self.suspicious_ips = set()
        self.blocked_ips = set()
        self.attack_patterns = {
            "sql_injection": [
                r"(\b(union|select|insert|update|delete|drop|create|alter)\b)",
                r"(--|#|/\*|\*/)",
                r"(\b(and|or)\b\s+\d+\s*[=<>])"
            ],
            "xss": [
                r"(<script[^>]*>.*?</script>)",
                r"(javascript:)",
                r"(on\w+\s*=)"
            ],
            "path_traversal": [
                r"(\.\./|\.\.\\)",
                r"(/etc/passwd|/etc/shadow)",
                r"(c:\\windows\\system32)"
            ]
        }
        self.rate_limits = {
            "login_attempts": {"max": 5, "window": 300},  # 5 intentos en 5 minutos
            "api_requests": {"max": 100, "window": 60},   # 100 requests en 1 minuto
            "file_uploads": {"max": 10, "window": 300}    # 10 uploads en 5 minutos
        }
    
    def check_sql_injection(self, input_data: str) -> bool:
        """Detectar inyección SQL"""
        for pattern in self.attack_patterns["sql_injection"]:
            if re.search(pattern, input_data, re.IGNORECASE):
                return True
        return False
    
    def check_xss(self, input_data: str) -> bool:
        """Detectar XSS"""
        for pattern in self.attack_patterns["xss"]:
            if re.search(pattern, input_data, re.IGNORECASE):
                return True
        return False
    
    def check_path_traversal(self, input_data: str) -> bool:
        """Detectar path traversal"""
        for pattern in self.attack_patterns["path_traversal"]:
            if re.search(pattern, input_data, re.IGNORECASE):
                return True
        return False
    
    def check_rate_limit(self, ip: str, action: str) -> bool:
        """Verificar límite de tasa"""
        if action not in self.rate_limits:
            return True
        
        current_time = time.time()
        limit_config = self.rate_limits[action]
        
        if ip not in self.failed_attempts:
            self.failed_attempts[ip] = {}
        
        if action not in self.failed_attempts[ip]:
            self.failed_attempts[ip][action] = []
        
        # Limpiar intentos antiguos
        window_start = current_time - limit_config["window"]
        self.failed_attempts[ip][action] = [
            attempt_time for attempt_time in self.failed_attempts[ip][action]
            if attempt_time > window_start
        ]
        
        # Verificar límite
        if len(self.failed_attempts[ip][action]) >= limit_config["max"]:
            return False
        
        # Agregar intento actual
        self.failed_attempts[ip][action].append(current_time)
        return True
    
    def is_ip_blocked(self, ip: str) -> bool:
        """Verificar si IP está bloqueada"""
        return ip in self.blocked_ips
    
    def block_ip(self, ip: str, reason: str):
        """Bloquear IP"""
        self.blocked_ips.add(ip)
        self.log_security_event("ip_blocked", {
            "ip": ip,
            "reason": reason,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def unblock_ip(self, ip: str):
        """Desbloquear IP"""
        if ip in self.blocked_ips:
            self.blocked_ips.remove(ip)
            self.log_security_event("ip_unblocked", {
                "ip": ip,
                "timestamp": datetime.utcnow().isoformat()
            })
    
    def analyze_request(self, ip: str, method: str, path: str, headers: Dict, body: str = "") -> Dict:
        """Analizar request en busca de amenazas"""
        threats = []
        
        # Verificar si IP está bloqueada
        if self.is_ip_blocked(ip):
            threats.append("blocked_ip")
        
        # Verificar límites de tasa
        if not self.check_rate_limit(ip, "api_requests"):
            threats.append("rate_limit_exceeded")
            self.block_ip(ip, "Rate limit exceeded")
        
        # Verificar inyección SQL
        if self.check_sql_injection(path) or self.check_sql_injection(body):
            threats.append("sql_injection")
            self.block_ip(ip, "SQL injection detected")
        
        # Verificar XSS
        if self.check_xss(path) or self.check_xss(body):
            threats.append("xss")
            self.block_ip(ip, "XSS detected")
        
        # Verificar path traversal
        if self.check_path_traversal(path):
            threats.append("path_traversal")
            self.block_ip(ip, "Path traversal detected")
        
        # Verificar headers sospechosos
        suspicious_headers = ["x-forwarded-for", "x-real-ip", "x-forwarded-host"]
        for header in suspicious_headers:
            if header in headers and headers[header] != ip:
                threats.append("header_manipulation")
        
        return {
            "ip": ip,
            "method": method,
            "path": path,
            "threats": threats,
            "timestamp": datetime.utcnow().isoformat(),
            "blocked": len(threats) > 0
        }
    
    def log_security_event(self, event_type: str, data: Dict):
        """Registrar evento de seguridad"""
        event = {
            "event_type": event_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
        print(f"SECURITY EVENT: {json.dumps(event, indent=2)}")
    
    def get_security_report(self) -> Dict:
        """Obtener reporte de seguridad"""
        return {
            "blocked_ips": list(self.blocked_ips),
            "suspicious_ips": list(self.suspicious_ips),
            "failed_attempts": self.failed_attempts,
            "timestamp": datetime.utcnow().isoformat()
        }

# Ejemplo de uso
ids = IntrusionDetectionSystem()

# Analizar requests
request1 = ids.analyze_request(
    "192.168.1.100",
    "GET",
    "/api/users?id=1' OR 1=1--",
    {"user-agent": "Mozilla/5.0"}
)

request2 = ids.analyze_request(
    "192.168.1.101",
    "POST",
    "/api/login",
    {"content-type": "application/json"},
    '{"username": "admin", "password": "admin"}'
)

print(f"Request 1 threats: {request1['threats']}")
print(f"Request 2 threats: {request2['threats']}")

# Verificar límites de tasa
for i in range(6):
    allowed = ids.check_rate_limit("192.168.1.102", "login_attempts")
    print(f"Login attempt {i+1}: {'Allowed' if allowed else 'Blocked'}")

# Reporte de seguridad
report = ids.get_security_report()
print(f"Security report: {json.dumps(report, indent=2)}")
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Sistema de Seguridad Completo
```python
# ejercicio_security_system.py
import time
import threading
import random
from datetime import datetime
import json

class SecuritySystem:
    def __init__(self):
        self.oauth2_service = OAuth2Service()
        self.rbac_system = RBACSystem()
        self.security_utils = SecurityUtils()
        self.ids = IntrusionDetectionSystem()
        
        # Configurar usuarios de prueba
        self.setup_test_users()
    
    def setup_test_users(self):
        """Configurar usuarios de prueba"""
        # Asignar roles
        self.rbac_system.assign_role_to_user("admin_user", "admin")
        self.rbac_system.assign_role_to_user("manager_user", "manager")
        self.rbac_system.assign_role_to_user("regular_user", "user")
    
    def secure_api_endpoint(self, user_id: str, resource: Resource, permission: Permission, 
                          request_data: str = "") -> Dict:
        """Endpoint seguro con múltiples capas de seguridad"""
        # 1. Verificar autenticación
        if not self.oauth2_service.get_user(user_id):
            return {"success": False, "error": "Authentication failed"}
        
        # 2. Verificar autorización RBAC
        if not self.rbac_system.check_permission(user_id, resource, permission):
            return {"success": False, "error": "Insufficient permissions"}
        
        # 3. Verificar detección de intrusiones
        analysis = self.ids.analyze_request(
            "192.168.1.100",  # IP simulada
            "POST",
            f"/api/{resource.value}",
            {"user-id": user_id},
            request_data
        )
        
        if analysis["blocked"]:
            return {"success": False, "error": "Security threat detected", "threats": analysis["threats"]}
        
        # 4. Encriptar datos sensibles
        if request_data:
            encrypted_data = self.security_utils.encrypt_symmetric(request_data)
        else:
            encrypted_data = ""
        
        # 5. Registrar evento de seguridad
        self.ids.log_security_event("secure_access", {
            "user_id": user_id,
            "resource": resource.value,
            "permission": permission.value,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return {
            "success": True,
            "message": "Access granted",
            "encrypted_data": encrypted_data,
            "user_permissions": self.rbac_system.get_user_permissions(user_id)
        }
    
    def simulate_attack_scenarios(self):
        """Simular escenarios de ataque"""
        print("Simulating attack scenarios...")
        
        # Escenario 1: Intento de inyección SQL
        print("\n1. SQL Injection Attempt:")
        result = self.secure_api_endpoint(
            "regular_user",
            Resource.USERS,
            Permission.READ,
            "'; DROP TABLE users; --"
        )
        print(f"Result: {result}")
        
        # Escenario 2: Usuario sin permisos
        print("\n2. Unauthorized Access Attempt:")
        result = self.secure_api_endpoint(
            "regular_user",
            Resource.USERS,
            Permission.DELETE
        )
        print(f"Result: {result}")
        
        # Escenario 3: Rate limiting
        print("\n3. Rate Limiting Test:")
        for i in range(6):
            allowed = self.ids.check_rate_limit("192.168.1.103", "api_requests")
            print(f"Request {i+1}: {'Allowed' if allowed else 'Blocked'}")
        
        # Escenario 4: Acceso legítimo
        print("\n4. Legitimate Access:")
        result = self.secure_api_endpoint(
            "admin_user",
            Resource.USERS,
            Permission.READ,
            "get_user_data"
        )
        print(f"Result: {result}")
    
    def run_security_demo(self):
        """Ejecutar demostración de seguridad"""
        print("="*50)
        print("SECURITY SYSTEM DEMONSTRATION")
        print("="*50)
        
        # Simular escenarios de ataque
        self.simulate_attack_scenarios()
        
        # Mostrar reporte final
        print("\n" + "="*50)
        print("FINAL SECURITY REPORT")
        print("="*50)
        
        security_report = self.ids.get_security_report()
        print(f"Blocked IPs: {len(security_report['blocked_ips'])}")
        print(f"Suspicious IPs: {len(security_report['suspicious_ips'])}")
        print(f"Failed Attempts: {len(security_report['failed_attempts'])}")
        
        # Mostrar permisos de usuarios
        print(f"\nUser Permissions:")
        for user_id in ["admin_user", "manager_user", "regular_user"]:
            permissions = self.rbac_system.get_user_permissions(user_id)
            print(f"  {user_id}: {permissions}")

def main():
    security_system = SecuritySystem()
    security_system.run_security_demo()

if __name__ == "__main__":
    main()
```

## Resumen de la Clase

En esta clase hemos cubierto Seguridad Avanzada:

### Conceptos Clave:
1. **OAuth2 y JWT**: Autenticación y autorización moderna
2. **RBAC**: Control de acceso basado en roles
3. **Encriptación**: Hashing y encriptación segura
4. **IDS**: Detección de intrusiones en tiempo real
5. **Auditoría**: Registro de eventos de seguridad

### Habilidades Desarrolladas:
- Implementar autenticación OAuth2 con JWT
- Crear sistemas de autorización RBAC
- Implementar encriptación y hashing seguro
- Crear sistemas de detección de intrusiones
- Implementar auditoría de seguridad

### Próximos Pasos:
En la siguiente clase exploraremos Patrones Avanzados.

---

**Navegación:**
- [← Clase 7: Monitoreo y Observabilidad](clase_7_monitoreo_observabilidad.md)
- [Clase 9: Patrones Avanzados →](clase_9_patrones_avanzados.md)
