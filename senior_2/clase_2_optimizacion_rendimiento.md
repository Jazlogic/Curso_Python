# Clase 2: Optimización de Rendimiento Avanzada

## Objetivos de la Clase
- Implementar profiling y benchmarking avanzado
- Optimizar algoritmos y estructuras de datos
- Gestionar memoria y garbage collection
- Optimizar I/O y networking
- Crear sistemas de caché distribuido

## 1. Profiling y Benchmarking Avanzado

### Performance Profiler
```python
# performance/profiler.py
import time
import cProfile
import pstats
import io
import functools
import tracemalloc
from typing import Callable, Any, Dict, List
from dataclasses import dataclass
from datetime import datetime
import psutil
import os

@dataclass
class PerformanceMetrics:
    function_name: str
    execution_time: float
    memory_usage: int
    cpu_usage: float
    call_count: int
    timestamp: datetime

class PerformanceProfiler:
    """Profiler avanzado de rendimiento"""
    
    def __init__(self):
        self.metrics: List[PerformanceMetrics] = []
        self.profiler = cProfile.Profile()
        self.tracemalloc = tracemalloc
        self.tracemalloc.start()
    
    def profile_function(self, func: Callable) -> Callable:
        """Decorador para perfilar función"""
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Iniciar profiling
            start_time = time.time()
            start_memory = tracemalloc.get_traced_memory()[0]
            start_cpu = psutil.cpu_percent()
            
            # Ejecutar función
            result = func(*args, **kwargs)
            
            # Calcular métricas
            end_time = time.time()
            end_memory = tracemalloc.get_traced_memory()[0]
            end_cpu = psutil.cpu_percent()
            
            execution_time = end_time - start_time
            memory_usage = end_memory - start_memory
            cpu_usage = (start_cpu + end_cpu) / 2
            
            # Almacenar métricas
            metric = PerformanceMetrics(
                function_name=func.__name__,
                execution_time=execution_time,
                memory_usage=memory_usage,
                cpu_usage=cpu_usage,
                call_count=1,
                timestamp=datetime.utcnow()
            )
            
            self.metrics.append(metric)
            
            return result
        
        return wrapper
    
    def profile_code_block(self, code_block: Callable, *args, **kwargs) -> PerformanceMetrics:
        """Perfilar bloque de código específico"""
        start_time = time.time()
        start_memory = tracemalloc.get_traced_memory()[0]
        start_cpu = psutil.cpu_percent()
        
        # Ejecutar código
        result = code_block(*args, **kwargs)
        
        # Calcular métricas
        end_time = time.time()
        end_memory = tracemalloc.get_traced_memory()[0]
        end_cpu = psutil.cpu_percent()
        
        metric = PerformanceMetrics(
            function_name="code_block",
            execution_time=end_time - start_time,
            memory_usage=end_memory - start_memory,
            cpu_usage=(start_cpu + end_cpu) / 2,
            call_count=1,
            timestamp=datetime.utcnow()
        )
        
        self.metrics.append(metric)
        return metric
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtener estadísticas de rendimiento"""
        if not self.metrics:
            return {}
        
        execution_times = [m.execution_time for m in self.metrics]
        memory_usages = [m.memory_usage for m in self.metrics]
        cpu_usages = [m.cpu_usage for m in self.metrics]
        
        return {
            "total_calls": len(self.metrics),
            "execution_time": {
                "min": min(execution_times),
                "max": max(execution_times),
                "avg": sum(execution_times) / len(execution_times),
                "total": sum(execution_times)
            },
            "memory_usage": {
                "min": min(memory_usages),
                "max": max(memory_usages),
                "avg": sum(memory_usages) / len(memory_usages),
                "total": sum(memory_usages)
            },
            "cpu_usage": {
                "min": min(cpu_usages),
                "max": max(cpu_usages),
                "avg": sum(cpu_usages) / len(cpu_usages)
            }
        }
    
    def generate_report(self) -> str:
        """Generar reporte de rendimiento"""
        stats = self.get_statistics()
        
        report = []
        report.append("=" * 50)
        report.append("PERFORMANCE PROFILING REPORT")
        report.append("=" * 50)
        report.append(f"Total function calls: {stats.get('total_calls', 0)}")
        report.append("")
        
        if "execution_time" in stats:
            et = stats["execution_time"]
            report.append("EXECUTION TIME:")
            report.append(f"  Min: {et['min']:.6f}s")
            report.append(f"  Max: {et['max']:.6f}s")
            report.append(f"  Average: {et['avg']:.6f}s")
            report.append(f"  Total: {et['total']:.6f}s")
            report.append("")
        
        if "memory_usage" in stats:
            mu = stats["memory_usage"]
            report.append("MEMORY USAGE:")
            report.append(f"  Min: {mu['min']} bytes")
            report.append(f"  Max: {mu['max']} bytes")
            report.append(f"  Average: {mu['avg']:.2f} bytes")
            report.append(f"  Total: {mu['total']} bytes")
            report.append("")
        
        if "cpu_usage" in stats:
            cu = stats["cpu_usage"]
            report.append("CPU USAGE:")
            report.append(f"  Min: {cu['min']:.2f}%")
            report.append(f"  Max: {cu['max']:.2f}%")
            report.append(f"  Average: {cu['avg']:.2f}%")
        
        return "\n".join(report)

class BenchmarkRunner:
    """Runner para benchmarks de rendimiento"""
    
    def __init__(self):
        self.results: Dict[str, List[float]] = {}
    
    def benchmark(self, name: str, func: Callable, *args, iterations: int = 1000, **kwargs) -> Dict[str, float]:
        """Ejecutar benchmark de función"""
        times = []
        
        for _ in range(iterations):
            start_time = time.perf_counter()
            func(*args, **kwargs)
            end_time = time.perf_counter()
            times.append(end_time - start_time)
        
        # Calcular estadísticas
        times.sort()
        min_time = times[0]
        max_time = times[-1]
        avg_time = sum(times) / len(times)
        median_time = times[len(times) // 2]
        
        # Percentiles
        p95 = times[int(0.95 * len(times))]
        p99 = times[int(0.99 * len(times))]
        
        result = {
            "min": min_time,
            "max": max_time,
            "avg": avg_time,
            "median": median_time,
            "p95": p95,
            "p99": p99,
            "iterations": iterations
        }
        
        self.results[name] = times
        return result
    
    def compare_implementations(self, implementations: Dict[str, Callable], *args, iterations: int = 1000, **kwargs) -> Dict[str, Dict[str, float]]:
        """Comparar múltiples implementaciones"""
        comparison = {}
        
        for name, impl in implementations.items():
            result = self.benchmark(name, impl, *args, iterations=iterations, **kwargs)
            comparison[name] = result
        
        return comparison
    
    def generate_comparison_report(self, comparison: Dict[str, Dict[str, float]]) -> str:
        """Generar reporte de comparación"""
        report = []
        report.append("=" * 60)
        report.append("BENCHMARK COMPARISON REPORT")
        report.append("=" * 60)
        
        # Encabezados
        headers = ["Implementation", "Min (s)", "Avg (s)", "Median (s)", "P95 (s)", "P99 (s)"]
        report.append(f"{'Implementation':<20} {'Min (s)':<10} {'Avg (s)':<10} {'Median (s)':<12} {'P95 (s)':<10} {'P99 (s)':<10}")
        report.append("-" * 72)
        
        # Datos
        for name, result in comparison.items():
            report.append(
                f"{name:<20} {result['min']:<10.6f} {result['avg']:<10.6f} "
                f"{result['median']:<12.6f} {result['p95']:<10.6f} {result['p99']:<10.6f}"
            )
        
        # Análisis
        report.append("")
        report.append("ANALYSIS:")
        
        if len(comparison) > 1:
            fastest = min(comparison.items(), key=lambda x: x[1]['avg'])
            slowest = max(comparison.items(), key=lambda x: x[1]['avg'])
            
            speedup = slowest[1]['avg'] / fastest[1]['avg']
            report.append(f"  Fastest: {fastest[0]} ({fastest[1]['avg']:.6f}s)")
            report.append(f"  Slowest: {slowest[0]} ({slowest[1]['avg']:.6f}s)")
            report.append(f"  Speedup: {fastest[0]} is {speedup:.2f}x faster than {slowest[0]}")
        
        return "\n".join(report)

# Ejemplo de uso
profiler = PerformanceProfiler()
benchmark_runner = BenchmarkRunner()

@profiler.profile_function
def fibonacci_recursive(n: int) -> int:
    """Implementación recursiva de Fibonacci"""
    if n <= 1:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)

@profiler.profile_function
def fibonacci_iterative(n: int) -> int:
    """Implementación iterativa de Fibonacci"""
    if n <= 1:
        return n
    
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

@profiler.profile_function
def fibonacci_memoized(n: int, memo: Dict[int, int] = None) -> int:
    """Implementación memoizada de Fibonacci"""
    if memo is None:
        memo = {}
    
    if n in memo:
        return memo[n]
    
    if n <= 1:
        return n
    
    memo[n] = fibonacci_memoized(n - 1, memo) + fibonacci_memoized(n - 2, memo)
    return memo[n]

# Ejecutar benchmarks
def run_benchmarks():
    print("Running Fibonacci benchmarks...")
    
    implementations = {
        "Recursive": lambda: fibonacci_recursive(20),
        "Iterative": lambda: fibonacci_iterative(20),
        "Memoized": lambda: fibonacci_memoized(20)
    }
    
    comparison = benchmark_runner.compare_implementations(implementations, iterations=100)
    
    # Generar reportes
    print("\n" + benchmark_runner.generate_comparison_report(comparison))
    print("\n" + profiler.generate_report())

if __name__ == "__main__":
    run_benchmarks()
```

## 2. Optimización de Algoritmos y Estructuras de Datos

### Optimized Data Structures
```python
# performance/optimized_structures.py
from typing import Dict, List, Any, Optional, Tuple
import heapq
from collections import defaultdict, deque
import time
import random

class OptimizedCache:
    """Caché optimizado con LRU y TTL"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 300):
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.cache: Dict[str, Tuple[Any, float, float]] = {}  # key -> (value, expiry, access_time)
        self.access_order: deque = deque()
    
    def get(self, key: str) -> Optional[Any]:
        """Obtener valor del caché"""
        if key not in self.cache:
            return None
        
        value, expiry, _ = self.cache[key]
        
        # Verificar TTL
        if time.time() > expiry:
            del self.cache[key]
            self.access_order.remove(key)
            return None
        
        # Actualizar orden de acceso
        self.access_order.remove(key)
        self.access_order.append(key)
        
        # Actualizar tiempo de acceso
        self.cache[key] = (value, expiry, time.time())
        
        return value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Establecer valor en caché"""
        if ttl is None:
            ttl = self.default_ttl
        
        expiry = time.time() + ttl
        access_time = time.time()
        
        # Si la clave ya existe, remover del orden de acceso
        if key in self.cache:
            self.access_order.remove(key)
        
        # Si el caché está lleno, remover el elemento menos usado
        if len(self.cache) >= self.max_size:
            oldest_key = self.access_order.popleft()
            del self.cache[oldest_key]
        
        # Agregar nuevo elemento
        self.cache[key] = (value, expiry, access_time)
        self.access_order.append(key)
    
    def cleanup_expired(self) -> int:
        """Limpiar elementos expirados"""
        current_time = time.time()
        expired_keys = []
        
        for key, (_, expiry, _) in self.cache.items():
            if current_time > expiry:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.cache[key]
            self.access_order.remove(key)
        
        return len(expired_keys)

class OptimizedPriorityQueue:
    """Cola de prioridad optimizada"""
    
    def __init__(self):
        self.heap: List[Tuple[float, int, Any]] = []
        self.counter = 0  # Para mantener orden estable en elementos con misma prioridad
    
    def push(self, priority: float, item: Any) -> None:
        """Agregar elemento a la cola"""
        heapq.heappush(self.heap, (priority, self.counter, item))
        self.counter += 1
    
    def pop(self) -> Any:
        """Remover y retornar elemento de mayor prioridad"""
        if not self.heap:
            raise IndexError("Priority queue is empty")
        
        _, _, item = heapq.heappop(self.heap)
        return item
    
    def peek(self) -> Any:
        """Ver elemento de mayor prioridad sin removerlo"""
        if not self.heap:
            raise IndexError("Priority queue is empty")
        
        return self.heap[0][2]
    
    def __len__(self) -> int:
        return len(self.heap)
    
    def __bool__(self) -> bool:
        return bool(self.heap)

class OptimizedGraph:
    """Grafo optimizado para operaciones frecuentes"""
    
    def __init__(self):
        self.adjacency_list: Dict[int, List[Tuple[int, float]]] = defaultdict(list)
        self.edge_weights: Dict[Tuple[int, int], float] = {}
        self.vertices: set = set()
    
    def add_vertex(self, vertex: int) -> None:
        """Agregar vértice al grafo"""
        self.vertices.add(vertex)
    
    def add_edge(self, from_vertex: int, to_vertex: int, weight: float) -> None:
        """Agregar arista al grafo"""
        self.adjacency_list[from_vertex].append((to_vertex, weight))
        self.edge_weights[(from_vertex, to_vertex)] = weight
        self.vertices.add(from_vertex)
        self.vertices.add(to_vertex)
    
    def get_neighbors(self, vertex: int) -> List[Tuple[int, float]]:
        """Obtener vecinos de un vértice"""
        return self.adjacency_list[vertex]
    
    def get_edge_weight(self, from_vertex: int, to_vertex: int) -> Optional[float]:
        """Obtener peso de una arista"""
        return self.edge_weights.get((from_vertex, to_vertex))
    
    def dijkstra_shortest_path(self, start: int, end: int) -> Tuple[List[int], float]:
        """Algoritmo de Dijkstra optimizado"""
        if start not in self.vertices or end not in self.vertices:
            raise ValueError("Start or end vertex not in graph")
        
        distances = {vertex: float('infinity') for vertex in self.vertices}
        distances[start] = 0
        previous = {vertex: None for vertex in self.vertices}
        
        pq = OptimizedPriorityQueue()
        pq.push(0, start)
        
        while pq:
            current_distance, current_vertex = pq.pop()
            
            if current_vertex == end:
                break
            
            if current_distance > distances[current_vertex]:
                continue
            
            for neighbor, weight in self.get_neighbors(current_vertex):
                distance = current_distance + weight
                
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current_vertex
                    pq.push(distance, neighbor)
        
        # Reconstruir camino
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous[current]
        
        path.reverse()
        return path, distances[end]

# Ejemplo de uso
def demo_optimized_structures():
    print("=" * 50)
    print("OPTIMIZED DATA STRUCTURES DEMO")
    print("=" * 50)
    
    # 1. Caché optimizado
    print("\n1. Optimized Cache:")
    cache = OptimizedCache(max_size=5, default_ttl=10)
    
    for i in range(10):
        cache.set(f"key_{i}", f"value_{i}", ttl=5)
    
    print(f"Cache size: {len(cache.cache)}")
    print(f"Cache hit: {cache.get('key_5')}")
    print(f"Cache miss: {cache.get('key_15')}")
    
    # 2. Cola de prioridad optimizada
    print("\n2. Optimized Priority Queue:")
    pq = OptimizedPriorityQueue()
    
    priorities = [3.5, 1.2, 4.8, 2.1, 1.8]
    for i, priority in enumerate(priorities):
        pq.push(priority, f"item_{i}")
    
    print("Popping items in priority order:")
    while pq:
        item = pq.pop()
        print(f"  {item}")
    
    # 3. Grafo optimizado
    print("\n3. Optimized Graph:")
    graph = OptimizedGraph()
    
    # Agregar vértices y aristas
    edges = [(0, 1, 4), (0, 2, 2), (1, 2, 1), (1, 3, 5), (2, 3, 8), (2, 4, 10), (3, 4, 2)]
    
    for from_v, to_v, weight in edges:
        graph.add_edge(from_v, to_v, weight)
    
    print(f"Graph vertices: {len(graph.vertices)}")
    print(f"Graph edges: {len(graph.edge_weights)}")
    
    # Encontrar camino más corto
    try:
        path, distance = graph.dijkstra_shortest_path(0, 4)
        print(f"Shortest path from 0 to 4: {path}")
        print(f"Distance: {distance}")
    except ValueError as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    demo_optimized_structures()
```

## 3. Gestión de Memoria y Garbage Collection

### Memory Manager
```python
# performance/memory_manager.py
import gc
import psutil
import tracemalloc
import weakref
from typing import Dict, List, Any, Optional, Callable
import time
import threading
from contextlib import contextmanager

class MemoryManager:
    """Gestor de memoria avanzado"""
    
    def __init__(self):
        self.process = psutil.Process()
        self.memory_threshold = 0.8  # 80% del uso de memoria
        self.gc_threshold = 1000  # Número de objetos para forzar GC
        self.object_count = 0
        self.monitoring = False
        self.monitor_thread = None
        
        # Configurar tracemalloc
        tracemalloc.start()
    
    def get_memory_info(self) -> Dict[str, Any]:
        """Obtener información de memoria del proceso"""
        memory_info = self.process.memory_info()
        memory_percent = self.process.memory_percent()
        
        return {
            "rss": memory_info.rss,  # Resident Set Size
            "vms": memory_info.vms,  # Virtual Memory Size
            "percent": memory_percent,
            "available": psutil.virtual_memory().available
        }
    
    def check_memory_pressure(self) -> bool:
        """Verificar si hay presión de memoria"""
        memory_info = self.get_memory_info()
        return memory_info["percent"] > self.memory_threshold
    
    def force_garbage_collection(self) -> Dict[str, Any]:
        """Forzar garbage collection"""
        # Obtener estadísticas antes del GC
        before_stats = gc.get_stats()
        before_memory = self.get_memory_info()
        
        # Ejecutar GC
        collected = gc.collect()
        
        # Obtener estadísticas después del GC
        after_stats = gc.get_stats()
        after_memory = self.get_memory_info()
        
        return {
            "objects_collected": collected,
            "memory_freed": before_memory["rss"] - after_memory["rss"],
            "before_stats": before_stats,
            "after_stats": after_stats
        }
    
    def optimize_memory(self) -> Dict[str, Any]:
        """Optimizar uso de memoria"""
        optimizations = {}
        
        # 1. Verificar presión de memoria
        if self.check_memory_pressure():
            optimizations["memory_pressure"] = True
            
            # 2. Forzar garbage collection
            gc_result = self.force_garbage_collection()
            optimizations["garbage_collection"] = gc_result
            
            # 3. Ajustar umbrales de GC
            gc.set_threshold(100, 5, 5)  # Más agresivo
            optimizations["gc_thresholds_adjusted"] = True
        
        # 4. Limpiar referencias débiles
        weakref.ref.__del__ = lambda x: None  # Evitar warnings
        optimizations["weakrefs_cleaned"] = True
        
        return optimizations
    
    def start_memory_monitoring(self, interval: float = 1.0):
        """Iniciar monitoreo de memoria en background"""
        if self.monitoring:
            return
        
        self.monitoring = True
        
        def monitor_loop():
            while self.monitoring:
                try:
                    memory_info = self.get_memory_info()
                    
                    if self.check_memory_pressure():
                        print(f"WARNING: High memory usage: {memory_info['percent']:.1f}%")
                        self.optimize_memory()
                    
                    time.sleep(interval)
                except Exception as e:
                    print(f"Memory monitoring error: {e}")
                    break
        
        self.monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def stop_memory_monitoring(self):
        """Detener monitoreo de memoria"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
    
    @contextmanager
    def memory_context(self, max_memory_mb: Optional[int] = None):
        """Contexto para controlar uso de memoria"""
        start_memory = self.get_memory_info()
        
        try:
            yield
        finally:
            end_memory = self.get_memory_info()
            memory_used = end_memory["rss"] - start_memory["rss"]
            
            if max_memory_mb and memory_used > max_memory_mb * 1024 * 1024:
                print(f"WARNING: Memory usage exceeded limit: {memory_used / 1024 / 1024:.2f}MB")
                self.force_garbage_collection()

class ObjectPool:
    """Pool de objetos para reutilización"""
    
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.available_objects: List[Any] = []
        self.in_use_objects: set = set()
        self.lock = threading.Lock()
    
    def acquire(self) -> Any:
        """Adquirir objeto del pool"""
        with self.lock:
            if self.available_objects:
                obj = self.available_objects.pop()
            else:
                obj = self._create_object()
            
            self.in_use_objects.add(obj)
            return obj
    
    def release(self, obj: Any) -> None:
        """Liberar objeto al pool"""
        with self.lock:
            if obj in self.in_use_objects:
                self.in_use_objects.remove(obj)
                
                if len(self.available_objects) < self.max_size:
                    self._reset_object(obj)
                    self.available_objects.append(obj)
    
    def _create_object(self) -> Any:
        """Crear nuevo objeto"""
        return {"id": id(self), "data": None}
    
    def _reset_object(self, obj: Any) -> None:
        """Resetear objeto para reutilización"""
        obj["data"] = None
    
    def get_stats(self) -> Dict[str, int]:
        """Obtener estadísticas del pool"""
        return {
            "available": len(self.available_objects),
            "in_use": len(self.in_use_objects),
            "total": len(self.available_objects) + len(self.in_use_objects)
        }

# Ejemplo de uso
def demo_memory_management():
    print("=" * 50)
    print("MEMORY MANAGEMENT DEMO")
    print("=" * 50)
    
    # 1. Memory Manager
    print("\n1. Memory Manager:")
    memory_manager = MemoryManager()
    
    memory_info = memory_manager.get_memory_info()
    print(f"Current memory usage: {memory_info['percent']:.1f}%")
    print(f"RSS: {memory_info['rss'] / 1024 / 1024:.2f}MB")
    
    # 2. Object Pool
    print("\n2. Object Pool:")
    object_pool = ObjectPool(max_size=5)
    
    # Adquirir objetos
    objects = []
    for i in range(3):
        obj = object_pool.acquire()
        obj["data"] = f"data_{i}"
        objects.append(obj)
        print(f"Acquired object: {obj}")
    
    # Estadísticas del pool
    stats = object_pool.get_stats()
    print(f"Pool stats: {stats}")
    
    # Liberar objetos
    for obj in objects:
        object_pool.release(obj)
        print(f"Released object: {obj}")
    
    # Estadísticas finales
    final_stats = object_pool.get_stats()
    print(f"Final pool stats: {final_stats}")
    
    # 3. Memory Context
    print("\n3. Memory Context:")
    with memory_manager.memory_context(max_memory_mb=100):
        # Simular uso de memoria
        large_list = [i for i in range(1000000)]
        print(f"Created list with {len(large_list)} elements")
        del large_list  # Liberar memoria
    
    # 4. Garbage Collection
    print("\n4. Garbage Collection:")
    gc_result = memory_manager.force_garbage_collection()
    print(f"Objects collected: {gc_result['objects_collected']}")
    print(f"Memory freed: {gc_result['memory_freed'] / 1024 / 1024:.2f}MB")

if __name__ == "__main__":
    demo_memory_management()
```

## 4. Ejercicios Prácticos

### Ejercicio 1: Sistema de Optimización Completo
```python
# ejercicio_optimization_system.py
import asyncio
import time
import random
from typing import List, Dict, Any
import json

class OptimizationSystem:
    def __init__(self):
        self.profiler = PerformanceProfiler()
        self.benchmark_runner = BenchmarkRunner()
        self.memory_manager = MemoryManager()
        self.cache = OptimizedCache(max_size=1000)
        
        # Iniciar monitoreo de memoria
        self.memory_manager.start_memory_monitoring(interval=0.5)
    
    def optimize_algorithm(self, algorithm_name: str, data: List[int]) -> Dict[str, Any]:
        """Optimizar algoritmo específico"""
        print(f"Optimizing {algorithm_name}...")
        
        # Benchmark de implementación original
        def original_sort():
            return sorted(data)
        
        def optimized_sort():
            # Implementación optimizada
            if len(data) < 50:
                return sorted(data)  # Para listas pequeñas, usar sorted nativo
            else:
                # Para listas grandes, usar quicksort optimizado
                return self._quick_sort_optimized(data.copy())
        
        # Comparar implementaciones
        implementations = {
            "Original": original_sort,
            "Optimized": optimized_sort
        }
        
        comparison = self.benchmark_runner.compare_implementations(
            implementations, iterations=100
        )
        
        # Aplicar optimizaciones de memoria si es necesario
        if self.memory_manager.check_memory_pressure():
            print("Memory pressure detected, applying optimizations...")
            optimizations = self.memory_manager.optimize_memory()
            comparison["memory_optimizations"] = optimizations
        
        return comparison
    
    def _quick_sort_optimized(self, arr: List[int]) -> List[int]:
        """Quicksort optimizado"""
        if len(arr) <= 1:
            return arr
        
        # Usar mediana de tres para pivot
        pivot = self._median_of_three(arr)
        left, middle, right = [], [], []
        
        for x in arr:
            if x < pivot:
                left.append(x)
            elif x == pivot:
                middle.append(x)
            else:
                right.append(x)
        
        return self._quick_sort_optimized(left) + middle + self._quick_sort_optimized(right)
    
    def _median_of_three(self, arr: List[int]) -> int:
        """Calcular mediana de tres elementos"""
        if len(arr) < 3:
            return arr[0] if arr else 0
        
        first, mid, last = arr[0], arr[len(arr)//2], arr[-1]
        return sorted([first, mid, last])[1]
    
    def run_optimization_demo(self):
        """Ejecutar demostración de optimización"""
        print("="*50)
        print("OPTIMIZATION SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Generar datos de prueba
        print("\n1. Generating test data...")
        small_data = [random.randint(1, 1000) for _ in range(100)]
        medium_data = [random.randint(1, 10000) for _ in range(1000)]
        large_data = [random.randint(1, 100000) for _ in range(10000)]
        
        datasets = {
            "Small (100 elements)": small_data,
            "Medium (1K elements)": medium_data,
            "Large (10K elements)": large_data
        }
        
        # 2. Optimizar cada dataset
        print("\n2. Running optimizations...")
        results = {}
        
        for name, data in datasets.items():
            print(f"\nOptimizing {name}...")
            result = self.optimize_algorithm(f"sort_{name.lower()}", data)
            results[name] = result
            
            # Mostrar comparación
            print(benchmark_runner.generate_comparison_report(result))
        
        # 3. Análisis de rendimiento
        print("\n3. Performance Analysis:")
        for name, result in results.items():
            if "Optimized" in result and "Original" in result:
                speedup = result["Original"]["avg"] / result["Optimized"]["avg"]
                print(f"{name}: {speedup:.2f}x speedup with optimization")
        
        # 4. Estadísticas de memoria
        print("\n4. Memory Statistics:")
        memory_info = memory_manager.get_memory_info()
        print(f"Final memory usage: {memory_info['percent']:.1f}%")
        print(f"RSS: {memory_info['rss'] / 1024 / 1024:.2f}MB")
        
        # 5. Generar reporte final
        print("\n5. Final Report:")
        print(profiler.generate_report())
        
        print("\nOptimization demonstration completed!")
    
    def cleanup(self):
        """Limpiar recursos"""
        memory_manager.stop_memory_monitoring()

def main():
    optimization_system = OptimizationSystem()
    
    try:
        optimization_system.run_optimization_demo()
    finally:
        optimization_system.cleanup()

if __name__ == "__main__":
    main()
```

## Resumen de la Clase

En esta clase hemos cubierto Optimización de Rendimiento Avanzada:

### Conceptos Clave:
1. **Profiling y Benchmarking**: Medición precisa de rendimiento
2. **Estructuras de Datos Optimizadas**: Caché LRU, colas de prioridad, grafos
3. **Gestión de Memoria**: Control de GC, pools de objetos, monitoreo
4. **Algoritmos Optimizados**: Quicksort mejorado, búsqueda de caminos
5. **Sistema de Optimización**: Integración de todas las técnicas

### Habilidades Desarrolladas:
- Implementar profiling avanzado
- Optimizar estructuras de datos
- Gestionar memoria eficientemente
- Crear algoritmos optimizados
- Integrar técnicas de optimización

### Próximos Pasos:
En la siguiente clase exploraremos Bases de Datos Distribuidas.

---

**Navegación:**
- [← Clase 1: Arquitecturas de Alta Escalabilidad](clase_1_arquitecturas_alta_escalabilidad.md)
- [Clase 3: Bases de Datos Distribuidas →](clase_3_bases_datos_distribuidas.md)
