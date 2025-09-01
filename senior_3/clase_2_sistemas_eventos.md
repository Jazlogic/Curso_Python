# Clase 2: Sistemas de Eventos y Mensajería

## Descripción de la Clase

En esta clase exploraremos arquitecturas basadas en eventos para alta escalabilidad, incluyendo message brokers distribuidos, event streaming, procesamiento en tiempo real y patrones de eventos complejos para sistemas empresariales.

## Objetivos de Aprendizaje

- Diseñar arquitecturas basadas en eventos para alta escalabilidad
- Implementar message brokers distribuidos
- Crear sistemas de event streaming y procesamiento en tiempo real
- Aplicar patrones de eventos complejos

## Contenido Teórico

### 1. Event-Driven Architecture Avanzada

#### Principios de Event-Driven Architecture
- **Loose Coupling**: Los servicios no dependen directamente entre sí
- **Eventual Consistency**: Los datos se sincronizan eventualmente
- **Scalability**: Fácil escalar horizontalmente
- **Resilience**: Los fallos se aíslan

#### Patrones de Eventos
- **Event Notification**: Notificar cambios de estado
- **Event Carried State Transfer**: Transferir estado completo
- **Event Sourcing**: Almacenar todos los eventos
- **CQRS**: Separar comandos y queries

### 2. Message Brokers Distribuidos

#### Tipos de Message Brokers
- **Apache Kafka**: Para event streaming y alta throughput
- **RabbitMQ**: Para mensajería tradicional y AMQP
- **Apache Pulsar**: Para mensajería geo-distribuida
- **Redis Streams**: Para mensajería en tiempo real

#### Patrones de Mensajería
- **Point-to-Point**: Un mensaje para un consumidor
- **Publish-Subscribe**: Un mensaje para múltiples consumidores
- **Request-Reply**: Patrón síncrono
- **Fan-out**: Distribuir mensajes a múltiples colas

### 3. Event Streaming y Procesamiento en Tiempo Real

#### Event Streaming
- **Stream Processing**: Procesar eventos en tiempo real
- **Windowing**: Agrupar eventos por ventanas de tiempo
- **Aggregation**: Agregar datos en tiempo real
- **Pattern Matching**: Detectar patrones en streams

#### Procesamiento en Tiempo Real
- **Real-time Analytics**: Análisis en tiempo real
- **Complex Event Processing**: Procesamiento de eventos complejos
- **Stream Joins**: Unir múltiples streams
- **Stateful Processing**: Mantener estado entre eventos

## Implementación Práctica

### Patrón 1: Event Bus Distribuido

```python
import asyncio
import json
import time
import uuid
from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass, asdict
from enum import Enum

class EventType(Enum):
    """Tipos de eventos del sistema"""
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    ORDER_CREATED = "order_created"
    ORDER_PAID = "order_paid"
    PAYMENT_PROCESSED = "payment_processed"
    INVENTORY_UPDATED = "inventory_updated"

@dataclass
class Event:
    """Evento base del sistema"""
    id: str
    type: EventType
    aggregate_id: str
    data: Dict[str, Any]
    timestamp: float
    version: int
    source: str
    correlation_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el evento a diccionario"""
        result = asdict(self)
        result['type'] = self.type.value
        return result

class EventBus:
    """Bus de eventos distribuido"""
    
    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = {}
        self.event_store: List[Event] = []
        self.correlation_store: Dict[str, List[Event]] = {}
        
    def subscribe(self, event_type: EventType, handler: Callable):
        """Suscribe un handler a un tipo de evento"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)
        
    async def publish(self, event: Event):
        """Publica un evento"""
        # Almacenar evento
        self.event_store.append(event)
        
        # Almacenar por correlación
        if event.correlation_id:
            if event.correlation_id not in self.correlation_store:
                self.correlation_store[event.correlation_id] = []
            self.correlation_store[event.correlation_id].append(event)
        
        # Notificar a suscriptores
        if event.type in self.subscribers:
            for handler in self.subscribers[event.type]:
                try:
                    await handler(event)
                except Exception as e:
                    print(f"Error in event handler: {e}")
                    
    def get_events_by_correlation(self, correlation_id: str) -> List[Event]:
        """Obtiene eventos por ID de correlación"""
        return self.correlation_store.get(correlation_id, [])
        
    def get_events_by_aggregate(self, aggregate_id: str) -> List[Event]:
        """Obtiene eventos por ID de agregado"""
        return [e for e in self.event_store if e.aggregate_id == aggregate_id]

class EventHandler:
    """Handler base para eventos"""
    
    def __init__(self, name: str):
        self.name = name
        self.processed_events = []
        
    async def handle(self, event: Event):
        """Maneja un evento"""
        self.processed_events.append(event)
        print(f"[{self.name}] Processing event: {event.type.value}")
        
    def get_processed_events(self) -> List[Event]:
        """Obtiene eventos procesados"""
        return self.processed_events
```

### Patrón 2: Message Broker Simulado

```python
class MessageBroker:
    """Message broker simulado con múltiples colas"""
    
    def __init__(self):
        self.queues: Dict[str, List[Dict[str, Any]]] = {}
        self.subscribers: Dict[str, List[Callable]] = {}
        self.dead_letter_queue: List[Dict[str, Any]] = []
        self.max_retries = 3
        
    def create_queue(self, queue_name: str):
        """Crea una nueva cola"""
        if queue_name not in self.queues:
            self.queues[queue_name] = []
            
    def publish(self, queue_name: str, message: Dict[str, Any]):
        """Publica un mensaje en una cola"""
        if queue_name not in self.queues:
            self.create_queue(queue_name)
            
        message_with_metadata = {
            'id': str(uuid.uuid4()),
            'data': message,
            'timestamp': time.time(),
            'retry_count': 0,
            'delivered': False
        }
        
        self.queues[queue_name].append(message_with_metadata)
        
        # Notificar a suscriptores
        if queue_name in self.subscribers:
            for subscriber in self.subscribers[queue_name]:
                asyncio.create_task(subscriber(message_with_metadata))
                
    def subscribe(self, queue_name: str, handler: Callable):
        """Suscribe un handler a una cola"""
        if queue_name not in self.subscribers:
            self.subscribers[queue_name] = []
        self.subscribers[queue_name].append(handler)
        
    def consume(self, queue_name: str, handler: Callable):
        """Consume mensajes de una cola"""
        if queue_name not in self.queues:
            return
            
        while self.queues[queue_name]:
            message = self.queues[queue_name].pop(0)
            
            try:
                handler(message['data'])
                message['delivered'] = True
            except Exception as e:
                message['retry_count'] += 1
                if message['retry_count'] >= self.max_retries:
                    self.dead_letter_queue.append(message)
                else:
                    # Reintentar
                    self.queues[queue_name].append(message)
                    
    def get_queue_stats(self, queue_name: str) -> Dict[str, Any]:
        """Obtiene estadísticas de una cola"""
        if queue_name not in self.queues:
            return {}
            
        queue = self.queues[queue_name]
        return {
            'size': len(queue),
            'delivered': len([m for m in queue if m['delivered']]),
            'pending': len([m for m in queue if not m['delivered']]),
            'retries': sum(m['retry_count'] for m in queue)
        }

class KafkaProducer:
    """Productor de Kafka simulado"""
    
    def __init__(self, broker: MessageBroker):
        self.broker = broker
        
    async def send(self, topic: str, key: str, value: Dict[str, Any]):
        """Envía un mensaje a un topic"""
        message = {
            'key': key,
            'value': value,
            'topic': topic,
            'partition': hash(key) % 3  # Simular particionamiento
        }
        
        self.broker.publish(topic, message)
        print(f"Sent message to topic {topic}: {key}")

class KafkaConsumer:
    """Consumidor de Kafka simulado"""
    
    def __init__(self, broker: MessageBroker, group_id: str):
        self.broker = broker
        self.group_id = group_id
        self.consumed_messages = []
        
    def subscribe(self, topics: List[str]):
        """Suscribe a múltiples topics"""
        for topic in topics:
            self.broker.subscribe(topic, self.handle_message)
            
    def handle_message(self, message: Dict[str, Any]):
        """Maneja un mensaje recibido"""
        self.consumed_messages.append(message)
        print(f"[{self.group_id}] Consumed message: {message['key']}")
        
    def get_consumed_messages(self) -> List[Dict[str, Any]]:
        """Obtiene mensajes consumidos"""
        return self.consumed_messages
```

### Patrón 3: Stream Processor en Tiempo Real

```python
class StreamProcessor:
    """Procesador de streams en tiempo real"""
    
    def __init__(self):
        self.streams: Dict[str, List[Dict[str, Any]]] = {}
        self.processors: Dict[str, List[Callable]] = {}
        self.windows: Dict[str, List[Dict[str, Any]]] = {}
        
    def add_stream(self, stream_name: str):
        """Añade un nuevo stream"""
        if stream_name not in self.streams:
            self.streams[stream_name] = []
            self.windows[stream_name] = []
            
    def add_event(self, stream_name: str, event: Dict[str, Any]):
        """Añade un evento a un stream"""
        if stream_name not in self.streams:
            self.add_stream(stream_name)
            
        event_with_metadata = {
            'id': str(uuid.uuid4()),
            'data': event,
            'timestamp': time.time()
        }
        
        self.streams[stream_name].append(event_with_metadata)
        self.windows[stream_name].append(event_with_metadata)
        
        # Mantener solo los últimos 1000 eventos en la ventana
        if len(self.windows[stream_name]) > 1000:
            self.windows[stream_name].pop(0)
            
        # Procesar eventos
        if stream_name in self.processors:
            for processor in self.processors[stream_name]:
                asyncio.create_task(processor(self.windows[stream_name]))
                
    def add_processor(self, stream_name: str, processor: Callable):
        """Añade un procesador a un stream"""
        if stream_name not in self.processors:
            self.processors[stream_name] = []
        self.processors[stream_name].append(processor)
        
    def get_stream_stats(self, stream_name: str) -> Dict[str, Any]:
        """Obtiene estadísticas de un stream"""
        if stream_name not in self.streams:
            return {}
            
        stream = self.streams[stream_name]
        window = self.windows[stream_name]
        
        return {
            'total_events': len(stream),
            'window_events': len(window),
            'latest_timestamp': max(e['timestamp'] for e in window) if window else 0,
            'oldest_timestamp': min(e['timestamp'] for e in window) if window else 0
        }

class ComplexEventProcessor:
    """Procesador de eventos complejos"""
    
    def __init__(self):
        self.patterns: List[Dict[str, Any]] = []
        self.matches: List[Dict[str, Any]] = []
        
    def add_pattern(self, name: str, conditions: List[Callable], window_size: int = 60):
        """Añade un patrón a detectar"""
        pattern = {
            'name': name,
            'conditions': conditions,
            'window_size': window_size,
            'events': []
        }
        self.patterns.append(pattern)
        
    def process_event(self, event: Dict[str, Any]):
        """Procesa un evento para detectar patrones"""
        for pattern in self.patterns:
            pattern['events'].append(event)
            
            # Mantener solo eventos en la ventana
            current_time = time.time()
            pattern['events'] = [
                e for e in pattern['events'] 
                if current_time - e['timestamp'] <= pattern['window_size']
            ]
            
            # Verificar condiciones del patrón
            if self.check_pattern_conditions(pattern):
                match = {
                    'pattern_name': pattern['name'],
                    'matched_at': current_time,
                    'events': pattern['events'].copy()
                }
                self.matches.append(match)
                print(f"Pattern '{pattern['name']}' matched!")
                
    def check_pattern_conditions(self, pattern: Dict[str, Any]) -> bool:
        """Verifica si se cumplen las condiciones de un patrón"""
        try:
            for condition in pattern['conditions']:
                if not condition(pattern['events']):
                    return False
            return True
        except Exception:
            return False
            
    def get_matches(self) -> List[Dict[str, Any]]:
        """Obtiene patrones detectados"""
        return self.matches
```

### Patrón 4: Sistema de Eventos Integrado

```python
class EventDrivenSystem:
    """Sistema completo basado en eventos"""
    
    def __init__(self):
        self.event_bus = EventBus()
        self.message_broker = MessageBroker()
        self.stream_processor = StreamProcessor()
        self.cep = ComplexEventProcessor()
        self.setup_handlers()
        
    def setup_handlers(self):
        """Configura handlers del sistema"""
        # Event bus handlers
        self.event_bus.subscribe(EventType.USER_CREATED, self.handle_user_created)
        self.event_bus.subscribe(EventType.ORDER_CREATED, self.handle_order_created)
        self.event_bus.subscribe(EventType.PAYMENT_PROCESSED, self.handle_payment_processed)
        
        # Message broker handlers
        self.message_broker.subscribe('user_events', self.handle_user_message)
        self.message_broker.subscribe('order_events', self.handle_order_message)
        
        # Stream processor handlers
        self.stream_processor.add_processor('user_activity', self.process_user_activity)
        self.stream_processor.add_processor('order_flow', self.process_order_flow)
        
        # CEP patterns
        self.setup_cep_patterns()
        
    def setup_cep_patterns(self):
        """Configura patrones de CEP"""
        # Patrón: Usuario hace múltiples órdenes en poco tiempo
        def multiple_orders_condition(events):
            order_events = [e for e in events if e['data'].get('type') == 'order_created']
            return len(order_events) >= 3
            
        self.cep.add_pattern('multiple_orders', [multiple_orders_condition], window_size=300)
        
        # Patrón: Orden de alto valor
        def high_value_order_condition(events):
            order_events = [e for e in events if e['data'].get('type') == 'order_created']
            for event in order_events:
                if event['data'].get('amount', 0) > 1000:
                    return True
            return False
            
        self.cep.add_pattern('high_value_order', [high_value_order_condition], window_size=60)
        
    async def handle_user_created(self, event: Event):
        """Maneja evento de usuario creado"""
        print(f"User created: {event.aggregate_id}")
        
        # Publicar en message broker
        self.message_broker.publish('user_events', {
            'type': 'user_created',
            'user_id': event.aggregate_id,
            'data': event.data
        })
        
        # Añadir al stream processor
        self.stream_processor.add_event('user_activity', {
            'type': 'user_created',
            'user_id': event.aggregate_id,
            'timestamp': event.timestamp
        })
        
    async def handle_order_created(self, event: Event):
        """Maneja evento de orden creada"""
        print(f"Order created: {event.aggregate_id}")
        
        # Publicar en message broker
        self.message_broker.publish('order_events', {
            'type': 'order_created',
            'order_id': event.aggregate_id,
            'data': event.data
        })
        
        # Añadir al stream processor
        self.stream_processor.add_event('order_flow', {
            'type': 'order_created',
            'order_id': event.aggregate_id,
            'amount': event.data.get('amount', 0),
            'timestamp': event.timestamp
        })
        
        # Procesar en CEP
        self.cep.process_event({
            'type': 'order_created',
            'order_id': event.aggregate_id,
            'amount': event.data.get('amount', 0),
            'timestamp': event.timestamp
        })
        
    async def handle_payment_processed(self, event: Event):
        """Maneja evento de pago procesado"""
        print(f"Payment processed: {event.aggregate_id}")
        
        # Añadir al stream processor
        self.stream_processor.add_event('order_flow', {
            'type': 'payment_processed',
            'order_id': event.data.get('order_id'),
            'timestamp': event.timestamp
        })
        
    def handle_user_message(self, message: Dict[str, Any]):
        """Maneja mensaje del broker de usuarios"""
        print(f"User message: {message['data']['type']}")
        
    def handle_order_message(self, message: Dict[str, Any]):
        """Maneja mensaje del broker de órdenes"""
        print(f"Order message: {message['data']['type']}")
        
    async def process_user_activity(self, events: List[Dict[str, Any]]):
        """Procesa actividad de usuarios"""
        if events:
            latest_event = events[-1]
            print(f"Processing user activity: {len(events)} events")
            
    async def process_order_flow(self, events: List[Dict[str, Any]]):
        """Procesa flujo de órdenes"""
        if events:
            latest_event = events[-1]
            print(f"Processing order flow: {len(events)} events")
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Notificaciones en Tiempo Real

```python
# ejercicio_notificaciones_tiempo_real.py
"""
Ejercicio: Implementar un sistema de notificaciones en tiempo real con:
- Event streaming para notificaciones
- Patrones de CEP para detectar eventos importantes
- Sistema de suscripciones personalizadas
- Delivery garantizado
"""

class NotificationSystem:
    """Sistema de notificaciones en tiempo real"""
    
    def __init__(self):
        self.event_bus = EventBus()
        self.stream_processor = StreamProcessor()
        self.cep = ComplexEventProcessor()
        self.subscriptions = {}
        self.notification_history = []
        
    def subscribe_user(self, user_id: str, event_types: List[EventType]):
        """Suscribe un usuario a tipos de eventos"""
        self.subscriptions[user_id] = event_types
        
    def send_notification(self, user_id: str, message: str, event_type: EventType):
        """Envía una notificación a un usuario"""
        notification = {
            'id': str(uuid.uuid4()),
            'user_id': user_id,
            'message': message,
            'event_type': event_type,
            'timestamp': time.time(),
            'delivered': False
        }
        
        self.notification_history.append(notification)
        
        # Publicar evento
        event = Event(
            id=str(uuid.uuid4()),
            type=event_type,
            aggregate_id=user_id,
            data={'message': message},
            timestamp=time.time(),
            version=1,
            source='notification_system'
        )
        
        asyncio.create_task(self.event_bus.publish(event))
        
    def get_user_notifications(self, user_id: str) -> List[Dict[str, Any]]:
        """Obtiene notificaciones de un usuario"""
        return [n for n in self.notification_history if n['user_id'] == user_id]
```

### Ejercicio 2: Sistema de Analytics en Tiempo Real

```python
# ejercicio_analytics_tiempo_real.py
"""
Ejercicio: Implementar un sistema de analytics en tiempo real con:
- Agregación de datos en ventanas de tiempo
- Métricas personalizadas
- Alertas automáticas
- Dashboard en tiempo real
"""

class RealTimeAnalytics:
    """Sistema de analytics en tiempo real"""
    
    def __init__(self):
        self.stream_processor = StreamProcessor()
        self.metrics = {}
        self.alerts = []
        self.dashboards = {}
        
    def add_metric(self, name: str, aggregation_type: str = 'sum'):
        """Añade una nueva métrica"""
        self.metrics[name] = {
            'type': aggregation_type,
            'values': [],
            'windows': {}
        }
        
    def record_event(self, stream_name: str, event: Dict[str, Any]):
        """Registra un evento para analytics"""
        self.stream_processor.add_event(stream_name, event)
        
        # Actualizar métricas
        for metric_name, metric in self.metrics.items():
            if metric_name in event:
                self.update_metric(metric_name, event[metric_name])
                
    def update_metric(self, metric_name: str, value: float):
        """Actualiza una métrica"""
        if metric_name not in self.metrics:
            return
            
        metric = self.metrics[metric_name]
        metric['values'].append(value)
        
        # Mantener solo los últimos 1000 valores
        if len(metric['values']) > 1000:
            metric['values'].pop(0)
            
        # Calcular agregaciones
        if metric['type'] == 'sum':
            metric['current_value'] = sum(metric['values'])
        elif metric['type'] == 'avg':
            metric['current_value'] = sum(metric['values']) / len(metric['values'])
        elif metric['type'] == 'max':
            metric['current_value'] = max(metric['values'])
        elif metric['type'] == 'min':
            metric['current_value'] = min(metric['values'])
            
    def get_metric(self, name: str) -> Optional[float]:
        """Obtiene el valor actual de una métrica"""
        if name in self.metrics:
            return self.metrics[name].get('current_value')
        return None
        
    def add_alert(self, metric_name: str, condition: str, threshold: float):
        """Añade una alerta para una métrica"""
        alert = {
            'id': str(uuid.uuid4()),
            'metric_name': metric_name,
            'condition': condition,
            'threshold': threshold,
            'active': True,
            'triggered_at': None
        }
        self.alerts.append(alert)
        
    def check_alerts(self):
        """Verifica si se han disparado alertas"""
        for alert in self.alerts:
            if not alert['active']:
                continue
                
            metric_value = self.get_metric(alert['metric_name'])
            if metric_value is None:
                continue
                
            triggered = False
            if alert['condition'] == 'gt' and metric_value > alert['threshold']:
                triggered = True
            elif alert['condition'] == 'lt' and metric_value < alert['threshold']:
                triggered = True
            elif alert['condition'] == 'eq' and metric_value == alert['threshold']:
                triggered = True
                
            if triggered and not alert['triggered_at']:
                alert['triggered_at'] = time.time()
                print(f"ALERT: {alert['metric_name']} {alert['condition']} {alert['threshold']}")
```

## Resumen de la Clase

En esta clase hemos explorado:

1. **Event-Driven Architecture**: Arquitecturas basadas en eventos para alta escalabilidad
2. **Message Brokers**: Sistemas de mensajería distribuida (Kafka, RabbitMQ)
3. **Event Streaming**: Procesamiento de eventos en tiempo real
4. **Complex Event Processing**: Detección de patrones complejos en streams
5. **Real-time Analytics**: Sistemas de analytics en tiempo real

## Navegación

- **Anterior**: [Clase 1: Arquitecturas de Microservicios Avanzadas](clase_1_microservicios_avanzados.md)
- **Siguiente**: [Clase 3: APIs de Alto Rendimiento](clase_3_apis_alto_rendimiento.md)
- **Inicio**: [README Principal](../../README.md)

## Próximos Pasos

En la siguiente clase exploraremos APIs de alto rendimiento, incluyendo APIs asíncronas de alta concurrencia, GraphQL avanzado, gRPC y sistemas de load balancing y auto-scaling.
