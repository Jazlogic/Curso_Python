# Clase 9: Optimización y Performance

## Objetivos de la Clase
- Optimizar código Python
- Implementar caching avanzado
- Usar profiling y benchmarking
- Optimizar bases de datos
- Implementar algoritmos eficientes

## 1. Optimización de Código Python

### Profiling y Análisis de Performance
```python
# optimization/profiling_examples.py
import cProfile
import pstats
import time
import functools
from memory_profiler import profile
import line_profiler

# Profiling con cProfile
def profile_function(func):
    """Decorator para profiling de funciones"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        result = func(*args, **kwargs)
        profiler.disable()
        
        # Guardar estadísticas
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(10)  # Top 10 funciones más lentas
        
        return result
    return wrapper

# Memory profiling
@profile
def memory_intensive_function():
    """Función que consume mucha memoria"""
    large_list = []
    for i in range(1000000):
        large_list.append(i * 2)
    return sum(large_list)

# Line profiling
def slow_function():
    """Función lenta para demostrar line profiling"""
    result = 0
    for i in range(1000):  # Línea lenta
        for j in range(1000):  # Línea muy lenta
            result += i * j
    return result

# Benchmarking
def benchmark_function(func, iterations=1000):
    """Benchmark de una función"""
    start_time = time.time()
    
    for _ in range(iterations):
        func()
    
    end_time = time.time()
    avg_time = (end_time - start_time) / iterations
    
    print(f"Function: {func.__name__}")
    print(f"Total time: {end_time - start_time:.4f}s")
    print(f"Average time per call: {avg_time:.6f}s")
    print(f"Operations per second: {iterations / (end_time - start_time):.2f}")

# Uso
if __name__ == '__main__':
    # Profiling de función
    @profile_function
    def example_function():
        time.sleep(0.1)
        return sum(range(1000))
    
    example_function()
    
    # Memory profiling
    memory_intensive_function()
    
    # Benchmarking
    benchmark_function(slow_function, 10)
```

### Optimización de Algoritmos
```python
# optimization/algorithm_optimization.py
import time
from typing import List, Dict, Any
from collections import defaultdict, Counter
import numpy as np

# Optimización de búsqueda
def linear_search(items: List[Any], target: Any) -> int:
    """Búsqueda lineal O(n)"""
    for i, item in enumerate(items):
        if item == target:
            return i
    return -1

def binary_search(items: List[Any], target: Any) -> int:
    """Búsqueda binaria O(log n) - requiere lista ordenada"""
    left, right = 0, len(items) - 1
    
    while left <= right:
        mid = (left + right) // 2
        if items[mid] == target:
            return mid
        elif items[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    
    return -1

# Optimización de sorting
def bubble_sort(arr: List[int]) -> List[int]:
    """Bubble sort O(n²) - no optimizado"""
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

def optimized_bubble_sort(arr: List[int]) -> List[int]:
    """Bubble sort optimizado"""
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        
        if not swapped:
            break  # Array ya está ordenado
    return arr

# Optimización de estructuras de datos
class OptimizedDataProcessor:
    def __init__(self):
        self.data = defaultdict(list)
        self.cache = {}
    
    def add_item(self, category: str, item: Any):
        """Agregar item usando defaultdict"""
        self.data[category].append(item)
    
    def get_items(self, category: str) -> List[Any]:
        """Obtener items con cache"""
        if category in self.cache:
            return self.cache[category]
        
        items = self.data[category]
        self.cache[category] = items
        return items
    
    def get_category_stats(self) -> Dict[str, int]:
        """Obtener estadísticas usando Counter"""
        return {category: len(items) for category, items in self.data.items()}

# Optimización de list comprehensions vs loops
def slow_list_creation(n: int) -> List[int]:
    """Creación lenta de lista"""
    result = []
    for i in range(n):
        if i % 2 == 0:
            result.append(i * 2)
    return result

def fast_list_creation(n: int) -> List[int]:
    """Creación rápida con list comprehension"""
    return [i * 2 for i in range(n) if i % 2 == 0]

# Optimización con NumPy
def numpy_optimization():
    """Optimización usando NumPy"""
    # Crear arrays grandes
    large_array = np.random.rand(1000000)
    
    # Operaciones vectorizadas (más rápidas)
    squared = np.square(large_array)
    mean_val = np.mean(large_array)
    std_val = np.std(large_array)
    
    return squared, mean_val, std_val

# Comparación de performance
def compare_performance():
    """Comparar diferentes implementaciones"""
    test_data = list(range(10000))
    
    # Test búsqueda
    start_time = time.time()
    linear_search(test_data, 9999)
    linear_time = time.time() - start_time
    
    start_time = time.time()
    binary_search(sorted(test_data), 9999)
    binary_time = time.time() - start_time
    
    print(f"Linear search: {linear_time:.6f}s")
    print(f"Binary search: {binary_time:.6f}s")
    print(f"Speedup: {linear_time / binary_time:.2f}x")
```

## 2. Caching Avanzado

### Implementación de Cache
```python
# optimization/caching_system.py
import time
import hashlib
import json
from typing import Any, Optional, Callable
from functools import wraps
import redis
from collections import OrderedDict

class LRUCache:
    """Cache con política LRU (Least Recently Used)"""
    
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.cache = OrderedDict()
    
    def get(self, key: str) -> Optional[Any]:
        """Obtener valor del cache"""
        if key in self.cache:
            # Mover al final (más recientemente usado)
            self.cache.move_to_end(key)
            return self.cache[key]
        return None
    
    def put(self, key: str, value: Any):
        """Agregar valor al cache"""
        if key in self.cache:
            # Actualizar valor existente
            self.cache.move_to_end(key)
        else:
            # Verificar si necesitamos remover el más antiguo
            if len(self.cache) >= self.max_size:
                self.cache.popitem(last=False)
        
        self.cache[key] = value
    
    def clear(self):
        """Limpiar cache"""
        self.cache.clear()

class TTLCache:
    """Cache con TTL (Time To Live)"""
    
    def __init__(self, default_ttl: int = 3600):
        self.default_ttl = default_ttl
        self.cache = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Obtener valor del cache"""
        if key in self.cache:
            value, expiry = self.cache[key]
            if time.time() < expiry:
                return value
            else:
                # Expiró, remover
                del self.cache[key]
        return None
    
    def put(self, key: str, value: Any, ttl: Optional[int] = None):
        """Agregar valor al cache con TTL"""
        if ttl is None:
            ttl = self.default_ttl
        
        expiry = time.time() + ttl
        self.cache[key] = (value, expiry)
    
    def cleanup_expired(self):
        """Limpiar entradas expiradas"""
        current_time = time.time()
        expired_keys = [
            key for key, (value, expiry) in self.cache.items()
            if current_time >= expiry
        ]
        
        for key in expired_keys:
            del self.cache[key]

class RedisCache:
    """Cache usando Redis"""
    
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0):
        self.redis_client = redis.Redis(host=host, port=port, db=db)
    
    def get(self, key: str) -> Optional[Any]:
        """Obtener valor de Redis"""
        try:
            value = self.redis_client.get(key)
            if value is not None:
                return json.loads(value)
            return None
        except Exception:
            return None
    
    def put(self, key: str, value: Any, ttl: Optional[int] = None):
        """Agregar valor a Redis"""
        try:
            serialized_value = json.dumps(value)
            if ttl:
                self.redis_client.setex(key, ttl, serialized_value)
            else:
                self.redis_client.set(key, serialized_value)
        except Exception as e:
            print(f"Error storing in Redis: {e}")
    
    def delete(self, key: str):
        """Eliminar valor de Redis"""
        try:
            self.redis_client.delete(key)
        except Exception as e:
            print(f"Error deleting from Redis: {e}")

# Decoradores de cache
def cache_result(ttl: int = 3600):
    """Decorador para cachear resultados de funciones"""
    def decorator(func: Callable) -> Callable:
        cache = TTLCache(ttl)
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Crear clave única para los argumentos
            key_data = str(args) + str(sorted(kwargs.items()))
            key = hashlib.md5(key_data.encode()).hexdigest()
            
            # Intentar obtener del cache
            cached_result = cache.get(key)
            if cached_result is not None:
                return cached_result
            
            # Ejecutar función y cachear resultado
            result = func(*args, **kwargs)
            cache.put(key, result, ttl)
            return result
        
        return wrapper
    return decorator

def redis_cache_result(ttl: int = 3600):
    """Decorador para cachear en Redis"""
    def decorator(func: Callable) -> Callable:
        cache = RedisCache()
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Crear clave única
            key_data = f"{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"
            key = hashlib.md5(key_data.encode()).hexdigest()
            
            # Intentar obtener del cache
            cached_result = cache.get(key)
            if cached_result is not None:
                return cached_result
            
            # Ejecutar función y cachear resultado
            result = func(*args, **kwargs)
            cache.put(key, result, ttl)
            return result
        
        return wrapper
    return decorator

# Uso de cache
@cache_result(ttl=300)  # Cache por 5 minutos
def expensive_calculation(n: int) -> int:
    """Función costosa que se beneficia del cache"""
    time.sleep(1)  # Simular trabajo costoso
    return sum(i * i for i in range(n))

@redis_cache_result(ttl=600)  # Cache en Redis por 10 minutos
def api_call(user_id: int) -> dict:
    """Simular llamada a API costosa"""
    time.sleep(2)  # Simular latencia de red
    return {
        'user_id': user_id,
        'data': f'User data for {user_id}',
        'timestamp': time.time()
    }
```

## 3. Optimización de Bases de Datos

### Query Optimization
```python
# optimization/database_optimization.py
from sqlalchemy import create_engine, text, Index
from sqlalchemy.orm import sessionmaker, joinedload, selectinload
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
import time

Base = declarative_base()

# Modelos optimizados
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relación lazy loading
    orders = relationship("Order", back_populates="user")

class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    total_amount = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relación
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")

class OrderItem(Base):
    __tablename__ = 'order_items'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False, index=True)
    product_id = Column(Integer, nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)
    
    order = relationship("Order", back_populates="items")

# Índices compuestos para optimizar queries comunes
Index('idx_user_orders', User.id, Order.created_at)
Index('idx_order_status_date', Order.status, Order.created_at)

class DatabaseOptimizer:
    def __init__(self, connection_string: str):
        self.engine = create_engine(connection_string)
        self.Session = sessionmaker(bind=self.engine)
    
    def optimize_queries(self):
        """Ejemplos de queries optimizadas"""
        session = self.Session()
        
        # Query N+1 problem - MALO
        def bad_query():
            users = session.query(User).all()
            for user in users:
                print(f"User: {user.username}, Orders: {len(user.orders)}")
        
        # Query optimizada - BUENO
        def good_query():
            users = session.query(User).options(joinedload(User.orders)).all()
            for user in users:
                print(f"User: {user.username}, Orders: {len(user.orders)}")
        
        # Query con paginación
        def paginated_query(page: int = 1, per_page: int = 20):
            offset = (page - 1) * per_page
            users = session.query(User)\
                .order_by(User.created_at.desc())\
                .offset(offset)\
                .limit(per_page)\
                .all()
            return users
        
        # Query con filtros optimizados
        def optimized_filter_query(status: str, start_date: datetime, end_date: datetime):
            orders = session.query(Order)\
                .filter(
                    Order.status == status,
                    Order.created_at >= start_date,
                    Order.created_at <= end_date
                )\
                .options(joinedload(Order.user))\
                .all()
            return orders
        
        # Query con agregación
        def aggregation_query():
            result = session.query(
                User.username,
                func.count(Order.id).label('order_count'),
                func.sum(Order.total_amount).label('total_spent')
            )\
            .join(Order)\
            .group_by(User.id, User.username)\
            .having(func.count(Order.id) > 5)\
            .all()
            return result
        
        session.close()
    
    def create_indexes(self):
        """Crear índices para optimizar queries"""
        with self.engine.connect() as conn:
            # Índices simples
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status)"))
            
            # Índices compuestos
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_orders_user_date 
                ON orders(user_id, created_at)
            """))
            
            # Índices parciales (PostgreSQL)
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_active_orders 
                ON orders(created_at) 
                WHERE status = 'active'
            """))
    
    def analyze_query_performance(self, query_func, iterations: int = 100):
        """Analizar performance de queries"""
        session = self.Session()
        
        start_time = time.time()
        for _ in range(iterations):
            query_func(session)
        
        total_time = time.time() - start_time
        avg_time = total_time / iterations
        
        print(f"Total time: {total_time:.4f}s")
        print(f"Average time per query: {avg_time:.6f}s")
        print(f"Queries per second: {iterations / total_time:.2f}")
        
        session.close()

# Connection pooling
from sqlalchemy.pool import QueuePool

def create_optimized_engine(connection_string: str):
    """Crear engine con configuración optimizada"""
    return create_engine(
        connection_string,
        poolclass=QueuePool,
        pool_size=20,  # Número de conexiones en el pool
        max_overflow=30,  # Conexiones adicionales permitidas
        pool_pre_ping=True,  # Verificar conexiones antes de usar
        pool_recycle=3600,  # Reciclar conexiones cada hora
        echo=False  # No mostrar SQL en logs
    )
```

## 4. Optimización de Algoritmos

### Algoritmos Optimizados
```python
# optimization/algorithm_optimization.py
import time
from typing import List, Dict, Any, Optional
from collections import defaultdict, deque
import heapq

class OptimizedAlgorithms:
    @staticmethod
    def fibonacci_memoized(n: int, memo: Dict[int, int] = None) -> int:
        """Fibonacci con memoización"""
        if memo is None:
            memo = {}
        
        if n in memo:
            return memo[n]
        
        if n <= 1:
            return n
        
        memo[n] = OptimizedAlgorithms.fibonacci_memoized(n - 1, memo) + \
                  OptimizedAlgorithms.fibonacci_memoized(n - 2, memo)
        return memo[n]
    
    @staticmethod
    def fibonacci_iterative(n: int) -> int:
        """Fibonacci iterativo O(n)"""
        if n <= 1:
            return n
        
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        
        return b
    
    @staticmethod
    def find_duplicates_optimized(arr: List[Any]) -> List[Any]:
        """Encontrar duplicados optimizado"""
        seen = set()
        duplicates = set()
        
        for item in arr:
            if item in seen:
                duplicates.add(item)
            else:
                seen.add(item)
        
        return list(duplicates)
    
    @staticmethod
    def two_sum_optimized(nums: List[int], target: int) -> Optional[tuple]:
        """Two Sum optimizado O(n)"""
        num_map = {}
        
        for i, num in enumerate(nums):
            complement = target - num
            if complement in num_map:
                return (num_map[complement], i)
            num_map[num] = i
        
        return None
    
    @staticmethod
    def longest_substring_without_repeating(s: str) -> int:
        """Longest substring without repeating characters"""
        char_map = {}
        left = 0
        max_length = 0
        
        for right, char in enumerate(s):
            if char in char_map and char_map[char] >= left:
                left = char_map[char] + 1
            char_map[char] = right
            max_length = max(max_length, right - left + 1)
        
        return max_length

class GraphOptimizer:
    """Optimizaciones para algoritmos de grafos"""
    
    def __init__(self):
        self.graph = defaultdict(list)
    
    def add_edge(self, u: int, v: int, weight: int = 1):
        """Agregar arista al grafo"""
        self.graph[u].append((v, weight))
    
    def dijkstra_optimized(self, start: int) -> Dict[int, int]:
        """Dijkstra optimizado con heap"""
        distances = {node: float('infinity') for node in self.graph}
        distances[start] = 0
        
        # Usar heap para obtener el nodo más cercano eficientemente
        pq = [(0, start)]
        
        while pq:
            current_distance, current_node = heapq.heappop(pq)
            
            if current_distance > distances[current_node]:
                continue
            
            for neighbor, weight in self.graph[current_node]:
                distance = current_distance + weight
                
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    heapq.heappush(pq, (distance, neighbor))
        
        return distances
    
    def bfs_optimized(self, start: int) -> Dict[int, int]:
        """BFS optimizado"""
        distances = {start: 0}
        queue = deque([start])
        
        while queue:
            current = queue.popleft()
            
            for neighbor, _ in self.graph[current]:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        
        return distances

class DataStructureOptimizer:
    """Optimizaciones de estructuras de datos"""
    
    @staticmethod
    def optimized_list_operations():
        """Optimizaciones para listas"""
        # Usar list comprehension en lugar de append en loop
        numbers = [i * 2 for i in range(1000) if i % 2 == 0]
        
        # Usar extend en lugar de múltiples append
        list1 = [1, 2, 3]
        list2 = [4, 5, 6]
        list1.extend(list2)  # Más eficiente que append individual
        
        # Usar set para búsquedas rápidas
        large_list = list(range(10000))
        large_set = set(large_list)
        
        # Búsqueda en lista vs set
        start_time = time.time()
        9999 in large_list  # O(n)
        list_time = time.time() - start_time
        
        start_time = time.time()
        9999 in large_set  # O(1)
        set_time = time.time() - start_time
        
        print(f"List search: {list_time:.6f}s")
        print(f"Set search: {set_time:.6f}s")
    
    @staticmethod
    def optimized_dict_operations():
        """Optimizaciones para diccionarios"""
        # Usar defaultdict para evitar KeyError checks
        word_count = defaultdict(int)
        words = ['hello', 'world', 'hello', 'python']
        
        for word in words:
            word_count[word] += 1  # No necesita verificar si existe
        
        # Usar Counter para conteos
        from collections import Counter
        word_count_counter = Counter(words)
        
        # Usar dict.get() con valor por defecto
        config = {'debug': True, 'port': 8000}
        timeout = config.get('timeout', 30)  # Valor por defecto si no existe
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Optimización de Función Costosa
```python
# ejercicio_optimization.py
import time
import functools
from typing import List, Dict, Any

class PerformanceOptimizer:
    def __init__(self):
        self.cache = {}
        self.stats = {}
    
    def cache_decorator(self, ttl: int = 300):
        """Decorador de cache con TTL"""
        def decorator(func):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                # Crear clave única
                key = f"{func.__name__}:{hash(str(args) + str(sorted(kwargs.items())))}"
                
                # Verificar cache
                if key in self.cache:
                    result, timestamp = self.cache[key]
                    if time.time() - timestamp < ttl:
                        return result
                
                # Ejecutar función
                start_time = time.time()
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                # Cachear resultado
                self.cache[key] = (result, time.time())
                
                # Guardar estadísticas
                if func.__name__ not in self.stats:
                    self.stats[func.__name__] = []
                self.stats[func.__name__].append(execution_time)
                
                return result
            return wrapper
        return decorator
    
    def get_performance_stats(self) -> Dict[str, Dict[str, float]]:
        """Obtener estadísticas de performance"""
        stats = {}
        for func_name, times in self.stats.items():
            if times:
                stats[func_name] = {
                    'avg_time': sum(times) / len(times),
                    'min_time': min(times),
                    'max_time': max(times),
                    'total_calls': len(times)
                }
        return stats

# Uso
optimizer = PerformanceOptimizer()

@optimizer.cache_decorator(ttl=60)
def expensive_calculation(n: int) -> int:
    """Función costosa que se beneficia del cache"""
    time.sleep(0.1)  # Simular trabajo costoso
    return sum(i * i for i in range(n))

@optimizer.cache_decorator(ttl=300)
def fibonacci(n: int) -> int:
    """Fibonacci con cache"""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

# Test de performance
if __name__ == '__main__':
    # Primera llamada (lenta)
    start_time = time.time()
    result1 = expensive_calculation(1000)
    first_call_time = time.time() - start_time
    
    # Segunda llamada (rápida, desde cache)
    start_time = time.time()
    result2 = expensive_calculation(1000)
    second_call_time = time.time() - start_time
    
    print(f"First call: {first_call_time:.4f}s")
    print(f"Second call: {second_call_time:.4f}s")
    print(f"Speedup: {first_call_time / second_call_time:.2f}x")
    
    # Test Fibonacci
    start_time = time.time()
    fib_result = fibonacci(35)
    fib_time = time.time() - start_time
    print(f"Fibonacci(35): {fib_result}, Time: {fib_time:.4f}s")
    
    # Mostrar estadísticas
    stats = optimizer.get_performance_stats()
    for func_name, func_stats in stats.items():
        print(f"\n{func_name}:")
        for stat_name, value in func_stats.items():
            print(f"  {stat_name}: {value:.6f}")
```

### Ejercicio 2: Optimización de Base de Datos
```python
# ejercicio_db_optimization.py
from sqlalchemy import create_engine, text, Index
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime, timedelta
import time

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)

class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    amount = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DatabaseOptimizer:
    def __init__(self, connection_string: str):
        self.engine = create_engine(connection_string)
        self.Session = sessionmaker(bind=self.engine)
        Base.metadata.create_all(self.engine)
    
    def create_test_data(self, num_users: int = 1000, num_orders: int = 10000):
        """Crear datos de prueba"""
        session = self.Session()
        
        # Crear usuarios
        for i in range(num_users):
            user = User(
                username=f'user{i}',
                email=f'user{i}@example.com',
                last_login=datetime.utcnow() - timedelta(days=i % 30)
            )
            session.add(user)
        
        session.commit()
        
        # Crear órdenes
        for i in range(num_orders):
            order = Order(
                user_id=(i % num_users) + 1,
                amount=100 + (i % 900),
                status=['pending', 'completed', 'cancelled'][i % 3],
                created_at=datetime.utcnow() - timedelta(days=i % 365)
            )
            session.add(order)
        
        session.commit()
        session.close()
    
    def benchmark_queries(self):
        """Benchmark de diferentes queries"""
        session = self.Session()
        
        # Query 1: Sin índices
        start_time = time.time()
        users = session.query(User).filter(User.username.like('user%')).all()
        query1_time = time.time() - start_time
        
        # Query 2: Con índices
        start_time = time.time()
        orders = session.query(Order).filter(Order.status == 'completed').all()
        query2_time = time.time() - start_time
        
        # Query 3: Con JOIN
        start_time = time.time()
        results = session.query(User, Order)\
            .join(Order)\
            .filter(Order.amount > 500)\
            .all()
        query3_time = time.time() - start_time
        
        print(f"Query 1 (users): {query1_time:.4f}s")
        print(f"Query 2 (orders): {query2_time:.4f}s")
        print(f"Query 3 (join): {query3_time:.4f}s")
        
        session.close()
    
    def create_indexes(self):
        """Crear índices para optimizar queries"""
        with self.engine.connect() as conn:
            # Índices simples
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_amount ON orders(amount)"))
            
            # Índices compuestos
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_user_status ON orders(user_id, status)"))
            
            conn.commit()

# Uso
if __name__ == '__main__':
    # Crear optimizer
    optimizer = DatabaseOptimizer('sqlite:///test.db')
    
    # Crear datos de prueba
    print("Creating test data...")
    optimizer.create_test_data()
    
    # Benchmark sin índices
    print("\nBenchmarking without indexes...")
    optimizer.benchmark_queries()
    
    # Crear índices
    print("\nCreating indexes...")
    optimizer.create_indexes()
    
    # Benchmark con índices
    print("\nBenchmarking with indexes...")
    optimizer.benchmark_queries()
```

## Resumen de la Clase

En esta clase hemos cubierto Optimización y Performance:

### Conceptos Clave:
1. **Profiling**: cProfile, memory_profiler, line_profiler
2. **Caching**: LRU, TTL, Redis, decoradores
3. **Database Optimization**: Índices, queries optimizadas, connection pooling
4. **Algorithm Optimization**: Memoización, estructuras de datos eficientes
5. **Performance Monitoring**: Benchmarking, estadísticas, análisis

### Habilidades Desarrolladas:
- Profilar y optimizar código Python
- Implementar sistemas de cache avanzados
- Optimizar queries de bases de datos
- Diseñar algoritmos eficientes
- Monitorear y mejorar performance

### Próximos Pasos:
En la siguiente clase exploraremos el Proyecto Integrador del Módulo 6.

---

**Navegación:**
- [← Clase 8: Arquitectura de Software](clase_8_arquitectura_software.md)
- [Clase 10: Proyecto Integrador →](clase_10_proyecto.md)
- [← Volver al README del Módulo 6](README.md)
