# Clase 3: Bases de Datos Avanzadas

## Objetivos de la Clase
- Dominar bases de datos NoSQL
- Implementar sharding y replicación
- Usar bases de datos de grafos
- Optimizar consultas complejas
- Implementar caching avanzado

## 1. Bases de Datos NoSQL

### MongoDB Avanzado
```python
# mongodb_advanced/main.py
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

class MongoDBManager:
    def __init__(self, connection_string):
        self.client = MongoClient(connection_string)
        self.db = self.client.ecommerce
        self.setup_indexes()
    
    def setup_indexes(self):
        # Índices compuestos
        self.db.products.create_index([
            ("category", ASCENDING),
            ("price", DESCENDING)
        ])
        
        # Índice de texto para búsqueda
        self.db.products.create_index([
            ("name", "text"),
            ("description", "text")
        ])
        
        # Índice único
        self.db.users.create_index("email", unique=True)
    
    def aggregate_products(self, pipeline):
        return list(self.db.products.aggregate(pipeline))
    
    def find_with_pagination(self, collection, filter_dict, page=1, limit=10):
        skip = (page - 1) * limit
        return list(self.db[collection].find(filter_dict).skip(skip).limit(limit))

# Uso avanzado
mongo_manager = MongoDBManager("mongodb://localhost:27017")

# Pipeline de agregación complejo
pipeline = [
    {"$match": {"category": "electronics"}},
    {"$group": {
        "_id": "$brand",
        "avg_price": {"$avg": "$price"},
        "total_products": {"$sum": 1}
    }},
    {"$sort": {"avg_price": -1}}
]

results = mongo_manager.aggregate_products(pipeline)
```

### Redis Avanzado
```python
# redis_advanced/main.py
import redis
import json
import pickle
from typing import Any, Dict, List

class RedisManager:
    def __init__(self, host='localhost', port=6379, db=0):
        self.redis = redis.Redis(host=host, port=port, db=db, decode_responses=True)
        self.redis_binary = redis.Redis(host=host, port=port, db=db)
    
    def cache_with_ttl(self, key: str, data: Any, ttl: int = 3600):
        """Cache con tiempo de vida"""
        if isinstance(data, (dict, list)):
            self.redis.setex(key, ttl, json.dumps(data))
        else:
            self.redis.setex(key, ttl, str(data))
    
    def get_cached_data(self, key: str) -> Any:
        """Obtener datos cacheados"""
        data = self.redis.get(key)
        if data:
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                return data
        return None
    
    def cache_complex_object(self, key: str, obj: Any, ttl: int = 3600):
        """Cache de objetos complejos con pickle"""
        serialized = pickle.dumps(obj)
        self.redis_binary.setex(key, ttl, serialized)
    
    def get_complex_object(self, key: str) -> Any:
        """Obtener objeto complejo del cache"""
        data = self.redis_binary.get(key)
        if data:
            return pickle.loads(data)
        return None
    
    def use_pipeline(self, operations: List[Dict]):
        """Usar pipeline para operaciones múltiples"""
        pipe = self.redis.pipeline()
        for op in operations:
            if op['type'] == 'set':
                pipe.set(op['key'], op['value'], ex=op.get('ttl'))
            elif op['type'] == 'get':
                pipe.get(op['key'])
            elif op['type'] == 'delete':
                pipe.delete(op['key'])
        return pipe.execute()

# Uso
redis_manager = RedisManager()

# Cache con TTL
redis_manager.cache_with_ttl("products:electronics", [
    {"id": 1, "name": "Laptop", "price": 999.99},
    {"id": 2, "name": "Mouse", "price": 29.99}
], ttl=1800)

# Pipeline
operations = [
    {"type": "set", "key": "user:1", "value": "John Doe", "ttl": 3600},
    {"type": "set", "key": "user:2", "value": "Jane Smith", "ttl": 3600},
    {"type": "get", "key": "user:1"}
]

results = redis_manager.use_pipeline(operations)
```

## 2. Bases de Datos de Grafos

### Neo4j con Python
```python
# neo4j_advanced/main.py
from neo4j import GraphDatabase
from typing import List, Dict

class Neo4jManager:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        self.driver.close()
    
    def create_user_product_relationship(self, user_id: str, product_id: str, rating: int):
        with self.driver.session() as session:
            session.run("""
                MATCH (u:User {id: $user_id})
                MATCH (p:Product {id: $product_id})
                MERGE (u)-[r:RATED {rating: $rating}]->(p)
                RETURN r
            """, user_id=user_id, product_id=product_id, rating=rating)
    
    def get_recommendations(self, user_id: str, limit: int = 10) -> List[Dict]:
        with self.driver.session() as session:
            result = session.run("""
                MATCH (u:User {id: $user_id})-[r1:RATED]->(p1:Product)
                MATCH (p1)<-[r2:RATED]-(other:User)
                MATCH (other)-[r3:RATED]->(p2:Product)
                WHERE r2.rating >= 4 AND r3.rating >= 4
                AND NOT (u)-[:RATED]->(p2)
                RETURN p2.name as product_name, 
                       avg(r3.rating) as avg_rating,
                       count(other) as recommendation_count
                ORDER BY avg_rating DESC, recommendation_count DESC
                LIMIT $limit
            """, user_id=user_id, limit=limit)
            
            return [record.data() for record in result]
    
    def find_shortest_path(self, start_user: str, end_user: str) -> List[Dict]:
        with self.driver.session() as session:
            result = session.run("""
                MATCH path = shortestPath(
                    (u1:User {id: $start_user})-[*]-(u2:User {id: $end_user})
                )
                RETURN path
            """, start_user=start_user, end_user=end_user)
            
            return [record.data() for record in result]

# Uso
neo4j_manager = Neo4jManager("bolt://localhost:7687", "neo4j", "password")

# Crear relaciones
neo4j_manager.create_user_product_relationship("user1", "product1", 5)
neo4j_manager.create_user_product_relationship("user1", "product2", 4)

# Obtener recomendaciones
recommendations = neo4j_manager.get_recommendations("user1", limit=5)
```

## 3. Sharding y Replicación

### Sharding con MongoDB
```python
# sharding_mongodb/shard_manager.py
from pymongo import MongoClient
from pymongo.errors import OperationFailure

class ShardManager:
    def __init__(self, config_server_uri):
        self.client = MongoClient(config_server_uri)
        self.admin_db = self.client.admin
    
    def enable_sharding(self, database_name: str, collection_name: str, shard_key: str):
        """Habilitar sharding para una colección"""
        try:
            # Habilitar sharding para la base de datos
            self.admin_db.command("enableSharding", database_name)
            
            # Habilitar sharding para la colección
            self.admin_db.command("shardCollection", 
                                f"{database_name}.{collection_name}",
                                key={shard_key: 1})
            
            print(f"Sharding habilitado para {database_name}.{collection_name}")
        except OperationFailure as e:
            print(f"Error habilitando sharding: {e}")
    
    def add_shard(self, shard_uri: str):
        """Agregar un nuevo shard"""
        try:
            result = self.admin_db.command("addShard", shard_uri)
            print(f"Shard agregado: {result}")
        except OperationFailure as e:
            print(f"Error agregando shard: {e}")
    
    def get_shard_status(self):
        """Obtener estado de los shards"""
        try:
            return self.admin_db.command("listShards")
        except OperationFailure as e:
            print(f"Error obteniendo estado de shards: {e}")
            return None

# Uso
shard_manager = ShardManager("mongodb://config-server:27019")

# Agregar shards
shard_manager.add_shard("shard1/shard1-server:27018")
shard_manager.add_shard("shard2/shard2-server:27018")

# Habilitar sharding
shard_manager.enable_sharding("ecommerce", "orders", "user_id")
```

## 4. Optimización de Consultas

### Consultas Optimizadas
```python
# query_optimization/optimized_queries.py
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import time

class QueryOptimizer:
    def __init__(self, database_url):
        self.engine = create_engine(database_url)
        self.Session = sessionmaker(bind=self.engine)
    
    def optimized_join_query(self):
        """Consulta con JOIN optimizado"""
        session = self.Session()
        
        # Usar índices y evitar N+1 queries
        query = session.execute(text("""
            SELECT 
                u.username,
                COUNT(o.id) as order_count,
                SUM(o.total_amount) as total_spent
            FROM users u
            LEFT JOIN orders o ON u.id = o.user_id
            WHERE o.created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY u.id, u.username
            HAVING order_count > 0
            ORDER BY total_spent DESC
            LIMIT 100
        """))
        
        results = [dict(row) for row in query]
        session.close()
        return results
    
    def paginated_query(self, page: int = 1, page_size: int = 20):
        """Consulta paginada optimizada"""
        session = self.Session()
        offset = (page - 1) * page_size
        
        # Usar LIMIT y OFFSET para paginación
        query = session.execute(text("""
            SELECT 
                p.id,
                p.name,
                p.price,
                p.category,
                COUNT(o.id) as order_count
            FROM products p
            LEFT JOIN order_items oi ON p.id = oi.product_id
            LEFT JOIN orders o ON oi.order_id = o.id
            GROUP BY p.id, p.name, p.price, p.category
            ORDER BY order_count DESC
            LIMIT :limit OFFSET :offset
        """), {"limit": page_size, "offset": offset})
        
        results = [dict(row) for row in query]
        session.close()
        return results
    
    def measure_query_performance(self, query_func):
        """Medir rendimiento de consultas"""
        start_time = time.time()
        result = query_func()
        end_time = time.time()
        
        execution_time = end_time - start_time
        print(f"Tiempo de ejecución: {execution_time:.4f} segundos")
        print(f"Registros retornados: {len(result)}")
        
        return result, execution_time

# Uso
optimizer = QueryOptimizer("postgresql://user:pass@localhost/ecommerce")

# Medir rendimiento
results, time_taken = optimizer.measure_query_performance(
    optimizer.optimized_join_query
)
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Cache con Redis
```python
# ejercicio_redis_cache.py
import redis
import json
import time

class ProductCache:
    def __init__(self):
        self.redis = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    
    def get_product(self, product_id: int):
        # Intentar obtener del cache
        cached = self.redis.get(f"product:{product_id}")
        if cached:
            return json.loads(cached)
        
        # Si no está en cache, obtener de BD (simulado)
        product = self.get_from_database(product_id)
        if product:
            # Guardar en cache por 1 hora
            self.redis.setex(f"product:{product_id}", 3600, json.dumps(product))
        
        return product
    
    def get_from_database(self, product_id: int):
        # Simular consulta a BD
        products = {
            1: {"id": 1, "name": "Laptop", "price": 999.99},
            2: {"id": 2, "name": "Mouse", "price": 29.99}
        }
        time.sleep(0.1)  # Simular latencia de BD
        return products.get(product_id)
    
    def invalidate_cache(self, product_id: int):
        self.redis.delete(f"product:{product_id}")

# Uso
cache = ProductCache()

# Primera consulta (lenta)
start = time.time()
product = cache.get_product(1)
print(f"Tiempo primera consulta: {time.time() - start:.4f}s")

# Segunda consulta (rápida, desde cache)
start = time.time()
product = cache.get_product(1)
print(f"Tiempo segunda consulta: {time.time() - start:.4f}s")
```

### Ejercicio 2: Consulta MongoDB Agregación
```python
# ejercicio_mongodb_aggregation.py
from pymongo import MongoClient

class SalesAnalytics:
    def __init__(self):
        self.client = MongoClient("mongodb://localhost:27017")
        self.db = self.client.ecommerce
    
    def get_sales_by_category(self, start_date, end_date):
        pipeline = [
            {
                "$match": {
                    "created_at": {
                        "$gte": start_date,
                        "$lte": end_date
                    }
                }
            },
            {
                "$lookup": {
                    "from": "products",
                    "localField": "product_id",
                    "foreignField": "_id",
                    "as": "product"
                }
            },
            {
                "$unwind": "$product"
            },
            {
                "$group": {
                    "_id": "$product.category",
                    "total_sales": {"$sum": "$total_amount"},
                    "order_count": {"$sum": 1},
                    "avg_order_value": {"$avg": "$total_amount"}
                }
            },
            {
                "$sort": {"total_sales": -1}
            }
        ]
        
        return list(self.db.orders.aggregate(pipeline))
    
    def get_top_customers(self, limit=10):
        pipeline = [
            {
                "$group": {
                    "_id": "$user_id",
                    "total_spent": {"$sum": "$total_amount"},
                    "order_count": {"$sum": 1}
                }
            },
            {
                "$sort": {"total_spent": -1}
            },
            {
                "$limit": limit
            }
        ]
        
        return list(self.db.orders.aggregate(pipeline))

# Uso
analytics = SalesAnalytics()

# Análisis de ventas por categoría
from datetime import datetime, timedelta
start_date = datetime.now() - timedelta(days=30)
end_date = datetime.now()

sales_by_category = analytics.get_sales_by_category(start_date, end_date)
top_customers = analytics.get_top_customers(5)

print("Ventas por categoría:", sales_by_category)
print("Top clientes:", top_customers)
```

## Resumen de la Clase

En esta clase hemos cubierto Bases de Datos Avanzadas:

### Conceptos Clave:
1. **MongoDB Avanzado**: Agregaciones, índices, sharding
2. **Redis Avanzado**: Cache, pipelines, TTL
3. **Neo4j**: Grafos, relaciones, consultas complejas
4. **Sharding**: Distribución de datos, escalabilidad
5. **Optimización**: Consultas eficientes, índices

### Habilidades Desarrolladas:
- Usar bases de datos NoSQL avanzadas
- Implementar caching eficiente
- Trabajar con bases de datos de grafos
- Optimizar consultas complejas
- Manejar sharding y replicación

### Próximos Pasos:
En la siguiente clase exploraremos Machine Learning Avanzado.

---

**Navegación:**
- [← Clase 2: APIs y Microservicios Avanzados](clase_2_apis_microservicios.md)
- [Clase 4: Machine Learning Avanzado →](clase_4_machine_learning_avanzado.md)
- [← Volver al README del Módulo 6](README.md)
