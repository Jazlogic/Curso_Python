# Clase 9: Gestión de Configuraciones y Secretos

## Objetivos de la Clase
- Implementar gestión centralizada de configuraciones
- Crear sistemas de gestión de secretos
- Implementar encriptación y rotación de claves
- Crear validación y versionado de configuraciones
- Implementar auditoría de accesos

## 1. Gestión Centralizada de Configuraciones

### Configuration Management System
```python
# config/configuration_manager.py
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
import json
import yaml
import os
import hashlib
from enum import Enum
import asyncio
import threading

class ConfigType(Enum):
    JSON = "json"
    YAML = "yaml"
    ENV = "env"
    INI = "ini"

class ConfigScope(Enum):
    GLOBAL = "global"
    ENVIRONMENT = "environment"
    SERVICE = "service"
    INSTANCE = "instance"

@dataclass
class ConfigurationItem:
    """Elemento de configuración"""
    key: str
    value: Any
    type: str
    scope: str
    environment: str
    version: int
    created_at: datetime
    updated_at: datetime
    checksum: str
    metadata: Dict[str, Any]

class ConfigurationManager:
    """Gestor centralizado de configuraciones"""
    
    def __init__(self):
        self.configurations: Dict[str, ConfigurationItem] = {}
        self.environments: List[str] = ["development", "staging", "production"]
        self.config_history: Dict[str, List[ConfigurationItem]] = {}
        self.lock = threading.RLock()
        
        # Configurar configuraciones por defecto
        self._setup_default_configs()
    
    def _setup_default_configs(self):
        """Configurar configuraciones por defecto"""
        default_configs = {
            "database.host": "localhost",
            "database.port": 5432,
            "database.name": "app_db",
            "redis.host": "localhost",
            "redis.port": 6379,
            "api.timeout": 30,
            "logging.level": "INFO",
            "cache.ttl": 3600
        }
        
        for key, value in default_configs.items():
            self.set_config(key, value, ConfigScope.GLOBAL, "development")
    
    def set_config(self, key: str, value: Any, scope: ConfigScope, 
                   environment: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Establecer configuración"""
        with self.lock:
            # Generar checksum
            value_str = json.dumps(value, sort_keys=True)
            checksum = hashlib.md5(value_str.encode()).hexdigest()
            
            # Crear o actualizar configuración
            if key in self.configurations:
                config = self.configurations[key]
                config.value = value
                config.updated_at = datetime.now(timezone.utc)
                config.checksum = checksum
                config.version += 1
                if metadata:
                    config.metadata.update(metadata)
            else:
                config = ConfigurationItem(
                    key=key,
                    value=value,
                    type=type(value).__name__,
                    scope=scope.value,
                    environment=environment,
                    version=1,
                    created_at=datetime.now(timezone.utc),
                    updated_at=datetime.now(timezone.utc),
                    checksum=checksum,
                    metadata=metadata or {}
                )
                self.configurations[key] = config
            
            # Agregar al historial
            if key not in self.config_history:
                self.config_history[key] = []
            self.config_history[key].append(config)
            
            return config.checksum
    
    def get_config(self, key: str, environment: str = "development", 
                   default: Any = None) -> Any:
        """Obtener configuración"""
        with self.lock:
            if key in self.configurations:
                config = self.configurations[key]
                if config.environment == environment or config.scope == "global":
                    return config.value
            return default
    
    def get_configs_by_scope(self, scope: ConfigScope, environment: str) -> Dict[str, Any]:
        """Obtener configuraciones por scope"""
        with self.lock:
            result = {}
            for key, config in self.configurations.items():
                if (config.scope == scope.value and 
                    (config.environment == environment or config.scope == "global")):
                    result[key] = config.value
            return result
    
    def delete_config(self, key: str) -> bool:
        """Eliminar configuración"""
        with self.lock:
            if key in self.configurations:
                del self.configurations[key]
                return True
            return False
    
    def export_configs(self, environment: str, format: ConfigType = ConfigType.JSON) -> str:
        """Exportar configuraciones"""
        configs = {}
        
        for key, config in self.configurations.items():
            if config.environment == environment or config.scope == "global":
                configs[key] = config.value
        
        if format == ConfigType.JSON:
            return json.dumps(configs, indent=2)
        elif format == ConfigType.YAML:
            return yaml.dump(configs, default_flow_style=False)
        else:
            return str(configs)
    
    def import_configs(self, config_data: str, format: ConfigType, 
                       environment: str, scope: ConfigScope):
        """Importar configuraciones"""
        try:
            if format == ConfigType.JSON:
                configs = json.loads(config_data)
            elif format == ConfigType.YAML:
                configs = yaml.safe_load(config_data)
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            for key, value in configs.items():
                self.set_config(key, value, scope, environment)
                
        except Exception as e:
            raise ValueError(f"Error importing configs: {e}")
    
    def get_config_history(self, key: str) -> List[Dict[str, Any]]:
        """Obtener historial de configuración"""
        if key in self.config_history:
            return [asdict(config) for config in self.config_history[key]]
        return []
    
    def validate_configs(self, environment: str) -> Dict[str, List[str]]:
        """Validar configuraciones"""
        errors = {}
        
        # Validaciones básicas
        required_configs = ["database.host", "database.port", "api.timeout"]
        
        for required in required_configs:
            if not self.get_config(required, environment):
                if "missing" not in errors:
                    errors["missing"] = []
                errors["missing"].append(required)
        
        # Validaciones de tipo
        for key, config in self.configurations.items():
            if config.environment == environment or config.scope == "global":
                if key == "database.port" and not isinstance(config.value, int):
                    if "type_errors" not in errors:
                        errors["type_errors"] = []
                    errors["type_errors"].append(f"{key}: expected int, got {type(config.value).__name__}")
        
        return errors

# Ejemplo de uso
def demo_configuration_manager():
    print("=" * 50)
    print("CONFIGURATION MANAGER DEMONSTRATION")
    print("=" * 50)
    
    # Crear gestor de configuraciones
    config_manager = ConfigurationManager()
    
    # Establecer configuraciones
    print("\n1. Setting configurations...")
    config_manager.set_config("app.name", "MyApp", ConfigScope.GLOBAL, "development")
    config_manager.set_config("database.host", "prod-db.example.com", ConfigScope.SERVICE, "production")
    config_manager.set_config("api.rate_limit", 1000, ConfigScope.SERVICE, "production")
    config_manager.set_config("cache.enabled", True, ConfigScope.ENVIRONMENT, "staging")
    
    # Obtener configuraciones
    print(f"\n2. Getting configurations:")
    print(f"  app.name: {config_manager.get_config('app.name')}")
    print(f"  database.host (dev): {config_manager.get_config('database.host', 'development')}")
    print(f"  database.host (prod): {config_manager.get_config('database.host', 'production')}")
    
    # Exportar configuraciones
    print(f"\n3. Exporting configurations:")
    json_configs = config_manager.export_configs("development", ConfigType.JSON)
    print(f"  Development configs (JSON): {len(json_configs)} characters")
    
    # Validar configuraciones
    print(f"\n4. Validating configurations:")
    errors = config_manager.validate_configs("development")
    if errors:
        for error_type, error_list in errors.items():
            print(f"  {error_type}: {error_list}")
    else:
        print("  All configurations are valid!")
    
    print("\nConfiguration manager demonstration completed!")

if __name__ == "__main__":
    demo_configuration_manager()
```

## 2. Gestión de Secretos

### Secrets Management System
```python
# config/secrets_manager.py
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import asyncio
import time
import random
import hashlib
import base64
from enum import Enum
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class SecretType(Enum):
    PASSWORD = "password"
    API_KEY = "api_key"
    DATABASE_CREDENTIALS = "database_credentials"
    SSL_CERTIFICATE = "ssl_certificate"
    ENCRYPTION_KEY = "encryption_key"

class SecretStatus(Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"
    ROTATING = "rotating"

@dataclass
class Secret:
    """Secreto"""
    id: str
    name: str
    type: str
    value: str
    encrypted_value: str
    status: str
    created_at: datetime
    expires_at: Optional[datetime]
    last_rotated: datetime
    rotation_interval: int  # días
    access_count: int
    metadata: Dict[str, Any]

class SecretsManager:
    """Gestor de secretos"""
    
    def __init__(self, master_key: Optional[str] = None):
        self.secrets: Dict[str, Secret] = {}
        self.access_log: List[Dict[str, Any]] = []
        self.encryption_key = master_key or Fernet.generate_key()
        self.cipher_suite = Fernet(self.encryption_key)
        
        # Configurar secretos por defecto
        self._setup_default_secrets()
    
    def _setup_default_secrets(self):
        """Configurar secretos por defecto"""
        default_secrets = {
            "database_password": {
                "type": SecretType.DATABASE_CREDENTIALS,
                "value": "default_password_123",
                "rotation_interval": 90
            },
            "api_key": {
                "type": SecretType.API_KEY,
                "value": "sk_default_api_key_456",
                "rotation_interval": 365
            }
        }
        
        for name, config in default_secrets.items():
            self.create_secret(
                name=name,
                secret_type=config["type"],
                value=config["value"],
                rotation_interval=config["rotation_interval"]
            )
    
    def create_secret(self, name: str, secret_type: SecretType, value: str,
                      rotation_interval: int = 90, expires_at: Optional[datetime] = None,
                      metadata: Optional[Dict[str, Any]] = None) -> str:
        """Crear secreto"""
        try:
            # Generar ID único
            secret_id = f"secret_{int(time.time())}_{random.randint(1000, 9999)}"
            
            # Encriptar valor
            encrypted_value = self._encrypt_value(value)
            
            # Crear secreto
            secret = Secret(
                id=secret_id,
                name=name,
                type=secret_type.value,
                value=value,
                encrypted_value=encrypted_value,
                status=SecretStatus.ACTIVE.value,
                created_at=datetime.now(timezone.utc),
                expires_at=expires_at,
                last_rotated=datetime.now(timezone.utc),
                rotation_interval=rotation_interval,
                access_count=0,
                metadata=metadata or {}
            )
            
            self.secrets[secret_id] = secret
            return secret_id
            
        except Exception as e:
            raise ValueError(f"Error creating secret: {e}")
    
    def _encrypt_value(self, value: str) -> str:
        """Encriptar valor"""
        return self.cipher_suite.encrypt(value.encode()).decode()
    
    def _decrypt_value(self, encrypted_value: str) -> str:
        """Desencriptar valor"""
        return self.cipher_suite.decrypt(encrypted_value.encode()).decode()
    
    def get_secret(self, secret_id: str, audit: bool = True) -> Optional[str]:
        """Obtener secreto"""
        if secret_id in self.secrets:
            secret = self.secrets[secret_id]
            
            # Verificar estado
            if secret.status != SecretStatus.ACTIVE.value:
                return None
            
            # Verificar expiración
            if secret.expires_at and datetime.now(timezone.utc) > secret.expires_at:
                secret.status = SecretStatus.EXPIRED.value
                return None
            
            # Incrementar contador de acceso
            secret.access_count += 1
            
            # Registrar acceso si se solicita auditoría
            if audit:
                self._log_access(secret_id, "read", True)
            
            return secret.value
        
        if audit:
            self._log_access(secret_id, "read", False)
        
        return None
    
    def _log_access(self, secret_id: str, action: str, success: bool):
        """Registrar acceso"""
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "secret_id": secret_id,
            "action": action,
            "success": success,
            "ip_address": "127.0.0.1"  # Simulado
        }
        self.access_log.append(log_entry)
    
    def rotate_secret(self, secret_id: str, new_value: str) -> bool:
        """Rotar secreto"""
        if secret_id not in self.secrets:
            return False
        
        secret = self.secrets[secret_id]
        
        try:
            # Marcar como rotando
            secret.status = SecretStatus.ROTATING.value
            
            # Encriptar nuevo valor
            new_encrypted_value = self._encrypt_value(new_value)
            
            # Actualizar secreto
            secret.value = new_value
            secret.encrypted_value = new_encrypted_value
            secret.last_rotated = datetime.now(timezone.utc)
            secret.status = SecretStatus.ACTIVE.value
            
            # Registrar rotación
            self._log_access(secret_id, "rotate", True)
            
            return True
            
        except Exception as e:
            secret.status = SecretStatus.ACTIVE.value
            self._log_access(secret_id, "rotate", False)
            return False
    
    def revoke_secret(self, secret_id: str) -> bool:
        """Revocar secreto"""
        if secret_id not in self.secrets:
            return False
        
        secret = self.secrets[secret_id]
        secret.status = SecretStatus.REVOKED.value
        
        # Registrar revocación
        self._log_access(secret_id, "revoke", True)
        
        return True
    
    def get_secrets_by_type(self, secret_type: SecretType) -> List[Dict[str, Any]]:
        """Obtener secretos por tipo"""
        result = []
        for secret in self.secrets.values():
            if secret.type == secret_type.value:
                result.append({
                    "id": secret.id,
                    "name": secret.name,
                    "status": secret.status,
                    "created_at": secret.created_at.isoformat(),
                    "last_rotated": secret.last_rotated.isoformat(),
                    "access_count": secret.access_count
                })
        return result
    
    def get_access_log(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Obtener log de accesos"""
        logs = self.access_log
        
        if filters:
            if "secret_id" in filters:
                logs = [log for log in logs if log["secret_id"] == filters["secret_id"]]
            if "action" in filters:
                logs = [log for log in logs if log["action"] == filters["action"]]
            if "success" in filters:
                logs = [log for log in logs if log["success"] == filters["success"]]
        
        return logs
    
    def check_expiring_secrets(self, days_ahead: int = 30) -> List[Dict[str, Any]]:
        """Verificar secretos próximos a expirar"""
        expiring = []
        threshold = datetime.now(timezone.utc) + timedelta(days=days_ahead)
        
        for secret in self.secrets.values():
            if secret.expires_at and secret.expires_at <= threshold:
                expiring.append({
                    "id": secret.id,
                    "name": secret.name,
                    "expires_at": secret.expires_at.isoformat(),
                    "days_until_expiry": (secret.expires_at - datetime.now(timezone.utc)).days
                })
        
        return expiring

# Ejemplo de uso
def demo_secrets_manager():
    print("=" * 50)
    print("SECRETS MANAGER DEMONSTRATION")
    print("=" * 50)
    
    # Crear gestor de secretos
    secrets_manager = SecretsManager()
    
    # Crear secretos
    print("\n1. Creating secrets...")
    secret_ids = []
    
    # Secreto de base de datos
    db_secret_id = secrets_manager.create_secret(
        name="production_db_password",
        secret_type=SecretType.DATABASE_CREDENTIALS,
        value="super_secure_password_789",
        rotation_interval=60
    )
    secret_ids.append(db_secret_id)
    print(f"  Created database secret: {db_secret_id}")
    
    # API key
    api_secret_id = secrets_manager.create_secret(
        name="stripe_api_key",
        secret_type=SecretType.API_KEY,
        value="sk_live_stripe_key_123",
        rotation_interval=180
    )
    secret_ids.append(api_secret_id)
    print(f"  Created API key secret: {api_secret_id}")
    
    # Obtener secretos
    print(f"\n2. Retrieving secrets:")
    for secret_id in secret_ids:
        value = secrets_manager.get_secret(secret_id)
        if value:
            print(f"  {secret_id}: {value[:10]}...")
    
    # Rotar secreto
    print(f"\n3. Rotating secret...")
    success = secrets_manager.rotate_secret(db_secret_id, "new_secure_password_456")
    print(f"  Secret rotation: {'✓' if success else '✗'}")
    
    # Verificar nuevo valor
    new_value = secrets_manager.get_secret(db_secret_id)
    print(f"  New value: {new_value[:10]}...")
    
    # Mostrar log de accesos
    print(f"\n4. Access Log:")
    access_log = secrets_manager.get_access_log()
    for entry in access_log[-5:]:  # Últimos 5 accesos
        print(f"  {entry['timestamp']}: {entry['action']} {entry['secret_id']} - {'✓' if entry['success'] else '✗'}")
    
    print("\nSecrets manager demonstration completed!")

if __name__ == "__main__":
    demo_secrets_manager()
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de Configuración y Secretos Completo
```python
# ejercicio_config_secrets_system.py
import asyncio
import time
import random
from typing import List, Dict, Any, Optional
import json

class ConfigurationSecretsSystem:
    def __init__(self):
        self.config_manager = ConfigurationManager()
        self.secrets_manager = SecretsManager()
        
        # Configurar sistema integrado
        self.setup_integrated_system()
    
    def setup_integrated_system(self):
        """Configurar sistema integrado"""
        print("Setting up integrated configuration and secrets system...")
        
        # Configurar configuraciones por ambiente
        environments = ["development", "staging", "production"]
        
        for env in environments:
            # Configuraciones de base de datos
            self.config_manager.set_config(
                f"database.host.{env}",
                f"{env}-db.example.com",
                ConfigScope.ENVIRONMENT,
                env
            )
            
            # Configuraciones de API
            self.config_manager.set_config(
                f"api.timeout.{env}",
                random.randint(30, 120),
                ConfigScope.ENVIRONMENT,
                env
            )
            
            # Configuraciones de caché
            self.config_manager.set_config(
                f"cache.ttl.{env}",
                random.randint(300, 3600),
                ConfigScope.ENVIRONMENT,
                env
            )
        
        # Crear secretos por ambiente
        for env in environments:
            # Secretos de base de datos
            self.secrets_manager.create_secret(
                name=f"{env}_db_password",
                secret_type=SecretType.DATABASE_CREDENTIALS,
                value=f"password_for_{env}_123",
                rotation_interval=random.randint(30, 90)
            )
            
            # API keys
            self.secrets_manager.create_secret(
                name=f"{env}_api_key",
                secret_type=SecretType.API_KEY,
                value=f"api_key_for_{env}_456",
                rotation_interval=random.randint(180, 365)
            )
        
        print("Integrated system setup completed!")
    
    async def simulate_configuration_changes(self, num_changes: int = 20):
        """Simular cambios de configuración"""
        print(f"\nSimulating {num_changes} configuration changes...")
        
        changes = []
        start_time = time.time()
        
        config_keys = [
            "app.feature_flags", "logging.level", "monitoring.enabled",
            "security.max_attempts", "performance.threads", "network.timeout"
        ]
        
        for i in range(num_changes):
            # Seleccionar configuración aleatoria
            config_key = random.choice(config_keys)
            new_value = self._generate_config_value(config_key)
            environment = random.choice(["development", "staging", "production"])
            scope = random.choice(list(ConfigScope))
            
            # Cambiar configuración
            checksum = self.config_manager.set_config(
                config_key, new_value, scope, environment
            )
            
            changes.append({
                "change_id": i + 1,
                "config_key": config_key,
                "new_value": new_value,
                "environment": environment,
                "scope": scope.value,
                "checksum": checksum,
                "timestamp": time.time()
            })
            
            # Pequeña pausa entre cambios
            await asyncio.sleep(0.1)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Configuration changes completed in {duration:.2f}s")
        print(f"Rate: {num_changes/duration:.2f} changes/second")
        
        return changes
    
    def _generate_config_value(self, config_key: str) -> Any:
        """Generar valor de configuración"""
        if "feature_flags" in config_key:
            return random.choice([True, False])
        elif "level" in config_key:
            return random.choice(["DEBUG", "INFO", "WARNING", "ERROR"])
        elif "enabled" in config_key:
            return random.choice([True, False])
        elif "max_attempts" in config_key:
            return random.randint(3, 10)
        elif "threads" in config_key:
            return random.randint(1, 16)
        elif "timeout" in config_key:
            return random.randint(5, 60)
        else:
            return f"value_{random.randint(100, 999)}"
    
    async def simulate_secret_operations(self, num_operations: int = 15):
        """Simular operaciones con secretos"""
        print(f"\nSimulating {num_operations} secret operations...")
        
        operations = []
        start_time = time.time()
        
        # Obtener todos los secretos
        all_secrets = list(self.secrets_manager.secrets.keys())
        
        for i in range(num_operations):
            operation_type = random.choice(["read", "rotate", "revoke"])
            secret_id = random.choice(all_secrets)
            
            if operation_type == "read":
                # Leer secreto
                value = self.secrets_manager.get_secret(secret_id)
                operations.append({
                    "operation_id": i + 1,
                    "type": "read",
                    "secret_id": secret_id,
                    "success": value is not None,
                    "timestamp": time.time()
                })
            
            elif operation_type == "rotate":
                # Rotar secreto
                new_value = f"new_value_{random.randint(1000, 9999)}"
                success = self.secrets_manager.rotate_secret(secret_id, new_value)
                operations.append({
                    "operation_id": i + 1,
                    "type": "rotate",
                    "secret_id": secret_id,
                    "success": success,
                    "timestamp": time.time()
                })
            
            elif operation_type == "revoke":
                # Revocar secreto
                success = self.secrets_manager.revoke_secret(secret_id)
                operations.append({
                    "operation_id": i + 1,
                    "type": "revoke",
                    "secret_id": secret_id,
                    "success": success,
                    "timestamp": time.time()
                })
            
            # Pequeña pausa entre operaciones
            await asyncio.sleep(0.1)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Secret operations completed in {duration:.2f}s")
        print(f"Rate: {num_operations/duration:.2f} operations/second")
        
        return operations
    
    def analyze_system_performance(self, config_changes: List[Dict[str, Any]], 
                                 secret_operations: List[Dict[str, Any]]):
        """Analizar rendimiento del sistema"""
        print("\n" + "="*50)
        print("SYSTEM PERFORMANCE ANALYSIS")
        print("="*50)
        
        # 1. Análisis de cambios de configuración
        print("\n1. Configuration Changes Analysis:")
        scope_counts = {}
        environment_counts = {}
        
        for change in config_changes:
            scope = change["scope"]
            environment = change["environment"]
            
            scope_counts[scope] = scope_counts.get(scope, 0) + 1
            environment_counts[environment] = environment_counts.get(environment, 0) + 1
        
        print("  Changes by Scope:")
        for scope, count in scope_counts.items():
            print(f"    {scope}: {count} changes")
        
        print("  Changes by Environment:")
        for env, count in environment_counts.items():
            print(f"    {env}: {count} changes")
        
        # 2. Análisis de operaciones de secretos
        print(f"\n2. Secret Operations Analysis:")
        operation_counts = {}
        success_counts = {}
        
        for operation in secret_operations:
            op_type = operation["type"]
            success = operation["success"]
            
            operation_counts[op_type] = operation_counts.get(op_type, 0) + 1
            if op_type not in success_counts:
                success_counts[op_type] = {"total": 0, "success": 0}
            success_counts[op_type]["total"] += 1
            if success:
                success_counts[op_type]["success"] += 1
        
        for op_type, counts in success_counts.items():
            success_rate = counts["success"] / counts["total"] * 100
            print(f"  {op_type}: {counts['success']}/{counts['total']} ({success_rate:.1f}% success)")
        
        # 3. Estado de configuraciones
        print(f"\n3. Configuration Status:")
        for env in ["development", "staging", "production"]:
            configs = self.config_manager.get_configs_by_scope(ConfigScope.ENVIRONMENT, env)
            print(f"  {env}: {len(configs)} environment-specific configs")
        
        # 4. Estado de secretos
        print(f"\n4. Secrets Status:")
        for secret_type in SecretType:
            secrets = self.secrets_manager.get_secrets_by_type(secret_type)
            active_secrets = [s for s in secrets if s["status"] == "active"]
            print(f"  {secret_type.value}: {len(active_secrets)}/{len(secrets)} active")
        
        # 5. Secretos próximos a expirar
        expiring_secrets = self.secrets_manager.check_expiring_secrets(60)
        if expiring_secrets:
            print(f"\n5. Secrets Expiring Soon (60 days):")
            for secret in expiring_secrets:
                print(f"  {secret['name']}: expires in {secret['days_until_expiry']} days")
        else:
            print(f"\n5. Secrets Expiring Soon: None in next 60 days")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("CONFIGURATION AND SECRETS SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Simular cambios de configuración
        config_changes = await self.simulate_configuration_changes(25)
        
        # 2. Simular operaciones con secretos
        secret_operations = await self.simulate_secret_operations(20)
        
        # 3. Analizar rendimiento
        self.analyze_system_performance(config_changes, secret_operations)
        
        # 4. Mostrar información del sistema
        print(f"\n6. System Information:")
        print(f"  Total Configurations: {len(self.config_manager.configurations)}")
        print(f"  Total Secrets: {len(self.secrets_manager.secrets)}")
        print(f"  Access Log Entries: {len(self.secrets_manager.access_log)}")
        print(f"  Configuration History: {sum(len(history) for history in self.config_manager.config_history.values())}")
        
        print("\nConfiguration and secrets system demonstration completed!")

async def main():
    system = ConfigurationSecretsSystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Gestión de Configuraciones y Secretos:

### Conceptos Clave:
1. **Gestión Centralizada**: Configuraciones por scope y ambiente
2. **Gestión de Secretos**: Encriptación, rotación, revocación
3. **Validación**: Verificación de configuraciones
4. **Auditoría**: Log de accesos y cambios
5. **Versionado**: Historial de configuraciones

### Habilidades Desarrolladas:
- Implementar gestión centralizada de configuraciones
- Crear sistemas de gestión de secretos
- Gestionar encriptación y rotación de claves
- Validar y versionar configuraciones
- Implementar auditoría de accesos

### Próximos Pasos:
En la siguiente clase exploraremos APIs de Escala Empresarial.

---

**Navegación:**
- [← Clase 8: Sistemas de Backup y Recuperación](clase_8_backup_recuperacion.md)
- [Clase 10: APIs de Escala Empresarial →](clase_10_apis_escala_empresarial.md)
