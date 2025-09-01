# Clase 8: Patrones Avanzados

## Descripción
Patrones de diseño avanzados para arquitecturas empresariales de alta escala, incluyendo patrones de resiliencia, escalabilidad y mantenibilidad.

## Contenido

### 1. Patrones de Resiliencia
- **Circuit Breaker**: Protección contra fallos en cascada
- **Retry Pattern**: Reintentos inteligentes con backoff exponencial
- **Bulkhead Pattern**: Aislamiento de fallos por componentes
- **Timeout Pattern**: Gestión de timeouts y cancelaciones

### 2. Patrones de Escalabilidad
- **CQRS**: Command Query Responsibility Segregation
- **Event Sourcing**: Almacenamiento basado en eventos
- **Saga Pattern**: Transacciones distribuidas
- **Outbox Pattern**: Consistencia eventual en microservicios

### 3. Patrones de Mantenibilidad
- **Repository Pattern**: Abstracción de acceso a datos
- **Unit of Work**: Gestión de transacciones
- **Specification Pattern**: Consultas complejas y reutilizables
- **Factory Pattern**: Creación de objetos complejos

### 4. Patrones de Performance
- **Lazy Loading**: Carga diferida de recursos
- **Object Pool**: Reutilización de objetos costosos
- **Flyweight Pattern**: Compartir estado entre objetos
- **Proxy Pattern**: Control de acceso y caching

## Implementación en Python

### Patrones de Resiliencia

```python
import asyncio
import time
import random
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
from functools import wraps
import logging

class CircuitState(Enum):
    CLOSED = "closed"      # Funcionando normalmente
    OPEN = "open"          # Fallando, no permitir requests
    HALF_OPEN = "half_open"  # Probando si se recuperó

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60, expected_exception: type = Exception):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
        
    def __call__(self, func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            if self.state == CircuitState.OPEN:
                if time.time() - self.last_failure_time > self.recovery_timeout:
                    self.state = CircuitState.HALF_OPEN
                else:
                    raise Exception("Circuit breaker is OPEN")
            
            try:
                if asyncio.iscoroutinefunction(func):
                    result = await func(*args, **kwargs)
                else:
                    result = func(*args, **kwargs)
                
                self.on_success()
                return result
                
            except self.expected_exception as e:
                self.on_failure()
                raise e
        
        return wrapper
    
    def on_success(self):
        """Maneja éxito del request"""
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def on_failure(self):
        """Maneja fallo del request"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN

class RetryPattern:
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 60.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
    
    def __call__(self, func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(self.max_retries + 1):
                try:
                    if asyncio.iscoroutinefunction(func):
                        return await func(*args, **kwargs)
                    else:
                        return func(*args, **kwargs)
                        
                except Exception as e:
                    last_exception = e
                    
                    if attempt == self.max_retries:
                        raise last_exception
                    
                    # Backoff exponencial
                    delay = min(self.base_delay * (2 ** attempt), self.max_delay)
                    await asyncio.sleep(delay)
            
            raise last_exception
        
        return wrapper

class BulkheadPattern:
    def __init__(self, max_concurrent: int = 10, max_queue_size: int = 100):
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.queue = asyncio.Queue(maxsize=max_queue_size)
    
    def __call__(self, func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                async with self.semaphore:
                    if asyncio.iscoroutinefunction(func):
                        return await func(*args, **kwargs)
                    else:
                        return func(*args, **kwargs)
            except asyncio.QueueFull:
                raise Exception("Bulkhead queue is full")
        
        return wrapper

class TimeoutPattern:
    def __init__(self, timeout_seconds: float = 30.0):
        self.timeout_seconds = timeout_seconds
    
    def __call__(self, func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                if asyncio.iscoroutinefunction(func):
                    return await asyncio.wait_for(func(*args, **kwargs), timeout=self.timeout_seconds)
                else:
                    # Para funciones síncronas, ejecutar en thread pool
                    loop = asyncio.get_event_loop()
                    return await asyncio.wait_for(
                        loop.run_in_executor(None, func, *args, **kwargs),
                        timeout=self.timeout_seconds
                    )
            except asyncio.TimeoutError:
                raise Exception(f"Operation timed out after {self.timeout_seconds} seconds")
        
        return wrapper

# Patrones de Escalabilidad
class EventStore:
    def __init__(self):
        self.events: List[Dict] = []
        self.event_handlers: Dict[str, List[Callable]] = {}
    
    def add_event(self, event_type: str, data: Dict):
        """Agrega evento al store"""
        event = {
            "id": len(self.events) + 1,
            "type": event_type,
            "data": data,
            "timestamp": time.time()
        }
        self.events.append(event)
        
        # Notificar handlers
        if event_type in self.event_handlers:
            for handler in self.event_handlers[event_type]:
                asyncio.create_task(handler(event))
    
    def subscribe(self, event_type: str, handler: Callable):
        """Suscribe handler a tipo de evento"""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(handler)
    
    def get_events(self, event_type: str = None) -> List[Dict]:
        """Obtiene eventos filtrados por tipo"""
        if event_type:
            return [e for e in self.events if e["type"] == event_type]
        return self.events

class CommandHandler:
    def __init__(self):
        self.handlers: Dict[str, Callable] = {}
    
    def register(self, command_type: str, handler: Callable):
        """Registra handler para comando"""
        self.handlers[command_type] = handler
    
    async def handle(self, command: Dict):
        """Ejecuta comando"""
        command_type = command.get("type")
        if command_type not in self.handlers:
            raise ValueError(f"No handler registered for command: {command_type}")
        
        handler = self.handlers[command_type]
        if asyncio.iscoroutinefunction(handler):
            return await handler(command)
        else:
            return handler(command)

class QueryHandler:
    def __init__(self):
        self.handlers: Dict[str, Callable] = {}
    
    def register(self, query_type: str, handler: Callable):
        """Registra handler para query"""
        self.handlers[query_type] = handler
    
    async def handle(self, query: Dict):
        """Ejecuta query"""
        query_type = query.get("type")
        if query_type not in self.handlers:
            raise ValueError(f"No handler registered for query: {query_type}")
        
        handler = self.handlers[query_type]
        if asyncio.iscoroutinefunction(handler):
            return await handler(query)
        else:
            return handler(query)

# Patrones de Mantenibilidad
class Repository:
    def __init__(self, entity_type: str):
        self.entity_type = entity_type
        self.entities: Dict[int, Any] = {}
        self.next_id = 1
    
    async def add(self, entity: Any) -> int:
        """Agrega entidad"""
        entity_id = self.next_id
        self.entities[entity_id] = entity
        self.next_id += 1
        return entity_id
    
    async def get(self, entity_id: int) -> Optional[Any]:
        """Obtiene entidad por ID"""
        return self.entities.get(entity_id)
    
    async def update(self, entity_id: int, entity: Any) -> bool:
        """Actualiza entidad"""
        if entity_id in self.entities:
            self.entities[entity_id] = entity
            return True
        return False
    
    async def delete(self, entity_id: int) -> bool:
        """Elimina entidad"""
        if entity_id in self.entities:
            del self.entities[entity_id]
            return True
        return False
    
    async def list(self) -> List[Any]:
        """Lista todas las entidades"""
        return list(self.entities.values())

class UnitOfWork:
    def __init__(self):
        self.repositories: Dict[str, Repository] = {}
        self.changes: List[Dict] = []
    
    def get_repository(self, entity_type: str) -> Repository:
        """Obtiene repositorio para tipo de entidad"""
        if entity_type not in self.repositories:
            self.repositories[entity_type] = Repository(entity_type)
        return self.repositories[entity_type]
    
    def track_change(self, operation: str, entity_type: str, entity_id: int, data: Any = None):
        """Rastrea cambio para commit/rollback"""
        change = {
            "operation": operation,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "data": data,
            "timestamp": time.time()
        }
        self.changes.append(change)
    
    async def commit(self):
        """Confirma todos los cambios"""
        # Aquí se implementaría la lógica real de commit
        print(f"Committing {len(self.changes)} changes")
        self.changes.clear()
    
    async def rollback(self):
        """Revierte todos los cambios"""
        # Aquí se implementaría la lógica real de rollback
        print(f"Rolling back {len(self.changes)} changes")
        self.changes.clear()

# Ejercicio 1: Sistema con Circuit Breaker
async def ejercicio_circuit_breaker():
    """Implementa sistema con circuit breaker"""
    
    # Simular servicio que falla
    @CircuitBreaker(failure_threshold=3, recovery_timeout=10)
    async def unreliable_service():
        if random.random() < 0.7:  # 70% de fallos
            raise Exception("Service temporarily unavailable")
        return "Service response"
    
    # Probar circuit breaker
    for i in range(10):
        try:
            result = await unreliable_service()
            print(f"Request {i+1}: Success - {result}")
        except Exception as e:
            print(f"Request {i+1}: Failed - {e}")
        
        await asyncio.sleep(0.1)
    
    return "Circuit breaker test completed"

# Ejercicio 2: Sistema Event-Driven con CQRS
async def ejercicio_event_driven_cqrs():
    """Implementa sistema event-driven con CQRS"""
    
    # Configurar event store
    event_store = EventStore()
    command_handler = CommandHandler()
    query_handler = QueryHandler()
    
    # Handler para comando de crear usuario
    async def create_user_handler(command: Dict):
        user_data = command["data"]
        user_id = len(event_store.get_events("user_created")) + 1
        
        # Publicar evento
        event_store.add_event("user_created", {
            "user_id": user_id,
            "name": user_data["name"],
            "email": user_data["email"]
        })
        
        return {"user_id": user_id, "status": "created"}
    
    # Handler para query de usuarios
    async def get_users_handler(query: Dict):
        events = event_store.get_events("user_created")
        users = []
        
        for event in events:
            users.append({
                "id": event["data"]["user_id"],
                "name": event["data"]["name"],
                "email": event["data"]["email"]
            })
        
        return users
    
    # Registrar handlers
    command_handler.register("create_user", create_user_handler)
    query_handler.register("get_users", get_users_handler)
    
    # Suscribir a eventos
    async def user_created_handler(event: Dict):
        print(f"User created: {event['data']}")
    
    event_store.subscribe("user_created", user_created_handler)
    
    # Ejecutar comandos y queries
    await command_handler.handle({
        "type": "create_user",
        "data": {"name": "John Doe", "email": "john@example.com"}
    })
    
    await command_handler.handle({
        "type": "create_user",
        "data": {"name": "Jane Smith", "email": "jane@example.com"}
    })
    
    users = await query_handler.handle({"type": "get_users"})
    print(f"Users: {users}")
    
    return event_store, command_handler, query_handler

# Ejercicio 3: Sistema con Repository y Unit of Work
async def ejercicio_repository_uow():
    """Implementa sistema con Repository y Unit of Work"""
    
    # Configurar Unit of Work
    uow = UnitOfWork()
    user_repo = uow.get_repository("user")
    
    # Crear usuarios
    user1_id = await user_repo.add({"name": "Alice", "email": "alice@example.com"})
    user2_id = await user_repo.add({"name": "Bob", "email": "bob@example.com"})
    
    # Rastrear cambios
    uow.track_change("add", "user", user1_id, {"name": "Alice", "email": "alice@example.com"})
    uow.track_change("add", "user", user2_id, {"name": "Bob", "email": "bob@example.com"})
    
    # Obtener usuarios
    users = await user_repo.list()
    print(f"Users in repository: {users}")
    
    # Commit cambios
    await uow.commit()
    
    # Simular rollback
    await user_repo.add({"name": "Charlie", "email": "charlie@example.com"})
    uow.track_change("add", "user", 3, {"name": "Charlie", "email": "charlie@example.com"})
    
    print("Before rollback:")
    users = await user_repo.list()
    print(f"Users: {users}")
    
    await uow.rollback()
    
    print("After rollback:")
    users = await user_repo.list()
    print(f"Users: {users}")
    
    return uow

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Circuit Breaker ===")
    asyncio.run(ejercicio_circuit_breaker())
    
    print("\n=== Ejercicio 2: Event-Driven CQRS ===")
    asyncio.run(ejercicio_event_driven_cqrs())
    
    print("\n=== Ejercicio 3: Repository + Unit of Work ===")
    asyncio.run(ejercicio_repository_uow())
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema con Circuit Breaker
Implementa un sistema resiliente usando el patrón Circuit Breaker para manejar fallos de servicios.

### Ejercicio 2: Sistema Event-Driven con CQRS
Crea un sistema basado en eventos usando Command Query Responsibility Segregation.

### Ejercicio 3: Sistema con Repository y Unit of Work
Implementa patrones de mantenibilidad para gestión de datos y transacciones.

## Navegación
- [README.md](README.md) - Módulo 9: Senior 3
- [Clase 7: Testing Avanzado](clase_7_testing_avanzado.md)
- [Clase 9: Optimización de Performance](clase_9_optimizacion_performance.md)
- [Volver al Módulo 8](../senior_2/README.md)
- [Ir al Módulo 10](../senior_4/README.md)
- [Volver al Inicio](../../README.md)
