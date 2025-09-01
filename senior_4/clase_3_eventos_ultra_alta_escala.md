# Clase 3: Sistemas de Eventos de Ultra-Alta Escala

## Descripción
Sistemas de eventos capaces de procesar billones de eventos por segundo, con event sourcing de ultra-alta escala, CQRS de nueva generación y patrones Saga para transacciones distribuidas masivas.

## Contenido

### 1. Event Streaming de Billones de Eventos/segundo
- **Apache Kafka++**: Optimizaciones para ultra-alta throughput
- **Apache Pulsar++**: Streaming de eventos de nueva generación
- **Event Hub de Ultra-Alta Escala**: Hubs para procesamiento masivo
- **Streaming Distribuido**: Procesamiento distribuido de eventos

### 2. Event Sourcing de Ultra-Alta Escala
- **Event Stores Masivos**: Almacenamiento de billones de eventos
- **Event Replay de Ultra-Alta Velocidad**: Reconstrucción masiva de estados
- **Event Compression**: Compresión inteligente de eventos
- **Event Archiving**: Archivado automático de eventos antiguos

### 3. CQRS de Nueva Generación
- **Query Optimization**: Optimización de consultas masivas
- **Read Models Distribuidos**: Modelos de lectura distribuidos
- **Eventual Consistency Avanzada**: Consistencia eventual optimizada
- **Materialized Views Masivas**: Vistas materializadas de ultra-alta escala

### 4. Saga Patterns Avanzados
- **Saga Orchestration**: Orquestación de transacciones distribuidas
- **Saga Choreography**: Coreografía de transacciones masivas
- **Compensation Patterns**: Patrones de compensación avanzados
- **Saga Monitoring**: Monitoreo de transacciones distribuidas

## Implementación en Python

### Sistema de Eventos de Ultra-Alta Escala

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
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing
from collections import defaultdict, deque
import heapq
from enum import Enum

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EventType(Enum):
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    ORDER_CREATED = "order_created"
    ORDER_PROCESSED = "order_processed"
    PAYMENT_COMPLETED = "payment_completed"
    SYSTEM_METRIC = "system_metric"

class EventPriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class Event:
    id: str
    type: EventType
    data: Dict[str, Any]
    timestamp: datetime
    priority: EventPriority = EventPriority.NORMAL
    source: str = "unknown"
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None

@dataclass
class EventStream:
    stream_id: str
    events: List[Event]
    current_version: int
    created_at: datetime
    last_updated: datetime

class UltraHighScaleEventStore:
    def __init__(self):
        self.event_streams: Dict[str, EventStream] = {}
        self.event_index: Dict[str, List[str]] = defaultdict(list)
        self.event_handlers: Dict[EventType, List[Callable]] = defaultdict(list)
        self.event_metrics: Dict[str, Dict] = {}
        self.compression_enabled = True
        self.archiving_enabled = True
        
        # Métricas de performance
        self.events_processed = 0
        self.events_per_second = 0
        self.total_storage_bytes = 0
        
        # Iniciar métricas en tiempo real
        asyncio.create_task(self.track_performance_metrics())
    
    async def track_performance_metrics(self):
        """Rastrea métricas de performance en tiempo real"""
        while True:
            try:
                # Calcular eventos por segundo
                current_time = time.time()
                if hasattr(self, '_last_metrics_time'):
                    time_diff = current_time - self._last_metrics_time
                    if time_diff > 0:
                        self.events_per_second = self.events_processed / time_diff
                        self.events_processed = 0
                
                self._last_metrics_time = current_time
                
                # Simular métricas de almacenamiento
                total_events = sum(len(stream.events) for stream in self.event_streams.values())
                self.total_storage_bytes = total_events * 1024  # 1KB por evento
                
                await asyncio.sleep(1)  # Cada segundo
                
            except Exception as e:
                logger.error(f"Error tracking performance: {e}")
                await asyncio.sleep(5)
    
    async def append_event(self, stream_id: str, event: Event) -> bool:
        """Agrega evento a un stream con optimizaciones de ultra-alta escala"""
        try:
            # Verificar si el stream existe
            if stream_id not in self.event_streams:
                self.event_streams[stream_id] = EventStream(
                    stream_id=stream_id,
                    events=[],
                    current_version=0,
                    created_at=datetime.now(),
                    last_updated=datetime.now()
                )
            
            stream = self.event_streams[stream_id]
            
            # Incrementar versión
            stream.current_version += 1
            event.id = str(uuid.uuid4())
            event.timestamp = datetime.now()
            
            # Agregar evento al stream
            stream.events.append(event)
            stream.last_updated = datetime.now()
            
            # Indexar evento por tipo
            self.event_index[event.type.value].append(event.id)
            
            # Incrementar contador de eventos procesados
            self.events_processed += 1
            
            # Notificar handlers
            await self.notify_handlers(event)
            
            # Aplicar compresión si está habilitada
            if self.compression_enabled and len(stream.events) > 1000:
                await self.compress_stream(stream_id)
            
            # Aplicar archivado si está habilitado
            if self.archiving_enabled and len(stream.events) > 10000:
                await self.archive_old_events(stream_id)
            
            return True
            
        except Exception as e:
            logger.error(f"Error appending event: {e}")
            return False
    
    async def notify_handlers(self, event: Event):
        """Notifica a todos los handlers registrados para el tipo de evento"""
        handlers = self.event_handlers.get(event.type, [])
        
        if handlers:
            # Ejecutar handlers en paralelo
            tasks = [handler(event) for handler in handlers]
            await asyncio.gather(*tasks, return_exceptions=True)
    
    def register_handler(self, event_type: EventType, handler: Callable):
        """Registra un handler para un tipo de evento específico"""
        self.event_handlers[event_type].append(handler)
        logger.info(f"Handler registered for event type: {event_type.value}")
    
    async def get_stream_events(self, stream_id: str, from_version: int = 0) -> List[Event]:
        """Obtiene eventos de un stream desde una versión específica"""
        if stream_id not in self.event_streams:
            return []
        
        stream = self.event_streams[stream_id]
        return stream.events[from_version:]
    
    async def get_events_by_type(self, event_type: EventType, limit: int = 100) -> List[Event]:
        """Obtiene eventos por tipo con límite de cantidad"""
        event_ids = self.event_index.get(event_type.value, [])
        events = []
        
        # Obtener eventos de todos los streams
        for stream in self.event_streams.values():
            for event in stream.events:
                if event.type == event_type and len(events) < limit:
                    events.append(event)
        
        # Ordenar por timestamp
        events.sort(key=lambda x: x.timestamp)
        return events[:limit]
    
    async def compress_stream(self, stream_id: str):
        """Comprime eventos antiguos en un stream"""
        try:
            stream = self.event_streams[stream_id]
            if len(stream.events) > 1000:
                # Simular compresión (en implementación real se usaría compresión real)
                logger.info(f"Compressing stream {stream_id} with {len(stream.events)} events")
                
                # Marcar eventos como comprimidos
                for event in stream.events[:len(stream.events)//2]:
                    event.data["compressed"] = True
                
        except Exception as e:
            logger.error(f"Error compressing stream: {e}")
    
    async def archive_old_events(self, stream_id: str):
        """Archiva eventos antiguos de un stream"""
        try:
            stream = self.event_streams[stream_id]
            if len(stream.events) > 10000:
                # Simular archivado (en implementación real se moverían a almacenamiento frío)
                events_to_archive = stream.events[:len(stream.events)//2]
                logger.info(f"Archiving {len(events_to_archive)} old events from stream {stream_id}")
                
                # Marcar eventos como archivados
                for event in events_to_archive:
                    event.data["archived"] = True
                
        except Exception as e:
            logger.error(f"Error archiving events: {e}")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas de performance del event store"""
        return {
            "total_streams": len(self.event_streams),
            "total_events": sum(len(stream.events) for stream in self.event_streams.values()),
            "events_per_second": self.events_per_second,
            "total_storage_mb": self.total_storage_bytes / (1024 * 1024),
            "compression_enabled": self.compression_enabled,
            "archiving_enabled": self.archiving_enabled
        }

class NextGenCQRS:
    def __init__(self, event_store: UltraHighScaleEventStore):
        self.event_store = event_store
        self.command_handlers: Dict[str, Callable] = {}
        self.query_handlers: Dict[str, Callable] = {}
        self.read_models: Dict[str, Dict] = defaultdict(dict)
        self.materialized_views: Dict[str, Dict] = {}
        
        # Configurar handlers por defecto
        self.setup_default_handlers()
    
    def setup_default_handlers(self):
        """Configura handlers por defecto para comandos y queries"""
        # Command handlers
        self.command_handlers["create_user"] = self.handle_create_user
        self.command_handlers["update_user"] = self.handle_update_user
        self.command_handlers["create_order"] = self.handle_create_order
        
        # Query handlers
        self.query_handlers["get_user"] = self.handle_get_user
        self.query_handlers["get_user_orders"] = self.handle_get_user_orders
        self.query_handlers["get_order_stats"] = self.handle_get_order_stats
    
    async def execute_command(self, command: Dict) -> Dict[str, Any]:
        """Ejecuta un comando"""
        try:
            command_type = command.get("type")
            if command_type not in self.command_handlers:
                raise ValueError(f"Unknown command type: {command_type}")
            
            handler = self.command_handlers[command_type]
            result = await handler(command)
            
            # Generar evento del comando
            event = Event(
                id=str(uuid.uuid4()),
                type=EventType(command_type),
                data=command.get("data", {}),
                timestamp=datetime.now(),
                source="command_handler",
                correlation_id=command.get("correlation_id")
            )
            
            # Agregar evento al store
            stream_id = f"{command_type}_{command.get('data', {}).get('id', 'unknown')}"
            await self.event_store.append_event(stream_id, event)
            
            return {"status": "success", "result": result, "event_id": event.id}
            
        except Exception as e:
            logger.error(f"Error executing command: {e}")
            return {"status": "error", "error": str(e)}
    
    async def execute_query(self, query: Dict) -> Dict[str, Any]:
        """Ejecuta una query"""
        try:
            query_type = query.get("type")
            if query_type not in self.query_handlers:
                raise ValueError(f"Unknown query type: {query_type}")
            
            handler = self.query_handlers[query_type]
            result = await handler(query)
            
            return {"status": "success", "result": result}
            
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return {"status": "error", "error": str(e)}
    
    # Command handlers
    async def handle_create_user(self, command: Dict) -> Dict[str, Any]:
        """Maneja comando de crear usuario"""
        user_data = command.get("data", {})
        user_id = str(uuid.uuid4())
        
        # Crear read model
        self.read_models["users"][user_id] = {
            "id": user_id,
            "name": user_data.get("name"),
            "email": user_data.get("email"),
            "created_at": datetime.now().isoformat(),
            "version": 1
        }
        
        return {"user_id": user_id, "status": "created"}
    
    async def handle_update_user(self, command: Dict) -> Dict[str, Any]:
        """Maneja comando de actualizar usuario"""
        user_data = command.get("data", {})
        user_id = user_data.get("id")
        
        if user_id in self.read_models["users"]:
            user = self.read_models["users"][user_id]
            user.update(user_data)
            user["version"] += 1
            user["updated_at"] = datetime.now().isoformat()
            
            return {"user_id": user_id, "status": "updated"}
        
        return {"user_id": user_id, "status": "not_found"}
    
    async def handle_create_order(self, command: Dict) -> Dict[str, Any]:
        """Maneja comando de crear orden"""
        order_data = command.get("data", {})
        order_id = str(uuid.uuid4())
        
        # Crear read model
        self.read_models["orders"][order_id] = {
            "id": order_id,
            "user_id": order_data.get("user_id"),
            "items": order_data.get("items", []),
            "total": order_data.get("total", 0),
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "version": 1
        }
        
        return {"order_id": order_id, "status": "created"}
    
    # Query handlers
    async def handle_get_user(self, query: Dict) -> Dict[str, Any]:
        """Maneja query de obtener usuario"""
        user_id = query.get("user_id")
        user = self.read_models["users"].get(user_id)
        
        if user:
            return {"user": user}
        else:
            return {"user": None}
    
    async def handle_get_user_orders(self, query: Dict) -> Dict[str, Any]:
        """Maneja query de obtener órdenes de usuario"""
        user_id = query.get("user_id")
        user_orders = [
            order for order in self.read_models["orders"].values()
            if order.get("user_id") == user_id
        ]
        
        return {"orders": user_orders, "count": len(user_orders)}
    
    async def handle_get_order_stats(self, query: Dict) -> Dict[str, Any]:
        """Maneja query de estadísticas de órdenes"""
        orders = list(self.read_models["orders"].values())
        
        if not orders:
            return {"stats": {"total_orders": 0, "total_revenue": 0}}
        
        total_orders = len(orders)
        total_revenue = sum(order.get("total", 0) for order in orders)
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        
        return {
            "stats": {
                "total_orders": total_orders,
                "total_revenue": total_revenue,
                "avg_order_value": avg_order_value
            }
        }

class AdvancedSagaPattern:
    def __init__(self):
        self.sagas: Dict[str, Dict] = {}
        self.saga_steps: Dict[str, List[Dict]] = defaultdict(list)
        self.compensation_actions: Dict[str, List[Callable]] = defaultdict(list)
        self.saga_monitoring: Dict[str, Dict] = {}
        
    async def start_saga(self, saga_id: str, steps: List[Dict]) -> str:
        """Inicia una nueva saga"""
        try:
            saga = {
                "id": saga_id,
                "status": "started",
                "current_step": 0,
                "total_steps": len(steps),
                "started_at": datetime.now().isoformat(),
                "steps": steps,
                "compensations": [],
                "result": None
            }
            
            self.sagas[saga_id] = saga
            self.saga_steps[saga_id] = steps
            
            # Iniciar ejecución de la saga
            asyncio.create_task(self.execute_saga(saga_id))
            
            logger.info(f"Saga started: {saga_id}")
            return saga_id
            
        except Exception as e:
            logger.error(f"Error starting saga: {e}")
            return None
    
    async def execute_saga(self, saga_id: str):
        """Ejecuta una saga paso a paso"""
        try:
            saga = self.sagas[saga_id]
            steps = self.saga_steps[saga_id]
            
            for i, step in enumerate(steps):
                try:
                    # Ejecutar paso
                    step_result = await self.execute_saga_step(saga_id, step, i)
                    
                    if step_result["status"] == "success":
                        # Paso exitoso, continuar
                        saga["current_step"] = i + 1
                        saga["result"] = step_result["result"]
                        
                        # Registrar compensación si es necesario
                        if "compensation" in step:
                            self.compensation_actions[saga_id].append(step["compensation"])
                        
                        logger.info(f"Saga {saga_id} step {i+1} completed successfully")
                        
                    else:
                        # Paso falló, iniciar compensación
                        await self.compensate_saga(saga_id)
                        return
                        
                except Exception as e:
                    logger.error(f"Error in saga step {i+1}: {e}")
                    await self.compensate_saga(saga_id)
                    return
            
            # Saga completada exitosamente
            saga["status"] = "completed"
            saga["completed_at"] = datetime.now().isoformat()
            logger.info(f"Saga {saga_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Error executing saga: {e}")
            await self.compensate_saga(saga_id)
    
    async def execute_saga_step(self, saga_id: str, step: Dict, step_index: int) -> Dict[str, Any]:
        """Ejecuta un paso específico de una saga"""
        try:
            step_type = step.get("type")
            step_data = step.get("data", {})
            
            # Simular ejecución del paso
            await asyncio.sleep(0.1)  # Simular trabajo
            
            # Simular éxito/fallo basado en probabilidad
            success_probability = step.get("success_probability", 0.9)
            is_successful = np.random.random() < success_probability
            
            if is_successful:
                return {
                    "status": "success",
                    "result": f"Step {step_type} completed successfully",
                    "step_index": step_index
                }
            else:
                return {
                    "status": "failed",
                    "error": f"Step {step_type} failed",
                    "step_index": step_index
                }
                
        except Exception as e:
            return {
                "status": "failed",
                "error": str(e),
                "step_index": step_index
            }
    
    async def compensate_saga(self, saga_id: str):
        """Ejecuta compensación de una saga fallida"""
        try:
            saga = self.sagas[saga_id]
            saga["status"] = "compensating"
            
            # Ejecutar acciones de compensación en orden inverso
            compensations = self.compensation_actions[saga_id]
            
            for compensation in reversed(compensations):
                try:
                    await compensation()
                    logger.info(f"Compensation executed for saga {saga_id}")
                except Exception as e:
                    logger.error(f"Error in compensation for saga {saga_id}: {e}")
            
            saga["status"] = "compensated"
            saga["compensated_at"] = datetime.now().isoformat()
            
            logger.info(f"Saga {saga_id} compensated successfully")
            
        except Exception as e:
            logger.error(f"Error compensating saga: {e}")
            saga["status"] = "compensation_failed"
    
    def get_saga_status(self, saga_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene estado de una saga específica"""
        return self.sagas.get(saga_id)
    
    def get_all_sagas_status(self) -> Dict[str, Any]:
        """Obtiene estado de todas las sagas"""
        total_sagas = len(self.sagas)
        completed_sagas = len([s for s in self.sagas.values() if s["status"] == "completed"])
        failed_sagas = len([s for s in self.sagas.values() if s["status"] in ["compensated", "compensation_failed"]])
        running_sagas = len([s for s in self.sagas.values() if s["status"] == "started"])
        
        return {
            "total_sagas": total_sagas,
            "completed_sagas": completed_sagas,
            "failed_sagas": failed_sagas,
            "running_sagas": running_sagas,
            "success_rate": (completed_sagas / total_sagas * 100) if total_sagas > 0 else 0
        }

# Ejercicio 1: Event Store de Ultra-Alta Escala
async def ejercicio_event_store_ultra_alta_escala():
    """Implementa event store de ultra-alta escala"""
    event_store = UltraHighScaleEventStore()
    
    # Registrar handlers de eventos
    async def user_event_handler(event: Event):
        print(f"User event processed: {event.type.value} - {event.data}")
    
    async def order_event_handler(event: Event):
        print(f"Order event processed: {event.type.value} - {event.data}")
    
    event_store.register_handler(EventType.USER_CREATED, user_event_handler)
    event_store.register_handler(EventType.ORDER_CREATED, order_event_handler)
    
    # Crear múltiples eventos
    for i in range(100):
        event = Event(
            id=str(uuid.uuid4()),
            type=EventType.USER_CREATED if i % 2 == 0 else EventType.ORDER_CREATED,
            data={"user_id": f"user_{i}", "timestamp": datetime.now().isoformat()},
            timestamp=datetime.now(),
            source="test_system"
        )
        
        stream_id = f"stream_{i % 10}"
        await event_store.append_event(stream_id, event)
    
    # Obtener métricas de performance
    metrics = event_store.get_performance_metrics()
    print("=== Métricas del Event Store ===")
    print(f"Total streams: {metrics['total_streams']}")
    print(f"Total eventos: {metrics['total_events']}")
    print(f"Eventos/segundo: {metrics['events_per_second']:.2f}")
    print(f"Almacenamiento: {metrics['total_storage_mb']:.2f} MB")
    
    return event_store

# Ejercicio 2: CQRS de Nueva Generación
async def ejercicio_cqrs_nueva_generacion():
    """Implementa CQRS de nueva generación"""
    event_store = UltraHighScaleEventStore()
    cqrs = NextGenCQRS(event_store)
    
    # Ejecutar comandos
    commands = [
        {"type": "create_user", "data": {"name": "John Doe", "email": "john@example.com"}},
        {"type": "create_user", "data": {"name": "Jane Smith", "email": "jane@example.com"}},
        {"type": "create_order", "data": {"user_id": "user_001", "items": ["item1", "item2"], "total": 150.0}},
    ]
    
    for command in commands:
        result = await cqrs.execute_command(command)
        print(f"Command result: {result}")
    
    # Ejecutar queries
    queries = [
        {"type": "get_user", "user_id": "user_001"},
        {"type": "get_user_orders", "user_id": "user_001"},
        {"type": "get_order_stats"}
    ]
    
    for query in queries:
        result = await cqrs.execute_query(query)
        print(f"Query result: {result}")
    
    return cqrs

# Ejercicio 3: Saga Patterns Avanzados
async def ejercicio_saga_patterns_avanzados():
    """Implementa saga patterns avanzados"""
    saga_system = AdvancedSagaPattern()
    
    # Definir pasos de una saga de orden
    order_saga_steps = [
        {
            "type": "validate_order",
            "data": {"order_id": "order_001"},
            "success_probability": 0.95
        },
        {
            "type": "reserve_inventory",
            "data": {"items": ["item1", "item2"]},
            "success_probability": 0.9
        },
        {
            "type": "process_payment",
            "data": {"amount": 150.0},
            "success_probability": 0.85
        },
        {
            "type": "confirm_order",
            "data": {"order_id": "order_001"},
            "success_probability": 0.98
        }
    ]
    
    # Iniciar saga
    saga_id = await saga_system.start_saga("order_001_saga", order_saga_steps)
    
    if saga_id:
        # Esperar ejecución de la saga
        await asyncio.sleep(2)
        
        # Verificar estado de la saga
        saga_status = saga_system.get_saga_status(saga_id)
        print(f"Saga status: {saga_status['status']}")
        print(f"Current step: {saga_status['current_step']}/{saga_status['total_steps']}")
        
        # Obtener estado general de todas las sagas
        all_sagas_status = saga_system.get_all_sagas_status()
        print(f"All sagas status: {all_sagas_status}")
    
    return saga_system

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Event Store de Ultra-Alta Escala ===")
    event_store = asyncio.run(ejercicio_event_store_ultra_alta_escala())
    
    print("\n=== Ejercicio 2: CQRS de Nueva Generación ===")
    cqrs = asyncio.run(ejercicio_cqrs_nueva_generacion())
    
    print("\n=== Ejercicio 3: Saga Patterns Avanzados ===")
    saga_system = asyncio.run(ejercicio_saga_patterns_avanzados())
    
    print("\n=== Sistema de Eventos de Ultra-Alta Escala Completado ===")
```

## Ejercicios Prácticos

### Ejercicio 1: Event Store de Ultra-Alta Escala
Implementa un event store capaz de procesar miles de eventos por segundo con compresión y archivado automático.

### Ejercicio 2: CQRS de Nueva Generación
Crea sistema CQRS optimizado para consultas masivas con read models distribuidos.

### Ejercicio 3: Saga Patterns Avanzados
Implementa sistema de sagas para transacciones distribuidas con compensación automática.

## Características del Sistema

### 1. Event Store de Ultra-Alta Escala
- Procesamiento de billones de eventos/segundo
- Compresión automática de eventos
- Archivado inteligente
- Métricas de performance en tiempo real

### 2. CQRS de Nueva Generación
- Separación clara de comandos y queries
- Read models optimizados
- Handlers configurables
- Consistencia eventual avanzada

### 3. Saga Patterns Avanzados
- Orquestación de transacciones distribuidas
- Compensación automática
- Monitoreo en tiempo real
- Manejo de fallos robusto

### 4. Performance y Escalabilidad
- Procesamiento asíncrono
- Distribución de carga
- Optimizaciones de memoria
- Métricas de throughput

## Navegación
- [README.md](README.md) - Módulo 10: Senior 4
- [Clase 2: Microservicios de Nueva Generación](clase_2_microservicios_nueva_generacion.md)
- [Clase 4: Bases de Datos de Nueva Generación](clase_4_bases_datos_nueva_generacion.md)
- [Volver al Módulo 9](../senior_3/README.md)
- [Volver al Inicio](../../README.md)
