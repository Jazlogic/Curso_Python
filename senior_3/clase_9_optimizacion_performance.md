# Clase 9: Optimización de Performance

## Descripción
Técnicas avanzadas de optimización de rendimiento para sistemas Python de alta escala, incluyendo profiling, caching, optimización de algoritmos y paralelización.

## Contenido

### 1. Profiling y Análisis de Performance
- **Profiling de CPU**: cProfile, line_profiler, memory_profiler
- **Análisis de Memoria**: Tracemalloc, objgraph, memory leaks
- **Bottleneck Detection**: Identificación de cuellos de botella
- **Performance Monitoring**: Métricas en tiempo real

### 2. Optimización de Algoritmos
- **Complejidad Algorítmica**: Big O notation, optimización de loops
- **Data Structures**: Selección de estructuras de datos óptimas
- **Algorithmic Improvements**: Reducción de complejidad temporal
- **Space-Time Tradeoffs**: Balance entre memoria y velocidad

### 3. Caching y Memoización
- **In-Memory Caching**: Redis, Memcached, cache local
- **Memoization**: Decoradores para cache de funciones
- **Cache Invalidation**: Estrategias de invalidación
- **Distributed Caching**: Cache distribuido en microservicios

### 4. Paralelización y Concurrencia
- **Multiprocessing**: Procesos paralelos para CPU-bound tasks
- **Threading**: Hilos para I/O-bound tasks
- **Async/Await**: Programación asíncrona eficiente
- **Vectorization**: NumPy, Pandas, operaciones vectorizadas

## Implementación en Python

### Framework de Optimización de Performance

```python
import time
import cProfile
import pstats
import io
import tracemalloc
import psutil
import asyncio
import threading
import multiprocessing
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from functools import wraps, lru_cache
from typing import Dict, List, Any, Optional, Callable
import numpy as np
import json
import pickle

class PerformanceProfiler:
    def __init__(self):
        self.profiles: Dict[str, Dict] = {}
        self.memory_snapshots: List[Dict] = []
        
    def profile_function(self, func: Callable, *args, **kwargs):
        """Profila función usando cProfile"""
        profiler = cProfile.Profile()
        profiler.enable()
        
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss
        
        try:
            result = func(*args, **kwargs)
        finally:
            profiler.disable()
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss
        
        # Analizar resultados
        s = io.StringIO()
        stats = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
        stats.print_stats(20)  # Top 20 líneas
        
        profile_result = {
            "function_name": func.__name__,
            "execution_time": end_time - start_time,
            "memory_delta": end_memory - start_memory,
            "profile_stats": s.getvalue(),
            "timestamp": time.time()
        }
        
        self.profiles[func.__name__] = profile_result
        return result, profile_result
    
    def start_memory_tracking(self):
        """Inicia tracking de memoria"""
        tracemalloc.start()
        self.memory_snapshots.append({
            "action": "start",
            "timestamp": time.time(),
            "snapshot": tracemalloc.take_snapshot()
        })
    
    def take_memory_snapshot(self, action: str):
        """Toma snapshot de memoria"""
        snapshot = tracemalloc.take_snapshot()
        self.memory_snapshots.append({
            "action": action,
            "timestamp": time.time(),
            "snapshot": snapshot
        })
    
    def get_memory_diff(self, action1: str, action2: str) -> Dict:
        """Obtiene diferencia de memoria entre dos acciones"""
        snap1 = None
        snap2 = None
        
        for snapshot in self.memory_snapshots:
            if snapshot["action"] == action1:
                snap1 = snapshot["snapshot"]
            elif snapshot["action"] == action2:
                snap2 = snapshot["snapshot"]
        
        if snap1 and snap2:
            diff = snap2.compare_to(snap1, 'lineno')
            return {
                "action1": action1,
                "action2": action2,
                "diff": diff,
                "total_memory": sum(stat.size_diff for stat in diff)
            }
        return {}

class PerformanceOptimizer:
    def __init__(self):
        self.cache: Dict[str, Any] = {}
        self.cache_stats: Dict[str, Dict] = {}
        
    def memoize(self, func: Callable):
        """Decorador para memoización simple"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Crear clave única para los argumentos
            key = f"{func.__name__}:{hash(str(args) + str(sorted(kwargs.items()))}"
            
            if key in self.cache:
                self.cache_stats[func.__name__]["hits"] += 1
                return self.cache[key]
            
            result = func(*args, **kwargs)
            self.cache[key] = result
            self.cache_stats[func.__name__]["misses"] += 1
            
            return result
        
        # Inicializar estadísticas
        if func.__name__ not in self.cache_stats:
            self.cache_stats[func.__name__] = {"hits": 0, "misses": 0}
        
        return wrapper
    
    def lru_cache(self, maxsize: int = 128):
        """Decorador para LRU cache"""
        def decorator(func: Callable):
            return lru_cache(maxsize=maxsize)(func)
        return decorator
    
    def optimize_loop(self, data: List[Any], operation: Callable) -> List[Any]:
        """Optimiza loop usando list comprehension"""
        return [operation(item) for item in data]
    
    def vectorize_operation(self, data: List[float], operation: str) -> np.ndarray:
        """Vectoriza operación usando NumPy"""
        arr = np.array(data)
        
        if operation == "square":
            return np.square(arr)
        elif operation == "sqrt":
            return np.sqrt(arr)
        elif operation == "log":
            return np.log(arr)
        else:
            return arr
    
    def parallel_process(self, data: List[Any], operation: Callable, 
                        max_workers: int = None) -> List[Any]:
        """Procesa datos en paralelo usando ProcessPoolExecutor"""
        if max_workers is None:
            max_workers = multiprocessing.cpu_count()
        
        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            results = list(executor.map(operation, data))
        
        return results
    
    def parallel_thread(self, data: List[Any], operation: Callable,
                       max_workers: int = 10) -> List[Any]:
        """Procesa datos en paralelo usando ThreadPoolExecutor"""
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            results = list(executor.map(operation, data))
        
        return results

class CacheManager:
    def __init__(self):
        self.caches: Dict[str, Dict] = {}
        self.ttl: Dict[str, float] = {}
        self.max_size: Dict[str, int] = {}
        
    def create_cache(self, name: str, max_size: int = 1000, ttl_seconds: float = 3600):
        """Crea nuevo cache"""
        self.caches[name] = {}
        self.max_size[name] = max_size
        self.ttl[name] = ttl_seconds
    
    def get(self, cache_name: str, key: str) -> Optional[Any]:
        """Obtiene valor del cache"""
        if cache_name not in self.caches:
            return None
        
        cache = self.caches[cache_name]
        if key in cache:
            item = cache[key]
            if time.time() - item["timestamp"] < self.ttl[cache_name]:
                return item["value"]
            else:
                # Expiró, eliminar
                del cache[key]
        
        return None
    
    def set(self, cache_name: str, key: str, value: Any):
        """Establece valor en cache"""
        if cache_name not in self.caches:
            self.create_cache(cache_name)
        
        cache = self.caches[cache_name]
        
        # Verificar tamaño máximo
        if len(cache) >= self.max_size[cache_name]:
            # Eliminar item más antiguo
            oldest_key = min(cache.keys(), key=lambda k: cache[k]["timestamp"])
            del cache[oldest_key]
        
        cache[key] = {
            "value": value,
            "timestamp": time.time()
        }
    
    def invalidate(self, cache_name: str, pattern: str = None):
        """Invalida cache completo o por patrón"""
        if cache_name not in self.caches:
            return
        
        cache = self.caches[cache_name]
        
        if pattern is None:
            cache.clear()
        else:
            # Eliminar keys que coincidan con patrón
            keys_to_remove = [k for k in cache.keys() if pattern in k]
            for key in keys_to_remove:
                del cache[key]

class AlgorithmOptimizer:
    def __init__(self):
        self.algorithm_metrics: Dict[str, Dict] = {}
    
    def measure_complexity(self, func: Callable, input_sizes: List[int]) -> Dict[str, List[float]]:
        """Mide complejidad temporal de algoritmo"""
        execution_times = []
        
        for size in input_sizes:
            # Generar datos de entrada del tamaño especificado
            test_data = list(range(size))
            
            start_time = time.time()
            func(test_data)
            execution_time = time.time() - start_time
            
            execution_times.append(execution_time)
        
        # Calcular complejidad aproximada
        complexities = []
        for i in range(1, len(execution_times)):
            ratio = execution_times[i] / execution_times[i-1]
            input_ratio = input_sizes[i] / input_sizes[i-1]
            
            if ratio < input_ratio * 0.5:
                complexities.append("O(1)")
            elif ratio < input_ratio * 1.5:
                complexities.append("O(n)")
            elif ratio < input_ratio * 2.5:
                complexities.append("O(n log n)")
            else:
                complexities.append("O(n²)")
        
        return {
            "input_sizes": input_sizes,
            "execution_times": execution_times,
            "complexities": complexities
        }
    
    def optimize_sorting(self, data: List[Any]) -> List[Any]:
        """Optimiza algoritmo de ordenamiento según el tamaño de datos"""
        if len(data) <= 10:
            # Insertion sort para arrays pequeños
            return self.insertion_sort(data)
        elif len(data) <= 100:
            # Quick sort para arrays medianos
            return self.quick_sort(data)
        else:
            # Timsort (built-in sort) para arrays grandes
            return sorted(data)
    
    def insertion_sort(self, data: List[Any]) -> List[Any]:
        """Insertion sort optimizado"""
        arr = data.copy()
        for i in range(1, len(arr)):
            key = arr[i]
            j = i - 1
            while j >= 0 and arr[j] > key:
                arr[j + 1] = arr[j]
                j -= 1
            arr[j + 1] = key
        return arr
    
    def quick_sort(self, data: List[Any]) -> List[Any]:
        """Quick sort optimizado"""
        if len(data) <= 1:
            return data
        
        pivot = data[len(data) // 2]
        left = [x for x in data if x < pivot]
        middle = [x for x in data if x == pivot]
        right = [x for x in data if x > pivot]
        
        return self.quick_sort(left) + middle + self.quick_sort(right)

# Ejercicio 1: Profiling de Performance
def ejercicio_profiling_performance():
    """Implementa profiling de performance"""
    profiler = PerformanceProfiler()
    
    # Función para profilar
    def expensive_operation(n: int) -> List[int]:
        result = []
        for i in range(n):
            result.append(i ** 2)
            time.sleep(0.001)  # Simular trabajo
        return result
    
    # Profilar función
    result, profile_data = profiler.profile_function(expensive_operation, 1000)
    
    print("=== Resultados de Profiling ===")
    print(f"Función: {profile_data['function_name']}")
    print(f"Tiempo de ejecución: {profile_data['execution_time']:.4f} segundos")
    print(f"Delta de memoria: {profile_data['memory_delta']} bytes")
    
    return profiler

# Ejercicio 2: Optimización con Caching
def ejercicio_optimizacion_caching():
    """Implementa optimización con caching"""
    optimizer = PerformanceOptimizer()
    
    # Función costosa con memoización
    @optimizer.memoize
    def fibonacci(n: int) -> int:
        if n <= 1:
            return n
        return fibonacci(n-1) + fibonacci(n-2)
    
    # Medir tiempo sin cache
    start_time = time.time()
    result1 = fibonacci(35)
    time_without_cache = time.time() - start_time
    
    # Medir tiempo con cache (segunda llamada)
    start_time = time.time()
    result2 = fibonacci(35)
    time_with_cache = time.time() - start_time
    
    print("=== Optimización con Caching ===")
    print(f"Fibonacci(35) = {result1}")
    print(f"Tiempo sin cache: {time_without_cache:.4f} segundos")
    print(f"Tiempo con cache: {time_with_cache:.4f} segundos")
    print(f"Speedup: {time_without_cache / time_with_cache:.2f}x")
    
    # Estadísticas del cache
    print(f"Cache hits: {optimizer.cache_stats['fibonacci']['hits']}")
    print(f"Cache misses: {optimizer.cache_stats['fibonacci']['misses']}")
    
    return optimizer

# Ejercicio 3: Paralelización y Vectorización
def ejercicio_paralelizacion_vectorizacion():
    """Implementa paralelización y vectorización"""
    optimizer = PerformanceOptimizer()
    
    # Datos de prueba
    data = list(range(10000))
    
    # Operación simple
    def square_operation(x: int) -> int:
        return x ** 2
    
    # Medir tiempo secuencial
    start_time = time.time()
    sequential_result = [square_operation(x) for x in data]
    sequential_time = time.time() - start_time
    
    # Medir tiempo paralelo (procesos)
    start_time = time.time()
    parallel_result = optimizer.parallel_process(data, square_operation)
    parallel_time = time.time() - start_time
    
    # Medir tiempo vectorizado
    start_time = time.time()
    vectorized_result = optimizer.vectorize_operation(data, "square")
    vectorized_time = time.time() - start_time
    
    print("=== Paralelización y Vectorización ===")
    print(f"Tiempo secuencial: {sequential_time:.4f} segundos")
    print(f"Tiempo paralelo (procesos): {parallel_time:.4f} segundos")
    print(f"Tiempo vectorizado: {vectorized_time:.4f} segundos")
    print(f"Speedup paralelo: {sequential_time / parallel_time:.2f}x")
    print(f"Speedup vectorizado: {sequential_time / vectorized_time:.2f}x")
    
    # Verificar resultados
    print(f"Resultados iguales (secuencial vs paralelo): {sequential_result == parallel_result}")
    print(f"Resultados iguales (secuencial vs vectorizado): {np.array_equal(sequential_result, vectorized_result)}")
    
    return optimizer

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Profiling de Performance ===")
    profiler = ejercicio_profiling_performance()
    
    print("\n=== Ejercicio 2: Optimización con Caching ===")
    optimizer = ejercicio_optimizacion_caching()
    
    print("\n=== Ejercicio 3: Paralelización y Vectorización ===")
    optimizer = ejercicio_paralelizacion_vectorizacion()
```

## Ejercicios Prácticos

### Ejercicio 1: Profiling de Performance
Implementa profiling de funciones para identificar cuellos de botella y optimizar rendimiento.

### Ejercicio 2: Optimización con Caching
Crea sistema de memoización y caching para funciones costosas con métricas de performance.

### Ejercicio 3: Paralelización y Vectorización
Implementa procesamiento paralelo y vectorizado para operaciones intensivas de CPU.

## Navegación
- [README.md](README.md) - Módulo 9: Senior 3
- [Clase 8: Patrones Avanzados](clase_8_patrones_avanzados.md)
- [Clase 10: Proyecto Integrador](clase_10_proyecto.md)
- [Volver al Módulo 8](../senior_2/README.md)
- [Ir al Módulo 10](../senior_4/README.md)
- [Volver al Inicio](../../README.md)
