# Clase 7: Microservicios

## Objetivos de la Clase
- Diseñar arquitectura de microservicios
- Implementar comunicación entre servicios
- Configurar Service Discovery
- Implementar Circuit Breaker
- Crear API Gateway

## 1. Arquitectura de Microservicios

### Servicio de Usuarios
```python
# services/user_service/app.py
from flask import Flask, jsonify, request
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

app = Flask(__name__)

engine = create_engine('postgresql://user:pass@localhost/userdb')
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

Base.metadata.create_all(bind=engine)

@app.route('/users', methods=['GET'])
def get_users():
    db = SessionLocal()
    users = db.query(User).all()
    db.close()
    return jsonify([{'id': u.id, 'username': u.username, 'email': u.email} for u in users])

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    db = SessionLocal()
    user = User(username=data['username'], email=data['email'])
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    return jsonify({'id': user.id, 'username': user.username, 'email': user.email}), 201

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'user-service'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
```

### Servicio de Órdenes
```python
# services/order_service/app.py
from flask import Flask, jsonify, request
import requests
import datetime

app = Flask(__name__)

USER_SERVICE_URL = "http://user-service:5001"
PRODUCT_SERVICE_URL = "http://product-service:5002"

@app.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    
    # Verificar usuario
    try:
        user_response = requests.get(f"{USER_SERVICE_URL}/users/{data['user_id']}")
        if user_response.status_code != 200:
            return jsonify({'error': 'User not found'}), 404
    except requests.RequestException:
        return jsonify({'error': 'User service unavailable'}), 503
    
    # Crear orden
    order = {
        'id': len(orders) + 1,
        'user_id': data['user_id'],
        'product_id': data['product_id'],
        'quantity': data['quantity'],
        'status': 'pending',
        'created_at': datetime.datetime.utcnow().isoformat()
    }
    
    orders.append(order)
    return jsonify(order), 201

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'order-service'})

orders = []

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003)
```

## 2. Comunicación entre Servicios

### REST Client con Circuit Breaker
```python
# services/shared/rest_client.py
import requests
import time
from typing import Dict, Any, Optional
from functools import wraps

class RESTClient:
    def __init__(self, base_url: str, timeout: int = 5, retries: int = 3):
        self.base_url = base_url
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
    
    def get(self, endpoint: str) -> Dict[str, Any]:
        for attempt in range(self.retries):
            try:
                response = self.session.get(f"{self.base_url}{endpoint}", timeout=self.timeout)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                if attempt == self.retries - 1:
                    raise e
                time.sleep(2 ** attempt)
    
    def post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        for attempt in range(self.retries):
            try:
                response = self.session.post(f"{self.base_url}{endpoint}", json=data, timeout=self.timeout)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                if attempt == self.retries - 1:
                    raise e
                time.sleep(2 ** attempt)

def circuit_breaker(failure_threshold: int = 5, recovery_timeout: int = 60):
    def decorator(func):
        failures = 0
        last_failure_time = 0
        state = "CLOSED"
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal failures, last_failure_time, state
            
            current_time = time.time()
            
            if state == "OPEN":
                if current_time - last_failure_time > recovery_timeout:
                    state = "HALF_OPEN"
                else:
                    raise Exception("Circuit breaker is OPEN")
            
            try:
                result = func(*args, **kwargs)
                if state == "HALF_OPEN":
                    state = "CLOSED"
                    failures = 0
                return result
            except Exception as e:
                failures += 1
                last_failure_time = current_time
                if failures >= failure_threshold:
                    state = "OPEN"
                raise e
        
        return wrapper
    return decorator

user_client = RESTClient("http://user-service:5001")

@circuit_breaker(failure_threshold=3, recovery_timeout=30)
def get_user(user_id: int) -> Optional[Dict[str, Any]]:
    return user_client.get(f"/users/{user_id}")

@circuit_breaker(failure_threshold=3, recovery_timeout=30)
def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
    return user_client.post("/users", user_data)
```

## 3. Service Discovery

### Consul Service Discovery
```python
# services/shared/service_discovery.py
import consul
import requests
import random
from typing import List, Dict, Any

class ServiceDiscovery:
    def __init__(self, consul_host: str = 'consul', consul_port: int = 8500):
        self.consul = consul.Consul(host=consul_host, port=consul_port)
    
    def register_service(self, service_name: str, service_id: str, 
                        address: str, port: int, tags: List[str] = None):
        self.consul.agent.service.register(
            name=service_name,
            service_id=service_id,
            address=address,
            port=port,
            tags=tags or [],
            check=consul.Check.http(f"http://{address}:{port}/health", interval="10s", timeout="5s")
        )
    
    def get_service_instances(self, service_name: str) -> List[Dict[str, Any]]:
        _, services = self.consul.health.service(service_name, passing=True)
        
        instances = []
        for service in services:
            service_info = service['Service']
            instances.append({
                'id': service_info['ID'],
                'address': service_info['Address'],
                'port': service_info['Port'],
                'tags': service_info.get('Tags', [])
            })
        
        return instances
    
    def get_random_instance(self, service_name: str) -> Dict[str, Any]:
        instances = self.get_service_instances(service_name)
        if not instances:
            raise Exception(f"No instances found for service: {service_name}")
        return random.choice(instances)

class ServiceClient:
    def __init__(self, service_discovery: ServiceDiscovery):
        self.service_discovery = service_discovery
    
    def call_service(self, service_name: str, method: str, 
                    endpoint: str, **kwargs) -> Dict[str, Any]:
        instance = self.service_discovery.get_random_instance(service_name)
        url = f"http://{instance['address']}:{instance['port']}{endpoint}"
        
        response = requests.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()

service_discovery = ServiceDiscovery()
service_client = ServiceClient(service_discovery)

def register_user_service():
    service_discovery.register_service(
        service_name="user-service",
        service_id="user-service-1",
        address="user-service",
        port=5001,
        tags=["api", "user"]
    )

def create_order_with_discovery(user_id: int, product_id: int, quantity: int):
    try:
        user_data = service_client.call_service("user-service", "GET", f"/users/{user_id}")
        
        order_data = {'user_id': user_id, 'product_id': product_id, 'quantity': quantity}
        order = service_client.call_service("order-service", "POST", "/orders", json=order_data)
        
        return order
    except Exception as e:
        raise Exception(f"Error creating order: {str(e)}")
```

## 4. Circuit Breaker Avanzado

### Implementación Completa
```python
# services/shared/circuit_breaker.py
import time
import threading
from enum import Enum
from typing import Callable, Any, Optional
from functools import wraps

class CircuitState(Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60,
                 expected_exception: type = Exception):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time = 0
        self.state = CircuitState.CLOSED
        self.lock = threading.Lock()
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise e
    
    def _on_success(self):
        with self.lock:
            if self.state == CircuitState.HALF_OPEN:
                self.state = CircuitState.CLOSED
            self.failure_count = 0
    
    def _on_failure(self):
        with self.lock:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = CircuitState.OPEN
    
    def get_state(self) -> CircuitState:
        return self.state
    
    def get_failure_count(self) -> int:
        return self.failure_count

def circuit_breaker_decorator(failure_threshold: int = 5, 
                            recovery_timeout: int = 60,
                            expected_exception: type = Exception):
    breaker = CircuitBreaker(failure_threshold, recovery_timeout, expected_exception)
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            return breaker.call(func, *args, **kwargs)
        return wrapper
    return decorator

user_service_breaker = CircuitBreaker(
    failure_threshold=3,
    recovery_timeout=30,
    expected_exception=requests.RequestException
)

@circuit_breaker_decorator(failure_threshold=3, recovery_timeout=30)
def call_user_service(user_id: int) -> Dict[str, Any]:
    response = requests.get(f"http://user-service:5001/users/{user_id}")
    response.raise_for_status()
    return response.json()

def get_user_with_breaker(user_id: int) -> Optional[Dict[str, Any]]:
    try:
        return user_service_breaker.call(
            lambda: requests.get(f"http://user-service:5001/users/{user_id}").json()
        )
    except Exception as e:
        print(f"Error getting user: {e}")
        return None
```

## 5. API Gateway

### Implementación con Flask
```python
# gateway/app.py
from flask import Flask, request, jsonify
import requests
import time
import jwt
from functools import wraps

app = Flask(__name__)

SERVICES = {
    'user': 'http://user-service:5001',
    'order': 'http://order-service:5003',
    'product': 'http://product-service:5002'
}

JWT_SECRET = "your-secret-key"

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token or not token.startswith('Bearer '):
            return jsonify({'error': 'Token requerido'}), 401
        
        token = token.split(' ')[1]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            request.user = payload
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Token inválido'}), 401
        
        return f(*args, **kwargs)
    return decorated_function

def route_request(service_name: str, path: str, method: str = 'GET'):
    if service_name not in SERVICES:
        return jsonify({'error': 'Service not found'}), 404
    
    service_url = SERVICES[service_name]
    url = f"{service_url}{path}"
    
    try:
        headers = {key: value for key, value in request.headers 
                  if key.lower() not in ['host', 'content-length']}
        
        if method == 'GET':
            response = requests.get(url, headers=headers, params=request.args)
        elif method == 'POST':
            response = requests.post(url, headers=headers, json=request.get_json())
        elif method == 'PUT':
            response = requests.put(url, headers=headers, json=request.get_json())
        elif method == 'DELETE':
            response = requests.delete(url, headers=headers)
        else:
            return jsonify({'error': 'Method not allowed'}), 405
        
        return response.json(), response.status_code
        
    except requests.RequestException as e:
        return jsonify({'error': f'Service unavailable: {str(e)}'}), 503

@app.route('/api/users', methods=['GET', 'POST'])
@require_auth
def users():
    return route_request('user', '/users', request.method)

@app.route('/api/users/<int:user_id>', methods=['GET', 'PUT', 'DELETE'])
@require_auth
def user(user_id):
    return route_request('user', f'/users/{user_id}', request.method)

@app.route('/api/orders', methods=['GET', 'POST'])
@require_auth
def orders():
    return route_request('order', '/orders', request.method)

@app.route('/api/orders/<int:order_id>', methods=['GET', 'PUT', 'DELETE'])
@require_auth
def order(order_id):
    return route_request('order', f'/orders/{order_id}', request.method)

@app.route('/api/products', methods=['GET', 'POST'])
def products():
    return route_request('product', '/products', request.method)

@app.route('/api/products/<int:product_id>', methods=['GET', 'PUT', 'DELETE'])
def product(product_id):
    return route_request('product', f'/products/{product_id}', request.method)

@app.route('/api/orders/<int:order_id>/details', methods=['GET'])
@require_auth
def order_details(order_id):
    try:
        order_response = requests.get(f"{SERVICES['order']}/orders/{order_id}")
        if order_response.status_code != 200:
            return jsonify({'error': 'Order not found'}), 404
        
        order = order_response.json()
        
        user_response = requests.get(f"{SERVICES['user']}/users/{order['user_id']}")
        if user_response.status_code == 200:
            order['user'] = user_response.json()
        
        product_response = requests.get(f"{SERVICES['product']}/products/{order['product_id']}")
        if product_response.status_code == 200:
            order['product'] = product_response.json()
        
        return jsonify(order)
        
    except requests.RequestException as e:
        return jsonify({'error': f'Service unavailable: {str(e)}'}), 503

@app.route('/health', methods=['GET'])
def health():
    health_status = {
        'status': 'healthy',
        'service': 'api-gateway',
        'timestamp': time.time(),
        'services': {}
    }
    
    for service_name, service_url in SERVICES.items():
        try:
            response = requests.get(f"{service_url}/health", timeout=5)
            health_status['services'][service_name] = {
                'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                'response_time': response.elapsed.total_seconds()
            }
        except requests.RequestException:
            health_status['services'][service_name] = {
                'status': 'unavailable',
                'response_time': None
            }
    
    return jsonify(health_status)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Microservicios Completo
```yaml
# docker-compose.yml para microservicios
version: '3.8'

services:
  api-gateway:
    build: ./gateway
    ports:
      - "8000:8000"
    depends_on:
      - user-service
      - order-service
      - product-service
    networks:
      - microservices-network

  user-service:
    build: ./services/user_service
    ports:
      - "5001:5001"
    environment:
      - DATABASE_URL=postgresql://user:pass@user-db:5432/userdb
    depends_on:
      - user-db
    networks:
      - microservices-network

  order-service:
    build: ./services/order_service
    ports:
      - "5003:5003"
    environment:
      - USER_SERVICE_URL=http://user-service:5001
      - PRODUCT_SERVICE_URL=http://product-service:5002
    depends_on:
      - user-service
      - product-service
    networks:
      - microservices-network

  product-service:
    build: ./services/product_service
    ports:
      - "5002:5002"
    environment:
      - DATABASE_URL=postgresql://user:pass@product-db:5432/productdb
    depends_on:
      - product-db
    networks:
      - microservices-network

  user-db:
    image: postgres:13
    environment:
      POSTGRES_DB: userdb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - user_data:/var/lib/postgresql/data
    networks:
      - microservices-network

  product-db:
    image: postgres:13
    environment:
      POSTGRES_DB: productdb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - product_data:/var/lib/postgresql/data
    networks:
      - microservices-network

  consul:
    image: consul:latest
    ports:
      - "8500:8500"
    command: agent -server -bootstrap-expect=1 -ui -client=0.0.0.0
    networks:
      - microservices-network

volumes:
  user_data:
  product_data:

networks:
  microservices-network:
    driver: bridge
```

### Ejercicio 2: Cliente de Microservicios
```python
# client/microservices_client.py
import requests
import time
from typing import Dict, Any, List

class MicroservicesClient:
    def __init__(self, gateway_url: str = "http://localhost:8000"):
        self.gateway_url = gateway_url
        self.session = requests.Session()
    
    def create_user(self, username: str, email: str) -> Dict[str, Any]:
        user_data = {'username': username, 'email': email}
        response = self.session.post(f"{self.gateway_url}/api/users", json=user_data)
        response.raise_for_status()
        return response.json()
    
    def create_product(self, name: str, price: float, category: str) -> Dict[str, Any]:
        product_data = {'name': name, 'price': price, 'category': category}
        response = self.session.post(f"{self.gateway_url}/api/products", json=product_data)
        response.raise_for_status()
        return response.json()
    
    def create_order(self, user_id: int, product_id: int, quantity: int) -> Dict[str, Any]:
        order_data = {'user_id': user_id, 'product_id': product_id, 'quantity': quantity}
        response = self.session.post(f"{self.gateway_url}/api/orders", json=order_data)
        response.raise_for_status()
        return response.json()
    
    def get_order_details(self, order_id: int) -> Dict[str, Any]:
        response = self.session.get(f"{self.gateway_url}/api/orders/{order_id}/details")
        response.raise_for_status()
        return response.json()
    
    def get_users(self) -> List[Dict[str, Any]]:
        response = self.session.get(f"{self.gateway_url}/api/users")
        response.raise_for_status()
        return response.json()
    
    def get_products(self) -> List[Dict[str, Any]]:
        response = self.session.get(f"{self.gateway_url}/api/products")
        response.raise_for_status()
        return response.json()
    
    def get_orders(self) -> List[Dict[str, Any]]:
        response = self.session.get(f"{self.gateway_url}/api/orders")
        response.raise_for_status()
        return response.json()

def test_microservices():
    client = MicroservicesClient()
    
    try:
        user = client.create_user("john_doe", "john@example.com")
        print(f"Usuario creado: {user}")
        
        product = client.create_product("Laptop", 999.99, "electronics")
        print(f"Producto creado: {product}")
        
        order = client.create_order(user['id'], product['id'], 2)
        print(f"Orden creada: {order}")
        
        order_details = client.get_order_details(order['id'])
        print(f"Detalles de la orden: {order_details}")
        
        users = client.get_users()
        products = client.get_products()
        orders = client.get_orders()
        
        print(f"Total usuarios: {len(users)}")
        print(f"Total productos: {len(products)}")
        print(f"Total órdenes: {len(orders)}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_microservices()
```

### Ejercicio 3: Monitoreo de Microservicios
```python
# monitoring/microservices_monitor.py
import requests
import time
import json
from datetime import datetime
from typing import Dict, List, Any

class MicroservicesMonitor:
    def __init__(self, services: Dict[str, str]):
        self.services = services
        self.metrics = []
    
    def check_service_health(self, service_name: str, service_url: str) -> Dict[str, Any]:
        start_time = time.time()
        
        try:
            response = requests.get(f"{service_url}/health", timeout=5)
            response_time = time.time() - start_time
            
            return {
                'service': service_name,
                'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                'response_time': response_time,
                'status_code': response.status_code,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except requests.RequestException as e:
            return {
                'service': service_name,
                'status': 'unavailable',
                'response_time': None,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def check_all_services(self) -> List[Dict[str, Any]]:
        results = []
        
        for service_name, service_url in self.services.items():
            result = self.check_service_health(service_name, service_url)
            results.append(result)
            self.metrics.append(result)
        
        return results
    
    def generate_report(self) -> Dict[str, Any]:
        current_health = self.check_all_services()
        
        report = {
            'timestamp': datetime.utcnow().isoformat(),
            'overall_status': 'healthy',
            'services': {},
            'summary': {
                'total_services': len(self.services),
                'healthy_services': 0,
                'unhealthy_services': 0,
                'unavailable_services': 0
            }
        }
        
        for health_check in current_health:
            service_name = health_check['service']
            report['services'][service_name] = health_check
            
            if health_check['status'] == 'healthy':
                report['summary']['healthy_services'] += 1
            elif health_check['status'] == 'unhealthy':
                report['summary']['unhealthy_services'] += 1
            else:
                report['summary']['unavailable_services'] += 1
        
        if report['summary']['unavailable_services'] > 0:
            report['overall_status'] = 'critical'
        elif report['summary']['unhealthy_services'] > 0:
            report['overall_status'] = 'warning'
        
        return report

services = {
    'api-gateway': 'http://localhost:8000',
    'user-service': 'http://localhost:5001',
    'order-service': 'http://localhost:5003',
    'product-service': 'http://localhost:5002'
}

monitor = MicroservicesMonitor(services)

def run_monitoring():
    print("Iniciando monitoreo de microservicios...")
    
    while True:
        try:
            report = monitor.generate_report()
            
            print(f"\n=== Reporte de Salud - {report['timestamp']} ===")
            print(f"Estado General: {report['overall_status']}")
            print(f"Servicios Saludables: {report['summary']['healthy_services']}")
            print(f"Servicios No Saludables: {report['summary']['unhealthy_services']}")
            print(f"Servicios No Disponibles: {report['summary']['unavailable_services']}")
            
            for service_name, health in report['services'].items():
                status_icon = "✅" if health['status'] == 'healthy' else "❌"
                print(f"{status_icon} {service_name}: {health['status']}")
                if health.get('response_time'):
                    print(f"   Tiempo de respuesta: {health['response_time']:.3f}s")
            
            with open(f"health_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json", 'w') as f:
                json.dump(report, f, indent=2)
            
            time.sleep(60)
            
        except KeyboardInterrupt:
            print("\nMonitoreo detenido.")
            break
        except Exception as e:
            print(f"Error en monitoreo: {e}")
            time.sleep(60)

if __name__ == "__main__":
    run_monitoring()
```

## Resumen de la Clase

En esta clase hemos cubierto los fundamentos de microservicios en Python:

### Conceptos Clave:
1. **Arquitectura de Microservicios**: Diseño de servicios independientes
2. **Comunicación entre Servicios**: REST, gRPC, message queues
3. **Service Discovery**: Registro y descubrimiento de servicios
4. **Circuit Breaker**: Patrón de resiliencia
5. **API Gateway**: Punto de entrada unificado

### Habilidades Desarrolladas:
- Diseñar arquitectura de microservicios
- Implementar comunicación entre servicios
- Configurar Service Discovery con Consul
- Implementar Circuit Breaker para resiliencia
- Crear API Gateway con Flask
- Monitorear y gestionar microservicios

### Próximos Pasos:
En la siguiente clase exploraremos **Cloud Computing** para desplegar aplicaciones en la nube.

---

**Navegación:**
- [← Clase 6: CI/CD y DevOps](clase_6_ci_cd_devops.md)
- [Clase 8: Cloud Computing →](clase_8_cloud_computing.md)
- [← Volver al README del Módulo 5](README.md)
