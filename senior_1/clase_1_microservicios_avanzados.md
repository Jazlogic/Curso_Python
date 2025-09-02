# Clase 1: Arquitecturas de Microservicios Avanzadas

## Objetivos de la Clase
- Diseñar arquitecturas de microservicios complejas
- Implementar patrones de microservicios avanzados
- Usar Service Mesh para comunicación entre servicios
- Implementar circuit breakers y resiliencia
- Crear sistemas de service discovery

## 1. Patrones de Microservicios Avanzados

### Saga Pattern
```python
# microservices/saga_pattern/saga_orchestrator.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging

class SagaStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    COMPENSATED = "compensated"

@dataclass
class SagaStep:
    name: str
    service: str
    action: str
    compensation: str
    data: Dict[str, Any]
    status: SagaStatus = SagaStatus.PENDING

class SagaOrchestrator:
    def __init__(self):
        self.steps: List[SagaStep] = []
        self.current_step = 0
        self.status = SagaStatus.PENDING
        self.logger = logging.getLogger(__name__)
    
    def add_step(self, step: SagaStep):
        """Agregar paso a la saga"""
        self.steps.append(step)
    
    async def execute(self) -> bool:
        """Ejecutar la saga completa"""
        self.status = SagaStatus.IN_PROGRESS
        self.logger.info(f"Starting saga execution with {len(self.steps)} steps")
        
        try:
            for i, step in enumerate(self.steps):
                self.current_step = i
                step.status = SagaStatus.IN_PROGRESS
                
                # Ejecutar acción
                success = await self._execute_step(step)
                if not success:
                    await self._compensate(i)
                    return False
                
                step.status = SagaStatus.COMPLETED
            
            self.status = SagaStatus.COMPLETED
            self.logger.info("Saga completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Saga failed: {e}")
            await self._compensate(self.current_step)
            return False
    
    async def _execute_step(self, step: SagaStep) -> bool:
        """Ejecutar un paso individual"""
        try:
            self.logger.info(f"Executing step: {step.name}")
            
            # Simular llamada al servicio
            result = await self._call_service(step.service, step.action, step.data)
            
            if result.get('success'):
                self.logger.info(f"Step {step.name} completed successfully")
                return True
            else:
                self.logger.error(f"Step {step.name} failed: {result.get('error')}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error executing step {step.name}: {e}")
            return False
    
    async def _compensate(self, failed_step_index: int):
        """Compensar pasos fallidos"""
        self.status = SagaStatus.FAILED
        self.logger.info(f"Starting compensation from step {failed_step_index}")
        
        # Compensar en orden inverso
        for i in range(failed_step_index - 1, -1, -1):
            step = self.steps[i]
            if step.status == SagaStatus.COMPLETED:
                try:
                    await self._call_service(step.service, step.compensation, step.data)
                    step.status = SagaStatus.COMPENSATED
                    self.logger.info(f"Step {step.name} compensated successfully")
                except Exception as e:
                    self.logger.error(f"Failed to compensate step {step.name}: {e}")
    
    async def _call_service(self, service: str, action: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Simular llamada a servicio"""
        # En implementación real, aquí se haría la llamada HTTP/gRPC
        await asyncio.sleep(0.1)  # Simular latencia
        
        # Simular respuesta exitosa
        return {'success': True, 'data': data}

# Ejemplo de uso: Saga de creación de orden
class OrderSaga:
    def __init__(self):
        self.orchestrator = SagaOrchestrator()
    
    def create_order_saga(self, order_data: Dict[str, Any]) -> SagaOrchestrator:
        """Crear saga para procesamiento de orden"""
        
        # Paso 1: Validar inventario
        self.orchestrator.add_step(SagaStep(
            name="validate_inventory",
            service="inventory-service",
            action="validate_stock",
            compensation="release_stock",
            data=order_data
        ))
        
        # Paso 2: Reservar inventario
        self.orchestrator.add_step(SagaStep(
            name="reserve_inventory",
            service="inventory-service",
            action="reserve_stock",
            compensation="release_reservation",
            data=order_data
        ))
        
        # Paso 3: Procesar pago
        self.orchestrator.add_step(SagaStep(
            name="process_payment",
            service="payment-service",
            action="charge_customer",
            compensation="refund_payment",
            data=order_data
        ))
        
        # Paso 4: Crear orden
        self.orchestrator.add_step(SagaStep(
            name="create_order",
            service="order-service",
            action="create_order",
            compensation="cancel_order",
            data=order_data
        ))
        
        # Paso 5: Enviar notificación
        self.orchestrator.add_step(SagaStep(
            name="send_notification",
            service="notification-service",
            action="send_order_confirmation",
            compensation="send_cancellation",
            data=order_data
        ))
        
        return self.orchestrator
```

### CQRS Pattern (Command Query Responsibility Segregation)
```python
# microservices/cqrs_pattern/cqrs_implementation.py
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
import asyncio
import json

@dataclass
class Command:
    id: str
    type: str
    data: Dict[str, Any]
    timestamp: datetime
    user_id: str

@dataclass
class Query:
    id: str
    type: str
    filters: Dict[str, Any]
    timestamp: datetime
    user_id: str

@dataclass
class Event:
    id: str
    aggregate_id: str
    type: str
    data: Dict[str, Any]
    timestamp: datetime
    version: int

class CommandHandler(ABC):
    @abstractmethod
    async def handle(self, command: Command) -> bool:
        pass

class QueryHandler(ABC):
    @abstractmethod
    async def handle(self, query: Query) -> Dict[str, Any]:
        pass

class EventStore:
    def __init__(self):
        self.events: List[Event] = []
    
    async def save_event(self, event: Event):
        """Guardar evento en el store"""
        self.events.append(event)
        # En implementación real, guardar en base de datos
    
    async def get_events(self, aggregate_id: str) -> List[Event]:
        """Obtener eventos de un agregado"""
        return [e for e in self.events if e.aggregate_id == aggregate_id]

class CommandBus:
    def __init__(self):
        self.handlers: Dict[str, CommandHandler] = {}
    
    def register_handler(self, command_type: str, handler: CommandHandler):
        """Registrar handler para un tipo de comando"""
        self.handlers[command_type] = handler
    
    async def execute(self, command: Command) -> bool:
        """Ejecutar comando"""
        if command.type not in self.handlers:
            raise ValueError(f"No handler registered for command type: {command.type}")
        
        handler = self.handlers[command.type]
        return await handler.handle(command)

class QueryBus:
    def __init__(self):
        self.handlers: Dict[str, QueryHandler] = {}
    
    def register_handler(self, query_type: str, handler: QueryHandler):
        """Registrar handler para un tipo de query"""
        self.handlers[query_type] = handler
    
    async def execute(self, query: Query) -> Dict[str, Any]:
        """Ejecutar query"""
        if query.type not in self.handlers:
            raise ValueError(f"No handler registered for query type: {query.type}")
        
        handler = self.handlers[query.type]
        return await handler.handle(query)

# Implementación específica para productos
class CreateProductCommandHandler(CommandHandler):
    def __init__(self, event_store: EventStore):
        self.event_store = event_store
    
    async def handle(self, command: Command) -> bool:
        """Manejar comando de crear producto"""
        try:
            # Crear evento
            event = Event(
                id=f"evt_{command.id}",
                aggregate_id=command.data.get('product_id'),
                type="ProductCreated",
                data=command.data,
                timestamp=datetime.utcnow(),
                version=1
            )
            
            # Guardar evento
            await self.event_store.save_event(event)
            
            # En implementación real, aquí se actualizaría el write model
            return True
            
        except Exception as e:
            print(f"Error handling CreateProduct command: {e}")
            return False

class GetProductQueryHandler(QueryHandler):
    def __init__(self, read_model):
        self.read_model = read_model
    
    async def handle(self, query: Query) -> Dict[str, Any]:
        """Manejar query de obtener producto"""
        product_id = query.filters.get('product_id')
        
        # Consultar read model
        product = self.read_model.get_product(product_id)
        
        return {
            'success': True,
            'data': product
        }

# Read Model (vista optimizada para consultas)
class ProductReadModel:
    def __init__(self):
        self.products: Dict[str, Dict[str, Any]] = {}
    
    def update_from_event(self, event: Event):
        """Actualizar read model desde evento"""
        if event.type == "ProductCreated":
            self.products[event.aggregate_id] = {
                'id': event.aggregate_id,
                'name': event.data.get('name'),
                'price': event.data.get('price'),
                'stock': event.data.get('stock'),
                'created_at': event.timestamp.isoformat()
            }
        elif event.type == "ProductUpdated":
            if event.aggregate_id in self.products:
                self.products[event.aggregate_id].update(event.data)
    
    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Obtener producto del read model"""
        return self.products.get(product_id)
    
    def get_products(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Obtener productos con filtros"""
        products = list(self.products.values())
        
        if filters:
            # Aplicar filtros
            if 'category' in filters:
                products = [p for p in products if p.get('category') == filters['category']]
            if 'min_price' in filters:
                products = [p for p in products if p.get('price', 0) >= filters['min_price']]
        
        return products
```

## 2. Service Mesh Implementation

### Service Mesh con Python
```python
# microservices/service_mesh/service_mesh.py
import asyncio
import aiohttp
import json
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class ServiceMeshStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"

@dataclass
class ServiceEndpoint:
    name: str
    url: str
    health_check_url: str
    timeout: int = 30
    retries: int = 3

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    def record_success(self):
        """Registrar éxito"""
        self.failure_count = 0
        self.state = "CLOSED"
    
    def record_failure(self):
        """Registrar fallo"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
    
    def can_execute(self) -> bool:
        """Verificar si se puede ejecutar"""
        if self.state == "CLOSED":
            return True
        
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = "HALF_OPEN"
                return True
            return False
        
        return True  # HALF_OPEN

class ServiceMesh:
    def __init__(self):
        self.services: Dict[str, ServiceEndpoint] = {}
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def register_service(self, service: ServiceEndpoint):
        """Registrar servicio en el mesh"""
        self.services[service.name] = service
        self.circuit_breakers[service.name] = CircuitBreaker()
    
    async def start(self):
        """Iniciar service mesh"""
        self.session = aiohttp.ClientSession()
        
        # Iniciar health checks
        asyncio.create_task(self._health_check_loop())
    
    async def stop(self):
        """Detener service mesh"""
        if self.session:
            await self.session.close()
    
    async def call_service(self, service_name: str, method: str, path: str, 
                          data: Dict[str, Any] = None, headers: Dict[str, str] = None) -> Dict[str, Any]:
        """Llamar servicio a través del mesh"""
        if service_name not in self.services:
            raise ValueError(f"Service {service_name} not registered")
        
        service = self.services[service_name]
        circuit_breaker = self.circuit_breakers[service_name]
        
        # Verificar circuit breaker
        if not circuit_breaker.can_execute():
            raise Exception(f"Circuit breaker for {service_name} is OPEN")
        
        url = f"{service.url}{path}"
        
        try:
            async with self.session.request(
                method=method,
                url=url,
                json=data,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=service.timeout)
            ) as response:
                
                if response.status < 400:
                    circuit_breaker.record_success()
                    return await response.json()
                else:
                    circuit_breaker.record_failure()
                    raise Exception(f"Service {service_name} returned status {response.status}")
                    
        except Exception as e:
            circuit_breaker.record_failure()
            raise e
    
    async def _health_check_loop(self):
        """Loop de health checks"""
        while True:
            for service_name, service in self.services.items():
                try:
                    async with self.session.get(service.health_check_url, timeout=5) as response:
                        if response.status == 200:
                            print(f"Service {service_name} is healthy")
                        else:
                            print(f"Service {service_name} is unhealthy: {response.status}")
                except Exception as e:
                    print(f"Health check failed for {service_name}: {e}")
            
            await asyncio.sleep(30)  # Health check cada 30 segundos

# Load Balancer
class LoadBalancer:
    def __init__(self, strategy: str = "round_robin"):
        self.strategy = strategy
        self.current_index = 0
        self.endpoints: List[str] = []
    
    def add_endpoint(self, endpoint: str):
        """Agregar endpoint al load balancer"""
        self.endpoints.append(endpoint)
    
    def get_next_endpoint(self) -> str:
        """Obtener siguiente endpoint según estrategia"""
        if not self.endpoints:
            raise Exception("No endpoints available")
        
        if self.strategy == "round_robin":
            endpoint = self.endpoints[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.endpoints)
            return endpoint
        elif self.strategy == "random":
            import random
            return random.choice(self.endpoints)
        else:
            return self.endpoints[0]  # Fallback

# Service Discovery
class ServiceDiscovery:
    def __init__(self):
        self.services: Dict[str, List[str]] = {}
    
    def register_service(self, service_name: str, endpoint: str):
        """Registrar servicio"""
        if service_name not in self.services:
            self.services[service_name] = []
        self.services[service_name].append(endpoint)
    
    def discover_service(self, service_name: str) -> List[str]:
        """Descubrir endpoints de un servicio"""
        return self.services.get(service_name, [])
    
    def deregister_service(self, service_name: str, endpoint: str):
        """Desregistrar servicio"""
        if service_name in self.services:
            self.services[service_name] = [
                ep for ep in self.services[service_name] if ep != endpoint
            ]
```

## 3. API Gateway Avanzado

### API Gateway Implementation
```python
# microservices/api_gateway/gateway.py
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import httpx
import jwt
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class RouteConfig:
    path: str
    service: str
    methods: list
    auth_required: bool = False
    rate_limit: Optional[int] = None

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, list] = {}
    
    def is_allowed(self, client_id: str) -> bool:
        """Verificar si el cliente puede hacer request"""
        now = time.time()
        
        if client_id not in self.requests:
            self.requests[client_id] = []
        
        # Limpiar requests antiguos
        self.requests[client_id] = [
            req_time for req_time in self.requests[client_id]
            if now - req_time < self.window_seconds
        ]
        
        # Verificar límite
        if len(self.requests[client_id]) >= self.max_requests:
            return False
        
        # Agregar request actual
        self.requests[client_id].append(now)
        return True

class AuthenticationMiddleware:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verificar JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")
    
    def extract_token(self, request: Request) -> Optional[str]:
        """Extraer token del header Authorization"""
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            return auth_header[7:]
        return None

class APIGateway:
    def __init__(self):
        self.app = FastAPI(title="API Gateway", version="1.0.0")
        self.routes: Dict[str, RouteConfig] = {}
        self.service_urls: Dict[str, str] = {}
        self.rate_limiters: Dict[str, RateLimiter] = {}
        self.auth_middleware = AuthenticationMiddleware("your-secret-key")
        
        self._setup_middleware()
        self._setup_routes()
    
    def _setup_middleware(self):
        """Configurar middleware"""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        self.app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["*"]
        )
    
    def register_service(self, service_name: str, base_url: str):
        """Registrar servicio"""
        self.service_urls[service_name] = base_url
    
    def register_route(self, route_config: RouteConfig):
        """Registrar ruta"""
        self.routes[route_config.path] = route_config
        
        if route_config.rate_limit:
            self.rate_limiters[route_config.path] = RateLimiter(
                route_config.rate_limit, 60
            )
    
    def _setup_routes(self):
        """Configurar rutas dinámicas"""
        @self.app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
        async def proxy_request(
            path: str,
            request: Request,
            method: str = "GET"
        ):
            return await self._handle_request(path, request, method)
    
    async def _handle_request(self, path: str, request: Request, method: str):
        """Manejar request"""
        # Verificar si la ruta está registrada
        if path not in self.routes:
            raise HTTPException(status_code=404, detail="Route not found")
        
        route_config = self.routes[path]
        
        # Verificar método HTTP
        if method not in route_config.methods:
            raise HTTPException(status_code=405, detail="Method not allowed")
        
        # Rate limiting
        if route_config.rate_limit:
            client_id = request.client.host
            rate_limiter = self.rate_limiters[path]
            
            if not rate_limiter.is_allowed(client_id):
                raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Autenticación
        if route_config.auth_required:
            token = self.auth_middleware.extract_token(request)
            if not token:
                raise HTTPException(status_code=401, detail="Authentication required")
            
            try:
                payload = self.auth_middleware.verify_token(token)
                # Agregar información del usuario al request
                request.state.user = payload
            except HTTPException:
                raise
        
        # Proxying al servicio
        return await self._proxy_to_service(route_config.service, path, request, method)
    
    async def _proxy_to_service(self, service_name: str, path: str, request: Request, method: str):
        """Proxying al servicio backend"""
        if service_name not in self.service_urls:
            raise HTTPException(status_code=503, detail="Service unavailable")
        
        service_url = self.service_urls[service_name]
        target_url = f"{service_url}{path}"
        
        # Preparar headers
        headers = dict(request.headers)
        headers.pop("host", None)  # Remover host header
        
        # Preparar body
        body = None
        if method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.json()
            except:
                body = await request.body()
        
        # Hacer request al servicio
        async with httpx.AsyncClient() as client:
            try:
                response = await client.request(
                    method=method,
                    url=target_url,
                    headers=headers,
                    json=body if isinstance(body, dict) else None,
                    content=body if not isinstance(body, dict) else None,
                    timeout=30.0
                )
                
                return response.json()
                
            except httpx.RequestError as e:
                raise HTTPException(status_code=503, detail=f"Service error: {str(e)}")

# Configuración del Gateway
def setup_api_gateway():
    """Configurar API Gateway"""
    gateway = APIGateway()
    
    # Registrar servicios
    gateway.register_service("user-service", "http://localhost:8001")
    gateway.register_service("product-service", "http://localhost:8002")
    gateway.register_service("order-service", "http://localhost:8003")
    gateway.register_service("payment-service", "http://localhost:8004")
    
    # Registrar rutas
    gateway.register_route(RouteConfig(
        path="/api/users",
        service="user-service",
        methods=["GET", "POST"],
        auth_required=True,
        rate_limit=100
    ))
    
    gateway.register_route(RouteConfig(
        path="/api/products",
        service="product-service",
        methods=["GET", "POST", "PUT", "DELETE"],
        auth_required=False,
        rate_limit=200
    ))
    
    gateway.register_route(RouteConfig(
        path="/api/orders",
        service="order-service",
        methods=["GET", "POST"],
        auth_required=True,
        rate_limit=50
    ))
    
    return gateway
```

## 4. Ejercicios Prácticos

### Ejercicio 1: Implementar Saga Pattern
```python
# ejercicio_saga_pattern.py
import asyncio
from datetime import datetime
from typing import Dict, Any

class OrderProcessingSaga:
    def __init__(self):
        self.steps = []
        self.current_step = 0
        self.status = "PENDING"
    
    def add_step(self, name: str, service: str, action: str, compensation: str, data: Dict[str, Any]):
        """Agregar paso a la saga"""
        self.steps.append({
            'name': name,
            'service': service,
            'action': action,
            'compensation': compensation,
            'data': data,
            'status': 'PENDING'
        })
    
    async def execute(self) -> bool:
        """Ejecutar la saga completa"""
        self.status = "IN_PROGRESS"
        print(f"Starting saga execution with {len(self.steps)} steps")
        
        try:
            for i, step in enumerate(self.steps):
                self.current_step = i
                step['status'] = 'IN_PROGRESS'
                
                print(f"Executing step: {step['name']}")
                
                # Simular ejecución del paso
                success = await self._execute_step(step)
                if not success:
                    print(f"Step {step['name']} failed, starting compensation")
                    await self._compensate(i)
                    return False
                
                step['status'] = 'COMPLETED'
                print(f"Step {step['name']} completed successfully")
            
            self.status = "COMPLETED"
            print("Saga completed successfully")
            return True
            
        except Exception as e:
            print(f"Saga failed: {e}")
            await self._compensate(self.current_step)
            return False
    
    async def _execute_step(self, step: Dict[str, Any]) -> bool:
        """Ejecutar un paso individual"""
        await asyncio.sleep(0.5)  # Simular latencia
        
        # Simular fallo aleatorio (20% de probabilidad)
        import random
        if random.random() < 0.2:
            print(f"Step {step['name']} failed randomly")
            return False
        
        return True
    
    async def _compensate(self, failed_step_index: int):
        """Compensar pasos fallidos"""
        self.status = "FAILED"
        print(f"Starting compensation from step {failed_step_index}")
        
        # Compensar en orden inverso
        for i in range(failed_step_index - 1, -1, -1):
            step = self.steps[i]
            if step['status'] == 'COMPLETED':
                print(f"Compensating step: {step['name']}")
                await asyncio.sleep(0.3)  # Simular compensación
                step['status'] = 'COMPENSATED'
                print(f"Step {step['name']} compensated successfully")

# Uso del ejercicio
async def main():
    # Crear saga de procesamiento de orden
    saga = OrderProcessingSaga()
    
    order_data = {
        'order_id': 'ORD-001',
        'user_id': 'USER-123',
        'items': [
            {'product_id': 'PROD-1', 'quantity': 2, 'price': 50.0},
            {'product_id': 'PROD-2', 'quantity': 1, 'price': 30.0}
        ],
        'total_amount': 130.0
    }
    
    # Agregar pasos a la saga
    saga.add_step(
        name="validate_inventory",
        service="inventory-service",
        action="validate_stock",
        compensation="release_stock",
        data=order_data
    )
    
    saga.add_step(
        name="reserve_inventory",
        service="inventory-service",
        action="reserve_stock",
        compensation="release_reservation",
        data=order_data
    )
    
    saga.add_step(
        name="process_payment",
        service="payment-service",
        action="charge_customer",
        compensation="refund_payment",
        data=order_data
    )
    
    saga.add_step(
        name="create_order",
        service="order-service",
        action="create_order",
        compensation="cancel_order",
        data=order_data
    )
    
    # Ejecutar saga
    success = await saga.execute()
    
    if success:
        print("Order processing completed successfully!")
    else:
        print("Order processing failed, all compensations applied")

if __name__ == "__main__":
    asyncio.run(main())
```

### Ejercicio 2: Service Mesh Simple
```python
# ejercicio_service_mesh.py
import asyncio
import aiohttp
import time
from typing import Dict, Any

class SimpleServiceMesh:
    def __init__(self):
        self.services = {}
        self.circuit_breakers = {}
        self.session = None
    
    async def start(self):
        """Iniciar service mesh"""
        self.session = aiohttp.ClientSession()
        print("Service mesh started")
    
    async def stop(self):
        """Detener service mesh"""
        if self.session:
            await self.session.close()
        print("Service mesh stopped")
    
    def register_service(self, name: str, url: str):
        """Registrar servicio"""
        self.services[name] = url
        self.circuit_breakers[name] = {
            'failures': 0,
            'last_failure': None,
            'state': 'CLOSED'
        }
        print(f"Service {name} registered at {url}")
    
    async def call_service(self, service_name: str, path: str, method: str = "GET", data: Dict[str, Any] = None):
        """Llamar servicio a través del mesh"""
        if service_name not in self.services:
            raise ValueError(f"Service {service_name} not registered")
        
        circuit_breaker = self.circuit_breakers[service_name]
        
        # Verificar circuit breaker
        if circuit_breaker['state'] == 'OPEN':
            if time.time() - circuit_breaker['last_failure'] > 60:  # 60 segundos de timeout
                circuit_breaker['state'] = 'HALF_OPEN'
            else:
                raise Exception(f"Circuit breaker for {service_name} is OPEN")
        
        url = f"{self.services[service_name]}{path}"
        
        try:
            async with self.session.request(
                method=method,
                url=url,
                json=data,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                
                if response.status < 400:
                    # Éxito - resetear circuit breaker
                    circuit_breaker['failures'] = 0
                    circuit_breaker['state'] = 'CLOSED'
                    return await response.json()
                else:
                    # Fallo
                    circuit_breaker['failures'] += 1
                    circuit_breaker['last_failure'] = time.time()
                    
                    if circuit_breaker['failures'] >= 5:
                        circuit_breaker['state'] = 'OPEN'
                    
                    raise Exception(f"Service {service_name} returned status {response.status}")
                    
        except Exception as e:
            # Fallo de red
            circuit_breaker['failures'] += 1
            circuit_breaker['last_failure'] = time.time()
            
            if circuit_breaker['failures'] >= 5:
                circuit_breaker['state'] = 'OPEN'
            
            raise e

# Simulación de servicios
async def mock_service(name: str, port: int):
    """Servicio mock para testing"""
    from fastapi import FastAPI
    import uvicorn
    
    app = FastAPI()
    
    @app.get("/health")
    async def health():
        return {"status": "healthy", "service": name}
    
    @app.get("/data")
    async def get_data():
        return {"data": f"Data from {name}", "timestamp": time.time()}
    
    @app.post("/process")
    async def process_data(data: Dict[str, Any]):
        # Simular procesamiento
        await asyncio.sleep(0.1)
        return {"processed": True, "service": name, "data": data}
    
    # En implementación real, usar uvicorn.run()
    print(f"Mock service {name} would run on port {port}")

# Uso del ejercicio
async def main():
    # Crear service mesh
    mesh = SimpleServiceMesh()
    await mesh.start()
    
    # Registrar servicios
    mesh.register_service("user-service", "http://localhost:8001")
    mesh.register_service("product-service", "http://localhost:8002")
    mesh.register_service("order-service", "http://localhost:8003")
    
    try:
        # Llamar servicios
        print("Calling user service...")
        result1 = await mesh.call_service("user-service", "/data")
        print(f"User service response: {result1}")
        
        print("Calling product service...")
        result2 = await mesh.call_service("product-service", "/process", method="POST", data={"test": "data"})
        print(f"Product service response: {result2}")
        
        print("Calling order service...")
        result3 = await mesh.call_service("order-service", "/data")
        print(f"Order service response: {result3}")
        
    except Exception as e:
        print(f"Error calling services: {e}")
    
    finally:
        await mesh.stop()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Arquitecturas de Microservicios Avanzadas:

### Conceptos Clave:
1. **Saga Pattern**: Transacciones distribuidas con compensación
2. **CQRS**: Separación de comandos y queries
3. **Service Mesh**: Comunicación entre servicios con resiliencia
4. **Circuit Breaker**: Patrón de resiliencia para fallos
5. **API Gateway**: Punto de entrada centralizado

### Habilidades Desarrolladas:
- Diseñar sagas complejas para transacciones distribuidas
- Implementar CQRS para separación de responsabilidades
- Crear service mesh para comunicación resiliente
- Implementar circuit breakers para manejo de fallos
- Diseñar API gateways avanzados

### Próximos Pasos:
En la siguiente clase exploraremos Sistemas Distribuidos y Escalabilidad.

---

**Navegación:**
- [← Volver al README del Módulo 7](README.md)
- [Clase 2: Sistemas Distribuidos y Escalabilidad →](clase_2_sistemas_distribuidos.md)



