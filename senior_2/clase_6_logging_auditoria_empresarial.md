# Clase 6: Logging y Auditoría Empresarial

## Objetivos de la Clase
- Implementar sistemas de logging estructurado
- Crear auditoría de seguridad y compliance
- Implementar correlación de logs y traces
- Crear alertas y notificaciones inteligentes
- Implementar retención y archivo de logs

## 1. Sistemas de Logging Estructurado

### Structured Logging System
```python
# logging/structured_logging.py
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
import logging
import uuid
import traceback
import sys
from enum import Enum
import asyncio
import threading

class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class LogCategory(Enum):
    APPLICATION = "application"
    SECURITY = "security"
    PERFORMANCE = "performance"
    BUSINESS = "business"
    SYSTEM = "system"
    AUDIT = "audit"

@dataclass
class LogContext:
    """Contexto de logging para correlación"""
    trace_id: str
    span_id: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    correlation_id: Optional[str] = None

@dataclass
class StructuredLogEntry:
    """Entrada de log estructurado"""
    timestamp: str
    level: str
    category: str
    message: str
    context: Dict[str, Any]
    metadata: Dict[str, Any]
    source: str
    version: str

class StructuredLogger:
    """Logger estructurado avanzado"""
    
    def __init__(self, service_name: str, service_version: str = "1.0.0"):
        self.service_name = service_name
        self.service_version = service_version
        self.log_handlers: List[LogHandler] = []
        self.context_stack: List[LogContext] = []
        self.context_lock = threading.Lock()
        
        # Configurar logging estándar
        self._setup_standard_logging()
    
    def _setup_standard_logging(self):
        """Configurar logging estándar de Python"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.standard_logger = logging.getLogger(self.service_name)
    
    def add_handler(self, handler: 'LogHandler'):
        """Agregar manejador de logs"""
        self.log_handlers.append(handler)
    
    def push_context(self, context: LogContext):
        """Agregar contexto al stack"""
        with self.context_lock:
            self.context_stack.append(context)
    
    def pop_context(self) -> Optional[LogContext]:
        """Remover y retornar contexto del stack"""
        with self.context_lock:
            return self.context_stack.pop() if self.context_stack else None
    
    def get_current_context(self) -> Optional[LogContext]:
        """Obtener contexto actual"""
        with self.context_lock:
            return self.context_stack[-1] if self.context_stack else None
    
    def log(self, level: LogLevel, category: LogCategory, message: str, 
            metadata: Optional[Dict[str, Any]] = None, 
            context: Optional[LogContext] = None):
        """Registrar log estructurado"""
        try:
            # Usar contexto actual si no se proporciona uno
            if context is None:
                context = self.get_current_context()
            
            # Crear entrada de log
            log_entry = StructuredLogEntry(
                timestamp=datetime.now(timezone.utc).isoformat(),
                level=level.value,
                category=category.value,
                message=message,
                context=asdict(context) if context else {},
                metadata=metadata or {},
                source=self.service_name,
                version=self.service_version
            )
            
            # Enviar a todos los manejadores
            for handler in self.log_handlers:
                try:
                    handler.handle(log_entry)
                except Exception as e:
                    # Fallback a logging estándar
                    self.standard_logger.error(f"Handler error: {e}")
            
            # También usar logging estándar como fallback
            self._log_to_standard(log_entry)
            
        except Exception as e:
            # Fallback crítico
            print(f"Critical logging error: {e}", file=sys.stderr)
    
    def _log_to_standard(self, log_entry: StructuredLogEntry):
        """Log a sistema estándar de Python"""
        level_map = {
            LogLevel.DEBUG: logging.DEBUG,
            LogLevel.INFO: logging.INFO,
            LogLevel.WARNING: logging.WARNING,
            LogLevel.ERROR: logging.ERROR,
            LogLevel.CRITICAL: logging.CRITICAL
        }
        
        log_level = level_map.get(LogLevel(log_entry.level), logging.INFO)
        self.standard_logger.log(log_level, log_entry.message)
    
    # Métodos de conveniencia
    def debug(self, category: LogCategory, message: str, **kwargs):
        self.log(LogLevel.DEBUG, category, message, **kwargs)
    
    def info(self, category: LogCategory, message: str, **kwargs):
        self.log(LogLevel.INFO, category, message, **kwargs)
    
    def warning(self, category: LogCategory, message: str, **kwargs):
        self.log(LogLevel.WARNING, category, message, **kwargs)
    
    def error(self, category: LogCategory, message: str, **kwargs):
        self.log(LogLevel.ERROR, category, message, **kwargs)
    
    def critical(self, category: LogCategory, message: str, **kwargs):
        self.log(LogLevel.CRITICAL, category, message, **kwargs)
    
    def log_exception(self, category: LogCategory, message: str, exception: Exception, **kwargs):
        """Log de excepción con stack trace"""
        metadata = kwargs.get('metadata', {})
        metadata.update({
            'exception_type': type(exception).__name__,
            'exception_message': str(exception),
            'stack_trace': traceback.format_exc()
        })
        
        self.error(category, message, metadata=metadata, **kwargs)

class LogHandler:
    """Manejador base para logs"""
    
    def handle(self, log_entry: StructuredLogEntry):
        """Manejar entrada de log"""
        raise NotImplementedError

class ConsoleLogHandler(LogHandler):
    """Manejador para consola con formato JSON"""
    
    def handle(self, log_entry: StructuredLogEntry):
        """Mostrar log en consola"""
        print(json.dumps(asdict(log_entry), indent=2))

class FileLogHandler(LogHandler):
    """Manejador para archivos"""
    
    def __init__(self, filename: str, max_size_mb: int = 100, backup_count: int = 5):
        self.filename = filename
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.backup_count = backup_count
        self.current_size = 0
        self.lock = threading.Lock()
        
        # Crear archivo si no existe
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Asegurar que el archivo existe"""
        try:
            with open(self.filename, 'a') as f:
                pass
        except Exception as e:
            print(f"Error creating log file: {e}")
    
    def handle(self, log_entry: StructuredLogEntry):
        """Escribir log a archivo"""
        try:
            with self.lock:
                # Verificar tamaño del archivo
                if self.current_size > self.max_size_bytes:
                    self._rotate_log_file()
                
                # Escribir log
                with open(self.filename, 'a', encoding='utf-8') as f:
                    json_line = json.dumps(asdict(log_entry)) + '\n'
                    f.write(json_line)
                    f.flush()
                    
                    # Actualizar tamaño
                    self.current_size += len(json_line.encode('utf-8'))
                    
        except Exception as e:
            print(f"Error writing to log file: {e}")
    
    def _rotate_log_file(self):
        """Rotar archivo de log"""
        try:
            # Remover archivo de backup más antiguo
            for i in range(self.backup_count - 1, 0, -1):
                old_name = f"{self.filename}.{i}"
                new_name = f"{self.filename}.{i + 1}"
                if os.path.exists(old_name):
                    os.rename(old_name, new_name)
            
            # Renombrar archivo actual
            backup_name = f"{self.filename}.1"
            os.rename(self.filename, backup_name)
            
            # Crear nuevo archivo
            self._ensure_file_exists()
            self.current_size = 0
            
        except Exception as e:
            print(f"Error rotating log file: {e}")

class ElasticsearchLogHandler(LogHandler):
    """Manejador para Elasticsearch (simulado)"""
    
    def __init__(self, index_prefix: str = "logs"):
        self.index_prefix = index_prefix
        self.logs_buffer: List[Dict[str, Any]] = []
        self.buffer_size = 100
        self.lock = threading.Lock()
    
    def handle(self, log_entry: StructuredLogEntry):
        """Agregar log al buffer y enviar si está lleno"""
        with self.lock:
            self.logs_buffer.append(asdict(log_entry))
            
            if len(self.logs_buffer) >= self.buffer_size:
                self._flush_buffer()
    
    def _flush_buffer(self):
        """Enviar logs del buffer a Elasticsearch"""
        try:
            # Simular envío a Elasticsearch
            logs_to_send = self.logs_buffer.copy()
            self.logs_buffer.clear()
            
            # Simular procesamiento
            print(f"Sending {len(logs_to_send)} logs to Elasticsearch...")
            
            # En implementación real, aquí se enviarían a Elasticsearch
            for log in logs_to_send:
                # Simular indexación
                pass
                
        except Exception as e:
            print(f"Error flushing logs to Elasticsearch: {e}")
            # Revertir logs al buffer en caso de error
            with self.lock:
                self.logs_buffer.extend(logs_to_send)

# Ejemplo de uso
def demo_structured_logging():
    print("=" * 50)
    print("STRUCTURED LOGGING DEMONSTRATION")
    print("=" * 50)
    
    # Crear logger estructurado
    logger = StructuredLogger("user-service", "2.1.0")
    
    # Agregar manejadores
    logger.add_handler(ConsoleLogHandler())
    logger.add_handler(FileLogHandler("logs/app.log"))
    logger.add_handler(ElasticsearchLogHandler("app-logs"))
    
    # Crear contexto de logging
    context = LogContext(
        trace_id=str(uuid.uuid4()),
        span_id=str(uuid.uuid4()),
        user_id="user_123",
        session_id="session_456",
        request_id="req_789"
    )
    
    # Agregar contexto
    logger.push_context(context)
    
    # Registrar logs
    logger.info(LogCategory.BUSINESS, "User login successful", 
                metadata={"login_method": "password", "ip_address": "192.168.1.100"})
    
    logger.info(LogCategory.PERFORMANCE, "Database query executed", 
                metadata={"query_time_ms": 45, "rows_returned": 1})
    
    logger.warning(LogCategory.SECURITY, "Failed login attempt", 
                   metadata={"ip_address": "192.168.1.101", "attempts": 3})
    
    # Log de excepción
    try:
        raise ValueError("Invalid user input")
    except Exception as e:
        logger.log_exception(LogCategory.APPLICATION, "Error processing user request", e,
                           metadata={"endpoint": "/api/users", "method": "POST"})
    
    # Remover contexto
    logger.pop_context()
    
    print("\nStructured logging demonstration completed!")

if __name__ == "__main__":
    demo_structured_logging()
```

## 2. Auditoría de Seguridad y Compliance

### Security Audit System
```python
# logging/security_audit.py
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import json
import hashlib
import uuid
from enum import Enum
import asyncio

class AuditEventType(Enum):
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    PERMISSION_GRANTED = "permission_granted"
    PERMISSION_REVOKED = "permission_revoked"
    DATA_ACCESSED = "data_accessed"
    DATA_MODIFIED = "data_modified"
    SYSTEM_CONFIG_CHANGED = "system_config_changed"
    SECURITY_EVENT = "security_event"

class AuditSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class AuditEvent:
    """Evento de auditoría"""
    event_id: str
    timestamp: str
    event_type: str
    severity: str
    user_id: Optional[str]
    session_id: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    resource: Optional[str]
    action: str
    details: Dict[str, Any]
    outcome: str
    risk_score: float

class SecurityAuditor:
    """Auditor de seguridad y compliance"""
    
    def __init__(self):
        self.audit_events: List[AuditEvent] = []
        self.security_rules: Dict[str, Dict[str, Any]] = {}
        self.compliance_requirements: Dict[str, List[str]] = {}
        self.risk_thresholds: Dict[str, float] = {}
        self.alert_handlers: List[callable] = []
        
        # Configurar reglas de seguridad por defecto
        self._setup_default_security_rules()
    
    def _setup_default_security_rules(self):
        """Configurar reglas de seguridad por defecto"""
        self.security_rules = {
            "failed_login_threshold": {
                "max_attempts": 5,
                "time_window_minutes": 15,
                "action": "block_ip"
            },
            "suspicious_activity": {
                "unusual_hours": True,
                "multiple_locations": True,
                "action": "flag_for_review"
            },
            "data_access_monitoring": {
                "sensitive_data_access": True,
                "bulk_data_export": True,
                "action": "log_and_alert"
            }
        }
        
        self.risk_thresholds = {
            "low": 0.3,
            "medium": 0.6,
            "high": 0.8,
            "critical": 0.9
        }
    
    def record_audit_event(self, event_type: AuditEventType, user_id: Optional[str] = None,
                          session_id: Optional[str] = None, ip_address: Optional[str] = None,
                          user_agent: Optional[str] = None, resource: Optional[str] = None,
                          action: str = "", details: Optional[Dict[str, Any]] = None,
                          outcome: str = "success") -> str:
        """Registrar evento de auditoría"""
        try:
            # Calcular score de riesgo
            risk_score = self._calculate_risk_score(event_type, user_id, ip_address, details)
            
            # Crear evento de auditoría
            audit_event = AuditEvent(
                event_id=str(uuid.uuid4()),
                timestamp=datetime.now(timezone.utc).isoformat(),
                event_type=event_type.value,
                severity=self._determine_severity(risk_score),
                user_id=user_id,
                session_id=session_id,
                ip_address=ip_address,
                user_agent=user_agent,
                resource=resource,
                action=action,
                details=details or {},
                outcome=outcome,
                risk_score=risk_score
            )
            
            # Agregar evento
            self.audit_events.append(audit_event)
            
            # Verificar reglas de seguridad
            self._check_security_rules(audit_event)
            
            # Verificar compliance
            self._check_compliance_requirements(audit_event)
            
            return audit_event.event_id
            
        except Exception as e:
            print(f"Error recording audit event: {e}")
            return ""
    
    def _calculate_risk_score(self, event_type: AuditEventType, user_id: Optional[str],
                             ip_address: Optional[str], details: Optional[Dict[str, Any]]) -> float:
        """Calcular score de riesgo del evento"""
        risk_score = 0.0
        
        # Factor por tipo de evento
        event_risk_factors = {
            AuditEventType.USER_LOGIN: 0.1,
            AuditEventType.USER_LOGOUT: 0.0,
            AuditEventType.USER_CREATED: 0.3,
            AuditEventType.USER_DELETED: 0.8,
            AuditEventType.PERMISSION_GRANTED: 0.6,
            AuditEventType.DATA_ACCESSED: 0.4,
            AuditEventType.DATA_MODIFIED: 0.7,
            AuditEventType.SECURITY_EVENT: 0.9
        }
        
        risk_score += event_risk_factors.get(event_type, 0.5)
        
        # Factor por IP (simular blacklist)
        if ip_address and self._is_suspicious_ip(ip_address):
            risk_score += 0.3
        
        # Factor por detalles del evento
        if details:
            if details.get("sensitive_data", False):
                risk_score += 0.2
            if details.get("bulk_operation", False):
                risk_score += 0.3
            if details.get("unusual_time", False):
                risk_score += 0.2
        
        return min(1.0, risk_score)
    
    def _is_suspicious_ip(self, ip_address: str) -> bool:
        """Verificar si una IP es sospechosa"""
        # Simular verificación de IP
        suspicious_ips = ["192.168.1.100", "10.0.0.50"]
        return ip_address in suspicious_ips
    
    def _determine_severity(self, risk_score: float) -> str:
        """Determinar severidad basada en score de riesgo"""
        if risk_score >= self.risk_thresholds["critical"]:
            return "critical"
        elif risk_score >= self.risk_thresholds["high"]:
            return "high"
        elif risk_score >= self.risk_thresholds["medium"]:
            return "medium"
        else:
            return "low"
    
    def _check_security_rules(self, audit_event: AuditEvent):
        """Verificar reglas de seguridad"""
        try:
            # Verificar threshold de login fallido
            if audit_event.event_type == "user_login" and audit_event.outcome == "failure":
                self._check_failed_login_threshold(audit_event)
            
            # Verificar actividad sospechosa
            if audit_event.risk_score > self.risk_thresholds["medium"]:
                self._check_suspicious_activity(audit_event)
            
            # Verificar acceso a datos
            if audit_event.event_type in ["data_accessed", "data_modified"]:
                self._check_data_access_monitoring(audit_event)
                
        except Exception as e:
            print(f"Error checking security rules: {e}")
    
    def _check_failed_login_threshold(self, audit_event: AuditEvent):
        """Verificar threshold de login fallido"""
        rule = self.security_rules["failed_login_threshold"]
        time_window = timedelta(minutes=rule["time_window_minutes"])
        threshold_time = datetime.now(timezone.utc) - time_window
        
        # Contar intentos fallidos recientes
        failed_attempts = [
            event for event in self.audit_events
            if (event.event_type == "user_login" and 
                event.outcome == "failure" and
                event.ip_address == audit_event.ip_address and
                datetime.fromisoformat(event.timestamp) > threshold_time)
        ]
        
        if len(failed_attempts) >= rule["max_attempts"]:
            self._trigger_security_alert("failed_login_threshold", audit_event, {
                "ip_address": audit_event.ip_address,
                "failed_attempts": len(failed_attempts),
                "time_window_minutes": rule["time_window_minutes"]
            })
    
    def _check_suspicious_activity(self, audit_event: AuditEvent):
        """Verificar actividad sospechosa"""
        rule = self.security_rules["suspicious_activity"]
        
        # Verificar hora inusual
        if rule["unusual_hours"]:
            event_time = datetime.fromisoformat(audit_event.timestamp)
            hour = event_time.hour
            if hour < 6 or hour > 22:  # Entre 6 AM y 10 PM
                self._trigger_security_alert("unusual_hours", audit_event, {
                    "hour": hour,
                    "user_id": audit_event.user_id
                })
    
    def _check_data_access_monitoring(self, audit_event: AuditEvent):
        """Verificar monitoreo de acceso a datos"""
        rule = self.security_rules["data_access_monitoring"]
        
        if rule["sensitive_data_access"] and audit_event.details.get("sensitive_data"):
            self._trigger_security_alert("sensitive_data_access", audit_event, {
                "resource": audit_event.resource,
                "user_id": audit_event.user_id
            })
    
    def _trigger_security_alert(self, alert_type: str, audit_event: AuditEvent, 
                               alert_data: Dict[str, Any]):
        """Trigger de alerta de seguridad"""
        alert = {
            "alert_id": str(uuid.uuid4()),
            "alert_type": alert_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "audit_event_id": audit_event.event_id,
            "severity": audit_event.severity,
            "risk_score": audit_event.risk_score,
            "data": alert_data
        }
        
        print(f"SECURITY ALERT: {alert_type} - {audit_event.event_type}")
        print(f"Risk Score: {audit_event.risk_score}")
        print(f"Details: {alert_data}")
        
        # Enviar a manejadores de alertas
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                print(f"Error in alert handler: {e}")
    
    def add_alert_handler(self, handler: callable):
        """Agregar manejador de alertas"""
        self.alert_handlers.append(handler)
    
    def get_audit_events(self, filters: Optional[Dict[str, Any]] = None) -> List[AuditEvent]:
        """Obtener eventos de auditoría con filtros"""
        events = self.audit_events
        
        if filters:
            if "event_type" in filters:
                events = [e for e in events if e.event_type == filters["event_type"]]
            if "severity" in filters:
                events = [e for e in events if e.severity == filters["severity"]]
            if "user_id" in filters:
                events = [e for e in events if e.user_id == filters["user_id"]]
            if "start_time" in filters:
                start_time = datetime.fromisoformat(filters["start_time"])
                events = [e for e in events if datetime.fromisoformat(e.timestamp) >= start_time]
            if "end_time" in filters:
                end_time = datetime.fromisoformat(filters["end_time"])
                events = [e for e in events if datetime.fromisoformat(e.timestamp) <= end_time]
        
        return events
    
    def get_audit_summary(self) -> Dict[str, Any]:
        """Obtener resumen de auditoría"""
        total_events = len(self.audit_events)
        
        if total_events == 0:
            return {"total_events": 0}
        
        # Estadísticas por severidad
        severity_counts = {}
        for event in self.audit_events:
            severity = event.severity
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Estadísticas por tipo de evento
        event_type_counts = {}
        for event in self.audit_events:
            event_type = event.event_type
            event_type_counts[event_type] = event_type_counts.get(event_type, 0) + 1
        
        # Score de riesgo promedio
        avg_risk_score = sum(event.risk_score for event in self.audit_events) / total_events
        
        return {
            "total_events": total_events,
            "severity_distribution": severity_counts,
            "event_type_distribution": event_type_counts,
            "average_risk_score": round(avg_risk_score, 3),
            "high_risk_events": len([e for e in self.audit_events if e.risk_score > 0.7])
        }

# Ejemplo de uso
def demo_security_audit():
    print("=" * 50)
    print("SECURITY AUDIT DEMONSTRATION")
    print("=" * 50)
    
    # Crear auditor de seguridad
    auditor = SecurityAuditor()
    
    # Agregar manejador de alertas
    def alert_handler(alert):
        print(f"ALERT RECEIVED: {alert['alert_type']}")
        print(f"Severity: {alert['severity']}")
        print(f"Risk Score: {alert['risk_score']}")
    
    auditor.add_alert_handler(alert_handler)
    
    # Simular eventos de auditoría
    print("\n1. Recording audit events...")
    
    # Login exitoso
    auditor.record_audit_event(
        AuditEventType.USER_LOGIN,
        user_id="user_123",
        ip_address="192.168.1.50",
        action="password_login",
        outcome="success",
        details={"login_method": "password"}
    )
    
    # Login fallido
    for i in range(6):
        auditor.record_audit_event(
            AuditEventType.USER_LOGIN,
            user_id="user_456",
            ip_address="192.168.1.100",
            action="password_login",
            outcome="failure",
            details={"login_method": "password", "reason": "invalid_password"}
        )
    
    # Acceso a datos sensibles
    auditor.record_audit_event(
        AuditEventType.DATA_ACCESSED,
        user_id="user_123",
        resource="/api/users/personal-data",
        action="read",
        details={"sensitive_data": True, "data_type": "personal_information"}
    )
    
    # Creación de usuario
    auditor.record_audit_event(
        AuditEventType.USER_CREATED,
        user_id="admin_001",
        action="create_user",
        details={"new_user_id": "user_789", "permissions": ["read", "write"]}
    )
    
    # Evento de seguridad
    auditor.record_audit_event(
        AuditEventType.SECURITY_EVENT,
        user_id="system",
        action="firewall_block",
        details={"blocked_ip": "192.168.1.200", "reason": "suspicious_activity"}
    )
    
    # Mostrar resumen
    print("\n2. Audit Summary:")
    summary = auditor.get_audit_summary()
    print(json.dumps(summary, indent=2, default=str))
    
    # Mostrar eventos de alta severidad
    print("\n3. High Severity Events:")
    high_severity_events = auditor.get_audit_events({"severity": "high"})
    for event in high_severity_events:
        print(f"  {event.event_type}: {event.action} (Risk: {event.risk_score:.3f})")
    
    print("\nSecurity audit demonstration completed!")

if __name__ == "__main__":
    demo_security_audit()
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de Logging y Auditoría Empresarial Completo
```python
# ejercicio_enterprise_logging_system.py
import asyncio
import time
import random
from typing import List, Dict, Any
import json

class EnterpriseLoggingSystem:
    def __init__(self):
        self.structured_logger = StructuredLogger("enterprise-app", "3.0.0")
        self.security_auditor = SecurityAuditor()
        
        # Configurar sistema
        self.setup_logging_system()
    
    def setup_logging_system(self):
        """Configurar sistema de logging empresarial"""
        print("Setting up enterprise logging system...")
        
        # 1. Configurar manejadores de logging
        self.structured_logger.add_handler(ConsoleLogHandler())
        self.structured_logger.add_handler(FileLogHandler("logs/enterprise.log"))
        self.structured_logger.add_handler(ElasticsearchLogHandler("enterprise-logs"))
        
        # 2. Configurar manejador de alertas de auditoría
        def audit_alert_handler(alert):
            self.structured_logger.warning(
                LogCategory.SECURITY,
                f"Security alert: {alert['alert_type']}",
                metadata={
                    "alert_id": alert["alert_id"],
                    "severity": alert["severity"],
                    "risk_score": alert["risk_score"],
                    "audit_event_id": alert["audit_event_id"]
                }
            )
        
        self.security_auditor.add_alert_handler(audit_alert_handler)
        
        print("Enterprise logging system setup completed!")
    
    async def simulate_business_workflow(self, num_operations: int = 50):
        """Simular flujo de negocio para generar logs"""
        print(f"\nSimulating business workflow with {num_operations} operations...")
        
        operations = []
        start_time = time.time()
        
        for i in range(num_operations):
            # Generar operación aleatoria
            operation_type = random.choice([
                "user_login", "data_access", "user_creation", "permission_change",
                "data_modification", "system_config", "security_event"
            ])
            
            # Crear contexto de logging
            context = LogContext(
                trace_id=str(uuid.uuid4()),
                span_id=str(uuid.uuid4()),
                user_id=f"user_{random.randint(1, 100)}",
                session_id=f"session_{random.randint(1, 1000)}",
                request_id=f"req_{random.randint(1, 10000)}"
            )
            
            # Agregar contexto
            self.structured_logger.push_context(context)
            
            # Ejecutar operación
            operation_result = await self._execute_business_operation(operation_type, context)
            
            # Registrar logs
            self._log_business_operation(operation_type, operation_result, context)
            
            # Registrar evento de auditoría
            self._record_audit_event(operation_type, operation_result, context)
            
            # Remover contexto
            self.structured_logger.pop_context()
            
            operations.append({
                "type": operation_type,
                "result": operation_result,
                "context": asdict(context),
                "timestamp": time.time()
            })
            
            # Pequeña pausa entre operaciones
            await asyncio.sleep(0.1)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Business workflow completed in {duration:.2f}s")
        print(f"Rate: {num_operations/duration:.2f} operations/second")
        
        return operations
    
    async def _execute_business_operation(self, operation_type: str, context: LogContext) -> Dict[str, Any]:
        """Ejecutar operación de negocio"""
        try:
            # Simular ejecución de operación
            await asyncio.sleep(random.uniform(0.05, 0.2))
            
            # Simular resultado
            if operation_type == "user_login":
                success = random.random() > 0.1  # 90% de éxito
                return {
                    "success": success,
                    "login_method": random.choice(["password", "2fa", "sso"]),
                    "ip_address": f"192.168.1.{random.randint(1, 255)}",
                    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
                }
            
            elif operation_type == "data_access":
                return {
                    "success": True,
                    "resource": f"/api/data/{random.randint(1, 1000)}",
                    "data_type": random.choice(["user_profile", "orders", "products", "sensitive"]),
                    "access_method": "api_call"
                }
            
            elif operation_type == "user_creation":
                return {
                    "success": True,
                    "new_user_id": f"user_{random.randint(1000, 9999)}",
                    "permissions": random.sample(["read", "write", "admin", "view"], random.randint(1, 3))
                }
            
            elif operation_type == "permission_change":
                return {
                    "success": True,
                    "user_id": context.user_id,
                    "permissions_added": random.sample(["read", "write", "admin"], random.randint(0, 2)),
                    "permissions_removed": random.sample(["read", "write", "admin"], random.randint(0, 1))
                }
            
            elif operation_type == "data_modification":
                return {
                    "success": True,
                    "resource": f"/api/data/{random.randint(1, 1000)}",
                    "modification_type": random.choice(["create", "update", "delete"]),
                    "data_size": random.randint(1, 1000)
                }
            
            elif operation_type == "system_config":
                return {
                    "success": True,
                    "config_key": random.choice(["timeout", "max_connections", "cache_size"]),
                    "old_value": random.randint(100, 1000),
                    "new_value": random.randint(100, 1000)
                }
            
            else:  # security_event
                return {
                    "success": False,
                    "event_type": random.choice(["failed_login", "suspicious_activity", "data_breach_attempt"]),
                    "severity": random.choice(["low", "medium", "high", "critical"])
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
    
    def _log_business_operation(self, operation_type: str, result: Dict[str, Any], context: LogContext):
        """Registrar operación de negocio en logs"""
        if result.get("success", False):
            if operation_type == "user_login":
                self.structured_logger.info(
                    LogCategory.BUSINESS,
                    f"User login successful",
                    metadata={
                        "login_method": result.get("login_method"),
                        "ip_address": result.get("ip_address")
                    }
                )
            elif operation_type == "data_access":
                self.structured_logger.info(
                    LogCategory.BUSINESS,
                    f"Data access successful",
                    metadata={
                        "resource": result.get("resource"),
                        "data_type": result.get("data_type")
                    }
                )
            else:
                self.structured_logger.info(
                    LogCategory.BUSINESS,
                    f"{operation_type.replace('_', ' ').title()} successful",
                    metadata=result
                )
        else:
            self.structured_logger.error(
                LogCategory.BUSINESS,
                f"{operation_type.replace('_', ' ').title()} failed",
                metadata=result
            )
    
    def _record_audit_event(self, operation_type: str, result: Dict[str, Any], context: LogContext):
        """Registrar evento de auditoría"""
        # Mapear tipos de operación a tipos de auditoría
        audit_type_map = {
            "user_login": AuditEventType.USER_LOGIN,
            "data_access": AuditEventType.DATA_ACCESSED,
            "user_creation": AuditEventType.USER_CREATED,
            "permission_change": AuditEventType.PERMISSION_GRANTED,
            "data_modification": AuditEventType.DATA_MODIFIED,
            "system_config": AuditEventType.SYSTEM_CONFIG_CHANGED,
            "security_event": AuditEventType.SECURITY_EVENT
        }
        
        audit_type = audit_type_map.get(operation_type, AuditEventType.SECURITY_EVENT)
        
        # Determinar outcome
        outcome = "success" if result.get("success", False) else "failure"
        
        # Crear detalles de auditoría
        audit_details = result.copy()
        if "ip_address" in result:
            audit_details["ip_address"] = result["ip_address"]
        
        # Registrar evento
        self.security_auditor.record_audit_event(
            audit_type,
            user_id=context.user_id,
            session_id=context.session_id,
            ip_address=result.get("ip_address"),
            action=operation_type,
            details=audit_details,
            outcome=outcome
        )
    
    def analyze_system_performance(self, operations: List[Dict[str, Any]]):
        """Analizar rendimiento del sistema de logging"""
        print("\n" + "="*50)
        print("SYSTEM PERFORMANCE ANALYSIS")
        print("="*50)
        
        if not operations:
            print("No operations to analyze")
            return
        
        # 1. Análisis de operaciones
        operation_stats = {}
        for op in operations:
            op_type = op["type"]
            if op_type not in operation_stats:
                operation_stats[op_type] = {"count": 0, "success": 0}
            operation_stats[op_type]["count"] += 1
            if op["result"].get("success", False):
                operation_stats[op_type]["success"] += 1
        
        print("\n1. Operation Statistics:")
        for op_type, stats in operation_stats.items():
            success_rate = stats["success"] / stats["count"] * 100
            print(f"  {op_type}: {stats['count']} operations, {success_rate:.1f}% success")
        
        # 2. Análisis de auditoría
        audit_summary = self.security_auditor.get_audit_summary()
        print(f"\n2. Audit Summary:")
        print(f"  Total Events: {audit_summary['total_events']}")
        print(f"  High Risk Events: {audit_summary['high_risk_events']}")
        print(f"  Average Risk Score: {audit_summary['average_risk_score']}")
        
        # 3. Distribución por severidad
        if "severity_distribution" in audit_summary:
            print(f"\n3. Severity Distribution:")
            for severity, count in audit_summary["severity_distribution"].items():
                print(f"  {severity}: {count} events")
        
        # 4. Distribución por tipo de evento
        if "event_type_distribution" in audit_summary:
            print(f"\n4. Event Type Distribution:")
            for event_type, count in audit_summary["event_type_distribution"].items():
                print(f"  {event_type}: {count} events")
        
        # 5. Eventos de alta severidad
        high_severity_events = self.security_auditor.get_audit_events({"severity": "high"})
        if high_severity_events:
            print(f"\n5. High Severity Events:")
            for event in high_severity_events[:5]:  # Mostrar solo los primeros 5
                print(f"  {event.event_type}: {event.action} (Risk: {event.risk_score:.3f})")
        else:
            print(f"\n5. High Severity Events: None")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("ENTERPRISE LOGGING SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Simular flujo de negocio
        operations = await self.simulate_business_workflow(100)
        
        # 2. Analizar rendimiento
        self.analyze_system_performance(operations)
        
        # 3. Mostrar información del sistema
        print("\n6. System Information:")
        print(f"  Service Name: {self.structured_logger.service_name}")
        print(f"  Service Version: {self.structured_logger.service_version}")
        print(f"  Log Handlers: {len(self.structured_logger.log_handlers)}")
        print(f"  Security Rules: {len(self.security_auditor.security_rules)}")
        print(f"  Risk Thresholds: {len(self.security_auditor.risk_thresholds)}")
        
        print("\nEnterprise logging system demonstration completed!")

async def main():
    system = EnterpriseLoggingSystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Logging y Auditoría Empresarial:

### Conceptos Clave:
1. **Logging Estructurado**: JSON, contexto, correlación
2. **Auditoría de Seguridad**: Eventos, reglas, alertas
3. **Compliance**: Requisitos, verificaciones, reportes
4. **Correlación de Logs**: Traces, spans, contexto
5. **Retención y Archivo**: Rotación, compresión, backup

### Habilidades Desarrolladas:
- Implementar logging estructurado
- Configurar auditoría de seguridad
- Gestionar compliance empresarial
- Correlar logs y traces
- Analizar eventos de seguridad

### Próximos Pasos:
En la siguiente clase exploraremos APIs de Alta Disponibilidad.

---

**Navegación:**
- [← Clase 5: CI/CD Avanzado](clase_5_cicd_avanzado.md)
- [Clase 7: APIs de Alta Disponibilidad →](clase_7_apis_alta_disponibilidad.md)
