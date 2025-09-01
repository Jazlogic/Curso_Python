# Clase 6: Sistemas de Monitoreo y Observabilidad

## Descripción
Sistemas avanzados de monitoreo, observabilidad y alertas para arquitecturas empresariales de alta escala.

## Contenido

### 1. Monitoreo de Infraestructura
- **Métricas del Sistema**: CPU, memoria, disco, red
- **Monitoreo de Contenedores**: Docker, Kubernetes
- **Monitoreo de Cloud**: AWS CloudWatch, Azure Monitor, GCP Monitoring

### 2. Observabilidad Distribuida
- **Distributed Tracing**: Jaeger, Zipkin, AWS X-Ray
- **Logs Centralizados**: ELK Stack, Fluentd, Loki
- **Métricas de Aplicación**: Prometheus, Grafana, InfluxDB

### 3. Alertas y Notificaciones
- **Sistemas de Alertas**: PagerDuty, OpsGenie, Slack
- **Escalación Automática**: Basada en métricas y reglas
- **Runbooks Automatizados**: Respuestas automáticas a incidentes

### 4. Dashboards y Visualización
- **Grafana**: Dashboards personalizados y alertas
- **Kibana**: Análisis de logs y métricas
- **Dashboards Personalizados**: APIs para métricas en tiempo real

## Implementación en Python

### Sistema de Monitoreo Avanzado

```python
import time
import psutil
import logging
from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime
import asyncio
import aiohttp
from prometheus_client import Counter, Histogram, Gauge, start_http_server

@dataclass
class Metric:
    name: str
    value: float
    timestamp: datetime
    labels: Dict[str, str]

class MonitoringSystem:
    def __init__(self):
        # Métricas Prometheus
        self.request_counter = Counter('http_requests_total', 'Total HTTP requests')
        self.request_duration = Histogram('http_request_duration_seconds', 'HTTP request duration')
        self.system_cpu = Gauge('system_cpu_usage', 'System CPU usage percentage')
        self.system_memory = Gauge('system_memory_usage', 'System memory usage percentage')
        
        # Configuración
        self.metrics: List[Metric] = []
        self.alert_rules: List[Dict] = []
        self.notification_channels: List[str] = []
        
        # Iniciar servidor de métricas
        start_http_server(8000)
    
    async def collect_system_metrics(self):
        """Recolecta métricas del sistema en tiempo real"""
        while True:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            self.system_cpu.set(cpu_percent)
            
            # Memoria
            memory = psutil.virtual_memory()
            self.system_memory.set(memory.percent)
            
            # Disco
            disk = psutil.disk_usage('/')
            disk_metric = Metric(
                name="system_disk_usage",
                value=disk.percent,
                timestamp=datetime.now(),
                labels={"mount": "/"}
            )
            self.metrics.append(disk_metric)
            
            # Red
            net_io = psutil.net_io_counters()
            net_metric = Metric(
                name="system_network_bytes",
                value=net_io.bytes_sent + net_io.bytes_recv,
                timestamp=datetime.now(),
                labels={"direction": "total"}
            )
            self.metrics.append(net_metric)
            
            await asyncio.sleep(60)  # Cada minuto
    
    def add_alert_rule(self, name: str, condition: str, threshold: float):
        """Agrega regla de alerta"""
        rule = {
            "name": name,
            "condition": condition,
            "threshold": threshold,
            "enabled": True
        }
        self.alert_rules.append(rule)
    
    async def check_alerts(self):
        """Verifica reglas de alerta"""
        for rule in self.alert_rules:
            if not rule["enabled"]:
                continue
                
            # Evaluar condición (simplificado)
            if rule["condition"] == "cpu_high" and self.system_cpu._value.get() > rule["threshold"]:
                await self.send_alert(rule["name"], f"CPU usage: {self.system_cpu._value.get()}%")
            
            elif rule["condition"] == "memory_high" and self.system_memory._value.get() > rule["threshold"]:
                await self.send_alert(rule["name"], f"Memory usage: {self.system_memory._value.get()}%")
    
    async def send_alert(self, rule_name: str, message: str):
        """Envía alerta a canales configurados"""
        alert = {
            "rule": rule_name,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "severity": "high"
        }
        
        # Enviar a canales configurados
        for channel in self.notification_channels:
            await self.send_to_channel(channel, alert)
    
    async def send_to_channel(self, channel: str, alert: Dict):
        """Envía alerta a canal específico"""
        if channel == "slack":
            # Simular envío a Slack
            print(f"Slack Alert: {alert}")
        elif channel == "email":
            # Simular envío por email
            print(f"Email Alert: {alert}")
        elif channel == "webhook":
            # Simular webhook
            print(f"Webhook Alert: {alert}")
    
    def record_request(self, duration: float, status_code: int = 200):
        """Registra métrica de request HTTP"""
        self.request_counter.inc()
        self.request_duration.observe(duration)
        
        # Métrica personalizada
        metric = Metric(
            name="http_request_duration",
            value=duration,
            timestamp=datetime.now(),
            labels={"status_code": str(status_code)}
        )
        self.metrics.append(metric)
    
    async def start_monitoring(self):
        """Inicia el sistema de monitoreo"""
        tasks = [
            self.collect_system_metrics(),
            self.monitor_alerts()
        ]
        await asyncio.gather(*tasks)
    
    async def monitor_alerts(self):
        """Monitorea alertas continuamente"""
        while True:
            await self.check_alerts()
            await asyncio.sleep(30)  # Cada 30 segundos

class ObservabilitySystem:
    def __init__(self):
        self.traces: List[Dict] = []
        self.logs: List[Dict] = []
        self.metrics: List[Metric] = []
    
    def add_trace(self, trace_id: str, operation: str, duration: float, tags: Dict[str, str]):
        """Agrega trace distribuido"""
        trace = {
            "trace_id": trace_id,
            "operation": operation,
            "duration": duration,
            "tags": tags,
            "timestamp": datetime.now().isoformat()
        }
        self.traces.append(trace)
    
    def add_log(self, level: str, message: str, context: Dict[str, str]):
        """Agrega log estructurado"""
        log = {
            "level": level,
            "message": message,
            "context": context,
            "timestamp": datetime.now().isoformat()
        }
        self.logs.append(log)
    
    def add_metric(self, name: str, value: float, labels: Dict[str, str]):
        """Agrega métrica personalizada"""
        metric = Metric(
            name=name,
            value=value,
            timestamp=datetime.now(),
            labels=labels
        )
        self.metrics.append(metric)
    
    def get_traces_by_operation(self, operation: str) -> List[Dict]:
        """Obtiene traces por operación"""
        return [t for t in self.traces if t["operation"] == operation]
    
    def get_logs_by_level(self, level: str) -> List[Dict]:
        """Obtiene logs por nivel"""
        return [l for l in self.logs if l["level"] == level]
    
    def get_metrics_by_name(self, name: str) -> List[Metric]:
        """Obtiene métricas por nombre"""
        return [m for m in self.metrics if m.name == name]

class DashboardAPI:
    def __init__(self, monitoring_system: MonitoringSystem, observability_system: ObservabilitySystem):
        self.monitoring = monitoring_system
        self.observability = observability_system
    
    async def get_system_health(self) -> Dict:
        """Obtiene estado de salud del sistema"""
        return {
            "cpu_usage": self.monitoring.system_cpu._value.get(),
            "memory_usage": self.monitoring.system_memory._value.get(),
            "total_requests": self.monitoring.request_counter._value.get(),
            "avg_response_time": self.monitoring.request_duration.observe(0),  # Placeholder
            "status": "healthy" if self.monitoring.system_cpu._value.get() < 80 else "warning"
        }
    
    async def get_metrics_summary(self) -> Dict:
        """Obtiene resumen de métricas"""
        return {
            "total_metrics": len(self.monitoring.metrics),
            "total_traces": len(self.observability.traces),
            "total_logs": len(self.observability.logs),
            "recent_alerts": len([m for m in self.monitoring.metrics if m.name.startswith("alert")])
        }
    
    async def get_performance_data(self, time_range: str = "1h") -> Dict:
        """Obtiene datos de rendimiento"""
        # Simular datos de rendimiento
        return {
            "response_times": [0.1, 0.2, 0.15, 0.3, 0.25],
            "throughput": [100, 150, 120, 180, 200],
            "error_rate": [0.01, 0.02, 0.015, 0.03, 0.025]
        }

# Ejercicio 1: Sistema de Monitoreo Personalizado
async def ejercicio_monitoreo_personalizado():
    """Implementa sistema de monitoreo con métricas personalizadas"""
    monitoring = MonitoringSystem()
    observability = ObservabilitySystem()
    
    # Configurar reglas de alerta
    monitoring.add_alert_rule("high_cpu", "cpu_high", 80.0)
    monitoring.add_alert_rule("high_memory", "memory_high", 85.0)
    
    # Configurar canales de notificación
    monitoring.notification_channels = ["slack", "email"]
    
    # Simular requests
    monitoring.record_request(0.1, 200)
    monitoring.record_request(0.3, 200)
    monitoring.record_request(0.05, 500)
    
    # Agregar observabilidad
    observability.add_trace("trace_001", "user_login", 0.15, {"user_id": "123"})
    observability.add_log("INFO", "User logged in successfully", {"user_id": "123"})
    observability.add_metric("user_sessions", 1, {"status": "active"})
    
    # Verificar alertas
    await monitoring.check_alerts()
    
    print("Sistema de monitoreo configurado y funcionando")
    return monitoring, observability

# Ejercicio 2: Dashboard de Métricas en Tiempo Real
async def ejercicio_dashboard_tiempo_real():
    """Implementa dashboard de métricas en tiempo real"""
    monitoring, observability = await ejercicio_monitoreo_personalizado()
    dashboard = DashboardAPI(monitoring, observability)
    
    # Obtener datos del dashboard
    health = await dashboard.get_system_health()
    summary = await dashboard.get_metrics_summary()
    performance = await dashboard.get_performance_data()
    
    print("=== Dashboard de Monitoreo ===")
    print(f"Estado del Sistema: {health['status']}")
    print(f"CPU: {health['cpu_usage']}%")
    print(f"Memoria: {health['memory_usage']}%")
    print(f"Total Requests: {summary['total_metrics']}")
    print(f"Traces Activos: {summary['total_traces']}")
    print(f"Logs: {summary['total_logs']}")
    
    return dashboard

if __name__ == "__main__":
    # Ejecutar ejercicios
    asyncio.run(ejercicio_monitoreo_personalizado())
    asyncio.run(ejercicio_dashboard_tiempo_real())
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Monitoreo Personalizado
Implementa un sistema de monitoreo con métricas personalizadas, reglas de alerta y notificaciones.

### Ejercicio 2: Dashboard de Métricas en Tiempo Real
Crea un dashboard que muestre métricas del sistema en tiempo real con alertas y visualizaciones.

## Navegación
- [README.md](README.md) - Módulo 9: Senior 3
- [Clase 5: ML en Producción](clase_5_ml_produccion.md)
- [Clase 7: Testing Avanzado](clase_7_testing_avanzado.md)
- [Volver al Módulo 8](../senior_2/README.md)
- [Ir al Módulo 10](../senior_4/README.md)
- [Volver al Inicio](../../README.md)
