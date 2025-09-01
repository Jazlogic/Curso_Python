# Clase 2: APIs y Microservicios Avanzados

## Objetivos de la Clase
- Diseñar APIs RESTful avanzadas
- Implementar GraphQL con Python
- Crear microservicios escalables
- Usar gRPC para comunicación
- Implementar API Gateway

## 1. APIs RESTful Avanzadas

### Diseño de APIs
```python
# api_design/main.py
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import logging

app = FastAPI(
    title="E-commerce API",
    description="API avanzada para e-commerce",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Middleware
app.add_middleware(CORSMiddleware, allow_origins=["*"])
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.get("/health")
@limiter.limit("5/minute")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
```

### Versionado de APIs
```python
# api_versioning/v1.py
from fastapi import APIRouter, Depends
from typing import List

v1_router = APIRouter(prefix="/v1")

@v1_router.get("/products/")
async def get_products_v1():
    return {"version": "v1", "products": []}

@v1_router.post("/products/")
async def create_product_v1():
    return {"version": "v1", "message": "Product created"}

# api_versioning/v2.py
v2_router = APIRouter(prefix="/v2")

@v2_router.get("/products/")
async def get_products_v2():
    return {"version": "v2", "products": [], "metadata": {}}

@v2_router.post("/products/")
async def create_product_v2():
    return {"version": "v2", "message": "Product created", "id": "uuid"}
```

## 2. GraphQL con Python

### GraphQL Server
```python
# graphql_server/main.py
import graphene
from graphene_sqlalchemy import SQLAlchemyObjectType
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import List

# Schema
class Product(SQLAlchemyObjectType):
    class Meta:
        model = ProductModel

class Query(graphene.ObjectType):
    products = graphene.List(Product)
    product = graphene.Field(Product, id=graphene.Int(required=True))
    
    def resolve_products(self, info):
        return ProductModel.query.all()
    
    def resolve_product(self, info, id):
        return ProductModel.query.get(id)

class CreateProduct(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        price = graphene.Float(required=True)
    
    product = graphene.Field(lambda: Product)
    
    def mutate(self, info, name, price):
        product = ProductModel(name=name, price=price)
        db.session.add(product)
        db.session.commit()
        return CreateProduct(product=product)

class Mutation(graphene.ObjectType):
    create_product = CreateProduct.Field()

schema = graphene.Schema(query=Query, mutation=Mutation)
```

### GraphQL Resolvers
```python
# graphql_resolvers/resolvers.py
import graphene
from typing import List

class ProductResolver:
    def resolve_products(self, info, **kwargs):
        # Lógica compleja para obtener productos
        filters = kwargs.get('filters', {})
        sort_by = kwargs.get('sort_by', 'name')
        
        query = ProductModel.query
        
        if filters.get('category'):
            query = query.filter(ProductModel.category == filters['category'])
        
        if filters.get('min_price'):
            query = query.filter(ProductModel.price >= filters['min_price'])
        
        return query.order_by(sort_by).all()
    
    def resolve_product(self, info, id):
        return ProductModel.query.get_or_404(id)

class OrderResolver:
    def resolve_orders(self, info, user_id):
        return OrderModel.query.filter_by(user_id=user_id).all()
    
    def resolve_order_items(self, info, order_id):
        return OrderItemModel.query.filter_by(order_id=order_id).all()
```

## 3. Microservicios con gRPC

### gRPC Server
```python
# grpc_server/product_service.py
import grpc
from concurrent import futures
import product_pb2
import product_pb2_grpc
from typing import List

class ProductService(product_pb2_grpc.ProductServiceServicer):
    def GetProduct(self, request, context):
        product_id = request.product_id
        # Obtener producto de BD
        product = get_product_from_db(product_id)
        
        return product_pb2.Product(
            id=product.id,
            name=product.name,
            price=product.price,
            description=product.description
        )
    
    def ListProducts(self, request, context):
        products = get_all_products()
        
        for product in products:
            yield product_pb2.Product(
                id=product.id,
                name=product.name,
                price=product.price,
                description=product.description
            )
    
    def CreateProduct(self, request, context):
        product = create_product(
            name=request.name,
            price=request.price,
            description=request.description
        )
        
        return product_pb2.Product(
            id=product.id,
            name=product.name,
            price=product.price,
            description=product.description
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    product_pb2_grpc.add_ProductServiceServicer_to_server(
        ProductService(), server
    )
    server.add_insecure_port('[::]:50051')
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()
```

### gRPC Client
```python
# grpc_client/client.py
import grpc
import product_pb2
import product_pb2_grpc

class ProductClient:
    def __init__(self, host='localhost', port=50051):
        self.channel = grpc.insecure_channel(f'{host}:{port}')
        self.stub = product_pb2_grpc.ProductServiceStub(self.channel)
    
    def get_product(self, product_id: int):
        request = product_pb2.GetProductRequest(product_id=product_id)
        response = self.stub.GetProduct(request)
        return response
    
    def list_products(self):
        request = product_pb2.ListProductsRequest()
        responses = self.stub.ListProducts(request)
        return list(responses)
    
    def create_product(self, name: str, price: float, description: str):
        request = product_pb2.CreateProductRequest(
            name=name,
            price=price,
            description=description
        )
        response = self.stub.CreateProduct(request)
        return response

# Uso
client = ProductClient()
product = client.get_product(1)
products = client.list_products()
new_product = client.create_product("Laptop", 999.99, "High-end laptop")
```

## 4. API Gateway

### Gateway Principal
```python
# api_gateway/gateway.py
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import httpx
import jwt
from typing import Dict, Any

app = FastAPI(title="API Gateway")

# Configuración de servicios
SERVICES = {
    "users": "http://user-service:5001",
    "products": "http://product-service:5002",
    "orders": "http://order-service:5003",
    "payments": "http://payment-service:5004"
}

class GatewayService:
    def __init__(self):
        self.client = httpx.AsyncClient()
    
    async def forward_request(self, service: str, path: str, method: str, data: Dict = None):
        if service not in SERVICES:
            raise HTTPException(status_code=404, detail="Service not found")
        
        url = f"{SERVICES[service]}/{path}"
        
        try:
            if method == "GET":
                response = await self.client.get(url)
            elif method == "POST":
                response = await self.client.post(url, json=data)
            elif method == "PUT":
                response = await self.client.put(url, json=data)
            elif method == "DELETE":
                response = await self.client.delete(url)
            
            return response.json(), response.status_code
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Service unavailable: {str(e)}")

gateway_service = GatewayService()

@app.get("/api/{service}/{path:path}")
async def proxy_get(service: str, path: str):
    data, status_code = await gateway_service.forward_request(service, path, "GET")
    return data

@app.post("/api/{service}/{path:path}")
async def proxy_post(service: str, path: str, data: Dict[str, Any]):
    result, status_code = await gateway_service.forward_request(service, path, "POST", data)
    return result
```

## 5. Ejercicios Prácticos

### Ejercicio 1: API REST con Versionado
```python
# ejercicio_api_versioning.py
from fastapi import FastAPI, APIRouter
from pydantic import BaseModel

app = FastAPI()

# Modelos
class ProductV1(BaseModel):
    name: str
    price: float

class ProductV2(BaseModel):
    name: str
    price: float
    description: str
    category: str

# V1 Router
v1_router = APIRouter(prefix="/v1")

@v1_router.get("/products/")
def get_products_v1():
    return {"version": "v1", "products": []}

@v1_router.post("/products/")
def create_product_v1(product: ProductV1):
    return {"version": "v1", "product": product.dict()}

# V2 Router
v2_router = APIRouter(prefix="/v2")

@v2_router.get("/products/")
def get_products_v2():
    return {"version": "v2", "products": [], "metadata": {"total": 0}}

@v2_router.post("/products/")
def create_product_v2(product: ProductV2):
    return {"version": "v2", "product": product.dict(), "id": "uuid"}

app.include_router(v1_router)
app.include_router(v2_router)
```

### Ejercicio 2: GraphQL Schema
```python
# ejercicio_graphql.py
import graphene

class Product(graphene.ObjectType):
    id = graphene.ID()
    name = graphene.String()
    price = graphene.Float()
    description = graphene.String()

class Query(graphene.ObjectType):
    products = graphene.List(Product)
    product = graphene.Field(Product, id=graphene.ID(required=True))
    
    def resolve_products(self, info):
        return [
            Product(id="1", name="Laptop", price=999.99, description="High-end laptop"),
            Product(id="2", name="Mouse", price=29.99, description="Wireless mouse")
        ]
    
    def resolve_product(self, info, id):
        products = {
            "1": Product(id="1", name="Laptop", price=999.99, description="High-end laptop"),
            "2": Product(id="2", name="Mouse", price=29.99, description="Wireless mouse")
        }
        return products.get(id)

schema = graphene.Schema(query=Query)

# Query example
query = """
query {
    products {
        id
        name
        price
        description
    }
}
"""

result = schema.execute(query)
print(result.data)
```

## Resumen de la Clase

En esta clase hemos cubierto APIs y Microservicios Avanzados:

### Conceptos Clave:
1. **APIs RESTful**: Diseño, versionado, rate limiting
2. **GraphQL**: Schema, resolvers, queries
3. **gRPC**: Protocol buffers, servicios
4. **API Gateway**: Proxy, routing, load balancing
5. **Microservicios**: Comunicación, escalabilidad

### Habilidades Desarrolladas:
- Diseñar APIs RESTful escalables
- Implementar GraphQL con Python
- Usar gRPC para comunicación entre servicios
- Crear API Gateway
- Manejar versionado de APIs

### Próximos Pasos:
En la siguiente clase exploraremos Bases de Datos Avanzadas.

---

**Navegación:**
- [← Clase 1: Web Frameworks Avanzados](clase_1_web_frameworks_avanzados.md)
- [Clase 3: Bases de Datos Avanzadas →](clase_3_bases_datos_avanzadas.md)
- [← Volver al README del Módulo 6](README.md)
