# Clase 7: Optimización y Rendimiento

## Descripción

La optimización del rendimiento es crucial para crear aplicaciones Python eficientes. En esta clase aprenderás técnicas de profiling, optimización de algoritmos, gestión eficiente de memoria y estrategias de cache para mejorar significativamente el rendimiento de tu código.

## Objetivos

- Comprender técnicas de profiling y benchmarking
- Optimizar algoritmos y estructuras de datos
- Gestionar memoria de manera eficiente
- Implementar estrategias de cache
- Aplicar optimizaciones en casos prácticos

## Contenido Teórico

### 1. Profiling y Benchmarking

Herramientas para medir el rendimiento:

```python
import time
import cProfile
import pstats
import tracemalloc
from functools import wraps

def medir_tiempo(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        inicio = time.time()
        resultado = func(*args, **kwargs)
        tiempo_total = time.time() - inicio
        print(f"{func.__name__} tomó {tiempo_total:.6f} segundos")
        return resultado
    return wrapper

def medir_memoria(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        tracemalloc.start()
        resultado = func(*args, **kwargs)
        memoria_actual, memoria_pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        print(f"{func.__name__} - Memoria actual: {memoria_actual / 1024:.2f} KB")
        print(f"{func.__name__} - Memoria pico: {memoria_pico / 1024:.2f} KB")
        return resultado
    return wrapper

def profile_function(func):
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        resultado = func(*args, **kwargs)
        profiler.disable()
        
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(10)  # Top 10 funciones
        
        return resultado
    return wrapper

# Ejemplo de uso
@medir_tiempo
@medir_memoria
def funcion_costosa():
    return sum(i**2 for i in range(100000))

# Ejecutar con profiling
resultado = profile_function(funcion_costosa)()
```

### 2. Optimización de Algoritmos

Mejoras en la complejidad temporal y espacial:

```python
# Algoritmo no optimizado - O(n²)
def buscar_duplicados_no_optimizado(lista):
    duplicados = []
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] == lista[j] and lista[i] not in duplicados:
                duplicados.append(lista[i])
    return duplicados

# Algoritmo optimizado - O(n)
def buscar_duplicados_optimizado(lista):
    vistos = set()
    duplicados = set()
    
    for elemento in lista:
        if elemento in vistos:
            duplicados.add(elemento)
        else:
            vistos.add(elemento)
    
    return list(duplicados)

# Comparar rendimiento
import random

# Generar lista de prueba
lista_prueba = [random.randint(1, 1000) for _ in range(10000)]

print("=== Comparación de algoritmos ===")

# Medir algoritmo no optimizado
inicio = time.time()
dups1 = buscar_duplicados_no_optimizado(lista_prueba)
tiempo1 = time.time() - inicio

# Medir algoritmo optimizado
inicio = time.time()
dups2 = buscar_duplicados_optimizado(lista_prueba)
tiempo2 = time.time() - inicio

print(f"Algoritmo no optimizado: {tiempo1:.4f}s")
print(f"Algoritmo optimizado: {tiempo2:.4f}s")
print(f"Mejora: {tiempo1/tiempo2:.1f}x más rápido")
```

### 3. Uso Eficiente de Memoria

Técnicas para reducir el consumo de memoria:

```python
import sys
from array import array

class OptimizadorMemoria:
    @staticmethod
    def usar_array_en_lugar_de_lista(numeros):
        """Usar array para números en lugar de list para ahorrar memoria"""
        # Lista normal
        lista_numeros = list(numeros)
        memoria_lista = sys.getsizeof(lista_numeros)
        
        # Array optimizado
        array_numeros = array('i', numeros)  # 'i' = signed int
        memoria_array = sys.getsizeof(array_numeros)
        
        print(f"Memoria lista: {memoria_lista} bytes")
        print(f"Memoria array: {memoria_array} bytes")
        print(f"Ahorro: {memoria_lista - memoria_array} bytes")
        
        return array_numeros
    
    @staticmethod
    def usar_generadores_en_lugar_de_listas(n):
        """Generar números sin almacenarlos en memoria"""
        # Lista completa en memoria
        lista_completa = [i**2 for i in range(n)]
        memoria_lista = sys.getsizeof(lista_completa)
        
        # Generador (solo en memoria cuando se itera)
        generador = (i**2 for i in range(n))
        memoria_generador = sys.getsizeof(generador)
        
        print(f"Memoria lista: {memoria_lista} bytes")
        print(f"Memoria generador: {memoria_generador} bytes")
        print(f"Ahorro: {memoria_lista - memoria_generador} bytes")
        
        return generador
    
    @staticmethod
    def usar_slots_en_clases():
        """Usar __slots__ para reducir memoria en clases con muchos atributos"""
        class ClaseNormal:
            def __init__(self, x, y, z):
                self.x = x
                self.y = y
                self.z = z
        
        class ClaseConSlots:
            __slots__ = ['x', 'y', 'z']
            
            def __init__(self, x, y, z):
                self.x = x
                self.y = y
                self.z = z
        
        # Crear muchas instancias
        objetos_normales = [ClaseNormal(i, i+1, i+2) for i in range(1000)]
        objetos_con_slots = [ClaseConSlots(i, i+1, i+2) for i in range(1000)]
        
        memoria_normales = sum(sys.getsizeof(obj) for obj in objetos_normales)
        memoria_slots = sum(sys.getsizeof(obj) for obj in objetos_con_slots)
        
        print(f"Memoria objetos normales: {memoria_normales} bytes")
        print(f"Memoria objetos con slots: {memoria_slots} bytes")
        print(f"Ahorro: {memoria_normales - memoria_slots} bytes")

# Uso
optimizador = OptimizadorMemoria()

# Probar optimizaciones
numeros = range(10000)
array_optimizado = optimizador.usar_array_en_lugar_de_lista(numeros)

generador = optimizador.usar_generadores_en_lugar_de_listas(10000)

optimizador.usar_slots_en_clases()
```

### 4. Técnicas de Cache

Implementar diferentes estrategias de cache:

```python
import time
from functools import lru_cache
from collections import OrderedDict

class CacheLRU:
    def __init__(self, capacidad_maxima):
        self.capacidad = capacidad_maxima
        self.cache = OrderedDict()
    
    def obtener(self, clave):
        if clave in self.cache:
            # Mover al final (más reciente)
            self.cache.move_to_end(clave)
            return self.cache[clave]
        return None
    
    def establecer(self, clave, valor):
        if clave in self.cache:
            # Mover al final
            self.cache.move_to_end(clave)
        else:
            # Verificar capacidad
            if len(self.cache) >= self.capacidad:
                # Eliminar el elemento más antiguo
                self.cache.popitem(last=False)
        
        self.cache[clave] = valor
    
    def estadisticas(self):
        return {
            'capacidad': self.capacidad,
            'elementos_actuales': len(self.cache),
            'claves': list(self.cache.keys())
        }

class CacheConTTL:
    def __init__(self):
        self.cache = {}
    
    def establecer(self, clave, valor, ttl_segundos):
        tiempo_expiracion = time.time() + ttl_segundos
        self.cache[clave] = (valor, tiempo_expiracion)
    
    def obtener(self, clave):
        if clave in self.cache:
            valor, tiempo_expiracion = self.cache[clave]
            if time.time() < tiempo_expiracion:
                return valor
            else:
                # Expiró, eliminar
                del self.cache[clave]
        return None
    
    def limpiar_expirados(self):
        tiempo_actual = time.time()
        claves_expiradas = [
            clave for clave, (_, tiempo_expiracion) in self.cache.items()
            if tiempo_actual >= tiempo_expiracion
        ]
        
        for clave in claves_expiradas:
            del self.cache[clave]
        
        return len(claves_expiradas)

# Ejemplo de uso con decorador lru_cache
@lru_cache(maxsize=128)
def fibonacci_cache(n):
    if n <= 1:
        return n
    return fibonacci_cache(n-1) + fibonacci_cache(n-2)

# Cache personalizado
cache_lru = CacheLRU(5)
cache_ttl = CacheConTTL()

# Probar cache LRU
for i in range(10):
    cache_lru.establecer(f"clave_{i}", f"valor_{i}")

print("Cache LRU:", cache_lru.estadisticas())

# Probar cache TTL
cache_ttl.establecer("temporal", "valor_temporal", 2)
print("Valor temporal:", cache_ttl.obtener("temporal"))

time.sleep(3)
print("Valor después de expirar:", cache_ttl.obtener("temporal"))
```

### 5. Optimización de Estructuras de Datos

Elegir la estructura de datos más eficiente:

```python
from collections import defaultdict, deque, Counter
import heapq

class OptimizadorEstructuras:
    @staticmethod
    def comparar_busqueda():
        """Comparar tiempo de búsqueda en diferentes estructuras"""
        elementos = list(range(100000))
        
        # Lista (búsqueda O(n))
        inicio = time.time()
        encontrado_lista = 99999 in elementos
        tiempo_lista = time.time() - inicio
        
        # Set (búsqueda O(1))
        conjunto = set(elementos)
        inicio = time.time()
        encontrado_set = 99999 in conjunto
        tiempo_set = time.time() - inicio
        
        # Diccionario (búsqueda O(1))
        diccionario = {i: i for i in elementos}
        inicio = time.time()
        encontrado_dict = 99999 in diccionario
        tiempo_dict = time.time() - inicio
        
        print(f"Búsqueda en lista: {tiempo_lista:.6f}s")
        print(f"Búsqueda en set: {tiempo_set:.6f}s")
        print(f"Búsqueda en dict: {tiempo_dict:.6f}s")
    
    @staticmethod
    def optimizar_conteo():
        """Usar Counter para conteos eficientes"""
        # Método manual
        texto = "hola mundo hola python mundo hola"
        palabras = texto.split()
        
        inicio = time.time()
        conteo_manual = {}
        for palabra in palabras:
            conteo_manual[palabra] = conteo_manual.get(palabra, 0) + 1
        tiempo_manual = time.time() - inicio
        
        # Usar Counter
        inicio = time.time()
        conteo_counter = Counter(palabras)
        tiempo_counter = time.time() - inicio
        
        print(f"Conteo manual: {tiempo_manual:.6f}s")
        print(f"Conteo con Counter: {tiempo_counter:.6f}s")
        print(f"Resultado manual: {conteo_manual}")
        print(f"Resultado Counter: {dict(conteo_counter)}")
    
    @staticmethod
    def optimizar_cola_prioridad():
        """Usar heapq para colas de prioridad eficientes"""
        # Lista ordenada (ineficiente)
        numeros = [5, 2, 8, 1, 9, 3]
        
        inicio = time.time()
        lista_ordenada = sorted(numeros)
        tiempo_lista = time.time() - inicio
        
        # Heap (eficiente)
        inicio = time.time()
        heapq.heapify(numeros)
        tiempo_heap = time.time() - inicio
        
        print(f"Ordenar lista: {tiempo_lista:.6f}s")
        print(f"Crear heap: {tiempo_heap:.6f}s")
        print(f"Heap resultante: {numeros}")
        
        # Obtener elementos en orden de prioridad
        elementos_ordenados = []
        while numeros:
            elementos_ordenados.append(heapq.heappop(numeros))
        
        print(f"Elementos en orden: {elementos_ordenados}")

# Uso
optimizador_estructuras = OptimizadorEstructuras()
optimizador_estructuras.comparar_busqueda()
optimizador_estructuras.optimizar_conteo()
optimizador_estructuras.optimizar_cola_prioridad()
```

## Ejercicios Prácticos

### Ejercicio 1: Optimizador de Consultas de Base de Datos

Implementa un sistema de cache para consultas de base de datos:

```python
import hashlib
import json
import time

class CacheConsultasDB:
    def __init__(self, capacidad_maxima=100, ttl_segundos=300):
        self.capacidad = capacidad_maxima
        self.ttl = ttl_segundos
        self.cache = {}
        self.consultas_ejecutadas = 0
        self.cache_hits = 0
    
    def _generar_clave(self, consulta, parametros):
        """Generar clave única para la consulta"""
        consulta_completa = json.dumps([consulta, parametros], sort_keys=True)
        return hashlib.md5(consulta_completa.encode()).hexdigest()
    
    def ejecutar_consulta(self, consulta, parametros=None):
        clave = self._generar_clave(consulta, parametros)
        self.consultas_ejecutadas += 1
        
        # Verificar cache
        if clave in self.cache:
            resultado, timestamp = self.cache[clave]
            if time.time() - timestamp < self.ttl:
                self.cache_hits += 1
                print(f"✅ Cache hit para: {consulta[:50]}...")
                return resultado
            else:
                # Expiró, eliminar
                del self.cache[clave]
        
        # Ejecutar consulta (simulada)
        print(f"🔄 Ejecutando consulta: {consulta[:50]}...")
        time.sleep(0.1)  # Simular tiempo de consulta
        
        # Simular resultado
        resultado = f"Resultado de: {consulta[:30]} con parámetros {parametros}"
        
        # Guardar en cache
        self._guardar_en_cache(clave, resultado)
        
        return resultado
    
    def _guardar_en_cache(self, clave, resultado):
        # Verificar capacidad
        if len(self.cache) >= self.capacidad:
            # Eliminar elemento más antiguo
            clave_antigua = min(self.cache.keys(), 
                              key=lambda k: self.cache[k][1])
            del self.cache[clave_antigua]
        
        self.cache[clave] = (resultado, time.time())
    
    def estadisticas(self):
        hit_rate = (self.cache_hits / self.consultas_ejecutadas * 100) if self.consultas_ejecutadas > 0 else 0
        
        return {
            'consultas_ejecutadas': self.consultas_ejecutadas,
            'cache_hits': self.cache_hits,
            'hit_rate': f"{hit_rate:.1f}%",
            'elementos_en_cache': len(self.cache),
            'capacidad_cache': self.capacidad
        }

# Uso
cache_db = CacheConsultasDB(capacidad_maxima=5, ttl_segundos=2)

# Ejecutar consultas repetidas
consultas = [
    ("SELECT * FROM usuarios WHERE edad > ?", [18]),
    ("SELECT * FROM productos WHERE categoria = ?", ["electronica"]),
    ("SELECT * FROM usuarios WHERE edad > ?", [18]),  # Repetida
    ("SELECT * FROM pedidos WHERE fecha > ?", ["2024-01-01"]),
    ("SELECT * FROM productos WHERE categoria = ?", ["electronica"]),  # Repetida
    ("SELECT * FROM usuarios WHERE edad > ?", [18]),  # Repetida
]

for i, (consulta, parametros) in enumerate(consultas):
    print(f"\n--- Consulta {i+1} ---")
    resultado = cache_db.ejecutar_consulta(consulta, parametros)
    print(f"Resultado: {resultado}")

print(f"\n📊 Estadísticas del cache:")
for clave, valor in cache_db.estadisticas().items():
    print(f"  {clave}: {valor}")
```

### Ejercicio 2: Optimizador de Procesamiento de Imágenes

Implementa un sistema de cache para procesamiento de imágenes:

```python
from PIL import Image
import io
import hashlib

class CacheImagenes:
    def __init__(self, capacidad_maxima=50):
        self.capacidad = capacidad_maxima
        self.cache = {}
        self.operaciones = 0
        self.cache_hits = 0
    
    def procesar_imagen(self, imagen_bytes, operacion, parametros):
        # Generar clave única
        clave = self._generar_clave(imagen_bytes, operacion, parametros)
        self.operaciones += 1
        
        # Verificar cache
        if clave in self.cache:
            self.cache_hits += 1
            print(f"✅ Cache hit para operación: {operacion}")
            return self.cache[clave]
        
        # Procesar imagen
        print(f"🔄 Procesando imagen con operación: {operacion}")
        resultado = self._aplicar_operacion(imagen_bytes, operacion, parametros)
        
        # Guardar en cache
        self._guardar_en_cache(clave, resultado)
        
        return resultado
    
    def _generar_clave(self, imagen_bytes, operacion, parametros):
        contenido = imagen_bytes + operacion.encode() + str(parametros).encode()
        return hashlib.md5(contenido).hexdigest()
    
    def _aplicar_operacion(self, imagen_bytes, operacion, parametros):
        # Simular procesamiento de imagen
        time.sleep(0.1)
        
        if operacion == "redimensionar":
            return f"Imagen redimensionada a {parametros}"
        elif operacion == "filtro":
            return f"Filtro {parametros} aplicado"
        elif operacion == "rotar":
            return f"Imagen rotada {parametros} grados"
        else:
            return f"Operación {operacion} aplicada"
    
    def _guardar_en_cache(self, clave, resultado):
        if len(self.cache) >= self.capacidad:
            # Eliminar elemento más antiguo
            clave_antigua = next(iter(self.cache))
            del self.cache[clave_antigua]
        
        self.cache[clave] = resultado
    
    def estadisticas(self):
        hit_rate = (self.cache_hits / self.operaciones * 100) if self.operaciones > 0 else 0
        
        return {
            'operaciones': self.operaciones,
            'cache_hits': self.cache_hits,
            'hit_rate': f"{hit_rate:.1f}%",
            'elementos_en_cache': len(self.cache)
        }

# Uso
cache_imagenes = CacheImagenes()

# Simular bytes de imagen
imagen_bytes = b"imagen_simulada_12345"

# Operaciones repetidas
operaciones = [
    ("redimensionar", (800, 600)),
    ("filtro", "blanco_y_negro"),
    ("rotar", 90),
    ("redimensionar", (800, 600)),  # Repetida
    ("filtro", "blanco_y_negro"),   # Repetida
    ("rotar", 180),
]

for i, (operacion, parametros) in enumerate(operaciones):
    print(f"\n--- Operación {i+1} ---")
    resultado = cache_imagenes.procesar_imagen(imagen_bytes, operacion, parametros)
    print(f"Resultado: {resultado}")

print(f"\n📊 Estadísticas del cache de imágenes:")
for clave, valor in cache_imagenes.estadisticas().items():
    print(f"  {clave}: {valor}")
```

### Ejercicio 3: Optimizador de Algoritmos de Búsqueda

Implementa y compara diferentes algoritmos de búsqueda:

```python
import bisect
import numpy as np

class OptimizadorBusqueda:
    def __init__(self):
        self.algoritmos = {
            'lineal': self.busqueda_lineal,
            'binaria': self.busqueda_binaria,
            'interpolacion': self.busqueda_interpolacion,
            'fibonacci': self.busqueda_fibonacci
        }
    
    def busqueda_lineal(self, lista, elemento):
        """Búsqueda lineal O(n)"""
        for i, item in enumerate(lista):
            if item == elemento:
                return i
        return -1
    
    def busqueda_binaria(self, lista, elemento):
        """Búsqueda binaria O(log n)"""
        return bisect.bisect_left(lista, elemento)
    
    def busqueda_interpolacion(self, lista, elemento):
        """Búsqueda por interpolación O(log log n) en casos favorables"""
        if not lista:
            return -1
        
        izquierda, derecha = 0, len(lista) - 1
        
        while izquierda <= derecha and lista[izquierda] <= elemento <= lista[derecha]:
            if izquierda == derecha:
                return izquierda if lista[izquierda] == elemento else -1
            
            # Fórmula de interpolación
            pos = izquierda + int(((elemento - lista[izquierda]) * (derecha - izquierda)) / 
                                 (lista[derecha] - lista[izquierda]))
            
            if lista[pos] == elemento:
                return pos
            elif lista[pos] < elemento:
                izquierda = pos + 1
            else:
                derecha = pos - 1
        
        return -1
    
    def busqueda_fibonacci(self, lista, elemento):
        """Búsqueda de Fibonacci O(log n)"""
        if not lista:
            return -1
        
        # Números de Fibonacci
        fib2 = 0
        fib1 = 1
        fib = fib1 + fib2
        
        # Encontrar el número de Fibonacci más pequeño >= len(lista)
        while fib < len(lista):
            fib2 = fib1
            fib1 = fib
            fib = fib1 + fib2
        
        # Inicializar variables
        offset = -1
        
        while fib > 1:
            # Verificar si fib2 es un índice válido
            i = min(offset + fib2, len(lista) - 1)
            
            if lista[i] < elemento:
                fib = fib1
                fib1 = fib2
                fib2 = fib - fib1
                offset = i
            elif lista[i] > elemento:
                fib = fib2
                fib1 = fib1 - fib2
                fib2 = fib - fib1
            else:
                return i
        
        # Comparar último elemento
        if fib1 and offset + 1 < len(lista) and lista[offset + 1] == elemento:
            return offset + 1
        
        return -1
    
    def comparar_algoritmos(self, lista, elemento_buscar):
        """Comparar rendimiento de todos los algoritmos"""
        print(f"Buscando elemento: {elemento_buscar}")
        print(f"Tamaño de lista: {len(lista)}")
        print("-" * 50)
        
        resultados = {}
        
        for nombre, algoritmo in self.algoritmos.items():
            inicio = time.time()
            resultado = algoritmo(lista, elemento_buscar)
            tiempo = time.time() - inicio
            
            resultados[nombre] = {
                'tiempo': tiempo,
                'resultado': resultado
            }
            
            print(f"{nombre:12}: {tiempo:.6f}s - Posición: {resultado}")
        
        # Encontrar el más rápido
        mas_rapido = min(resultados.items(), key=lambda x: x[1]['tiempo'])
        print(f"\n🏆 Algoritmo más rápido: {mas_rapido[0]} ({mas_rapido[1]['tiempo']:.6f}s)")
        
        return resultados

# Uso
optimizador_busqueda = OptimizadorBusqueda()

# Generar lista ordenada para pruebas
lista_prueba = sorted(np.random.randint(1, 100000, 100000))
elemento_buscar = lista_prueba[50000]  # Elemento en el medio

# Comparar algoritmos
resultados = optimizador_busqueda.comparar_algoritmos(lista_prueba, elemento_buscar)
```

## Proyecto Práctico: Sistema de Cache Inteligente

Crea un sistema de cache que use múltiples estrategias:

```python
import threading
import time
from collections import OrderedDict
from typing import Any, Optional, Callable

class CacheInteligente:
    def __init__(self, estrategia='lru', capacidad=100, ttl=300):
        self.estrategia = estrategia
        self.capacidad = capacidad
        self.ttl = ttl
        self.cache = {}
        self.lock = threading.Lock()
        self.estadisticas = {
            'hits': 0,
            'misses': 0,
            'evicciones': 0
        }
        
        # Inicializar estrategia
        if estrategia == 'lru':
            self.cache = OrderedDict()
        elif estrategia == 'lfu':
            self.cache = {}
            self.frecuencias = {}
    
    def obtener(self, clave: str) -> Optional[Any]:
        with self.lock:
            if clave in self.cache:
                if self.estrategia == 'lru':
                    # Mover al final (más reciente)
                    self.cache.move_to_end(clave)
                
                # Verificar TTL
                valor, timestamp = self.cache[clave]
                if time.time() - timestamp < self.ttl:
                    self.estadisticas['hits'] += 1
                    return valor
                else:
                    # Expiró
                    del self.cache[clave]
            
            self.estadisticas['misses'] += 1
            return None
    
    def establecer(self, clave: str, valor: Any) -> None:
        with self.lock:
            if self.estrategia == 'lru':
                self._establecer_lru(clave, valor)
            elif self.estrategia == 'lfu':
                self._establecer_lfu(clave, valor)
    
    def _establecer_lru(self, clave: str, valor: Any) -> None:
        if clave in self.cache:
            self.cache.move_to_end(clave)
        else:
            if len(self.cache) >= self.capacidad:
                # Eliminar elemento más antiguo
                self.cache.popitem(last=False)
                self.estadisticas['evicciones'] += 1
        
        self.cache[clave] = (valor, time.time())
    
    def _establecer_lfu(self, clave: str, valor: Any) -> None:
        if clave in self.cache:
            # Incrementar frecuencia
            self.frecuencias[clave] += 1
        else:
            if len(self.cache) >= self.capacidad:
                # Eliminar elemento menos frecuente
                clave_menos_frecuente = min(self.frecuencias.keys(), 
                                          key=lambda k: self.frecuencias[k])
                del self.cache[clave_menos_frecuente]
                del self.frecuencias[clave_menos_frecuente]
                self.estadisticas['evicciones'] += 1
            
            self.frecuencias[clave] = 1
        
        self.cache[clave] = (valor, time.time())
    
    def limpiar_expirados(self) -> int:
        """Eliminar elementos expirados y retornar cantidad eliminada"""
        with self.lock:
            tiempo_actual = time.time()
            claves_expiradas = [
                clave for clave, (_, timestamp) in self.cache.items()
                if tiempo_actual - timestamp >= self.ttl
            ]
            
            for clave in claves_expiradas:
                del self.cache[clave]
                if self.estrategia == 'lfu':
                    del self.frecuencias[clave]
            
            return len(claves_expiradas)
    
    def estadisticas_cache(self) -> dict:
        hit_rate = (self.estadisticas['hits'] / 
                   (self.estadisticas['hits'] + self.estadisticas['misses']) * 100) if (self.estadisticas['hits'] + self.estadisticas['misses']) > 0 else 0
        
        return {
            'estrategia': self.estrategia,
            'capacidad': self.capacidad,
            'elementos_actuales': len(self.cache),
            'hits': self.estadisticas['hits'],
            'misses': self.estadisticas['misses'],
            'hit_rate': f"{hit_rate:.1f}%",
            'evicciones': self.estadisticas['evicciones']
        }

# Función decoradora para cache automático
def cache_inteligente(estrategia='lru', capacidad=100, ttl=300):
    def decorador(func):
        cache = CacheInteligente(estrategia, capacidad, ttl)
        
        def wrapper(*args, **kwargs):
            # Generar clave única para los argumentos
            clave = str(hash(str(args) + str(sorted(kwargs.items()))))
            
            # Intentar obtener del cache
            resultado = cache.obtener(clave)
            if resultado is not None:
                return resultado
            
            # Ejecutar función y cachear resultado
            resultado = func(*args, **kwargs)
            cache.establecer(clave, resultado)
            
            return resultado
        
        # Agregar métodos de cache a la función
        wrapper.cache = cache
        wrapper.limpiar_cache = cache.limpiar_expirados
        wrapper.estadisticas = cache.estadisticas_cache
        
        return wrapper
    return decorador

# Uso del sistema de cache inteligente
@cache_inteligente(estrategia='lru', capacidad=10, ttl=5)
def funcion_costosa(n):
    """Función que simula procesamiento costoso"""
    time.sleep(0.1)
    return n * n

# Probar cache
print("=== Probando cache inteligente ===")

# Primera ejecución (cache miss)
inicio = time.time()
resultado1 = funcion_costosa(5)
tiempo1 = time.time() - inicio
print(f"Primera ejecución: {resultado1} en {tiempo1:.4f}s")

# Segunda ejecución (cache hit)
inicio = time.time()
resultado2 = funcion_costosa(5)
tiempo2 = time.time() - inicio
print(f"Segunda ejecución: {resultado2} en {tiempo2:.4f}s")

# Ejecutar con diferentes parámetros
for i in range(8):
    funcion_costosa(i)

# Mostrar estadísticas
print(f"\n📊 Estadísticas del cache:")
for clave, valor in funcion_costosa.estadisticas().items():
    print(f"  {clave}: {valor}")

# Limpiar elementos expirados
eliminados = funcion_costosa.limpiar_cache()
print(f"\n🧹 Elementos expirados eliminados: {eliminados}")
```

## Resumen

En esta clase hemos explorado:

1. **Profiling y benchmarking** para medir rendimiento
2. **Optimización de algoritmos** para mejorar complejidad
3. **Gestión eficiente de memoria** con estructuras optimizadas
4. **Técnicas de cache** para evitar recálculos
5. **Optimización de estructuras de datos** para casos específicos

La optimización del rendimiento es un proceso iterativo que requiere medición, análisis y mejora continua. En la siguiente clase exploraremos la Metaprogramación.

## Navegación

- **Anterior**: [Clase 6: Manejo Avanzado de Excepciones](clase_6_excepciones_avanzadas.md)
- **Siguiente**: [Clase 8: Metaprogramación](clase_8_metaprogramacion.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
