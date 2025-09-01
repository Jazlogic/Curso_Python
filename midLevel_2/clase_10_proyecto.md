# Clase 10: Proyecto Integrador - Sistema de Microservicios Empresarial

## Objetivos del Proyecto
- Desarrollar un sistema completo de microservicios
- Integrar todas las tecnologías aprendidas
- Implementar CI/CD y DevOps
- Desplegar en la nube
- Aplicar Machine Learning básico

## 1. Arquitectura del Sistema

### Estructura del Proyecto
```
ecommerce-microservices/
├── services/
│   ├── user-service/
│   ├── product-service/
│   ├── order-service/
│   ├── payment-service/
│   └── notification-service/
├── gateway/
├── discovery/
├── config/
├── monitoring/
├── ml-service/
├── docker-compose.yml
├── kubernetes/
└── terraform/
```

### Microservicios Principales
```python
# user_service.py
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import jwt
import bcrypt
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@db:5432/users'
app.config['SECRET_KEY'] = 'your-secret-key'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    
    # Hash password
    password_hash = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
    
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=password_hash.decode('utf-8')
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User created', 'id': user.id}), 201

@app.route('/users/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if user and bcrypt.checkpw(data['password'].encode('utf-8'), user.password_hash.encode('utf-8')):
        token = jwt.encode(
            {'user_id': user.id, 'exp': datetime.utcnow() + timedelta(hours=24)},
            app.config['SECRET_KEY'],
            algorithm='HS256'
        )
        return jsonify({'token': token})
    
    return jsonify({'error': 'Invalid credentials'}), 401

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
```

```python
# product_service.py
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import redis
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@db:5432/products'
db = SQLAlchemy(app)
redis_client = redis.Redis(host='redis', port=6379, db=0)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    category = db.Column(db.String(50))

@app.route('/products', methods=['GET'])
def get_products():
    # Check cache first
    cache_key = f"products:{request.args.get('category', 'all')}"
    cached_data = redis_client.get(cache_key)
    
    if cached_data:
        return jsonify(json.loads(cached_data))
    
    # Query database
    category = request.args.get('category')
    if category:
        products = Product.query.filter_by(category=category).all()
    else:
        products = Product.query.all()
    
    result = [{
        'id': p.id,
        'name': p.name,
        'description': p.description,
        'price': p.price,
        'stock': p.stock,
        'category': p.category
    } for p in products]
    
    # Cache result
    redis_client.setex(cache_key, 300, json.dumps(result))
    
    return jsonify(result)

@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify({
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'price': product.price,
        'stock': product.stock,
        'category': product.category
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)
```

```python
# order_service.py
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import requests
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@db:5432/orders'
db = SQLAlchemy(app)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    product_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    
    # Verify user exists
    user_response = requests.get(f"http://user-service:5001/users/{data['user_id']}")
    if user_response.status_code != 200:
        return jsonify({'error': 'User not found'}), 404
    
    # Verify product exists and check stock
    product_response = requests.get(f"http://product-service:5002/products/{data['product_id']}")
    if product_response.status_code != 200:
        return jsonify({'error': 'Product not found'}), 404
    
    product = product_response.json()
    if product['stock'] < data['quantity']:
        return jsonify({'error': 'Insufficient stock'}), 400
    
    # Create order
    order = Order(
        user_id=data['user_id'],
        product_id=data['product_id'],
        quantity=data['quantity'],
        total_price=product['price'] * data['quantity']
    )
    
    db.session.add(order)
    db.session.commit()
    
    # Update product stock
    requests.put(f"http://product-service:5002/products/{data['product_id']}/stock", 
                json={'quantity': data['quantity']})
    
    # Send notification
    requests.post('http://notification-service:5005/notifications', 
                 json={'user_id': data['user_id'], 'message': f'Order {order.id} created'})
    
    return jsonify({'message': 'Order created', 'order_id': order.id}), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003)
```

## 2. API Gateway

### Gateway Principal
```python
# gateway.py
from flask import Flask, request, jsonify
import requests
import jwt
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'

# Service URLs
SERVICES = {
    'users': 'http://user-service:5001',
    'products': 'http://product-service:5002',
    'orders': 'http://order-service:5003',
    'payments': 'http://payment-service:5004',
    'notifications': 'http://notification-service:5005'
}

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token required'}), 401
        
        try:
            token = token.split(' ')[1]
            jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        except:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    return decorated

@app.route('/api/<service>/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
@token_required
def proxy(service, path):
    if service not in SERVICES:
        return jsonify({'error': 'Service not found'}), 404
    
    service_url = SERVICES[service]
    url = f"{service_url}/{path}"
    
    try:
        if request.method == 'GET':
            response = requests.get(url, params=request.args)
        elif request.method == 'POST':
            response = requests.post(url, json=request.get_json())
        elif request.method == 'PUT':
            response = requests.put(url, json=request.get_json())
        elif request.method == 'DELETE':
            response = requests.delete(url)
        
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': f'Service unavailable: {str(e)}'}), 503

@app.route('/api/health', methods=['GET'])
def health_check():
    health_status = {}
    
    for service_name, service_url in SERVICES.items():
        try:
            response = requests.get(f"{service_url}/health", timeout=5)
            health_status[service_name] = 'healthy' if response.status_code == 200 else 'unhealthy'
        except:
            health_status[service_name] = 'unavailable'
    
    return jsonify(health_status)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

## 3. Service Discovery

### Consul Integration
```python
# service_discovery.py
import consul
import requests
import time

class ServiceDiscovery:
    def __init__(self, consul_host='consul', consul_port=8500):
        self.consul = consul.Consul(host=consul_host, port=consul_port)
        self.services = {}
    
    def register_service(self, service_name, service_id, address, port, tags=None):
        """Registrar servicio en Consul"""
        self.consul.agent.service.register(
            name=service_name,
            service_id=service_id,
            address=address,
            port=port,
            tags=tags or [],
            check=consul.Check.http(f"http://{address}:{port}/health", interval="10s")
        )
        print(f"Service {service_name} registered with Consul")
    
    def discover_service(self, service_name):
        """Descubrir servicio en Consul"""
        try:
            _, services = self.consul.health.service(service_name, passing=True)
            if services:
                service = services[0]['Service']
                return f"http://{service['Address']}:{service['Port']}"
        except Exception as e:
            print(f"Error discovering service {service_name}: {e}")
        
        return None
    
    def get_healthy_services(self):
        """Obtener todos los servicios saludables"""
        try:
            _, services = self.consul.agent.services()
            healthy_services = {}
            
            for service_id, service in services.items():
                if service['Port'] > 0:  # Skip consul services
                    healthy_services[service['Service']] = {
                        'id': service_id,
                        'address': service['Address'],
                        'port': service['Port'],
                        'tags': service['Tags']
                    }
            
            return healthy_services
        except Exception as e:
            print(f"Error getting healthy services: {e}")
            return {}

# Uso del service discovery
service_discovery = ServiceDiscovery()

# Registrar servicios
service_discovery.register_service('user-service', 'user-1', 'user-service', 5001)
service_discovery.register_service('product-service', 'product-1', 'product-service', 5002)
service_discovery.register_service('order-service', 'order-1', 'order-service', 5003)
```

## 4. Machine Learning Service

### Servicio de ML Integrado
```python
# ml_service.py
from flask import Flask, request, jsonify
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import joblib
import os

app = Flask(__name__)

class MLService:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.load_models()
    
    def load_models(self):
        """Cargar modelos pre-entrenados"""
        models_dir = '/app/models'
        
        if os.path.exists(f"{models_dir}/product_recommendation.pkl"):
            self.models['product_recommendation'] = joblib.load(f"{models_dir}/product_recommendation.pkl")
        
        if os.path.exists(f"{models_dir}/price_prediction.pkl"):
            self.models['price_prediction'] = joblib.load(f"{models_dir}/price_prediction.pkl")
        
        if os.path.exists(f"{models_dir}/fraud_detection.pkl"):
            self.models['fraud_detection'] = joblib.load(f"{models_dir}/fraud_detection.pkl")
    
    def recommend_products(self, user_id, user_history):
        """Recomendar productos basado en historial"""
        if 'product_recommendation' not in self.models:
            return []
        
        # Preparar datos del usuario
        user_features = self.extract_user_features(user_history)
        
        # Obtener recomendaciones
        recommendations = self.models['product_recommendation'].predict_proba([user_features])
        
        # Retornar top 5 productos
        top_products = np.argsort(recommendations[0])[-5:][::-1]
        return top_products.tolist()
    
    def predict_price(self, product_features):
        """Predecir precio de producto"""
        if 'price_prediction' not in self.models:
            return None
        
        # Escalar características
        features_scaled = self.scalers.get('price_prediction', StandardScaler()).transform([product_features])
        
        # Predecir precio
        predicted_price = self.models['price_prediction'].predict(features_scaled)[0]
        return float(predicted_price)
    
    def detect_fraud(self, transaction_features):
        """Detectar fraude en transacciones"""
        if 'fraud_detection' not in self.models:
            return False
        
        # Predecir fraude
        fraud_probability = self.models['fraud_detection'].predict_proba([transaction_features])[0][1]
        return fraud_probability > 0.5
    
    def extract_user_features(self, user_history):
        """Extraer características del usuario"""
        # Implementar extracción de características
        features = [
            len(user_history),  # Número de compras
            sum(item['amount'] for item in user_history),  # Total gastado
            np.mean([item['amount'] for item in user_history]),  # Promedio por compra
            len(set(item['category'] for item in user_history))  # Categorías únicas
        ]
        return features

ml_service = MLService()

@app.route('/ml/recommendations/<int:user_id>', methods=['POST'])
def get_recommendations(user_id):
    user_history = request.get_json().get('history', [])
    recommendations = ml_service.recommend_products(user_id, user_history)
    return jsonify({'recommendations': recommendations})

@app.route('/ml/predict-price', methods=['POST'])
def predict_price():
    product_features = request.get_json().get('features', [])
    predicted_price = ml_service.predict_price(product_features)
    return jsonify({'predicted_price': predicted_price})

@app.route('/ml/detect-fraud', methods=['POST'])
def detect_fraud():
    transaction_features = request.get_json().get('features', [])
    is_fraud = ml_service.detect_fraud(transaction_features)
    return jsonify({'is_fraud': is_fraud})

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'models_loaded': list(ml_service.models.keys())})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5006)
```

## 5. Docker Compose

### Configuración Completa
```yaml
# docker-compose.yml
version: '3.8'

services:
  # Databases
  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: ecommerce
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"

  # Service Discovery
  consul:
    image: consul:1.11
    ports:
      - "8500:8500"
    command: agent -server -bootstrap-expect=1 -ui -client=0.0.0.0

  # Microservices
  user-service:
    build: ./services/user-service
    ports:
      - "5001:5001"
    depends_on:
      - postgres
    environment:
      DATABASE_URL: postgresql://user:password@postgres:5432/users

  product-service:
    build: ./services/product-service
    ports:
      - "5002:5002"
    depends_on:
      - postgres
      - redis
    environment:
      DATABASE_URL: postgresql://user:password@postgres:5432/products
      REDIS_URL: redis://redis:6379

  order-service:
    build: ./services/order-service
    ports:
      - "5003:5003"
    depends_on:
      - postgres
      - user-service
      - product-service
    environment:
      DATABASE_URL: postgresql://user:password@postgres:5432/orders

  payment-service:
    build: ./services/payment-service
    ports:
      - "5004:5004"
    depends_on:
      - postgres

  notification-service:
    build: ./services/notification-service
    ports:
      - "5005:5005"
    depends_on:
      - redis

  ml-service:
    build: ./services/ml-service
    ports:
      - "5006:5006"
    volumes:
      - ./models:/app/models

  # API Gateway
  gateway:
    build: ./gateway
    ports:
      - "5000:5000"
    depends_on:
      - user-service
      - product-service
      - order-service
      - payment-service
      - notification-service

  # Monitoring
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      GF_SECURITY_ADMIN_PASSWORD: admin
    volumes:
      - grafana_data:/var/lib/grafana

volumes:
  postgres_data:
  grafana_data:
```

## 6. Kubernetes Deployment

### Configuración K8s
```yaml
# kubernetes/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: user-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: user-service
  template:
    metadata:
      labels:
        app: user-service
    spec:
      containers:
      - name: user-service
        image: ecommerce/user-service:latest
        ports:
        - containerPort: 5001
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        livenessProbe:
          httpGet:
            path: /health
            port: 5001
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5001
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: user-service
spec:
  selector:
    app: user-service
  ports:
  - port: 5001
    targetPort: 5001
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
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        pytest --cov=./ --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v1
    
    - name: Login to Docker Hub
      uses: docker/login-action@v1
      with:
        username: ${{ secrets.DOCKER_USERNAME }}
        password: ${{ secrets.DOCKER_PASSWORD }}
    
    - name: Build and push
      uses: docker/build-push-action@v2
      with:
        context: .
        push: true
        tags: |
          ecommerce/user-service:latest
          ecommerce/user-service:${{ github.sha }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v2
    
    - name: Configure AWS credentials
      uses: aws-actions/configure-aws-credentials@v1
      with:
        aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
        aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        aws-region: us-west-2
    
    - name: Update kubeconfig
      run: aws eks update-kubeconfig --name ecommerce-cluster
    
    - name: Deploy to Kubernetes
      run: |
        kubectl apply -f kubernetes/
        kubectl rollout restart deployment/user-service
```

## 8. Terraform Infrastructure

### Infraestructura como Código
```hcl
# terraform/main.tf
provider "aws" {
  region = "us-west-2"
}

# VPC
resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
  
  tags = {
    Name = "ecommerce-vpc"
  }
}

# EKS Cluster
resource "aws_eks_cluster" "main" {
  name     = "ecommerce-cluster"
  role_arn = aws_iam_role.eks_cluster.arn
  version  = "1.24"

  vpc_config {
    subnet_ids = aws_subnet.main[*].id
  }
}

# RDS Database
resource "aws_db_instance" "main" {
  identifier        = "ecommerce-db"
  engine            = "postgres"
  engine_version    = "13.7"
  instance_class    = "db.t3.micro"
  allocated_storage = 20
  
  db_name  = "ecommerce"
  username = "admin"
  password = var.db_password
  
  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name
}

# ElastiCache Redis
resource "aws_elasticache_cluster" "main" {
  cluster_id           = "ecommerce-redis"
  engine               = "redis"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis6.x"
  port                 = 6379
  security_group_ids   = [aws_security_group.redis.id]
  subnet_group_name    = aws_elasticache_subnet_group.main.name
}

# Application Load Balancer
resource "aws_lb" "main" {
  name               = "ecommerce-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = aws_subnet.public[*].id
}

# Outputs
output "cluster_endpoint" {
  value = aws_eks_cluster.main.endpoint
}

output "db_endpoint" {
  value = aws_db_instance.main.endpoint
}

output "alb_dns_name" {
  value = aws_lb.main.dns_name
}
```

## 9. Monitoreo y Observabilidad

### Prometheus y Grafana
```yaml
# monitoring/prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'user-service'
    static_configs:
      - targets: ['user-service:5001']
    metrics_path: '/metrics'

  - job_name: 'product-service'
    static_configs:
      - targets: ['product-service:5002']
    metrics_path: '/metrics'

  - job_name: 'order-service'
    static_configs:
      - targets: ['order-service:5003']
    metrics_path: '/metrics'

  - job_name: 'gateway'
    static_configs:
      - targets: ['gateway:5000']
    metrics_path: '/metrics'
```

## 10. Testing Completo

### Tests de Integración
```python
# tests/test_integration.py
import pytest
import requests
import time

class TestEcommerceIntegration:
    def setup_method(self):
        self.base_url = "http://gateway:5000/api"
        self.auth_token = None
    
    def test_user_registration_and_login(self):
        # Register user
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
        
        response = requests.post(f"{self.base_url}/users", json=user_data)
        assert response.status_code == 201
        
        # Login
        login_data = {
            "username": "testuser",
            "password": "password123"
        }
        
        response = requests.post(f"{self.base_url}/users/login", json=login_data)
        assert response.status_code == 200
        
        self.auth_token = response.json()["token"]
    
    def test_product_browsing(self):
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        # Get products
        response = requests.get(f"{self.base_url}/products", headers=headers)
        assert response.status_code == 200
        
        products = response.json()
        assert len(products) > 0
        
        return products[0]["id"]
    
    def test_order_creation(self):
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        # Get a product first
        product_id = self.test_product_browsing()
        
        # Create order
        order_data = {
            "user_id": 1,
            "product_id": product_id,
            "quantity": 2
        }
        
        response = requests.post(f"{self.base_url}/orders", json=order_data, headers=headers)
        assert response.status_code == 201
        
        order_id = response.json()["order_id"]
        assert order_id is not None
    
    def test_ml_recommendations(self):
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        user_history = [
            {"amount": 100, "category": "electronics"},
            {"amount": 50, "category": "books"}
        ]
        
        response = requests.post(
            f"{self.base_url}/ml/recommendations/1",
            json={"history": user_history},
            headers=headers
        )
        assert response.status_code == 200
        
        recommendations = response.json()["recommendations"]
        assert len(recommendations) > 0
    
    def test_system_health(self):
        response = requests.get(f"{self.base_url}/health")
        assert response.status_code == 200
        
        health_status = response.json()
        for service, status in health_status.items():
            assert status == "healthy"

# Ejecutar tests
if __name__ == "__main__":
    pytest.main([__file__])
```

## Resumen del Proyecto

Este proyecto integrador demuestra un sistema completo de microservicios empresarial que incluye:

### Componentes Implementados:
1. **Microservicios**: User, Product, Order, Payment, Notification
2. **API Gateway**: Punto de entrada unificado
3. **Service Discovery**: Registro y descubrimiento de servicios
4. **Machine Learning**: Recomendaciones y detección de fraude
5. **Base de Datos**: PostgreSQL y Redis
6. **Monitoreo**: Prometheus y Grafana
7. **CI/CD**: GitHub Actions
8. **Infraestructura**: Terraform y Kubernetes
9. **Testing**: Tests de integración completos

### Habilidades Aplicadas:
- Arquitectura de microservicios
- Integración de servicios
- Machine Learning en producción
- DevOps y CI/CD
- Cloud Computing
- Monitoreo y observabilidad
- Testing automatizado

### Tecnologías Utilizadas:
- Python (Flask, scikit-learn)
- Docker y Kubernetes
- AWS (EKS, RDS, ElastiCache)
- Terraform
- GitHub Actions
- Prometheus y Grafana
- PostgreSQL y Redis

---

**Navegación:**
- [← Clase 9: Machine Learning Básico](clase_9_machine_learning_basico.md)
- [← Volver al README del Módulo 5](README.md)
