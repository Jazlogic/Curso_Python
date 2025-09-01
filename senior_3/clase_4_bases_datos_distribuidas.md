# Clase 4: Bases de Datos Distribuidas

## Descripción de la Clase

En esta clase exploraremos estrategias avanzadas para bases de datos distribuidas, incluyendo sharding y particionamiento avanzado, replicación multi-región, consistencia eventual y migración de esquemas en producción.

## Objetivos de Aprendizaje

- Implementar estrategias avanzadas de sharding y particionamiento
- Diseñar sistemas de replicación multi-región
- Manejar consistencia eventual y modelos de datos
- Implementar migración de esquemas en producción

## Contenido Teórico

### 1. Sharding y Particionamiento Avanzado

#### Estrategias de Sharding
- **Hash-based Sharding**: Distribución uniforme por hash
- **Range-based Sharding**: Distribución por rangos de valores
- **Directory-based Sharding**: Tabla de direccionamiento
- **Composite Sharding**: Múltiples estrategias combinadas

#### Particionamiento
- **Horizontal Partitioning**: Dividir filas entre nodos
- **Vertical Partitioning**: Dividir columnas entre nodos
- **Hybrid Partitioning**: Combinación de ambos enfoques

### 2. Replicación Multi-Región

#### Tipos de Replicación
- **Synchronous Replication**: Replicación síncrona
- **Asynchronous Replication**: Replicación asíncrona
- **Semi-synchronous Replication**: Replicación semi-síncrona

#### Estrategias de Región
- **Active-Active**: Múltiples regiones activas
- **Active-Passive**: Una región activa, otras pasivas
- **Multi-Master**: Múltiples masters por región

### 3. Consistencia Eventual y Modelos de Datos

#### Modelos de Consistencia
- **Strong Consistency**: Consistencia fuerte
- **Eventual Consistency**: Consistencia eventual
- **Bounded Staleness**: Estancamiento acotado
- **Monotonic Reads**: Lecturas monótonas

#### Conflict Resolution
- **Last Write Wins**: Última escritura gana
- **Vector Clocks**: Relojes vectoriales
- **CRDTs**: Tipos de datos replicados sin conflictos

## Implementación Práctica

### Patrón 1: Sharding Manager Avanzado

```python
import hashlib
import json
from typing import Dict, List, Any, Optional
from enum import Enum

class ShardingStrategy(Enum):
    """Estrategias de sharding disponibles"""
    HASH_BASED = "hash_based"
    RANGE_BASED = "range_based"
    DIRECTORY_BASED = "directory_based"
    COMPOSITE = "composite"

class ShardManager:
    """Manager avanzado de sharding"""
    
    def __init__(self, strategy: ShardingStrategy = ShardingStrategy.HASH_BASED):
        self.strategy = strategy
        self.shards = {}
        self.shard_count = 0
        self.routing_table = {}
        self.setup_sharding()
        
    def setup_sharding(self):
        """Configura el sistema de sharding"""
        if self.strategy == ShardingStrategy.HASH_BASED:
            self.setup_hash_based_sharding()
        elif self.strategy == ShardingStrategy.RANGE_BASED:
            self.setup_range_based_sharding()
        elif self.strategy == ShardingStrategy.DIRECTORY_BASED:
            self.setup_directory_based_sharding()
            
    def setup_hash_based_sharding(self):
        """Configura sharding basado en hash"""
        self.shard_count = 4  # 4 shards
        for i in range(self.shard_count):
            shard_id = f"shard_{i}"
            self.shards[shard_id] = {
                'id': shard_id,
                'data': {},
                'stats': {'reads': 0, 'writes': 0}
            }
            
    def setup_range_based_sharding(self):
        """Configura sharding basado en rangos"""
        self.shard_count = 4
        ranges = [
            (0, 25), (25, 50), (50, 75), (75, 100)
        ]
        
        for i, (start, end) in enumerate(ranges):
            shard_id = f"shard_{i}"
            self.shards[shard_id] = {
                'id': shard_id,
                'range': (start, end),
                'data': {},
                'stats': {'reads': 0, 'writes': 0}
            }
            
    def setup_directory_based_sharding(self):
        """Configura sharding basado en directorio"""
        self.shard_count = 4
        self.routing_table = {}
        
        for i in range(self.shard_count):
            shard_id = f"shard_{i}"
            self.shards[shard_id] = {
                'id': shard_id,
                'data': {},
                'stats': {'reads': 0, 'writes': 0}
            }
            
    def get_shard_for_key(self, key: str) -> str:
        """Determina el shard para una clave"""
        if self.strategy == ShardingStrategy.HASH_BASED:
            return self.hash_based_routing(key)
        elif self.strategy == ShardingStrategy.RANGE_BASED:
            return self.range_based_routing(key)
        elif self.strategy == ShardingStrategy.DIRECTORY_BASED:
            return self.directory_based_routing(key)
        else:
            return self.hash_based_routing(key)
            
    def hash_based_routing(self, key: str) -> str:
        """Routing basado en hash"""
        hash_value = int(hashlib.md5(key.encode()).hexdigest(), 16)
        shard_index = hash_value % self.shard_count
        return f"shard_{shard_index}"
        
    def range_based_routing(self, key: str) -> str:
        """Routing basado en rangos"""
        try:
            numeric_key = int(key)
            for shard_id, shard in self.shards.items():
                start, end = shard['range']
                if start <= numeric_key < end:
                    return shard_id
        except ValueError:
            pass
        return "shard_0"  # Default
        
    def directory_based_routing(self, key: str) -> str:
        """Routing basado en directorio"""
        if key in self.routing_table:
            return self.routing_table[key]
        else:
            # Asignar a un shard y actualizar tabla
            shard_id = self.hash_based_routing(key)
            self.routing_table[key] = shard_id
            return shard_id
            
    def write_data(self, key: str, value: Any) -> bool:
        """Escribe datos en el shard apropiado"""
        shard_id = self.get_shard_for_key(key)
        if shard_id in self.shards:
            self.shards[shard_id]['data'][key] = value
            self.shards[shard_id]['stats']['writes'] += 1
            return True
        return False
        
    def read_data(self, key: str) -> Optional[Any]:
        """Lee datos del shard apropiado"""
        shard_id = self.get_shard_for_key(key)
        if shard_id in self.shards:
            self.shards[shard_id]['stats']['reads'] += 1
            return self.shards[shard_id]['data'].get(key)
        return None
        
    def get_shard_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de todos los shards"""
        stats = {}
        for shard_id, shard in self.shards.items():
            stats[shard_id] = {
                'data_count': len(shard['data']),
                'reads': shard['stats']['reads'],
                'writes': shard['stats']['writes']
            }
        return stats
        
    def rebalance_shards(self):
        """Reequilibra los shards"""
        if self.strategy == ShardingStrategy.HASH_BASED:
            self.rebalance_hash_shards()
            
    def rebalance_hash_shards(self):
        """Reequilibra shards basados en hash"""
        # Implementación simplificada de rebalanceo
        print("Rebalancing hash-based shards...")
```

### Patrón 2: Particionamiento Avanzado

```python
class PartitionManager:
    """Manager de particionamiento avanzado"""
    
    def __init__(self):
        self.partitions = {}
        self.partition_strategies = {}
        
    def create_horizontal_partition(self, table_name: str, partition_key: str, 
                                  partition_count: int):
        """Crea particionamiento horizontal"""
        partitions = {}
        for i in range(partition_count):
            partition_id = f"{table_name}_part_{i}"
            partitions[partition_id] = {
                'id': partition_id,
                'table_name': table_name,
                'partition_key': partition_key,
                'partition_index': i,
                'data': {},
                'type': 'horizontal'
            }
        self.partitions[table_name] = partitions
        
    def create_vertical_partition(self, table_name: str, column_groups: List[List[str]]):
        """Crea particionamiento vertical"""
        partitions = {}
        for i, columns in enumerate(column_groups):
            partition_id = f"{table_name}_vert_part_{i}"
            partitions[partition_id] = {
                'id': partition_id,
                'table_name': table_name,
                'columns': columns,
                'partition_index': i,
                'data': {},
                'type': 'vertical'
            }
        self.partitions[table_name] = partitions
        
    def insert_horizontal_partition(self, table_name: str, partition_key: str, 
                                  data: Dict[str, Any]) -> bool:
        """Inserta datos en partición horizontal"""
        if table_name not in self.partitions:
            return False
            
        # Determinar partición basada en la clave
        partition_index = hash(partition_key) % len(self.partitions[table_name])
        partition_id = f"{table_name}_part_{partition_index}"
        
        if partition_id in self.partitions[table_name]:
            self.partitions[table_name][partition_id]['data'][partition_key] = data
            return True
        return False
        
    def insert_vertical_partition(self, table_name: str, row_id: str, 
                                data: Dict[str, Any]) -> bool:
        """Inserta datos en particiones verticales"""
        if table_name not in self.partitions:
            return False
            
        for partition_id, partition in self.partitions[table_name].items():
            if partition['type'] == 'vertical':
                # Filtrar columnas para esta partición
                partition_data = {
                    col: data.get(col) 
                    for col in partition['columns'] 
                    if col in data
                }
                partition['data'][row_id] = partition_data
                
        return True
        
    def query_horizontal_partition(self, table_name: str, partition_key: str) -> Optional[Any]:
        """Consulta datos de partición horizontal"""
        if table_name not in self.partitions:
            return None
            
        partition_index = hash(partition_key) % len(self.partitions[table_name])
        partition_id = f"{table_name}_part_{partition_index}"
        
        if partition_id in self.partitions[table_name]:
            return self.partitions[table_name][partition_id]['data'].get(partition_key)
        return None
        
    def query_vertical_partition(self, table_name: str, row_id: str, 
                               columns: List[str]) -> Optional[Dict[str, Any]]:
        """Consulta datos de particiones verticales"""
        if table_name not in self.partitions:
            return None
            
        result = {}
        for partition_id, partition in self.partitions[table_name].items():
            if partition['type'] == 'vertical':
                if row_id in partition['data']:
                    partition_data = partition['data'][row_id]
                    for col in columns:
                        if col in partition_data:
                            result[col] = partition_data[col]
                            
        return result if result else None
        
    def get_partition_stats(self, table_name: str) -> Dict[str, Any]:
        """Obtiene estadísticas de particiones"""
        if table_name not in self.partitions:
            return {}
            
        stats = {}
        for partition_id, partition in self.partitions[table_name].items():
            stats[partition_id] = {
                'type': partition['type'],
                'data_count': len(partition['data']),
                'columns': partition.get('columns', [])
            }
        return stats
```

### Patrón 3: Replicación Multi-Región

```python
class MultiRegionReplicationManager:
    """Manager de replicación multi-región"""
    
    def __init__(self):
        self.regions = {}
        self.replication_config = {}
        self.sync_mode = 'async'  # async, sync, semi-sync
        
    def add_region(self, region_id: str, region_config: Dict[str, Any]):
        """Añade una nueva región"""
        self.regions[region_id] = {
            'id': region_id,
            'config': region_config,
            'status': 'active',
            'data': {},
            'replication_lag': 0,
            'last_sync': None
        }
        
    def set_replication_mode(self, mode: str):
        """Establece el modo de replicación"""
        if mode in ['async', 'sync', 'semi-sync']:
            self.sync_mode = mode
            
    def write_data(self, region_id: str, key: str, value: Any, 
                  replicate: bool = True) -> bool:
        """Escribe datos en una región específica"""
        if region_id not in self.regions:
            return False
            
        # Escribir en la región principal
        self.regions[region_id]['data'][key] = value
        self.regions[region_id]['last_sync'] = time.time()
        
        # Replicar a otras regiones si es necesario
        if replicate:
            self.replicate_data(key, value, source_region=region_id)
            
        return True
        
    def replicate_data(self, key: str, value: Any, source_region: str):
        """Replica datos a otras regiones"""
        for region_id, region in self.regions.items():
            if region_id == source_region:
                continue
                
            if self.sync_mode == 'sync':
                # Replicación síncrona
                self.regions[region_id]['data'][key] = value
                self.regions[region_id]['last_sync'] = time.time()
                self.regions[region_id]['replication_lag'] = 0
                
            elif self.sync_mode == 'async':
                # Replicación asíncrona (simulada)
                asyncio.create_task(self.async_replicate(region_id, key, value))
                
            elif self.sync_mode == 'semi-sync':
                # Replicación semi-síncrona
                if self.check_region_health(region_id):
                    self.regions[region_id]['data'][key] = value
                    self.regions[region_id]['last_sync'] = time.time()
                    self.regions[region_id]['replication_lag'] = 0
                    
    async def async_replicate(self, region_id: str, key: str, value: Any):
        """Replicación asíncrona"""
        # Simular delay de red
        await asyncio.sleep(0.1)
        self.regions[region_id]['data'][key] = value
        self.regions[region_id]['last_sync'] = time.time()
        self.regions[region_id]['replication_lag'] = time.time() - self.regions[region_id]['last_sync']
        
    def check_region_health(self, region_id: str) -> bool:
        """Verifica la salud de una región"""
        if region_id not in self.regions:
            return False
            
        region = self.regions[region_id]
        if region['status'] != 'active':
            return False
            
        # Verificar si la región está respondiendo
        return True
        
    def read_data(self, region_id: str, key: str, 
                 consistency_level: str = 'eventual') -> Optional[Any]:
        """Lee datos con nivel de consistencia específico"""
        if region_id not in self.regions:
            return None
            
        if consistency_level == 'strong':
            # Leer de la región principal
            return self.regions[region_id]['data'].get(key)
            
        elif consistency_level == 'eventual':
            # Leer de cualquier región disponible
            for rid, region in self.regions.items():
                if region['status'] == 'active' and key in region['data']:
                    return region['data'][key]
                    
        elif consistency_level == 'bounded':
            # Leer con estancamiento acotado
            for rid, region in self.regions.items():
                if region['status'] == 'active':
                    if key in region['data']:
                        lag = region.get('replication_lag', 0)
                        if lag < 1.0:  # Menos de 1 segundo de lag
                            return region['data'][key]
                            
        return None
        
    def get_replication_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de replicación"""
        stats = {}
        for region_id, region in self.regions.items():
            stats[region_id] = {
                'status': region['status'],
                'data_count': len(region['data']),
                'replication_lag': region.get('replication_lag', 0),
                'last_sync': region.get('last_sync'),
                'sync_mode': self.sync_mode
            }
        return stats
```

### Patrón 4: Sistema Integrado de Base de Datos Distribuida

```python
class DistributedDatabaseSystem:
    """Sistema completo de base de datos distribuida"""
    
    def __init__(self):
        self.shard_manager = ShardManager(ShardingStrategy.HASH_BASED)
        self.partition_manager = PartitionManager()
        self.replication_manager = MultiRegionReplicationManager()
        self.setup_system()
        
    def setup_system(self):
        """Configura el sistema completo"""
        # Configurar sharding
        self.shard_manager.setup_hash_based_sharding()
        
        # Configurar particionamiento
        self.partition_manager.create_horizontal_partition(
            'users', 'user_id', 4
        )
        
        # Configurar replicación
        self.replication_manager.add_region('us-east', {'location': 'US East'})
        self.replication_manager.add_region('us-west', {'location': 'US West'})
        self.replication_manager.add_region('eu-west', {'location': 'Europe West'})
        
    def write_user_data(self, user_id: str, user_data: Dict[str, Any]) -> bool:
        """Escribe datos de usuario en el sistema distribuido"""
        # Escribir en sharding
        shard_success = self.shard_manager.write_data(user_id, user_data)
        
        # Escribir en particionamiento
        partition_success = self.partition_manager.insert_horizontal_partition(
            'users', user_id, user_data
        )
        
        # Escribir en replicación
        replication_success = self.replication_manager.write_data(
            'us-east', user_id, user_data
        )
        
        return all([shard_success, partition_success, replication_success])
        
    def read_user_data(self, user_id: str, consistency_level: str = 'eventual') -> Optional[Any]:
        """Lee datos de usuario con nivel de consistencia específico"""
        # Intentar leer de sharding primero
        shard_data = self.shard_manager.read_data(user_id)
        
        # Intentar leer de particionamiento
        partition_data = self.partition_manager.query_horizontal_partition(
            'users', user_id
        )
        
        # Intentar leer de replicación
        replication_data = self.replication_manager.read_data(
            'us-east', user_id, consistency_level
        )
        
        # Retornar el primer dato disponible
        return shard_data or partition_data or replication_data
        
    def get_system_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del sistema completo"""
        return {
            'sharding': self.shard_manager.get_shard_stats(),
            'partitioning': self.partition_manager.get_partition_stats('users'),
            'replication': self.replication_manager.get_replication_stats()
        }
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Sharding Avanzado

```python
# ejercicio_sharding_avanzado.py
"""
Ejercicio: Implementar un sistema de sharding avanzado con:
- Múltiples estrategias de sharding
- Rebalanceo automático
- Monitoreo de rendimiento
- Failover automático
"""

class AdvancedShardingSystem:
    """Sistema de sharding avanzado completo"""
    
    def __init__(self):
        self.shard_managers = {}
        self.monitoring = {}
        self.setup_sharding_strategies()
        
    def setup_sharding_strategies(self):
        """Configura múltiples estrategias de sharding"""
        # Hash-based sharding
        self.shard_managers['hash'] = ShardManager(ShardingStrategy.HASH_BASED)
        
        # Range-based sharding
        self.shard_managers['range'] = ShardManager(ShardingStrategy.RANGE_BASED)
        
        # Directory-based sharding
        self.shard_managers['directory'] = ShardManager(ShardingStrategy.DIRECTORY_BASED)
        
    def write_with_strategy(self, strategy: str, key: str, value: Any) -> bool:
        """Escribe usando una estrategia específica"""
        if strategy in self.shard_managers:
            return self.shard_managers[strategy].write_data(key, value)
        return False
        
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas de rendimiento"""
        metrics = {}
        for strategy, manager in self.shard_managers.items():
            metrics[strategy] = manager.get_shard_stats()
        return metrics
```

### Ejercicio 2: Sistema de Replicación Robusto

```python
# ejercicio_replicacion_robusta.py
"""
Ejercicio: Implementar un sistema de replicación robusto con:
- Múltiples modos de replicación
- Detección de fallos
- Recuperación automática
- Monitoreo de latencia
"""

class RobustReplicationSystem:
    """Sistema de replicación robusto"""
    
    def __init__(self):
        self.replication_manager = MultiRegionReplicationManager()
        self.failure_detector = FailureDetector()
        self.recovery_manager = RecoveryManager()
        
    def setup_robust_replication(self):
        """Configura replicación robusta"""
        # Configurar múltiples regiones
        regions = ['us-east', 'us-west', 'eu-west', 'asia-east']
        for region in regions:
            self.replication_manager.add_region(region, {'location': region})
            
        # Configurar detección de fallos
        self.failure_detector.start_monitoring(self.replication_manager.regions)
        
    def handle_region_failure(self, failed_region: str):
        """Maneja fallo de una región"""
        print(f"Region {failed_region} failed, initiating recovery...")
        self.recovery_manager.recover_region(failed_region)

class FailureDetector:
    """Detector de fallos de regiones"""
    
    def __init__(self):
        self.monitoring_active = False
        
    def start_monitoring(self, regions: Dict[str, Any]):
        """Inicia monitoreo de regiones"""
        self.monitoring_active = True
        print("Started monitoring regions for failures")
        
    def check_region_health(self, region_id: str) -> bool:
        """Verifica salud de una región"""
        # Simular verificación de salud
        return True

class RecoveryManager:
    """Manager de recuperación de regiones"""
    
    def __init__(self):
        self.recovery_strategies = {}
        
    def recover_region(self, region_id: str):
        """Recupera una región fallida"""
        print(f"Recovering region {region_id}...")
        # Implementar estrategias de recuperación
```

## Resumen de la Clase

En esta clase hemos explorado:

1. **Sharding Avanzado**: Múltiples estrategias de distribución de datos
2. **Particionamiento**: Horizontal, vertical y híbrido
3. **Replicación Multi-Región**: Síncrona, asíncrona y semi-síncrona
4. **Consistencia**: Diferentes niveles de consistencia para diferentes casos de uso

## Navegación

- **Anterior**: [Clase 3: APIs de Alto Rendimiento](clase_3_apis_alto_rendimiento.md)
- **Siguiente**: [Clase 5: Machine Learning en Producción](clase_5_ml_produccion.md)
- **Inicio**: [README Principal](../../README.md)

## Próximos Pasos

En la siguiente clase exploraremos Machine Learning en Producción, incluyendo MLOps avanzado, model serving, feature stores y monitoreo de modelos en producción.
