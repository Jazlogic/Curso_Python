# Clase 7: Testing Avanzado

## Descripción
Estrategias avanzadas de testing para sistemas empresariales de alta escala, incluyendo testing de integración, testing de rendimiento y testing de seguridad.

## Contenido

### 1. Testing de Integración Avanzado
- **Testing de Microservicios**: Contract testing, service virtualization
- **Testing de APIs**: API testing frameworks, mocking avanzado
- **Testing de Bases de Datos**: Testcontainers, fixtures, rollbacks

### 2. Testing de Rendimiento
- **Load Testing**: Locust, JMeter, Artillery
- **Stress Testing**: Límites del sistema, degradación gradual
- **Performance Testing**: Métricas de latencia, throughput, escalabilidad

### 3. Testing de Seguridad
- **Security Testing**: OWASP ZAP, Bandit, safety checks
- **Penetration Testing**: Simulación de ataques, vulnerabilidades
- **Compliance Testing**: Verificación de estándares de seguridad

### 4. Testing de Infraestructura
- **Infrastructure Testing**: Testinfra, Molecule, Goss
- **Configuration Testing**: Validación de configuraciones, drift detection
- **Deployment Testing**: Testing de pipelines CI/CD

## Implementación en Python

### Framework de Testing Avanzado

```python
import pytest
import asyncio
import time
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from unittest.mock import Mock, patch, MagicMock
import requests
import json
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import threading
import multiprocessing

@dataclass
class TestResult:
    name: str
    status: str  # "passed", "failed", "skipped"
    duration: float
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = None

class AdvancedTestFramework:
    def __init__(self):
        self.test_results: List[TestResult] = []
        self.test_suites: Dict[str, List[callable]] = {}
        self.performance_metrics: Dict[str, List[float]] = {}
        self.security_checks: List[Dict] = []
        
    def register_test_suite(self, name: str, tests: List[callable]):
        """Registra suite de tests"""
        self.test_suites[name] = tests
    
    async def run_test_suite(self, suite_name: str) -> List[TestResult]:
        """Ejecuta suite de tests de forma asíncrona"""
        if suite_name not in self.test_suites:
            raise ValueError(f"Suite '{suite_name}' no encontrada")
        
        tests = self.test_suites[suite_name]
        results = []
        
        for test in tests:
            start_time = time.time()
            try:
                if asyncio.iscoroutinefunction(test):
                    await test()
                    status = "passed"
                    error = None
                else:
                    test()
                    status = "passed"
                    error = None
            except Exception as e:
                status = "failed"
                error = str(e)
            
            duration = time.time() - start_time
            result = TestResult(
                name=test.__name__,
                status=status,
                duration=duration,
                error_message=error
            )
            results.append(result)
            self.test_results.append(result)
        
        return results
    
    def run_performance_test(self, test_func: callable, iterations: int = 100) -> Dict[str, float]:
        """Ejecuta test de rendimiento"""
        durations = []
        
        for _ in range(iterations):
            start_time = time.time()
            test_func()
            duration = time.time() - start_time
            durations.append(duration)
        
        # Calcular métricas
        avg_duration = sum(durations) / len(durations)
        min_duration = min(durations)
        max_duration = max(durations)
        p95_duration = sorted(durations)[int(len(durations) * 0.95)]
        
        metrics = {
            "iterations": iterations,
            "avg_duration": avg_duration,
            "min_duration": min_duration,
            "max_duration": max_duration,
            "p95_duration": p95_duration,
            "throughput": iterations / sum(durations)
        }
        
        self.performance_metrics[test_func.__name__] = metrics
        return metrics
    
    def run_load_test(self, test_func: callable, concurrent_users: int, duration: int) -> Dict[str, Any]:
        """Ejecuta test de carga con usuarios concurrentes"""
        results = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "response_times": [],
            "errors": []
        }
        
        def worker():
            end_time = time.time() + duration
            while time.time() < end_time:
                start_time = time.time()
                try:
                    test_func()
                    results["successful_requests"] += 1
                    response_time = time.time() - start_time
                    results["response_times"].append(response_time)
                except Exception as e:
                    results["failed_requests"] += 1
                    results["errors"].append(str(e))
                
                results["total_requests"] += 1
        
        # Ejecutar workers concurrentes
        threads = []
        for _ in range(concurrent_users):
            thread = threading.Thread(target=worker)
            thread.start()
            threads.append(thread)
        
        # Esperar que terminen
        for thread in threads:
            thread.join()
        
        # Calcular métricas finales
        if results["response_times"]:
            results["avg_response_time"] = sum(results["response_times"]) / len(results["response_times"])
            results["min_response_time"] = min(results["response_times"])
            results["max_response_time"] = max(results["response_times"])
            results["requests_per_second"] = results["total_requests"] / duration
        
        return results

class SecurityTestingFramework:
    def __init__(self):
        self.vulnerability_checks: List[Dict] = []
        self.security_rules: List[Dict] = []
        
    def add_security_rule(self, rule_name: str, check_func: callable, severity: str = "medium"):
        """Agrega regla de seguridad"""
        rule = {
            "name": rule_name,
            "check_func": check_func,
            "severity": severity,
            "enabled": True
        }
        self.security_rules.append(rule)
    
    def run_security_audit(self, target_system: Any) -> List[Dict]:
        """Ejecuta auditoría de seguridad"""
        results = []
        
        for rule in self.security_rules:
            if not rule["enabled"]:
                continue
            
            try:
                check_result = rule["check_func"](target_system)
                result = {
                    "rule": rule["name"],
                    "severity": rule["severity"],
                    "status": "passed" if check_result else "failed",
                    "description": f"Security check: {rule['name']}"
                }
            except Exception as e:
                result = {
                    "rule": rule["name"],
                    "severity": rule["severity"],
                    "status": "error",
                    "description": f"Error in security check: {str(e)}"
                }
            
            results.append(result)
            self.vulnerability_checks.append(result)
        
        return results
    
    def check_sql_injection(self, api_endpoint: str) -> bool:
        """Verifica vulnerabilidad de SQL injection"""
        payloads = ["' OR 1=1--", "'; DROP TABLE users--", "' UNION SELECT * FROM users--"]
        
        for payload in payloads:
            try:
                response = requests.post(api_endpoint, json={"input": payload})
                if "error" in response.text.lower() or "sql" in response.text.lower():
                    return False  # Vulnerable
            except:
                pass
        
        return True  # Seguro
    
    def check_xss_vulnerability(self, api_endpoint: str) -> bool:
        """Verifica vulnerabilidad XSS"""
        payloads = ["<script>alert('xss')</script>", "<img src=x onerror=alert('xss')>"]
        
        for payload in payloads:
            try:
                response = requests.post(api_endpoint, json={"input": payload})
                if payload in response.text:
                    return False  # Vulnerable
            except:
                pass
        
        return True  # Seguro

class IntegrationTestFramework:
    def __init__(self):
        self.mock_services: Dict[str, Mock] = {}
        self.test_data: Dict[str, Any] = {}
        self.cleanup_tasks: List[callable] = []
        
    def mock_service(self, service_name: str, responses: Dict[str, Any]):
        """Crea mock de servicio"""
        mock_service = Mock()
        
        for endpoint, response in responses.items():
            if isinstance(response, dict):
                mock_service.get.return_value = Mock(json=lambda: response)
                mock_service.post.return_value = Mock(json=lambda: response)
            else:
                mock_service.get.return_value = Mock(text=response)
                mock_service.post.return_value = Mock(text=response)
        
        self.mock_services[service_name] = mock_service
        return mock_service
    
    def setup_test_data(self, data_type: str, data: Any):
        """Configura datos de test"""
        self.test_data[data_type] = data
    
    def cleanup_test_data(self):
        """Limpia datos de test"""
        for task in self.cleanup_tasks:
            try:
                task()
            except Exception as e:
                print(f"Error en cleanup: {e}")
        
        self.cleanup_tasks.clear()
        self.test_data.clear()
    
    def add_cleanup_task(self, task: callable):
        """Agrega tarea de limpieza"""
        self.cleanup_tasks.append(task)

# Ejercicio 1: Testing de Rendimiento de API
def ejercicio_testing_rendimiento_api():
    """Implementa testing de rendimiento para API"""
    framework = AdvancedTestFramework()
    
    # Simular API call
    def api_call():
        time.sleep(random.uniform(0.01, 0.1))  # Simular latencia
    
    # Test de rendimiento
    metrics = framework.run_performance_test(api_call, iterations=50)
    print("=== Métricas de Rendimiento ===")
    for key, value in metrics.items():
        print(f"{key}: {value}")
    
    # Test de carga
    load_results = framework.run_load_test(api_call, concurrent_users=10, duration=5)
    print("\n=== Resultados de Carga ===")
    for key, value in load_results.items():
        if key != "response_times":
            print(f"{key}: {value}")
    
    return framework

# Ejercicio 2: Testing de Seguridad
def ejercicio_testing_seguridad():
    """Implementa testing de seguridad"""
    security_framework = SecurityTestingFramework()
    
    # Agregar reglas de seguridad
    security_framework.add_security_rule(
        "sql_injection_check",
        lambda x: security_framework.check_sql_injection("http://api.example.com/endpoint"),
        "high"
    )
    
    security_framework.add_security_rule(
        "xss_check",
        lambda x: security_framework.check_xss_vulnerability("http://api.example.com/endpoint"),
        "medium"
    )
    
    # Ejecutar auditoría
    audit_results = security_framework.run_security_audit("target_system")
    
    print("=== Resultados de Auditoría de Seguridad ===")
    for result in audit_results:
        print(f"Regla: {result['rule']}")
        print(f"Severidad: {result['severity']}")
        print(f"Estado: {result['status']}")
        print(f"Descripción: {result['description']}")
        print("---")
    
    return security_framework

# Ejercicio 3: Testing de Integración
def ejercicio_testing_integracion():
    """Implementa testing de integración"""
    integration_framework = IntegrationTestFramework()
    
    # Mock de servicio externo
    mock_user_service = integration_framework.mock_service("user_service", {
        "/users/1": {"id": 1, "name": "John Doe", "email": "john@example.com"},
        "/users/2": {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}
    })
    
    # Configurar datos de test
    integration_framework.setup_test_data("test_users", [
        {"id": 1, "name": "Test User 1"},
        {"id": 2, "name": "Test User 2"}
    ])
    
    # Simular test de integración
    def test_user_integration():
        # Simular llamada a servicio
        user_response = mock_user_service.get("/users/1")
        user_data = user_response.json()
        
        assert user_data["id"] == 1
        assert user_data["name"] == "John Doe"
        print("Test de integración exitoso")
    
    # Ejecutar test
    test_user_integration()
    
    # Limpiar
    integration_framework.cleanup_test_data()
    
    return integration_framework

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Testing de Rendimiento ===")
    framework = ejercicio_testing_rendimiento_api()
    
    print("\n=== Ejercicio 2: Testing de Seguridad ===")
    security_framework = ejercicio_testing_seguridad()
    
    print("\n=== Ejercicio 3: Testing de Integración ===")
    integration_framework = ejercicio_testing_integracion()
```

## Ejercicios Prácticos

### Ejercicio 1: Testing de Rendimiento de API
Implementa testing de rendimiento y carga para APIs con métricas detalladas.

### Ejercicio 2: Testing de Seguridad
Crea framework de testing de seguridad con verificación de vulnerabilidades comunes.

### Ejercicio 3: Testing de Integración
Implementa testing de integración con mocking de servicios y limpieza automática.

## Navegación
- [README.md](README.md) - Módulo 9: Senior 3
- [Clase 6: Monitoreo y Observabilidad](clase_6_monitoreo_observabilidad.md)
- [Clase 8: Patrones Avanzados](clase_8_patrones_avanzados.md)
- [Volver al Módulo 8](../senior_2/README.md)
- [Ir al Módulo 10](../senior_4/README.md)
- [Volver al Inicio](../../README.md)
