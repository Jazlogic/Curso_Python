# Clase 5: Procesamiento de Datos en Tiempo Real

## Objetivos de la Clase
- Implementar stream processing con Apache Kafka
- Crear pipelines de datos en tiempo real
- Implementar analytics en tiempo real
- Diseñar sistemas de event streaming
- Crear data pipelines escalables

## 1. Stream Processing con Apache Kafka

### Kafka Producer y Consumer
```python
# real_time_processing/kafka_streaming/kafka_client.py
from kafka import KafkaProducer, KafkaConsumer
from kafka.errors import KafkaError
import json
import time
import logging
from typing import Dict, Any, List
from datetime import datetime

class KafkaStreamProcessor:
    def __init__(self, bootstrap_servers: List[str]):
        self.bootstrap_servers = bootstrap_servers
        self.producer = None
        self.consumer = None
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def create_producer(self):
        """Crear productor de Kafka"""
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None
            )
            self.logger.info("Kafka producer created successfully")
        except Exception as e:
            self.logger.error(f"Error creating Kafka producer: {e}")
            raise
    
    def create_consumer(self, topic: str, group_id: str):
        """Crear consumidor de Kafka"""
        try:
            self.consumer = KafkaConsumer(
                topic,
                bootstrap_servers=self.bootstrap_servers,
                group_id=group_id,
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                value_deserializer=lambda x: json.loads(x.decode('utf-8'))
            )
            self.logger.info(f"Kafka consumer created for topic: {topic}")
        except Exception as e:
            self.logger.error(f"Error creating Kafka consumer: {e}")
            raise
    
    def send_message(self, topic: str, message: Dict[str, Any], key: str = None):
        """Enviar mensaje a Kafka"""
        try:
            future = self.producer.send(topic, value=message, key=key)
            record_metadata = future.get(timeout=10)
            
            self.logger.info(
                f"Message sent to topic {record_metadata.topic} "
                f"partition {record_metadata.partition} "
                f"offset {record_metadata.offset}"
            )
            return True
        except KafkaError as e:
            self.logger.error(f"Error sending message: {e}")
            return False
    
    def send_batch_messages(self, topic: str, messages: List[Dict[str, Any]]):
        """Enviar mensajes en lote"""
        success_count = 0
        
        for message in messages:
            if self.send_message(topic, message):
                success_count += 1
        
        self.logger.info(f"Sent {success_count}/{len(messages)} messages successfully")
        return success_count
    
    def consume_messages(self, callback_func, timeout_ms: int = 1000):
        """Consumir mensajes de Kafka"""
        if not self.consumer:
            raise ValueError("Consumer not initialized")
        
        try:
            for message in self.consumer:
                try:
                    callback_func(message.value, message.key, message.topic, message.offset)
                except Exception as e:
                    self.logger.error(f"Error processing message: {e}")
        except KeyboardInterrupt:
            self.logger.info("Stopping message consumption")
        finally:
            self.consumer.close()
    
    def close(self):
        """Cerrar conexiones"""
        if self.producer:
            self.producer.close()
        if self.consumer:
            self.consumer.close()
        self.logger.info("Kafka connections closed")

class EventGenerator:
    def __init__(self):
        self.event_types = ["user_click", "purchase", "page_view", "search", "add_to_cart"]
        self.user_ids = [f"user_{i}" for i in range(1, 1001)]
        self.product_ids = [f"product_{i}" for i in range(1, 501)]
    
    def generate_user_event(self) -> Dict[str, Any]:
        """Generar evento de usuario"""
        import random
        
        event_type = random.choice(self.event_types)
        user_id = random.choice(self.user_ids)
        
        event = {
            "event_id": f"evt_{int(time.time() * 1000)}",
            "event_type": event_type,
            "user_id": user_id,
            "timestamp": datetime.now().isoformat(),
            "session_id": f"session_{random.randint(1000, 9999)}"
        }
        
        if event_type == "purchase":
            event.update({
                "product_id": random.choice(self.product_ids),
                "amount": round(random.uniform(10.0, 500.0), 2),
                "currency": "USD"
            })
        elif event_type == "page_view":
            event.update({
                "page_url": f"/product/{random.choice(self.product_ids)}",
                "duration": random.randint(5, 300)
            })
        elif event_type == "search":
            event.update({
                "query": f"search_term_{random.randint(1, 100)}",
                "results_count": random.randint(0, 50)
            })
        
        return event
    
    def generate_batch_events(self, count: int) -> List[Dict[str, Any]]:
        """Generar lote de eventos"""
        return [self.generate_user_event() for _ in range(count)]
```

## 2. Real-time Analytics

### Analytics en Tiempo Real
```python
# real_time_processing/analytics/real_time_analytics.py
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from collections import defaultdict, deque
import time
from datetime import datetime, timedelta
import json

class RealTimeAnalytics:
    def __init__(self, window_size_minutes: int = 5):
        self.window_size = window_size_minutes
        self.events_buffer = deque(maxlen=10000)
        self.analytics_data = defaultdict(lambda: {
            'count': 0,
            'total_amount': 0.0,
            'unique_users': set(),
            'event_types': defaultdict(int),
            'timestamps': []
        })
        self.last_cleanup = time.time()
    
    def add_event(self, event: Dict[str, Any]):
        """Agregar evento para análisis"""
        current_time = time.time()
        
        # Agregar evento al buffer
        self.events_buffer.append({
            'event': event,
            'timestamp': current_time
        })
        
        # Actualizar analytics
        self._update_analytics(event, current_time)
        
        # Limpiar datos antiguos periódicamente
        if current_time - self.last_cleanup > 60:  # Cada minuto
            self._cleanup_old_data(current_time)
            self.last_cleanup = current_time
    
    def _update_analytics(self, event: Dict[str, Any], timestamp: float):
        """Actualizar métricas de analytics"""
        window_key = int(timestamp // (self.window_size * 60))
        
        analytics = self.analytics_data[window_key]
        analytics['count'] += 1
        analytics['unique_users'].add(event.get('user_id', 'unknown'))
        analytics['event_types'][event.get('event_type', 'unknown')] += 1
        analytics['timestamps'].append(timestamp)
        
        # Métricas específicas por tipo de evento
        if event.get('event_type') == 'purchase':
            analytics['total_amount'] += event.get('amount', 0.0)
    
    def _cleanup_old_data(self, current_time: float):
        """Limpiar datos fuera de la ventana de tiempo"""
        cutoff_time = current_time - (self.window_size * 60)
        cutoff_window = int(cutoff_time // (self.window_size * 60))
        
        keys_to_remove = []
        for window_key in self.analytics_data:
            if window_key < cutoff_window:
                keys_to_remove.append(window_key)
        
        for key in keys_to_remove:
            del self.analytics_data[key]
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Obtener métricas actuales"""
        current_time = time.time()
        current_window = int(current_time // (self.window_size * 60))
        
        if current_window not in self.analytics_data:
            return {
                'total_events': 0,
                'unique_users': 0,
                'total_amount': 0.0,
                'event_types': {},
                'avg_events_per_minute': 0.0
            }
        
        analytics = self.analytics_data[current_window]
        
        # Calcular eventos por minuto
        if analytics['timestamps']:
            time_span = max(analytics['timestamps']) - min(analytics['timestamps'])
            events_per_minute = len(analytics['timestamps']) / max(time_span / 60, 1)
        else:
            events_per_minute = 0.0
        
        return {
            'total_events': analytics['count'],
            'unique_users': len(analytics['unique_users']),
            'total_amount': analytics['total_amount'],
            'event_types': dict(analytics['event_types']),
            'avg_events_per_minute': round(events_per_minute, 2),
            'window_size_minutes': self.window_size
        }
    
    def get_trend_analysis(self, hours: int = 1) -> Dict[str, Any]:
        """Análisis de tendencias"""
        current_time = time.time()
        start_window = int((current_time - (hours * 3600)) // (self.window_size * 60))
        current_window = int(current_time // (self.window_size * 60))
        
        windows = []
        for window_key in range(start_window, current_window + 1):
            if window_key in self.analytics_data:
                windows.append(self.analytics_data[window_key])
        
        if not windows:
            return {'error': 'No data available for trend analysis'}
        
        # Calcular tendencias
        event_counts = [w['count'] for w in windows]
        user_counts = [len(w['unique_users']) for w in windows]
        amounts = [w['total_amount'] for w in windows]
        
        return {
            'total_windows': len(windows),
            'total_events': sum(event_counts),
            'total_unique_users': len(set().union(*[w['unique_users'] for w in windows])),
            'total_amount': sum(amounts),
            'avg_events_per_window': np.mean(event_counts),
            'avg_users_per_window': np.mean(user_counts),
            'avg_amount_per_window': np.mean(amounts),
            'trend_direction': 'increasing' if event_counts[-1] > event_counts[0] else 'decreasing'
        }
    
    def get_event_type_breakdown(self) -> Dict[str, Any]:
        """Desglose por tipo de evento"""
        current_time = time.time()
        current_window = int(current_time // (self.window_size * 60))
        
        if current_window not in self.analytics_data:
            return {'event_types': {}}
        
        analytics = self.analytics_data[current_window]
        total_events = analytics['count']
        
        breakdown = {}
        for event_type, count in analytics['event_types'].items():
            breakdown[event_type] = {
                'count': count,
                'percentage': round((count / total_events) * 100, 2) if total_events > 0 else 0
            }
        
        return {
            'event_types': breakdown,
            'total_events': total_events
        }

class AlertSystem:
    def __init__(self, analytics: RealTimeAnalytics):
        self.analytics = analytics
        self.alerts = []
        self.thresholds = {
            'high_event_rate': 100,  # eventos por minuto
            'low_event_rate': 10,
            'high_error_rate': 0.1,  # 10% de errores
            'high_amount_threshold': 10000.0
        }
    
    def check_alerts(self) -> List[Dict[str, Any]]:
        """Verificar alertas basadas en métricas actuales"""
        current_metrics = self.analytics.get_current_metrics()
        new_alerts = []
        
        # Alerta por alta tasa de eventos
        if current_metrics['avg_events_per_minute'] > self.thresholds['high_event_rate']:
            alert = {
                'type': 'high_event_rate',
                'message': f"High event rate detected: {current_metrics['avg_events_per_minute']} events/min",
                'severity': 'warning',
                'timestamp': datetime.now().isoformat(),
                'value': current_metrics['avg_events_per_minute'],
                'threshold': self.thresholds['high_event_rate']
            }
            new_alerts.append(alert)
        
        # Alerta por baja tasa de eventos
        if current_metrics['avg_events_per_minute'] < self.thresholds['low_event_rate']:
            alert = {
                'type': 'low_event_rate',
                'message': f"Low event rate detected: {current_metrics['avg_events_per_minute']} events/min",
                'severity': 'info',
                'timestamp': datetime.now().isoformat(),
                'value': current_metrics['avg_events_per_minute'],
                'threshold': self.thresholds['low_event_rate']
            }
            new_alerts.append(alert)
        
        # Alerta por alto monto total
        if current_metrics['total_amount'] > self.thresholds['high_amount_threshold']:
            alert = {
                'type': 'high_amount',
                'message': f"High total amount: ${current_metrics['total_amount']:.2f}",
                'severity': 'warning',
                'timestamp': datetime.now().isoformat(),
                'value': current_metrics['total_amount'],
                'threshold': self.thresholds['high_amount_threshold']
            }
            new_alerts.append(alert)
        
        self.alerts.extend(new_alerts)
        return new_alerts
    
    def get_recent_alerts(self, hours: int = 1) -> List[Dict[str, Any]]:
        """Obtener alertas recientes"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_alerts = []
        for alert in self.alerts:
            alert_time = datetime.fromisoformat(alert['timestamp'])
            if alert_time > cutoff_time:
                recent_alerts.append(alert)
        
        return recent_alerts
```

## 3. Event Streaming

### Event Streaming System
```python
# real_time_processing/event_streaming/event_stream.py
import asyncio
import json
import time
from typing import Dict, List, Any, Callable, Optional
from datetime import datetime
import logging
from dataclasses import dataclass, asdict

@dataclass
class Event:
    id: str
    type: str
    data: Dict[str, Any]
    timestamp: datetime
    source: str
    version: str = "1.0"

class EventStream:
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self.event_history: List[Event] = []
        self.max_history = 10000
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def publish_event(self, event: Event):
        """Publicar evento al stream"""
        # Agregar a historial
        self.event_history.append(event)
        
        # Mantener tamaño del historial
        if len(self.event_history) > self.max_history:
            self.event_history.pop(0)
        
        # Notificar suscriptores
        if event.type in self.subscribers:
            for callback in self.subscribers[event.type]:
                try:
                    callback(event)
                except Exception as e:
                    self.logger.error(f"Error in event callback: {e}")
        
        self.logger.info(f"Event published: {event.type} from {event.source}")
    
    def subscribe(self, event_type: str, callback: Callable):
        """Suscribirse a eventos de un tipo específico"""
        self.subscribers[event_type].append(callback)
        self.logger.info(f"Subscribed to event type: {event_type}")
    
    def unsubscribe(self, event_type: str, callback: Callable):
        """Desuscribirse de eventos"""
        if event_type in self.subscribers:
            self.subscribers[event_type] = [
                cb for cb in self.subscribers[event_type] if cb != callback
            ]
            self.logger.info(f"Unsubscribed from event type: {event_type}")
    
    def get_recent_events(self, event_type: Optional[str] = None, limit: int = 100) -> List[Event]:
        """Obtener eventos recientes"""
        events = self.event_history
        
        if event_type:
            events = [e for e in events if e.type == event_type]
        
        return events[-limit:]
    
    def get_event_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del stream"""
        event_types = defaultdict(int)
        sources = defaultdict(int)
        
        for event in self.event_history:
            event_types[event.type] += 1
            sources[event.source] += 1
        
        return {
            'total_events': len(self.event_history),
            'event_types': dict(event_types),
            'sources': dict(sources),
            'subscribers': {k: len(v) for k, v in self.subscribers.items()}
        }

class EventProcessor:
    def __init__(self, event_stream: EventStream):
        self.event_stream = event_stream
        self.processors: Dict[str, Callable] = {}
        self.setup_processors()
    
    def setup_processors(self):
        """Configurar procesadores de eventos"""
        self.processors['user_click'] = self.process_user_click
        self.processors['purchase'] = self.process_purchase
        self.processors['page_view'] = self.process_page_view
        self.processors['search'] = self.process_search
    
    def process_user_click(self, event: Event):
        """Procesar evento de click de usuario"""
        data = event.data
        
        # Análisis de comportamiento
        click_data = {
            'user_id': data.get('user_id'),
            'element_id': data.get('element_id'),
            'page_url': data.get('page_url'),
            'timestamp': event.timestamp.isoformat(),
            'session_id': data.get('session_id')
        }
        
        # Aquí se podría enviar a analytics, ML models, etc.
        print(f"Processing user click: {click_data}")
    
    def process_purchase(self, event: Event):
        """Procesar evento de compra"""
        data = event.data
        
        purchase_data = {
            'user_id': data.get('user_id'),
            'product_id': data.get('product_id'),
            'amount': data.get('amount'),
            'currency': data.get('currency', 'USD'),
            'timestamp': event.timestamp.isoformat(),
            'order_id': data.get('order_id')
        }
        
        # Procesamiento de compra
        print(f"Processing purchase: {purchase_data}")
        
        # Aquí se podría actualizar inventario, enviar confirmación, etc.
    
    def process_page_view(self, event: Event):
        """Procesar evento de vista de página"""
        data = event.data
        
        view_data = {
            'user_id': data.get('user_id'),
            'page_url': data.get('page_url'),
            'duration': data.get('duration'),
            'timestamp': event.timestamp.isoformat(),
            'referrer': data.get('referrer')
        }
        
        print(f"Processing page view: {view_data}")
    
    def process_search(self, event: Event):
        """Procesar evento de búsqueda"""
        data = event.data
        
        search_data = {
            'user_id': data.get('user_id'),
            'query': data.get('query'),
            'results_count': data.get('results_count'),
            'timestamp': event.timestamp.isoformat(),
            'filters': data.get('filters', {})
        }
        
        print(f"Processing search: {search_data}")
    
    def start_processing(self):
        """Iniciar procesamiento de eventos"""
        for event_type, processor in self.processors.items():
            self.event_stream.subscribe(event_type, processor)
        
        print("Event processing started")

class EventGenerator:
    def __init__(self, event_stream: EventStream):
        self.event_stream = event_stream
        self.running = False
    
    async def generate_events(self, interval_seconds: float = 1.0):
        """Generar eventos continuamente"""
        self.running = True
        event_id = 1
        
        while self.running:
            # Generar evento aleatorio
            event = self._generate_random_event(event_id)
            self.event_stream.publish_event(event)
            
            event_id += 1
            await asyncio.sleep(interval_seconds)
    
    def _generate_random_event(self, event_id: int) -> Event:
        """Generar evento aleatorio"""
        import random
        
        event_types = ['user_click', 'purchase', 'page_view', 'search']
        event_type = random.choice(event_types)
        
        data = {
            'user_id': f"user_{random.randint(1, 1000)}",
            'session_id': f"session_{random.randint(1000, 9999)}"
        }
        
        if event_type == 'user_click':
            data.update({
                'element_id': f"btn_{random.randint(1, 50)}",
                'page_url': f"/product/{random.randint(1, 100)}"
            })
        elif event_type == 'purchase':
            data.update({
                'product_id': f"product_{random.randint(1, 500)}",
                'amount': round(random.uniform(10.0, 500.0), 2),
                'currency': 'USD',
                'order_id': f"order_{random.randint(10000, 99999)}"
            })
        elif event_type == 'page_view':
            data.update({
                'page_url': f"/page/{random.randint(1, 20)}",
                'duration': random.randint(5, 300),
                'referrer': f"https://google.com/search?q=term_{random.randint(1, 100)}"
            })
        elif event_type == 'search':
            data.update({
                'query': f"search_term_{random.randint(1, 100)}",
                'results_count': random.randint(0, 50),
                'filters': {'category': random.choice(['electronics', 'books', 'clothing'])}
            })
        
        return Event(
            id=f"evt_{event_id}",
            type=event_type,
            data=data,
            timestamp=datetime.now(),
            source="event_generator"
        )
    
    def stop(self):
        """Detener generación de eventos"""
        self.running = False
```

## 4. Ejercicios Prácticos

### Ejercicio 1: Sistema de Stream Processing
```python
# ejercicio_stream_processing.py
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import random

class StreamProcessingDemo:
    def __init__(self):
        self.event_stream = EventStream()
        self.event_processor = EventProcessor(self.event_stream)
        self.analytics = RealTimeAnalytics(window_size_minutes=2)
        self.alert_system = AlertSystem(self.analytics)
        self.setup_analytics_subscription()
    
    def setup_analytics_subscription(self):
        """Configurar suscripción para analytics"""
        def analytics_callback(event: Event):
            self.analytics.add_event(event.data)
            
            # Verificar alertas
            alerts = self.alert_system.check_alerts()
            if alerts:
                print(f"\n=== ALERTS DETECTED ===")
                for alert in alerts:
                    print(f"[{alert['severity'].upper()}] {alert['message']}")
        
        # Suscribirse a todos los tipos de eventos para analytics
        for event_type in ['user_click', 'purchase', 'page_view', 'search']:
            self.event_stream.subscribe(event_type, analytics_callback)
    
    async def run_demo(self, duration_minutes: int = 5):
        """Ejecutar demo de stream processing"""
        print(f"Starting Stream Processing Demo for {duration_minutes} minutes...")
        
        # Iniciar procesamiento de eventos
        self.event_processor.start_processing()
        
        # Crear generador de eventos
        event_generator = EventGenerator(self.event_stream)
        
        # Iniciar generación de eventos
        generator_task = asyncio.create_task(
            event_generator.generate_events(interval_seconds=0.5)
        )
        
        # Iniciar monitoreo de métricas
        monitor_task = asyncio.create_task(
            self.monitor_metrics(duration_minutes * 60)
        )
        
        # Esperar a que termine el demo
        await asyncio.gather(generator_task, monitor_task)
        
        # Mostrar resultados finales
        self.show_final_results()
    
    async def monitor_metrics(self, duration_seconds: int):
        """Monitorear métricas en tiempo real"""
        start_time = time.time()
        
        while time.time() - start_time < duration_seconds:
            # Obtener métricas actuales
            metrics = self.analytics.get_current_metrics()
            
            # Mostrar métricas
            print(f"\n=== REAL-TIME METRICS ===")
            print(f"Total Events: {metrics['total_events']}")
            print(f"Unique Users: {metrics['unique_users']}")
            print(f"Total Amount: ${metrics['total_amount']:.2f}")
            print(f"Events/Min: {metrics['avg_events_per_minute']}")
            print(f"Event Types: {metrics['event_types']}")
            
            # Mostrar tendencias
            trends = self.analytics.get_trend_analysis(hours=1)
            print(f"\n=== TREND ANALYSIS ===")
            print(f"Total Events (1h): {trends['total_events']}")
            print(f"Avg Events/Window: {trends['avg_events_per_window']:.2f}")
            print(f"Trend Direction: {trends['trend_direction']}")
            
            # Mostrar alertas recientes
            recent_alerts = self.alert_system.get_recent_alerts(hours=1)
            if recent_alerts:
                print(f"\n=== RECENT ALERTS ===")
                for alert in recent_alerts[-3:]:  # Últimas 3 alertas
                    print(f"[{alert['severity']}] {alert['message']}")
            
            await asyncio.sleep(10)  # Actualizar cada 10 segundos
    
    def show_final_results(self):
        """Mostrar resultados finales del demo"""
        print(f"\n{'='*50}")
        print(f"FINAL RESULTS")
        print(f"{'='*50}")
        
        # Estadísticas del stream
        stream_stats = self.event_stream.get_event_stats()
        print(f"\nStream Statistics:")
        print(f"Total Events: {stream_stats['total_events']}")
        print(f"Event Types: {stream_stats['event_types']}")
        print(f"Sources: {stream_stats['sources']}")
        
        # Métricas finales
        final_metrics = self.analytics.get_current_metrics()
        print(f"\nFinal Analytics:")
        print(f"Total Events: {final_metrics['total_events']}")
        print(f"Unique Users: {final_metrics['unique_users']}")
        print(f"Total Amount: ${final_metrics['total_amount']:.2f}")
        
        # Desglose por tipo de evento
        breakdown = self.analytics.get_event_type_breakdown()
        print(f"\nEvent Type Breakdown:")
        for event_type, data in breakdown['event_types'].items():
            print(f"  {event_type}: {data['count']} ({data['percentage']}%)")
        
        # Alertas totales
        all_alerts = self.alert_system.get_recent_alerts(hours=24)
        print(f"\nTotal Alerts (24h): {len(all_alerts)}")
        
        alert_types = {}
        for alert in all_alerts:
            alert_type = alert['type']
            alert_types[alert_type] = alert_types.get(alert_type, 0) + 1
        
        for alert_type, count in alert_types.items():
            print(f"  {alert_type}: {count}")

async def main():
    demo = StreamProcessingDemo()
    await demo.run_demo(duration_minutes=3)

if __name__ == "__main__":
    asyncio.run(main())
```

### Ejercicio 2: Data Pipeline en Tiempo Real
```python
# ejercicio_data_pipeline.py
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import random

class DataPipeline:
    def __init__(self):
        self.pipeline_stages = []
        self.data_buffer = []
        self.processed_data = []
        self.metrics = {
            'total_processed': 0,
            'total_errors': 0,
            'processing_times': [],
            'stage_metrics': {}
        }
    
    def add_stage(self, stage_name: str, processor_func):
        """Agregar etapa al pipeline"""
        self.pipeline_stages.append({
            'name': stage_name,
            'processor': processor_func
        })
        self.metrics['stage_metrics'][stage_name] = {
            'processed': 0,
            'errors': 0,
            'avg_processing_time': 0.0
        }
        print(f"Added pipeline stage: {stage_name}")
    
    async def process_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Procesar datos a través del pipeline"""
        start_time = time.time()
        current_data = data.copy()
        
        try:
            for stage in self.pipeline_stages:
                stage_start = time.time()
                
                # Procesar en la etapa
                current_data = await stage['processor'](current_data)
                
                # Actualizar métricas de la etapa
                stage_time = time.time() - stage_start
                stage_name = stage['name']
                
                self.metrics['stage_metrics'][stage_name]['processed'] += 1
                self.metrics['stage_metrics'][stage_name]['avg_processing_time'] = (
                    (self.metrics['stage_metrics'][stage_name]['avg_processing_time'] * 
                     (self.metrics['stage_metrics'][stage_name]['processed'] - 1) + stage_time) /
                    self.metrics['stage_metrics'][stage_name]['processed']
                )
            
            # Actualizar métricas generales
            total_time = time.time() - start_time
            self.metrics['total_processed'] += 1
            self.metrics['processing_times'].append(total_time)
            
            # Mantener solo los últimos 1000 tiempos
            if len(self.metrics['processing_times']) > 1000:
                self.metrics['processing_times'] = self.metrics['processing_times'][-1000:]
            
            self.processed_data.append(current_data)
            
            return current_data
            
        except Exception as e:
            self.metrics['total_errors'] += 1
            print(f"Error processing data: {e}")
            return None
    
    def get_pipeline_metrics(self) -> Dict[str, Any]:
        """Obtener métricas del pipeline"""
        avg_processing_time = (
            sum(self.metrics['processing_times']) / len(self.metrics['processing_times'])
            if self.metrics['processing_times'] else 0
        )
        
        return {
            'total_processed': self.metrics['total_processed'],
            'total_errors': self.metrics['total_errors'],
            'error_rate': (
                self.metrics['total_errors'] / 
                (self.metrics['total_processed'] + self.metrics['total_errors'])
                if (self.metrics['total_processed'] + self.metrics['total_errors']) > 0 else 0
            ),
            'avg_processing_time': avg_processing_time,
            'stage_metrics': self.metrics['stage_metrics']
        }

# Procesadores de ejemplo para el pipeline
async def data_validation_processor(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validar datos de entrada"""
    await asyncio.sleep(0.01)  # Simular procesamiento
    
    # Validaciones básicas
    required_fields = ['user_id', 'event_type', 'timestamp']
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")
    
    # Validar timestamp
    if isinstance(data['timestamp'], str):
        try:
            datetime.fromisoformat(data['timestamp'])
        except ValueError:
            data['timestamp'] = datetime.now().isoformat()
    
    data['validated'] = True
    return data

async def data_enrichment_processor(data: Dict[str, Any]) -> Dict[str, Any]:
    """Enriquecer datos con información adicional"""
    await asyncio.sleep(0.02)  # Simular procesamiento
    
    # Agregar información de geolocalización simulada
    data['location'] = {
        'country': random.choice(['US', 'CA', 'UK', 'DE', 'FR']),
        'city': random.choice(['New York', 'Toronto', 'London', 'Berlin', 'Paris']),
        'timezone': random.choice(['UTC-5', 'UTC-4', 'UTC+0', 'UTC+1', 'UTC+2'])
    }
    
    # Agregar información de dispositivo simulada
    data['device'] = {
        'type': random.choice(['desktop', 'mobile', 'tablet']),
        'browser': random.choice(['Chrome', 'Firefox', 'Safari', 'Edge']),
        'os': random.choice(['Windows', 'macOS', 'Linux', 'iOS', 'Android'])
    }
    
    data['enriched'] = True
    return data

async def data_transformation_processor(data: Dict[str, Any]) -> Dict[str, Any]:
    """Transformar datos al formato requerido"""
    await asyncio.sleep(0.015)  # Simular procesamiento
    
    # Transformar timestamp a formato estándar
    if isinstance(data['timestamp'], str):
        try:
            dt = datetime.fromisoformat(data['timestamp'])
            data['timestamp_epoch'] = int(dt.timestamp())
            data['date'] = dt.strftime('%Y-%m-%d')
            data['hour'] = dt.hour
        except ValueError:
            data['timestamp_epoch'] = int(time.time())
            data['date'] = datetime.now().strftime('%Y-%m-%d')
            data['hour'] = datetime.now().hour
    
    # Normalizar event_type
    data['event_type_normalized'] = data['event_type'].lower().replace(' ', '_')
    
    # Agregar ID único
    data['pipeline_id'] = f"pipeline_{int(time.time() * 1000)}"
    
    data['transformed'] = True
    return data

async def data_aggregation_processor(data: Dict[str, Any]) -> Dict[str, Any]:
    """Agregar métricas calculadas"""
    await asyncio.sleep(0.01)  # Simular procesamiento
    
    # Calcular métricas basadas en el tipo de evento
    if data['event_type'] == 'purchase':
        data['metrics'] = {
            'is_conversion': True,
            'revenue': data.get('amount', 0),
            'category': 'monetary'
        }
    elif data['event_type'] == 'page_view':
        data['metrics'] = {
            'is_conversion': False,
            'engagement_score': min(data.get('duration', 0) / 60, 1.0),
            'category': 'engagement'
        }
    else:
        data['metrics'] = {
            'is_conversion': False,
            'engagement_score': 0.1,
            'category': 'interaction'
        }
    
    data['aggregated'] = True
    return data

async def run_pipeline_demo():
    """Ejecutar demo del pipeline de datos"""
    pipeline = DataPipeline()
    
    # Agregar etapas al pipeline
    pipeline.add_stage("validation", data_validation_processor)
    pipeline.add_stage("enrichment", data_enrichment_processor)
    pipeline.add_stage("transformation", data_transformation_processor)
    pipeline.add_stage("aggregation", data_aggregation_processor)
    
    print("Data Pipeline Demo Started")
    print("=" * 50)
    
    # Generar datos de prueba
    for i in range(100):
        test_data = {
            'user_id': f"user_{random.randint(1, 1000)}",
            'event_type': random.choice(['purchase', 'page_view', 'click', 'search']),
            'timestamp': datetime.now().isoformat(),
            'session_id': f"session_{random.randint(1000, 9999)}"
        }
        
        # Agregar datos específicos según el tipo de evento
        if test_data['event_type'] == 'purchase':
            test_data['amount'] = round(random.uniform(10.0, 500.0), 2)
            test_data['product_id'] = f"product_{random.randint(1, 500)}"
        elif test_data['event_type'] == 'page_view':
            test_data['duration'] = random.randint(5, 300)
            test_data['page_url'] = f"/page/{random.randint(1, 20)}"
        
        # Procesar datos
        result = await pipeline.process_data(test_data)
        
        if result:
            print(f"Processed event {i+1}: {result['event_type']} -> {result['metrics']['category']}")
        
        # Mostrar métricas cada 20 eventos
        if (i + 1) % 20 == 0:
            metrics = pipeline.get_pipeline_metrics()
            print(f"\n--- Pipeline Metrics (after {i+1} events) ---")
            print(f"Total Processed: {metrics['total_processed']}")
            print(f"Total Errors: {metrics['total_errors']}")
            print(f"Error Rate: {metrics['error_rate']:.2%}")
            print(f"Avg Processing Time: {metrics['avg_processing_time']:.4f}s")
            
            print("\nStage Metrics:")
            for stage_name, stage_metrics in metrics['stage_metrics'].items():
                print(f"  {stage_name}: {stage_metrics['processed']} processed, "
                      f"{stage_metrics['avg_processing_time']:.4f}s avg")
            print()
        
        await asyncio.sleep(0.1)  # Pausa entre eventos
    
    # Mostrar resultados finales
    final_metrics = pipeline.get_pipeline_metrics()
    print("=" * 50)
    print("FINAL PIPELINE RESULTS")
    print("=" * 50)
    print(f"Total Processed: {final_metrics['total_processed']}")
    print(f"Total Errors: {final_metrics['total_errors']}")
    print(f"Error Rate: {final_metrics['error_rate']:.2%}")
    print(f"Average Processing Time: {final_metrics['avg_processing_time']:.4f}s")
    
    print("\nStage Performance:")
    for stage_name, stage_metrics in final_metrics['stage_metrics'].items():
        print(f"  {stage_name}:")
        print(f"    Processed: {stage_metrics['processed']}")
        print(f"    Errors: {stage_metrics['errors']}")
        print(f"    Avg Time: {stage_metrics['avg_processing_time']:.4f}s")

if __name__ == "__main__":
    asyncio.run(run_pipeline_demo())
```

## Resumen de la Clase

En esta clase hemos cubierto Procesamiento de Datos en Tiempo Real:

### Conceptos Clave:
1. **Stream Processing**: Apache Kafka para procesamiento de streams
2. **Real-time Analytics**: Análisis en tiempo real con ventanas deslizantes
3. **Event Streaming**: Sistemas de eventos en tiempo real
4. **Data Pipelines**: Pipelines de procesamiento de datos
5. **Alert Systems**: Sistemas de alertas basados en métricas

### Habilidades Desarrolladas:
- Implementar stream processing con Kafka
- Crear sistemas de analytics en tiempo real
- Diseñar pipelines de datos escalables
- Implementar sistemas de eventos
- Crear sistemas de alertas automáticas

### Próximos Pasos:
En la siguiente clase exploraremos Infraestructura como Código.

---

**Navegación:**
- [← Clase 4: Machine Learning en Producción](clase_4_ml_produccion.md)
- [Clase 6: Infraestructura como Código →](clase_6_infraestructura_codigo.md)
