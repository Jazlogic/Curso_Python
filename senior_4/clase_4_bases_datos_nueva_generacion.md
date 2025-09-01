# Clase 4: Bases de Datos de Nueva Generación

## Descripción
Bases de datos de nueva generación diseñadas para ultra-alta escala, incluyendo bases distribuidas masivas, time-series databases, graph databases y vector databases para AI/ML de nivel empresarial.

## Contenido

### 1. Bases de Datos Distribuidas de Ultra-Alta Escala
- **CockroachDB**: Base de datos SQL distribuida globalmente
- **YugabyteDB**: Base de datos PostgreSQL distribuida
- **TiDB**: Base de datos MySQL distribuida
- **Sharding Avanzado**: Estrategias de particionamiento masivo

### 2. Time-Series Databases Masivas
- **InfluxDB Enterprise**: Base de datos de series temporales de ultra-alta escala
- **TimescaleDB**: PostgreSQL optimizado para time-series
- **Prometheus**: Métricas y monitoreo de ultra-alta escala
- **Compresión de Datos Temporales**: Optimización de almacenamiento

### 3. Graph Databases de Ultra-Alta Escala
- **Neo4j Enterprise**: Base de datos de grafos para billones de nodos
- **Amazon Neptune**: Base de datos de grafos en la nube
- **ArangoDB**: Base de datos multi-modelo con grafos
- **Graph Analytics**: Análisis de grafos masivos

### 4. Vector Databases para AI/ML
- **Pinecone**: Base de datos de vectores para embeddings
- **Weaviate**: Base de datos vectorial con búsqueda semántica
- **Qdrant**: Base de datos de vectores de ultra-alta velocidad
- **Similarity Search**: Búsqueda de similitud masiva

## Implementación en Python

### Sistema de Bases de Datos de Nueva Generación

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
import hashlib
import struct

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseType(Enum):
    DISTRIBUTED_SQL = "distributed_sql"
    TIME_SERIES = "time_series"
    GRAPH = "graph"
    VECTOR = "vector"
    HYBRID = "hybrid"

class ShardingStrategy(Enum):
    HASH_BASED = "hash_based"
    RANGE_BASED = "range_based"
    DIRECTORY_BASED = "directory_based"
    COMPOSITE = "composite"

@dataclass
class DatabaseNode:
    node_id: str
    host: str
    port: int
    database_type: DatabaseType
    capacity_gb: float
    current_usage_gb: float
    status: str
    region: str
    shard_id: Optional[str] = None

@dataclass
class ShardInfo:
    shard_id: str
    strategy: ShardingStrategy
    nodes: List[str]
    data_range: Optional[Dict] = None
    hash_range: Optional[Dict] = None

class UltraHighScaleDistributedDB:
    def __init__(self, database_type: DatabaseType):
        self.database_type = database_type
        self.nodes: Dict[str, DatabaseNode] = {}
        self.shards: Dict[str, ShardInfo] = {}
        self.data_distribution: Dict[str, Dict] = defaultdict(dict)
        self.replication_factor = 3
        self.consistency_level = "eventual"
        
        # Métricas de performance
        self.queries_executed = 0
        self.queries_per_second = 0
        self.average_latency_ms = 0.0
        self.total_data_gb = 0.0
        
        # Iniciar métricas en tiempo real
        asyncio.create_task(self.track_performance_metrics())
    
    async def track_performance_metrics(self):
        """Rastrea métricas de performance en tiempo real"""
        while True:
            try:
                # Calcular queries por segundo
                current_time = time.time()
                if hasattr(self, '_last_metrics_time'):
                    time_diff = current_time - self._last_metrics_time
                    if time_diff > 0:
                        self.queries_per_second = self.queries_executed / time_diff
                        self.queries_executed = 0
                
                self._last_metrics_time = current_time
                
                # Calcular latencia promedio
                if hasattr(self, '_latency_samples'):
                    if self._latency_samples:
                        self.average_latency_ms = np.mean(self._latency_samples)
                        self._latency_samples.clear()
                
                # Calcular total de datos
                self.total_data_gb = sum(node.current_usage_gb for node in self.nodes.values())
                
                await asyncio.sleep(1)  # Cada segundo
                
            except Exception as e:
                logger.error(f"Error tracking performance: {e}")
                await asyncio.sleep(5)
    
    def add_node(self, node: DatabaseNode):
        """Agrega un nuevo nodo a la base de datos distribuida"""
        self.nodes[node.node_id] = node
        
        # Asignar shard si es necesario
        if node.shard_id:
            if node.shard_id not in self.shards:
                self.shards[node.shard_id] = ShardInfo(
                    shard_id=node.shard_id,
                    strategy=ShardingStrategy.HASH_BASED,
                    nodes=[node.node_id]
                )
            else:
                self.shards[node.shard_id].nodes.append(node.node_id)
        
        logger.info(f"Node added: {node.node_id} at {node.host}:{node.port}")
    
    def create_shard(self, shard_id: str, strategy: ShardingStrategy, nodes: List[str]):
        """Crea un nuevo shard con estrategia específica"""
        shard_info = ShardInfo(
            shard_id=shard_id,
            strategy=strategy,
            nodes=nodes
        )
        
        # Configurar rangos según la estrategia
        if strategy == ShardingStrategy.HASH_BASED:
            shard_info.hash_range = {"start": 0, "end": 2**64 - 1}
        elif strategy == ShardingStrategy.RANGE_BASED:
            shard_info.data_range = {"start": "A", "end": "Z"}
        
        self.shards[shard_id] = shard_info
        logger.info(f"Shard created: {shard_id} with strategy {strategy.value}")
    
    def get_shard_for_key(self, key: str) -> Optional[str]:
        """Determina el shard apropiado para una clave específica"""
        if not self.shards:
            return None
        
        # Estrategia hash-based (simplificada)
        hash_value = int(hashlib.md5(key.encode()).hexdigest(), 16)
        
        for shard_id, shard_info in self.shards.items():
            if shard_info.strategy == ShardingStrategy.HASH_BASED:
                # Distribuir hash values entre shards
                shard_index = hash_value % len(self.shards)
                if list(self.shards.keys())[shard_index] == shard_id:
                    return shard_id
        
        return list(self.shards.keys())[0]  # Fallback
    
    async def execute_query(self, query: str, key: str = None) -> Dict[str, Any]:
        """Ejecuta una query en la base de datos distribuida"""
        try:
            start_time = time.time()
            
            # Determinar shard apropiado
            target_shard = self.get_shard_for_key(key) if key else None
            
            # Simular ejecución de query
            await asyncio.sleep(0.001)  # 1ms de latencia
            
            # Calcular latencia
            latency = (time.time() - start_time) * 1000
            
            # Registrar métricas
            self.queries_executed += 1
            if not hasattr(self, '_latency_samples'):
                self._latency_samples = []
            self._latency_samples.append(latency)
            
            # Simular resultado
            result = {
                "query": query,
                "shard": target_shard,
                "latency_ms": latency,
                "status": "success",
                "timestamp": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_distribution_info(self) -> Dict[str, Any]:
        """Obtiene información de distribución de datos"""
        return {
            "total_nodes": len(self.nodes),
            "total_shards": len(self.shards),
            "data_distribution": {
                shard_id: {
                    "node_count": len(shard_info.nodes),
                    "strategy": shard_info.strategy.value
                }
                for shard_id, shard_info in self.shards.items()
            },
            "replication_factor": self.replication_factor,
            "consistency_level": self.consistency_level
        }
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas de performance de la base de datos"""
        return {
            "queries_executed": self.queries_executed,
            "queries_per_second": self.queries_per_second,
            "average_latency_ms": self.average_latency_ms,
            "total_data_gb": self.total_data_gb,
            "total_nodes": len(self.nodes),
            "total_shards": len(self.shards)
        }

class TimeSeriesDatabase:
    def __init__(self):
        self.time_series_data: Dict[str, List[Dict]] = defaultdict(list)
        self.compression_enabled = True
        self.retention_policy_days = 365
        self.compression_ratio = 0.1  # 10:1 compression
        
        # Métricas de time-series
        self.data_points_stored = 0
        self.data_points_per_second = 0
        self.storage_efficiency = 0.0
        
    async def store_data_point(self, metric_name: str, value: float, timestamp: datetime = None, tags: Dict[str, str] = None):
        """Almacena un punto de datos en la base de datos de series temporales"""
        try:
            if timestamp is None:
                timestamp = datetime.now()
            
            data_point = {
                "metric": metric_name,
                "value": value,
                "timestamp": timestamp.isoformat(),
                "tags": tags or {},
                "compressed": False
            }
            
            self.time_series_data[metric_name].append(data_point)
            self.data_points_stored += 1
            
            # Aplicar compresión si está habilitada
            if self.compression_enabled and len(self.time_series_data[metric_name]) > 1000:
                await self.compress_metric_data(metric_name)
            
            # Aplicar política de retención
            await self.apply_retention_policy(metric_name)
            
        except Exception as e:
            logger.error(f"Error storing data point: {e}")
    
    async def compress_metric_data(self, metric_name: str):
        """Comprime datos de una métrica específica"""
        try:
            data_points = self.time_series_data[metric_name]
            if len(data_points) < 1000:
                return
            
            # Simular compresión (en implementación real se usaría compresión real)
            compressed_points = []
            
            # Comprimir por bloques de 10 puntos
            for i in range(0, len(data_points), 10):
                block = data_points[i:i+10]
                if len(block) == 10:
                    # Crear punto comprimido representando el bloque
                    compressed_point = {
                        "metric": metric_name,
                        "value": np.mean([p["value"] for p in block]),
                        "timestamp": block[0]["timestamp"],
                        "tags": block[0]["tags"],
                        "compressed": True,
                        "compression_ratio": self.compression_ratio,
                        "original_count": len(block)
                    }
                    compressed_points.append(compressed_point)
                else:
                    # Agregar puntos restantes sin comprimir
                    compressed_points.extend(block)
            
            # Reemplazar datos originales con datos comprimidos
            self.time_series_data[metric_name] = compressed_points
            
            logger.info(f"Compressed metric {metric_name}: {len(data_points)} -> {len(compressed_points)} points")
            
        except Exception as e:
            logger.error(f"Error compressing metric data: {e}")
    
    async def apply_retention_policy(self, metric_name: str):
        """Aplica política de retención a una métrica"""
        try:
            data_points = self.time_series_data[metric_name]
            cutoff_date = datetime.now() - timedelta(days=self.retention_policy_days)
            
            # Filtrar puntos antiguos
            filtered_points = [
                point for point in data_points
                if datetime.fromisoformat(point["timestamp"]) > cutoff_date
            ]
            
            removed_count = len(data_points) - len(filtered_points)
            if removed_count > 0:
                self.time_series_data[metric_name] = filtered_points
                logger.info(f"Applied retention policy to {metric_name}: removed {removed_count} old points")
                
        except Exception as e:
            logger.error(f"Error applying retention policy: {e}")
    
    async def query_time_series(self, metric_name: str, start_time: datetime, end_time: datetime, aggregation: str = "avg") -> Dict[str, Any]:
        """Consulta datos de series temporales con agregación"""
        try:
            data_points = self.time_series_data.get(metric_name, [])
            
            # Filtrar por rango de tiempo
            filtered_points = [
                point for point in data_points
                if start_time <= datetime.fromisoformat(point["timestamp"]) <= end_time
            ]
            
            if not filtered_points:
                return {"metric": metric_name, "data": [], "aggregation": aggregation}
            
            # Aplicar agregación
            values = [point["value"] for point in filtered_points]
            
            if aggregation == "avg":
                aggregated_value = np.mean(values)
            elif aggregation == "sum":
                aggregated_value = np.sum(values)
            elif aggregation == "min":
                aggregated_value = np.min(values)
            elif aggregation == "max":
                aggregated_value = np.max(values)
            else:
                aggregated_value = np.mean(values)
            
            return {
                "metric": metric_name,
                "data": filtered_points,
                "aggregation": aggregation,
                "aggregated_value": aggregated_value,
                "data_points_count": len(filtered_points),
                "time_range": {
                    "start": start_time.isoformat(),
                    "end": end_time.isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Error querying time series: {e}")
            return {"error": str(e)}
    
    def get_storage_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas de almacenamiento de time-series"""
        total_points = sum(len(points) for points in self.time_series_data.values())
        compressed_points = sum(
            len([p for p in points if p.get("compressed", False)])
            for points in self.time_series_data.values()
        )
        
        if total_points > 0:
            self.storage_efficiency = compressed_points / total_points
        
        return {
            "total_metrics": len(self.time_series_data),
            "total_data_points": total_points,
            "compressed_data_points": compressed_points,
            "storage_efficiency": self.storage_efficiency,
            "compression_ratio": self.compression_ratio,
            "retention_policy_days": self.retention_policy_days
        }

class GraphDatabase:
    def __init__(self):
        self.nodes: Dict[str, Dict] = {}
        self.edges: Dict[str, Dict] = {}
        self.node_labels: Dict[str, List[str]] = defaultdict(list)
        self.edge_types: Dict[str, List[str]] = defaultdict(list)
        self.graph_metrics: Dict[str, Any] = {}
        
    def add_node(self, node_id: str, labels: List[str], properties: Dict[str, Any]):
        """Agrega un nodo al grafo"""
        try:
            node = {
                "id": node_id,
                "labels": labels,
                "properties": properties,
                "created_at": datetime.now().isoformat(),
                "degree": 0
            }
            
            self.nodes[node_id] = node
            
            # Indexar por labels
            for label in labels:
                self.node_labels[label].append(node_id)
            
            logger.info(f"Node added: {node_id} with labels {labels}")
            
        except Exception as e:
            logger.error(f"Error adding node: {e}")
    
    def add_edge(self, edge_id: str, source_id: str, target_id: str, edge_type: str, properties: Dict[str, Any] = None):
        """Agrega una arista al grafo"""
        try:
            if source_id not in self.nodes or target_id not in self.nodes:
                raise ValueError("Source or target node not found")
            
            edge = {
                "id": edge_id,
                "source": source_id,
                "target": target_id,
                "type": edge_type,
                "properties": properties or {},
                "created_at": datetime.now().isoformat()
            }
            
            self.edges[edge_id] = edge
            
            # Indexar por tipo de arista
            self.edge_types[edge_type].append(edge_id)
            
            # Actualizar grado de los nodos
            self.nodes[source_id]["degree"] += 1
            self.nodes[target_id]["degree"] += 1
            
            logger.info(f"Edge added: {edge_id} from {source_id} to {target_id}")
            
        except Exception as e:
            logger.error(f"Error adding edge: {e}")
    
    def find_nodes_by_label(self, label: str) -> List[Dict]:
        """Encuentra nodos por label específico"""
        node_ids = self.node_labels.get(label, [])
        return [self.nodes[node_id] for node_id in node_ids if node_id in self.nodes]
    
    def find_neighbors(self, node_id: str, edge_type: str = None) -> List[Dict]:
        """Encuentra vecinos de un nodo"""
        neighbors = []
        
        for edge in self.edges.values():
            if edge["source"] == node_id:
                if edge_type is None or edge["type"] == edge_type:
                    neighbor = self.nodes.get(edge["target"])
                    if neighbor:
                        neighbors.append(neighbor)
            elif edge["target"] == node_id:
                if edge_type is None or edge["type"] == edge_type:
                    neighbor = self.nodes.get(edge["source"])
                    if neighbor:
                        neighbors.append(neighbor)
        
        return neighbors
    
    def calculate_shortest_path(self, source_id: str, target_id: str) -> List[str]:
        """Calcula el camino más corto entre dos nodos (BFS simplificado)"""
        if source_id not in self.nodes or target_id not in self.nodes:
            return []
        
        if source_id == target_id:
            return [source_id]
        
        # BFS para encontrar el camino más corto
        queue = [(source_id, [source_id])]
        visited = {source_id}
        
        while queue:
            current_id, path = queue.pop(0)
            
            for edge in self.edges.values():
                if edge["source"] == current_id:
                    neighbor_id = edge["target"]
                    if neighbor_id == target_id:
                        return path + [neighbor_id]
                    
                    if neighbor_id not in visited:
                        visited.add(neighbor_id)
                        queue.append((neighbor_id, path + [neighbor_id]))
                
                elif edge["target"] == current_id:
                    neighbor_id = edge["source"]
                    if neighbor_id == target_id:
                        return path + [neighbor_id]
                    
                    if neighbor_id not in visited:
                        visited.add(neighbor_id)
                        queue.append((neighbor_id, path + [neighbor_id]))
        
        return []  # No se encontró camino
    
    def get_graph_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas del grafo"""
        total_nodes = len(self.nodes)
        total_edges = len(self.edges)
        
        if total_nodes > 0:
            avg_degree = sum(node["degree"] for node in self.nodes.values()) / total_nodes
            density = (2 * total_edges) / (total_nodes * (total_nodes - 1)) if total_nodes > 1 else 0
        else:
            avg_degree = 0
            density = 0
        
        return {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "unique_labels": len(self.node_labels),
            "unique_edge_types": len(self.edge_types),
            "average_degree": avg_degree,
            "graph_density": density
        }

class VectorDatabase:
    def __init__(self, vector_dimension: int = 768):
        self.vector_dimension = vector_dimension
        self.vectors: Dict[str, np.ndarray] = {}
        self.metadata: Dict[str, Dict] = {}
        self.index: Dict[str, List[str]] = defaultdict(list)
        
        # Métricas de vectores
        self.total_vectors = 0
        self.index_size = 0
        
    def add_vector(self, vector_id: str, vector: np.ndarray, metadata: Dict[str, Any] = None):
        """Agrega un vector a la base de datos"""
        try:
            if vector.shape[0] != self.vector_dimension:
                raise ValueError(f"Vector dimension mismatch: expected {self.vector_dimension}, got {vector.shape[0]}")
            
            # Normalizar vector
            normalized_vector = vector / np.linalg.norm(vector)
            
            self.vectors[vector_id] = normalized_vector
            self.metadata[vector_id] = metadata or {}
            
            # Indexar por tipo de metadata
            if metadata:
                for key, value in metadata.items():
                    self.index[f"{key}:{value}"].append(vector_id)
            
            self.total_vectors += 1
            
            logger.info(f"Vector added: {vector_id} with dimension {vector.shape[0]}")
            
        except Exception as e:
            logger.error(f"Error adding vector: {e}")
    
    def similarity_search(self, query_vector: np.ndarray, top_k: int = 10, threshold: float = 0.5) -> List[Dict[str, Any]]:
        """Realiza búsqueda de similitud vectorial"""
        try:
            if query_vector.shape[0] != self.vector_dimension:
                raise ValueError(f"Query vector dimension mismatch: expected {self.vector_dimension}, got {query_vector.shape[0]}")
            
            # Normalizar vector de consulta
            normalized_query = query_vector / np.linalg.norm(query_vector)
            
            similarities = []
            
            # Calcular similitud con todos los vectores
            for vector_id, vector in self.vectors.items():
                # Similitud coseno
                similarity = np.dot(normalized_query, vector)
                
                if similarity >= threshold:
                    similarities.append({
                        "vector_id": vector_id,
                        "similarity": float(similarity),
                        "metadata": self.metadata.get(vector_id, {})
                    })
            
            # Ordenar por similitud y retornar top-k
            similarities.sort(key=lambda x: x["similarity"], reverse=True)
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def find_vectors_by_metadata(self, key: str, value: Any) -> List[str]:
        """Encuentra vectores por metadata específica"""
        index_key = f"{key}:{value}"
        return self.index.get(index_key, [])
    
    def get_vector_statistics(self) -> Dict[str, Any]:
        """Obtiene estadísticas de la base de datos de vectores"""
        if not self.vectors:
            return {"total_vectors": 0, "vector_dimension": self.vector_dimension}
        
        # Calcular estadísticas de similitud
        all_vectors = list(self.vectors.values())
        similarities = []
        
        # Calcular similitud promedio entre vectores (muestra)
        sample_size = min(100, len(all_vectors))
        sample_vectors = np.random.choice(all_vectors, sample_size, replace=False)
        
        for i in range(sample_size):
            for j in range(i + 1, sample_size):
                similarity = np.dot(sample_vectors[i], sample_vectors[j])
                similarities.append(similarity)
        
        return {
            "total_vectors": self.total_vectors,
            "vector_dimension": self.vector_dimension,
            "total_metadata_keys": len(self.index),
            "average_similarity": np.mean(similarities) if similarities else 0,
            "similarity_std": np.std(similarities) if similarities else 0
        }

# Ejercicio 1: Base de Datos Distribuida de Ultra-Alta Escala
async def ejercicio_base_datos_distribuida():
    """Implementa base de datos distribuida de ultra-alta escala"""
    distributed_db = UltraHighScaleDistributedDB(DatabaseType.DISTRIBUTED_SQL)
    
    # Agregar nodos
    nodes = [
        DatabaseNode("node_001", "192.168.1.10", 5432, DatabaseType.DISTRIBUTED_SQL, 1000, 200, "active", "us-east-1", "shard_001"),
        DatabaseNode("node_002", "192.168.1.11", 5432, DatabaseType.DISTRIBUTED_SQL, 1000, 300, "active", "us-east-1", "shard_001"),
        DatabaseNode("node_003", "192.168.1.12", 5432, DatabaseType.DISTRIBUTED_SQL, 1000, 250, "active", "us-west-1", "shard_002"),
    ]
    
    for node in nodes:
        distributed_db.add_node(node)
    
    # Crear shards
    distributed_db.create_shard("shard_001", ShardingStrategy.HASH_BASED, ["node_001", "node_002"])
    distributed_db.create_shard("shard_002", ShardingStrategy.HASH_BASED, ["node_003"])
    
    # Ejecutar queries
    queries = ["SELECT * FROM users", "SELECT * FROM orders", "SELECT COUNT(*) FROM products"]
    keys = ["user_001", "order_001", "product_001"]
    
    for query, key in zip(queries, keys):
        result = await distributed_db.execute_query(query, key)
        print(f"Query result: {result}")
    
    # Obtener información de distribución
    distribution_info = distributed_db.get_distribution_info()
    print(f"Distribution info: {distribution_info}")
    
    return distributed_db

# Ejercicio 2: Base de Datos de Series Temporales
async def ejercicio_base_datos_timeseries():
    """Implementa base de datos de series temporales masiva"""
    ts_db = TimeSeriesDatabase()
    
    # Generar datos de series temporales
    start_time = datetime.now() - timedelta(hours=24)
    
    for i in range(1000):
        timestamp = start_time + timedelta(minutes=i)
        value = 100 + 10 * np.sin(i / 100) + np.random.normal(0, 2)
        
        await ts_db.store_data_point("cpu_usage", value, timestamp, {"host": "server_001", "region": "us-east-1"})
        await ts_db.store_data_point("memory_usage", 80 + np.random.normal(0, 5), timestamp, {"host": "server_001", "region": "us-east-1"})
    
    # Consultar datos
    end_time = datetime.now()
    query_result = await ts_db.query_time_series("cpu_usage", start_time, end_time, "avg")
    print(f"Time series query result: {query_result}")
    
    # Obtener métricas de almacenamiento
    storage_metrics = ts_db.get_storage_metrics()
    print(f"Storage metrics: {storage_metrics}")
    
    return ts_db

# Ejercicio 3: Base de Datos de Grafos
def ejercicio_base_datos_grafos():
    """Implementa base de datos de grafos de ultra-alta escala"""
    graph_db = GraphDatabase()
    
    # Crear nodos de usuarios
    users = [
        ("user_001", ["User"], {"name": "John Doe", "age": 30, "city": "New York"}),
        ("user_002", ["User"], {"name": "Jane Smith", "age": 25, "city": "Los Angeles"}),
        ("user_003", ["User"], {"name": "Bob Johnson", "age": 35, "city": "Chicago"}),
    ]
    
    for user_id, labels, properties in users:
        graph_db.add_node(user_id, labels, properties)
    
    # Crear nodos de productos
    products = [
        ("product_001", ["Product"], {"name": "Laptop", "category": "Electronics", "price": 999}),
        ("product_002", ["Product"], {"name": "Book", "category": "Education", "price": 29}),
    ]
    
    for product_id, labels, properties in products:
        graph_db.add_node(product_id, labels, properties)
    
    # Crear aristas (relaciones)
    edges = [
        ("edge_001", "user_001", "user_002", "FRIEND", {"since": "2020-01-01"}),
        ("edge_002", "user_001", "product_001", "PURCHASED", {"date": "2023-01-15"}),
        ("edge_003", "user_002", "product_002", "PURCHASED", {"date": "2023-01-20"}),
    ]
    
    for edge_id, source, target, edge_type, properties in edges:
        graph_db.add_edge(edge_id, source, target, edge_type, properties)
    
    # Realizar consultas de grafo
    john_neighbors = graph_db.find_neighbors("user_001")
    print(f"John's neighbors: {john_neighbors}")
    
    shortest_path = graph_db.calculate_shortest_path("user_001", "product_002")
    print(f"Shortest path from user_001 to product_002: {shortest_path}")
    
    # Obtener métricas del grafo
    graph_metrics = graph_db.get_graph_metrics()
    print(f"Graph metrics: {graph_metrics}")
    
    return graph_db

# Ejercicio 4: Base de Datos de Vectores
def ejercicio_base_datos_vectores():
    """Implementa base de datos de vectores para AI/ML"""
    vector_db = VectorDatabase(vector_dimension=128)
    
    # Generar vectores de prueba (embeddings simulados)
    for i in range(100):
        vector_id = f"vector_{i:03d}"
        vector = np.random.randn(128)  # Vector aleatorio de 128 dimensiones
        
        # Metadata simulada
        metadata = {
            "category": f"category_{i % 5}",
            "source": f"source_{i % 3}",
            "timestamp": datetime.now().isoformat()
        }
        
        vector_db.add_vector(vector_id, vector, metadata)
    
    # Realizar búsqueda de similitud
    query_vector = np.random.randn(128)
    search_results = vector_db.similarity_search(query_vector, top_k=5, threshold=0.1)
    
    print(f"Similarity search results (top 5): {search_results}")
    
    # Buscar vectores por metadata
    category_vectors = vector_db.find_vectors_by_metadata("category", "category_0")
    print(f"Vectors in category_0: {len(category_vectors)}")
    
    # Obtener estadísticas
    vector_stats = vector_db.get_vector_statistics()
    print(f"Vector database statistics: {vector_stats}")
    
    return vector_db

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Base de Datos Distribuida ===")
    distributed_db = asyncio.run(ejercicio_base_datos_distribuida())
    
    print("\n=== Ejercicio 2: Base de Datos de Series Temporales ===")
    ts_db = asyncio.run(ejercicio_base_datos_timeseries())
    
    print("\n=== Ejercicio 3: Base de Datos de Grafos ===")
    graph_db = ejercicio_base_datos_grafos()
    
    print("\n=== Ejercicio 4: Base de Datos de Vectores ===")
    vector_db = ejercicio_base_datos_vectores()
    
    print("\n=== Sistema de Bases de Datos de Nueva Generación Completado ===")
```

## Ejercicios Prácticos

### Ejercicio 1: Base de Datos Distribuida de Ultra-Alta Escala
Implementa una base de datos distribuida con sharding avanzado y replicación automática.

### Ejercicio 2: Base de Datos de Series Temporales
Crea base de datos de series temporales con compresión automática y políticas de retención.

### Ejercicio 3: Base de Datos de Grafos
Implementa base de datos de grafos con algoritmos de búsqueda de caminos y análisis de grafos.

### Ejercicio 4: Base de Datos de Vectores
Crea base de datos de vectores para búsqueda de similitud y embeddings de AI/ML.

## Características del Sistema

### 1. Base de Datos Distribuida
- Sharding automático con múltiples estrategias
- Replicación automática
- Balanceo de carga inteligente
- Consistencia configurable

### 2. Base de Datos de Series Temporales
- Compresión automática de datos
- Políticas de retención configurables
- Consultas con agregación
- Optimización de almacenamiento

### 3. Base de Datos de Grafos
- Nodos y aristas con metadata
- Búsqueda de caminos más cortos
- Análisis de vecindarios
- Métricas de grafos

### 4. Base de Datos de Vectores
- Búsqueda de similitud vectorial
- Indexación por metadata
- Normalización automática
- Estadísticas de similitud

## Navegación
- [README.md](README.md) - Módulo 10: Senior 4
- [Clase 3: Sistemas de Eventos de Ultra-Alta Escala](clase_3_eventos_ultra_alta_escala.md)
- [Clase 5: Machine Learning de Ultra-Alta Escala](clase_5_ml_ultra_alta_escala.md)
- [Volver al Módulo 9](../senior_3/README.md)
- [Volver al Inicio](../../README.md)
