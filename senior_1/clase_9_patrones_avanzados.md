# Clase 9: Patrones Avanzados

## Objetivos de la Clase
- Implementar patrones de diseño avanzados
- Crear arquitecturas hexagonales
- Implementar patrones de concurrencia
- Crear patrones de resiliencia
- Implementar patrones de testing

## 1. Patrones de Diseño Avanzados

### Factory Method Pattern
```python
# patterns/factory/factory_method.py
from abc import ABC, abstractmethod
from typing import Dict, Any
import json
import xml.etree.ElementTree as ET

class DataProcessor(ABC):
    """Clase abstracta para procesadores de datos"""
    
    @abstractmethod
    def process(self, data: str) -> Dict[str, Any]:
        """Procesar datos"""
        pass
    
    @abstractmethod
    def validate(self, data: str) -> bool:
        """Validar datos"""
        pass

class JSONProcessor(DataProcessor):
    """Procesador para datos JSON"""
    
    def process(self, data: str) -> Dict[str, Any]:
        """Procesar datos JSON"""
        try:
            return json.loads(data)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {e}")
    
    def validate(self, data: str) -> bool:
        """Validar JSON"""
        try:
            json.loads(data)
            return True
        except json.JSONDecodeError:
            return False

class XMLProcessor(DataProcessor):
    """Procesador para datos XML"""
    
    def process(self, data: str) -> Dict[str, Any]:
        """Procesar datos XML"""
        try:
            root = ET.fromstring(data)
            return self._xml_to_dict(root)
        except ET.ParseError as e:
            raise ValueError(f"Invalid XML: {e}")
    
    def validate(self, data: str) -> bool:
        """Validar XML"""
        try:
            ET.fromstring(data)
            return True
        except ET.ParseError:
            return False
    
    def _xml_to_dict(self, element) -> Dict[str, Any]:
        """Convertir elemento XML a diccionario"""
        result = {}
        for child in element:
            if len(child) == 0:
                result[child.tag] = child.text
            else:
                result[child.tag] = self._xml_to_dict(child)
        return result

class DataProcessorFactory:
    """Factory para crear procesadores de datos"""
    
    _processors = {
        "json": JSONProcessor,
        "xml": XMLProcessor
    }
    
    @classmethod
    def create_processor(cls, data_type: str) -> DataProcessor:
        """Crear procesador según el tipo de datos"""
        if data_type not in cls._processors:
            raise ValueError(f"Unsupported data type: {data_type}")
        
        return cls._processors[data_type]()
    
    @classmethod
    def register_processor(cls, data_type: str, processor_class: type):
        """Registrar nuevo procesador"""
        cls._processors[data_type] = processor_class

# Ejemplo de uso
factory = DataProcessorFactory()

# Procesar JSON
json_processor = factory.create_processor("json")
json_data = '{"name": "John", "age": 30}'
result = json_processor.process(json_data)
print(f"JSON result: {result}")

# Procesar XML
xml_processor = factory.create_processor("xml")
xml_data = '<person><name>Jane</name><age>25</age></person>'
result = xml_processor.process(xml_data)
print(f"XML result: {result}")
```

### Observer Pattern
```python
# patterns/observer/observer_pattern.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime

class Observer(ABC):
    """Clase abstracta para observadores"""
    
    @abstractmethod
    def update(self, subject, event_type: str, data: Dict[str, Any]):
        """Actualizar cuando el sujeto cambie"""
        pass

class Subject(ABC):
    """Clase abstracta para sujetos observables"""
    
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer):
        """Adjuntar observador"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Observer):
        """Desadjuntar observador"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event_type: str, data: Dict[str, Any]):
        """Notificar a todos los observadores"""
        for observer in self._observers:
            observer.update(self, event_type, data)

class Order(Subject):
    """Orden de e-commerce"""
    
    def __init__(self, order_id: str, customer_id: str):
        super().__init__()
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = "pending"
        self.items = []
        self.total = 0.0
    
    def add_item(self, item_id: str, quantity: int, price: float):
        """Agregar item a la orden"""
        item = {
            "item_id": item_id,
            "quantity": quantity,
            "price": price,
            "subtotal": quantity * price
        }
        self.items.append(item)
        self.total += item["subtotal"]
        
        self.notify("item_added", {
            "order_id": self.order_id,
            "item": item,
            "total": self.total
        })
    
    def update_status(self, new_status: str):
        """Actualizar estado de la orden"""
        old_status = self.status
        self.status = new_status
        
        self.notify("status_changed", {
            "order_id": self.order_id,
            "old_status": old_status,
            "new_status": new_status,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def complete_order(self):
        """Completar orden"""
        self.update_status("completed")
        self.notify("order_completed", {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "total": self.total,
            "timestamp": datetime.utcnow().isoformat()
        })

class InventoryObserver(Observer):
    """Observador para inventario"""
    
    def update(self, subject, event_type: str, data: Dict[str, Any]):
        """Actualizar inventario"""
        if event_type == "item_added":
            print(f"INVENTORY: Updating stock for item {data['item']['item_id']}")
        elif event_type == "order_completed":
            print(f"INVENTORY: Finalizing stock reduction for order {data['order_id']}")

class NotificationObserver(Observer):
    """Observador para notificaciones"""
    
    def update(self, subject, event_type: str, data: Dict[str, Any]):
        """Enviar notificaciones"""
        if event_type == "status_changed":
            print(f"NOTIFICATION: Order {data['order_id']} status changed from {data['old_status']} to {data['new_status']}")
        elif event_type == "order_completed":
            print(f"NOTIFICATION: Order {data['order_id']} completed for customer {data['customer_id']}")

class AnalyticsObserver(Observer):
    """Observador para analytics"""
    
    def update(self, subject, event_type: str, data: Dict[str, Any]):
        """Registrar eventos para analytics"""
        print(f"ANALYTICS: Recording {event_type} event for order {data['order_id']}")

# Ejemplo de uso
order = Order("ORD-001", "CUST-123")

# Adjuntar observadores
inventory_obs = InventoryObserver()
notification_obs = NotificationObserver()
analytics_obs = AnalyticsObserver()

order.attach(inventory_obs)
order.attach(notification_obs)
order.attach(analytics_obs)

# Simular eventos
order.add_item("ITEM-001", 2, 25.0)
order.add_item("ITEM-002", 1, 50.0)
order.update_status("processing")
order.complete_order()
```

## 2. Arquitectura Hexagonal

### Hexagonal Architecture
```python
# patterns/hexagonal/hexagonal_architecture.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

# Domain Layer (Core)
class User:
    """Entidad de dominio User"""
    
    def __init__(self, user_id: str, email: str, name: str):
        self.user_id = user_id
        self.email = email
        self.name = name
        self.created_at = datetime.utcnow()
        self.is_active = True
    
    def deactivate(self):
        """Desactivar usuario"""
        self.is_active = False
    
    def update_name(self, new_name: str):
        """Actualizar nombre"""
        if not new_name or len(new_name.strip()) == 0:
            raise ValueError("Name cannot be empty")
        self.name = new_name.strip()

class UserRepository(ABC):
    """Puerto para repositorio de usuarios"""
    
    @abstractmethod
    def save(self, user: User) -> User:
        """Guardar usuario"""
        pass
    
    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]:
        """Buscar usuario por ID"""
        pass
    
    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Buscar usuario por email"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[User]:
        """Obtener todos los usuarios"""
        pass
    
    @abstractmethod
    def delete(self, user_id: str) -> bool:
        """Eliminar usuario"""
        pass

class UserService:
    """Caso de uso para usuarios"""
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
    
    def create_user(self, email: str, name: str) -> User:
        """Crear nuevo usuario"""
        # Validaciones de dominio
        if not email or "@" not in email:
            raise ValueError("Invalid email address")
        
        if not name or len(name.strip()) == 0:
            raise ValueError("Name cannot be empty")
        
        # Verificar si el email ya existe
        existing_user = self.user_repository.find_by_email(email)
        if existing_user:
            raise ValueError("Email already exists")
        
        # Crear usuario
        user = User(str(uuid.uuid4()), email, name.strip())
        return self.user_repository.save(user)
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Obtener usuario por ID"""
        return self.user_repository.find_by_id(user_id)
    
    def update_user_name(self, user_id: str, new_name: str) -> User:
        """Actualizar nombre de usuario"""
        user = self.user_repository.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        user.update_name(new_name)
        return self.user_repository.save(user)
    
    def deactivate_user(self, user_id: str) -> bool:
        """Desactivar usuario"""
        user = self.user_repository.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        user.deactivate()
        self.user_repository.save(user)
        return True
    
    def list_users(self) -> List[User]:
        """Listar todos los usuarios"""
        return self.user_repository.find_all()

# Infrastructure Layer (Adapters)
class InMemoryUserRepository(UserRepository):
    """Implementación en memoria del repositorio"""
    
    def __init__(self):
        self.users: Dict[str, User] = {}
    
    def save(self, user: User) -> User:
        """Guardar usuario en memoria"""
        self.users[user.user_id] = user
        return user
    
    def find_by_id(self, user_id: str) -> Optional[User]:
        """Buscar usuario por ID"""
        return self.users.get(user_id)
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Buscar usuario por email"""
        for user in self.users.values():
            if user.email == email:
                return user
        return None
    
    def find_all(self) -> List[User]:
        """Obtener todos los usuarios"""
        return list(self.users.values())
    
    def delete(self, user_id: str) -> bool:
        """Eliminar usuario"""
        if user_id in self.users:
            del self.users[user_id]
            return True
        return False

# Application Layer (Use Cases)
class UserApplicationService:
    """Servicio de aplicación para usuarios"""
    
    def __init__(self, user_service: UserService):
        self.user_service = user_service
    
    def register_user(self, email: str, name: str) -> Dict[str, Any]:
        """Registrar nuevo usuario"""
        try:
            user = self.user_service.create_user(email, name)
            return {
                "success": True,
                "user": {
                    "id": user.user_id,
                    "email": user.email,
                    "name": user.name,
                    "created_at": user.created_at.isoformat()
                }
            }
        except ValueError as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """Obtener perfil de usuario"""
        user = self.user_service.get_user(user_id)
        if not user:
            return {
                "success": False,
                "error": "User not found"
            }
        
        return {
            "success": True,
            "user": {
                "id": user.user_id,
                "email": user.email,
                "name": user.name,
                "is_active": user.is_active,
                "created_at": user.created_at.isoformat()
            }
        }
    
    def update_user_profile(self, user_id: str, new_name: str) -> Dict[str, Any]:
        """Actualizar perfil de usuario"""
        try:
            user = self.user_service.update_user_name(user_id, new_name)
            return {
                "success": True,
                "user": {
                    "id": user.user_id,
                    "email": user.email,
                    "name": user.name,
                    "is_active": user.is_active
                }
            }
        except ValueError as e:
            return {
                "success": False,
                "error": str(e)
            }

# Ejemplo de uso
repository = InMemoryUserRepository()
user_service = UserService(repository)
app_service = UserApplicationService(user_service)

# Registrar usuario
result = app_service.register_user("john@example.com", "John Doe")
print(f"Register result: {result}")

# Obtener perfil
if result["success"]:
    user_id = result["user"]["id"]
    profile = app_service.get_user_profile(user_id)
    print(f"Profile: {profile}")

# Actualizar perfil
update_result = app_service.update_user_profile(user_id, "John Smith")
print(f"Update result: {update_result}")
```

## 3. Patrones de Concurrencia

### Concurrency Patterns
```python
# patterns/concurrency/concurrency_patterns.py
import threading
import asyncio
import queue
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from typing import List, Callable, Any
import multiprocessing

class ProducerConsumer:
    """Patrón Productor-Consumidor"""
    
    def __init__(self, queue_size: int = 10):
        self.queue = queue.Queue(maxsize=queue_size)
        self.running = True
    
    def producer(self, producer_id: int, items: List[str]):
        """Productor que agrega items a la cola"""
        for item in items:
            if not self.running:
                break
            
            try:
                self.queue.put(f"Item {item} from Producer {producer_id}", timeout=1)
                print(f"Producer {producer_id} produced: {item}")
                time.sleep(0.1)
            except queue.Full:
                print(f"Queue full, Producer {producer_id} waiting...")
    
    def consumer(self, consumer_id: int):
        """Consumidor que procesa items de la cola"""
        while self.running:
            try:
                item = self.queue.get(timeout=1)
                print(f"Consumer {consumer_id} consumed: {item}")
                self.queue.task_done()
                time.sleep(0.2)
            except queue.Empty:
                if not self.running:
                    break
                print(f"Queue empty, Consumer {consumer_id} waiting...")
    
    def run(self, num_producers: int = 2, num_consumers: int = 3):
        """Ejecutar patrón productor-consumidor"""
        # Crear productores
        producer_threads = []
        for i in range(num_producers):
            items = [f"P{i}-{j}" for j in range(5)]
            thread = threading.Thread(target=self.producer, args=(i, items))
            producer_threads.append(thread)
            thread.start()
        
        # Crear consumidores
        consumer_threads = []
        for i in range(num_consumers):
            thread = threading.Thread(target=self.consumer, args=(i,))
            consumer_threads.append(thread)
            thread.start()
        
        # Esperar a que terminen los productores
        for thread in producer_threads:
            thread.join()
        
        # Detener consumidores
        self.running = False
        
        # Esperar a que terminen los consumidores
        for thread in consumer_threads:
            thread.join()

class ThreadPool:
    """Pool de threads para tareas concurrentes"""
    
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or min(32, (multiprocessing.cpu_count() or 1) + 4)
        self.executor = ThreadPoolExecutor(max_workers=self.max_workers)
    
    def execute_tasks(self, tasks: List[Callable], timeout: int = 30) -> List[Any]:
        """Ejecutar múltiples tareas en paralelo"""
        futures = []
        
        # Enviar tareas al pool
        for task in tasks:
            future = self.executor.submit(task)
            futures.append(future)
        
        # Recoger resultados
        results = []
        for future in futures:
            try:
                result = future.result(timeout=timeout)
                results.append(result)
            except Exception as e:
                results.append(f"Error: {e}")
        
        return results
    
    def shutdown(self):
        """Cerrar el pool"""
        self.executor.shutdown(wait=True)

class AsyncTaskProcessor:
    """Procesador de tareas asíncronas"""
    
    def __init__(self):
        self.tasks = []
    
    async def process_task(self, task_id: int, delay: float) -> str:
        """Procesar tarea asíncrona"""
        await asyncio.sleep(delay)
        return f"Task {task_id} completed after {delay}s"
    
    async def process_multiple_tasks(self, num_tasks: int) -> List[str]:
        """Procesar múltiples tareas asíncronas"""
        tasks = []
        for i in range(num_tasks):
            delay = 0.1 * (i + 1)
            task = self.process_task(i, delay)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return results
    
    async def process_with_semaphore(self, num_tasks: int, max_concurrent: int = 3) -> List[str]:
        """Procesar tareas con semáforo para limitar concurrencia"""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def limited_task(task_id: int, delay: float):
            async with semaphore:
                return await self.process_task(task_id, delay)
        
        tasks = []
        for i in range(num_tasks):
            delay = 0.1 * (i + 1)
            task = limited_task(i, delay)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return results

# Ejemplo de uso
def demo_producer_consumer():
    """Demostrar patrón productor-consumidor"""
    print("=== Producer-Consumer Pattern ===")
    pc = ProducerConsumer(queue_size=5)
    pc.run(num_producers=2, num_consumers=3)

def demo_thread_pool():
    """Demostrar pool de threads"""
    print("\n=== Thread Pool Pattern ===")
    
    def task(task_id: int) -> str:
        time.sleep(0.1)
        return f"Task {task_id} completed"
    
    tasks = [lambda i=i: task(i) for i in range(10)]
    
    pool = ThreadPool(max_workers=4)
    results = pool.execute_tasks(tasks)
    
    for i, result in enumerate(results):
        print(f"Result {i}: {result}")
    
    pool.shutdown()

async def demo_async_processing():
    """Demostrar procesamiento asíncrono"""
    print("\n=== Async Processing Pattern ===")
    
    processor = AsyncTaskProcessor()
    
    # Procesar múltiples tareas
    results = await processor.process_multiple_tasks(5)
    for result in results:
        print(f"Async result: {result}")
    
    # Procesar con semáforo
    print("\n--- With Semaphore ---")
    semaphore_results = await processor.process_with_semaphore(10, max_concurrent=3)
    for result in semaphore_results:
        print(f"Semaphore result: {result}")

# Ejecutar demostraciones
if __name__ == "__main__":
    demo_producer_consumer()
    demo_thread_pool()
    asyncio.run(demo_async_processing())
```

## 4. Patrones de Resiliencia

### Resilience Patterns
```python
# patterns/resilience/resilience_patterns.py
import time
import random
from typing import Callable, Any, Optional
from functools import wraps
import asyncio
from enum import Enum

class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

class CircuitBreaker:
    """Patrón Circuit Breaker"""
    
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Ejecutar función con circuit breaker"""
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e
    
    def _on_success(self):
        """Manejar éxito"""
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        """Manejar fallo"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN

class RetryPattern:
    """Patrón de reintentos"""
    
    def __init__(self, max_retries: int = 3, delay: float = 1.0, backoff_factor: float = 2.0):
        self.max_retries = max_retries
        self.delay = delay
        self.backoff_factor = backoff_factor
    
    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Ejecutar función con reintentos"""
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                
                if attempt < self.max_retries:
                    wait_time = self.delay * (self.backoff_factor ** attempt)
                    print(f"Attempt {attempt + 1} failed, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    print(f"All {self.max_retries + 1} attempts failed")
        
        raise last_exception

class TimeoutPattern:
    """Patrón de timeout"""
    
    def __init__(self, timeout_seconds: float = 5.0):
        self.timeout_seconds = timeout_seconds
    
    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Ejecutar función con timeout"""
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError("Function execution timed out")
        
        # Configurar timeout
        old_handler = signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(int(self.timeout_seconds))
        
        try:
            result = func(*args, **kwargs)
            signal.alarm(0)  # Cancelar alarm
            return result
        except TimeoutError:
            raise
        finally:
            signal.signal(signal.SIGALRM, old_handler)

class BulkheadPattern:
    """Patrón Bulkhead para aislar fallos"""
    
    def __init__(self, max_concurrent: int = 10):
        self.semaphore = asyncio.Semaphore(max_concurrent)
    
    async def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Ejecutar función con bulkhead"""
        async with self.semaphore:
            return await func(*args, **kwargs)

# Ejemplo de uso
def unreliable_service(success_rate: float = 0.3) -> str:
    """Servicio no confiable para testing"""
    if random.random() < success_rate:
        return "Service call successful"
    else:
        raise Exception("Service call failed")

def slow_service(delay: float = 3.0) -> str:
    """Servicio lento para testing"""
    time.sleep(delay)
    return "Slow service completed"

# Demostrar Circuit Breaker
print("=== Circuit Breaker Pattern ===")
circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=10)

for i in range(10):
    try:
        result = circuit_breaker.call(unreliable_service, success_rate=0.2)
        print(f"Call {i + 1}: {result}")
    except Exception as e:
        print(f"Call {i + 1}: {e}")

# Demostrar Retry Pattern
print("\n=== Retry Pattern ===")
retry_pattern = RetryPattern(max_retries=3, delay=0.5)

try:
    result = retry_pattern.execute(unreliable_service, success_rate=0.1)
    print(f"Retry result: {result}")
except Exception as e:
    print(f"Retry failed: {e}")

# Demostrar Timeout Pattern
print("\n=== Timeout Pattern ===")
timeout_pattern = TimeoutPattern(timeout_seconds=2.0)

try:
    result = timeout_pattern.execute(slow_service, delay=3.0)
    print(f"Timeout result: {result}")
except TimeoutError as e:
    print(f"Timeout occurred: {e}")
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Sistema de Patrones Completo
```python
# ejercicio_patterns_system.py
import time
import asyncio
import random
from typing import Dict, List, Any
import json

class PatternsSystem:
    def __init__(self):
        self.circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=30)
        self.retry_pattern = RetryPattern(max_retries=3, delay=1.0)
        self.timeout_pattern = TimeoutPattern(timeout_seconds=5.0)
        self.bulkhead = BulkheadPattern(max_concurrent=5)
        
        # Factory para diferentes tipos de procesamiento
        self.processor_factory = DataProcessorFactory()
    
    def process_data_with_patterns(self, data_type: str, data: str) -> Dict[str, Any]:
        """Procesar datos aplicando múltiples patrones"""
        try:
            # 1. Circuit Breaker para el procesador
            processor = self.circuit_breaker.call(
                self.processor_factory.create_processor, data_type
            )
            
            # 2. Retry Pattern para el procesamiento
            result = self.retry_pattern.execute(processor.process, data)
            
            return {
                "success": True,
                "data_type": data_type,
                "result": result,
                "patterns_used": ["circuit_breaker", "retry"]
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "data_type": data_type,
                "patterns_used": ["circuit_breaker", "retry"]
            }
    
    async def process_multiple_requests(self, requests: List[Dict]) -> List[Dict]:
        """Procesar múltiples requests con bulkhead"""
        async def process_single_request(request):
            return await self.bulkhead.execute(
                self._async_process_request, request
            )
        
        tasks = [process_single_request(req) for req in requests]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return results
    
    async def _async_process_request(self, request: Dict) -> Dict:
        """Procesar request individual de forma asíncrona"""
        await asyncio.sleep(random.uniform(0.1, 0.5))  # Simular procesamiento
        
        data_type = request.get("type", "json")
        data = request.get("data", "{}")
        
        return self.process_data_with_patterns(data_type, data)
    
    def run_patterns_demo(self):
        """Ejecutar demostración de patrones"""
        print("="*50)
        print("PATTERNS SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Factory Method Pattern
        print("\n1. Factory Method Pattern:")
        json_data = '{"name": "John", "age": 30}'
        xml_data = '<person><name>Jane</name><age>25</age></person>'
        
        json_result = self.process_data_with_patterns("json", json_data)
        xml_result = self.process_data_with_patterns("xml", xml_data)
        
        print(f"JSON processing: {json_result}")
        print(f"XML processing: {xml_result}")
        
        # 2. Observer Pattern
        print("\n2. Observer Pattern:")
        order = Order("ORD-001", "CUST-123")
        
        # Adjuntar observadores
        inventory_obs = InventoryObserver()
        notification_obs = NotificationObserver()
        
        order.attach(inventory_obs)
        order.attach(notification_obs)
        
        # Simular eventos
        order.add_item("ITEM-001", 2, 25.0)
        order.update_status("processing")
        order.complete_order()
        
        # 3. Circuit Breaker Pattern
        print("\n3. Circuit Breaker Pattern:")
        for i in range(5):
            try:
                result = self.circuit_breaker.call(unreliable_service, success_rate=0.2)
                print(f"Service call {i + 1}: {result}")
            except Exception as e:
                print(f"Service call {i + 1}: {e}")
        
        # 4. Async Processing with Bulkhead
        print("\n4. Async Processing with Bulkhead:")
        requests = [
            {"type": "json", "data": '{"id": 1, "name": "Item 1"}'},
            {"type": "json", "data": '{"id": 2, "name": "Item 2"}'},
            {"type": "xml", "data": '<item><id>3</id><name>Item 3</name></item>'},
            {"type": "xml", "data": '<item><id>4</id><name>Item 4</name></item>'},
        ]
        
        async def run_async_demo():
            results = await self.process_multiple_requests(requests)
            for i, result in enumerate(results):
                print(f"Async result {i + 1}: {result}")
        
        asyncio.run(run_async_demo())
        
        print("\nPatterns demonstration completed!")

def main():
    patterns_system = PatternsSystem()
    patterns_system.run_patterns_demo()

if __name__ == "__main__":
    main()
```

## Resumen de la Clase

En esta clase hemos cubierto Patrones Avanzados:

### Conceptos Clave:
1. **Factory Method**: Creación de objetos flexibles
2. **Observer**: Comunicación entre componentes
3. **Arquitectura Hexagonal**: Separación de capas
4. **Patrones de Concurrencia**: Manejo de concurrencia
5. **Patrones de Resiliencia**: Tolerancia a fallos

### Habilidades Desarrolladas:
- Implementar patrones de diseño avanzados
- Crear arquitecturas hexagonales
- Implementar patrones de concurrencia
- Crear patrones de resiliencia
- Implementar patrones de testing

### Próximos Pasos:
En la siguiente clase exploraremos el Proyecto Integrador.

---

**Navegación:**
- [← Clase 8: Seguridad Avanzada](clase_8_seguridad_avanzada.md)
- [Clase 10: Proyecto Integrador →](clase_10_proyecto.md)
