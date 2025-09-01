# Clase 1: Decoradores Avanzados

## Descripción

Los decoradores son una de las características más poderosas de Python que permiten modificar o extender el comportamiento de funciones y clases de manera elegante. En esta clase profundizaremos en decoradores avanzados que van más allá de los básicos.

## Objetivos

- Comprender decoradores con parámetros
- Implementar decoradores de clase
- Crear decoradores anidados
- Aplicar decoradores para validación y logging
- Entender el orden de ejecución de decoradores

## Contenido Teórico

### 1. Decoradores con Parámetros

Los decoradores con parámetros permiten personalizar su comportamiento:

```python
def decorador_con_parametros(parametro):
    def decorador(funcion):
        def wrapper(*args, **kwargs):
            print(f"Decorador ejecutado con parámetro: {parametro}")
            resultado = funcion(*args, **kwargs)
            return resultado
        return wrapper
    return decorador

@decorador_con_parametros("mi_parametro")
def mi_funcion():
    print("Función ejecutada")
```

### 2. Decoradores de Clase

Los decoradores de clase modifican o extienden clases completas:

```python
def decorador_clase(cls):
    # Agregar métodos a la clase
    cls.nuevo_metodo = lambda self: "Método agregado por decorador"
    
    # Modificar métodos existentes
    metodo_original = cls.mi_metodo
    def wrapper(self, *args, **kwargs):
        print("Antes de ejecutar método")
        resultado = metodo_original(self, *args, **kwargs)
        print("Después de ejecutar método")
        return resultado
    cls.mi_metodo = wrapper
    
    return cls

@decorador_clase
class MiClase:
    def mi_metodo(self):
        print("Método original")
```

### 3. Decoradores Anidados

Los decoradores se ejecutan de abajo hacia arriba:

```python
def decorador1(funcion):
    def wrapper(*args, **kwargs):
        print("Decorador 1")
        return funcion(*args, **kwargs)
    return wrapper

def decorador2(funcion):
    def wrapper(*args, **kwargs):
        print("Decorador 2")
        return funcion(*args, **kwargs)
    return wrapper

@decorador1
@decorador2
def funcion_anidada():
    print("Función ejecutada")
```

### 4. Decoradores para Validación

Los decoradores pueden validar parámetros antes de ejecutar funciones:

```python
def validar_tipos(*tipos_esperados):
    def decorador(funcion):
        def wrapper(*args, **kwargs):
            # Validar tipos de argumentos posicionales
            for i, (arg, tipo_esperado) in enumerate(zip(args, tipos_esperados)):
                if not isinstance(arg, tipo_esperado):
                    raise TypeError(f"Argumento {i} debe ser de tipo {tipo_esperado}")
            
            return funcion(*args, **kwargs)
        return wrapper
    return decorador

@validar_tipos(int, str)
def funcion_con_validacion(numero, texto):
    return f"Recibido: {numero} y {texto}"
```

### 5. Decoradores para Logging

Los decoradores pueden agregar funcionalidad de logging automáticamente:

```python
import logging
import time
from functools import wraps

def logging_decorator(nivel=logging.INFO):
    def decorador(funcion):
        @wraps(funcion)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(funcion.__module__)
            logger.setLevel(nivel)
            
            logger.info(f"Iniciando {funcion.__name__}")
            inicio = time.time()
            
            try:
                resultado = funcion(*args, **kwargs)
                logger.info(f"{funcion.__name__} completada exitosamente")
                return resultado
            except Exception as e:
                logger.error(f"Error en {funcion.__name__}: {e}")
                raise
            finally:
                tiempo_total = time.time() - inicio
                logger.info(f"{funcion.__name__} tomó {tiempo_total:.4f} segundos")
        
        return wrapper
    return decorador
```

## Ejercicios Prácticos

### Ejercicio 1: Decorador de Cache con TTL

Crea un decorador que implemente un sistema de cache con tiempo de vida (TTL):

```python
import time
from functools import wraps

def cache_con_ttl(ttl_segundos=300):
    def decorador(funcion):
        cache = {}
        
        @wraps(funcion)
        def wrapper(*args, **kwargs):
            # Crear clave única para los argumentos
            clave = str(args) + str(sorted(kwargs.items()))
            tiempo_actual = time.time()
            
            # Verificar si existe en cache y no ha expirado
            if clave in cache:
                resultado, timestamp = cache[clave]
                if tiempo_actual - timestamp < ttl_segundos:
                    return resultado
            
            # Ejecutar función y guardar en cache
            resultado = funcion(*args, **kwargs)
            cache[clave] = (resultado, tiempo_actual)
            
            return resultado
        
        return wrapper
    return decorador

# Ejemplo de uso
@cache_con_ttl(60)  # Cache por 1 minuto
def calcular_fibonacci(n):
    if n <= 1:
        return n
    return calcular_fibonacci(n-1) + calcular_fibonacci(n-2)
```

### Ejercicio 2: Decorador de Retry

Implementa un decorador que reintente la ejecución de una función en caso de error:

```python
import time
from functools import wraps

def retry(max_intentos=3, delay=1, backoff=2, excepciones=(Exception,)):
    def decorador(funcion):
        @wraps(funcion)
        def wrapper(*args, **kwargs):
            ultimo_exception = None
            
            for intento in range(max_intentos):
                try:
                    return funcion(*args, **kwargs)
                except excepciones as e:
                    ultimo_exception = e
                    if intento < max_intentos - 1:
                        tiempo_espera = delay * (backoff ** intento)
                        time.sleep(tiempo_espera)
                        continue
                    else:
                        break
            
            raise ultimo_exception
        
        return wrapper
    return decorador

# Ejemplo de uso
@retry(max_intentos=3, delay=1)
def funcion_inestable():
    import random
    if random.random() < 0.7:  # 70% de probabilidad de fallar
        raise ValueError("Error aleatorio")
    return "Éxito!"
```

### Ejercicio 3: Decorador de Medición de Performance

Crea un decorador que mida el tiempo de ejecución y el uso de memoria:

```python
import time
import tracemalloc
from functools import wraps

def medir_performance(funcion):
    @wraps(funcion)
    def wrapper(*args, **kwargs):
        # Iniciar medición de memoria
        tracemalloc.start()
        
        # Medir tiempo
        inicio_tiempo = time.time()
        
        # Ejecutar función
        resultado = funcion(*args, **kwargs)
        
        # Calcular métricas
        tiempo_total = time.time() - inicio_tiempo
        memoria_actual, memoria_pico = tracemalloc.get_traced_memory()
        
        # Detener medición de memoria
        tracemalloc.stop()
        
        print(f"Performance de {funcion.__name__}:")
        print(f"  Tiempo: {tiempo_total:.6f} segundos")
        print(f"  Memoria actual: {memoria_actual / 1024:.2f} KB")
        print(f"  Memoria pico: {memoria_pico / 1024:.2f} KB")
        
        return resultado
    
    return wrapper

# Ejemplo de uso
@medir_performance
def funcion_intensiva():
    # Simular trabajo intensivo
    time.sleep(0.1)
    lista = [i**2 for i in range(10000)]
    return sum(lista)
```

## Proyecto Práctico: Sistema de Middleware con Decoradores

Crea un sistema de middleware que use decoradores para implementar funcionalidades como autenticación, logging, y validación:

```python
class MiddlewareManager:
    def __init__(self):
        self.middlewares = []
    
    def middleware(self, func):
        """Decorador para registrar middleware"""
        self.middlewares.append(func)
        return func
    
    def ejecutar(self, request, *args, **kwargs):
        """Ejecuta todos los middlewares en orden"""
        resultado = request
        
        for middleware in self.middlewares:
            resultado = middleware(resultado, *args, **kwargs)
        
        return resultado

# Instancia global del manager
middleware_manager = MiddlewareManager()

# Middleware de autenticación
@middleware_manager.middleware
def autenticacion(request, *args, **kwargs):
    if 'token' not in request:
        raise ValueError("Token de autenticación requerido")
    print("Autenticación exitosa")
    return request

# Middleware de logging
@middleware_manager.middleware
def logging_middleware(request, *args, **kwargs):
    print(f"Procesando request: {request}")
    return request

# Middleware de validación
@middleware_manager.middleware
def validacion_middleware(request, *args, **kwargs):
    if not isinstance(request, dict):
        raise TypeError("Request debe ser un diccionario")
    print("Validación exitosa")
    return request

# Función que usa el sistema de middleware
def procesar_request(request):
    try:
        resultado = middleware_manager.ejecutar(request)
        print(f"Request procesado exitosamente: {resultado}")
        return resultado
    except Exception as e:
        print(f"Error procesando request: {e}")
        return None

# Ejemplo de uso
request_valido = {'token': 'abc123', 'datos': 'información'}
procesar_request(request_valido)
```

## Ejercicios Adicionales

### Ejercicio 4: Decorador de Validación de Schema

Crea un decorador que valide que los argumentos cumplan con un schema específico:

```python
def validar_schema(schema):
    def decorador(funcion):
        def wrapper(*args, **kwargs):
            # Validar argumentos posicionales
            for i, (arg, tipo_esperado) in enumerate(zip(args, schema.get('args', []))):
                if not isinstance(arg, tipo_esperado):
                    raise TypeError(f"Argumento {i} debe ser {tipo_esperado}")
            
            # Validar argumentos nombrados
            for nombre, tipo_esperado in schema.get('kwargs', {}).items():
                if nombre in kwargs and not isinstance(kwargs[nombre], tipo_esperado):
                    raise TypeError(f"Argumento {nombre} debe ser {tipo_esperado}")
            
            return funcion(*args, **kwargs)
        return wrapper
    return decorador

# Ejemplo de uso
schema_funcion = {
    'args': [int, str],
    'kwargs': {'opcional': bool}
}

@validar_schema(schema_funcion)
def funcion_con_schema(numero, texto, opcional=False):
    return f"Recibido: {numero}, {texto}, {opcional}"
```

### Ejercicio 5: Decorador de Rate Limiting

Implementa un decorador que limite la frecuencia de ejecución de una función:

```python
import time
from collections import defaultdict
from functools import wraps

def rate_limit(max_llamadas, ventana_segundos):
    def decorador(funcion):
        llamadas = defaultdict(list)
        
        @wraps(funcion)
        def wrapper(*args, **kwargs):
            tiempo_actual = time.time()
            clave = funcion.__name__
            
            # Limpiar llamadas antiguas
            llamadas[clave] = [t for t in llamadas[clave] 
                              if tiempo_actual - t < ventana_segundos]
            
            # Verificar límite
            if len(llamadas[clave]) >= max_llamadas:
                tiempo_espera = ventana_segundos - (tiempo_actual - llamadas[clave][0])
                raise Exception(f"Rate limit excedido. Espera {tiempo_espera:.2f} segundos")
            
            # Registrar llamada
            llamadas[clave].append(tiempo_actual)
            
            return funcion(*args, **kwargs)
        
        return wrapper
    return decorador

# Ejemplo de uso
@rate_limit(max_llamadas=3, ventana_segundos=10)
def funcion_limitada():
    return "Función ejecutada"
```

## Resumen

En esta clase hemos explorado:

1. **Decoradores con parámetros** que permiten personalización
2. **Decoradores de clase** para modificar clases completas
3. **Decoradores anidados** y su orden de ejecución
4. **Decoradores para validación** de tipos y schemas
5. **Decoradores para logging** y monitoreo
6. **Casos de uso prácticos** como cache, retry, y rate limiting

Los decoradores son una herramienta poderosa que permite escribir código más limpio, mantenible y reutilizable. En la siguiente clase exploraremos los Context Managers, otra característica avanzada de Python.

## Navegación

- **Anterior**: [Módulo 3: Estructuras de Datos Avanzadas](../junior_3/README.md)
- **Siguiente**: [Clase 2: Context Managers](clase_2_context_managers.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
