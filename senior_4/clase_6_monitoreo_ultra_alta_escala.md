# Clase 6: Sistemas de Monitoreo de Ultra-Alta Escala

## Descripción
Sistemas de monitoreo y observabilidad diseñados para infraestructuras de ultra-alta escala, capaces de procesar millones de métricas por segundo, realizar tracing distribuido masivo y generar alertas inteligentes en tiempo real.

## Contenido

### 1. Métricas de Ultra-Alta Escala
- **Prometheus++**: Sistema de métricas para millones de series temporales
- **InfluxDB Enterprise**: Almacenamiento de métricas de exabytes
- **Métricas Personalizadas**: Métricas de negocio de ultra-alta escala
- **Compresión de Métricas**: Optimización de almacenamiento masivo

### 2. Tracing Distribuido Masivo
- **Jaeger Enterprise**: Distributed tracing para billones de requests
- **Zipkin++**: Tracing de ultra-alta velocidad
- **OpenTelemetry**: Estándar de observabilidad masiva
- **Sampling Inteligente**: Muestreo adaptativo de traces

### 3. Logging de Ultra-Alta Escala
- **ELK Stack++**: Elasticsearch, Logstash, Kibana masivos
- **Fluentd Enterprise**: Agregación de logs masiva
- **Centralización de Logs**: Logs de múltiples regiones
- **Análisis de Logs**: Análisis en tiempo real masivo

### 4. Alerting Inteligente
- **Alerting Basado en ML**: Alertas inteligentes y predictivas
- **Escalación Automática**: Escalación automática de alertas
- **Correlación de Eventos**: Correlación automática de eventos
- **Dashboard de Ultra-Alta Escala**: Dashboards para millones de métricas

## Implementación en Python

### Sistema de Monitoreo de Ultra-Alta Escala

```python
import asyncio
import time
import uuid
import json
import logging
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import numpy as np
import threading
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing
from collections import defaultdict, deque
import heapq
from enum import Enum
import hashlib
import random

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MetricType(Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"

class AlertSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class Metric:
    name: str
    value: float
    timestamp: datetime
    labels: Dict[str, str]
    metric_type: MetricType
    source: str

@dataclass
class Trace:
    trace_id: str
    span_id: str
    parent_span_id: Optional[str]
    operation_name: str
    start_time: datetime
    end_time: Optional[datetime]
    duration_ms: Optional[float]
    tags: Dict[str, str]
    logs: List[Dict]

@dataclass
class LogEntry:
    timestamp: datetime
    level: str
    message: str
    source: str
    trace_id: Optional[str]
    span_id: Optional[str]
    metadata: Dict[str, Any]

class UltraHighScaleMetricsSystem:
    def __init__(self):
        self.metrics: Dict[str, List[Metric]] = defaultdict(list)
        self.metric_definitions: Dict[str, Dict] = {}
        self.compression_enabled = True
        self.retention_days = 365
        
        # Métricas de performance
        self.metrics_received = 0
        self.metrics_per_second = 0
        self.total_storage_bytes = 0
        
        # Iniciar métricas en tiempo real
        asyncio.create_task(self.track_performance_metrics())
    
    async def track_performance_metrics(self):
        """Rastrea métricas de performance en tiempo real"""
        while True:
            try:
                # Calcular métricas por segundo
                current_time = time.time()
                if hasattr(self, '_last_metrics_time'):
                    time_diff = current_time - self._last_metrics_time
                    if time_diff > 0:
                        self.metrics_per_second = self.metrics_received / time_diff
                        self.metrics_received = 0
                
                self._last_metrics_time = current_time
                
                # Calcular almacenamiento total
                total_metrics = sum(len(metrics) for metrics in self.metrics.values())
                self.total_storage_bytes = total_metrics * 256  # 256 bytes por métrica
                
                await asyncio.sleep(1)  # Cada segundo
                
            except Exception as e:
                logger.error(f"Error tracking performance: {e}")
                await asyncio.sleep(5)
    
    def record_metric(self, name: str, value: float, labels: Dict[str, str], metric_type: MetricType, source: str):
        """Registra una nueva métrica"""
        try:
            metric = Metric(
                name=name,
                value=value,
                timestamp=datetime.now(),
                labels=labels,
                metric_type=metric_type,
                source=source
            )
            
            self.metrics[name].append(metric)
            self.metrics_received += 1
            
            # Aplicar compresión si está habilitada
            if self.compression_enabled and len(self.metrics[name]) > 10000:
                asyncio.create_task(self.compress_metrics(name))
            
            # Aplicar retención
            asyncio.create_task(self.apply_retention_policy(name))
            
        except Exception as e:
            logger.error(f"Error recording metric: {e}")
    
    async def compress_metrics(self, metric_name: str):
        """Comprime métricas antiguas"""
        try:
            metric_list = self.metrics[metric_name]
            if len(metric_list) < 10000:
                return
            
            # Simular compresión (en implementación real se usaría compresión real)
            compressed_metrics = []
            
            # Comprimir por bloques de 100 métricas
            for i in range(0, len(metric_list), 100):
                block = metric_list[i:i+100]
                if len(block) == 100:
                    # Crear métrica comprimida representando el bloque
                    compressed_metric = Metric(
                        name=metric_name,
                        value=np.mean([m.value for m in block]),
                        timestamp=block[0].timestamp,
                        labels=block[0].labels,
                        metric_type=block[0].metric_type,
                        source=block[0].source
                    )
                    compressed_metric.labels["compressed"] = "true"
                    compressed_metric.labels["original_count"] = "100"
                    compressed_metrics.append(compressed_metric)
                else:
                    # Agregar métricas restantes sin comprimir
                    compressed_metrics.extend(block)
            
            # Reemplazar métricas originales con comprimidas
            self.metrics[metric_name] = compressed_metrics
            
            logger.info(f"Compressed metrics {metric_name}: {len(metric_list)} -> {len(compressed_metrics)}")
            
        except Exception as e:
            logger.error(f"Error compressing metrics: {e}")
    
    async def apply_retention_policy(self, metric_name: str):
        """Aplica política de retención a las métricas"""
        try:
            metric_list = self.metrics[metric_name]
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            
            # Filtrar métricas antiguas
            filtered_metrics = [
                metric for metric in metric_list
                if metric.timestamp > cutoff_date
            ]
            
            removed_count = len(metric_list) - len(filtered_metrics)
            if removed_count > 0:
                self.metrics[metric_name] = filtered_metrics
                logger.info(f"Applied retention policy to {metric_name}: removed {removed_count} old metrics")
                
        except Exception as e:
            logger.error(f"Error applying retention policy: {e}")
    
    def query_metrics(self, name: str, start_time: datetime, end_time: datetime, labels: Dict[str, str] = None) -> List[Metric]:
        """Consulta métricas por nombre y rango de tiempo"""
        try:
            if name not in self.metrics:
                return []
            
            metric_list = self.metrics[name]
            
            # Filtrar por rango de tiempo
            filtered_metrics = [
                metric for metric in metric_list
                if start_time <= metric.timestamp <= end_time
            ]
            
            # Filtrar por labels si se especifican
            if labels:
                filtered_metrics = [
                    metric for metric in filtered_metrics
                    if all(metric.labels.get(k) == v for k, v in labels.items())
                ]
            
            return filtered_metrics
            
        except Exception as e:
            logger.error(f"Error querying metrics: {e}")
            return []
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Obtiene resumen de todas las métricas"""
        total_metrics = sum(len(metrics) for metrics in self.metrics.values())
        unique_metric_names = len(self.metrics)
        
        return {
            "total_metrics": total_metrics,
            "unique_metric_names": unique_metric_names,
            "metrics_per_second": self.metrics_per_second,
            "total_storage_mb": self.total_storage_bytes / (1024 * 1024),
            "compression_enabled": self.compression_enabled,
            "retention_days": self.retention_days
        }

class UltraHighScaleTracingSystem:
    def __init__(self):
        self.traces: Dict[str, Trace] = {}
        self.spans: Dict[str, List[Dict]] = defaultdict(list)
        self.sampling_rate = 0.1  # 10% sampling por defecto
        self.max_traces = 1000000  # Máximo 1M traces en memoria
        
    def start_trace(self, operation_name: str, trace_id: str = None, parent_span_id: str = None) -> str:
        """Inicia un nuevo trace"""
        try:
            if trace_id is None:
                trace_id = str(uuid.uuid4())
            
            # Aplicar sampling
            if random.random() > self.sampling_rate:
                return None
            
            span_id = str(uuid.uuid4())
            
            trace = Trace(
                trace_id=trace_id,
                span_id=span_id,
                parent_span_id=parent_span_id,
                operation_name=operation_name,
                start_time=datetime.now(),
                end_time=None,
                duration_ms=None,
                tags={},
                logs=[]
            )
            
            self.traces[trace_id] = trace
            
            # Limpiar traces antiguos si se excede el límite
            if len(self.traces) > self.max_traces:
                self.cleanup_old_traces()
            
            return span_id
            
        except Exception as e:
            logger.error(f"Error starting trace: {e}")
            return None
    
    def end_trace(self, trace_id: str, span_id: str, tags: Dict[str, str] = None):
        """Finaliza un trace"""
        try:
            if trace_id not in self.traces:
                return
            
            trace = self.traces[trace_id]
            if trace.span_id == span_id:
                trace.end_time = datetime.now()
                trace.duration_ms = (trace.end_time - trace.start_time).total_seconds() * 1000
                
                if tags:
                    trace.tags.update(tags)
                
                logger.debug(f"Trace ended: {trace_id} duration: {trace.duration_ms:.2f}ms")
            
        except Exception as e:
            logger.error(f"Error ending trace: {e}")
    
    def add_log_to_trace(self, trace_id: str, span_id: str, level: str, message: str, metadata: Dict[str, Any] = None):
        """Agrega un log a un trace"""
        try:
            if trace_id not in self.traces:
                return
            
            trace = self.traces[trace_id]
            if trace.span_id == span_id:
                log_entry = {
                    "timestamp": datetime.now().isoformat(),
                    "level": level,
                    "message": message,
                    "metadata": metadata or {}
                }
                
                trace.logs.append(log_entry)
                
        except Exception as e:
            logger.error(f"Error adding log to trace: {e}")
    
    def cleanup_old_traces(self):
        """Limpia traces antiguos"""
        try:
            if len(self.traces) <= self.max_traces:
                return
            
            # Ordenar traces por timestamp y eliminar los más antiguos
            sorted_traces = sorted(
                self.traces.items(),
                key=lambda x: x[1].start_time
            )
            
            traces_to_remove = len(self.traces) - self.max_traces
            for i in range(traces_to_remove):
                trace_id = sorted_traces[i][0]
                del self.traces[trace_id]
            
            logger.info(f"Cleaned up {traces_to_remove} old traces")
            
        except Exception as e:
            logger.error(f"Error cleaning up old traces: {e}")
    
    def query_traces(self, operation_name: str = None, start_time: datetime = None, end_time: datetime = None, limit: int = 100) -> List[Trace]:
        """Consulta traces por criterios"""
        try:
            filtered_traces = []
            
            for trace in self.traces.values():
                # Filtrar por nombre de operación
                if operation_name and trace.operation_name != operation_name:
                    continue
                
                # Filtrar por rango de tiempo
                if start_time and trace.start_time < start_time:
                    continue
                if end_time and trace.start_time > end_time:
                    continue
                
                filtered_traces.append(trace)
                
                if len(filtered_traces) >= limit:
                    break
            
            return filtered_traces
            
        except Exception as e:
            logger.error(f"Error querying traces: {e}")
            return []
    
    def get_tracing_summary(self) -> Dict[str, Any]:
        """Obtiene resumen del sistema de tracing"""
        total_traces = len(self.traces)
        completed_traces = len([t for t in self.traces.values() if t.end_time is not None])
        
        if completed_traces > 0:
            avg_duration = np.mean([t.duration_ms for t in self.traces.values() if t.duration_ms is not None])
        else:
            avg_duration = 0
        
        return {
            "total_traces": total_traces,
            "completed_traces": completed_traces,
            "active_traces": total_traces - completed_traces,
            "average_duration_ms": avg_duration,
            "sampling_rate": self.sampling_rate,
            "max_traces": self.max_traces
        }

class UltraHighScaleLoggingSystem:
    def __init__(self):
        self.logs: List[LogEntry] = []
        self.log_sources: Dict[str, List[LogEntry]] = defaultdict(list)
        self.log_levels: Dict[str, List[LogEntry]] = defaultdict(list)
        self.max_logs = 1000000  # Máximo 1M logs en memoria
        
        # Métricas de logging
        self.logs_received = 0
        self.logs_per_second = 0
        
    def add_log(self, level: str, message: str, source: str, trace_id: str = None, span_id: str = None, metadata: Dict[str, Any] = None):
        """Agrega un nuevo log"""
        try:
            log_entry = LogEntry(
                timestamp=datetime.now(),
                level=level,
                message=message,
                source=source,
                trace_id=trace_id,
                span_id=span_id,
                metadata=metadata or {}
            )
            
            self.logs.append(log_entry)
            self.log_sources[source].append(log_entry)
            self.log_levels[level].append(log_entry)
            
            self.logs_received += 1
            
            # Limpiar logs antiguos si se excede el límite
            if len(self.logs) > self.max_logs:
                self.cleanup_old_logs()
            
        except Exception as e:
            logger.error(f"Error adding log: {e}")
    
    def cleanup_old_logs(self):
        """Limpia logs antiguos"""
        try:
            if len(self.logs) <= self.max_logs:
                return
            
            logs_to_remove = len(self.logs) - self.max_logs
            
            # Eliminar logs más antiguos
            self.logs = self.logs[logs_to_remove:]
            
            # Limpiar logs de fuentes y niveles
            for source in self.log_sources:
                self.log_sources[source] = [
                    log for log in self.log_sources[source]
                    if log in self.logs
                ]
            
            for level in self.log_levels:
                self.log_levels[level] = [
                    log for log in self.log_levels[level]
                    if log in self.logs
                ]
            
            logger.info(f"Cleaned up {logs_to_remove} old logs")
            
        except Exception as e:
            logger.error(f"Error cleaning up old logs: {e}")
    
    def search_logs(self, level: str = None, source: str = None, message_pattern: str = None, start_time: datetime = None, end_time: datetime = None, limit: int = 100) -> List[LogEntry]:
        """Busca logs por criterios"""
        try:
            filtered_logs = []
            
            for log in self.logs:
                # Filtrar por nivel
                if level and log.level != level:
                    continue
                
                # Filtrar por fuente
                if source and log.source != source:
                    continue
                
                # Filtrar por patrón de mensaje
                if message_pattern and message_pattern.lower() not in log.message.lower():
                    continue
                
                # Filtrar por rango de tiempo
                if start_time and log.timestamp < start_time:
                    continue
                if end_time and log.timestamp > end_time:
                    continue
                
                filtered_logs.append(log)
                
                if len(filtered_logs) >= limit:
                    break
            
            return filtered_logs
            
        except Exception as e:
            logger.error(f"Error searching logs: {e}")
            return []
    
    def get_logging_summary(self) -> Dict[str, Any]:
        """Obtiene resumen del sistema de logging"""
        total_logs = len(self.logs)
        logs_by_level = {level: len(logs) for level, logs in self.log_levels.items()}
        logs_by_source = {source: len(logs) for source, logs in self.log_sources.items()}
        
        return {
            "total_logs": total_logs,
            "logs_by_level": logs_by_level,
            "logs_by_source": logs_by_source,
            "logs_per_second": self.logs_per_second,
            "max_logs": self.max_logs
        }

class IntelligentAlertingSystem:
    def __init__(self):
        self.alert_rules: Dict[str, Dict] = {}
        self.active_alerts: Dict[str, Dict] = {}
        self.alert_history: List[Dict] = []
        self.escalation_policies: Dict[str, Dict] = {}
        
        # Configurar políticas de escalación por defecto
        self.setup_default_escalation_policies()
    
    def setup_default_escalation_policies(self):
        """Configura políticas de escalación por defecto"""
        self.escalation_policies = {
            "low": {"timeout_minutes": 60, "escalate_to": "medium"},
            "medium": {"timeout_minutes": 30, "escalate_to": "high"},
            "high": {"timeout_minutes": 15, "escalate_to": "critical"},
            "critical": {"timeout_minutes": 5, "escalate_to": "pagerduty"}
        }
    
    def add_alert_rule(self, rule_id: str, name: str, condition: str, severity: AlertSeverity, threshold: float, source: str):
        """Agrega una nueva regla de alerta"""
        try:
            alert_rule = {
                "id": rule_id,
                "name": name,
                "condition": condition,
                "severity": severity,
                "threshold": threshold,
                "source": source,
                "created_at": datetime.now().isoformat(),
                "enabled": True
            }
            
            self.alert_rules[rule_id] = alert_rule
            logger.info(f"Alert rule added: {rule_id} - {name}")
            
        except Exception as e:
            logger.error(f"Error adding alert rule: {e}")
    
    def check_alert_conditions(self, metrics: List[Metric]):
        """Verifica condiciones de alerta basadas en métricas"""
        try:
            for rule in self.alert_rules.values():
                if not rule["enabled"]:
                    continue
                
                # Simular verificación de condición (en implementación real sería evaluación real)
                for metric in metrics:
                    if metric.name == rule["source"]:
                        if metric.value > rule["threshold"]:
                            self.trigger_alert(rule, metric)
                        
        except Exception as e:
            logger.error(f"Error checking alert conditions: {e}")
    
    def trigger_alert(self, rule: Dict, metric: Metric):
        """Dispara una alerta"""
        try:
            alert_id = str(uuid.uuid4())
            
            alert = {
                "id": alert_id,
                "rule_id": rule["id"],
                "rule_name": rule["name"],
                "severity": rule["severity"].value,
                "message": f"Alert triggered: {rule['name']} - Value: {metric.value}, Threshold: {rule['threshold']}",
                "source": rule["source"],
                "metric_value": metric.value,
                "threshold": rule["threshold"],
                "triggered_at": datetime.now().isoformat(),
                "status": "active",
                "escalated": False
            }
            
            self.active_alerts[alert_id] = alert
            self.alert_history.append(alert)
            
            # Iniciar escalación automática
            asyncio.create_task(self.escalate_alert(alert_id))
            
            logger.warning(f"Alert triggered: {alert_id} - {rule['name']}")
            
        except Exception as e:
            logger.error(f"Error triggering alert: {e}")
    
    async def escalate_alert(self, alert_id: str):
        """Escala una alerta automáticamente"""
        try:
            alert = self.active_alerts.get(alert_id)
            if not alert:
                return
            
            severity = alert["severity"]
            escalation_policy = self.escalation_policies.get(severity)
            
            if not escalation_policy:
                return
            
            timeout_minutes = escalation_policy["timeout_minutes"]
            escalate_to = escalation_policy["escalate_to"]
            
            # Esperar timeout antes de escalar
            await asyncio.sleep(timeout_minutes * 60)
            
            # Verificar si la alerta sigue activa
            if alert_id in self.active_alerts:
                # Escalar alerta
                alert["severity"] = escalate_to
                alert["escalated"] = True
                alert["escalated_at"] = datetime.now().isoformat()
                
                logger.warning(f"Alert escalated: {alert_id} from {severity} to {escalate_to}")
                
        except Exception as e:
            logger.error(f"Error escalating alert: {e}")
    
    def resolve_alert(self, alert_id: str, resolution_message: str = None):
        """Resuelve una alerta"""
        try:
            if alert_id not in self.active_alerts:
                return
            
            alert = self.active_alerts[alert_id]
            alert["status"] = "resolved"
            alert["resolved_at"] = datetime.now().isoformat()
            alert["resolution_message"] = resolution_message
            
            # Mover a historial
            self.alert_history.append(alert)
            del self.active_alerts[alert_id]
            
            logger.info(f"Alert resolved: {alert_id}")
            
        except Exception as e:
            logger.error(f"Error resolving alert: {e}")
    
    def get_alerting_summary(self) -> Dict[str, Any]:
        """Obtiene resumen del sistema de alerting"""
        active_alerts = len(self.active_alerts)
        total_alerts = len(self.alert_history)
        alerts_by_severity = defaultdict(int)
        
        for alert in self.active_alerts.values():
            alerts_by_severity[alert["severity"]] += 1
        
        return {
            "active_alerts": active_alerts,
            "total_alerts": total_alerts,
            "alerts_by_severity": dict(alerts_by_severity),
            "total_rules": len(self.alert_rules),
            "enabled_rules": len([r for r in self.alert_rules.values() if r["enabled"]])
        }

# Ejercicio 1: Sistema de Métricas de Ultra-Alta Escala
async def ejercicio_metricas_ultra_alta_escala():
    """Implementa sistema de métricas de ultra-alta escala"""
    metrics_system = UltraHighScaleMetricsSystem()
    
    # Generar métricas masivas
    metric_names = ["cpu_usage", "memory_usage", "network_throughput", "disk_io", "response_time"]
    sources = ["server_001", "server_002", "server_003", "database_001", "cache_001"]
    
    for i in range(10000):
        metric_name = random.choice(metric_names)
        source = random.choice(sources)
        value = random.uniform(0, 100)
        labels = {"region": "us-east-1", "environment": "production"}
        
        metrics_system.record_metric(
            name=metric_name,
            value=value,
            labels=labels,
            metric_type=MetricType.GAUGE,
            source=source
        )
    
    # Esperar procesamiento
    await asyncio.sleep(2)
    
    # Obtener resumen
    summary = metrics_system.get_metrics_summary()
    print(f"Metrics summary: {summary}")
    
    return metrics_system

# Ejercicio 2: Sistema de Tracing Distribuido Masivo
async def ejercicio_tracing_distribuido_masivo():
    """Implementa sistema de tracing distribuido masivo"""
    tracing_system = UltraHighScaleTracingSystem()
    
    # Generar traces masivos
    operations = ["user_login", "database_query", "api_call", "cache_lookup", "external_service_call"]
    
    for i in range(1000):
        operation = random.choice(operations)
        trace_id = str(uuid.uuid4())
        
        # Iniciar trace
        span_id = tracing_system.start_trace(operation, trace_id)
        
        if span_id:
            # Simular duración del trace
            await asyncio.sleep(0.001)  # 1ms
            
            # Agregar logs al trace
            tracing_system.add_log_to_trace(
                trace_id, span_id, "INFO", f"Processing {operation}",
                {"request_id": str(uuid.uuid4())}
            )
            
            # Finalizar trace
            tracing_system.end_trace(trace_id, span_id, {"status": "success"})
    
    # Obtener resumen
    summary = tracing_system.get_tracing_summary()
    print(f"Tracing summary: {summary}")
    
    return tracing_system

# Ejercicio 3: Sistema de Logging de Ultra-Alta Escala
def ejercicio_logging_ultra_alta_escala():
    """Implementa sistema de logging de ultra-alta escala"""
    logging_system = UltraHighScaleLoggingSystem()
    
    # Generar logs masivos
    levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    sources = ["web_server", "database", "cache", "api_gateway", "background_worker"]
    
    for i in range(50000):
        level = random.choice(levels)
        source = random.choice(sources)
        message = f"Log entry {i} from {source}"
        
        logging_system.add_log(
            level=level,
            message=message,
            source=source,
            metadata={"request_id": str(uuid.uuid4())}
        )
    
    # Obtener resumen
    summary = logging_system.get_logging_summary()
    print(f"Logging summary: {summary}")
    
    return logging_system

# Ejercicio 4: Sistema de Alerting Inteligente
def ejercicio_alerting_inteligente():
    """Implementa sistema de alerting inteligente"""
    alerting_system = IntelligentAlertingSystem()
    
    # Agregar reglas de alerta
    alert_rules = [
        ("cpu_high", "High CPU Usage", "cpu_usage > 90", AlertSeverity.HIGH, 90.0, "cpu_usage"),
        ("memory_critical", "Critical Memory Usage", "memory_usage > 95", AlertSeverity.CRITICAL, 95.0, "memory_usage"),
        ("response_time_slow", "Slow Response Time", "response_time > 1000", AlertSeverity.MEDIUM, 1000.0, "response_time"),
    ]
    
    for rule_id, name, condition, severity, threshold, source in alert_rules:
        alerting_system.add_alert_rule(rule_id, name, condition, severity, threshold, source)
    
    # Simular métricas que disparan alertas
    metrics = [
        Metric("cpu_usage", 95.0, datetime.now(), {}, MetricType.GAUGE, "server_001"),
        Metric("memory_usage", 98.0, datetime.now(), {}, MetricType.GAUGE, "server_001"),
        Metric("response_time", 1500.0, datetime.now(), {}, MetricType.GAUGE, "api_gateway"),
    ]
    
    # Verificar condiciones de alerta
    alerting_system.check_alert_conditions(metrics)
    
    # Esperar un momento para que se procesen las alertas
    time.sleep(1)
    
    # Obtener resumen
    summary = alerting_system.get_alerting_summary()
    print(f"Alerting summary: {summary}")
    
    return alerting_system

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Sistema de Métricas de Ultra-Alta Escala ===")
    metrics_system = asyncio.run(ejercicio_metricas_ultra_alta_escala())
    
    print("\n=== Ejercicio 2: Sistema de Tracing Distribuido Masivo ===")
    tracing_system = asyncio.run(ejercicio_tracing_distribuido_masivo())
    
    print("\n=== Ejercicio 3: Sistema de Logging de Ultra-Alta Escala ===")
    logging_system = ejercicio_logging_ultra_alta_escala()
    
    print("\n=== Ejercicio 4: Sistema de Alerting Inteligente ===")
    alerting_system = ejercicio_alerting_inteligente()
    
    print("\n=== Sistema de Monitoreo de Ultra-Alta Escala Completado ===")
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Métricas de Ultra-Alta Escala
Implementa sistema de métricas capaz de procesar millones de métricas por segundo con compresión automática.

### Ejercicio 2: Sistema de Tracing Distribuido Masivo
Crea sistema de tracing distribuido con sampling inteligente y gestión de memoria masiva.

### Ejercicio 3: Sistema de Logging de Ultra-Alta Escala
Implementa sistema de logging centralizado con búsqueda avanzada y políticas de retención.

### Ejercicio 4: Sistema de Alerting Inteligente
Crea sistema de alertas con escalación automática y políticas inteligentes.

## Características del Sistema

### 1. Métricas de Ultra-Alta Escala
- Procesamiento de millones de métricas/segundo
- Compresión automática de datos
- Políticas de retención configurables
- Consultas optimizadas

### 2. Tracing Distribuido Masivo
- Sampling inteligente y adaptativo
- Gestión de memoria masiva
- Búsqueda avanzada de traces
- Correlación automática

### 3. Logging de Ultra-Alta Escala
- Centralización de logs masiva
- Búsqueda por múltiples criterios
- Políticas de limpieza automática
- Indexación por fuente y nivel

### 4. Alerting Inteligente
- Reglas de alerta configurables
- Escalación automática
- Políticas de timeout
- Historial de alertas

## Navegación
- [README.md](README.md) - Módulo 10: Senior 4
- [Clase 5: Machine Learning de Ultra-Alta Escala](clase_5_ml_ultra_alta_escala.md)
- [Clase 7: Testing de Ultra-Alta Escala](clase_7_testing_ultra_alta_escala.md)
- [Volver al Módulo 9](../senior_3/README.md)
- [Volver al Inicio](../../README.md)
