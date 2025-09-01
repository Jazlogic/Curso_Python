# Clase 10: Proyecto Integrador - Sistema de E-commerce Avanzado

## Objetivos del Proyecto
- Implementar sistema completo de e-commerce
- Usar todas las tecnologías aprendidas
- Crear arquitectura escalable
- Implementar testing completo
- Desplegar en producción

## 1. Arquitectura del Sistema

### Estructura del Proyecto
```
ecommerce-system/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models/
│   │   ├── services/
│   │   ├── api/
│   │   └── utils/
│   ├── tests/
│   ├── requirements.txt
│   └── config.py
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── docker/
├── k8s/
└── docs/
```

### Microservicios
```python
# backend/app/main.py
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import auth, products, orders, users
from app.core.config import settings
from app.core.database import engine
from app.models import Base

# Crear tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-commerce API",
    description="Sistema de e-commerce avanzado",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(products.router, prefix="/api/products", tags=["products"])
app.include_router(orders.router, prefix="/api/orders", tags=["orders"])
app.include_router(users.router, prefix="/api/users", tags=["users"])

@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

## 2. Modelos de Datos

### Entidades Principales
```python
# backend/app/models/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    orders = relationship("Order", back_populates="user")
    reviews = relationship("Review", back_populates="user")

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    price = Column(Float)
    stock = Column(Integer)
    category = Column(String, index=True)
    image_url = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    order_items = relationship("OrderItem", back_populates="product")
    reviews = relationship("Review", back_populates="product")

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, default="pending")
    total_amount = Column(Float)
    shipping_address = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")

class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer)
    price = Column(Float)
    
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    rating = Column(Integer)
    comment = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="reviews")
    product = relationship("Product", back_populates="reviews")
```

## 3. Servicios de Negocio

### Lógica de Negocio
```python
# backend/app/services/order_service.py
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.models import Order, OrderItem, Product, User
from app.schemas.order import OrderCreate, OrderUpdate
from app.core.exceptions import InsufficientStockError, OrderNotFoundError

class OrderService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_order(self, order_data: OrderCreate, user_id: int) -> Order:
        """Crear nueva orden"""
        # Verificar stock
        total_amount = 0
        order_items = []
        
        for item_data in order_data.items:
            product = self.db.query(Product).filter(Product.id == item_data.product_id).first()
            
            if not product:
                raise ValueError(f"Product {item_data.product_id} not found")
            
            if product.stock < item_data.quantity:
                raise InsufficientStockError(f"Insufficient stock for product {product.name}")
            
            total_amount += product.price * item_data.quantity
            order_items.append((product, item_data.quantity))
        
        # Crear orden
        order = Order(
            user_id=user_id,
            total_amount=total_amount,
            shipping_address=order_data.shipping_address
        )
        self.db.add(order)
        self.db.flush()  # Para obtener el ID
        
        # Crear items de orden
        for product, quantity in order_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=quantity,
                price=product.price
            )
            self.db.add(order_item)
            
            # Actualizar stock
            product.stock -= quantity
        
        self.db.commit()
        return order
    
    def get_user_orders(self, user_id: int) -> List[Order]:
        """Obtener órdenes de un usuario"""
        return self.db.query(Order).filter(Order.user_id == user_id).all()
    
    def update_order_status(self, order_id: int, status: str) -> Order:
        """Actualizar estado de orden"""
        order = self.db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise OrderNotFoundError(f"Order {order_id} not found")
        
        order.status = status
        self.db.commit()
        return order

# backend/app/services/product_service.py
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.models import Product
from app.schemas.product import ProductCreate, ProductUpdate

class ProductService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_product(self, product_data: ProductCreate) -> Product:
        """Crear nuevo producto"""
        product = Product(**product_data.dict())
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product
    
    def get_products(self, skip: int = 0, limit: int = 100, category: Optional[str] = None) -> List[Product]:
        """Obtener productos con filtros"""
        query = self.db.query(Product).filter(Product.is_active == True)
        
        if category:
            query = query.filter(Product.category == category)
        
        return query.offset(skip).limit(limit).all()
    
    def get_product(self, product_id: int) -> Optional[Product]:
        """Obtener producto por ID"""
        return self.db.query(Product).filter(Product.id == product_id).first()
    
    def update_stock(self, product_id: int, quantity: int) -> Product:
        """Actualizar stock de producto"""
        product = self.get_product(product_id)
        if not product:
            raise ValueError(f"Product {product_id} not found")
        
        product.stock += quantity
        self.db.commit()
        return product
```

## 4. APIs RESTful

### Endpoints Principales
```python
# backend/app/api/routes/products.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.services.product_service import ProductService
from app.schemas.product import Product, ProductCreate, ProductUpdate
from app.core.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[Product])
def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Obtener lista de productos"""
    service = ProductService(db)
    products = service.get_products(skip=skip, limit=limit, category=category)
    return products

@router.get("/{product_id}", response_model=Product)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Obtener producto por ID"""
    service = ProductService(db)
    product = service.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/", response_model=Product)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Crear nuevo producto (solo admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = ProductService(db)
    return service.create_product(product_data)

# backend/app/api/routes/orders.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.services.order_service import OrderService
from app.schemas.order import Order, OrderCreate
from app.core.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=Order)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Crear nueva orden"""
    service = OrderService(db)
    try:
        return service.create_order(order_data, current_user.id)
    except InsufficientStockError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[Order])
def get_user_orders(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obtener órdenes del usuario"""
    service = OrderService(db)
    return service.get_user_orders(current_user.id)

@router.get("/{order_id}", response_model=Order)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obtener orden específica"""
    service = OrderService(db)
    order = service.get_order(order_id)
    if not order or order.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
```

## 5. Testing Completo

### Tests Unitarios y de Integración
```python
# backend/tests/test_products.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db
from app.models.models import Base

# Configuración de test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def admin_user(client):
    """Crear usuario admin para tests"""
    user_data = {
        "email": "admin@test.com",
        "username": "admin",
        "password": "admin123"
    }
    response = client.post("/api/auth/register", json=user_data)
    return response.json()

def test_create_product(client, admin_user):
    """Test crear producto"""
    # Login como admin
    login_data = {"email": "admin@test.com", "password": "admin123"}
    response = client.post("/api/auth/login", json=login_data)
    token = response.json()["access_token"]
    
    # Crear producto
    product_data = {
        "name": "Test Product",
        "description": "Test description",
        "price": 99.99,
        "stock": 100,
        "category": "electronics"
    }
    
    response = client.post(
        "/api/products/",
        json=product_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Product"
    assert data["price"] == 99.99

def test_get_products(client):
    """Test obtener productos"""
    response = client.get("/api/products/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

# backend/tests/test_orders.py
def test_create_order(client):
    """Test crear orden"""
    # Crear usuario
    user_data = {"email": "user@test.com", "username": "user", "password": "user123"}
    client.post("/api/auth/register", json=user_data)
    
    # Login
    login_data = {"email": "user@test.com", "password": "user123"}
    response = client.post("/api/auth/login", json=login_data)
    token = response.json()["access_token"]
    
    # Crear producto primero
    product_data = {
        "name": "Test Product",
        "description": "Test description",
        "price": 50.0,
        "stock": 10,
        "category": "electronics"
    }
    
    # Crear orden
    order_data = {
        "items": [{"product_id": 1, "quantity": 2}],
        "shipping_address": "123 Test St, Test City"
    }
    
    response = client.post(
        "/api/orders/",
        json=order_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["total_amount"] == 100.0
    assert data["status"] == "pending"
```

## 6. Docker y Kubernetes

### Configuración Docker
```dockerfile
# backend/Dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/ecommerce
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:13
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=ecommerce
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
  
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf

volumes:
  postgres_data:
```

### Configuración Kubernetes
```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ecommerce-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ecommerce-backend
  template:
    metadata:
      labels:
        app: ecommerce-backend
    spec:
      containers:
      - name: backend
        image: ecommerce-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5

---
apiVersion: v1
kind: Service
metadata:
  name: ecommerce-backend-service
spec:
  selector:
    app: ecommerce-backend
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
```

## 7. CI/CD Pipeline

### GitHub Actions
```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:13
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r backend/requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      env:
        DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
      run: |
        cd backend
        pytest --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Build Docker image
      run: |
        docker build -t ecommerce-backend:${{ github.sha }} ./backend
        docker tag ecommerce-backend:${{ github.sha }} ecommerce-backend:latest
    
    - name: Push to registry
      run: |
        echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
        docker push ecommerce-backend:${{ github.sha }}
        docker push ecommerce-backend:latest

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to Kubernetes
      run: |
        kubectl set image deployment/ecommerce-backend backend=ecommerce-backend:${{ github.sha }}
        kubectl rollout status deployment/ecommerce-backend
```

## 8. Monitoreo y Logging

### Configuración de Logging
```python
# backend/app/core/logging.py
import logging
import json
from datetime import datetime
from typing import Any, Dict

class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        if hasattr(record, 'extra_fields'):
            log_entry.update(record.extra_fields)
        
        return json.dumps(log_entry)

def setup_logging():
    """Configurar logging estructurado"""
    logger = logging.getLogger("ecommerce")
    logger.setLevel(logging.INFO)
    
    # Handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(JSONFormatter())
    logger.addHandler(console_handler)
    
    # Handler para archivo
    file_handler = logging.FileHandler("app.log")
    file_handler.setFormatter(JSONFormatter())
    logger.addHandler(file_handler)
    
    return logger

# Uso
logger = setup_logging()

def log_order_created(order_id: int, user_id: int, total_amount: float):
    """Log de orden creada"""
    logger.info(
        "Order created",
        extra={
            "extra_fields": {
                "order_id": order_id,
                "user_id": user_id,
                "total_amount": total_amount,
                "event_type": "order_created"
            }
        }
    )
```

## Resumen del Proyecto

En este proyecto integrador hemos implementado un sistema completo de e-commerce:

### Características Implementadas:
1. **Arquitectura Microservicios**: APIs RESTful, servicios separados
2. **Base de Datos**: Modelos complejos, relaciones, índices
3. **Autenticación**: JWT, roles de usuario, permisos
4. **Testing**: Unit tests, integration tests, coverage
5. **DevOps**: Docker, Kubernetes, CI/CD
6. **Monitoreo**: Logging estructurado, health checks

### Tecnologías Utilizadas:
- **Backend**: FastAPI, SQLAlchemy, PostgreSQL
- **Testing**: pytest, TestClient
- **DevOps**: Docker, Kubernetes, GitHub Actions
- **Monitoreo**: Logging, health checks

### Habilidades Demostradas:
- Diseño de arquitectura escalable
- Implementación de APIs RESTful
- Testing completo y automatizado
- Despliegue en contenedores
- Monitoreo y observabilidad

---

**Navegación:**
- [← Clase 9: Optimización y Performance](clase_9_optimizacion_performance.md)
- [← Volver al README del Módulo 6](README.md)
- [→ Continuar al Módulo 7](../senior_1/README.md)
