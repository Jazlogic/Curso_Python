# Clase 8: Arquitectura de Software

## Objetivos de la Clase
- Diseñar arquitecturas escalables
- Implementar patrones arquitectónicos
- Usar Domain-Driven Design
- Implementar Clean Architecture
- Crear sistemas modulares

## 1. Patrones Arquitectónicos

### Clean Architecture
```python
# architecture/clean_architecture/main.py
from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime

# Entities (Domain Layer)
@dataclass
class User:
    id: int
    username: str
    email: str
    created_at: datetime

@dataclass
class Product:
    id: int
    name: str
    price: float
    description: str
    stock: int

# Use Cases (Application Layer)
class UserUseCase(ABC):
    @abstractmethod
    def create_user(self, username: str, email: str) -> User:
        pass
    
    @abstractmethod
    def get_user(self, user_id: int) -> Optional[User]:
        pass
    
    @abstractmethod
    def update_user(self, user_id: int, **kwargs) -> Optional[User]:
        pass

class ProductUseCase(ABC):
    @abstractmethod
    def create_product(self, name: str, price: float, description: str, stock: int) -> Product:
        pass
    
    @abstractmethod
    def get_products(self) -> List[Product]:
        pass
    
    @abstractmethod
    def update_stock(self, product_id: int, quantity: int) -> bool:
        pass

# Repository Interfaces (Data Layer)
class UserRepository(ABC):
    @abstractmethod
    def save(self, user: User) -> User:
        pass
    
    @abstractmethod
    def find_by_id(self, user_id: int) -> Optional[User]:
        pass
    
    @abstractmethod
    def update(self, user: User) -> User:
        pass

class ProductRepository(ABC):
    @abstractmethod
    def save(self, product: Product) -> Product:
        pass
    
    @abstractmethod
    def find_all(self) -> List[Product]:
        pass
    
    @abstractmethod
    def find_by_id(self, product_id: int) -> Optional[Product]:
        pass

# Implementaciones concretas
class UserUseCaseImpl(UserUseCase):
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
    
    def create_user(self, username: str, email: str) -> User:
        user = User(
            id=0,  # Será asignado por el repositorio
            username=username,
            email=email,
            created_at=datetime.utcnow()
        )
        return self.user_repository.save(user)
    
    def get_user(self, user_id: int) -> Optional[User]:
        return self.user_repository.find_by_id(user_id)
    
    def update_user(self, user_id: int, **kwargs) -> Optional[User]:
        user = self.user_repository.find_by_id(user_id)
        if not user:
            return None
        
        # Actualizar campos
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        return self.user_repository.update(user)

class ProductUseCaseImpl(ProductUseCase):
    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository
    
    def create_product(self, name: str, price: float, description: str, stock: int) -> Product:
        product = Product(
            id=0,
            name=name,
            price=price,
            description=description,
            stock=stock
        )
        return self.product_repository.save(product)
    
    def get_products(self) -> List[Product]:
        return self.product_repository.find_all()
    
    def update_stock(self, product_id: int, quantity: int) -> bool:
        product = self.product_repository.find_by_id(product_id)
        if not product:
            return False
        
        product.stock += quantity
        self.product_repository.update(product)
        return True
```

### Repository Pattern
```python
# architecture/repository_pattern/repositories.py
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime

Base = declarative_base()

# SQLAlchemy Models
class UserModel(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class ProductModel(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    description = Column(String(500))
    stock = Column(Integer, default=0)

# Repository Implementations
class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, session: Session):
        self.session = session
    
    def save(self, user: User) -> User:
        user_model = UserModel(
            username=user.username,
            email=user.email,
            created_at=user.created_at
        )
        self.session.add(user_model)
        self.session.commit()
        
        return User(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email,
            created_at=user_model.created_at
        )
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        user_model = self.session.query(UserModel).filter_by(id=user_id).first()
        if not user_model:
            return None
        
        return User(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email,
            created_at=user_model.created_at
        )
    
    def update(self, user: User) -> User:
        user_model = self.session.query(UserModel).filter_by(id=user.id).first()
        if not user_model:
            raise ValueError(f"User with id {user.id} not found")
        
        user_model.username = user.username
        user_model.email = user.email
        
        self.session.commit()
        return user

class SQLAlchemyProductRepository(ProductRepository):
    def __init__(self, session: Session):
        self.session = session
    
    def save(self, product: Product) -> Product:
        product_model = ProductModel(
            name=product.name,
            price=product.price,
            description=product.description,
            stock=product.stock
        )
        self.session.add(product_model)
        self.session.commit()
        
        return Product(
            id=product_model.id,
            name=product_model.name,
            price=product_model.price,
            description=product_model.description,
            stock=product_model.stock
        )
    
    def find_all(self) -> List[Product]:
        product_models = self.session.query(ProductModel).all()
        return [
            Product(
                id=pm.id,
                name=pm.name,
                price=pm.price,
                description=pm.description,
                stock=pm.stock
            )
            for pm in product_models
        ]
    
    def find_by_id(self, product_id: int) -> Optional[Product]:
        product_model = self.session.query(ProductModel).filter_by(id=product_id).first()
        if not product_model:
            return None
        
        return Product(
            id=product_model.id,
            name=product_model.name,
            price=product_model.price,
            description=product_model.description,
            stock=product_model.stock
        )
```

## 2. Domain-Driven Design (DDD)

### Domain Models
```python
# architecture/ddd/domain_models.py
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid

class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PaymentStatus(Enum):
    PENDING = "pending"
    PAID = "paid"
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
    
    def __mul__(self, quantity: int) -> 'Money':
        return Money(self.amount * quantity, self.currency)

@dataclass
class OrderItem:
    product_id: int
    product_name: str
    unit_price: Money
    quantity: int
    
    @property
    def total_price(self) -> Money:
        return self.unit_price * self.quantity

@dataclass
class Order:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_id: int = None
    items: List[OrderItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    @property
    def total_amount(self) -> Money:
        if not self.items:
            return Money(0)
        return sum(item.total_price for item in self.items)
    
    def add_item(self, item: OrderItem):
        """Agregar item al pedido"""
        self.items.append(item)
        self.updated_at = datetime.utcnow()
    
    def remove_item(self, product_id: int):
        """Remover item del pedido"""
        self.items = [item for item in self.items if item.product_id != product_id]
        self.updated_at = datetime.utcnow()
    
    def confirm(self):
        """Confirmar pedido"""
        if self.status != OrderStatus.PENDING:
            raise ValueError("Order can only be confirmed when pending")
        
        if not self.items:
            raise ValueError("Cannot confirm empty order")
        
        self.status = OrderStatus.CONFIRMED
        self.updated_at = datetime.utcnow()
    
    def cancel(self):
        """Cancelar pedido"""
        if self.status in [OrderStatus.DELIVERED, OrderStatus.SHIPPED]:
            raise ValueError("Cannot cancel shipped or delivered order")
        
        self.status = OrderStatus.CANCELLED
        self.updated_at = datetime.utcnow()
    
    def mark_as_paid(self):
        """Marcar como pagado"""
        self.payment_status = PaymentStatus.PAID
        self.updated_at = datetime.utcnow()

# Domain Services
class OrderService:
    def __init__(self, order_repository, product_repository, user_repository):
        self.order_repository = order_repository
        self.product_repository = product_repository
        self.user_repository = user_repository
    
    def create_order(self, user_id: int, items_data: List[dict]) -> Order:
        """Crear nuevo pedido"""
        # Verificar que el usuario existe
        user = self.user_repository.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        # Crear items del pedido
        order_items = []
        for item_data in items_data:
            product = self.product_repository.find_by_id(item_data['product_id'])
            if not product:
                raise ValueError(f"Product {item_data['product_id']} not found")
            
            if product.stock < item_data['quantity']:
                raise ValueError(f"Insufficient stock for product {product.name}")
            
            order_item = OrderItem(
                product_id=product.id,
                product_name=product.name,
                unit_price=Money(product.price),
                quantity=item_data['quantity']
            )
            order_items.append(order_item)
        
        # Crear pedido
        order = Order(user_id=user_id, items=order_items)
        
        # Guardar pedido
        return self.order_repository.save(order)
    
    def process_order(self, order_id: str) -> Order:
        """Procesar pedido"""
        order = self.order_repository.find_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        # Verificar stock
        for item in order.items:
            product = self.product_repository.find_by_id(item.product_id)
            if product.stock < item.quantity:
                raise ValueError(f"Insufficient stock for product {product.name}")
            
            # Actualizar stock
            product.stock -= item.quantity
            self.product_repository.update(product)
        
        # Confirmar pedido
        order.confirm()
        return self.order_repository.update(order)
```

## 3. Event-Driven Architecture

### Event System
```python
# architecture/event_driven/events.py
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Callable
from dataclasses import dataclass
from datetime import datetime
import json

@dataclass
class Event:
    id: str
    type: str
    data: Dict[str, Any]
    timestamp: datetime
    source: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'type': self.type,
            'data': self.data,
            'timestamp': self.timestamp.isoformat(),
            'source': self.source
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict())

class EventHandler(ABC):
    @abstractmethod
    def handle(self, event: Event):
        pass

class EventBus:
    def __init__(self):
        self.handlers: Dict[str, List[EventHandler]] = {}
    
    def subscribe(self, event_type: str, handler: EventHandler):
        """Suscribir handler a un tipo de evento"""
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
    
    def publish(self, event: Event):
        """Publicar evento"""
        if event.type in self.handlers:
            for handler in self.handlers[event.type]:
                handler.handle(event)
    
    def unsubscribe(self, event_type: str, handler: EventHandler):
        """Desuscribir handler"""
        if event_type in self.handlers:
            self.handlers[event_type].remove(handler)

# Event Handlers
class OrderCreatedHandler(EventHandler):
    def __init__(self, notification_service, inventory_service):
        self.notification_service = notification_service
        self.inventory_service = inventory_service
    
    def handle(self, event: Event):
        """Manejar evento de pedido creado"""
        order_data = event.data
        
        # Enviar notificación al usuario
        self.notification_service.send_email(
            to=order_data['user_email'],
            subject="Order Confirmation",
            body=f"Your order {order_data['order_id']} has been created"
        )
        
        # Actualizar inventario
        for item in order_data['items']:
            self.inventory_service.reserve_stock(
                product_id=item['product_id'],
                quantity=item['quantity']
            )

class OrderConfirmedHandler(EventHandler):
    def __init__(self, payment_service, shipping_service):
        self.payment_service = payment_service
        self.shipping_service = shipping_service
    
    def handle(self, event: Event):
        """Manejar evento de pedido confirmado"""
        order_data = event.data
        
        # Procesar pago
        payment_result = self.payment_service.process_payment(
            order_id=order_data['order_id'],
            amount=order_data['total_amount']
        )
        
        if payment_result['success']:
            # Crear envío
            self.shipping_service.create_shipment(
                order_id=order_data['order_id'],
                address=order_data['shipping_address']
            )

# Event Publishing
class OrderServiceWithEvents:
    def __init__(self, order_repository, event_bus: EventBus):
        self.order_repository = order_repository
        self.event_bus = event_bus
    
    def create_order(self, user_id: int, items_data: List[dict]) -> Order:
        """Crear pedido y publicar evento"""
        # Crear pedido
        order = Order(user_id=user_id)
        
        for item_data in items_data:
            order_item = OrderItem(
                product_id=item_data['product_id'],
                product_name=item_data['product_name'],
                unit_price=Money(item_data['unit_price']),
                quantity=item_data['quantity']
            )
            order.add_item(order_item)
        
        # Guardar pedido
        saved_order = self.order_repository.save(order)
        
        # Publicar evento
        event = Event(
            id=str(uuid.uuid4()),
            type="OrderCreated",
            data={
                'order_id': saved_order.id,
                'user_id': saved_order.user_id,
                'items': [item.__dict__ for item in saved_order.items],
                'total_amount': saved_order.total_amount.amount
            },
            timestamp=datetime.utcnow(),
            source="OrderService"
        )
        
        self.event_bus.publish(event)
        return saved_order
```

## 4. Microservices Architecture

### Service Communication
```python
# architecture/microservices/service_client.py
import requests
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class ServiceConfig:
    name: str
    base_url: str
    timeout: int = 30
    retries: int = 3

class ServiceClient:
    def __init__(self, config: ServiceConfig):
        self.config = config
        self.session = requests.Session()
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """GET request al servicio"""
        url = f"{self.config.base_url}{endpoint}"
        
        for attempt in range(self.config.retries):
            try:
                response = self.session.get(
                    url, 
                    params=params, 
                    timeout=self.config.timeout
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt == self.config.retries - 1:
                    raise e
                continue
    
    def post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """POST request al servicio"""
        url = f"{self.config.base_url}{endpoint}"
        
        for attempt in range(self.config.retries):
            try:
                response = self.session.post(
                    url,
                    json=data,
                    timeout=self.config.timeout
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt == self.config.retries - 1:
                    raise e
                continue

class UserServiceClient(ServiceClient):
    def __init__(self, base_url: str):
        config = ServiceConfig("UserService", base_url)
        super().__init__(config)
    
    def get_user(self, user_id: int) -> Dict[str, Any]:
        return self.get(f"/users/{user_id}")
    
    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.post("/users", user_data)
    
    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.config.base_url}/users/{user_id}"
        response = self.session.put(url, json=user_data, timeout=self.config.timeout)
        response.raise_for_status()
        return response.json()

class ProductServiceClient(ServiceClient):
    def __init__(self, base_url: str):
        config = ServiceConfig("ProductService", base_url)
        super().__init__(config)
    
    def get_product(self, product_id: int) -> Dict[str, Any]:
        return self.get(f"/products/{product_id}")
    
    def get_products(self, filters: Optional[Dict] = None) -> Dict[str, Any]:
        return self.get("/products", params=filters)
    
    def update_stock(self, product_id: int, quantity: int) -> Dict[str, Any]:
        return self.post(f"/products/{product_id}/stock", {
            'quantity': quantity
        })

# Service Orchestration
class OrderOrchestrator:
    def __init__(self, user_service: UserServiceClient, product_service: ProductServiceClient):
        self.user_service = user_service
        self.product_service = product_service
    
    def create_order(self, user_id: int, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Crear pedido orquestando múltiples servicios"""
        try:
            # Verificar usuario
            user = self.user_service.get_user(user_id)
            
            # Verificar productos y stock
            validated_items = []
            total_amount = 0
            
            for item in items:
                product = self.product_service.get_product(item['product_id'])
                
                if product['stock'] < item['quantity']:
                    raise ValueError(f"Insufficient stock for product {product['name']}")
                
                item_total = product['price'] * item['quantity']
                total_amount += item_total
                
                validated_items.append({
                    'product_id': item['product_id'],
                    'product_name': product['name'],
                    'quantity': item['quantity'],
                    'unit_price': product['price'],
                    'total': item_total
                })
            
            # Crear pedido
            order_data = {
                'user_id': user_id,
                'items': validated_items,
                'total_amount': total_amount,
                'status': 'pending'
            }
            
            # Aquí se guardaría en la base de datos del servicio de órdenes
            
            # Actualizar stock
            for item in validated_items:
                self.product_service.update_stock(
                    item['product_id'], 
                    -item['quantity']
                )
            
            return {
                'order_id': 'generated_id',
                'user': user,
                'items': validated_items,
                'total_amount': total_amount,
                'status': 'created'
            }
            
        except Exception as e:
            # Rollback si es necesario
            raise e
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Implementación Clean Architecture
```python
# ejercicio_clean_architecture.py
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

# Entities
@dataclass
class Task:
    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime

# Use Cases
class TaskUseCase(ABC):
    @abstractmethod
    def create_task(self, title: str, description: str) -> Task:
        pass
    
    @abstractmethod
    def get_tasks(self) -> List[Task]:
        pass
    
    @abstractmethod
    def complete_task(self, task_id: int) -> bool:
        pass

class TaskUseCaseImpl(TaskUseCase):
    def __init__(self, task_repository):
        self.task_repository = task_repository
    
    def create_task(self, title: str, description: str) -> Task:
        task = Task(
            id=0,
            title=title,
            description=description,
            completed=False,
            created_at=datetime.utcnow()
        )
        return self.task_repository.save(task)
    
    def get_tasks(self) -> List[Task]:
        return self.task_repository.find_all()
    
    def complete_task(self, task_id: int) -> bool:
        task = self.task_repository.find_by_id(task_id)
        if not task:
            return False
        
        task.completed = True
        self.task_repository.update(task)
        return True

# Repository
class TaskRepository(ABC):
    @abstractmethod
    def save(self, task: Task) -> Task:
        pass
    
    @abstractmethod
    def find_all(self) -> List[Task]:
        pass
    
    @abstractmethod
    def find_by_id(self, task_id: int) -> Optional[Task]:
        pass
    
    @abstractmethod
    def update(self, task: Task) -> Task:
        pass

# In-Memory Implementation
class InMemoryTaskRepository(TaskRepository):
    def __init__(self):
        self.tasks = []
        self.next_id = 1
    
    def save(self, task: Task) -> Task:
        task.id = self.next_id
        self.next_id += 1
        self.tasks.append(task)
        return task
    
    def find_all(self) -> List[Task]:
        return self.tasks.copy()
    
    def find_by_id(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def update(self, task: Task) -> Task:
        for i, existing_task in enumerate(self.tasks):
            if existing_task.id == task.id:
                self.tasks[i] = task
                return task
        raise ValueError(f"Task with id {task.id} not found")

# Usage
if __name__ == '__main__':
    # Dependency injection
    task_repository = InMemoryTaskRepository()
    task_use_case = TaskUseCaseImpl(task_repository)
    
    # Create tasks
    task1 = task_use_case.create_task("Learn Python", "Study Python programming")
    task2 = task_use_case.create_task("Build API", "Create REST API with Flask")
    
    # Get all tasks
    tasks = task_use_case.get_tasks()
    print(f"Total tasks: {len(tasks)}")
    
    # Complete a task
    success = task_use_case.complete_task(task1.id)
    print(f"Task completed: {success}")
    
    # Get updated tasks
    updated_tasks = task_use_case.get_tasks()
    for task in updated_tasks:
        print(f"Task: {task.title}, Completed: {task.completed}")
```

### Ejercicio 2: Event-Driven System
```python
# ejercicio_event_driven.py
import uuid
from datetime import datetime
from typing import Dict, Any, List
from dataclasses import dataclass

@dataclass
class Event:
    id: str
    type: str
    data: Dict[str, Any]
    timestamp: datetime
    source: str

class EventHandler:
    def __init__(self, name: str):
        self.name = name
    
    def handle(self, event: Event):
        print(f"[{self.name}] Handling {event.type}: {event.data}")

class EventBus:
    def __init__(self):
        self.handlers = {}
    
    def subscribe(self, event_type: str, handler: EventHandler):
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
    
    def publish(self, event: Event):
        if event.type in self.handlers:
            for handler in self.handlers[event.type]:
                handler.handle(event)

class UserService:
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.users = {}
    
    def create_user(self, username: str, email: str) -> Dict[str, Any]:
        user_id = str(uuid.uuid4())
        user = {
            'id': user_id,
            'username': username,
            'email': email,
            'created_at': datetime.utcnow()
        }
        
        self.users[user_id] = user
        
        # Publish event
        event = Event(
            id=str(uuid.uuid4()),
            type="UserCreated",
            data=user,
            timestamp=datetime.utcnow(),
            source="UserService"
        )
        
        self.event_bus.publish(event)
        return user
    
    def delete_user(self, user_id: str) -> bool:
        if user_id in self.users:
            user = self.users.pop(user_id)
            
            # Publish event
            event = Event(
                id=str(uuid.uuid4()),
                type="UserDeleted",
                data={'user_id': user_id},
                timestamp=datetime.utcnow(),
                source="UserService"
            )
            
            self.event_bus.publish(event)
            return True
        return False

# Usage
if __name__ == '__main__':
    # Create event bus
    event_bus = EventBus()
    
    # Create handlers
    email_handler = EventHandler("EmailService")
    audit_handler = EventHandler("AuditService")
    notification_handler = EventHandler("NotificationService")
    
    # Subscribe handlers
    event_bus.subscribe("UserCreated", email_handler)
    event_bus.subscribe("UserCreated", audit_handler)
    event_bus.subscribe("UserDeleted", audit_handler)
    event_bus.subscribe("UserDeleted", notification_handler)
    
    # Create user service
    user_service = UserService(event_bus)
    
    # Create user (triggers events)
    user = user_service.create_user("john_doe", "john@example.com")
    print(f"Created user: {user}")
    
    # Delete user (triggers events)
    success = user_service.delete_user(user['id'])
    print(f"Deleted user: {success}")
```

## Resumen de la Clase

En esta clase hemos cubierto Arquitectura de Software:

### Conceptos Clave:
1. **Clean Architecture**: Separación de capas, dependencias
2. **Repository Pattern**: Abstracción de acceso a datos
3. **Domain-Driven Design**: Modelos de dominio, servicios
4. **Event-Driven Architecture**: Eventos, handlers, bus
5. **Microservices**: Comunicación entre servicios, orquestación

### Habilidades Desarrolladas:
- Diseñar arquitecturas limpias y escalables
- Implementar patrones arquitectónicos
- Usar Domain-Driven Design
- Crear sistemas event-driven
- Orquestar microservicios

### Próximos Pasos:
En la siguiente clase exploraremos Optimización y Performance.

---

**Navegación:**
- [← Clase 7: Testing Avanzado](clase_7_testing_avanzado.md)
- [Clase 9: Optimización y Performance →](clase_9_optimizacion_performance.md)
- [← Volver al README del Módulo 6](README.md)
