# Clase 3: APIs de Alto Rendimiento

## Descripción de la Clase

En esta clase exploraremos APIs de alto rendimiento capaces de manejar millones de requests por segundo, incluyendo APIs asíncronas de alta concurrencia, GraphQL avanzado, gRPC y sistemas de load balancing y auto-scaling.

## Objetivos de Aprendizaje

- Crear APIs asíncronas de alta concurrencia
- Implementar GraphQL avanzado y optimización
- Aplicar gRPC y protocol buffers
- Diseñar sistemas de load balancing y auto-scaling

## Contenido Teórico

### 1. APIs Asíncronas de Alta Concurrencia

#### Patrones de Concurrencia
- **Async/Await**: Programación asíncrona nativa
- **Thread Pools**: Pools de hilos para operaciones bloqueantes
- **Process Pools**: Pools de procesos para CPU intensivo
- **Event Loop**: Bucle de eventos para I/O no bloqueante

#### Optimizaciones de Rendimiento
- **Connection Pooling**: Reutilizar conexiones
- **Request Batching**: Agrupar requests
- **Response Caching**: Cachear respuestas
- **Compression**: Comprimir datos

### 2. GraphQL Avanzado y Optimización

#### Características Avanzadas
- **Subscriptions**: Actualizaciones en tiempo real
- **Fragments**: Reutilización de queries
- **Directives**: Lógica condicional
- **Introspection**: Auto-documentación

#### Optimizaciones
- **DataLoader**: Batching y caching
- **Query Complexity**: Limitar complejidad
- **Depth Limiting**: Limitar profundidad
- **Field Selection**: Selección inteligente

### 3. gRPC y Protocol Buffers

#### Ventajas de gRPC
- **Performance**: Más rápido que REST
- **Type Safety**: Tipos fuertemente tipados
- **Bidirectional Streaming**: Comunicación bidireccional
- **Code Generation**: Generación automática de código

#### Protocol Buffers
- **Schema Definition**: Definir estructura de datos
- **Versioning**: Control de versiones
- **Backward Compatibility**: Compatibilidad hacia atrás
- **Efficiency**: Serialización eficiente

## Implementación Práctica

### Patrón 1: API Asíncrona de Alta Concurrencia

```python
import asyncio
import aiohttp
import uvicorn
from fastapi import FastAPI, BackgroundTasks
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import time
import json

class HighPerformanceAPI:
    """API de alto rendimiento con múltiples patrones de concurrencia"""
    
    def __init__(self):
        self.app = FastAPI(title="High Performance API")
        self.thread_pool = ThreadPoolExecutor(max_workers=20)
        self.process_pool = ProcessPoolExecutor(max_workers=4)
        self.connection_pool = {}
        self.setup_routes()
        
    def setup_routes(self):
        """Configura las rutas de la API"""
        
        @self.app.get("/async-operation")
        async def async_operation():
            """Operación asíncrona pura"""
            await asyncio.sleep(0.1)  # Simular I/O
            return {"status": "completed", "type": "async"}
            
        @self.app.get("/thread-pool")
        async def thread_pool_operation():
            """Operación usando thread pool"""
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.thread_pool, 
                self.cpu_intensive_task
            )
            return {"status": "completed", "type": "thread_pool", "result": result}
            
        @self.app.get("/process-pool")
        async def process_pool_operation():
            """Operación usando process pool"""
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.process_pool,
                self.heavy_computation
            )
            return {"status": "completed", "type": "process_pool", "result": result}
            
        @self.app.post("/batch-request")
        async def batch_request(requests: list):
            """Procesa múltiples requests en lote"""
            tasks = [self.process_single_request(req) for req in requests]
            results = await asyncio.gather(*tasks)
            return {"results": results}
            
        @self.app.get("/cached-data")
        async def cached_data():
            """Retorna datos cacheados"""
            cache_key = "expensive_data"
            if cache_key not in self.connection_pool:
                # Simular operación costosa
                await asyncio.sleep(1)
                self.connection_pool[cache_key] = {
                    "data": "expensive_data",
                    "timestamp": time.time()
                }
            return self.connection_pool[cache_key]
            
    def cpu_intensive_task(self):
        """Tarea intensiva de CPU para thread pool"""
        time.sleep(0.1)  # Simular procesamiento
        return "thread_pool_result"
        
    def heavy_computation(self):
        """Computación pesada para process pool"""
        time.sleep(0.1)  # Simular computación
        return "process_pool_result"
        
    async def process_single_request(self, request):
        """Procesa un request individual"""
        await asyncio.sleep(0.05)  # Simular procesamiento
        return {"processed": request, "timestamp": time.time()}
        
    def run(self, host="0.0.0.0", port=8000):
        """Ejecuta la API"""
        uvicorn.run(self.app, host=host, port=port)
```

### Patrón 2: GraphQL Avanzado

```python
import strawberry
from typing import List, Optional
import asyncio

@strawberry.type
class User:
    """Tipo de usuario para GraphQL"""
    id: str
    name: str
    email: str
    orders: List['Order']
    
@strawberry.type
class Order:
    """Tipo de orden para GraphQL"""
    id: str
    user_id: str
    amount: float
    status: str
    items: List['OrderItem']
    
@strawberry.type
class OrderItem:
    """Tipo de item de orden para GraphQL"""
    id: str
    product_id: str
    quantity: int
    price: float

@strawberry.type
class Query:
    """Queries de GraphQL"""
    
    @strawberry.field
    async def user(self, id: str) -> Optional[User]:
        """Obtiene un usuario por ID"""
        # Simular delay de base de datos
        await asyncio.sleep(0.1)
        return User(
            id=id,
            name=f"User {id}",
            email=f"user{id}@example.com",
            orders=[]
        )
        
    @strawberry.field
    async def users(self, limit: int = 10) -> List[User]:
        """Obtiene lista de usuarios"""
        await asyncio.sleep(0.1)
        return [
            User(
                id=str(i),
                name=f"User {i}",
                email=f"user{i}@example.com",
                orders=[]
            )
            for i in range(limit)
        ]
        
    @strawberry.field
    async def orders_by_user(self, user_id: str) -> List[Order]:
        """Obtiene órdenes de un usuario"""
        await asyncio.sleep(0.1)
        return [
            Order(
                id=f"order_{i}",
                user_id=user_id,
                amount=100.0 * i,
                status="completed",
                items=[]
            )
            for i in range(3)
        ]

@strawberry.type
class Mutation:
    """Mutations de GraphQL"""
    
    @strawberry.mutation
    async def create_user(self, name: str, email: str) -> User:
        """Crea un nuevo usuario"""
        await asyncio.sleep(0.1)
        user_id = str(int(time.time()))
        return User(
            id=user_id,
            name=name,
            email=email,
            orders=[]
        )
        
    @strawberry.mutation
    async def create_order(self, user_id: str, amount: float) -> Order:
        """Crea una nueva orden"""
        await asyncio.sleep(0.1)
        order_id = str(int(time.time()))
        return Order(
            id=order_id,
            user_id=user_id,
            amount=amount,
            status="created",
            items=[]
        )

@strawberry.type
class Subscription:
    """Subscriptions de GraphQL"""
    
    @strawberry.subscription
    async def user_updates(self, user_id: str):
        """Suscribe a actualizaciones de usuario"""
        while True:
            await asyncio.sleep(5)
            yield User(
                id=user_id,
                name=f"Updated User {user_id}",
                email=f"user{user_id}@example.com",
                orders=[]
            )

# Crear schema
schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)
```

### Patrón 3: gRPC Server

```python
import grpc
import time
from concurrent import futures
import user_service_pb2
import user_service_pb2_grpc

class UserServiceServicer(user_service_pb2_grpc.UserServiceServicer):
    """Servidor gRPC para servicio de usuarios"""
    
    def __init__(self):
        self.users = {}
        
    def CreateUser(self, request, context):
        """Crea un nuevo usuario"""
        user_id = str(int(time.time()))
        user = user_service_pb2.User(
            id=user_id,
            name=request.name,
            email=request.email
        )
        self.users[user_id] = user
        return user
        
    def GetUser(self, request, context):
        """Obtiene un usuario por ID"""
        user_id = request.id
        if user_id in self.users:
            return self.users[user_id]
        context.abort(grpc.StatusCode.NOT_FOUND, "User not found")
        
    def ListUsers(self, request, context):
        """Lista usuarios con paginación"""
        start = request.page * request.page_size
        end = start + request.page_size
        user_list = list(self.users.values())[start:end]
        
        return user_service_pb2.UserList(users=user_list)
        
    def UpdateUser(self, request, context):
        """Actualiza un usuario"""
        user_id = request.id
        if user_id not in self.users:
            context.abort(grpc.StatusCode.NOT_FOUND, "User not found")
            
        user = self.users[user_id]
        if request.HasField('name'):
            user.name = request.name
        if request.HasField('email'):
            user.email = request.email
            
        return user
        
    def DeleteUser(self, request, context):
        """Elimina un usuario"""
        user_id = request.id
        if user_id not in self.users:
            context.abort(grpc.StatusCode.NOT_FOUND, "User not found")
            
        del self.users[user_id]
        return user_service_pb2.Empty()

def serve():
    """Ejecuta el servidor gRPC"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_service_pb2_grpc.add_UserServiceServicer_to_server(
        UserServiceServicer(), server
    )
    server.add_insecure_port('[::]:50051')
    server.start()
    print("gRPC server started on port 50051")
    server.wait_for_termination()

if __name__ == '__main__':
    serve()
```

### Patrón 4: Load Balancer y Auto-Scaling

```python
class LoadBalancer:
    """Load balancer con múltiples estrategias"""
    
    def __init__(self):
        self.servers = []
        self.current_index = 0
        self.server_weights = {}
        self.health_checks = {}
        
    def add_server(self, server: str, weight: int = 1):
        """Añade un servidor al load balancer"""
        self.servers.append(server)
        self.server_weights[server] = weight
        self.health_checks[server] = True
        
    def remove_server(self, server: str):
        """Remueve un servidor del load balancer"""
        if server in self.servers:
            self.servers.remove(server)
            del self.server_weights[server]
            del self.health_checks[server]
            
    def round_robin(self) -> str:
        """Selección round-robin"""
        if not self.servers:
            raise Exception("No servers available")
            
        server = self.servers[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.servers)
        return server
        
    def weighted_round_robin(self) -> str:
        """Selección weighted round-robin"""
        if not self.servers:
            raise Exception("No servers available")
            
        # Implementación simplificada
        return self.round_robin()
        
    def least_connections(self) -> str:
        """Selección por menor número de conexiones"""
        if not self.servers:
            raise Exception("No servers available")
            
        # Simular conteo de conexiones
        return min(self.servers, key=lambda s: hash(s) % 100)
        
    def health_check(self, server: str) -> bool:
        """Verifica la salud de un servidor"""
        # Simular health check
        return self.health_checks.get(server, False)
        
    def get_healthy_servers(self) -> List[str]:
        """Obtiene servidores saludables"""
        return [s for s in self.servers if self.health_check(s)]

class AutoScaler:
    """Auto-scaler basado en métricas"""
    
    def __init__(self, load_balancer: LoadBalancer):
        self.load_balancer = load_balancer
        self.metrics = {}
        self.scaling_rules = []
        
    def add_scaling_rule(self, metric_name: str, threshold: float, action: str):
        """Añade una regla de escalado"""
        rule = {
            'metric_name': metric_name,
            'threshold': threshold,
            'action': action
        }
        self.scaling_rules.append(rule)
        
    def record_metric(self, metric_name: str, value: float):
        """Registra una métrica"""
        if metric_name not in self.metrics:
            self.metrics[metric_name] = []
        self.metrics[metric_name].append(value)
        
        # Mantener solo los últimos 100 valores
        if len(self.metrics[metric_name]) > 100:
            self.metrics[metric_name].pop(0)
            
    def check_scaling(self):
        """Verifica si se debe escalar"""
        for rule in self.scaling_rules:
            metric_name = rule['metric_name']
            threshold = rule['threshold']
            action = rule['action']
            
            if metric_name in self.metrics:
                current_value = self.metrics[metric_name][-1]
                
                if current_value > threshold:
                    self.execute_scaling_action(action)
                    
    def execute_scaling_action(self, action: str):
        """Ejecuta una acción de escalado"""
        if action == 'scale_up':
            self.scale_up()
        elif action == 'scale_down':
            self.scale_down()
            
    def scale_up(self):
        """Escala hacia arriba"""
        new_server = f"server_{len(self.load_balancer.servers)}"
        self.load_balancer.add_server(new_server)
        print(f"Scaled up: added {new_server}")
        
    def scale_down(self):
        """Escala hacia abajo"""
        if len(self.load_balancer.servers) > 1:
            server_to_remove = self.load_balancer.servers[-1]
            self.load_balancer.remove_server(server_to_remove)
            print(f"Scaled down: removed {server_to_remove}")
```

## Ejercicios Prácticos

### Ejercicio 1: API de Alta Concurrencia

```python
# ejercicio_api_alta_concurrencia.py
"""
Ejercicio: Implementar una API de alta concurrencia con:
- Múltiples patrones de concurrencia
- Connection pooling
- Request batching
- Response caching
"""

class HighConcurrencyAPI:
    """API de alta concurrencia completa"""
    
    def __init__(self):
        self.app = FastAPI()
        self.cache = {}
        self.connection_pool = {}
        self.setup_routes()
        
    def setup_routes(self):
        @self.app.get("/concurrent-operation")
        async def concurrent_operation():
            """Operación concurrente usando múltiples patrones"""
            # Crear múltiples tareas concurrentes
            tasks = [
                self.async_task(i) for i in range(10)
            ]
            results = await asyncio.gather(*tasks)
            return {"results": results}
            
    async def async_task(self, task_id: int):
        """Tarea asíncrona individual"""
        await asyncio.sleep(0.1)
        return {"task_id": task_id, "completed": True}
```

### Ejercicio 2: Sistema de Load Balancing Avanzado

```python
# ejercicio_load_balancing_avanzado.py
"""
Ejercicio: Implementar un sistema de load balancing avanzado con:
- Múltiples estrategias de selección
- Health checks automáticos
- Auto-scaling basado en métricas
- Failover automático
"""

class AdvancedLoadBalancer:
    """Load balancer avanzado con auto-scaling"""
    
    def __init__(self):
        self.servers = []
        self.strategies = {
            'round_robin': self.round_robin,
            'least_connections': self.least_connections,
            'weighted': self.weighted_round_robin
        }
        self.current_strategy = 'round_robin'
        
    def set_strategy(self, strategy_name: str):
        """Cambia la estrategia de load balancing"""
        if strategy_name in self.strategies:
            self.current_strategy = strategy_name
            
    def select_server(self) -> str:
        """Selecciona un servidor usando la estrategia actual"""
        strategy = self.strategies[self.current_strategy]
        return strategy()
```

## Resumen de la Clase

En esta clase hemos explorado:

1. **APIs Asíncronas**: Patrones de concurrencia para alto rendimiento
2. **GraphQL Avanzado**: Optimizaciones y características avanzadas
3. **gRPC**: Comunicación de alto rendimiento con protocol buffers
4. **Load Balancing**: Estrategias de distribución de carga y auto-scaling

## Navegación

- **Anterior**: [Clase 2: Sistemas de Eventos y Mensajería](clase_2_sistemas_eventos.md)
- **Siguiente**: [Clase 4: Bases de Datos Distribuidas](clase_4_bases_datos_distribuidas.md)
- **Inicio**: [README Principal](../../README.md)

## Próximos Pasos

En la siguiente clase exploraremos bases de datos distribuidas, incluyendo sharding y particionamiento avanzado, replicación multi-región, consistencia eventual y migración de esquemas en producción.
