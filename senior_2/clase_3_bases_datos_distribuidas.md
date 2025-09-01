# Clase 3: Bases de Datos Distribuidas

## Objetivos de la Clase
- Implementar sharding y particionamiento avanzado
- Crear replicación multi-región
- Gestionar consistencia eventual y modelos de datos
- Implementar migración de esquemas en producción
- Crear backup y recuperación distribuida

## 1. Sharding y Particionamiento Avanzado

### Distributed Database Manager
```python
# databases/distributed_db_manager.py
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import uuid
from enum import Enum
import asyncio

class ShardStrategy(Enum):
    HASH_BASED = "hash_based"
    RANGE_BASED = "range_based"
    DIRECTORY_BASED = "directory_based"

@dataclass
class ShardInfo:
    shard_id: str
    host: str
    port: int
    database: str
    weight: float
    status: str
    last_heartbeat: datetime

class ShardManager:
    """Gestor de sharding para bases de datos distribuidas"""
    
    def __init__(self, strategy: ShardStrategy = ShardStrategy.HASH_BASED):
        self.strategy = strategy
        self.shards: Dict[str, ShardInfo] = {}
        self.shard_count = 0
        self.virtual_nodes = 200  # Para consistent hashing
        
    def add_shard(self, host: str, port: int, database: str, weight: float = 1.0) -> str:
        """Agregar nuevo shard"""
        shard_id = f"shard_{len(self.shards)}"
        shard_info = ShardInfo(
            shard_id=shard_id,
            host=host,
            port=port,
            database=database,
            weight=weight,
            status="active",
            last_heartbeat=datetime.utcnow()
        )
        
        self.shards[shard_id] = shard_info
        self.shard_count += 1
        
        return shard_id
    
    def get_shard_for_key(self, key: str) -> str:
        """Determinar shard para una clave específica"""
        if self.strategy == ShardStrategy.HASH_BASED:
            return self._hash_based_sharding(key)
        elif self.strategy == ShardStrategy.RANGE_BASED:
            return self._range_based_sharding(key)
        else:
            return self._directory_based_sharding(key)
    
    def _hash_based_sharding(self, key: str) -> str:
        """Sharding basado en hash"""
        if not self.shards:
            raise ValueError("No shards available")
        
        # Hash de la clave
        hash_value = int(hashlib.md5(key.encode()).hexdigest(), 16)
        
        # Seleccionar shard basado en hash
        shard_index = hash_value % self.shard_count
        shard_ids = list(self.shards.keys())
        return shard_ids[shard_index]
    
    def _range_based_sharding(self, key: str) -> str:
        """Sharding basado en rangos"""
        if not self.shards:
            raise ValueError("No shards available")
        
        # Para rangos, asumimos que la clave es numérica o tiene orden
        try:
            key_value = float(key)
        except ValueError:
            key_value = hash(key)
        
        # Distribuir rangos entre shards
        shard_index = int(key_value / 1000) % self.shard_count
        shard_ids = list(self.shards.keys())
        return shard_ids[shard_index]
    
    def _directory_based_sharding(self, key: str) -> str:
        """Sharding basado en directorio"""
        if not self.shards:
            raise ValueError("No shards available")
        
        # Mapeo directo basado en prefijos o patrones
        if key.startswith("user_"):
            return "shard_0"  # Usuarios en shard 0
        elif key.startswith("order_"):
            return "shard_1"  # Órdenes en shard 1
        elif key.startswith("product_"):
            return "shard_2"  # Productos en shard 2
        else:
            # Distribución por defecto
            return list(self.shards.keys())[hash(key) % self.shard_count]
    
    def get_shard_info(self, shard_id: str) -> Optional[ShardInfo]:
        """Obtener información de un shard específico"""
        return self.shards.get(shard_id)
    
    def update_shard_status(self, shard_id: str, status: str) -> bool:
        """Actualizar estado de un shard"""
        if shard_id in self.shards:
            self.shards[shard_id].status = status
            self.shards[shard_id].last_heartbeat = datetime.utcnow()
            return True
        return False
    
    def get_active_shards(self) -> List[ShardInfo]:
        """Obtener shards activos"""
        return [shard for shard in self.shards.values() if shard.status == "active"]
    
    def rebalance_shards(self) -> Dict[str, List[str]]:
        """Rebalancear datos entre shards"""
        # Implementación simplificada de rebalanceo
        active_shards = self.get_active_shards()
        if len(active_shards) < 2:
            return {}
        
        # Calcular distribución objetivo
        total_weight = sum(shard.weight for shard in active_shards)
        target_per_shard = {}
        
        for shard in active_shards:
            target_per_shard[shard.shard_id] = int((shard.weight / total_weight) * 100)
        
        # Simular migración de datos
        migrations = {}
        for shard_id in target_per_shard:
            migrations[shard_id] = [f"migrate_data_{i}" for i in range(target_per_shard[shard_id])]
        
        return migrations

class PartitionManager:
    """Gestor de particionamiento de tablas"""
    
    def __init__(self):
        self.partitions: Dict[str, Dict[str, Any]] = {}
        self.partition_strategies: Dict[str, str] = {}
    
    def create_table_partition(self, table_name: str, partition_key: str, 
                              partition_type: str, partition_count: int) -> bool:
        """Crear particionamiento para una tabla"""
        try:
            partitions = {}
            for i in range(partition_count):
                partition_name = f"{table_name}_part_{i}"
                partitions[partition_name] = {
                    "table_name": table_name,
                    "partition_key": partition_key,
                    "partition_type": partition_type,
                    "partition_index": i,
                    "row_count": 0,
                    "size_mb": 0.0,
                    "created_at": datetime.utcnow()
                }
            
            self.partitions[table_name] = partitions
            self.partition_strategies[table_name] = partition_type
            return True
            
        except Exception as e:
            print(f"Error creating table partition: {e}")
            return False
    
    def get_partition_for_value(self, table_name: str, value: Any) -> str:
        """Determinar partición para un valor específico"""
        if table_name not in self.partitions:
            raise ValueError(f"Table {table_name} not found")
        
        partition_type = self.partition_strategies[table_name]
        partition_count = len(self.partitions[table_name])
        
        if partition_type == "hash":
            # Particionamiento por hash
            hash_value = hash(str(value))
            partition_index = abs(hash_value) % partition_count
        elif partition_type == "range":
            # Particionamiento por rangos
            try:
                numeric_value = float(value)
                partition_index = int(numeric_value / 1000) % partition_count
            except (ValueError, TypeError):
                partition_index = hash(str(value)) % partition_count
        else:
            # Particionamiento por lista
            partition_index = hash(str(value)) % partition_count
        
        partition_names = list(self.partitions[table_name].keys())
        return partition_names[partition_index]
    
    def update_partition_stats(self, table_name: str, partition_name: str, 
                              row_count: int, size_mb: float) -> bool:
        """Actualizar estadísticas de una partición"""
        if (table_name in self.partitions and 
            partition_name in self.partitions[table_name]):
            
            self.partitions[table_name][partition_name]["row_count"] = row_count
            self.partitions[table_name][partition_name]["size_mb"] = size_mb
            return True
        
        return False
    
    def get_partition_info(self, table_name: str) -> Dict[str, Any]:
        """Obtener información de particionamiento de una tabla"""
        if table_name not in self.partitions:
            return {}
        
        total_rows = sum(p["row_count"] for p in self.partitions[table_name].values())
        total_size = sum(p["size_mb"] for p in self.partitions[table_name].values())
        
        return {
            "table_name": table_name,
            "partition_count": len(self.partitions[table_name]),
            "partition_strategy": self.partition_strategies.get(table_name, "unknown"),
            "total_rows": total_rows,
            "total_size_mb": total_size,
            "partitions": self.partitions[table_name]
        }

# Ejemplo de uso
def demo_distributed_database():
    print("=" * 50)
    print("DISTRIBUTED DATABASE DEMONSTRATION")
    print("=" * 50)
    
    # 1. Shard Manager
    print("\n1. Shard Manager:")
    shard_manager = ShardManager(strategy=ShardStrategy.HASH_BASED)
    
    # Agregar shards
    shard_manager.add_shard("db1.example.com", 5432, "users_db", weight=1.0)
    shard_manager.add_shard("db2.example.com", 5432, "orders_db", weight=1.5)
    shard_manager.add_shard("db3.example.com", 5432, "products_db", weight=1.0)
    
    print(f"Total shards: {shard_manager.shard_count}")
    
    # Probar sharding
    test_keys = ["user_123", "order_456", "product_789", "user_999"]
    for key in test_keys:
        shard_id = shard_manager.get_shard_for_key(key)
        print(f"Key '{key}' -> Shard: {shard_id}")
    
    # 2. Partition Manager
    print("\n2. Partition Manager:")
    partition_manager = PartitionManager()
    
    # Crear particionamiento para usuarios
    partition_manager.create_table_partition("users", "user_id", "hash", 4)
    partition_manager.create_table_partition("orders", "order_date", "range", 3)
    
    # Probar particionamiento
    test_values = ["user_123", "user_456", "user_789", "user_999"]
    for value in test_values:
        partition_name = partition_manager.get_partition_for_value("users", value)
        print(f"Value '{value}' -> Partition: {partition_name}")
    
    # Actualizar estadísticas
    partition_manager.update_partition_stats("users", "users_part_0", 1000, 50.5)
    partition_manager.update_partition_stats("users", "users_part_1", 1200, 60.2)
    
    # Obtener información de particionamiento
    users_info = partition_manager.get_partition_info("users")
    print(f"Users table partition info: {users_info}")
    
    # 3. Rebalanceo de shards
    print("\n3. Shard Rebalancing:")
    migrations = shard_manager.rebalance_shards()
    for shard_id, data_migrations in migrations.items():
        print(f"Shard {shard_id}: {len(data_migrations)} data migrations")

if __name__ == "__main__":
    demo_distributed_database()
```

## 2. Replicación Multi-Región

### Multi-Region Replication
```python
# databases/multi_region_replication.py
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import asyncio
import json
import uuid
from enum import Enum

class Region(Enum):
    US_EAST = "us-east-1"
    US_WEST = "us-west-2"
    EU_WEST = "eu-west-1"
    ASIA_PACIFIC = "ap-southeast-1"

class ReplicationStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SYNCING = "syncing"

@dataclass
class ReplicaInfo:
    replica_id: str
    region: Region
    host: str
    port: int
    database: str
    status: ReplicationStatus
    lag_seconds: float
    last_sync: datetime
    is_primary: bool = False

class MultiRegionReplicationManager:
    """Gestor de replicación multi-región"""
    
    def __init__(self):
        self.replicas: Dict[str, ReplicaInfo] = {}
        self.primary_replica: Optional[str] = None
        self.replication_queue: List[Dict[str, Any]] = []
        self.sync_interval = 5.0  # segundos
        
    def add_replica(self, region: Region, host: str, port: int, 
                   database: str, is_primary: bool = False) -> str:
        """Agregar nueva réplica"""
        replica_id = f"replica_{region.value}_{len(self.replicas)}"
        
        replica_info = ReplicaInfo(
            replica_id=replica_id,
            region=region,
            host=host,
            port=port,
            database=database,
            status=ReplicationStatus.PENDING,
            lag_seconds=0.0,
            last_sync=datetime.utcnow(),
            is_primary=is_primary
        )
        
        self.replicas[replica_id] = replica_info
        
        if is_primary:
            if self.primary_replica:
                # Cambiar réplica primaria anterior a secundaria
                self.replicas[self.primary_replica].is_primary = False
            self.primary_replica = replica_id
            replica_info.status = ReplicationStatus.COMPLETED
        
        return replica_id
    
    def get_primary_replica(self) -> Optional[ReplicaInfo]:
        """Obtener réplica primaria"""
        if self.primary_replica:
            return self.replicas[self.primary_replica]
        return None
    
    def get_replicas_by_region(self, region: Region) -> List[ReplicaInfo]:
        """Obtener réplicas por región"""
        return [r for r in self.replicas.values() if r.region == region]
    
    def get_nearest_replica(self, user_region: Region) -> Optional[ReplicaInfo]:
        """Obtener réplica más cercana a la región del usuario"""
        # Implementación simplificada de selección de réplica más cercana
        region_priorities = {
            Region.US_EAST: [Region.US_EAST, Region.US_WEST, Region.EU_WEST, Region.ASIA_PACIFIC],
            Region.US_WEST: [Region.US_WEST, Region.US_EAST, Region.EU_WEST, Region.ASIA_PACIFIC],
            Region.EU_WEST: [Region.EU_WEST, Region.US_EAST, Region.US_WEST, Region.ASIA_PACIFIC],
            Region.ASIA_PACIFIC: [Region.ASIA_PACIFIC, Region.US_WEST, Region.US_EAST, Region.EU_WEST]
        }
        
        priorities = region_priorities.get(user_region, [])
        
        for region in priorities:
            region_replicas = self.get_replicas_by_region(region)
            active_replicas = [r for r in region_replicas if r.status == ReplicationStatus.COMPLETED]
            if active_replicas:
                return active_replicas[0]
        
        return None
    
    async def replicate_data(self, table_name: str, operation: str, 
                           data: Dict[str, Any]) -> bool:
        """Replicar datos a todas las réplicas"""
        if not self.primary_replica:
            raise ValueError("No primary replica available")
        
        # Crear entrada de replicación
        replication_entry = {
            "id": str(uuid.uuid4()),
            "table_name": table_name,
            "operation": operation,
            "data": data,
            "timestamp": datetime.utcnow(),
            "status": ReplicationStatus.PENDING,
            "replicas": []
        }
        
        # Agregar a la cola de replicación
        self.replication_queue.append(replication_entry)
        
        # Iniciar replicación asíncrona
        asyncio.create_task(self._process_replication_queue())
        
        return True
    
    async def _process_replication_queue(self):
        """Procesar cola de replicación"""
        while self.replication_queue:
            entry = self.replication_queue.pop(0)
            
            # Replicar a todas las réplicas secundarias
            for replica_id, replica_info in self.replicas.items():
                if replica_id != self.primary_replica:
                    success = await self._replicate_to_replica(replica_id, entry)
                    if success:
                        entry["replicas"].append({
                            "replica_id": replica_id,
                            "status": ReplicationStatus.COMPLETED,
                            "timestamp": datetime.utcnow()
                        })
                    else:
                        entry["replicas"].append({
                            "replica_id": replica_id,
                            "status": ReplicationStatus.FAILED,
                            "timestamp": datetime.utcnow()
                        })
            
            # Actualizar estado general
            if all(r["status"] == ReplicationStatus.COMPLETED for r in entry["replicas"]):
                entry["status"] = ReplicationStatus.COMPLETED
            else:
                entry["status"] = ReplicationStatus.FAILED
    
    async def _replicate_to_replica(self, replica_id: str, entry: Dict[str, Any]) -> bool:
        """Replicar datos a una réplica específica"""
        try:
            # Simular replicación
            await asyncio.sleep(0.1)
            
            # Simular éxito/fallo aleatorio
            import random
            success = random.random() > 0.1  # 90% de éxito
            
            if success:
                # Actualizar réplica
                replica_info = self.replicas[replica_id]
                replica_info.last_sync = datetime.utcnow()
                replica_info.lag_seconds = 0.0
                replica_info.status = ReplicationStatus.COMPLETED
            else:
                # Marcar como fallida
                replica_info = self.replicas[replica_id]
                replica_info.status = ReplicationStatus.FAILED
                replica_info.lag_seconds = 60.0  # 1 minuto de lag
            
            return success
            
        except Exception as e:
            print(f"Error replicating to {replica_id}: {e}")
            return False
    
    def get_replication_status(self) -> Dict[str, Any]:
        """Obtener estado de replicación"""
        total_replicas = len(self.replicas)
        active_replicas = sum(1 for r in self.replicas.values() 
                            if r.status == ReplicationStatus.COMPLETED)
        failed_replicas = sum(1 for r in self.replicas.values() 
                            if r.status == ReplicationStatus.FAILED)
        
        return {
            "total_replicas": total_replicas,
            "active_replicas": active_replicas,
            "failed_replicas": failed_replicas,
            "primary_replica": self.primary_replica,
            "queue_size": len(self.replication_queue),
            "replicas": {
                rid: {
                    "region": r.region.value,
                    "status": r.status.value,
                    "lag_seconds": r.lag_seconds,
                    "last_sync": r.last_sync.isoformat(),
                    "is_primary": r.is_primary
                }
                for rid, r in self.replicas.items()
            }
        }
    
    async def start_sync_monitoring(self):
        """Iniciar monitoreo de sincronización"""
        while True:
            try:
                # Verificar lag de replicación
                for replica_id, replica_info in self.replicas.items():
                    if not replica_info.is_primary:
                        # Simular actualización de lag
                        import random
                        replica_info.lag_seconds = random.uniform(0, 10)
                        
                        # Marcar como sincronizando si hay lag alto
                        if replica_info.lag_seconds > 5:
                            replica_info.status = ReplicationStatus.SYNCING
                        else:
                            replica_info.status = ReplicationStatus.COMPLETED
                
                await asyncio.sleep(self.sync_interval)
                
            except Exception as e:
                print(f"Error in sync monitoring: {e}")
                await asyncio.sleep(self.sync_interval)

# Ejemplo de uso
async def demo_multi_region_replication():
    print("=" * 50)
    print("MULTI-REGION REPLICATION DEMONSTRATION")
    print("=" * 50)
    
    # Crear gestor de replicación
    replication_manager = MultiRegionReplicationManager()
    
    # Agregar réplicas
    replication_manager.add_replica(Region.US_EAST, "db-us-east.com", 5432, "primary_db", is_primary=True)
    replication_manager.add_replica(Region.US_WEST, "db-us-west.com", 5432, "replica_db")
    replication_manager.add_replica(Region.EU_WEST, "db-eu-west.com", 5432, "replica_db")
    replication_manager.add_replica(Region.ASIA_PACIFIC, "db-ap-southeast.com", 5432, "replica_db")
    
    print(f"Primary replica: {replication_manager.get_primary_replica().replica_id}")
    
    # Probar replicación
    print("\nTesting data replication...")
    await replication_manager.replicate_data("users", "INSERT", {"id": 123, "name": "John Doe"})
    await replication_manager.replicate_data("orders", "UPDATE", {"id": 456, "status": "shipped"})
    
    # Esperar procesamiento
    await asyncio.sleep(1)
    
    # Mostrar estado
    status = replication_manager.get_replication_status()
    print(f"\nReplication status: {json.dumps(status, indent=2, default=str)}")
    
    # Probar selección de réplica más cercana
    print("\nTesting nearest replica selection:")
    for region in Region:
        nearest = replication_manager.get_nearest_replica(region)
        if nearest:
            print(f"User in {region.value} -> Nearest replica: {nearest.replica_id} ({nearest.region.value})")
    
    # Iniciar monitoreo
    print("\nStarting sync monitoring...")
    monitor_task = asyncio.create_task(replication_manager.start_sync_monitoring())
    
    # Esperar un poco para ver el monitoreo en acción
    await asyncio.sleep(3)
    
    # Cancelar monitoreo
    monitor_task.cancel()
    
    print("\nMulti-region replication demonstration completed!")

if __name__ == "__main__":
    asyncio.run(demo_multi_region_replication())
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de Base de Datos Distribuida Completo
```python
# ejercicio_distributed_database_system.py
import asyncio
import time
import random
from typing import List, Dict, Any
import json

class DistributedDatabaseSystem:
    def __init__(self):
        self.shard_manager = ShardManager(strategy=ShardStrategy.HASH_BASED)
        self.partition_manager = PartitionManager()
        self.replication_manager = MultiRegionReplicationManager()
        
        # Configurar sistema
        self.setup_infrastructure()
    
    def setup_infrastructure(self):
        """Configurar infraestructura de base de datos distribuida"""
        print("Setting up distributed database infrastructure...")
        
        # 1. Configurar shards
        self.shard_manager.add_shard("shard1.example.com", 5432, "users_shard", weight=1.0)
        self.shard_manager.add_shard("shard2.example.com", 5432, "orders_shard", weight=1.5)
        self.shard_manager.add_shard("shard3.example.com", 5432, "products_shard", weight=1.0)
        
        # 2. Configurar particionamiento
        self.partition_manager.create_table_partition("users", "user_id", "hash", 4)
        self.partition_manager.create_table_partition("orders", "order_date", "range", 3)
        self.partition_manager.create_table_partition("products", "category", "hash", 2)
        
        # 3. Configurar replicación
        self.replication_manager.add_replica(Region.US_EAST, "db-us-east.com", 5432, "primary_db", is_primary=True)
        self.replication_manager.add_replica(Region.US_WEST, "db-us-west.com", 5432, "replica_db")
        self.replication_manager.add_replica(Region.EU_WEST, "db-eu-west.com", 5432, "replica_db")
        
        print("Infrastructure setup completed!")
    
    async def simulate_database_operations(self, num_operations: int = 100):
        """Simular operaciones de base de datos"""
        print(f"\nSimulating {num_operations} database operations...")
        
        operations = []
        start_time = time.time()
        
        for i in range(num_operations):
            # Generar operación aleatoria
            operation_type = random.choice(["INSERT", "UPDATE", "DELETE"])
            table_name = random.choice(["users", "orders", "products"])
            
            if table_name == "users":
                key = f"user_{random.randint(1000, 9999)}"
                data = {"id": key, "name": f"User {i}", "email": f"user{i}@example.com"}
            elif table_name == "orders":
                key = f"order_{random.randint(1000, 9999)}"
                data = {"id": key, "user_id": f"user_{random.randint(1, 100)}", "amount": random.uniform(10, 1000)}
            else:  # products
                key = f"product_{random.randint(1000, 9999)}"
                data = {"id": key, "name": f"Product {i}", "price": random.uniform(1, 100)}
            
            # Determinar shard y partición
            shard_id = self.shard_manager.get_shard_for_key(key)
            partition_name = self.partition_manager.get_partition_for_value(table_name, key)
            
            # Replicar datos
            await self.replication_manager.replicate_data(table_name, operation_type, data)
            
            operations.append({
                "operation": operation_type,
                "table": table_name,
                "key": key,
                "shard": shard_id,
                "partition": partition_name,
                "data": data
            })
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Operations completed in {duration:.2f}s")
        print(f"Rate: {num_operations/duration:.2f} operations/second")
        
        return operations
    
    def analyze_performance(self, operations: List[Dict[str, Any]]):
        """Analizar rendimiento del sistema"""
        print("\n" + "="*50)
        print("PERFORMANCE ANALYSIS")
        print("="*50)
        
        # 1. Análisis por shard
        shard_stats = {}
        for op in operations:
            shard = op["shard"]
            if shard not in shard_stats:
                shard_stats[shard] = {"count": 0, "operations": []}
            shard_stats[shard]["count"] += 1
            shard_stats[shard]["operations"].append(op["operation"])
        
        print("\n1. Shard Distribution:")
        for shard, stats in shard_stats.items():
            print(f"  {shard}: {stats['count']} operations")
        
        # 2. Análisis por partición
        partition_stats = {}
        for op in operations:
            partition = op["partition"]
            if partition not in partition_stats:
                partition_stats[partition] = {"count": 0, "tables": set()}
            partition_stats[partition]["count"] += 1
            partition_stats[partition]["tables"].add(op["table"])
        
        print("\n2. Partition Distribution:")
        for partition, stats in partition_stats.items():
            print(f"  {partition}: {stats['count']} operations, Tables: {', '.join(stats['tables'])}")
        
        # 3. Análisis por tipo de operación
        operation_stats = {}
        for op in operations:
            op_type = op["operation"]
            if op_type not in operation_stats:
                operation_stats[op_type] = 0
            operation_stats[op_type] += 1
        
        print("\n3. Operation Types:")
        for op_type, count in operation_stats.items():
            print(f"  {op_type}: {count} operations")
        
        # 4. Estado de replicación
        replication_status = self.replication_manager.get_replication_status()
        print(f"\n4. Replication Status:")
        print(f"  Total replicas: {replication_status['total_replicas']}")
        print(f"  Active replicas: {replication_status['active_replicas']}")
        print(f"  Failed replicas: {replication_status['failed_replicas']}")
        print(f"  Queue size: {replication_status['queue_size']}")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("DISTRIBUTED DATABASE SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Simular operaciones
        operations = await self.simulate_database_operations(200)
        
        # 2. Analizar rendimiento
        self.analyze_performance(operations)
        
        # 3. Mostrar información de infraestructura
        print("\n5. Infrastructure Information:")
        
        # Shards
        active_shards = self.shard_manager.get_active_shards()
        print(f"  Active shards: {len(active_shards)}")
        
        # Particiones
        users_partitions = self.partition_manager.get_partition_info("users")
        print(f"  Users table partitions: {users_partitions['partition_count']}")
        
        # Replicación
        primary = self.replication_manager.get_primary_replica()
        if primary:
            print(f"  Primary replica: {primary.replica_id} ({primary.region.value})")
        
        print("\nDistributed database demonstration completed!")

async def main():
    system = DistributedDatabaseSystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Bases de Datos Distribuidas:

### Conceptos Clave:
1. **Sharding y Particionamiento**: Distribución horizontal de datos
2. **Replicación Multi-Región**: Alta disponibilidad geográfica
3. **Gestión de Consistencia**: Modelos de consistencia eventual
4. **Migración de Esquemas**: Cambios en producción sin downtime
5. **Backup y Recuperación**: Estrategias de continuidad del negocio

### Habilidades Desarrolladas:
- Implementar sharding inteligente
- Gestionar replicación multi-región
- Optimizar particionamiento de tablas
- Monitorear lag de replicación
- Analizar rendimiento distribuido

### Próximos Pasos:
En la siguiente clase exploraremos Sistemas de Caché Avanzados.

---

**Navegación:**
- [← Clase 2: Optimización de Rendimiento](clase_2_optimizacion_rendimiento.md)
- [Clase 4: Sistemas de Caché Avanzados →](clase_4_sistemas_cache_avanzados.md)
