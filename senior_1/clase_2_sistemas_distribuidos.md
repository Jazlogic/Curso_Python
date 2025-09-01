# Clase 2: Sistemas Distribuidos y Escalabilidad

## Objetivos de la Clase
- Comprender el teorema CAP y sus implicaciones
- Implementar load balancing y distributed caching
- Diseñar sistemas con message queues
- Implementar database sharding
- Crear sistemas distribuidos resilientes

## 1. Teorema CAP y Consistencia Distribuida

### Implementación del Teorema CAP
```python
# distributed_systems/cap_theorem/cap_implementation.py
from enum import Enum
from typing import Dict, Any, List, Optional
import asyncio
import time

class CAPProperty(Enum):
    CONSISTENCY = "consistency"
    AVAILABILITY = "availability"
    PARTITION_TOLERANCE = "partition_tolerance"

class Node:
    def __init__(self, node_id: str, host: str, port: int):
        self.node_id = node_id
        self.host = host
        self.port = port
        self.data: Dict[str, Any] = {}
        self.version = 0
        self.is_available = True
        self.last_heartbeat = time.time()
    
    def update_data(self, key: str, value: Any, version: int):
        if version > self.version:
            self.data[key] = value
            self.version = version
            return True
        return False
    
    def get_data(self, key: str) -> Optional[Any]:
        return self.data.get(key)
    
    def heartbeat(self):
        self.last_heartbeat = time.time()

class DistributedSystem:
    def __init__(self, cap_property: CAPProperty):
        self.nodes: List[Node] = []
        self.cap_property = cap_property
        self.quorum_size = 2
    
    def add_node(self, node: Node):
        self.nodes.append(node)
    
    async def write_data(self, key: str, value: Any) -> bool:
        if self.cap_property == CAPProperty.CONSISTENCY:
            return await self._write_with_consistency(key, value)
        elif self.cap_property == CAPProperty.AVAILABILITY:
            return await self._write_with_availability(key, value)
        else:
            return await self._write_with_partition_tolerance(key, value)
    
    async def read_data(self, key: str) -> Optional[Any]:
        if self.cap_property == CAPProperty.CONSISTENCY:
            return await self._read_with_consistency(key)
        elif self.cap_property == CAPProperty.AVAILABILITY:
            return await self._read_with_availability(key)
        else:
            return await self._read_with_partition_tolerance(key)
    
    async def _write_with_consistency(self, key: str, value: Any) -> bool:
        available_nodes = [n for n in self.nodes if n.is_available]
        
        if len(available_nodes) < self.quorum_size:
            return False
        
        version = max(n.version for n in available_nodes) + 1
        success_count = 0
        
        for node in available_nodes:
            if node.update_data(key, value, version):
                success_count += 1
        
        return success_count >= self.quorum_size
    
    async def _write_with_availability(self, key: str, value: Any) -> bool:
        available_nodes = [n for n in self.nodes if n.is_available]
        
        if not available_nodes:
            return False
        
        version = max(n.version for n in available_nodes) + 1
        success = False
        
        for node in available_nodes:
            if node.update_data(key, value, version):
                success = True
                break
        
        return success
    
    async def _read_with_consistency(self, key: str) -> Optional[Any]:
        available_nodes = [n for n in self.nodes if n.is_available]
        
        if len(available_nodes) < self.quorum_size:
            return None
        
        responses = []
        for node in available_nodes:
            value = node.get_data(key)
            if value is not None:
                responses.append((value, node.version))
        
        if len(responses) >= self.quorum_size:
            values = [r[0] for r in responses]
            if all(v == values[0] for v in values):
                return values[0]
        
        return None
    
    async def _read_with_availability(self, key: str) -> Optional[Any]:
        available_nodes = [n for n in self.nodes if n.is_available]
        
        for node in available_nodes:
            value = node.get_data(key)
            if value is not None:
                return value
        
        return None
```

## 2. Load Balancing

### Load Balancer Implementation
```python
# distributed_systems/load_balancer/load_balancer.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any
import random
import time

class LoadBalancingStrategy(ABC):
    @abstractmethod
    def select_server(self, servers: List[str], request_data: Dict[str, Any] = None) -> str:
        pass

class RoundRobinStrategy(LoadBalancingStrategy):
    def __init__(self):
        self.current_index = 0
    
    def select_server(self, servers: List[str], request_data: Dict[str, Any] = None) -> str:
        if not servers:
            raise ValueError("No servers available")
        
        server = servers[self.current_index]
        self.current_index = (self.current_index + 1) % len(servers)
        return server

class RandomStrategy(LoadBalancingStrategy):
    def select_server(self, servers: List[str], request_data: Dict[str, Any] = None) -> str:
        if not servers:
            raise ValueError("No servers available")
        return random.choice(servers)

class LeastConnectionsStrategy(LoadBalancingStrategy):
    def __init__(self):
        self.connection_counts: Dict[str, int] = {}
    
    def select_server(self, servers: List[str], request_data: Dict[str, Any] = None) -> str:
        if not servers:
            raise ValueError("No servers available")
        
        min_connections = float('inf')
        selected_server = servers[0]
        
        for server in servers:
            connections = self.connection_counts.get(server, 0)
            if connections < min_connections:
                min_connections = connections
                selected_server = server
        
        return selected_server
    
    def increment_connections(self, server: str):
        self.connection_counts[server] = self.connection_counts.get(server, 0) + 1
    
    def decrement_connections(self, server: str):
        if server in self.connection_counts:
            self.connection_counts[server] = max(0, self.connection_counts[server] - 1)

class LoadBalancer:
    def __init__(self, strategy: LoadBalancingStrategy):
        self.strategy = strategy
        self.servers: List[str] = []
        self.health_checks: Dict[str, bool] = {}
    
    def add_server(self, server: str):
        if server not in self.servers:
            self.servers.append(server)
            self.health_checks[server] = True
    
    def remove_server(self, server: str):
        if server in self.servers:
            self.servers.remove(server)
            self.health_checks.pop(server, None)
    
    def get_healthy_servers(self) -> List[str]:
        return [server for server in self.servers if self.health_checks.get(server, False)]
    
    def select_server(self, request_data: Dict[str, Any] = None) -> str:
        healthy_servers = self.get_healthy_servers()
        if not healthy_servers:
            raise Exception("No healthy servers available")
        
        return self.strategy.select_server(healthy_servers, request_data)
```

## 3. Distributed Caching

### Redis Cluster Implementation
```python
# distributed_systems/distributed_cache/redis_cluster.py
import redis
import hashlib
from typing import Dict, Any, Optional, List
import json

class RedisCluster:
    def __init__(self, nodes: List[Dict[str, str]]):
        self.nodes = nodes
        self.connections: Dict[str, redis.Redis] = {}
        self._setup_connections()
    
    def _setup_connections(self):
        for node in self.nodes:
            conn = redis.Redis(
                host=node['host'],
                port=int(node['port']),
                db=0,
                decode_responses=True
            )
            self.connections[node['name']] = conn
    
    def _get_node_for_key(self, key: str) -> str:
        hash_value = hashlib.md5(key.encode()).hexdigest()
        node_index = int(hash_value, 16) % len(self.nodes)
        return self.nodes[node_index]['name']
    
    def set(self, key: str, value: Any, ttl: int = None) -> bool:
        try:
            node_name = self._get_node_for_key(key)
            conn = self.connections[node_name]
            
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            
            if ttl:
                return conn.setex(key, ttl, value)
            else:
                return conn.set(key, value)
        except Exception as e:
            print(f"Error setting key {key}: {e}")
            return False
    
    def get(self, key: str) -> Optional[Any]:
        try:
            node_name = self._get_node_for_key(key)
            conn = self.connections[node_name]
            
            value = conn.get(key)
            if value is None:
                return None
            
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except Exception as e:
            print(f"Error getting key {key}: {e}")
            return None
    
    def delete(self, key: str) -> bool:
        try:
            node_name = self._get_node_for_key(key)
            conn = self.connections[node_name]
            return bool(conn.delete(key))
        except Exception as e:
            print(f"Error deleting key {key}: {e}")
            return False
```

## 4. Message Queues

### RabbitMQ Implementation
```python
# distributed_systems/message_queues/rabbitmq_client.py
import pika
import json
from typing import Dict, Any, Callable

class RabbitMQClient:
    def __init__(self, host: str = 'localhost', port: int = 5672):
        self.host = host
        self.port = port
        self.connection = None
        self.channel = None
    
    def connect(self):
        try:
            self.connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=self.host, port=self.port)
            )
            self.channel = self.connection.channel()
            print(f"Connected to RabbitMQ at {self.host}:{self.port}")
        except Exception as e:
            print(f"Failed to connect to RabbitMQ: {e}")
            raise
    
    def disconnect(self):
        if self.connection:
            self.connection.close()
    
    def create_queue(self, queue_name: str, durable: bool = True):
        self.channel.queue_declare(queue=queue_name, durable=durable)
    
    def create_exchange(self, exchange_name: str, exchange_type: str = 'direct'):
        self.channel.exchange_declare(
            exchange=exchange_name,
            exchange_type=exchange_type,
            durable=True
        )
    
    def bind_queue(self, queue_name: str, exchange_name: str, routing_key: str):
        self.channel.queue_bind(
            queue=queue_name,
            exchange=exchange_name,
            routing_key=routing_key
        )
    
    def publish_message(self, exchange: str, routing_key: str, message: Dict[str, Any]):
        try:
            message_body = json.dumps(message)
            self.channel.basic_publish(
                exchange=exchange,
                routing_key=routing_key,
                body=message_body,
                properties=pika.BasicProperties(
                    delivery_mode=2,
                )
            )
            print(f"Message published to {exchange} with routing key {routing_key}")
        except Exception as e:
            print(f"Failed to publish message: {e}")
    
    def consume_messages(self, queue_name: str, callback: Callable):
        def message_handler(ch, method, properties, body):
            try:
                message_data = json.loads(body)
                callback(message_data)
                ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception as e:
                print(f"Error processing message: {e}")
                ch.basic_nack(delivery_tag=method.delivery_tag)
        
        self.channel.basic_consume(
            queue=queue_name,
            on_message_callback=message_handler
        )
        
        print(f"Started consuming messages from {queue_name}")
        self.channel.start_consuming()
```

## 5. Database Sharding

### Sharding Implementation
```python
# distributed_systems/database_sharding/sharding.py
import hashlib
from typing import Dict, Any, List, Optional
import sqlite3
import json

class ShardNode:
    def __init__(self, shard_id: str, db_path: str):
        self.shard_id = shard_id
        self.db_path = db_path
        self.connection = None
        self._init_database()
    
    def _init_database(self):
        self.connection = sqlite3.connect(self.db_path)
        cursor = self.connection.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                data TEXT
            )
        ''')
        
        self.connection.commit()
    
    def insert_user(self, user_id: str, name: str, email: str, data: Dict[str, Any]):
        cursor = self.connection.cursor()
        cursor.execute(
            'INSERT OR REPLACE INTO users (id, name, email, data) VALUES (?, ?, ?, ?)',
            (user_id, name, email, json.dumps(data))
        )
        self.connection.commit()
    
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        
        if row:
            return {
                'id': row[0],
                'name': row[1],
                'email': row[2],
                'data': json.loads(row[3])
            }
        return None
    
    def close(self):
        if self.connection:
            self.connection.close()

class ShardingManager:
    def __init__(self, shard_configs: List[Dict[str, str]]):
        self.shards: Dict[str, ShardNode] = {}
        self.shard_count = len(shard_configs)
        self._setup_shards(shard_configs)
    
    def _setup_shards(self, shard_configs: List[Dict[str, str]]):
        for config in shard_configs:
            shard = ShardNode(config['id'], config['db_path'])
            self.shards[config['id']] = shard
    
    def _get_shard_for_key(self, key: str) -> str:
        hash_value = hashlib.md5(key.encode()).hexdigest()
        shard_index = int(hash_value, 16) % self.shard_count
        return list(self.shards.keys())[shard_index]
    
    def insert_user(self, user_id: str, name: str, email: str, data: Dict[str, Any]):
        shard_id = self._get_shard_for_key(user_id)
        shard = self.shards[shard_id]
        shard.insert_user(user_id, name, email, data)
        print(f"User {user_id} inserted in shard {shard_id}")
    
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        shard_id = self._get_shard_for_key(user_id)
        shard = self.shards[shard_id]
        return shard.get_user(user_id)
    
    def close_all(self):
        for shard in self.shards.values():
            shard.close()
```

## 6. Ejercicios Prácticos

### Ejercicio 1: Sistema CAP
```python
# ejercicio_cap_system.py
import asyncio
import time
from typing import Dict, Any

class CAPSystemDemo:
    def __init__(self):
        self.nodes = []
        self.setup_nodes()
    
    def setup_nodes(self):
        for i in range(3):
            node = {
                'id': f'node-{i}',
                'host': f'localhost',
                'port': 8000 + i,
                'data': {},
                'version': 0,
                'available': True
            }
            self.nodes.append(node)
    
    async def simulate_cap_scenarios(self):
        print("=== Simulando Teorema CAP ===\n")
        
        print("1. Escenario CP (Consistency + Partition Tolerance):")
        await self.simulate_cp_scenario()
        
        print("\n2. Escenario AP (Availability + Partition Tolerance):")
        await self.simulate_ap_scenario()
        
        print("\n3. Escenario de Partición de Red:")
        await self.simulate_network_partition()
    
    async def simulate_cp_scenario(self):
        print("  - Garantizando consistencia fuerte")
        print("  - Escribiendo datos en quorum de nodos")
        
        key = "user:123"
        value = {"name": "John", "email": "john@example.com"}
        
        success_count = 0
        for i in range(2):
            self.nodes[i]['data'][key] = value
            self.nodes[i]['version'] += 1
            success_count += 1
        
        if success_count >= 2:
            print(f"  ✓ Escritura exitosa en {success_count} nodos")
        else:
            print("  ✗ Escritura falló - no hay quorum")
    
    async def simulate_ap_scenario(self):
        print("  - Priorizando disponibilidad")
        print("  - Aceptando inconsistencias temporales")
        
        key = "user:456"
        value = {"name": "Jane", "email": "jane@example.com"}
        
        for node in self.nodes:
            if node['available']:
                node['data'][key] = value
                node['version'] += 1
                print(f"  ✓ Escritura en nodo {node['id']}")
                break
    
    async def simulate_network_partition(self):
        print("  - Simulando partición de red")
        
        self.nodes[0]['available'] = False
        self.nodes[1]['available'] = False
        print("  - Nodos 0 y 1 no disponibles")
        
        available_nodes = [n for n in self.nodes if n['available']]
        print(f"  - Nodos disponibles: {len(available_nodes)}")
        
        if len(available_nodes) < 2:
            print("  - No hay quorum para consistencia")
            print("  - Sistema puede continuar con disponibilidad reducida")

async def main():
    demo = CAPSystemDemo()
    await demo.simulate_cap_scenarios()

if __name__ == "__main__":
    asyncio.run(main())
```

### Ejercicio 2: Load Balancer Simple
```python
# ejercicio_load_balancer.py
import asyncio
import random
import time
from typing import List, Dict, Any

class SimpleLoadBalancer:
    def __init__(self, strategy: str = "round_robin"):
        self.servers = []
        self.strategy = strategy
        self.current_index = 0
        self.connection_counts = {}
    
    def add_server(self, server: str):
        if server not in self.servers:
            self.servers.append(server)
            self.connection_counts[server] = 0
            print(f"Servidor {server} agregado al load balancer")
    
    def remove_server(self, server: str):
        if server in self.servers:
            self.servers.remove(server)
            self.connection_counts.pop(server, None)
            print(f"Servidor {server} removido del load balancer")
    
    def select_server(self) -> str:
        if not self.servers:
            raise Exception("No hay servidores disponibles")
        
        if self.strategy == "round_robin":
            server = self.servers[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.servers)
            return server
        
        elif self.strategy == "random":
            return random.choice(self.servers)
        
        elif self.strategy == "least_connections":
            min_connections = min(self.connection_counts.values())
            candidates = [s for s in self.servers if self.connection_counts[s] == min_connections]
            return random.choice(candidates)
        
        else:
            return self.servers[0]
    
    def increment_connections(self, server: str):
        if server in self.connection_counts:
            self.connection_counts[server] += 1
    
    def decrement_connections(self, server: str):
        if server in self.connection_counts:
            self.connection_counts[server] = max(0, self.connection_counts[server] - 1)
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            'total_servers': len(self.servers),
            'strategy': self.strategy,
            'connection_counts': self.connection_counts.copy(),
            'current_index': self.current_index
        }

async def main():
    lb = SimpleLoadBalancer(strategy="round_robin")
    
    servers = ["server-1", "server-2", "server-3"]
    for server in servers:
        lb.add_server(server)
    
    print("Simulando requests con Round Robin:")
    for i in range(10):
        selected_server = lb.select_server()
        lb.increment_connections(selected_server)
        
        print(f"Request {i+1} -> {selected_server}")
        
        await asyncio.sleep(0.1)
        lb.decrement_connections(selected_server)
    
    stats = lb.get_stats()
    print(f"\nEstadísticas: {stats}")
    
    print("\nCambiando a estrategia Random:")
    lb.strategy = "random"
    
    for i in range(5):
        selected_server = lb.select_server()
        print(f"Request {i+1} -> {selected_server}")

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Sistemas Distribuidos y Escalabilidad:

### Conceptos Clave:
1. **Teorema CAP**: Consistencia, Disponibilidad, Tolerancia a Particiones
2. **Load Balancing**: Distribución de carga entre servidores
3. **Distributed Caching**: Cache distribuido con Redis
4. **Message Queues**: Comunicación asíncrona con RabbitMQ
5. **Database Sharding**: Particionamiento de bases de datos

### Habilidades Desarrolladas:
- Implementar sistemas que respetan el teorema CAP
- Diseñar load balancers con diferentes estrategias
- Crear sistemas de cache distribuido
- Implementar message queues para comunicación asíncrona
- Diseñar estrategias de database sharding

### Próximos Pasos:
En la siguiente clase exploraremos APIs de Alto Rendimiento.

---

**Navegación:**
- [← Clase 1: Arquitecturas de Microservicios Avanzadas](clase_1_microservicios_avanzados.md)
- [Clase 3: APIs de Alto Rendimiento →](clase_3_apis_alto_rendimiento.md)
