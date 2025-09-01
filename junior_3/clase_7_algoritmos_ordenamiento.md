# Clase 7: Algoritmos de Ordenamiento

## Objetivos de la Clase
- Comprender diferentes estrategias de ordenamiento
- Implementar algoritmos de ordenamiento básicos y avanzados
- Analizar la complejidad temporal y espacial de cada algoritmo
- Aplicar algoritmos de ordenamiento en situaciones reales

## Contenido Teórico

### ¿Qué son los Algoritmos de Ordenamiento?
Los algoritmos de ordenamiento son procedimientos que reorganizan los elementos de una colección en un orden específico (ascendente o descendente). Son fundamentales en informática y se utilizan en numerosas aplicaciones.

**Clasificación por complejidad:**
- **O(n²)**: Bubble Sort, Selection Sort, Insertion Sort
- **O(n log n)**: Merge Sort, Quick Sort, Heap Sort
- **O(n)**: Counting Sort, Radix Sort (para casos especiales)

**Propiedades importantes:**
- **Estabilidad**: elementos iguales mantienen su orden relativo
- **In-place**: no requiere memoria adicional significativa
- **Adaptabilidad**: mejora el rendimiento en datos parcialmente ordenados

## Implementación Práctica

### Algoritmos de Ordenamiento Básicos

#### Bubble Sort
```python
def bubble_sort(lista):
    """
    Bubble Sort - O(n²) tiempo, O(1) espacio
    Estable, in-place
    """
    n = len(lista)
    for i in range(n):
        # Flag para optimización
        intercambiado = False
        
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                # Intercambiar elementos
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                intercambiado = True
        
        # Si no hubo intercambios, la lista está ordenada
        if not intercambiado:
            break
    
    return lista

def bubble_sort_optimizado(lista):
    """
    Bubble Sort con optimizaciones adicionales
    """
    n = len(lista)
    ultimo_intercambio = n - 1
    
    while ultimo_intercambio > 0:
        nuevo_ultimo = 0
        
        for j in range(ultimo_intercambio):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                nuevo_ultimo = j
        
        ultimo_intercambio = nuevo_ultimo
    
    return lista
```

#### Selection Sort
```python
def selection_sort(lista):
    """
    Selection Sort - O(n²) tiempo, O(1) espacio
    No estable, in-place
    """
    n = len(lista)
    
    for i in range(n):
        # Encontrar el elemento mínimo en la sublista no ordenada
        indice_minimo = i
        for j in range(i + 1, n):
            if lista[j] < lista[indice_minimo]:
                indice_minimo = j
        
        # Intercambiar con el primer elemento de la sublista no ordenada
        if indice_minimo != i:
            lista[i], lista[indice_minimo] = lista[indice_minimo], lista[i]
    
    return lista

def selection_sort_bidireccional(lista):
    """
    Selection Sort bidireccional - encuentra mínimo y máximo en cada pasada
    """
    n = len(lista)
    izquierda, derecha = 0, n - 1
    
    while izquierda < derecha:
        # Encontrar mínimo y máximo en la sublista actual
        indice_min = izquierda
        indice_max = derecha
        
        for i in range(izquierda, derecha + 1):
            if lista[i] < lista[indice_min]:
                indice_min = i
            if lista[i] > lista[indice_max]:
                indice_max = i
        
        # Colocar mínimo al inicio y máximo al final
        if indice_min != izquierda:
            lista[izquierda], lista[indice_min] = lista[indice_min], lista[izquierda]
        
        # Ajustar índice máximo si se movió
        if indice_max == izquierda:
            indice_max = indice_min
        
        if indice_max != derecha:
            lista[derecha], lista[indice_max] = lista[indice_max], lista[derecha]
        
        izquierda += 1
        derecha -= 1
    
    return lista
```

#### Insertion Sort
```python
def insertion_sort(lista):
    """
    Insertion Sort - O(n²) tiempo, O(1) espacio
    Estable, in-place, adaptativo
    """
    for i in range(1, len(lista)):
        elemento_actual = lista[i]
        j = i - 1
        
        # Mover elementos mayores que elemento_actual una posición adelante
        while j >= 0 and lista[j] > elemento_actual:
            lista[j + 1] = lista[j]
            j -= 1
        
        lista[j + 1] = elemento_actual
    
    return lista

def insertion_sort_binario(lista):
    """
    Insertion Sort con búsqueda binaria para encontrar posición de inserción
    """
    for i in range(1, len(lista)):
        elemento_actual = lista[i]
        
        # Usar búsqueda binaria para encontrar posición de inserción
        posicion = busqueda_binaria_insercion(lista, elemento_actual, 0, i - 1)
        
        # Mover elementos
        for j in range(i, posicion, -1):
            lista[j] = lista[j - 1]
        
        lista[posicion] = elemento_actual
    
    return lista

def busqueda_binaria_insercion(lista, elemento, izquierda, derecha):
    """Búsqueda binaria para encontrar posición de inserción"""
    if izquierda > derecha:
        return izquierda
    
    medio = (izquierda + derecha) // 2
    
    if lista[medio] == elemento:
        return medio
    elif lista[medio] < elemento:
        return busqueda_binaria_insercion(lista, elemento, medio + 1, derecha)
    else:
        return busqueda_binaria_insercion(lista, elemento, izquierda, medio - 1)
```

### Algoritmos de Ordenamiento Avanzados

#### Merge Sort
```python
def merge_sort(lista):
    """
    Merge Sort - O(n log n) tiempo, O(n) espacio
    Estable, no in-place
    """
    if len(lista) <= 1:
        return lista
    
    # Dividir la lista en dos mitades
    medio = len(lista) // 2
    izquierda = merge_sort(lista[:medio])
    derecha = merge_sort(lista[medio:])
    
    # Combinar las dos mitades ordenadas
    return merge(izquierda, derecha)

def merge(izquierda, derecha):
    """Combinar dos listas ordenadas en una sola"""
    resultado = []
    i = j = 0
    
    while i < len(izquierda) and j < len(derecha):
        if izquierda[i] <= derecha[j]:
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1
    
    # Agregar elementos restantes
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    
    return resultado

def merge_sort_inplace(lista, inicio=0, fin=None):
    """
    Merge Sort in-place - O(n log n) tiempo, O(1) espacio
    """
    if fin is None:
        fin = len(lista) - 1
    
    if inicio < fin:
        medio = (inicio + fin) // 2
        merge_sort_inplace(lista, inicio, medio)
        merge_sort_inplace(lista, medio + 1, fin)
        merge_inplace(lista, inicio, medio, fin)
    
    return lista

def merge_inplace(lista, inicio, medio, fin):
    """Merge in-place usando el algoritmo de Hwang y Lin"""
    # Implementación simplificada del merge in-place
    # En la práctica, se suele usar merge sort estándar por simplicidad
    izquierda = lista[inicio:medio + 1]
    derecha = lista[medio + 1:fin + 1]
    
    i = j = 0
    k = inicio
    
    while i < len(izquierda) and j < len(derecha):
        if izquierda[i] <= derecha[j]:
            lista[k] = izquierda[i]
            i += 1
        else:
            lista[k] = derecha[j]
            j += 1
        k += 1
    
    # Copiar elementos restantes
    while i < len(izquierda):
        lista[k] = izquierda[i]
        i += 1
        k += 1
    
    while j < len(derecha):
        lista[k] = derecha[j]
        j += 1
        k += 1
```

#### Quick Sort
```python
def quick_sort(lista):
    """
    Quick Sort - O(n log n) promedio, O(n²) peor caso, O(log n) espacio
    No estable, in-place
    """
    if len(lista) <= 1:
        return lista
    
    # Elegir pivote (estrategia simple: último elemento)
    pivote = lista[-1]
    
    # Particionar la lista
    menores, iguales, mayores = [], [], []
    
    for elemento in lista:
        if elemento < pivote:
            menores.append(elemento)
        elif elemento == pivote:
            iguales.append(elemento)
        else:
            mayores.append(elemento)
    
    # Recursivamente ordenar las sublistas
    return quick_sort(menores) + iguales + quick_sort(mayores)

def quick_sort_inplace(lista, inicio=0, fin=None):
    """
    Quick Sort in-place - más eficiente en memoria
    """
    if fin is None:
        fin = len(lista) - 1
    
    if inicio < fin:
        # Particionar y obtener índice del pivote
        indice_pivote = particionar(lista, inicio, fin)
        
        # Recursivamente ordenar las dos sublistas
        quick_sort_inplace(lista, inicio, indice_pivote - 1)
        quick_sort_inplace(lista, indice_pivote + 1, fin)
    
    return lista

def particionar(lista, inicio, fin):
    """
    Particionar la lista usando el último elemento como pivote
    Retorna el índice final del pivote
    """
    pivote = lista[fin]
    i = inicio - 1  # Índice del elemento menor
    
    for j in range(inicio, fin):
        # Si el elemento actual es menor o igual al pivote
        if lista[j] <= pivote:
            i += 1
            lista[i], lista[j] = lista[j], lista[i]
    
    # Colocar el pivote en su posición correcta
    lista[i + 1], lista[fin] = lista[fin], lista[i + 1]
    return i + 1

def quick_sort_3_way(lista, inicio=0, fin=None):
    """
    Quick Sort de 3 vías - eficiente para listas con muchos elementos duplicados
    """
    if fin is None:
        fin = len(lista) - 1
    
    if inicio < fin:
        # Particionar en 3 partes: < pivote, = pivote, > pivote
        lt, gt = particionar_3_way(lista, inicio, fin)
        
        # Recursivamente ordenar las sublistas < y >
        quick_sort_3_way(lista, inicio, lt - 1)
        quick_sort_3_way(lista, gt + 1, fin)
    
    return lista

def particionar_3_way(lista, inicio, fin):
    """
    Particionar en 3 vías usando el primer elemento como pivote
    Retorna (lt, gt) donde:
    - lista[inicio:lt] < pivote
    - lista[lt:gt+1] == pivote
    - lista[gt+1:fin+1] > pivote
    """
    pivote = lista[inicio]
    lt = inicio      # lt = less than
    gt = fin         # gt = greater than
    i = inicio + 1
    
    while i <= gt:
        if lista[i] < pivote:
            lista[lt], lista[i] = lista[i], lista[lt]
            lt += 1
            i += 1
        elif lista[i] > pivote:
            lista[gt], lista[i] = lista[i], lista[gt]
            gt -= 1
        else:
            i += 1
    
    return lt, gt
```

#### Heap Sort
```python
def heap_sort(lista):
    """
    Heap Sort - O(n log n) tiempo, O(1) espacio
    No estable, in-place
    """
    n = len(lista)
    
    # Construir heap máximo
    for i in range(n // 2 - 1, -1, -1):
        heapify(lista, n, i)
    
    # Extraer elementos del heap uno por uno
    for i in range(n - 1, 0, -1):
        # Mover raíz actual al final
        lista[0], lista[i] = lista[i], lista[0]
        
        # Llamar heapify en el heap reducido
        heapify(lista, i, 0)
    
    return lista

def heapify(lista, n, i):
    """
    Heapify un subárbol enraizado en el índice i
    n es el tamaño del heap
    """
    mayor = i  # Inicializar mayor como raíz
    izquierda = 2 * i + 1
    derecha = 2 * i + 2
    
    # Si el hijo izquierdo existe y es mayor que la raíz
    if izquierda < n and lista[izquierda] > lista[mayor]:
        mayor = izquierda
    
    # Si el hijo derecho existe y es mayor que el mayor hasta ahora
    if derecha < n and lista[derecha] > lista[mayor]:
        mayor = derecha
    
    # Si el mayor no es la raíz
    if mayor != i:
        lista[i], lista[mayor] = lista[mayor], lista[i]
        
        # Recursivamente heapify el subárbol afectado
        heapify(lista, n, mayor)

class Heap:
    """Implementación de heap mínimo para Priority Queue"""
    
    def __init__(self):
        self.heap = []
    
    def insertar(self, elemento):
        """Insertar elemento en el heap"""
        self.heap.append(elemento)
        self._subir(self._tamano() - 1)
    
    def extraer_minimo(self):
        """Extraer el elemento mínimo"""
        if self._tamano() == 0:
            raise IndexError("Heap vacío")
        
        if self._tamano() == 1:
            return self.heap.pop()
        
        minimo = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._bajar(0)
        
        return minimo
    
    def _subir(self, indice):
        """Mover elemento hacia arriba en el heap"""
        padre = (indice - 1) // 2
        
        if indice > 0 and self.heap[indice] < self.heap[padre]:
            self.heap[indice], self.heap[padre] = self.heap[padre], self.heap[indice]
            self._subir(padre)
    
    def _bajar(self, indice):
        """Mover elemento hacia abajo en el heap"""
        menor = indice
        izquierda = 2 * indice + 1
        derecha = 2 * indice + 2
        
        if izquierda < self._tamano() and self.heap[izquierda] < self.heap[menor]:
            menor = izquierda
        
        if derecha < self._tamano() and self.heap[derecha] < self.heap[menor]:
            menor = derecha
        
        if menor != indice:
            self.heap[indice], self.heap[menor] = self.heap[menor], self.heap[indice]
            self._bajar(menor)
    
    def _tamano(self):
        return len(self.heap)
```

## Ejercicios Prácticos

### Ejercicio 1: Ordenamiento de Objetos Personalizados
Implementa ordenamiento de objetos con múltiples criterios:

```python
class Estudiante:
    def __init__(self, nombre, edad, promedio):
        self.nombre = nombre
        self.edad = edad
        self.promedio = promedio
    
    def __lt__(self, otro):
        # Ordenar primero por promedio (descendente), luego por edad (ascendente)
        if self.promedio != otro.promedio:
            return self.promedio > otro.promedio
        return self.edad < otro.edad
    
    def __str__(self):
        return f"{self.nombre} (Edad: {self.edad}, Promedio: {self.promedio})"

def ordenar_estudiantes(estudiantes, criterio='promedio'):
    """
    Ordenar estudiantes por diferentes criterios
    """
    if criterio == 'promedio':
        return sorted(estudiantes, key=lambda e: e.promedio, reverse=True)
    elif criterio == 'edad':
        return sorted(estudiantes, key=lambda e: e.edad)
    elif criterio == 'nombre':
        return sorted(estudiantes, key=lambda e: e.nombre)
    else:
        return sorted(estudiantes)  # Usar __lt__ definido en la clase

# Ejemplo de uso
estudiantes = [
    Estudiante("Ana", 20, 9.5),
    Estudiante("Carlos", 22, 8.8),
    Estudiante("Beatriz", 19, 9.5),
    Estudiante("David", 21, 8.2)
]

print("Ordenados por promedio:")
for e in ordenar_estudiantes(estudiantes, 'promedio'):
    print(e)

print("\nOrdenados por edad:")
for e in ordenar_estudiantes(estudiantes, 'edad'):
    print(e)
```

### Ejercicio 2: Ordenamiento de Cadenas con Collation
Implementa ordenamiento de cadenas considerando acentos y mayúsculas:

```python
import unicodedata

def normalizar_cadena(cadena):
    """Normalizar cadena para ordenamiento consistente"""
    # Convertir a minúsculas y normalizar caracteres Unicode
    return unicodedata.normalize('NFD', cadena.lower())

def ordenar_cadenas_espanol(lista_cadenas):
    """
    Ordenar cadenas en español considerando acentos y ñ
    """
    # Mapeo de caracteres especiales para ordenamiento correcto
    mapeo_orden = {
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
        'ñ': 'n', 'ü': 'u'
    }
    
    def clave_ordenamiento(cadena):
        cadena_norm = normalizar_cadena(cadena)
        for char_especial, char_normal in mapeo_orden.items():
            cadena_norm = cadena_norm.replace(char_especial, char_normal)
        return cadena_norm
    
    return sorted(lista_cadenas, key=clave_ordenamiento)

# Ejemplo de uso
palabras_espanol = [
    "árbol", "zapato", "ñandú", "casa", "último",
    "elefante", "índice", "ópera", "universo"
]

print("Palabras ordenadas en español:")
for palabra in ordenar_cadenas_espanol(palabras_espanol):
    print(palabra)
```

### Ejercicio 3: Sistema de Ordenamiento Híbrido
Implementa un sistema que elija el mejor algoritmo según el tamaño de los datos:

```python
class OrdenadorInteligente:
    def __init__(self):
        self.umbral_insertion = 10
        self.umbral_merge = 100
    
    def ordenar(self, lista):
        """
        Elegir el mejor algoritmo de ordenamiento según el tamaño
        """
        n = len(lista)
        
        if n <= self.umbral_insertion:
            return insertion_sort(lista.copy())
        elif n <= self.umbral_merge:
            return quick_sort_inplace(lista.copy())
        else:
            return merge_sort(lista.copy())
    
    def ordenar_inplace(self, lista):
        """
        Ordenar in-place cuando sea posible
        """
        n = len(lista)
        
        if n <= self.umbral_insertion:
            return insertion_sort(lista)
        elif n <= self.umbral_merge:
            return quick_sort_inplace(lista)
        else:
            # Para listas grandes, usar merge sort in-place
            return merge_sort_inplace(lista)
    
    def benchmark_algoritmos(self, lista):
        """
        Comparar rendimiento de diferentes algoritmos
        """
        import time
        
        algoritmos = {
            'Bubble Sort': bubble_sort,
            'Selection Sort': selection_sort,
            'Insertion Sort': insertion_sort,
            'Merge Sort': merge_sort,
            'Quick Sort': quick_sort,
            'Heap Sort': heap_sort
        }
        
        resultados = {}
        
        for nombre, algoritmo in algoritmos.items():
            lista_copia = lista.copy()
            
            inicio = time.time()
            algoritmo(lista_copia)
            fin = time.time()
            
            resultados[nombre] = fin - inicio
        
        return resultados

# Ejemplo de uso
ordenador = OrdenadorInteligente()

# Lista pequeña
lista_pequena = [64, 34, 25, 12, 22, 11, 90]
print("Lista pequeña ordenada:", ordenador.ordenar(lista_pequena))

# Lista mediana
lista_mediana = list(range(50, 0, -1))
print("Lista mediana ordenada (primeros 10):", ordenador.ordenar(lista_mediana)[:10])

# Benchmark
import random
lista_grande = [random.randint(1, 1000) for _ in range(1000)]
resultados = ordenador.benchmark_algoritmos(lista_grande)

print("\nBenchmark de algoritmos:")
for algoritmo, tiempo in sorted(resultados.items(), key=lambda x: x[1]):
    print(f"{algoritmo}: {tiempo:.6f} segundos")
```

## Análisis de Rendimiento

### Complejidad Temporal
- **Bubble Sort**: O(n²) - peor caso, O(n) - mejor caso (lista ordenada)
- **Selection Sort**: O(n²) - siempre
- **Insertion Sort**: O(n²) - peor caso, O(n) - mejor caso (lista ordenada)
- **Merge Sort**: O(n log n) - siempre
- **Quick Sort**: O(n log n) - promedio, O(n²) - peor caso
- **Heap Sort**: O(n log n) - siempre

### Complejidad Espacial
- **In-place**: Bubble, Selection, Insertion, Quick, Heap - O(1) o O(log n)
- **No in-place**: Merge Sort - O(n)

### Estabilidad
- **Estables**: Bubble, Insertion, Merge
- **No estables**: Selection, Quick, Heap

## Resumen de la Clase

En esta clase has aprendido:

✅ **Algoritmos básicos** de ordenamiento O(n²) con implementaciones optimizadas
✅ **Algoritmos avanzados** O(n log n) como Merge, Quick y Heap Sort
✅ **Análisis de complejidad** temporal y espacial de cada algoritmo
✅ **Propiedades importantes** como estabilidad y adaptabilidad
✅ **Aplicaciones prácticas** en ordenamiento de objetos y cadenas

## Próxima Clase

En la **Clase 8: Recursión y Backtracking**, aprenderás:
- Conceptos fundamentales de recursión
- Algoritmos de backtracking
- Optimización de funciones recursivas
- Aplicaciones en problemas combinatorios

---

**Navegación del Curso:**
- [← Clase 6: Algoritmos de Búsqueda](clase_6_algoritmos_busqueda.md)
- [Clase 8: Recursión y Backtracking →](clase_8_recursion_backtracking.md)
- [Volver al README del Módulo 3](README.md)
- [Volver al Índice Completo](../../INDICE_COMPLETO.md)
