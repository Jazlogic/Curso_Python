# Clase 1: Arquitecturas de Alta Escalabilidad

## Objetivos de la Clase
- Implementar Event-Driven Architecture
- Crear sistemas con Domain-Driven Design (DDD)
- Implementar CQRS avanzado
- Crear Event Sourcing robusto
- Diseñar microservicios asíncronos

## 1. Event-Driven Architecture

### Event Bus Implementation
```python
# architecture/event_driven/event_bus.py
from abc import ABC, abstractmethod
from typing import Dict, List, Callable, Any, Type
from dataclasses import dataclass
from datetime import datetime
import asyncio
import json
import uuid
from enum import Enum

class EventType(Enum):
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    ORDER_CREATED = "order_created"
    ORDER_PAID = "order_paid"
    PRODUCT_STOCK_UPDATED = "product_stock_updated"
    PAYMENT_PROCESSED = "payment_processed"

@dataclass
class Event:
    event_id: str
    event_type: EventType
    aggregate_id: str
    data: Dict[str, Any]
    timestamp: datetime
    version: int
    metadata: Dict[str, Any]

class EventHandler(ABC):
    """Manejador abstracto de eventos"""
    
    @abstractmethod
    async def handle(self, event: Event) -> None:
        """Manejar evento"""
        pass

class EventBus:
    """Bus de eventos para comunicación asíncrona"""
    
    def __init__(self):
        self.handlers: Dict[EventType, List[EventHandler]] = {}
        self.event_store: List[Event] = []
        self.subscribers: Dict[EventType, List[Callable]] = {}
    
    def subscribe(self, event_type: EventType, handler: EventHandler):
        """Suscribir manejador a tipo de evento"""
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
    
    def subscribe_function(self, event_type: EventType, callback: Callable[[Event], None]):
        """Suscribir función callback a tipo de evento"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
    
    async def publish(self, event: Event) -> None:
        """Publicar evento"""
        # Almacenar en event store
        self.event_store.append(event)
        
        # Notificar manejadores
        if event.event_type in self.handlers:
            for handler in self.handlers[event.event_type]:
                try:
                    await handler.handle(event)
                except Exception as e:
                    print(f"Error handling event {event.event_id}: {e}")
        
        # Notificar callbacks
        if event.event_type in self.subscribers:
            for callback in self.subscribers[event.event_type]:
                try:
                    callback(event)
                except Exception as e:
                    print(f"Error in callback for event {event.event_id}: {e}")
    
    def get_events_by_aggregate(self, aggregate_id: str) -> List[Event]:
        """Obtener eventos por ID de agregado"""
        return [e for e in self.event_store if e.aggregate_id == aggregate_id]
    
    def get_events_by_type(self, event_type: EventType) -> List[Event]:
        """Obtener eventos por tipo"""
        return [e for e in self.event_store if e.event_type == event_type]

class UserCreatedHandler(EventHandler):
    """Manejador para evento de usuario creado"""
    
    async def handle(self, event: Event) -> None:
        print(f"UserCreatedHandler: Processing user creation for {event.aggregate_id}")
        # Aquí iría la lógica de negocio
        await asyncio.sleep(0.1)  # Simular procesamiento

class OrderCreatedHandler(EventHandler):
    """Manejador para evento de orden creada"""
    
    async def handle(self, event: Event) -> None:
        print(f"OrderCreatedHandler: Processing order creation for {event.aggregate_id}")
        # Aquí iría la lógica de negocio
        await asyncio.sleep(0.1)  # Simular procesamiento

# Ejemplo de uso
event_bus = EventBus()

# Suscribir manejadores
event_bus.subscribe(EventType.USER_CREATED, UserCreatedHandler())
event_bus.subscribe(EventType.ORDER_CREATED, OrderCreatedHandler())

# Suscribir callbacks
def log_event(event: Event):
    print(f"LOG: {event.event_type.value} for {event.aggregate_id}")

event_bus.subscribe_function(EventType.USER_CREATED, log_event)

# Crear y publicar eventos
async def demo_events():
    user_event = Event(
        event_id=str(uuid.uuid4()),
        event_type=EventType.USER_CREATED,
        aggregate_id="user_123",
        data={"email": "user@example.com", "name": "John Doe"},
        timestamp=datetime.utcnow(),
        version=1,
        metadata={"source": "user_service"}
    )
    
    await event_bus.publish(user_event)

# Ejecutar demo
asyncio.run(demo_events())
```

## 2. Domain-Driven Design (DDD)

### Domain Model Implementation
```python
# architecture/ddd/domain_model.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import uuid
from enum import Enum

class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PaymentStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

@dataclass
class Money:
    amount: float
    currency: str = "USD"
    
    def __add__(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)
    
    def __mul__(self, multiplier: float) -> 'Money':
        return Money(self.amount * multiplier, self.currency)

@dataclass
class OrderItem:
    product_id: str
    quantity: int
    unit_price: Money
    discount: Money = field(default_factory=lambda: Money(0.0))
    
    @property
    def subtotal(self) -> Money:
        return self.unit_price * self.quantity - self.discount

@dataclass
class Order:
    """Agregado raíz Order"""
    order_id: str
    customer_id: str
    items: List[OrderItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    def add_item(self, product_id: str, quantity: int, unit_price: Money, discount: Money = None):
        """Agregar item a la orden"""
        if discount is None:
            discount = Money(0.0)
        
        item = OrderItem(product_id, quantity, unit_price, discount)
        self.items.append(item)
        self.updated_at = datetime.utcnow()
    
    def remove_item(self, product_id: str) -> bool:
        """Remover item de la orden"""
        for i, item in enumerate(self.items):
            if item.product_id == product_id:
                self.items.pop(i)
                self.updated_at = datetime.utcnow()
                return True
        return False
    
    def calculate_total(self) -> Money:
        """Calcular total de la orden"""
        total = Money(0.0)
        for item in self.items:
            total = total + item.subtotal
        return total
    
    def confirm(self) -> None:
        """Confirmar orden"""
        if self.status != OrderStatus.PENDING:
            raise ValueError("Order cannot be confirmed in current status")
        
        if not self.items:
            raise ValueError("Cannot confirm empty order")
        
        self.status = OrderStatus.CONFIRMED
        self.updated_at = datetime.utcnow()
    
    def mark_as_paid(self) -> None:
        """Marcar orden como pagada"""
        if self.status != OrderStatus.CONFIRMED:
            raise ValueError("Order must be confirmed before marking as paid")
        
        self.status = OrderStatus.PAID
        self.payment_status = PaymentStatus.COMPLETED
        self.updated_at = datetime.utcnow()
    
    def cancel(self) -> None:
        """Cancelar orden"""
        if self.status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
            raise ValueError("Cannot cancel shipped or delivered order")
        
        self.status = OrderStatus.CANCELLED
        self.updated_at = datetime.utcnow()

class OrderRepository(ABC):
    """Repositorio para agregado Order"""
    
    @abstractmethod
    async def save(self, order: Order) -> Order:
        """Guardar orden"""
        pass
    
    @abstractmethod
    async def find_by_id(self, order_id: str) -> Optional[Order]:
        """Buscar orden por ID"""
        pass
    
    @abstractmethod
    async def find_by_customer(self, customer_id: str) -> List[Order]:
        """Buscar órdenes por cliente"""
        pass
    
    @abstractmethod
    async def find_by_status(self, status: OrderStatus) -> List[Order]:
        """Buscar órdenes por estado"""
        pass

class OrderService:
    """Servicio de dominio para órdenes"""
    
    def __init__(self, order_repository: OrderRepository):
        self.order_repository = order_repository
    
    async def create_order(self, customer_id: str, items: List[Dict[str, Any]]) -> Order:
        """Crear nueva orden"""
        order_id = str(uuid.uuid4())
        order = Order(order_id, customer_id)
        
        for item_data in items:
            unit_price = Money(item_data["unit_price"])
            discount = Money(item_data.get("discount", 0.0))
            order.add_item(
                item_data["product_id"],
                item_data["quantity"],
                unit_price,
                discount
            )
        
        return await self.order_repository.save(order)
    
    async def confirm_order(self, order_id: str) -> Order:
        """Confirmar orden"""
        order = await self.order_repository.find_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        order.confirm()
        return await self.order_repository.save(order)
    
    async def process_payment(self, order_id: str) -> Order:
        """Procesar pago de orden"""
        order = await self.order_repository.find_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        order.mark_as_paid()
        return await self.order_repository.save(order)

# Ejemplo de uso
class InMemoryOrderRepository(OrderRepository):
    """Implementación en memoria del repositorio"""
    
    def __init__(self):
        self.orders: Dict[str, Order] = {}
    
    async def save(self, order: Order) -> Order:
        self.orders[order.order_id] = order
        return order
    
    async def find_by_id(self, order_id: str) -> Optional[Order]:
        return self.orders.get(order_id)
    
    async def find_by_customer(self, customer_id: str) -> List[Order]:
        return [o for o in self.orders.values() if o.customer_id == customer_id]
    
    async def find_by_status(self, status: OrderStatus) -> List[Order]:
        return [o for o in self.orders.values() if o.status == status]

# Demo del servicio
async def demo_order_service():
    repository = InMemoryOrderRepository()
    service = OrderService(repository)
    
    # Crear orden
    items = [
        {"product_id": "prod_1", "quantity": 2, "unit_price": 25.0, "discount": 5.0},
        {"product_id": "prod_2", "quantity": 1, "unit_price": 50.0}
    ]
    
    order = await service.create_order("customer_123", items)
    print(f"Order created: {order.order_id}")
    print(f"Total: ${order.calculate_total().amount}")
    
    # Confirmar orden
    order = await service.confirm_order(order.order_id)
    print(f"Order status: {order.status.value}")
    
    # Procesar pago
    order = await service.process_payment(order.order_id)
    print(f"Payment status: {order.payment_status.value}")

# Ejecutar demo
asyncio.run(demo_order_service())
```

## 3. CQRS Avanzado

### CQRS Implementation
```python
# architecture/cqrs/cqrs_system.py
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Generic, TypeVar
from dataclasses import dataclass
from datetime import datetime
import asyncio
import json

T = TypeVar('T')

class Command(ABC):
    """Comando base"""
    pass

class Query(ABC):
    """Query base"""
    pass

class CommandHandler(ABC, Generic[T]):
    """Manejador de comandos"""
    
    @abstractmethod
    async def handle(self, command: T) -> None:
        """Manejar comando"""
        pass

class QueryHandler(ABC, Generic[T]):
    """Manejador de queries"""
    
    @abstractmethod
    async def handle(self, query: T) -> Any:
        """Manejar query"""
        pass

@dataclass
class CreateUserCommand(Command):
    email: str
    name: str
    password: str

@dataclass
class UpdateUserCommand(Command):
    user_id: str
    name: str
    email: str

@dataclass
class GetUserQuery(Query):
    user_id: str

@dataclass
class GetUsersByRoleQuery(Query):
    role: str

class UserCommandHandler(CommandHandler[CreateUserCommand]):
    """Manejador de comandos de usuario"""
    
    def __init__(self, user_repository, event_bus):
        self.user_repository = user_repository
        self.event_bus = event_bus
    
    async def handle(self, command: CreateUserCommand) -> None:
        """Manejar comando de crear usuario"""
        # Lógica de negocio para crear usuario
        user = await self.user_repository.create_user(
            command.email, command.name, command.password
        )
        
        # Publicar evento
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=EventType.USER_CREATED,
            aggregate_id=user.user_id,
            data={"email": command.email, "name": command.name},
            timestamp=datetime.utcnow(),
            version=1,
            metadata={"source": "user_command_handler"}
        )
        
        await self.event_bus.publish(event)

class UserQueryHandler(QueryHandler[GetUserQuery]):
    """Manejador de queries de usuario"""
    
    def __init__(self, user_read_model):
        self.user_read_model = user_read_model
    
    async def handle(self, query: GetUserQuery) -> Optional[Dict[str, Any]]:
        """Manejar query de obtener usuario"""
        return await self.user_read_model.get_user(query.user_id)

class CommandBus:
    """Bus de comandos"""
    
    def __init__(self):
        self.handlers: Dict[Type[Command], CommandHandler] = {}
    
    def register_handler(self, command_type: Type[Command], handler: CommandHandler):
        """Registrar manejador de comando"""
        self.handlers[command_type] = handler
    
    async def execute(self, command: Command) -> None:
        """Ejecutar comando"""
        command_type = type(command)
        if command_type not in self.handlers:
            raise ValueError(f"No handler registered for command {command_type}")
        
        handler = self.handlers[command_type]
        await handler.handle(command)

class QueryBus:
    """Bus de queries"""
    
    def __init__(self):
        self.handlers: Dict[Type[Query], QueryHandler] = {}
    
    def register_handler(self, query_type: Type[Query], handler: QueryHandler):
        """Registrar manejador de query"""
        self.handlers[query_type] = handler
    
    async def execute(self, query: Query) -> Any:
        """Ejecutar query"""
        query_type = type(query)
        if query_type not in self.handlers:
            raise ValueError(f"No handler registered for query {query_type}")
        
        handler = self.handlers[query_type]
        return await handler.handle(query)

# Ejemplo de uso
async def demo_cqrs():
    # Configurar buses
    command_bus = CommandBus()
    query_bus = QueryBus()
    
    # Registrar manejadores
    command_bus.register_handler(CreateUserCommand, UserCommandHandler(None, None))
    query_bus.register_handler(GetUserQuery, UserQueryHandler(None))
    
    # Ejecutar comando
    create_command = CreateUserCommand("john@example.com", "John Doe", "password123")
    await command_bus.execute(create_command)
    
    # Ejecutar query
    get_query = GetUserQuery("user_123")
    result = await query_bus.execute(get_query)
    print(f"Query result: {result}")

# Ejecutar demo
asyncio.run(demo_cqrs())
```

## 4. Event Sourcing Avanzado

### Event Store Implementation
```python
# architecture/event_sourcing/event_store.py
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json
import uuid
from enum import Enum

class EventStore:
    """Almacén de eventos para Event Sourcing"""
    
    def __init__(self):
        self.events: List[Event] = []
        self.snapshots: Dict[str, Dict[str, Any]] = {}
        self.snapshot_interval = 10  # Crear snapshot cada 10 eventos
    
    async def append_events(self, aggregate_id: str, events: List[Event], expected_version: int) -> None:
        """Agregar eventos al store"""
        # Verificar versión esperada
        current_version = self.get_current_version(aggregate_id)
        if current_version != expected_version:
            raise ValueError(f"Version mismatch. Expected: {expected_version}, Current: {current_version}")
        
        # Agregar eventos
        for event in events:
            event.version = current_version + 1
            self.events.append(event)
            current_version += 1
        
        # Crear snapshot si es necesario
        if current_version % self.snapshot_interval == 0:
            await self.create_snapshot(aggregate_id)
    
    def get_events(self, aggregate_id: str, from_version: int = 0) -> List[Event]:
        """Obtener eventos de un agregado"""
        events = [e for e in self.events if e.aggregate_id == aggregate_id and e.version > from_version]
        return sorted(events, key=lambda x: x.version)
    
    def get_current_version(self, aggregate_id: str) -> int:
        """Obtener versión actual de un agregado"""
        events = [e for e in self.events if e.aggregate_id == aggregate_id]
        return max([e.version for e in events]) if events else 0
    
    async def create_snapshot(self, aggregate_id: str) -> None:
        """Crear snapshot del agregado"""
        # En implementación real, esto reconstruiría el estado del agregado
        self.snapshots[aggregate_id] = {
            "version": self.get_current_version(aggregate_id),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_latest_snapshot(self, aggregate_id: str) -> Optional[Dict[str, Any]]:
        """Obtener snapshot más reciente"""
        return self.snapshots.get(aggregate_id)

class EventSourcedAggregate(ABC):
    """Agregado base con Event Sourcing"""
    
    def __init__(self, aggregate_id: str):
        self.aggregate_id = aggregate_id
        self.version = 0
        self.uncommitted_events: List[Event] = []
    
    def apply_event(self, event: Event) -> None:
        """Aplicar evento al agregado"""
        # En implementación real, esto llamaría a métodos específicos
        self.version = event.version
    
    def add_uncommitted_event(self, event_type: EventType, data: Dict[str, Any]) -> None:
        """Agregar evento no confirmado"""
        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            aggregate_id=self.aggregate_id,
            data=data,
            timestamp=datetime.utcnow(),
            version=self.version + 1,
            metadata={}
        )
        self.uncommitted_events.append(event)
        self.apply_event(event)
    
    def get_uncommitted_events(self) -> List[Event]:
        """Obtener eventos no confirmados"""
        return self.uncommitted_events.copy()
    
    def mark_events_as_committed(self) -> None:
        """Marcar eventos como confirmados"""
        self.uncommitted_events.clear()

# Ejemplo de uso
async def demo_event_sourcing():
    event_store = EventStore()
    
    # Crear agregado
    user = EventSourcedAggregate("user_123")
    
    # Agregar eventos
    user.add_uncommitted_event(EventType.USER_CREATED, {"email": "john@example.com"})
    user.add_uncommitted_event(EventType.USER_UPDATED, {"name": "John Doe"})
    
    # Obtener eventos no confirmados
    uncommitted = user.get_uncommitted_events()
    print(f"Uncommitted events: {len(uncommitted)}")
    
    # Agregar al event store
    await event_store.append_events(user.aggregate_id, uncommitted, 0)
    
    # Marcar como confirmados
    user.mark_events_as_committed()
    
    # Obtener eventos del store
    events = event_store.get_events(user.aggregate_id)
    print(f"Stored events: {len(events)}")

# Ejecutar demo
asyncio.run(demo_event_sourcing())
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Sistema de Event Sourcing Completo
```python
# ejercicio_event_sourcing_system.py
import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Any
import json

class EventSourcingSystem:
    def __init__(self):
        self.event_bus = EventBus()
        self.event_store = EventStore()
        self.command_bus = CommandBus()
        self.query_bus = QueryBus()
        
        # Configurar handlers
        self.setup_handlers()
    
    def setup_handlers(self):
        """Configurar manejadores del sistema"""
        # Command handlers
        self.command_bus.register_handler(CreateUserCommand, UserCommandHandler(None, self.event_bus))
        
        # Event handlers
        self.event_bus.subscribe(EventType.USER_CREATED, UserCreatedHandler())
        self.event_bus.subscribe(EventType.ORDER_CREATED, OrderCreatedHandler())
    
    async def create_user_workflow(self, email: str, name: str, password: str):
        """Flujo completo de creación de usuario"""
        print(f"Creating user: {email}")
        
        # 1. Ejecutar comando
        command = CreateUserCommand(email, name, password)
        await self.command_bus.execute(command)
        
        # 2. Simular procesamiento de eventos
        await asyncio.sleep(0.1)
        
        # 3. Verificar eventos en el store
        user_id = f"user_{uuid.uuid4().hex[:8]}"
        events = self.event_store.get_events(user_id)
        print(f"Events in store: {len(events)}")
        
        return user_id
    
    async def simulate_high_load(self, num_users: int = 100):
        """Simular carga alta del sistema"""
        print(f"Simulating high load with {num_users} users...")
        
        tasks = []
        for i in range(num_users):
            email = f"user{i}@example.com"
            name = f"User {i}"
            password = f"password{i}"
            
            task = self.create_user_workflow(email, name, password)
            tasks.append(task)
        
        # Ejecutar en paralelo
        start_time = datetime.utcnow()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = datetime.utcnow()
        
        successful = sum(1 for r in results if not isinstance(r, Exception))
        duration = (end_time - start_time).total_seconds()
        
        print(f"High load test completed:")
        print(f"  Successful: {successful}/{num_users}")
        print(f"  Duration: {duration:.2f}s")
        print(f"  Rate: {successful/duration:.2f} users/second")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("EVENT SOURCING SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Flujo básico
        print("\n1. Basic User Creation Workflow:")
        user_id = await self.create_user_workflow("john@example.com", "John Doe", "password123")
        print(f"User created with ID: {user_id}")
        
        # 2. Simulación de carga alta
        print("\n2. High Load Simulation:")
        await self.simulate_high_load(50)
        
        # 3. Estadísticas del sistema
        print("\n3. System Statistics:")
        total_events = len(self.event_store.events)
        total_snapshots = len(self.event_store.snapshots)
        print(f"  Total events: {total_events}")
        print(f"  Total snapshots: {total_snapshots}")
        print(f"  Event types: {len(set(e.event_type for e in self.event_store.events))}")
        
        print("\nEvent sourcing demonstration completed!")

async def main():
    system = EventSourcingSystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Arquitecturas de Alta Escalabilidad:

### Conceptos Clave:
1. **Event-Driven Architecture**: Comunicación asíncrona entre servicios
2. **Domain-Driven Design**: Modelado de dominio rico y agregados
3. **CQRS**: Separación de comandos y queries
4. **Event Sourcing**: Almacenamiento de eventos para reconstruir estado
5. **Microservicios Asíncronos**: Comunicación no bloqueante

### Habilidades Desarrolladas:
- Implementar sistemas event-driven
- Diseñar modelos de dominio ricos
- Separar comandos y queries
- Implementar event sourcing
- Crear arquitecturas escalables

### Próximos Pasos:
En la siguiente clase exploraremos Optimización de Rendimiento Avanzada.

---

**Navegación:**
- [← Módulo 7: Senior 1](../senior_1/README.md)
- [Clase 2: Optimización de Rendimiento →](clase_2_optimizacion_rendimiento.md)
