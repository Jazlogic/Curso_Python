# Clase 7: Monitoreo y Observabilidad

## Objetivos de la Clase
- Implementar distributed tracing con Jaeger
- Crear métricas y alertas con Prometheus
- Implementar logging centralizado con ELK
- Diseñar APM (Application Performance Monitoring)
- Crear SLAs y SLOs

## 1. Distributed Tracing

### Jaeger Implementation
```python
# monitoring/tracing/jaeger_client.py
from jaeger_client import Config
from opentracing import global_tracer
import time
import logging
from functools import wraps

class TracingService:
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.tracer = None
        self.setup_tracer()
    
    def setup_tracer(self):
        """Configurar tracer de Jaeger"""
        config = Config(
            config={
                'sampler': {
                    'type': 'const',
                    'param': 1,
                },
                'local_agent': {
                    'reporting_host': 'localhost',
                    'reporting_port': 6831,
                },
                'logging': True,
            },
            service_name=self.service_name
        )
        
        self.tracer = config.initialize_tracer()
        global_tracer(self.tracer)
        logging.info(f"Jaeger tracer initialized for service: {self.service_name}")
    
    def trace_function(self, operation_name: str = None):
        """Decorador para trazar funciones"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                op_name = operation_name or f"{func.__module__}.{func.__name__}"
                
                with self.tracer.start_span(op_name) as span:
                    # Agregar tags útiles
                    span.set_tag('function.name', func.__name__)
                    span.set_tag('function.module', func.__module__)
                    
                    # Agregar argumentos como tags (cuidado con datos sensibles)
                    if args:
                        span.set_tag('args.count', len(args))
                    if kwargs:
                        span.set_tag('kwargs.keys', list(kwargs.keys()))
                    
                    try:
                        result = func(*args, **kwargs)
                        span.set_tag('success', True)
                        return result
                    except Exception as e:
                        span.set_tag('success', False)
                        span.set_tag('error', str(e))
                        span.log_kv({'event': 'error', 'error.object': e})
                        raise
            return wrapper
        return decorator
    
    def trace_http_request(self, method: str, url: str, headers: dict = None):
        """Trazar requests HTTP"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                with self.tracer.start_span(f"{method} {url}") as span:
                    span.set_tag('http.method', method)
                    span.set_tag('http.url', url)
                    
                    if headers:
                        span.set_tag('http.headers', str(headers))
                    
                    start_time = time.time()
                    try:
                        result = func(*args, **kwargs)
                        duration = time.time() - start_time
                        
                        span.set_tag('http.status_code', getattr(result, 'status_code', 200))
                        span.set_tag('http.duration', duration)
                        span.set_tag('success', True)
                        
                        return result
                    except Exception as e:
                        duration = time.time() - start_time
                        span.set_tag('http.duration', duration)
                        span.set_tag('success', False)
                        span.set_tag('error', str(e))
                        span.log_kv({'event': 'error', 'error.object': e})
                        raise
            return wrapper
        return decorator
    
    def trace_database_query(self, query: str, database: str):
        """Trazar queries de base de datos"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                with self.tracer.start_span(f"DB Query: {database}") as span:
                    span.set_tag('db.system', database)
                    span.set_tag('db.statement', query)
                    
                    start_time = time.time()
                    try:
                        result = func(*args, **kwargs)
                        duration = time.time() - start_time
                        
                        span.set_tag('db.duration', duration)
                        span.set_tag('success', True)
                        
                        return result
                    except Exception as e:
                        duration = time.time() - start_time
                        span.set_tag('db.duration', duration)
                        span.set_tag('success', False)
                        span.set_tag('error', str(e))
                        span.log_kv({'event': 'error', 'error.object': e})
                        raise
            return wrapper
        return decorator
    
    def close(self):
        """Cerrar tracer"""
        if self.tracer:
            self.tracer.close()
            logging.info("Jaeger tracer closed")

# Ejemplo de uso
tracing_service = TracingService("python-app")

@tracing_service.trace_function("user_authentication")
def authenticate_user(user_id: str, password: str):
    time.sleep(0.1)  # Simular autenticación
    return {"user_id": user_id, "authenticated": True}

@tracing_service.trace_http_request("GET", "/api/users")
def get_users():
    time.sleep(0.2)  # Simular request HTTP
    return {"users": ["user1", "user2", "user3"]}

@tracing_service.trace_database_query("SELECT * FROM users", "postgresql")
def query_users():
    time.sleep(0.05)  # Simular query de BD
    return [{"id": 1, "name": "John"}, {"id": 2, "name": "Jane"}]
```

## 2. Prometheus Metrics

### Prometheus Implementation
```python
# monitoring/metrics/prometheus_client.py
from prometheus_client import Counter, Histogram, Gauge, Summary, generate_latest, CONTENT_TYPE_LATEST
from prometheus_client.exposition import start_http_server
import time
import logging
from functools import wraps

class MetricsService:
    def __init__(self, port: int = 8000):
        self.port = port
        self.metrics = {}
        self.setup_metrics()
        self.start_server()
    
    def setup_metrics(self):
        """Configurar métricas de Prometheus"""
        # Contadores
        self.metrics['http_requests_total'] = Counter(
            'http_requests_total',
            'Total HTTP requests',
            ['method', 'endpoint', 'status']
        )
        
        self.metrics['database_queries_total'] = Counter(
            'database_queries_total',
            'Total database queries',
            ['database', 'operation']
        )
        
        self.metrics['errors_total'] = Counter(
            'errors_total',
            'Total errors',
            ['service', 'error_type']
        )
        
        # Histogramas
        self.metrics['http_request_duration'] = Histogram(
            'http_request_duration_seconds',
            'HTTP request duration',
            ['method', 'endpoint'],
            buckets=[0.1, 0.5, 1.0, 2.0, 5.0]
        )
        
        self.metrics['database_query_duration'] = Histogram(
            'database_query_duration_seconds',
            'Database query duration',
            ['database', 'operation'],
            buckets=[0.01, 0.05, 0.1, 0.5, 1.0]
        )
        
        # Gauges
        self.metrics['active_connections'] = Gauge(
            'active_connections',
            'Active connections',
            ['service']
        )
        
        self.metrics['memory_usage'] = Gauge(
            'memory_usage_bytes',
            'Memory usage in bytes',
            ['service']
        )
        
        # Summaries
        self.metrics['response_size'] = Summary(
            'response_size_bytes',
            'Response size in bytes',
            ['method', 'endpoint']
        )
        
        logging.info("Prometheus metrics initialized")
    
    def start_server(self):
        """Iniciar servidor de métricas"""
        start_http_server(self.port)
        logging.info(f"Prometheus metrics server started on port {self.port}")
    
    def track_http_request(self, method: str, endpoint: str, status: int, duration: float):
        """Registrar métrica de request HTTP"""
        self.metrics['http_requests_total'].labels(
            method=method,
            endpoint=endpoint,
            status=status
        ).inc()
        
        self.metrics['http_request_duration'].labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
    
    def track_database_query(self, database: str, operation: str, duration: float):
        """Registrar métrica de query de BD"""
        self.metrics['database_queries_total'].labels(
            database=database,
            operation=operation
        ).inc()
        
        self.metrics['database_query_duration'].labels(
            database=database,
            operation=operation
        ).observe(duration)
    
    def track_error(self, service: str, error_type: str):
        """Registrar error"""
        self.metrics['errors_total'].labels(
            service=service,
            error_type=error_type
        ).inc()
    
    def set_active_connections(self, service: str, count: int):
        """Establecer número de conexiones activas"""
        self.metrics['active_connections'].labels(service=service).set(count)
    
    def set_memory_usage(self, service: str, bytes_used: int):
        """Establecer uso de memoria"""
        self.metrics['memory_usage'].labels(service=service).set(bytes_used)
    
    def track_response_size(self, method: str, endpoint: str, size: int):
        """Registrar tamaño de respuesta"""
        self.metrics['response_size'].labels(
            method=method,
            endpoint=endpoint
        ).observe(size)
    
    def monitor_function(self, service: str):
        """Decorador para monitorear funciones"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    duration = time.time() - start_time
                    
                    # Registrar métricas de éxito
                    self.metrics['http_requests_total'].labels(
                        method='FUNCTION',
                        endpoint=func.__name__,
                        status=200
                    ).inc()
                    
                    return result
                except Exception as e:
                    duration = time.time() - start_time
                    
                    # Registrar métricas de error
                    self.track_error(service, type(e).__name__)
                    self.metrics['http_requests_total'].labels(
                        method='FUNCTION',
                        endpoint=func.__name__,
                        status=500
                    ).inc()
                    
                    raise
            return wrapper
        return decorator

# Ejemplo de uso
metrics_service = MetricsService(port=8001)

@metrics_service.monitor_function("user-service")
def create_user(user_data: dict):
    time.sleep(0.1)  # Simular procesamiento
    return {"user_id": "123", "status": "created"}

# Registrar métricas manualmente
metrics_service.track_http_request("GET", "/api/users", 200, 0.15)
metrics_service.track_database_query("postgresql", "SELECT", 0.05)
metrics_service.set_active_connections("web-server", 25)
```

## 3. Centralized Logging

### ELK Stack Implementation
```python
# monitoring/logging/elk_client.py
import logging
import json
from datetime import datetime
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError
import socket
import os

class ELKLogger:
    def __init__(self, elasticsearch_host: str = "localhost", elasticsearch_port: int = 9200):
        self.es = Elasticsearch([{'host': elasticsearch_host, 'port': elasticsearch_port}])
        self.hostname = socket.gethostname()
        self.service_name = os.getenv('SERVICE_NAME', 'python-app')
        self.environment = os.getenv('ENVIRONMENT', 'development')
        
        # Configurar logger
        self.logger = logging.getLogger(self.service_name)
        self.logger.setLevel(logging.INFO)
        
        # Handler para Elasticsearch
        self.es_handler = ElasticsearchHandler(self.es, self.service_name)
        self.logger.addHandler(self.es_handler)
        
        # Handler para consola
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
    
    def log_request(self, method: str, path: str, status_code: int, duration: float, 
                   user_id: str = None, request_id: str = None):
        """Log de request HTTP"""
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'INFO',
            'service': self.service_name,
            'environment': self.environment,
            'hostname': self.hostname,
            'type': 'http_request',
            'method': method,
            'path': path,
            'status_code': status_code,
            'duration': duration,
            'user_id': user_id,
            'request_id': request_id
        }
        
        self.logger.info(json.dumps(log_data))
    
    def log_error(self, error: Exception, context: dict = None, request_id: str = None):
        """Log de errores"""
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'ERROR',
            'service': self.service_name,
            'environment': self.environment,
            'hostname': self.hostname,
            'type': 'error',
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context or {},
            'request_id': request_id
        }
        
        self.logger.error(json.dumps(log_data))
    
    def log_database_query(self, query: str, database: str, duration: float, 
                          success: bool, error: str = None):
        """Log de queries de BD"""
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'INFO',
            'service': self.service_name,
            'environment': self.environment,
            'hostname': self.hostname,
            'type': 'database_query',
            'database': database,
            'query': query,
            'duration': duration,
            'success': success,
            'error': error
        }
        
        self.logger.info(json.dumps(log_data))
    
    def log_business_event(self, event_type: str, event_data: dict, user_id: str = None):
        """Log de eventos de negocio"""
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'INFO',
            'service': self.service_name,
            'environment': self.environment,
            'hostname': self.hostname,
            'type': 'business_event',
            'event_type': event_type,
            'event_data': event_data,
            'user_id': user_id
        }
        
        self.logger.info(json.dumps(log_data))
    
    def log_performance(self, operation: str, duration: float, metadata: dict = None):
        """Log de métricas de rendimiento"""
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'INFO',
            'service': self.service_name,
            'environment': self.environment,
            'hostname': self.hostname,
            'type': 'performance',
            'operation': operation,
            'duration': duration,
            'metadata': metadata or {}
        }
        
        self.logger.info(json.dumps(log_data))

class ElasticsearchHandler(logging.Handler):
    def __init__(self, es_client, service_name):
        super().__init__()
        self.es = es_client
        self.service_name = service_name
        self.index_pattern = f"logs-{service_name}-%Y.%m.%d"
    
    def emit(self, record):
        try:
            # Crear documento para Elasticsearch
            doc = {
                '@timestamp': datetime.utcnow().isoformat(),
                'message': record.getMessage(),
                'level': record.levelname,
                'service': self.service_name,
                'logger': record.name,
                'module': record.module,
                'function': record.funcName,
                'line': record.lineno
            }
            
            # Agregar campos adicionales si existen
            if hasattr(record, 'user_id'):
                doc['user_id'] = record.user_id
            if hasattr(record, 'request_id'):
                doc['request_id'] = record.request_id
            
            # Indexar en Elasticsearch
            index_name = datetime.now().strftime(self.index_pattern)
            self.es.index(index=index_name, body=doc)
            
        except ConnectionError:
            # Si no se puede conectar a Elasticsearch, no hacer nada
            pass
        except Exception as e:
            # Log del error de logging (evitar recursión)
            print(f"Error in ElasticsearchHandler: {e}")

# Ejemplo de uso
elk_logger = ELKLogger()

# Log de request
elk_logger.log_request("GET", "/api/users", 200, 0.15, "user123", "req-456")

# Log de error
try:
    raise ValueError("Invalid input")
except Exception as e:
    elk_logger.log_error(e, {"input": "test"}, "req-456")

# Log de query de BD
elk_logger.log_database_query("SELECT * FROM users", "postgresql", 0.05, True)

# Log de evento de negocio
elk_logger.log_business_event("user_registered", {"email": "user@example.com"}, "user123")

# Log de rendimiento
elk_logger.log_performance("data_processing", 0.25, {"records_processed": 1000})
```

## 4. APM (Application Performance Monitoring)

### APM Implementation
```python
# monitoring/apm/apm_client.py
import time
import psutil
import threading
from typing import Dict, Any, Optional
import json
from datetime import datetime
import logging

class APMClient:
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.metrics = {}
        self.transactions = {}
        self.spans = {}
        self.performance_data = []
        self.monitoring_thread = None
        self.running = False
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def start_monitoring(self):
        """Iniciar monitoreo de rendimiento"""
        self.running = True
        self.monitoring_thread = threading.Thread(target=self._monitor_performance)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
        self.logger.info("APM monitoring started")
    
    def stop_monitoring(self):
        """Detener monitoreo"""
        self.running = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
        self.logger.info("APM monitoring stopped")
    
    def _monitor_performance(self):
        """Monitorear rendimiento del sistema"""
        while self.running:
            try:
                # Métricas del sistema
                cpu_percent = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_usage('/')
                
                # Métricas de red
                network = psutil.net_io_counters()
                
                # Métricas de procesos
                process = psutil.Process()
                process_cpu = process.cpu_percent()
                process_memory = process.memory_info()
                
                performance_data = {
                    'timestamp': datetime.utcnow().isoformat(),
                    'service': self.service_name,
                    'system': {
                        'cpu_percent': cpu_percent,
                        'memory_percent': memory.percent,
                        'memory_used': memory.used,
                        'memory_available': memory.available,
                        'disk_percent': disk.percent,
                        'disk_used': disk.used,
                        'disk_free': disk.free
                    },
                    'network': {
                        'bytes_sent': network.bytes_sent,
                        'bytes_recv': network.bytes_recv,
                        'packets_sent': network.packets_sent,
                        'packets_recv': network.packets_recv
                    },
                    'process': {
                        'cpu_percent': process_cpu,
                        'memory_rss': process_memory.rss,
                        'memory_vms': process_memory.vms,
                        'num_threads': process.num_threads()
                    }
                }
                
                self.performance_data.append(performance_data)
                
                # Mantener solo los últimos 1000 registros
                if len(self.performance_data) > 1000:
                    self.performance_data = self.performance_data[-1000:]
                
                time.sleep(5)  # Monitorear cada 5 segundos
                
            except Exception as e:
                self.logger.error(f"Error monitoring performance: {e}")
                time.sleep(5)
    
    def start_transaction(self, transaction_name: str, transaction_type: str = "request") -> str:
        """Iniciar transacción"""
        transaction_id = f"txn_{int(time.time() * 1000)}"
        
        self.transactions[transaction_id] = {
            'id': transaction_id,
            'name': transaction_name,
            'type': transaction_type,
            'start_time': time.time(),
            'spans': [],
            'status': 'started'
        }
        
        self.logger.info(f"Started transaction: {transaction_name} ({transaction_id})")
        return transaction_id
    
    def end_transaction(self, transaction_id: str, status: str = "success"):
        """Finalizar transacción"""
        if transaction_id in self.transactions:
            transaction = self.transactions[transaction_id]
            transaction['end_time'] = time.time()
            transaction['duration'] = transaction['end_time'] - transaction['start_time']
            transaction['status'] = status
            
            self.logger.info(f"Ended transaction: {transaction['name']} - Duration: {transaction['duration']:.3f}s")
    
    def start_span(self, transaction_id: str, span_name: str, span_type: str = "custom") -> str:
        """Iniciar span"""
        span_id = f"span_{int(time.time() * 1000)}"
        
        self.spans[span_id] = {
            'id': span_id,
            'transaction_id': transaction_id,
            'name': span_name,
            'type': span_type,
            'start_time': time.time(),
            'status': 'started'
        }
        
        if transaction_id in self.transactions:
            self.transactions[transaction_id]['spans'].append(span_id)
        
        return span_id
    
    def end_span(self, span_id: str, status: str = "success"):
        """Finalizar span"""
        if span_id in self.spans:
            span = self.spans[span_id]
            span['end_time'] = time.time()
            span['duration'] = span['end_time'] - span['start_time']
            span['status'] = status
    
    def add_span_data(self, span_id: str, data: Dict[str, Any]):
        """Agregar datos al span"""
        if span_id in self.spans:
            if 'data' not in self.spans[span_id]:
                self.spans[span_id]['data'] = {}
            self.spans[span_id]['data'].update(data)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Obtener resumen de rendimiento"""
        if not self.performance_data:
            return {}
        
        # Calcular estadísticas de CPU
        cpu_values = [d['system']['cpu_percent'] for d in self.performance_data]
        memory_values = [d['system']['memory_percent'] for d in self.performance_data]
        
        # Calcular estadísticas de transacciones
        completed_transactions = [t for t in self.transactions.values() if 'duration' in t]
        transaction_durations = [t['duration'] for t in completed_transactions]
        
        return {
            'system': {
                'cpu_avg': sum(cpu_values) / len(cpu_values),
                'cpu_max': max(cpu_values),
                'memory_avg': sum(memory_values) / len(memory_values),
                'memory_max': max(memory_values)
            },
            'transactions': {
                'total': len(completed_transactions),
                'avg_duration': sum(transaction_durations) / len(transaction_durations) if transaction_durations else 0,
                'max_duration': max(transaction_durations) if transaction_durations else 0
            },
            'spans': {
                'total': len(self.spans)
            }
        }
    
    def export_data(self) -> Dict[str, Any]:
        """Exportar datos de APM"""
        return {
            'service': self.service_name,
            'timestamp': datetime.utcnow().isoformat(),
            'performance_summary': self.get_performance_summary(),
            'recent_performance': self.performance_data[-10:],  # Últimos 10 registros
            'active_transactions': len([t for t in self.transactions.values() if t['status'] == 'started']),
            'total_spans': len(self.spans)
        }

# Ejemplo de uso
apm_client = APMClient("python-app")
apm_client.start_monitoring()

# Simular transacción
transaction_id = apm_client.start_transaction("user_registration", "request")

# Simular spans
span_id1 = apm_client.start_span(transaction_id, "validate_input", "validation")
time.sleep(0.1)
apm_client.end_span(span_id1)

span_id2 = apm_client.start_span(transaction_id, "save_to_database", "database")
apm_client.add_span_data(span_id2, {"table": "users", "operation": "insert"})
time.sleep(0.2)
apm_client.end_span(span_id2)

apm_client.end_transaction(transaction_id, "success")

# Obtener resumen
summary = apm_client.get_performance_summary()
print(f"Performance Summary: {summary}")
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Sistema de Monitoreo Completo
```python
# ejercicio_monitoring_system.py
import time
import threading
import random
from datetime import datetime
import json

class MonitoringSystem:
    def __init__(self):
        self.tracing_service = TracingService("monitoring-demo")
        self.metrics_service = MetricsService(port=8002)
        self.elk_logger = ELKLogger()
        self.apm_client = APMClient("monitoring-demo")
        
        self.apm_client.start_monitoring()
    
    def simulate_user_journey(self, user_id: str):
        """Simular jornada completa de usuario"""
        transaction_id = self.apm_client.start_transaction(f"user_journey_{user_id}", "user_journey")
        
        try:
            # 1. Login
            self._simulate_login(user_id, transaction_id)
            
            # 2. Browse products
            self._simulate_browse_products(user_id, transaction_id)
            
            # 3. Add to cart
            self._simulate_add_to_cart(user_id, transaction_id)
            
            # 4. Checkout
            self._simulate_checkout(user_id, transaction_id)
            
            self.apm_client.end_transaction(transaction_id, "success")
            self.elk_logger.log_business_event("user_journey_completed", {"user_id": user_id}, user_id)
            
        except Exception as e:
            self.apm_client.end_transaction(transaction_id, "error")
            self.elk_logger.log_error(e, {"user_id": user_id}, transaction_id)
            self.metrics_service.track_error("user-service", type(e).__name__)
    
    def _simulate_login(self, user_id: str, transaction_id: str):
        """Simular proceso de login"""
        span_id = self.apm_client.start_span(transaction_id, "user_login", "authentication")
        
        start_time = time.time()
        
        # Simular validación
        time.sleep(random.uniform(0.1, 0.3))
        
        # Simular consulta a BD
        db_span_id = self.apm_client.start_span(transaction_id, "db_query_user", "database")
        time.sleep(random.uniform(0.05, 0.15))
        self.apm_client.end_span(db_span_id)
        
        duration = time.time() - start_time
        
        # Registrar métricas
        self.metrics_service.track_http_request("POST", "/api/login", 200, duration)
        self.metrics_service.track_database_query("postgresql", "SELECT", duration)
        
        # Registrar logs
        self.elk_logger.log_request("POST", "/api/login", 200, duration, user_id, transaction_id)
        self.elk_logger.log_database_query("SELECT * FROM users WHERE id = ?", "postgresql", duration, True)
        
        self.apm_client.end_span(span_id)
    
    def _simulate_browse_products(self, user_id: str, transaction_id: str):
        """Simular navegación de productos"""
        span_id = self.apm_client.start_span(transaction_id, "browse_products", "navigation")
        
        start_time = time.time()
        
        # Simular múltiples requests
        for i in range(random.randint(3, 8)):
            request_duration = random.uniform(0.05, 0.2)
            self.metrics_service.track_http_request("GET", f"/api/products/page/{i}", 200, request_duration)
            self.elk_logger.log_request("GET", f"/api/products/page/{i}", 200, request_duration, user_id, transaction_id)
            time.sleep(request_duration)
        
        duration = time.time() - start_time
        self.apm_client.end_span(span_id)
    
    def _simulate_add_to_cart(self, user_id: str, transaction_id: str):
        """Simular agregar al carrito"""
        span_id = self.apm_client.start_span(transaction_id, "add_to_cart", "cart_operation")
        
        start_time = time.time()
        
        # Simular validación de stock
        stock_duration = random.uniform(0.05, 0.1)
        self.metrics_service.track_database_query("postgresql", "SELECT", stock_duration)
        self.elk_logger.log_database_query("SELECT stock FROM products WHERE id = ?", "postgresql", stock_duration, True)
        time.sleep(stock_duration)
        
        # Simular actualización de carrito
        cart_duration = random.uniform(0.1, 0.2)
        self.metrics_service.track_database_query("postgresql", "UPDATE", cart_duration)
        self.elk_logger.log_database_query("UPDATE cart SET quantity = ? WHERE user_id = ?", "postgresql", cart_duration, True)
        time.sleep(cart_duration)
        
        duration = time.time() - start_time
        self.metrics_service.track_http_request("POST", "/api/cart/add", 200, duration)
        self.elk_logger.log_request("POST", "/api/cart/add", 200, duration, user_id, transaction_id)
        
        self.apm_client.end_span(span_id)
    
    def _simulate_checkout(self, user_id: str, transaction_id: str):
        """Simular proceso de checkout"""
        span_id = self.apm_client.start_span(transaction_id, "checkout", "payment")
        
        start_time = time.time()
        
        # Simular validación de carrito
        time.sleep(random.uniform(0.1, 0.2))
        
        # Simular procesamiento de pago
        payment_duration = random.uniform(0.5, 1.5)
        time.sleep(payment_duration)
        
        # Simular actualización de inventario
        inventory_duration = random.uniform(0.1, 0.3)
        self.metrics_service.track_database_query("postgresql", "UPDATE", inventory_duration)
        time.sleep(inventory_duration)
        
        # Simular envío de email
        email_duration = random.uniform(0.2, 0.5)
        time.sleep(email_duration)
        
        duration = time.time() - start_time
        self.metrics_service.track_http_request("POST", "/api/checkout", 200, duration)
        self.elk_logger.log_request("POST", "/api/checkout", 200, duration, user_id, transaction_id)
        
        self.apm_client.end_span(span_id)
    
    def run_simulation(self, num_users: int = 10, duration_minutes: int = 5):
        """Ejecutar simulación completa"""
        print(f"Starting monitoring simulation with {num_users} users for {duration_minutes} minutes...")
        
        end_time = time.time() + (duration_minutes * 60)
        
        while time.time() < end_time:
            # Simular usuarios concurrentes
            threads = []
            for i in range(num_users):
                user_id = f"user_{random.randint(1000, 9999)}"
                thread = threading.Thread(target=self.simulate_user_journey, args=(user_id,))
                threads.append(thread)
                thread.start()
            
            # Esperar a que terminen todos los threads
            for thread in threads:
                thread.join()
            
            # Pausa entre rondas
            time.sleep(random.uniform(10, 30))
        
        # Mostrar resultados finales
        self.show_results()
    
    def show_results(self):
        """Mostrar resultados de la simulación"""
        print("\n" + "="*50)
        print("MONITORING SIMULATION RESULTS")
        print("="*50)
        
        # Resumen de APM
        apm_summary = self.apm_client.get_performance_summary()
        print(f"\nAPM Summary:")
        print(f"  System CPU Avg: {apm_summary['system']['cpu_avg']:.2f}%")
        print(f"  System Memory Avg: {apm_summary['system']['memory_avg']:.2f}%")
        print(f"  Total Transactions: {apm_summary['transactions']['total']}")
        print(f"  Avg Transaction Duration: {apm_summary['transactions']['avg_duration']:.3f}s")
        print(f"  Total Spans: {apm_summary['spans']['total']}")
        
        # Exportar datos
        export_data = self.apm_client.export_data()
        print(f"\nExport Data:")
        print(f"  Service: {export_data['service']}")
        print(f"  Active Transactions: {export_data['active_transactions']}")
        print(f"  Total Spans: {export_data['total_spans']}")
        
        print(f"\nSimulation completed successfully!")
        print(f"Check Prometheus metrics at: http://localhost:8002")
        print(f"Check Jaeger traces at: http://localhost:16686")

def main():
    monitoring_system = MonitoringSystem()
    monitoring_system.run_simulation(num_users=5, duration_minutes=2)

if __name__ == "__main__":
    main()
```

## Resumen de la Clase

En esta clase hemos cubierto Monitoreo y Observabilidad:

### Conceptos Clave:
1. **Distributed Tracing**: Jaeger para seguimiento de requests
2. **Prometheus Metrics**: Métricas y alertas en tiempo real
3. **Centralized Logging**: ELK Stack para logs centralizados
4. **APM**: Monitoreo de rendimiento de aplicaciones
5. **SLAs/SLOs**: Acuerdos de nivel de servicio

### Habilidades Desarrolladas:
- Implementar distributed tracing con Jaeger
- Crear métricas y alertas con Prometheus
- Configurar logging centralizado con ELK
- Implementar APM para monitoreo de rendimiento
- Diseñar SLAs y SLOs para aplicaciones

### Próximos Pasos:
En la siguiente clase exploraremos Seguridad Avanzada.

---

**Navegación:**
- [← Clase 6: Infraestructura como Código](clase_6_infraestructura_codigo.md)
- [Clase 8: Seguridad Avanzada →](clase_8_seguridad_avanzada.md)
