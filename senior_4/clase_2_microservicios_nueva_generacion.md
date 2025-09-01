# Clase 2: Microservicios de Nueva Generación

## Descripción
Arquitecturas de microservicios de 4ª generación con service mesh avanzado, comunicación inter-servicios de ultra-baja latencia, y sistemas auto-organizativos que se descubren y curan automáticamente.

## Contenido

### 1. Service Mesh Avanzado
- **Istio Enterprise**: Control de tráfico avanzado y políticas de seguridad
- **Linkerd Enterprise**: Observabilidad de ultra-alta resolución
- **Consul Connect**: Service discovery y configuración distribuida
- **Service Mesh de Nueva Generación**: Patrones emergentes

### 2. Arquitecturas de 4ª Generación
- **Microservicios Sin Servidor**: Serverless microservices
- **Microservicios de Eventos**: Event-driven microservices
- **Microservicios de Datos**: Data-centric microservices
- **Microservicios de IA/ML**: AI-powered microservices

### 3. Comunicación Ultra-Baja Latencia
- **gRPC++**: Optimizaciones de ultra-alta velocidad
- **Protocol Buffers v3**: Serialización de nueva generación
- **Zero-Copy Communication**: Transferencia de datos sin copia
- **Shared Memory**: Comunicación inter-proceso de ultra-baja latencia

### 4. Auto-Discovery y Auto-Healing
- **Service Discovery Automático**: Detección automática de servicios
- **Health Checking Inteligente**: Verificación de salud basada en ML
- **Auto-Recovery**: Recuperación automática de fallos
- **Load Balancing Adaptativo**: Balanceo de carga que se adapta automáticamente

## Implementación en Python

### Sistema de Microservicios de Nueva Generación

```python
import asyncio
import time
import uuid
import json
import logging
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import numpy as np
import threading
from concurrent.futures import ThreadPoolExecutor
import socket
import ssl
import hashlib
from enum import Enum

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ServiceStatus(Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    STARTING = "starting"
    STOPPING = "stopping"
    UNKNOWN = "unknown"

class ServiceType(Enum):
    REST_API = "rest_api"
    GRPC_SERVICE = "grpc_service"
    EVENT_PROCESSOR = "event_processor"
    DATA_SERVICE = "data_service"
    AI_ML_SERVICE = "ai_ml_service"

@dataclass
class ServiceHealth:
    status: ServiceStatus
    response_time: float
    error_rate: float
    cpu_usage: float
    memory_usage: float
    last_check: datetime
    consecutive_failures: int = 0

@dataclass
class ServiceEndpoint:
    host: str
    port: int
    protocol: str
    health_check_url: str
    load_balancer_weight: float = 1.0

class NextGenMicroservice:
    def __init__(self, service_id: str, service_type: ServiceType, endpoints: List[ServiceEndpoint]):
        self.service_id = service_id
        self.service_type = service_type
        self.endpoints = endpoints
        self.health = ServiceHealth(
            status=ServiceStatus.STARTING,
            response_time=0.0,
            error_rate=0.0,
            cpu_usage=0.0,
            memory_usage=0.0,
            last_check=datetime.now()
        )
        self.metrics_history: List[Dict] = []
        self.dependencies: List[str] = []
        self.version = "1.0.0"
        self.created_at = datetime.now()
        
        # Iniciar health checking automático
        asyncio.create_task(self.auto_health_check())
    
    async def auto_health_check(self):
        """Verificación automática de salud del servicio"""
        while True:
            try:
                await self.perform_health_check()
                await asyncio.sleep(30)  # Cada 30 segundos
            except Exception as e:
                logger.error(f"Error en health check: {e}")
                await asyncio.sleep(60)
    
    async def perform_health_check(self):
        """Realiza verificación de salud del servicio"""
        try:
            # Simular health check
            start_time = time.time()
            
            # Simular respuesta del servicio
            await asyncio.sleep(0.001)  # 1ms de latencia
            
            response_time = (time.time() - start_time) * 1000  # Convertir a ms
            
            # Simular métricas del sistema
            cpu_usage = np.random.uniform(10, 80)
            memory_usage = np.random.uniform(20, 90)
            
            # Calcular error rate basado en métricas
            error_rate = 0.0
            if cpu_usage > 90 or memory_usage > 95:
                error_rate = np.random.uniform(0.1, 0.5)
            
            # Actualizar estado de salud
            if error_rate > 0.3:
                self.health.consecutive_failures += 1
                if self.health.consecutive_failures >= 3:
                    self.health.status = ServiceStatus.UNHEALTHY
            else:
                self.health.consecutive_failures = 0
                if self.health.status != ServiceStatus.HEALTHY:
                    self.health.status = ServiceStatus.HEALTHY
            
            # Actualizar métricas
            self.health.response_time = response_time
            self.health.error_rate = error_rate
            self.health.cpu_usage = cpu_usage
            self.health.memory_usage = memory_usage
            self.health.last_check = datetime.now()
            
            # Registrar métricas
            self.record_metrics()
            
        except Exception as e:
            logger.error(f"Error en health check: {e}")
            self.health.status = ServiceStatus.UNHEALTHY
            self.health.consecutive_failures += 1
    
    def record_metrics(self):
        """Registra métricas del servicio"""
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "service_id": self.service_id,
            "status": self.health.status.value,
            "response_time": self.health.response_time,
            "error_rate": self.health.error_rate,
            "cpu_usage": self.health.cpu_usage,
            "memory_usage": self.health.memory_usage
        }
        
        self.metrics_history.append(metrics)
        
        # Limpiar métricas antiguas
        if len(self.metrics_history) > 1000:
            self.metrics_history = self.metrics_history[-1000:]
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Obtiene resumen de salud del servicio"""
        return {
            "service_id": self.service_id,
            "service_type": self.service_type.value,
            "status": self.health.status.value,
            "response_time_ms": self.health.response_time,
            "error_rate_percent": self.health.error_rate * 100,
            "cpu_usage_percent": self.health.cpu_usage,
            "memory_usage_percent": self.health.memory_usage,
            "last_check": self.health.last_check.isoformat(),
            "consecutive_failures": self.health.consecutive_failures,
            "endpoints_count": len(self.endpoints)
        }

class ServiceMesh:
    def __init__(self):
        self.services: Dict[str, NextGenMicroservice] = {}
        self.routing_rules: Dict[str, Dict] = {}
        self.security_policies: Dict[str, Dict] = {}
        self.load_balancing_strategies: Dict[str, str] = {}
        self.circuit_breakers: Dict[str, Dict] = {}
        
        # Configurar políticas por defecto
        self.setup_default_policies()
    
    def setup_default_policies(self):
        """Configura políticas por defecto del service mesh"""
        # Políticas de seguridad por defecto
        self.security_policies["default"] = {
            "authentication": "required",
            "authorization": "role_based",
            "encryption": "tls_1_3",
            "rate_limiting": "enabled",
            "max_requests_per_minute": 1000
        }
        
        # Estrategias de load balancing por defecto
        self.load_balancing_strategies["default"] = "least_connections"
        
        # Circuit breakers por defecto
        self.circuit_breakers["default"] = {
            "failure_threshold": 5,
            "recovery_timeout": 60,
            "half_open_requests": 3
        }
    
    def register_service(self, service: NextGenMicroservice):
        """Registra un nuevo servicio en el mesh"""
        self.services[service.service_id] = service
        
        # Configurar políticas específicas del servicio
        self.setup_service_policies(service.service_id)
        
        logger.info(f"Service registered: {service.service_id}")
    
    def setup_service_policies(self, service_id: str):
        """Configura políticas específicas para un servicio"""
        # Configurar routing rules
        self.routing_rules[service_id] = {
            "version": "1.0.0",
            "timeout": 30.0,
            "retries": 3,
            "circuit_breaker": "enabled"
        }
        
        # Configurar load balancing específico
        if service_id.startswith("api"):
            self.load_balancing_strategies[service_id] = "round_robin"
        elif service_id.startswith("data"):
            self.load_balancing_strategies[service_id] = "consistent_hashing"
        else:
            self.load_balancing_strategies[service_id] = "least_connections"
    
    def discover_services(self, service_type: Optional[ServiceType] = None) -> List[NextGenMicroservice]:
        """Descubre servicios en el mesh"""
        discovered_services = []
        
        for service in self.services.values():
            if service_type is None or service.service_type == service_type:
                if service.health.status == ServiceStatus.HEALTHY:
                    discovered_services.append(service)
        
        return discovered_services
    
    def get_service_health(self, service_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene estado de salud de un servicio específico"""
        if service_id in self.services:
            return self.services[service_id].get_health_summary()
        return None
    
    def get_mesh_status(self) -> Dict[str, Any]:
        """Obtiene estado completo del service mesh"""
        total_services = len(self.services)
        healthy_services = len([s for s in self.services.values() if s.health.status == ServiceStatus.HEALTHY])
        unhealthy_services = len([s for s in self.services.values() if s.health.status == ServiceStatus.UNHEALTHY])
        
        return {
            "total_services": total_services,
            "healthy_services": healthy_services,
            "unhealthy_services": unhealthy_services,
            "health_percentage": (healthy_services / total_services * 100) if total_services > 0 else 0,
            "routing_rules_count": len(self.routing_rules),
            "security_policies_count": len(self.security_policies),
            "load_balancing_strategies_count": len(self.load_balancing_strategies)
        }

class AutoDiscoverySystem:
    def __init__(self):
        self.discovered_services: Dict[str, Dict] = {}
        self.service_registry: Dict[str, Dict] = {}
        self.health_checkers: Dict[str, asyncio.Task] = {}
        
    async def discover_services(self, network_range: str = "192.168.1.0/24"):
        """Descubre servicios automáticamente en la red"""
        try:
            # Simular descubrimiento de servicios en red
            discovered = [
                {"id": "service_001", "host": "192.168.1.10", "port": 8080, "type": "rest_api"},
                {"id": "service_002", "host": "192.168.1.11", "port": 8081, "type": "grpc_service"},
                {"id": "service_003", "host": "192.168.1.12", "port": 8082, "type": "event_processor"},
            ]
            
            for service in discovered:
                service_id = service["id"]
                self.discovered_services[service_id] = service
                
                # Iniciar health checking automático
                health_checker = asyncio.create_task(self.health_check_service(service_id))
                self.health_checkers[service_id] = health_checker
                
                logger.info(f"Discovered service: {service_id} at {service['host']}:{service['port']}")
                
        except Exception as e:
            logger.error(f"Error discovering services: {e}")
    
    async def health_check_service(self, service_id: str):
        """Verifica salud de un servicio descubierto"""
        while True:
            try:
                service = self.discovered_services.get(service_id)
                if service:
                    # Simular health check
                    is_healthy = np.random.choice([True, False], p=[0.9, 0.1])
                    
                    if is_healthy:
                        service["status"] = "healthy"
                        service["last_check"] = datetime.now().isoformat()
                    else:
                        service["status"] = "unhealthy"
                        service["last_check"] = datetime.now().isoformat()
                
                await asyncio.sleep(60)  # Cada minuto
                
            except Exception as e:
                logger.error(f"Error in health check for {service_id}: {e}")
                await asyncio.sleep(120)
    
    def get_discovery_summary(self) -> Dict[str, Any]:
        """Obtiene resumen del descubrimiento de servicios"""
        total_discovered = len(self.discovered_services)
        healthy_discovered = len([s for s in self.discovered_services.values() if s.get("status") == "healthy"])
        
        return {
            "total_discovered": total_discovered,
            "healthy_discovered": healthy_discovered,
            "unhealthy_discovered": total_discovered - healthy_discovered,
            "discovery_coverage": "100%" if total_discovered > 0 else "0%"
        }

class UltraLowLatencyCommunication:
    def __init__(self):
        self.connection_pool: Dict[str, Any] = {}
        self.protocol_handlers: Dict[str, Callable] = {}
        self.performance_metrics: Dict[str, List[float]] = {}
        
    async def establish_connection(self, service_id: str, endpoint: ServiceEndpoint) -> str:
        """Establece conexión de ultra-baja latencia"""
        connection_id = f"{service_id}_{endpoint.host}_{endpoint.port}"
        
        try:
            # Simular establecimiento de conexión optimizada
            await asyncio.sleep(0.001)  # 1ms de latencia
            
            # Configurar conexión para ultra-baja latencia
            connection_config = {
                "id": connection_id,
                "service_id": service_id,
                "endpoint": asdict(endpoint),
                "established_at": datetime.now().isoformat(),
                "latency_ms": 0.5,  # 0.5ms de latencia
                "status": "active"
            }
            
            self.connection_pool[connection_id] = connection_config
            logger.info(f"Ultra-low latency connection established: {connection_id}")
            
            return connection_id
            
        except Exception as e:
            logger.error(f"Error establishing connection: {e}")
            return None
    
    async def send_message(self, connection_id: str, message: Dict) -> Dict:
        """Envía mensaje a través de conexión de ultra-baja latencia"""
        try:
            start_time = time.time()
            
            # Simular envío de mensaje optimizado
            await asyncio.sleep(0.0005)  # 0.5ms de latencia
            
            response_time = (time.time() - start_time) * 1000  # Convertir a ms
            
            # Registrar métricas de performance
            if connection_id not in self.performance_metrics:
                self.performance_metrics[connection_id] = []
            
            self.performance_metrics[connection_id].append(response_time)
            
            # Simular respuesta
            response = {
                "status": "success",
                "message_id": str(uuid.uuid4()),
                "response_time_ms": response_time,
                "timestamp": datetime.now().isoformat()
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_connection_performance(self, connection_id: str) -> Dict[str, Any]:
        """Obtiene métricas de performance de una conexión"""
        if connection_id not in self.performance_metrics:
            return {"error": "Connection not found"}
        
        metrics = self.performance_metrics[connection_id]
        
        return {
            "connection_id": connection_id,
            "total_messages": len(metrics),
            "avg_response_time_ms": np.mean(metrics),
            "min_response_time_ms": np.min(metrics),
            "max_response_time_ms": np.max(metrics),
            "p95_response_time_ms": np.percentile(metrics, 95)
        }

# Ejercicio 1: Sistema de Microservicios de Nueva Generación
async def ejercicio_microservicios_nueva_generacion():
    """Implementa sistema básico de microservicios de nueva generación"""
    
    # Crear endpoints de servicios
    api_endpoints = [ServiceEndpoint("192.168.1.10", 8080, "http", "/health")]
    data_endpoints = [ServiceEndpoint("192.168.1.11", 8081, "grpc", "/health")]
    event_endpoints = [ServiceEndpoint("192.168.1.12", 8082, "http", "/health")]
    
    # Crear microservicios
    api_service = NextGenMicroservice("api_gateway", ServiceType.REST_API, api_endpoints)
    data_service = NextGenMicroservice("data_service", ServiceType.DATA_SERVICE, data_endpoints)
    event_service = NextGenMicroservice("event_processor", ServiceType.EVENT_PROCESSOR, event_endpoints)
    
    # Configurar service mesh
    service_mesh = ServiceMesh()
    service_mesh.register_service(api_service)
    service_mesh.register_service(data_service)
    service_mesh.register_service(event_service)
    
    # Esperar health checks
    await asyncio.sleep(5)
    
    # Verificar estado del mesh
    mesh_status = service_mesh.get_mesh_status()
    print("=== Estado del Service Mesh ===")
    print(f"Total servicios: {mesh_status['total_services']}")
    print(f"Servicios saludables: {mesh_status['healthy_services']}")
    print(f"Porcentaje de salud: {mesh_status['health_percentage']:.1f}%")
    
    return service_mesh

# Ejercicio 2: Auto-Discovery de Servicios
async def ejercicio_auto_discovery():
    """Implementa sistema de auto-discovery de servicios"""
    discovery_system = AutoDiscoverySystem()
    
    # Descubrir servicios automáticamente
    await discovery_system.discover_services()
    
    # Esperar descubrimiento
    await asyncio.sleep(3)
    
    # Obtener resumen del descubrimiento
    discovery_summary = discovery_system.get_discovery_summary()
    print("=== Resumen de Auto-Discovery ===")
    print(f"Total descubiertos: {discovery_summary['total_discovered']}")
    print(f"Saludables: {discovery_summary['healthy_discovered']}")
    print(f"No saludables: {discovery_summary['unhealthy_discovered']}")
    
    return discovery_system

# Ejercicio 3: Comunicación Ultra-Baja Latencia
async def ejercicio_comunicacion_ultra_baja_latencia():
    """Implementa comunicación de ultra-baja latencia entre servicios"""
    comm_system = UltraLowLatencyCommunication()
    
    # Crear endpoint de prueba
    test_endpoint = ServiceEndpoint("192.168.1.100", 9000, "grpc", "/health")
    
    # Establecer conexión
    connection_id = await comm_system.establish_connection("test_service", test_endpoint)
    
    if connection_id:
        # Enviar mensajes de prueba
        for i in range(10):
            message = {"id": i, "data": f"test_message_{i}"}
            response = await comm_system.send_message(connection_id, message)
            print(f"Mensaje {i}: {response['status']} - {response['response_time_ms']:.3f}ms")
        
        # Obtener métricas de performance
        performance = comm_system.get_connection_performance(connection_id)
        print(f"\n=== Performance de Conexión ===")
        print(f"Tiempo promedio: {performance['avg_response_time_ms']:.3f}ms")
        print(f"P95: {performance['p95_response_time_ms']:.3f}ms")
    
    return comm_system

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Microservicios de Nueva Generación ===")
    service_mesh = asyncio.run(ejercicio_microservicios_nueva_generacion())
    
    print("\n=== Ejercicio 2: Auto-Discovery de Servicios ===")
    discovery_system = asyncio.run(ejercicio_auto_discovery())
    
    print("\n=== Ejercicio 3: Comunicación Ultra-Baja Latencia ===")
    comm_system = asyncio.run(ejercicio_comunicacion_ultra_baja_latencia())
    
    print("\n=== Sistema de Microservicios de Nueva Generación Completado ===")
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Microservicios de Nueva Generación
Implementa un sistema básico de microservicios con service mesh y health checking automático.

### Ejercicio 2: Auto-Discovery de Servicios
Crea sistema de descubrimiento automático de servicios en red con health checking.

### Ejercicio 3: Comunicación Ultra-Baja Latencia
Implementa sistema de comunicación entre servicios con latencia sub-milisegundo.

## Características del Sistema

### 1. Service Mesh Avanzado
- Registro automático de servicios
- Health checking inteligente
- Políticas de seguridad configurables
- Load balancing adaptativo

### 2. Auto-Discovery
- Descubrimiento automático en red
- Health checking continuo
- Registro automático de servicios
- Gestión de dependencias

### 3. Comunicación Ultra-Baja Latencia
- Conexiones optimizadas
- Pool de conexiones
- Métricas de performance
- Latencia sub-milisegundo

### 4. Auto-Healing
- Detección automática de fallos
- Recuperación automática
- Circuit breakers
- Health status tracking

## Navegación
- [README.md](README.md) - Módulo 10: Senior 4
- [Clase 1: Arquitecturas de Ultra-Alta Escala](clase_1_ultra_alta_escala.md)
- [Clase 3: Sistemas de Eventos de Ultra-Alta Escala](clase_3_eventos_ultra_alta_escala.md)
- [Volver al Módulo 9](../senior_3/README.md)
- [Volver al Inicio](../../README.md)
