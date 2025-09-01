# Clase 1: Arquitecturas de Microservicios Avanzadas

## Descripción de la Clase

En esta clase exploraremos los patrones más avanzados de microservicios, incluyendo service mesh, sidecar patterns, circuit breakers robustos, y arquitecturas CQRS/Event Sourcing de nivel empresarial.

## Objetivos de Aprendizaje

- Implementar patrones de microservicios complejos
- Diseñar service mesh y sidecar patterns
- Implementar circuit breakers y fallbacks avanzados
- Aplicar Event Sourcing y CQRS avanzado

## Contenido Teórico

### 1. Patrones de Microservicios Avanzados

#### Service Mesh
Un service mesh es una capa de infraestructura que maneja la comunicación entre servicios, proporcionando funcionalidades como:
- Service discovery
- Load balancing
- Circuit breaking
- Observabilidad
- Seguridad

#### Sidecar Pattern
El patrón sidecar adjunta un contenedor auxiliar a cada instancia de servicio para manejar:
- Logging
- Monitoring
- Security
- Communication

### 2. Circuit Breakers y Fallbacks Avanzados

#### Estados del Circuit Breaker
- **Closed**: Funciona normalmente
- **Open**: Bloquea requests
- **Half-Open**: Permite requests de prueba

#### Estrategias de Fallback
- Return default values
- Use cached data
- Call alternative service
- Exponential backoff

### 3. Event Sourcing y CQRS Avanzado

#### Event Sourcing
- Store all events that happened
- Rebuild state from events
- Event versioning and migration
- Event replay capabilities

#### CQRS (Command Query Responsibility Segregation)
- Separate read and write models
- Optimize each for their purpose
- Event-driven updates
- Eventual consistency

## Implementación Práctica

### Patrón 1: Service Mesh Simulado

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import asyncio
import time
import random

class ServiceMesh:
    """Simulación de un service mesh para microservicios"""
    
    def __init__(self):
        self.services: Dict[str, 'Microservice'] = {}
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.load_balancers: Dict[str, LoadBalancer] = {}
        
    def register_service(self, service: 'Microservice'):
        """Registra un servicio en el mesh"""
        self.services[service.name] = service
        self.circuit_breakers[service.name] = CircuitBreaker()
        self.load_balancers[service.name] = LoadBalancer()
        
    async def call_service(self, service_name: str, method: str, *args, **kwargs):
        """Llama a un servicio a través del mesh"""
        if service_name not in self.services:
            raise ValueError(f"Service {service_name} not found")
            
        # Verificar circuit breaker
        if self.circuit_breakers[service_name].is_open():
            raise Exception(f"Circuit breaker open for {service_name}")
            
        # Seleccionar instancia
        instance = self.load_balancers[service_name].select_instance()
        
        try:
            # Llamar al servicio
            result = await instance.call(method, *args, **kwargs)
            self.circuit_breakers[service_name].on_success()
            return result
        except Exception as e:
            self.circuit_breakers[service_name].on_failure()
            raise e

class CircuitBreaker:
    """Implementación de circuit breaker"""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = 0
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        
    def is_open(self) -> bool:
        """Verifica si el circuit breaker está abierto"""
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
                return False
            return True
        return False
        
    def on_success(self):
        """Maneja un éxito"""
        self.failure_count = 0
        self.state = "CLOSED"
        
    def on_failure(self):
        """Maneja un fallo"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"

class LoadBalancer:
    """Load balancer simple con round-robin"""
    
    def __init__(self):
        self.instances = []
        self.current_index = 0
        
    def add_instance(self, instance):
        """Añade una instancia al load balancer"""
        self.instances.append(instance)
        
    def select_instance(self):
        """Selecciona la siguiente instancia"""
        if not self.instances:
            raise Exception("No instances available")
            
        instance = self.instances[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.instances)
        return instance
```

### Patrón 2: Microservicio con Sidecar

```python
class Microservice:
    """Microservicio base con capacidades avanzadas"""
    
    def __init__(self, name: str):
        self.name = name
        self.sidecar = Sidecar(self)
        self.event_store = EventStore()
        self.command_handler = CommandHandler()
        self.query_handler = QueryHandler()
        
    async def call(self, method: str, *args, **kwargs):
        """Ejecuta un método del servicio"""
        # Logging a través del sidecar
        self.sidecar.log(f"Calling {method} with {args} {kwargs}")
        
        # Métricas a través del sidecar
        start_time = time.time()
        
        try:
            # Ejecutar el método
            if hasattr(self, method):
                result = await getattr(self, method)(*args, **kwargs)
                self.sidecar.record_metric(f"{method}_success", 1)
                return result
            else:
                raise AttributeError(f"Method {method} not found")
        except Exception as e:
            self.sidecar.record_metric(f"{method}_error", 1)
            self.sidecar.log(f"Error in {method}: {e}")
            raise
        finally:
            # Medir tiempo de ejecución
            execution_time = time.time() - start_time
            self.sidecar.record_metric(f"{method}_duration", execution_time)

class Sidecar:
    """Sidecar para logging, métricas y seguridad"""
    
    def __init__(self, service: Microservice):
        self.service = service
        self.logs = []
        self.metrics = {}
        
    def log(self, message: str):
        """Logging estructurado"""
        log_entry = {
            "timestamp": time.time(),
            "service": self.service.name,
            "level": "INFO",
            "message": message
        }
        self.logs.append(log_entry)
        print(f"[{self.service.name}] {message}")
        
    def record_metric(self, name: str, value: float):
        """Registra una métrica"""
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(value)
        
    def get_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas agregadas"""
        result = {}
        for name, values in self.metrics.items():
            if values:
                result[name] = {
                    "count": len(values),
                    "sum": sum(values),
                    "avg": sum(values) / len(values),
                    "min": min(values),
                    "max": max(values)
                }
        return result
```

### Patrón 3: Event Sourcing y CQRS

```python
class EventStore:
    """Almacén de eventos para Event Sourcing"""
    
    def __init__(self):
        self.events = []
        self.event_handlers = {}
        
    def append_event(self, event: 'Event'):
        """Añade un evento al store"""
        self.events.append(event)
        
        # Notificar a los handlers
        event_type = type(event).__name__
        if event_type in self.event_handlers:
            for handler in self.event_handlers[event_type]:
                handler(event)
                
    def get_events(self, aggregate_id: str) -> list:
        """Obtiene eventos para un agregado específico"""
        return [e for e in self.events if e.aggregate_id == aggregate_id]
        
    def register_handler(self, event_type: str, handler):
        """Registra un handler para un tipo de evento"""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(handler)

class Event:
    """Evento base para Event Sourcing"""
    
    def __init__(self, aggregate_id: str, event_type: str, data: Dict[str, Any]):
        self.aggregate_id = aggregate_id
        self.event_type = event_type
        self.data = data
        self.timestamp = time.time()
        self.version = 1

class CommandHandler:
    """Maneja comandos para CQRS"""
    
    def __init__(self):
        self.handlers = {}
        
    def register_handler(self, command_type: str, handler):
        """Registra un handler para un tipo de comando"""
        self.handlers[command_type] = handler
        
    async def handle(self, command):
        """Ejecuta un comando"""
        command_type = type(command).__name__
        if command_type in self.handlers:
            return await self.handlers[command_type](command)
        else:
            raise ValueError(f"No handler for command {command_type}")

class QueryHandler:
    """Maneja queries para CQRS"""
    
    def __init__(self):
        self.handlers = {}
        
    def register_handler(self, query_type: str, handler):
        """Registra un handler para un tipo de query"""
        self.handlers[query_type] = handler
        
    async def handle(self, query):
        """Ejecuta una query"""
        query_type = type(query).__name__
        if query_type in self.handlers:
            return await self.handlers[query_type](query)
        else:
            raise ValueError(f"No handler for query {query_type}")
```

### Patrón 4: Sistema Integrado de Microservicios

```python
class UserService(Microservice):
    """Servicio de usuarios con Event Sourcing"""
    
    def __init__(self):
        super().__init__("user-service")
        self.users = {}  # Read model
        self.setup_handlers()
        
    def setup_handlers(self):
        """Configura handlers para comandos y eventos"""
        # Command handlers
        self.command_handler.register_handler("CreateUser", self.handle_create_user)
        self.command_handler.register_handler("UpdateUser", self.handle_update_user)
        
        # Event handlers
        self.event_store.register_handler("UserCreated", self.handle_user_created)
        self.event_store.register_handler("UserUpdated", self.handle_user_updated)
        
    async def handle_create_user(self, command):
        """Maneja comando de crear usuario"""
        event = Event(
            aggregate_id=command.user_id,
            event_type="UserCreated",
            data={
                "user_id": command.user_id,
                "name": command.name,
                "email": command.email
            }
        )
        self.event_store.append_event(event)
        
    async def handle_update_user(self, command):
        """Maneja comando de actualizar usuario"""
        event = Event(
            aggregate_id=command.user_id,
            event_type="UserUpdated",
            data={
                "user_id": command.user_id,
                "name": command.name,
                "email": command.email
            }
        )
        self.event_store.append_event(event)
        
    def handle_user_created(self, event):
        """Maneja evento de usuario creado"""
        self.users[event.aggregate_id] = {
            "id": event.aggregate_id,
            "name": event.data["name"],
            "email": event.data["email"],
            "created_at": event.timestamp
        }
        
    def handle_user_updated(self, event):
        """Maneja evento de usuario actualizado"""
        if event.aggregate_id in self.users:
            self.users[event.aggregate_id].update({
                "name": event.data["name"],
                "email": event.data["email"],
                "updated_at": event.timestamp
            })
            
    async def get_user(self, user_id: str):
        """Query para obtener usuario"""
        return self.users.get(user_id)
        
    async def list_users(self):
        """Query para listar usuarios"""
        return list(self.users.values())

class OrderService(Microservice):
    """Servicio de órdenes con circuit breaker"""
    
    def __init__(self):
        super().__init__("order-service")
        self.orders = {}
        self.user_service_client = None
        
    def set_user_service_client(self, client):
        """Establece el cliente del servicio de usuarios"""
        self.user_service_client = client
        
    async def create_order(self, user_id: str, items: list):
        """Crea una orden validando el usuario"""
        try:
            # Verificar usuario a través del service mesh
            user = await self.user_service_client.call("get_user", user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
                
            order_id = f"order_{int(time.time())}"
            order = {
                "id": order_id,
                "user_id": user_id,
                "items": items,
                "status": "created",
                "created_at": time.time()
            }
            
            self.orders[order_id] = order
            return order
            
        except Exception as e:
            self.sidecar.log(f"Error creating order: {e}")
            raise
```

## Ejercicios Prácticos

### Ejercicio 1: Implementar Service Mesh Completo

```python
# ejercicio_service_mesh.py
"""
Ejercicio: Implementar un service mesh completo con:
- Service discovery automático
- Health checks
- Retry policies
- Distributed tracing
"""

class AdvancedServiceMesh:
    """Service mesh avanzado con todas las funcionalidades"""
    
    def __init__(self):
        self.services = {}
        self.health_checker = HealthChecker()
        self.retry_policy = RetryPolicy()
        self.tracer = DistributedTracer()
        
    def register_service(self, service: Microservice):
        """Registra un servicio con health checks"""
        self.services[service.name] = service
        self.health_checker.start_monitoring(service)
        
    async def call_service_with_retry(self, service_name: str, method: str, *args, **kwargs):
        """Llama a un servicio con política de retry"""
        return await self.retry_policy.execute(
            lambda: self.call_service(service_name, method, *args, **kwargs)
        )

class HealthChecker:
    """Verificador de salud de servicios"""
    
    def __init__(self):
        self.health_status = {}
        
    def start_monitoring(self, service: Microservice):
        """Inicia monitoreo de un servicio"""
        self.health_status[service.name] = "healthy"
        
    async def check_health(self, service_name: str) -> bool:
        """Verifica la salud de un servicio"""
        # Simular health check
        return random.random() > 0.1  # 90% healthy

class RetryPolicy:
    """Política de reintentos"""
    
    def __init__(self, max_retries: int = 3, backoff_factor: float = 2.0):
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        
    async def execute(self, operation):
        """Ejecuta una operación con reintentos"""
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return await operation()
            except Exception as e:
                last_exception = e
                if attempt < self.max_retries:
                    wait_time = (self.backoff_factor ** attempt)
                    await asyncio.sleep(wait_time)
                    
        raise last_exception

class DistributedTracer:
    """Trazador distribuido simple"""
    
    def __init__(self):
        self.traces = []
        
    def start_trace(self, operation: str, service: str):
        """Inicia un trace"""
        trace_id = f"trace_{int(time.time())}_{random.randint(1000, 9999)}"
        trace = {
            "id": trace_id,
            "operation": operation,
            "service": service,
            "start_time": time.time(),
            "spans": []
        }
        self.traces.append(trace)
        return trace_id
        
    def add_span(self, trace_id: str, span_name: str, duration: float):
        """Añade un span a un trace"""
        for trace in self.traces:
            if trace["id"] == trace_id:
                trace["spans"].append({
                    "name": span_name,
                    "duration": duration
                })
                break
```

### Ejercicio 2: Sistema de Event Sourcing Completo

```python
# ejercicio_event_sourcing.py
"""
Ejercicio: Implementar un sistema completo de Event Sourcing con:
- Event versioning
- Event replay
- Snapshot management
- Event migration
"""

class AdvancedEventStore:
    """Event store avanzado con versioning y snapshots"""
    
    def __init__(self):
        self.events = []
        self.snapshots = {}
        self.event_versions = {}
        
    def append_event(self, event: Event):
        """Añade un evento con versioning"""
        # Incrementar versión
        aggregate_id = event.aggregate_id
        if aggregate_id not in self.event_versions:
            self.event_versions[aggregate_id] = 0
        self.event_versions[aggregate_id] += 1
        
        event.version = self.event_versions[aggregate_id]
        self.events.append(event)
        
        # Crear snapshot cada 10 eventos
        if self.event_versions[aggregate_id] % 10 == 0:
            self.create_snapshot(aggregate_id)
            
    def create_snapshot(self, aggregate_id: str):
        """Crea un snapshot del estado actual"""
        # Simular snapshot
        self.snapshots[aggregate_id] = {
            "version": self.event_versions[aggregate_id],
            "timestamp": time.time(),
            "data": f"snapshot_data_{aggregate_id}"
        }
        
    def replay_events(self, aggregate_id: str, from_version: int = 0):
        """Replay eventos desde una versión específica"""
        events = [e for e in self.events 
                 if e.aggregate_id == aggregate_id and e.version > from_version]
        return sorted(events, key=lambda x: x.version)
        
    def get_latest_snapshot(self, aggregate_id: str):
        """Obtiene el snapshot más reciente"""
        return self.snapshots.get(aggregate_id)
        
    def migrate_events(self, aggregate_id: str, migration_func):
        """Migra eventos usando una función de migración"""
        events = [e for e in self.events if e.aggregate_id == aggregate_id]
        for event in events:
            event.data = migration_func(event.data)
```

## Resumen de la Clase

En esta clase hemos explorado:

1. **Service Mesh**: Arquitectura para manejar comunicación entre servicios
2. **Sidecar Pattern**: Contenedores auxiliares para funcionalidades cross-cutting
3. **Circuit Breakers**: Patrón para manejar fallos y degradación
4. **Event Sourcing**: Almacenamiento de eventos para reconstruir estado
5. **CQRS**: Separación de responsabilidades de lectura y escritura

## Navegación

- **Anterior**: [README del Módulo](README.md)
- **Siguiente**: [Clase 2: Sistemas de Eventos y Mensajería](clase_2_sistemas_eventos.md)
- **Inicio**: [README Principal](../../README.md)

## Próximos Pasos

En la siguiente clase exploraremos sistemas de eventos y mensajería distribuida, incluyendo Apache Kafka, RabbitMQ y patrones de procesamiento de eventos en tiempo real.
