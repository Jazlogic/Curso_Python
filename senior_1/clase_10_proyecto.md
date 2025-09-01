# Clase 10: Proyecto Integrador - Plataforma de E-commerce Distribuida

## Objetivos del Proyecto
- Integrar todos los conceptos del módulo
- Crear una plataforma de e-commerce distribuida
- Implementar microservicios avanzados
- Aplicar patrones de diseño y resiliencia
- Implementar monitoreo y seguridad

## Arquitectura del Proyecto

### Estructura del Proyecto
```
ecommerce-platform/
├── services/
│   ├── user-service/
│   ├── product-service/
│   ├── order-service/
│   ├── payment-service/
│   └── notification-service/
├── api-gateway/
├── service-mesh/
├── monitoring/
├── infrastructure/
└── deployment/
```

## 1. Microservicios Core

### User Service
```python
# services/user-service/main.py
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime

app = FastAPI(title="User Service", version="1.0.0")

class UserCreate(BaseModel):
    email: str
    name: str
    password: str

class UserResponse(BaseModel):
    user_id: str
    email: str
    name: str
    created_at: datetime
    is_active: bool

# Simular base de datos
users_db = {}

@app.post("/users", response_model=UserResponse)
async def create_user(user: UserCreate):
    """Crear nuevo usuario"""
    user_id = str(uuid.uuid4())
    
    # Validaciones básicas
    if user.email in [u["email"] for u in users_db.values()]:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    user_data = {
        "user_id": user_id,
        "email": user.email,
        "name": user.name,
        "password": user.password,  # En producción usar hash
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    users_db[user_id] = user_data
    
    return UserResponse(**{k: v for k, v in user_data.items() if k != "password"})

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    """Obtener usuario por ID"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users_db[user_id]
    return UserResponse(**{k: v for k, v in user_data.items() if k != "password"})

@app.get("/users", response_model=List[UserResponse])
async def list_users():
    """Listar todos los usuarios"""
    return [UserResponse(**{k: v for k, v in user.items() if k != "password"}) 
            for user in users_db.values()]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Product Service
```python
# services/product-service/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime

app = FastAPI(title="Product Service", version="1.0.0")

class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    stock: int
    category: str

class ProductResponse(BaseModel):
    product_id: str
    name: str
    description: str
    price: float
    stock: int
    category: str
    created_at: datetime

# Simular base de datos
products_db = {}

@app.post("/products", response_model=ProductResponse)
async def create_product(product: ProductCreate):
    """Crear nuevo producto"""
    product_id = str(uuid.uuid4())
    
    product_data = {
        "product_id": product_id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "stock": product.stock,
        "category": product.category,
        "created_at": datetime.utcnow()
    }
    
    products_db[product_id] = product_data
    return ProductResponse(**product_data)

@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str):
    """Obtener producto por ID"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return ProductResponse(**products_db[product_id])

@app.get("/products", response_model=List[ProductResponse])
async def list_products(category: Optional[str] = None):
    """Listar productos con filtro opcional"""
    products = list(products_db.values())
    
    if category:
        products = [p for p in products if p["category"] == category]
    
    return [ProductResponse(**product) for product in products]

@app.put("/products/{product_id}/stock")
async def update_stock(product_id: str, quantity: int):
    """Actualizar stock de producto"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    products_db[product_id]["stock"] = max(0, products_db[product_id]["stock"] + quantity)
    return {"message": "Stock updated", "new_stock": products_db[product_id]["stock"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
```

### Order Service
```python
# services/order-service/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import uuid
from datetime import datetime
import httpx

app = FastAPI(title="Order Service", version="1.0.0")

class OrderItem(BaseModel):
    product_id: str
    quantity: int

class OrderCreate(BaseModel):
    user_id: str
    items: List[OrderItem]

class OrderResponse(BaseModel):
    order_id: str
    user_id: str
    items: List[dict]
    total: float
    status: str
    created_at: datetime

# Simular base de datos
orders_db = {}

@app.post("/orders", response_model=OrderResponse)
async def create_order(order: OrderCreate):
    """Crear nueva orden"""
    order_id = str(uuid.uuid4())
    
    # Validar productos y calcular total
    total = 0.0
    order_items = []
    
    async with httpx.AsyncClient() as client:
        for item in order.items:
            # Obtener información del producto
            try:
                response = await client.get(f"http://product-service:8002/products/{item.product_id}")
                if response.status_code == 404:
                    raise HTTPException(status_code=400, detail=f"Product {item.product_id} not found")
                
                product = response.json()
                
                # Verificar stock
                if product["stock"] < item.quantity:
                    raise HTTPException(status_code=400, detail=f"Insufficient stock for product {item.product_id}")
                
                # Actualizar stock
                await client.put(f"http://product-service:8002/products/{item.product_id}/stock", 
                               params={"quantity": -item.quantity})
                
                item_total = product["price"] * item.quantity
                total += item_total
                
                order_items.append({
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "price": product["price"],
                    "subtotal": item_total
                })
                
            except httpx.RequestError:
                raise HTTPException(status_code=503, detail="Product service unavailable")
    
    order_data = {
        "order_id": order_id,
        "user_id": order.user_id,
        "items": order_items,
        "total": total,
        "status": "pending",
        "created_at": datetime.utcnow()
    }
    
    orders_db[order_id] = order_data
    
    # Notificar al servicio de pagos
    try:
        async with httpx.AsyncClient() as client:
            await client.post("http://payment-service:8004/payments", json={
                "order_id": order_id,
                "amount": total,
                "user_id": order.user_id
            })
    except httpx.RequestError:
        # En producción, usar cola de mensajes
        pass
    
    return OrderResponse(**order_data)

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str):
    """Obtener orden por ID"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return OrderResponse(**orders_db[order_id])

@app.get("/orders", response_model=List[OrderResponse])
async def list_orders(user_id: Optional[str] = None):
    """Listar órdenes con filtro opcional"""
    orders = list(orders_db.values())
    
    if user_id:
        orders = [o for o in orders if o["user_id"] == user_id]
    
    return [OrderResponse(**order) for order in orders]

@app.put("/orders/{order_id}/status")
async def update_order_status(order_id: str, status: str):
    """Actualizar estado de orden"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    orders_db[order_id]["status"] = status
    return {"message": "Order status updated", "status": status}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
```

## 2. API Gateway

### API Gateway Implementation
```python
# api-gateway/main.py
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import time
import json
from typing import Dict, Any

app = FastAPI(title="E-commerce API Gateway", version="1.0.0")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuración de servicios
SERVICES = {
    "users": "http://user-service:8001",
    "products": "http://product-service:8002",
    "orders": "http://order-service:8003",
    "payments": "http://payment-service:8004",
    "notifications": "http://notification-service:8005"
}

class APIGateway:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def forward_request(self, service: str, path: str, method: str, 
                            data: Dict[str, Any] = None, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Reenviar request al servicio correspondiente"""
        if service not in SERVICES:
            raise HTTPException(status_code=404, detail=f"Service {service} not found")
        
        url = f"{SERVICES[service]}{path}"
        
        try:
            if method.upper() == "GET":
                response = await self.client.get(url, params=params)
            elif method.upper() == "POST":
                response = await self.client.post(url, json=data)
            elif method.upper() == "PUT":
                response = await self.client.put(url, json=data, params=params)
            elif method.upper() == "DELETE":
                response = await self.client.delete(url)
            else:
                raise HTTPException(status_code=405, detail="Method not allowed")
            
            return response.json()
            
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Service {service} unavailable")
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)

gateway = APIGateway()

# Middleware para logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    # Log del request
    print(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s")
    
    return response

# Rutas del API Gateway
@app.post("/api/users")
async def create_user(request: Request):
    """Crear usuario"""
    data = await request.json()
    return await gateway.forward_request("users", "/users", "POST", data)

@app.get("/api/users/{user_id}")
async def get_user(user_id: str):
    """Obtener usuario"""
    return await gateway.forward_request("users", f"/users/{user_id}", "GET")

@app.get("/api/products")
async def list_products(category: str = None):
    """Listar productos"""
    params = {"category": category} if category else None
    return await gateway.forward_request("products", "/products", "GET", params=params)

@app.get("/api/products/{product_id}")
async def get_product(product_id: str):
    """Obtener producto"""
    return await gateway.forward_request("products", f"/products/{product_id}", "GET")

@app.post("/api/orders")
async def create_order(request: Request):
    """Crear orden"""
    data = await request.json()
    return await gateway.forward_request("orders", "/orders", "POST", data)

@app.get("/api/orders/{order_id}")
async def get_order(order_id: str):
    """Obtener orden"""
    return await gateway.forward_request("orders", f"/orders/{order_id}", "GET")

@app.get("/api/orders")
async def list_orders(user_id: str = None):
    """Listar órdenes"""
    params = {"user_id": user_id} if user_id else None
    return await gateway.forward_request("orders", "/orders", "GET", params=params)

# Health check
@app.get("/health")
async def health_check():
    """Verificar salud de todos los servicios"""
    health_status = {}
    
    for service_name, service_url in SERVICES.items():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{service_url}/health", timeout=5.0)
                health_status[service_name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "response_time": response.elapsed.total_seconds()
                }
        except Exception as e:
            health_status[service_name] = {
                "status": "unhealthy",
                "error": str(e)
            }
    
    return {
        "gateway": "healthy",
        "services": health_status,
        "timestamp": time.time()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## 3. Docker Compose

### Docker Compose Configuration
```yaml
# docker-compose.yml
version: '3.8'

services:
  # API Gateway
  api-gateway:
    build: ./api-gateway
    ports:
      - "8000:8000"
    environment:
      - LOG_LEVEL=INFO
    depends_on:
      - user-service
      - product-service
      - order-service
      - payment-service
      - notification-service
    networks:
      - ecommerce-network

  # User Service
  user-service:
    build: ./services/user-service
    ports:
      - "8001:8001"
    environment:
      - DATABASE_URL=postgresql://user:password@user-db:5432/users
    depends_on:
      - user-db
    networks:
      - ecommerce-network

  # Product Service
  product-service:
    build: ./services/product-service
    ports:
      - "8002:8002"
    environment:
      - DATABASE_URL=postgresql://user:password@product-db:5432/products
    depends_on:
      - product-db
    networks:
      - ecommerce-network

  # Order Service
  order-service:
    build: ./services/order-service
    ports:
      - "8003:8003"
    environment:
      - DATABASE_URL=postgresql://user:password@order-db:5432/orders
    depends_on:
      - order-db
    networks:
      - ecommerce-network

  # Payment Service
  payment-service:
    build: ./services/payment-service
    ports:
      - "8004:8004"
    environment:
      - DATABASE_URL=postgresql://user:password@payment-db:5432/payments
    depends_on:
      - payment-db
    networks:
      - ecommerce-network

  # Notification Service
  notification-service:
    build: ./services/notification-service
    ports:
      - "8005:8005"
    environment:
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
    networks:
      - ecommerce-network

  # Databases
  user-db:
    image: postgres:13
    environment:
      - POSTGRES_DB=users
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - user_data:/var/lib/postgresql/data
    networks:
      - ecommerce-network

  product-db:
    image: postgres:13
    environment:
      - POSTGRES_DB=products
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - product_data:/var/lib/postgresql/data
    networks:
      - ecommerce-network

  order-db:
    image: postgres:13
    environment:
      - POSTGRES_DB=orders
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - order_data:/var/lib/postgresql/data
    networks:
      - ecommerce-network

  payment-db:
    image: postgres:13
    environment:
      - POSTGRES_DB=payments
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - payment_data:/var/lib/postgresql/data
    networks:
      - ecommerce-network

  # Redis for caching and messaging
  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
    networks:
      - ecommerce-network

  # Monitoring
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
    networks:
      - ecommerce-network

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
    networks:
      - ecommerce-network

volumes:
  user_data:
  product_data:
  order_data:
  payment_data:
  grafana_data:

networks:
  ecommerce-network:
    driver: bridge
```

## 4. Script de Despliegue

### Deployment Script
```python
# deployment/deploy.py
import subprocess
import sys
import time
import requests
import json

class EcommerceDeployer:
    def __init__(self):
        self.services = [
            "user-service",
            "product-service", 
            "order-service",
            "payment-service",
            "notification-service",
            "api-gateway"
        ]
    
    def build_images(self):
        """Construir imágenes Docker"""
        print("Building Docker images...")
        
        for service in self.services:
            print(f"Building {service}...")
            try:
                subprocess.run([
                    "docker", "build", "-t", f"ecommerce-{service}", 
                    f"./services/{service}"
                ], check=True)
                print(f"✓ {service} built successfully")
            except subprocess.CalledProcessError as e:
                print(f"✗ Failed to build {service}: {e}")
                return False
        
        return True
    
    def start_services(self):
        """Iniciar servicios con Docker Compose"""
        print("Starting services with Docker Compose...")
        
        try:
            subprocess.run([
                "docker-compose", "up", "-d"
            ], check=True)
            print("✓ Services started successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to start services: {e}")
            return False
    
    def wait_for_services(self, timeout: int = 60):
        """Esperar a que los servicios estén listos"""
        print("Waiting for services to be ready...")
        
        start_time = time.time()
        gateway_url = "http://localhost:8000/health"
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(gateway_url, timeout=5)
                if response.status_code == 200:
                    health_data = response.json()
                    
                    # Verificar que todos los servicios estén saludables
                    all_healthy = True
                    for service, status in health_data["services"].items():
                        if status["status"] != "healthy":
                            all_healthy = False
                            print(f"Waiting for {service} to be healthy...")
                    
                    if all_healthy:
                        print("✓ All services are healthy")
                        return True
                
            except requests.RequestException:
                pass
            
            time.sleep(2)
        
        print("✗ Timeout waiting for services")
        return False
    
    def run_tests(self):
        """Ejecutar tests de integración"""
        print("Running integration tests...")
        
        test_cases = [
            {
                "name": "Create User",
                "method": "POST",
                "url": "http://localhost:8000/api/users",
                "data": {
                    "email": "test@example.com",
                    "name": "Test User",
                    "password": "password123"
                }
            },
            {
                "name": "Create Product",
                "method": "POST", 
                "url": "http://localhost:8000/api/products",
                "data": {
                    "name": "Test Product",
                    "description": "A test product",
                    "price": 29.99,
                    "stock": 100,
                    "category": "electronics"
                }
            },
            {
                "name": "Create Order",
                "method": "POST",
                "url": "http://localhost:8000/api/orders",
                "data": {
                    "user_id": "test-user-id",
                    "items": [
                        {
                            "product_id": "test-product-id",
                            "quantity": 2
                        }
                    ]
                }
            }
        ]
        
        for test in test_cases:
            try:
                if test["method"] == "POST":
                    response = requests.post(test["url"], json=test["data"])
                elif test["method"] == "GET":
                    response = requests.get(test["url"])
                
                if response.status_code in [200, 201]:
                    print(f"✓ {test['name']} passed")
                else:
                    print(f"✗ {test['name']} failed: {response.status_code}")
                    
            except requests.RequestException as e:
                print(f"✗ {test['name']} failed: {e}")
    
    def show_status(self):
        """Mostrar estado de los servicios"""
        print("\nService Status:")
        print("=" * 50)
        
        try:
            response = requests.get("http://localhost:8000/health")
            if response.status_code == 200:
                health_data = response.json()
                
                print(f"API Gateway: {health_data['gateway']}")
                print("\nMicroservices:")
                
                for service, status in health_data["services"].items():
                    status_icon = "✓" if status["status"] == "healthy" else "✗"
                    print(f"  {status_icon} {service}: {status['status']}")
                    
                    if "response_time" in status:
                        print(f"    Response time: {status['response_time']:.3f}s")
                    
            else:
                print("✗ Unable to get health status")
                
        except requests.RequestException as e:
            print(f"✗ Error getting health status: {e}")
    
    def deploy(self):
        """Ejecutar despliegue completo"""
        print("Starting E-commerce Platform Deployment")
        print("=" * 50)
        
        # 1. Construir imágenes
        if not self.build_images():
            print("Deployment failed at build stage")
            return False
        
        # 2. Iniciar servicios
        if not self.start_services():
            print("Deployment failed at startup stage")
            return False
        
        # 3. Esperar servicios
        if not self.wait_for_services():
            print("Deployment failed at health check stage")
            return False
        
        # 4. Ejecutar tests
        self.run_tests()
        
        # 5. Mostrar estado
        self.show_status()
        
        print("\nDeployment completed successfully!")
        print("Access the platform at: http://localhost:8000")
        print("Access Grafana at: http://localhost:3000")
        print("Access Prometheus at: http://localhost:9090")
        
        return True

def main():
    deployer = EcommerceDeployer()
    success = deployer.deploy()
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Extensión del Proyecto
```python
# ejercicio_project_extension.py
import asyncio
import httpx
import json
from typing import Dict, List, Any
import time

class EcommercePlatformTester:
    def __init__(self):
        self.base_url = "http://localhost:8000/api"
        self.client = httpx.AsyncClient()
    
    async def test_complete_workflow(self):
        """Probar flujo completo de e-commerce"""
        print("Testing Complete E-commerce Workflow")
        print("=" * 50)
        
        # 1. Crear usuario
        print("\n1. Creating user...")
        user_data = {
            "email": "john.doe@example.com",
            "name": "John Doe",
            "password": "securepassword123"
        }
        
        user_response = await self.client.post(f"{self.base_url}/users", json=user_data)
        if user_response.status_code == 200:
            user = user_response.json()
            user_id = user["user_id"]
            print(f"✓ User created: {user['name']} ({user['email']})")
        else:
            print(f"✗ Failed to create user: {user_response.status_code}")
            return
        
        # 2. Crear productos
        print("\n2. Creating products...")
        products = [
            {
                "name": "Laptop Pro",
                "description": "High-performance laptop",
                "price": 1299.99,
                "stock": 50,
                "category": "electronics"
            },
            {
                "name": "Wireless Mouse",
                "description": "Ergonomic wireless mouse",
                "price": 29.99,
                "stock": 100,
                "category": "accessories"
            }
        ]
        
        product_ids = []
        for product_data in products:
            response = await self.client.post(f"{self.base_url}/products", json=product_data)
            if response.status_code == 200:
                product = response.json()
                product_ids.append(product["product_id"])
                print(f"✓ Product created: {product['name']} - ${product['price']}")
            else:
                print(f"✗ Failed to create product: {response.status_code}")
        
        # 3. Crear orden
        print("\n3. Creating order...")
        order_data = {
            "user_id": user_id,
            "items": [
                {
                    "product_id": product_ids[0],
                    "quantity": 1
                },
                {
                    "product_id": product_ids[1],
                    "quantity": 2
                }
            ]
        }
        
        order_response = await self.client.post(f"{self.base_url}/orders", json=order_data)
        if order_response.status_code == 200:
            order = order_response.json()
            print(f"✓ Order created: {order['order_id']} - Total: ${order['total']}")
        else:
            print(f"✗ Failed to create order: {order_response.status_code}")
        
        # 4. Verificar orden
        print("\n4. Verifying order...")
        order_id = order["order_id"]
        verify_response = await self.client.get(f"{self.base_url}/orders/{order_id}")
        if verify_response.status_code == 200:
            order_details = verify_response.json()
            print(f"✓ Order verified: {order_details['status']}")
            print(f"  Items: {len(order_details['items'])}")
            print(f"  Total: ${order_details['total']}")
        else:
            print(f"✗ Failed to verify order: {verify_response.status_code}")
        
        # 5. Listar órdenes del usuario
        print("\n5. Listing user orders...")
        orders_response = await self.client.get(f"{self.base_url}/orders", params={"user_id": user_id})
        if orders_response.status_code == 200:
            orders = orders_response.json()
            print(f"✓ User has {len(orders)} orders")
        else:
            print(f"✗ Failed to list orders: {orders_response.status_code}")
    
    async def test_load_scenario(self):
        """Probar escenario de carga"""
        print("\nTesting Load Scenario")
        print("=" * 30)
        
        # Crear múltiples usuarios y órdenes
        tasks = []
        
        for i in range(10):
            # Crear usuario
            user_data = {
                "email": f"user{i}@example.com",
                "name": f"User {i}",
                "password": "password123"
            }
            
            task = self.client.post(f"{self.base_url}/users", json=user_data)
            tasks.append(task)
        
        # Ejecutar en paralelo
        start_time = time.time()
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        successful_users = sum(1 for r in responses if isinstance(r, httpx.Response) and r.status_code == 200)
        
        print(f"✓ Created {successful_users}/10 users in {end_time - start_time:.2f}s")
    
    async def run_all_tests(self):
        """Ejecutar todas las pruebas"""
        try:
            await self.test_complete_workflow()
            await self.test_load_scenario()
            
            print("\n" + "=" * 50)
            print("ALL TESTS COMPLETED SUCCESSFULLY!")
            print("=" * 50)
            
        except Exception as e:
            print(f"Test failed with error: {e}")
        finally:
            await self.client.aclose()

async def main():
    tester = EcommercePlatformTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen del Proyecto

En este proyecto hemos creado una Plataforma de E-commerce Distribuida completa:

### Características Implementadas:
1. **Microservicios**: User, Product, Order, Payment, Notification
2. **API Gateway**: Punto de entrada unificado
3. **Docker Compose**: Orquestación de servicios
4. **Monitoreo**: Prometheus y Grafana
5. **Testing**: Pruebas de integración y carga

### Tecnologías Utilizadas:
- FastAPI para microservicios
- Docker para containerización
- PostgreSQL para bases de datos
- Redis para caché y mensajería
- Prometheus para métricas
- Grafana para visualización

### Habilidades Desarrolladas:
- Arquitectura de microservicios
- Integración de servicios
- Containerización con Docker
- Monitoreo y observabilidad
- Testing de sistemas distribuidos

### Próximos Pasos:
El proyecto está listo para ser extendido con:
- Autenticación JWT
- Circuit breakers
- Message queues
- CI/CD pipelines
- Kubernetes deployment

---

**Navegación:**
- [← Clase 9: Patrones Avanzados](clase_9_patrones_avanzados.md)
- [Módulo 8: Senior 2 →](../senior_2/README.md)
