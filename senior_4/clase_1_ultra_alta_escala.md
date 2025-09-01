# Clase 1: Arquitecturas de Ultra-Alta Escala

## Descripción
Arquitecturas de software diseñadas para manejar billones de usuarios, exabytes de datos y sistemas que se reconfiguran automáticamente para mantener la escalabilidad infinita.

## Contenido

### 1. Sistemas de Billones de Usuarios
- **Arquitecturas de Redes Sociales Globales**: Facebook, Twitter, Instagram
- **Sistemas de E-commerce Masivos**: Amazon, Alibaba, eBay
- **Plataformas de Streaming Global**: Netflix, YouTube, Spotify
- **Arquitecturas de Juegos Online**: Fortnite, League of Legends

### 2. Procesamiento de Exabytes de Datos
- **Data Lakes de Ultra-Alta Escala**: Hadoop++, Spark++, Flink++
- **Streaming de Datos en Tiempo Real**: Kafka++, Pulsar++, Flink Streaming
- **Procesamiento de Datos Distribuido**: MapReduce++, Spark RDDs, Dask
- **Almacenamiento de Datos Masivo**: S3++, HDFS++, Ceph++

### 3. Arquitecturas Auto-Adaptativas
- **Auto-Scaling Inteligente**: Basado en ML y predicción de carga
- **Auto-Healing de Servicios**: Recuperación automática de fallos
- **Auto-Discovery de Recursos**: Detección automática de capacidades
- **Auto-Optimización**: Ajuste automático de parámetros

### 4. Escalabilidad Infinita
- **Horizontal Scaling Infinito**: Sin límites de crecimiento
- **Vertical Scaling Inteligente**: Optimización automática de recursos
- **Geographic Scaling**: Distribución global automática
- **Temporal Scaling**: Adaptación a patrones temporales

## Implementación en Python

### Sistema de Ultra-Alta Escala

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
import psutil
import threading
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing
from collections import defaultdict
import heapq

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SystemMetrics:
    cpu_usage: float
    memory_usage: float
    network_io: float
    disk_io: float
    active_connections: int
    requests_per_second: float
    timestamp: datetime

@dataclass
class ScalingRule:
    metric_name: str
    threshold: float
    action: str  # "scale_up", "scale_down", "optimize"
    priority: int
    enabled: bool = True

class UltraHighScaleArchitecture:
    def __init__(self):
        self.services: Dict[str, Any] = {}
        self.metrics_history: List[SystemMetrics] = []
        self.scaling_rules: List[ScalingRule] = []
        self.auto_scaling_enabled = True
        self.max_instances = 10000
        self.min_instances = 1
        
        # Métricas del sistema
        self.current_metrics = SystemMetrics(0, 0, 0, 0, 0, 0, datetime.now())
        self.scaling_history: List[Dict] = []
        
        # Configurar reglas de escalado automático
        self.setup_scaling_rules()
        
        # Iniciar monitoreo automático
        asyncio.create_task(self.monitor_system())
    
    def setup_scaling_rules(self):
        """Configura reglas de escalado automático"""
        rules = [
            ScalingRule("cpu_usage", 80.0, "scale_up", 1),
            ScalingRule("cpu_usage", 20.0, "scale_down", 2),
            ScalingRule("memory_usage", 85.0, "scale_up", 1),
            ScalingRule("memory_usage", 30.0, "scale_down", 2),
            ScalingRule("requests_per_second", 1000.0, "scale_up", 1),
            ScalingRule("requests_per_second", 100.0, "scale_down", 3),
        ]
        
        for rule in rules:
            self.scaling_rules.append(rule)
    
    async def monitor_system(self):
        """Monitorea el sistema continuamente"""
        while True:
            try:
                # Recolectar métricas del sistema
                await self.collect_system_metrics()
                
                # Analizar métricas y aplicar escalado
                await self.analyze_and_scale()
                
                # Limpiar métricas antiguas
                self.cleanup_old_metrics()
                
                await asyncio.sleep(5)  # Monitoreo cada 5 segundos
                
            except Exception as e:
                logger.error(f"Error en monitoreo del sistema: {e}")
                await asyncio.sleep(10)
    
    async def collect_system_metrics(self):
        """Recolecta métricas del sistema en tiempo real"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Network I/O
            net_io = psutil.net_io_counters()
            network_io = net_io.bytes_sent + net_io.bytes_recv
            
            # Disk I/O
            disk_io = psutil.disk_io_counters()
            disk_io_total = disk_io.read_bytes + disk_io.write_bytes
            
            # Simular métricas de conexiones y requests
            active_connections = len(self.services) * 100 + np.random.randint(0, 1000)
            requests_per_second = len(self.services) * 50 + np.random.randint(0, 500)
            
            # Crear métricas del sistema
            self.current_metrics = SystemMetrics(
                cpu_usage=cpu_percent,
                memory_usage=memory_percent,
                network_io=network_io,
                disk_io=disk_io_total,
                active_connections=active_connections,
                requests_per_second=requests_per_second,
                timestamp=datetime.now()
            )
            
            # Agregar a historial
            self.metrics_history.append(self.current_metrics)
            
        except Exception as e:
            logger.error(f"Error recolectando métricas: {e}")
    
    async def analyze_and_scale(self):
        """Analiza métricas y aplica escalado automático"""
        if not self.auto_scaling_enabled:
            return
        
        # Ordenar reglas por prioridad
        sorted_rules = sorted(self.scaling_rules, key=lambda x: x.priority)
        
        for rule in sorted_rules:
            if not rule.enabled:
                continue
            
            # Obtener valor actual de la métrica
            current_value = getattr(self.current_metrics, rule.metric_name, 0)
            
            # Evaluar regla
            if rule.action == "scale_up" and current_value > rule.threshold:
                await self.scale_up(rule, current_value)
            elif rule.action == "scale_down" and current_value < rule.threshold:
                await self.scale_down(rule, current_value)
    
    async def scale_up(self, rule: ScalingRule, current_value: float):
        """Escala el sistema hacia arriba"""
        try:
            # Verificar límites
            if len(self.services) >= self.max_instances:
                logger.warning("Máximo número de instancias alcanzado")
                return
            
            # Crear nueva instancia de servicio
            service_id = str(uuid.uuid4())
            new_service = await self.create_service_instance(service_id)
            
            if new_service:
                self.services[service_id] = new_service
                
                # Registrar acción de escalado
                scaling_action = {
                    "action": "scale_up",
                    "rule": rule.metric_name,
                    "threshold": rule.threshold,
                    "current_value": current_value,
                    "new_instances": len(self.services),
                    "timestamp": datetime.now().isoformat()
                }
                
                self.scaling_history.append(scaling_action)
                logger.info(f"Scaled UP: {scaling_action}")
                
        except Exception as e:
            logger.error(f"Error en scale up: {e}")
    
    async def scale_down(self, rule: ScalingRule, current_value: float):
        """Escala el sistema hacia abajo"""
        try:
            # Verificar límites
            if len(self.services) <= self.min_instances:
                logger.warning("Mínimo número de instancias alcanzado")
                return
            
            # Seleccionar instancia para eliminar (estrategia: menos activa)
            if self.services:
                # Simular selección de instancia menos activa
                service_to_remove = list(self.services.keys())[0]
                removed_service = self.services.pop(service_to_remove)
                
                # Limpiar recursos
                await self.cleanup_service(removed_service)
                
                # Registrar acción de escalado
                scaling_action = {
                    "action": "scale_down",
                    "rule": rule.metric_name,
                    "threshold": rule.threshold,
                    "current_value": current_value,
                    "remaining_instances": len(self.services),
                    "timestamp": datetime.now().isoformat()
                }
                
                self.scaling_history.append(scaling_action)
                logger.info(f"Scaled DOWN: {scaling_action}")
                
        except Exception as e:
            logger.error(f"Error en scale down: {e}")
    
    async def create_service_instance(self, service_id: str) -> Dict[str, Any]:
        """Crea una nueva instancia de servicio"""
        try:
            # Simular creación de servicio
            service = {
                "id": service_id,
                "type": "microservice",
                "status": "running",
                "created_at": datetime.now().isoformat(),
                "metrics": {
                    "cpu_usage": 0.0,
                    "memory_usage": 0.0,
                    "requests_handled": 0
                }
            }
            
            logger.info(f"Created service instance: {service_id}")
            return service
            
        except Exception as e:
            logger.error(f"Error creating service instance: {e}")
            return None
    
    async def cleanup_service(self, service: Dict[str, Any]):
        """Limpia recursos de un servicio"""
        try:
            # Simular limpieza de recursos
            service_id = service.get("id", "unknown")
            logger.info(f"Cleaned up service: {service_id}")
            
        except Exception as e:
            logger.error(f"Error cleaning up service: {e}")
    
    def cleanup_old_metrics(self):
        """Limpia métricas antiguas del historial"""
        # Mantener solo las últimas 1000 métricas
        if len(self.metrics_history) > 1000:
            self.metrics_history = self.metrics_history[-1000:]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Obtiene estado completo del sistema"""
        return {
            "total_services": len(self.services),
            "current_metrics": asdict(self.current_metrics),
            "scaling_rules": len(self.scaling_rules),
            "auto_scaling_enabled": self.auto_scaling_enabled,
            "scaling_history_count": len(self.scaling_history),
            "system_health": self.calculate_system_health()
        }
    
    def calculate_system_health(self) -> str:
        """Calcula salud general del sistema"""
        if self.current_metrics.cpu_usage > 90 or self.current_metrics.memory_usage > 90:
            return "critical"
        elif self.current_metrics.cpu_usage > 70 or self.current_metrics.memory_usage > 70:
            return "warning"
        else:
            return "healthy"
    
    async def simulate_load(self, load_factor: float = 1.0):
        """Simula carga en el sistema"""
        # Simular requests
        for _ in range(int(100 * load_factor)):
            # Simular procesamiento de request
            await asyncio.sleep(0.001)
            
            # Actualizar métricas de servicios
            for service in self.services.values():
                if "metrics" in service:
                    service["metrics"]["requests_handled"] += 1
                    service["metrics"]["cpu_usage"] = min(100, service["metrics"]["cpu_usage"] + 0.1)
                    service["metrics"]["memory_usage"] = min(100, service["metrics"]["memory_usage"] + 0.05)

class GeographicDistribution:
    def __init__(self):
        self.regions: Dict[str, Dict] = {}
        self.global_load_balancer = None
        
    def add_region(self, region_name: str, capacity: int):
        """Agrega nueva región geográfica"""
        self.regions[region_name] = {
            "capacity": capacity,
            "current_load": 0,
            "services": [],
            "latency": {},
            "health": "healthy"
        }
    
    def distribute_traffic(self, request_origin: str) -> str:
        """Distribuye tráfico basado en origen geográfico"""
        # Simular distribución geográfica
        if request_origin in ["US", "CA"]:
            return "us-east-1"
        elif request_origin in ["GB", "DE", "FR"]:
            return "eu-west-1"
        elif request_origin in ["JP", "KR", "AU"]:
            return "ap-southeast-1"
        else:
            return "us-east-1"  # Default

class TemporalScaling:
    def __init__(self):
        self.time_patterns: Dict[str, Dict] = {}
        self.seasonal_adjustments: Dict[str, float] = {}
        
    def add_time_pattern(self, time_range: str, scaling_factor: float):
        """Agrega patrón temporal de escalado"""
        self.time_patterns[time_range] = {
            "scaling_factor": scaling_factor,
            "active": True
        }
    
    def get_current_scaling_factor(self) -> float:
        """Obtiene factor de escalado actual basado en tiempo"""
        current_hour = datetime.now().hour
        
        # Patrones por hora del día
        if 9 <= current_hour <= 17:  # Horario laboral
            return 2.0
        elif 18 <= current_hour <= 22:  # Hora pico
            return 3.0
        elif 23 <= current_hour or current_hour <= 6:  # Hora baja
            return 0.5
        else:
            return 1.0

# Ejercicio 1: Sistema de Ultra-Alta Escala Básico
async def ejercicio_sistema_ultra_alta_escala():
    """Implementa sistema básico de ultra-alta escala"""
    architecture = UltraHighScaleArchitecture()
    
    # Simular carga inicial
    await architecture.simulate_load(load_factor=1.0)
    
    # Verificar estado del sistema
    status = architecture.get_system_status()
    print("=== Estado del Sistema de Ultra-Alta Escala ===")
    print(f"Total servicios: {status['total_services']}")
    print(f"CPU actual: {status['current_metrics']['cpu_usage']}%")
    print(f"Memoria actual: {status['current_metrics']['memory_usage']}%")
    print(f"Requests/seg: {status['current_metrics']['requests_per_second']}")
    print(f"Salud del sistema: {status['system_health']}")
    
    return architecture

# Ejercicio 2: Distribución Geográfica
def ejercicio_distribucion_geografica():
    """Implementa distribución geográfica de servicios"""
    geo_dist = GeographicDistribution()
    
    # Agregar regiones
    geo_dist.add_region("us-east-1", capacity=10000)
    geo_dist.add_region("eu-west-1", capacity=8000)
    geo_dist.add_region("ap-southeast-1", capacity=6000)
    
    # Probar distribución de tráfico
    origins = ["US", "GB", "JP", "BR", "AU"]
    for origin in origins:
        region = geo_dist.distribute_traffic(origin)
        print(f"Origen: {origin} -> Región: {region}")
    
    return geo_dist

# Ejercicio 3: Escalado Temporal
def ejercicio_escalado_temporal():
    """Implementa escalado temporal basado en patrones de tiempo"""
    temporal_scaling = TemporalScaling()
    
    # Agregar patrones temporales
    temporal_scaling.add_time_pattern("laboral", 2.0)
    temporal_scaling.add_time_pattern("pico", 3.0)
    temporal_scaling.add_time_pattern("bajo", 0.5)
    
    # Obtener factor de escalado actual
    current_factor = temporal_scaling.get_current_scaling_factor()
    current_hour = datetime.now().hour
    
    print("=== Escalado Temporal ===")
    print(f"Hora actual: {current_hour}:00")
    print(f"Factor de escalado: {current_factor}x")
    
    if current_factor > 1.0:
        print("Estado: Escalando por alta demanda")
    elif current_factor < 1.0:
        print("Estado: Reduciendo por baja demanda")
    else:
        print("Estado: Demanda normal")
    
    return temporal_scaling

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Sistema de Ultra-Alta Escala ===")
    architecture = asyncio.run(ejercicio_sistema_ultra_alta_escala())
    
    print("\n=== Ejercicio 2: Distribución Geográfica ===")
    geo_dist = ejercicio_distribucion_geografica()
    
    print("\n=== Ejercicio 3: Escalado Temporal ===")
    temporal_scaling = ejercicio_escalado_temporal()
    
    print("\n=== Sistema de Ultra-Alta Escala Completado ===")
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Ultra-Alta Escala Básico
Implementa un sistema básico con escalado automático basado en métricas del sistema.

### Ejercicio 2: Distribución Geográfica
Crea sistema de distribución geográfica de servicios para usuarios globales.

### Ejercicio 3: Escalado Temporal
Implementa escalado automático basado en patrones temporales de uso.

## Características del Sistema

### 1. Escalabilidad Infinita
- Auto-scaling basado en métricas en tiempo real
- Límites configurables de instancias
- Escalado horizontal y vertical automático

### 2. Auto-Adaptación
- Monitoreo continuo del sistema
- Reglas de escalado configurables
- Recuperación automática de fallos

### 3. Distribución Global
- Múltiples regiones geográficas
- Load balancing inteligente
- Latencia optimizada por región

### 4. Optimización Temporal
- Patrones de uso por hora del día
- Escalado predictivo
- Ajuste automático de recursos

## Navegación
- [README.md](README.md) - Módulo 10: Senior 4
- [Clase 2: Microservicios de Nueva Generación](clase_2_microservicios_nueva_generacion.md)
- [Volver al Módulo 9](../senior_3/README.md)
- [Volver al Inicio](../../README.md)
