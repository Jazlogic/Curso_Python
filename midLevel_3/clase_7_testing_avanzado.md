# Clase 7: Testing Avanzado

## Objetivos de la Clase
- Implementar testing de integración
- Usar testing de performance
- Implementar testing de seguridad
- Usar testing de UI/UX
- Automatizar testing completo

## 1. Testing de Integración

### Testing de APIs
```python
# testing/integration_tests.py
import pytest
import requests
from unittest.mock import patch, MagicMock
from flask import Flask
from app import create_app, db
import json

class TestAPIIntegration:
    @pytest.fixture
    def app(self):
        """Crear aplicación de prueba"""
        app = create_app('testing')
        with app.app_context():
            db.create_all()
            yield app
            db.drop_all()
    
    @pytest.fixture
    def client(self, app):
        """Cliente de prueba"""
        return app.test_client()
    
    @pytest.fixture
    def auth_headers(self):
        """Headers de autenticación"""
        return {'Authorization': 'Bearer test-token'}
    
    def test_user_registration(self, client):
        """Test de registro de usuario"""
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123'
        }
        
        response = client.post('/api/auth/register', 
                             json=user_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'User registered successfully'
        assert 'user_id' in data
    
    def test_user_login(self, client):
        """Test de login de usuario"""
        # Primero registrar usuario
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123'
        }
        client.post('/api/auth/register', json=user_data)
        
        # Luego hacer login
        login_data = {
            'email': 'test@example.com',
            'password': 'password123'
        }
        
        response = client.post('/api/auth/login',
                             json=login_data,
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'access_token' in data
    
    def test_protected_endpoint(self, client, auth_headers):
        """Test de endpoint protegido"""
        response = client.get('/api/user/profile', headers=auth_headers)
        assert response.status_code == 200
    
    def test_database_integration(self, client):
        """Test de integración con base de datos"""
        # Crear producto
        product_data = {
            'name': 'Test Product',
            'price': 99.99,
            'description': 'Test description'
        }
        
        response = client.post('/api/products',
                             json=product_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        
        # Obtener producto
        product_id = json.loads(response.data)['id']
        response = client.get(f'/api/products/{product_id}')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['name'] == 'Test Product'
        assert data['price'] == 99.99

class TestExternalAPIIntegration:
    """Test de integración con APIs externas"""
    
    @patch('requests.get')
    def test_external_api_call(self, mock_get):
        """Test de llamada a API externa"""
        # Mock de respuesta
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'data': 'test data'}
        mock_get.return_value = mock_response
        
        # Hacer llamada
        response = requests.get('https://api.external.com/data')
        
        assert response.status_code == 200
        assert response.json()['data'] == 'test data'
        mock_get.assert_called_once_with('https://api.external.com/data')
    
    @patch('requests.post')
    def test_external_api_error_handling(self, mock_post):
        """Test de manejo de errores en API externa"""
        # Mock de error
        mock_post.side_effect = requests.exceptions.RequestException("Connection error")
        
        # Verificar que se maneja el error correctamente
        with pytest.raises(requests.exceptions.RequestException):
            requests.post('https://api.external.com/data', json={'test': 'data'})
```

## 2. Testing de Performance

### Load Testing con Locust
```python
# testing/performance_tests.py
from locust import HttpUser, task, between
import random

class WebsiteUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Inicialización del usuario"""
        # Login al inicio
        self.client.post("/api/auth/login", {
            "email": "test@example.com",
            "password": "password123"
        })
    
    @task(3)
    def view_products(self):
        """Ver productos (alta frecuencia)"""
        self.client.get("/api/products")
    
    @task(2)
    def view_product_detail(self):
        """Ver detalle de producto"""
        product_id = random.randint(1, 100)
        self.client.get(f"/api/products/{product_id}")
    
    @task(1)
    def create_order(self):
        """Crear orden (baja frecuencia)"""
        order_data = {
            "product_id": random.randint(1, 100),
            "quantity": random.randint(1, 5)
        }
        self.client.post("/api/orders", json=order_data)
    
    @task(1)
    def search_products(self):
        """Buscar productos"""
        search_term = random.choice(["laptop", "phone", "book", "shirt"])
        self.client.get(f"/api/products/search?q={search_term}")

class APIUser(HttpUser):
    wait_time = between(0.1, 0.5)  # Más rápido para APIs
    
    @task(5)
    def get_user_data(self):
        """Obtener datos de usuario"""
        headers = {"Authorization": "Bearer test-token"}
        self.client.get("/api/user/profile", headers=headers)
    
    @task(3)
    def update_user_data(self):
        """Actualizar datos de usuario"""
        headers = {"Authorization": "Bearer test-token"}
        data = {"name": "Updated Name"}
        self.client.put("/api/user/profile", json=data, headers=headers)
    
    @task(2)
    def get_orders(self):
        """Obtener órdenes"""
        headers = {"Authorization": "Bearer test-token"}
        self.client.get("/api/orders", headers=headers)

# Configuración de Locust
class PerformanceTest:
    def __init__(self):
        self.results = {}
    
    def run_load_test(self, target_url, users, spawn_rate, duration):
        """Ejecutar test de carga"""
        import subprocess
        
        cmd = [
            "locust",
            "-f", "performance_tests.py",
            "--host", target_url,
            "--users", str(users),
            "--spawn-rate", str(spawn_rate),
            "--run-time", f"{duration}s",
            "--headless",
            "--html", "load_test_results.html"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result
    
    def analyze_results(self, results_file):
        """Analizar resultados del test"""
        # Aquí se implementaría el análisis de resultados
        pass
```

### Performance Testing con pytest-benchmark
```python
# testing/benchmark_tests.py
import pytest
import time
from app import create_app, db
from app.models import User, Product

class TestPerformance:
    @pytest.fixture
    def app(self):
        app = create_app('testing')
        with app.app_context():
            db.create_all()
            yield app
            db.drop_all()
    
    def test_database_query_performance(self, app, benchmark):
        """Test de rendimiento de consultas a BD"""
        with app.app_context():
            # Crear datos de prueba
            for i in range(1000):
                user = User(username=f'user{i}', email=f'user{i}@example.com')
                db.session.add(user)
            db.session.commit()
            
            # Benchmark de consulta
            def query_users():
                return User.query.filter(User.username.like('user%')).all()
            
            result = benchmark(query_users)
            assert len(result) == 1000
    
    def test_api_response_time(self, app, benchmark):
        """Test de tiempo de respuesta de API"""
        client = app.test_client()
        
        def api_call():
            return client.get('/api/products')
        
        result = benchmark(api_call)
        assert result.status_code == 200
    
    def test_memory_usage(self, app):
        """Test de uso de memoria"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        with app.app_context():
            # Operación que consume memoria
            products = []
            for i in range(10000):
                product = Product(
                    name=f'Product {i}',
                    price=random.uniform(10, 1000)
                )
                products.append(product)
            
            final_memory = process.memory_info().rss
            memory_increase = final_memory - initial_memory
            
            # Verificar que el aumento de memoria es razonable (< 100MB)
            assert memory_increase < 100 * 1024 * 1024
```

## 3. Testing de Seguridad

### Security Testing
```python
# testing/security_tests.py
import pytest
import requests
from flask import Flask
import json

class TestSecurity:
    @pytest.fixture
    def app(self):
        return create_app('testing')
    
    @pytest.fixture
    def client(self, app):
        return app.test_client()
    
    def test_sql_injection_protection(self, client):
        """Test de protección contra SQL injection"""
        malicious_inputs = [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "' UNION SELECT * FROM users --",
            "admin'--"
        ]
        
        for malicious_input in malicious_inputs:
            response = client.get(f'/api/products/search?q={malicious_input}')
            # Debería devolver 400 o no encontrar resultados
            assert response.status_code in [200, 400, 404]
    
    def test_xss_protection(self, client):
        """Test de protección contra XSS"""
        xss_payloads = [
            "<script>alert('xss')</script>",
            "javascript:alert('xss')",
            "<img src=x onerror=alert('xss')>",
            "<iframe src=javascript:alert('xss')>"
        ]
        
        for payload in xss_payloads:
            response = client.post('/api/products', json={
                'name': payload,
                'description': payload
            })
            # Debería rechazar o escapar el input
            assert response.status_code in [400, 422]
    
    def test_authentication_required(self, client):
        """Test de endpoints que requieren autenticación"""
        protected_endpoints = [
            '/api/user/profile',
            '/api/orders',
            '/api/admin/users'
        ]
        
        for endpoint in protected_endpoints:
            response = client.get(endpoint)
            assert response.status_code == 401
    
    def test_csrf_protection(self, client):
        """Test de protección CSRF"""
        # Intentar hacer POST sin token CSRF
        response = client.post('/api/orders', json={
            'product_id': 1,
            'quantity': 1
        })
        assert response.status_code == 400  # Debería requerir token CSRF
    
    def test_rate_limiting(self, client):
        """Test de rate limiting"""
        # Hacer muchas requests rápidamente
        for _ in range(100):
            response = client.get('/api/products')
            if response.status_code == 429:  # Rate limit exceeded
                break
        else:
            pytest.fail("Rate limiting not working")
    
    def test_input_validation(self, client):
        """Test de validación de entrada"""
        invalid_inputs = [
            {'email': 'invalid-email'},
            {'password': '123'},  # Muy corta
            {'age': 'not-a-number'},
            {'price': -100}  # Negativo
        ]
        
        for invalid_input in invalid_inputs:
            response = client.post('/api/users', json=invalid_input)
            assert response.status_code == 400

class TestPenetrationTesting:
    """Tests de penetración básicos"""
    
    def test_directory_traversal(self, client):
        """Test de directory traversal"""
        malicious_paths = [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32\\config\\sam",
            "....//....//....//etc/passwd"
        ]
        
        for path in malicious_paths:
            response = client.get(f'/api/files/{path}')
            assert response.status_code in [400, 404, 403]
    
    def test_http_methods(self, client):
        """Test de métodos HTTP permitidos"""
        endpoint = '/api/users'
        
        # Métodos que deberían estar permitidos
        allowed_methods = ['GET', 'POST']
        # Métodos que deberían estar prohibidos
        forbidden_methods = ['PUT', 'DELETE', 'PATCH', 'OPTIONS']
        
        for method in allowed_methods:
            response = client.open(endpoint, method=method)
            assert response.status_code != 405
        
        for method in forbidden_methods:
            response = client.open(endpoint, method=method)
            assert response.status_code == 405
```

## 4. Testing de UI/UX

### Selenium Testing
```python
# testing/ui_tests.py
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

class TestUI:
    @pytest.fixture
    def driver(self):
        """Configurar driver de Selenium"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Ejecutar sin interfaz
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        yield driver
        driver.quit()
    
    def test_homepage_loads(self, driver):
        """Test de carga de página principal"""
        driver.get("http://localhost:5000")
        
        # Verificar que la página carga
        assert "MyApp" in driver.title
        
        # Verificar elementos importantes
        assert driver.find_element(By.ID, "navbar")
        assert driver.find_element(By.CLASS_NAME, "hero-section")
    
    def test_user_registration_flow(self, driver):
        """Test del flujo de registro de usuario"""
        driver.get("http://localhost:5000/register")
        
        # Llenar formulario
        driver.find_element(By.NAME, "username").send_keys("testuser")
        driver.find_element(By.NAME, "email").send_keys("test@example.com")
        driver.find_element(By.NAME, "password").send_keys("password123")
        
        # Enviar formulario
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Verificar redirección
        WebDriverWait(driver, 10).until(
            EC.url_contains("/dashboard")
        )
        
        # Verificar mensaje de éxito
        success_message = driver.find_element(By.CLASS_NAME, "alert-success")
        assert "Registration successful" in success_message.text
    
    def test_product_search(self, driver):
        """Test de búsqueda de productos"""
        driver.get("http://localhost:5000/products")
        
        # Buscar producto
        search_box = driver.find_element(By.NAME, "search")
        search_box.send_keys("laptop")
        search_box.submit()
        
        # Verificar resultados
        results = driver.find_elements(By.CLASS_NAME, "product-card")
        assert len(results) > 0
        
        # Verificar que los resultados contienen "laptop"
        for result in results:
            product_name = result.find_element(By.CLASS_NAME, "product-name")
            assert "laptop" in product_name.text.lower()
    
    def test_responsive_design(self, driver):
        """Test de diseño responsivo"""
        driver.get("http://localhost:5000")
        
        # Test en desktop
        driver.set_window_size(1920, 1080)
        desktop_nav = driver.find_element(By.CLASS_NAME, "desktop-nav")
        assert desktop_nav.is_displayed()
        
        # Test en mobile
        driver.set_window_size(375, 667)
        mobile_menu = driver.find_element(By.CLASS_NAME, "mobile-menu")
        assert mobile_menu.is_displayed()
    
    def test_accessibility(self, driver):
        """Test de accesibilidad básica"""
        driver.get("http://localhost:5000")
        
        # Verificar que hay alt text en imágenes
        images = driver.find_elements(By.TAG_NAME, "img")
        for img in images:
            alt_text = img.get_attribute("alt")
            assert alt_text is not None and alt_text != ""
        
        # Verificar que hay labels en formularios
        inputs = driver.find_elements(By.TAG_NAME, "input")
        for input_field in inputs:
            if input_field.get_attribute("type") not in ["hidden", "submit"]:
                label = driver.find_element(By.CSS_SELECTOR, f"label[for='{input_field.get_attribute('id')}']")
                assert label is not None
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Test de Integración Completo
```python
# ejercicio_integration_test.py
import pytest
from flask import Flask
from app import create_app, db
from app.models import User, Product, Order

class TestEcommerceIntegration:
    @pytest.fixture
    def app(self):
        app = create_app('testing')
        with app.app_context():
            db.create_all()
            yield app
            db.drop_all()
    
    @pytest.fixture
    def client(self, app):
        return app.test_client()
    
    @pytest.fixture
    def auth_token(self, client):
        # Crear usuario y obtener token
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123'
        }
        client.post('/api/auth/register', json=user_data)
        
        login_response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        return json.loads(login_response.data)['access_token']
    
    def test_complete_purchase_flow(self, client, auth_token):
        """Test del flujo completo de compra"""
        headers = {'Authorization': f'Bearer {auth_token}'}
        
        # 1. Crear producto
        product_data = {
            'name': 'Test Product',
            'price': 99.99,
            'description': 'Test description'
        }
        product_response = client.post('/api/products', json=product_data, headers=headers)
        product_id = json.loads(product_response.data)['id']
        
        # 2. Crear orden
        order_data = {
            'product_id': product_id,
            'quantity': 2
        }
        order_response = client.post('/api/orders', json=order_data, headers=headers)
        assert order_response.status_code == 201
        
        order_id = json.loads(order_response.data)['id']
        
        # 3. Verificar orden
        order_detail = client.get(f'/api/orders/{order_id}', headers=headers)
        assert order_detail.status_code == 200
        
        order_data = json.loads(order_detail.data)
        assert order_data['total_amount'] == 199.98
        assert order_data['status'] == 'pending'
        
        # 4. Confirmar orden
        confirm_response = client.put(f'/api/orders/{order_id}/confirm', headers=headers)
        assert confirm_response.status_code == 200
        
        # 5. Verificar estado final
        final_order = client.get(f'/api/orders/{order_id}', headers=headers)
        final_data = json.loads(final_order.data)
        assert final_data['status'] == 'confirmed'

if __name__ == '__main__':
    pytest.main([__file__])
```

### Ejercicio 2: Test de Performance
```python
# ejercicio_performance_test.py
import time
import threading
import requests
from concurrent.futures import ThreadPoolExecutor

class PerformanceTest:
    def __init__(self, base_url):
        self.base_url = base_url
        self.results = []
    
    def make_request(self, endpoint):
        """Hacer una request y medir tiempo"""
        start_time = time.time()
        try:
            response = requests.get(f"{self.base_url}{endpoint}")
            end_time = time.time()
            
            return {
                'endpoint': endpoint,
                'status_code': response.status_code,
                'response_time': end_time - start_time,
                'success': response.status_code == 200
            }
        except Exception as e:
            end_time = time.time()
            return {
                'endpoint': endpoint,
                'status_code': None,
                'response_time': end_time - start_time,
                'success': False,
                'error': str(e)
            }
    
    def run_concurrent_test(self, endpoint, num_requests, max_workers=10):
        """Ejecutar test concurrente"""
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(self.make_request, endpoint) for _ in range(num_requests)]
            results = [future.result() for future in futures]
        
        return results
    
    def analyze_results(self, results):
        """Analizar resultados"""
        successful_requests = [r for r in results if r['success']]
        failed_requests = [r for r in results if not r['success']]
        
        if successful_requests:
            response_times = [r['response_time'] for r in successful_requests]
            
            analysis = {
                'total_requests': len(results),
                'successful_requests': len(successful_requests),
                'failed_requests': len(failed_requests),
                'success_rate': len(successful_requests) / len(results),
                'avg_response_time': sum(response_times) / len(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'errors': [r.get('error') for r in failed_requests if 'error' in r]
            }
        else:
            analysis = {
                'total_requests': len(results),
                'successful_requests': 0,
                'failed_requests': len(failed_requests),
                'success_rate': 0,
                'errors': [r.get('error') for r in failed_requests if 'error' in r]
            }
        
        return analysis

# Uso
if __name__ == '__main__':
    test = PerformanceTest('http://localhost:5000')
    
    # Test de endpoints
    endpoints = ['/api/products', '/api/users', '/api/orders']
    
    for endpoint in endpoints:
        print(f"\nTesting {endpoint}")
        results = test.run_concurrent_test(endpoint, 100, max_workers=20)
        analysis = test.analyze_results(results)
        
        print(f"Success Rate: {analysis['success_rate']:.2%}")
        print(f"Average Response Time: {analysis['avg_response_time']:.3f}s")
        print(f"Min Response Time: {analysis['min_response_time']:.3f}s")
        print(f"Max Response Time: {analysis['max_response_time']:.3f}s")
```

## Resumen de la Clase

En esta clase hemos cubierto Testing Avanzado:

### Conceptos Clave:
1. **Testing de Integración**: APIs, bases de datos, servicios externos
2. **Performance Testing**: Load testing, benchmarking, análisis de rendimiento
3. **Security Testing**: Penetration testing, vulnerabilidades, protección
4. **UI/UX Testing**: Selenium, accesibilidad, diseño responsivo
5. **Automatización**: CI/CD, reporting, análisis de resultados

### Habilidades Desarrolladas:
- Implementar tests de integración completos
- Realizar testing de performance
- Ejecutar tests de seguridad
- Automatizar testing de UI/UX
- Analizar y reportar resultados de testing

### Próximos Pasos:
En la siguiente clase exploraremos Arquitectura de Software.

---

**Navegación:**
- [← Clase 6: Seguridad Avanzada](clase_6_seguridad_avanzada.md)
- [Clase 8: Arquitectura de Software →](clase_8_arquitectura_software.md)
- [← Volver al README del Módulo 6](README.md)
