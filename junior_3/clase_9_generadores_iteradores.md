# Clase 9: Generadores e Iteradores

## Objetivos de la Clase
- Comprender el funcionamiento de generadores e iteradores
- Implementar generadores personalizados para diferentes casos de uso
- Crear iteradores personalizados con las clases `__iter__` y `__next__`
- Aplicar lazy evaluation en procesamiento de datos eficiente

## Contenido Teórico

### ¿Qué son los Generadores e Iteradores?
Los generadores e iteradores son mecanismos de Python para procesar secuencias de datos de manera eficiente en memoria, generando valores solo cuando son necesarios.

**Conceptos clave:**
- **Iterador**: objeto que implementa el protocolo de iteración
- **Generador**: función especial que produce valores secuencialmente
- **Lazy Evaluation**: evaluación diferida hasta que se necesite el valor
- **Protocolo de iteración**: conjunto de métodos que permiten iterar sobre un objeto

### Ventajas de los Generadores
- **Eficiencia en memoria**: no almacenan todos los valores en memoria
- **Lazy evaluation**: procesamiento bajo demanda
- **Código más limpio**: sintaxis simple y legible
- **Infinidad**: pueden generar secuencias infinitas

## Implementación Práctica

### Generadores Básicos

#### Generador Simple
```python
def generador_numeros(n):
    """
    Generador básico que produce números del 0 al n-1
    """
    for i in range(n):
        yield i

def generador_pares(n):
    """
    Generador que produce números pares hasta n
    """
    for i in range(0, n + 1, 2):
        yield i

def generador_fibonacci():
    """
    Generador infinito de números de Fibonacci
    """
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

def generador_primos():
    """
    Generador infinito de números primos
    """
    def es_primo(n):
        if n < 2:
            return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0:
                return False
        return True
    
    n = 2
    while True:
        if es_primo(n):
            yield n
        n += 1

# Ejemplo de uso
print("Números del 0 al 4:")
for num in generador_numeros(5):
    print(num, end=" ")

print("\n\nNúmeros pares hasta 10:")
for num in generador_pares(10):
    print(num, end=" ")

print("\n\nPrimeros 10 números de Fibonacci:")
fib_gen = generador_fibonacci()
for _ in range(10):
    print(next(fib_gen), end=" ")

print("\n\nPrimeros 5 números primos:")
primo_gen = generador_primos()
for _ in range(5):
    print(next(primo_gen), end=" ")
```

#### Generadores con Condiciones
```python
def generador_filtrado(secuencia, condicion):
    """
    Generador que filtra elementos según una condición
    """
    for elemento in secuencia:
        if condicion(elemento):
            yield elemento

def generador_transformado(secuencia, transformacion):
    """
    Generador que transforma elementos de una secuencia
    """
    for elemento in secuencia:
        yield transformacion(elemento)

def generador_combinado(secuencia, filtro=None, transformacion=None):
    """
    Generador que combina filtrado y transformación
    """
    for elemento in secuencia:
        if filtro is None or filtro(elemento):
            if transformacion is None:
                yield elemento
            else:
                yield transformacion(elemento)

# Ejemplo de uso
numeros = range(1, 21)

print("Números pares:")
pares = generador_filtrado(numeros, lambda x: x % 2 == 0)
for num in pares:
    print(num, end=" ")

print("\n\nCuadrados de números impares:")
cuadrados_impares = generador_combinado(
    numeros,
    filtro=lambda x: x % 2 == 1,
    transformacion=lambda x: x**2
)
for num in cuadrados_impares:
    print(num, end=" ")
```

### Generadores de Expresiones

#### Generadores de Expresiones Básicos
```python
# Generador de expresión para números pares
pares_gen = (x for x in range(100) if x % 2 == 0)

# Generador de expresión para cuadrados
cuadrados_gen = (x**2 for x in range(10))

# Generador de expresión para productos cartesianos
producto_cartesiano = ((x, y) for x in range(3) for y in range(3))

# Generador de expresión para cadenas
cadenas_gen = (f"Item_{i}" for i in range(5))

print("Números pares (primeros 10):")
for i, num in enumerate(pares_gen):
    if i >= 10:
        break
    print(num, end=" ")

print("\n\nCuadrados:")
for num in cuadrados_gen:
    print(num, end=" ")

print("\n\nProducto cartesiano:")
for par in producto_cartesiano:
    print(par, end=" ")

print("\n\nCadenas:")
for cadena in cadenas_gen:
    print(cadena, end=" ")
```

#### Generadores de Expresiones Avanzados
```python
# Generador para palabras de un texto
texto = "Python es un lenguaje de programación poderoso y versátil"
palabras_gen = (palabra.lower() for palabra in texto.split() if len(palabra) > 3)

# Generador para combinaciones de caracteres
combinaciones_gen = (f"{c1}{c2}" for c1 in "abc" for c2 in "123")

# Generador para secuencias matemáticas
secuencia_gen = (2**i for i in range(10))

# Generador para filtrado y transformación en una línea
resultado_gen = (x**2 for x in range(20) if x % 3 == 0)

print("Palabras largas del texto:")
for palabra in palabras_gen:
    print(palabra, end=" ")

print("\n\nCombinaciones de caracteres:")
for combo in combinaciones_gen:
    print(combo, end=" ")

print("\n\nPotencias de 2:")
for pot in secuencia_gen:
    print(pot, end=" ")

print("\n\nCuadrados de múltiplos de 3:")
for num in resultado_gen:
    print(num, end=" ")
```

### Iteradores Personalizados

#### Iterador Básico
```python
class IteradorRango:
    """
    Iterador personalizado que simula range()
    """
    def __init__(self, inicio, fin, paso=1):
        self.inicio = inicio
        self.fin = fin
        self.paso = paso
        self.actual = inicio
    
    def __iter__(self):
        return self
    
    def __next__(self):
        if (self.paso > 0 and self.actual >= self.fin) or \
           (self.paso < 0 and self.actual <= self.fin):
            raise StopIteration
        
        resultado = self.actual
        self.actual += self.paso
        return resultado

class IteradorFibonacci:
    """
    Iterador para números de Fibonacci
    """
    def __init__(self, limite):
        self.limite = limite
        self.contador = 0
        self.anterior = 0
        self.actual = 1
    
    def __iter__(self):
        return self
    
    def __next__(self):
        if self.contador >= self.limite:
            raise StopIteration
        
        if self.contador == 0:
            resultado = self.anterior
        elif self.contador == 1:
            resultado = self.actual
        else:
            resultado = self.anterior + self.actual
            self.anterior, self.actual = self.actual, resultado
        
        self.contador += 1
        return resultado

# Ejemplo de uso
print("Iterador de rango personalizado:")
for num in IteradorRango(0, 10, 2):
    print(num, end=" ")

print("\n\nIterador de Fibonacci (primeros 10):")
for num in IteradorFibonacci(10):
    print(num, end=" ")
```

#### Iteradores Avanzados
```python
class IteradorArchivo:
    """
    Iterador que lee un archivo línea por línea
    """
    def __init__(self, nombre_archivo):
        self.nombre_archivo = nombre_archivo
        self.archivo = None
    
    def __iter__(self):
        self.archivo = open(self.nombre_archivo, 'r', encoding='utf-8')
        return self
    
    def __next__(self):
        if self.archivo is None:
            raise StopIteration
        
        linea = self.archivo.readline()
        if not linea:
            self.archivo.close()
            self.archivo = None
            raise StopIteration
        
        return linea.strip()
    
    def __del__(self):
        if self.archivo:
            self.archivo.close()

class IteradorPagina:
    """
    Iterador que simula paginación de resultados
    """
    def __init__(self, datos, tamano_pagina):
        self.datos = datos
        self.tamano_pagina = tamano_pagina
        self.pagina_actual = 0
    
    def __iter__(self):
        return self
    
    def __next__(self):
        inicio = self.pagina_actual * self.tamano_pagina
        fin = inicio + self.tamano_pagina
        
        if inicio >= len(self.datos):
            raise StopIteration
        
        pagina = self.datos[inicio:fin]
        self.pagina_actual += 1
        return pagina

# Ejemplo de uso
datos_ejemplo = list(range(1, 26))  # 25 elementos

print("Paginación de datos (5 elementos por página):")
for i, pagina in enumerate(IteradorPagina(datos_ejemplo, 5)):
    print(f"Página {i + 1}: {pagina}")
```

### Generadores de Contexto

#### Generadores para Manejo de Recursos
```python
def generador_archivo(nombre_archivo):
    """
    Generador que maneja automáticamente la apertura y cierre de archivos
    """
    archivo = open(nombre_archivo, 'r', encoding='utf-8')
    try:
        for linea in archivo:
            yield linea.strip()
    finally:
        archivo.close()

def generador_conexion_bd(host, puerto, usuario, password):
    """
    Generador que simula manejo de conexión a base de datos
    """
    print(f"Conectando a {host}:{puerto}...")
    # Simular conexión
    conexion = {"host": host, "puerto": puerto, "usuario": usuario}
    
    try:
        yield conexion
    finally:
        print("Cerrando conexión...")
        # Simular cierre de conexión

# Ejemplo de uso
print("Leyendo archivo con generador:")
try:
    for linea in generador_archivo("archivo_ejemplo.txt"):
        print(f"Línea: {linea}")
except FileNotFoundError:
    print("Archivo no encontrado, creando ejemplo...")
    # Crear archivo de ejemplo
    with open("archivo_ejemplo.txt", "w", encoding="utf-8") as f:
        f.write("Línea 1\nLínea 2\nLínea 3\n")
    
    print("Archivo creado, leyendo:")
    for linea in generador_archivo("archivo_ejemplo.txt"):
        print(f"Línea: {linea}")

print("\nManejo de conexión:")
for conexion in generador_conexion_bd("localhost", 5432, "usuario", "password"):
    print(f"Usando conexión: {conexion}")
    print("Ejecutando consultas...")
```

### Generadores para Procesamiento de Datos

#### Generador de Pipeline
```python
def pipeline_datos(datos, *transformaciones):
    """
    Generador que aplica múltiples transformaciones en pipeline
    """
    resultado = datos
    
    for transformacion in transformaciones:
        resultado = transformacion(resultado)
    
    for item in resultado:
        yield item

def filtro_pares(datos):
    """Filtro para números pares"""
    return (x for x in datos if x % 2 == 0)

def transformacion_cuadrado(datos):
    """Transformación para elevar al cuadrado"""
    return (x**2 for x in datos)

def filtro_mayor_que(datos, umbral):
    """Filtro para números mayores que un umbral"""
    return (x for x in datos if x > umbral)

# Ejemplo de uso
datos_originales = range(1, 21)

print("Pipeline de procesamiento:")
print("1. Filtrar pares")
print("2. Elevar al cuadrado")
print("3. Filtrar mayores que 50")

resultado_pipeline = pipeline_datos(
    datos_originales,
    filtro_pares,
    transformacion_cuadrado,
    lambda datos: filtro_mayor_que(datos, 50)
)

for resultado in resultado_pipeline:
    print(resultado, end=" ")
```

#### Generador de Ventana Deslizante
```python
def ventana_deslizante(datos, tamano_ventana):
    """
    Generador que produce ventanas deslizantes sobre los datos
    """
    for i in range(len(datos) - tamano_ventana + 1):
        yield datos[i:i + tamano_ventana]

def media_movil(datos, tamano_ventana):
    """
    Generador que calcula la media móvil usando ventanas deslizantes
    """
    for ventana in ventana_deslizante(datos, tamano_ventana):
        yield sum(ventana) / len(ventana)

# Ejemplo de uso
temperaturas = [20, 22, 25, 23, 21, 19, 18, 20, 22, 24, 26, 25]

print("Temperaturas originales:")
print(temperaturas)

print(f"\nVentanas de tamaño 3:")
for ventana in ventana_deslizante(temperaturas, 3):
    print(ventana, end=" ")

print(f"\n\nMedia móvil (ventana de 3 días):")
for media in media_movil(temperaturas, 3):
    print(f"{media:.1f}", end=" ")
```

## Ejercicios Prácticos

### Ejercicio 1: Generador de Secuencias Matemáticas
Implementa generadores para diferentes secuencias matemáticas:

```python
def generador_secuencia_aritmetica(inicio, diferencia):
    """
    Generador de secuencia aritmética: an = a1 + (n-1)d
    """
    actual = inicio
    while True:
        yield actual
        actual += diferencia

def generador_secuencia_geometrica(inicio, razon):
    """
    Generador de secuencia geométrica: an = a1 * r^(n-1)
    """
    actual = inicio
    while True:
        yield actual
        actual *= razon

def generador_secuencia_fibonacci_modificada(a, b, c):
    """
    Generador de secuencia: an = a*an-1 + b*an-2 + c
    """
    yield a
    yield b
    
    anterior, actual = a, b
    while True:
        siguiente = c * anterior + b * actual + a
        yield siguiente
        anterior, actual = actual, siguiente

# Ejemplo de uso
print("Secuencia aritmética (inicio=2, diferencia=3):")
aritmetica = generador_secuencia_aritmetica(2, 3)
for _ in range(10):
    print(next(aritmetica), end=" ")

print("\n\nSecuencia geométrica (inicio=1, razón=2):")
geometrica = generador_secuencia_geometrica(1, 2)
for _ in range(10):
    print(next(geometrica), end=" ")

print("\n\nSecuencia Fibonacci modificada (a=1, b=1, c=1):")
fib_mod = generador_secuencia_fibonacci_modificada(1, 1, 1)
for _ in range(10):
    print(next(fib_mod), end=" ")
```

### Ejercicio 2: Sistema de Logging con Generadores
Implementa un sistema de logging que use generadores para procesar entradas:

```python
import time
from datetime import datetime

class SistemaLogging:
    def __init__(self):
        self.logs = []
    
    def agregar_log(self, nivel, mensaje):
        """Agregar un log al sistema"""
        timestamp = datetime.now()
        self.logs.append({
            'timestamp': timestamp,
            'nivel': nivel,
            'mensaje': mensaje
        })
    
    def generador_logs_por_nivel(self, nivel):
        """Generador que produce logs de un nivel específico"""
        for log in self.logs:
            if log['nivel'] == nivel:
                yield log
    
    def generador_logs_por_tiempo(self, tiempo_inicio, tiempo_fin):
        """Generador que produce logs en un rango de tiempo"""
        for log in self.logs:
            if tiempo_inicio <= log['timestamp'] <= tiempo_fin:
                yield log
    
    def generador_logs_filtrados(self, filtro):
        """Generador que produce logs que cumplen un filtro"""
        for log in self.logs:
            if filtro(log):
                yield log

# Ejemplo de uso
sistema = SistemaLogging()

# Agregar algunos logs
sistema.agregar_log("INFO", "Sistema iniciado")
sistema.agregar_log("WARNING", "Memoria baja")
sistema.agregar_log("ERROR", "Error de conexión")
sistema.agregar_log("INFO", "Usuario conectado")
sistema.agregar_log("ERROR", "Timeout en operación")

print("Logs por nivel INFO:")
for log in sistema.generador_logs_por_nivel("INFO"):
    print(f"{log['timestamp']}: {log['mensaje']}")

print("\nLogs de error:")
for log in sistema.generador_logs_por_nivel("ERROR"):
    print(f"{log['timestamp']}: {log['mensaje']}")

print("\nLogs que contienen 'conexión':")
def filtro_conexion(log):
    return 'conexión' in log['mensaje'].lower()

for log in sistema.generador_logs_filtrados(filtro_conexion):
    print(f"{log['timestamp']}: {log['mensaje']}")
```

### Ejercicio 3: Generador de Combinaciones y Permutaciones
Implementa generadores para combinaciones y permutaciones:

```python
def generador_combinaciones(elementos, r):
    """
    Generador de combinaciones de r elementos de la lista
    """
    def backtrack(inicio, combinacion_actual):
        if len(combinacion_actual) == r:
            yield combinacion_actual[:]
            return
        
        for i in range(inicio, len(elementos)):
            combinacion_actual.append(elementos[i])
            yield from backtrack(i + 1, combinacion_actual)
            combinacion_actual.pop()
    
    yield from backtrack(0, [])

def generador_permutaciones(elementos):
    """
    Generador de todas las permutaciones de la lista
    """
    def backtrack(elementos_restantes, permutacion_actual):
        if not elementos_restantes:
            yield permutacion_actual[:]
            return
        
        for i, elemento in enumerate(elementos_restantes):
            permutacion_actual.append(elemento)
            elementos_restantes.pop(i)
            
            yield from backtrack(elementos_restantes, permutacion_actual)
            
            elementos_restantes.insert(i, elemento)
            permutacion_actual.pop()
    
    yield from backtrack(elementos, [])

def generador_subconjuntos(elementos):
    """
    Generador de todos los subconjuntos de la lista
    """
    n = len(elementos)
    
    for i in range(2**n):
        subconjunto = []
        for j in range(n):
            if i & (1 << j):
                subconjunto.append(elementos[j])
        yield subconjunto

# Ejemplo de uso
elementos = ['a', 'b', 'c']

print("Combinaciones de 2 elementos:")
for combo in generador_combinaciones(elementos, 2):
    print(combo, end=" ")

print("\n\nPermutaciones:")
for perm in generador_permutaciones(elementos):
    print(perm, end=" ")

print("\n\nTodos los subconjuntos:")
for subconjunto in generador_subconjuntos(elementos):
    print(subconjunto, end=" ")
```

## Optimización y Mejores Prácticas

### Consejos para Generadores
1. **Usar `yield` en lugar de `return`** para generar valores secuencialmente
2. **Implementar `__iter__` y `__next__`** para iteradores personalizados
3. **Manejar recursos** con generadores de contexto
4. **Evitar almacenar todos los datos** en memoria cuando sea posible

### Casos de Uso Comunes
- **Procesamiento de archivos grandes**: leer línea por línea
- **Streaming de datos**: procesar datos en tiempo real
- **Generación de secuencias**: matemáticas, combinatorias
- **Pipelines de datos**: transformaciones en cadena

## Resumen de la Clase

En esta clase has aprendido:

✅ **Conceptos fundamentales** de generadores e iteradores
✅ **Implementación de generadores** personalizados para diferentes casos
✅ **Creación de iteradores** con las clases `__iter__` y `__next__`
✅ **Generadores de expresiones** y lazy evaluation
✅ **Aplicaciones prácticas** en procesamiento de datos eficiente

## Próxima Clase

En la **Clase 10: Proyecto Integrador**, aprenderás:
- Integración de todos los conceptos del módulo
- Implementación del Sistema de Gestión de Redes Sociales
- Aplicación práctica de estructuras de datos y algoritmos
- Optimización y pruebas del sistema completo

---

**Navegación del Curso:**
- [← Clase 8: Recursión y Backtracking](clase_8_recursion_backtracking.md)
- [Clase 10: Proyecto Integrador →](clase_10_proyecto.md)
- [Volver al README del Módulo 3](README.md)
- [Volver al Índice Completo](../../INDICE_COMPLETO.md)
