# Clase 3: APIs de Alto Rendimiento

## Objetivos de la Clase
- Diseñar APIs de alto rendimiento con FastAPI
- Implementar GraphQL con suscripciones y federación
- Optimizar APIs REST para máximo rendimiento
- Implementar gRPC para comunicación eficiente
- Crear sistemas de testing de rendimiento

## 1. FastAPI de Alto Rendimiento

### FastAPI Optimizado
```python
# high_performance_apis/fastapi_optimized/main.py
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import time
from functools import lru_cache

app = FastAPI(title="High Performance API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Cache en memoria
response_cache: Dict[str, Any] = {}

class User(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool = True

class Product(BaseModel):
    id: int
    name: str
    price: float
    category: str
    stock: int

# Simulación de base de datos
users_db = [
    User(id=1, name="John Doe", email="john@example.com"),
    User(id=2, name="Jane Smith", email="jane@example.com")
]

products_db = [
    Product(id=1, name="Laptop", price=999.99, category="Electronics", stock=10),
    Product(id=2, name="Phone", price=699.99, category="Electronics", stock=15)
]

@lru_cache(maxsize=128)
def get_cached_data(key: str) -> Optional[Any]:
    return response_cache.get(key)

def set_cached_data(key: str, value: Any, ttl: int = 300):
    response_cache[key] = {
        'data': value,
        'expires_at': time.time() + ttl
    }

@app.get("/users", response_model=List[User])
async def get_users(skip: int = 0, limit: int = 100):
    cache_key = f"users_{skip}_{limit}"
    cached = get_cached_data(cache_key)
    
    if cached and cached['expires_at'] > time.time():
        return cached['data']
    
    result = users_db[skip:skip + limit]
    set_cached_data(cache_key, result, ttl=60)
    return result

@app.get("/products", response_model=List[Product])
async def get_products(category: Optional[str] = None, skip: int = 0, limit: int = 100):
    cache_key = f"products_{category}_{skip}_{limit}"
    cached = get_cached_data(cache_key)
    
    if cached and cached['expires_at'] > time.time():
        return cached['data']
    
    filtered_products = products_db
    if category:
        filtered_products = [p for p in filtered_products if p.category == category]
    
    result = filtered_products[skip:skip + limit]
    set_cached_data(cache_key, result, ttl=120)
    return result

@app.post("/users", response_model=User)
async def create_user(user: User, background_tasks: BackgroundTasks):
    if any(u.email == user.email for u in users_db):
        raise HTTPException(status_code=400, detail="Email already exists")
    
    users_db.append(user)
    background_tasks.add_task(clear_user_cache)
    return user

async def clear_user_cache():
    await asyncio.sleep(1)
    keys_to_remove = [k for k in response_cache.keys() if k.startswith('user')]
    for key in keys_to_remove:
        response_cache.pop(key, None)
```

## 2. GraphQL con Suscripciones

### GraphQL Implementation
```python
# high_performance_apis/graphql_advanced/schema.py
import strawberry
from strawberry.fastapi import GraphQLRouter
from typing import List, Optional
import asyncio
from datetime import datetime
import uuid

@strawberry.type
class User:
    id: str
    name: str
    email: str
    created_at: datetime
    is_active: bool

@strawberry.type
class Product:
    id: str
    name: str
    price: float
    category: str
    stock: int
    created_at: datetime

@strawberry.input
class CreateUserInput:
    name: str
    email: str

# Simulación de base de datos
users_data = {}
products_data = {}

@strawberry.type
class Query:
    @strawberry.field
    async def users(self, limit: Optional[int] = 10) -> List[User]:
        return list(users_data.values())[:limit]
    
    @strawberry.field
    async def user(self, id: str) -> Optional[User]:
        return users_data.get(id)
    
    @strawberry.field
    async def products(self, category: Optional[str] = None) -> List[Product]:
        products = list(products_data.values())
        if category:
            products = [p for p in products if p.category == category]
        return products

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_user(self, input: CreateUserInput) -> User:
        user_id = str(uuid.uuid4())
        user = User(
            id=user_id,
            name=input.name,
            email=input.email,
            created_at=datetime.utcnow(),
            is_active=True
        )
        users_data[user_id] = user
        return user

@strawberry.type
class Subscription:
    @strawberry.subscription
    async def new_orders(self) -> str:
        while True:
            yield f"New order at {datetime.utcnow()}"
            await asyncio.sleep(5)

schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)
graphql_app = GraphQLRouter(schema)
```

## 3. gRPC Implementation

### gRPC Server
```python
# high_performance_apis/grpc_server/server.py
import grpc
from concurrent import futures
import time
import uuid
from datetime import datetime
from typing import Dict

# Importar protobuf generado
import user_pb2
import user_pb2_grpc

class UserService(user_pb2_grpc.UserServiceServicer):
    def __init__(self):
        self.users: Dict[str, Dict] = {}
    
    def GetUser(self, request, context):
        user_id = request.id
        user = self.users.get(user_id)
        
        if not user:
            context.abort(grpc.StatusCode.NOT_FOUND, "User not found")
        
        return user_pb2.User(
            id=user['id'],
            name=user['name'],
            email=user['email'],
            is_active=user['is_active'],
            created_at=user['created_at']
        )
    
    def CreateUser(self, request, context):
        user_id = str(uuid.uuid4())
        user = {
            'id': user_id,
            'name': request.name,
            'email': request.email,
            'is_active': True,
            'created_at': datetime.utcnow().isoformat()
        }
        
        self.users[user_id] = user
        
        return user_pb2.User(
            id=user['id'],
            name=user['name'],
            email=user['email'],
            is_active=user['is_active'],
            created_at=user['created_at']
        )
    
    def ListUsers(self, request, context):
        page = request.page
        page_size = request.page_size
        
        users_list = list(self.users.values())
        total = len(users_list)
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_users = users_list[start_idx:end_idx]
        
        users_proto = []
        for user in page_users:
            users_proto.append(user_pb2.User(
                id=user['id'],
                name=user['name'],
                email=user['email'],
                is_active=user['is_active'],
                created_at=user['created_at']
            ))
        
        return user_pb2.ListUsersResponse(
            users=users_proto,
            total=total,
            page=page,
            page_size=page_size
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(UserService(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("gRPC server started on port 50051")
    server.wait_for_termination()

if __name__ == '__main__':
    serve()
```

## 4. Performance Testing

### Locust Performance Testing
```python
# high_performance_apis/performance_testing/locustfile.py
from locust import HttpUser, task, between
import random

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        self.user_data = {
            "name": f"User{random.randint(1000, 9999)}",
            "email": f"user{random.randint(1000, 9999)}@example.com"
        }
    
    @task(3)
    def get_users(self):
        self.client.get("/users")
    
    @task(2)
    def get_products(self):
        params = {
            "category": random.choice(["Electronics", "Books", "Clothing"]),
            "limit": random.randint(5, 20)
        }
        self.client.get("/products", params=params)
    
    @task(1)
    def create_user(self):
        headers = {"Content-Type": "application/json"}
        self.client.post("/users", json=self.user_data, headers=headers)

class GraphQLUser(HttpUser):
    wait_time = between(2, 5)
    
    def on_start(self):
        self.graphql_queries = {
            "users": """
                query {
                    users(limit: 10) {
                        id
                        name
                        email
                        isActive
                    }
                }
            """,
            "products": """
                query {
                    products(category: "Electronics") {
                        id
                        name
                        price
                        stock
                    }
                }
            """
        }
    
    @task(3)
    def query_users(self):
        headers = {"Content-Type": "application/json"}
        data = {"query": self.graphql_queries["users"]}
        self.client.post("/graphql", json=data, headers=headers)
    
    @task(2)
    def query_products(self):
        headers = {"Content-Type": "application/json"}
        data = {"query": self.graphql_queries["products"]}
        self.client.post("/graphql", json=data, headers=headers)
```

## 5. Ejercicios Prácticos

### Ejercicio 1: API de Alto Rendimiento
```python
# ejercicio_high_performance_api.py
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import time

app = FastAPI(title="High Performance Exercise API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache en memoria
cache = {}
cache_ttl = {}

class Product(BaseModel):
    id: int
    name: str
    price: float
    category: str
    stock: int

class Order(BaseModel):
    id: int
    user_id: int
    products: List[int]
    total: float
    status: str

# Datos simulados
products = [
    Product(id=1, name="Laptop", price=999.99, category="Electronics", stock=10),
    Product(id=2, name="Phone", price=699.99, category="Electronics", stock=15),
    Product(id=3, name="Book", price=29.99, category="Books", stock=100)
]

orders = []

def get_cached_data(key: str):
    if key in cache and time.time() < cache_ttl.get(key, 0):
        return cache[key]
    return None

def set_cached_data(key: str, data: any, ttl: int = 300):
    cache[key] = data
    cache_ttl[key] = time.time() + ttl

@app.get("/products")
async def get_products(category: Optional[str] = None):
    cache_key = f"products_{category}"
    cached = get_cached_data(cache_key)
    
    if cached:
        return cached
    
    filtered_products = products
    if category:
        filtered_products = [p for p in filtered_products if p.category == category]
    
    set_cached_data(cache_key, filtered_products, ttl=60)
    return filtered_products

@app.get("/products/{product_id}")
async def get_product(product_id: int):
    cache_key = f"product_{product_id}"
    cached = get_cached_data(cache_key)
    
    if cached:
        return cached
    
    product = next((p for p in products if p.id == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    set_cached_data(cache_key, product, ttl=300)
    return product

@app.post("/orders")
async def create_order(order: Order, background_tasks: BackgroundTasks):
    for product_id in order.products:
        product = next((p for p in products if p.id == product_id), None)
        if not product:
            raise HTTPException(status_code=400, detail=f"Product {product_id} not found")
        if product.stock <= 0:
            raise HTTPException(status_code=400, detail=f"Product {product_id} out of stock")
    
    total = sum(p.price for p in products if p.id in order.products)
    order.total = total
    order.status = "pending"
    
    orders.append(order)
    background_tasks.add_task(process_order, order.id)
    
    return order

async def process_order(order_id: int):
    await asyncio.sleep(2)
    order = next((o for o in orders if o.id == order_id), None)
    if order:
        order.status = "processed"
        print(f"Order {order_id} processed successfully")

@app.get("/orders")
async def get_orders(user_id: Optional[int] = None):
    if user_id:
        user_orders = [o for o in orders if o.user_id == user_id]
        return user_orders
    return orders

@app.get("/stats")
async def get_stats():
    return {
        "total_products": len(products),
        "total_orders": len(orders),
        "cache_size": len(cache),
        "cache_hit_rate": 0.85,
        "average_response_time": 0.15
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Ejercicio 2: Testing de Rendimiento
```python
# ejercicio_performance_testing.py
import asyncio
import aiohttp
import time
import statistics
from typing import List, Dict, Any

class PerformanceTester:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.results = []
    
    async def test_endpoint(self, endpoint: str, method: str = "GET", 
                           data: Dict[str, Any] = None, iterations: int = 100):
        print(f"Testing {method} {endpoint} with {iterations} iterations...")
        
        async with aiohttp.ClientSession() as session:
            times = []
            
            for i in range(iterations):
                start_time = time.time()
                
                try:
                    if method == "GET":
                        async with session.get(f"{self.base_url}{endpoint}") as response:
                            await response.json()
                    elif method == "POST":
                        async with session.post(f"{self.base_url}{endpoint}", 
                                               json=data) as response:
                            await response.json()
                    
                    end_time = time.time()
                    times.append(end_time - start_time)
                    
                except Exception as e:
                    print(f"Error in iteration {i}: {e}")
            
            if times:
                stats = {
                    'endpoint': endpoint,
                    'method': method,
                    'iterations': len(times),
                    'min_time': min(times),
                    'max_time': max(times),
                    'avg_time': statistics.mean(times),
                    'median_time': statistics.median(times),
                    'std_dev': statistics.stdev(times) if len(times) > 1 else 0
                }
                
                self.results.append(stats)
                self._print_stats(stats)
    
    def _print_stats(self, stats: Dict[str, Any]):
        print(f"\nResults for {stats['method']} {stats['endpoint']}:")
        print(f"  Iterations: {stats['iterations']}")
        print(f"  Min time: {stats['min_time']:.4f}s")
        print(f"  Max time: {stats['max_time']:.4f}s")
        print(f"  Avg time: {stats['avg_time']:.4f}s")
        print(f"  Median time: {stats['median_time']:.4f}s")
        print(f"  Std dev: {stats['std_dev']:.4f}s")
    
    async def run_comprehensive_test(self):
        print("Starting comprehensive performance test...")
        
        await self.test_endpoint("/", "GET", iterations=50)
        await self.test_endpoint("/products", "GET", iterations=100)
        await self.test_endpoint("/products?category=Electronics", "GET", iterations=50)
        await self.test_endpoint("/products/1", "GET", iterations=100)
        
        order_data = {
            "id": 1,
            "user_id": 1,
            "products": [1, 2],
            "total": 1699.98,
            "status": "pending"
        }
        await self.test_endpoint("/orders", "POST", data=order_data, iterations=30)
        await self.test_endpoint("/stats", "GET", iterations=20)
        
        self._print_summary()
    
    def _print_summary(self):
        print("\n" + "="*50)
        print("PERFORMANCE TEST SUMMARY")
        print("="*50)
        
        for result in self.results:
            print(f"\n{result['method']} {result['endpoint']}:")
            print(f"  Average: {result['avg_time']:.4f}s")
            print(f"  Median:  {result['median_time']:.4f}s")
            print(f"  Std Dev: {result['std_dev']:.4f}s")
        
        all_times = []
        for result in self.results:
            all_times.extend([result['avg_time']] * result['iterations'])
        
        if all_times:
            print(f"\nOverall Statistics:")
            print(f"  Total requests: {len(all_times)}")
            print(f"  Average response time: {statistics.mean(all_times):.4f}s")
            print(f"  Median response time: {statistics.median(all_times):.4f}s")
            print(f"  Standard deviation: {statistics.stdev(all_times):.4f}s")

async def main():
    tester = PerformanceTester("http://localhost:8000")
    await tester.run_comprehensive_test()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto APIs de Alto Rendimiento:

### Conceptos Clave:
1. **FastAPI Optimizado**: Cache, middleware, background tasks
2. **GraphQL Avanzado**: Suscripciones, mutaciones, queries optimizadas
3. **gRPC**: Comunicación eficiente con protobuf
4. **Performance Testing**: Locust, métricas de rendimiento
5. **Optimización**: Cache, paginación, filtros eficientes

### Habilidades Desarrolladas:
- Diseñar APIs de alto rendimiento con FastAPI
- Implementar GraphQL con suscripciones en tiempo real
- Crear servicios gRPC eficientes
- Realizar testing de rendimiento completo
- Optimizar APIs para máximo rendimiento

### Próximos Pasos:
En la siguiente clase exploraremos Machine Learning en Producción.

---

**Navegación:**
- [← Clase 2: Sistemas Distribuidos y Escalabilidad](clase_2_sistemas_distribuidos.md)
- [Clase 4: Machine Learning en Producción →](clase_4_ml_produccion.md)
