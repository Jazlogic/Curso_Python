# Clase 5: Testing de Integración

## Objetivos de la Clase
- Implementar testing de APIs RESTful
- Realizar testing de microservicios
- Ejecutar performance testing
- Implementar security testing
- Integrar testing en CI/CD

## 1. Testing de APIs

### Configuración de Testing con pytest
```python
import pytest
import requests
import json
from typing import Dict, Any

class APITestClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.auth_token = None
    
    def set_auth_token(self, token: str):
        self.auth_token = token
        self.session.headers.update({'Authorization': f'Bearer {token}'})
    
    def get(self, endpoint: str, params: Dict = None) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        return self.session.get(url, params=params)
    
    def post(self, endpoint: str, data: Dict = None, 
             json_data: Dict = None) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        return self.session.post(url, data=data, json=json_data)
    
    def put(self, endpoint: str, data: Dict = None, 
            json_data: Dict = None) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        return self.session.put(url, data=data, json=json_data)
    
    def delete(self, endpoint: str) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        return self.session.delete(url)

# Fixtures para testing
@pytest.fixture
def api_client():
    return APITestClient("http://localhost:5000")

@pytest.fixture
def auth_token(api_client):
    response = api_client.post("/auth/login", json={
        "username": "test_user",
        "password": "test_password"
    })
    data = response.json()
    return data.get("token")

class TestUserAPI:
    def test_create_user(self, api_client):
        user_data = {
            "username": "new_user",
            "email": "new@example.com",
            "password": "password123"
        }
        
        response = api_client.post("/api/users", json=user_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["email"] == user_data["email"]
        assert "id" in data
    
    def test_get_user(self, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        response = api_client.get("/api/users/1")
        assert response.status_code == 200
        
        data = response.json()
        assert "id" in data
        assert "username" in data
    
    def test_update_user(self, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        update_data = {"email": "updated@example.com"}
        response = api_client.put("/api/users/1", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["email"] == update_data["email"]
    
    def test_delete_user(self, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        response = api_client.delete("/api/users/1")
        assert response.status_code == 204
```

### Testing de Endpoints Complejos
```python
class TestProductAPI:
    def test_product_crud_operations(self, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        # Create
        product_data = {
            "name": "Test Product",
            "price": 99.99,
            "category": "electronics"
        }
        
        create_response = api_client.post("/api/products", json=product_data)
        assert create_response.status_code == 201
        product_id = create_response.json()["id"]
        
        # Read
        get_response = api_client.get(f"/api/products/{product_id}")
        assert get_response.status_code == 200
        assert get_response.json()["name"] == product_data["name"]
        
        # Update
        update_data = {"price": 89.99}
        update_response = api_client.put(f"/api/products/{product_id}", 
                                       json=update_data)
        assert update_response.status_code == 200
        assert update_response.json()["price"] == update_data["price"]
        
        # Delete
        delete_response = api_client.delete(f"/api/products/{product_id}")
        assert delete_response.status_code == 204
        
        # Verify deletion
        get_deleted_response = api_client.get(f"/api/products/{product_id}")
        assert get_deleted_response.status_code == 404
    
    def test_product_search(self, api_client):
        # Test search with parameters
        params = {"category": "electronics", "min_price": 50}
        response = api_client.get("/api/products/search", params=params)
        assert response.status_code == 200
        
        data = response.json()
        assert "products" in data
        assert isinstance(data["products"], list)
        
        # Verify filter results
        for product in data["products"]:
            assert product["category"] == "electronics"
            assert product["price"] >= 50
```

## 2. Testing de Microservicios

### Mocking de Servicios Externos
```python
from unittest.mock import Mock, patch
import pytest

class TestOrderService:
    @patch('requests.get')
    def test_create_order_with_inventory_check(self, mock_get, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        # Mock inventory service response
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "product_id": 1,
            "available": True,
            "quantity": 10
        }
        
        order_data = {
            "product_id": 1,
            "quantity": 2,
            "user_id": 1
        }
        
        response = api_client.post("/api/orders", json=order_data)
        assert response.status_code == 201
        
        # Verify inventory service was called
        mock_get.assert_called_once_with(
            "http://inventory-service/api/products/1/stock"
        )
    
    @patch('requests.post')
    def test_order_creates_payment(self, mock_post, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        # Mock payment service response
        mock_post.return_value.status_code = 201
        mock_post.return_value.json.return_value = {
            "payment_id": "pay_123",
            "status": "pending"
        }
        
        order_data = {
            "product_id": 1,
            "quantity": 1,
            "user_id": 1
        }
        
        response = api_client.post("/api/orders", json=order_data)
        assert response.status_code == 201
        
        # Verify payment service was called
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        assert "http://payment-service/api/payments" in str(call_args)
```

### Testing de Comunicación entre Servicios
```python
class TestServiceIntegration:
    def test_user_registration_flow(self, api_client):
        # Test complete user registration flow
        user_data = {
            "username": "integration_test_user",
            "email": "integration@test.com",
            "password": "secure_password"
        }
        
        # Register user
        register_response = api_client.post("/api/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        # Login
        login_response = api_client.post("/api/auth/login", json={
            "username": user_data["username"],
            "password": user_data["password"]
        })
        assert login_response.status_code == 200
        
        token = login_response.json()["token"]
        api_client.set_auth_token(token)
        
        # Create profile
        profile_data = {"bio": "Test bio", "location": "Test City"}
        profile_response = api_client.post("/api/profile", json=profile_data)
        assert profile_response.status_code == 201
        
        # Verify profile was created
        get_profile_response = api_client.get("/api/profile")
        assert get_profile_response.status_code == 200
        profile = get_profile_response.json()
        assert profile["bio"] == profile_data["bio"]
```

## 3. Performance Testing

### Load Testing con locust
```python
from locust import HttpUser, task, between
import random

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        # Login at start
        response = self.client.post("/api/auth/login", json={
            "username": "test_user",
            "password": "test_password"
        })
        if response.status_code == 200:
            self.token = response.json()["token"]
            self.client.headers.update({
                'Authorization': f'Bearer {self.token}'
            })
    
    @task(3)
    def get_products(self):
        self.client.get("/api/products")
    
    @task(2)
    def search_products(self):
        categories = ["electronics", "books", "clothing"]
        category = random.choice(categories)
        self.client.get(f"/api/products/search?category={category}")
    
    @task(1)
    def create_order(self):
        order_data = {
            "product_id": random.randint(1, 100),
            "quantity": random.randint(1, 5),
            "user_id": 1
        }
        self.client.post("/api/orders", json=order_data)
    
    @task(1)
    def get_user_profile(self):
        self.client.get("/api/profile")

# Ejecutar: locust -f performance_test.py --host=http://localhost:5000
```

### Performance Testing con pytest-benchmark
```python
import pytest
import time

class TestAPIPerformance:
    def test_user_creation_performance(self, api_client, benchmark):
        def create_user():
            user_data = {
                "username": f"perf_user_{time.time()}",
                "email": f"perf_{time.time()}@test.com",
                "password": "password123"
            }
            return api_client.post("/api/users", json=user_data)
        
        result = benchmark(create_user)
        assert result.status_code == 201
    
    def test_product_search_performance(self, api_client, benchmark):
        def search_products():
            return api_client.get("/api/products/search?category=electronics")
        
        result = benchmark(search_products)
        assert result.status_code == 200
    
    def test_database_query_performance(self, benchmark):
        from sqlalchemy import create_engine, text
        
        engine = create_engine("postgresql://user:pass@localhost/testdb")
        
        def query_users():
            with engine.connect() as conn:
                result = conn.execute(text("SELECT * FROM users LIMIT 100"))
                return result.fetchall()
        
        result = benchmark(query_users)
        assert len(result) <= 100
```

## 4. Security Testing

### Testing de Vulnerabilidades
```python
class TestSecurityVulnerabilities:
    def test_sql_injection_protection(self, api_client):
        # Test SQL injection attempts
        malicious_inputs = [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "'; INSERT INTO users VALUES (1, 'hacker', 'hacker@evil.com'); --"
        ]
        
        for malicious_input in malicious_inputs:
            response = api_client.get(f"/api/users/search?q={malicious_input}")
            # Should not crash or return unexpected data
            assert response.status_code in [200, 400, 404]
    
    def test_xss_protection(self, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        xss_payloads = [
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "<img src=x onerror=alert('XSS')>"
        ]
        
        for payload in xss_payloads:
            user_data = {
                "username": "xss_test_user",
                "email": f"{payload}@test.com",
                "bio": payload
            }
            
            response = api_client.post("/api/users", json=user_data)
            # Should sanitize input
            if response.status_code == 201:
                user_id = response.json()["id"]
                get_response = api_client.get(f"/api/users/{user_id}")
                user_data = get_response.json()
                
                # Check that XSS payload was sanitized
                assert "<script>" not in user_data["email"]
                assert "javascript:" not in user_data["email"]
    
    def test_authentication_bypass(self, api_client):
        # Test endpoints without authentication
        protected_endpoints = [
            "/api/admin/users",
            "/api/users/1",
            "/api/orders"
        ]
        
        for endpoint in protected_endpoints:
            response = api_client.get(endpoint)
            assert response.status_code == 401
    
    def test_csrf_protection(self, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        # Test without CSRF token
        user_data = {"email": "test@example.com"}
        response = api_client.put("/api/users/1", json=user_data)
        # Should require CSRF token
        assert response.status_code == 403
```

### Testing de Rate Limiting
```python
class TestRateLimiting:
    def test_rate_limiting(self, api_client):
        # Make many requests quickly
        for i in range(100):
            response = api_client.get("/api/products")
            if response.status_code == 429:  # Too Many Requests
                break
        
        # Should eventually hit rate limit
        assert response.status_code == 429
    
    def test_rate_limiting_reset(self, api_client):
        # Test that rate limit resets after time
        import time
        
        # Make requests until rate limited
        for i in range(50):
            response = api_client.get("/api/products")
            if response.status_code == 429:
                break
        
        # Wait for rate limit to reset (if configured)
        time.sleep(2)
        
        # Should work again
        response = api_client.get("/api/products")
        assert response.status_code == 200
```

## 5. CI/CD Integration

### GitHub Actions Workflow
```yaml
# .github/workflows/test.yml
name: Integration Tests

on:
  push:
    branches: [ main, develop ]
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
          POSTGRES_DB: testdb
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov locust
    
    - name: Run tests
      env:
        DATABASE_URL: postgresql://postgres:postgres@localhost:5432/testdb
      run: |
        pytest tests/ --cov=app --cov-report=xml
    
    - name: Run performance tests
      run: |
        locust -f tests/performance_test.py --host=http://localhost:5000 --headless -u 10 -r 2 --run-time 30s
    
    - name: Upload coverage
      uses: codecov/codecov-action@v1
      with:
        file: ./coverage.xml
```

### Docker Testing
```dockerfile
# Dockerfile.test
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["pytest", "tests/", "-v"]
```

```yaml
# docker-compose.test.yml
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile.test
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/testdb
    depends_on:
      - db
  
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: testdb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
```

## Ejercicios Prácticos

### Ejercicio 1: Testing de API Completa
```python
class TestEcommerceAPI:
    def test_complete_purchase_flow(self, api_client):
        # 1. Register user
        user_data = {
            "username": "purchase_test_user",
            "email": "purchase@test.com",
            "password": "password123"
        }
        register_response = api_client.post("/api/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        # 2. Login
        login_response = api_client.post("/api/auth/login", json={
            "username": user_data["username"],
            "password": user_data["password"]
        })
        assert login_response.status_code == 200
        token = login_response.json()["token"]
        api_client.set_auth_token(token)
        
        # 3. Browse products
        products_response = api_client.get("/api/products")
        assert products_response.status_code == 200
        products = products_response.json()["products"]
        assert len(products) > 0
        
        # 4. Add to cart
        product_id = products[0]["id"]
        cart_data = {"product_id": product_id, "quantity": 2}
        cart_response = api_client.post("/api/cart/items", json=cart_data)
        assert cart_response.status_code == 201
        
        # 5. Create order
        order_data = {"shipping_address": "123 Test St"}
        order_response = api_client.post("/api/orders", json=order_data)
        assert order_response.status_code == 201
        
        # 6. Verify order
        order_id = order_response.json()["id"]
        get_order_response = api_client.get(f"/api/orders/{order_id}")
        assert get_order_response.status_code == 200
        order = get_order_response.json()
        assert order["status"] == "pending"
```

### Ejercicio 2: Performance Testing Avanzado
```python
class TestPerformanceScenarios:
    def test_concurrent_user_registration(self, benchmark):
        import threading
        import time
        
        def register_user(user_id):
            api_client = APITestClient("http://localhost:5000")
            user_data = {
                "username": f"concurrent_user_{user_id}",
                "email": f"concurrent_{user_id}@test.com",
                "password": "password123"
            }
            return api_client.post("/api/auth/register", json=user_data)
        
        def concurrent_registration():
            threads = []
            results = []
            
            for i in range(10):
                thread = threading.Thread(
                    target=lambda i=i: results.append(register_user(i))
                )
                threads.append(thread)
                thread.start()
            
            for thread in threads:
                thread.join()
            
            return results
        
        results = benchmark(concurrent_registration)
        assert len(results) == 10
        assert all(r.status_code == 201 for r in results)
    
    def test_database_performance_under_load(self, benchmark):
        from sqlalchemy import create_engine, text
        
        engine = create_engine("postgresql://user:pass@localhost/testdb")
        
        def heavy_query():
            with engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT u.username, COUNT(o.id) as order_count
                    FROM users u
                    LEFT JOIN orders o ON u.id = o.user_id
                    GROUP BY u.id, u.username
                    ORDER BY order_count DESC
                    LIMIT 100
                """))
                return result.fetchall()
        
        result = benchmark(heavy_query)
        assert len(result) <= 100
```

### Ejercicio 3: Security Testing Completo
```python
class TestComprehensiveSecurity:
    def test_authentication_security(self, api_client):
        # Test weak passwords
        weak_passwords = ["123", "password", "admin", "qwerty"]
        
        for password in weak_passwords:
            user_data = {
                "username": f"weak_pass_user_{password}",
                "email": f"weak_{password}@test.com",
                "password": password
            }
            response = api_client.post("/api/auth/register", json=user_data)
            # Should reject weak passwords
            assert response.status_code == 400
    
    def test_authorization_security(self, api_client, auth_token):
        api_client.set_auth_token(auth_token)
        
        # Test access to other users' data
        response = api_client.get("/api/users/999")  # Non-existent user
        assert response.status_code == 404
        
        # Test admin-only endpoints
        response = api_client.get("/api/admin/users")
        assert response.status_code == 403
    
    def test_input_validation(self, api_client):
        # Test various malicious inputs
        malicious_inputs = [
            {"email": "not_an_email"},
            {"username": "a" * 1000},  # Too long
            {"password": ""},  # Empty password
            {"age": "not_a_number"},
            {"price": -100}  # Negative price
        ]
        
        for input_data in malicious_inputs:
            response = api_client.post("/api/users", json=input_data)
            assert response.status_code == 400
```

## Resumen de la Clase

En esta clase hemos cubierto los fundamentos de testing de integración en Python:

### Conceptos Clave:
1. **Testing de APIs**: Cliente de testing, fixtures, testing de endpoints
2. **Testing de Microservicios**: Mocking, comunicación entre servicios
3. **Performance Testing**: Load testing, benchmarking
4. **Security Testing**: Vulnerabilidades, rate limiting
5. **CI/CD Integration**: GitHub Actions, Docker testing

### Habilidades Desarrolladas:
- Implementar testing completo de APIs RESTful
- Realizar testing de microservicios con mocking
- Ejecutar performance testing y load testing
- Implementar security testing comprehensivo
- Integrar testing en pipelines de CI/CD
- Crear tests automatizados para flujos complejos

### Próximos Pasos:
En la siguiente clase exploraremos **CI/CD y DevOps** para automatizar el despliegue y gestión de aplicaciones empresariales.

---

**Navegación:**
- [← Clase 4: Seguridad y Criptografía](clase_4_seguridad_criptografia.md)
- [Clase 6: CI/CD y DevOps →](clase_6_ci_cd_devops.md)
- [← Volver al README del Módulo 5](README.md)
