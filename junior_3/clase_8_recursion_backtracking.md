# Clase 8: Recursión y Backtracking

## Objetivos de la Clase
- Comprender los conceptos fundamentales de recursión
- Implementar algoritmos de backtracking eficientes
- Optimizar funciones recursivas para evitar problemas de rendimiento
- Aplicar recursión y backtracking en problemas combinatorios

## Contenido Teórico

### ¿Qué es la Recursión?
La recursión es una técnica de programación donde una función se llama a sí misma para resolver un problema más pequeño. Es especialmente útil para problemas que pueden dividirse en subproblemas similares.

**Componentes de la recursión:**
- **Caso base**: condición de parada que evita la recursión infinita
- **Caso recursivo**: llamada a la función con un problema más pequeño
- **Paso recursivo**: transformación del problema hacia el caso base

### Ventajas y Desventajas
**Ventajas:**
- Código más legible y elegante
- Natural para problemas con estructura recursiva
- Facilita la implementación de algoritmos complejos

**Desventajas:**
- Consumo de memoria en la pila de llamadas
- Posible recursión infinita si no hay caso base
- Puede ser menos eficiente que iteraciones

## Implementación Práctica

### Recursión Básica

#### Factorial
```python
def factorial_recursivo(n):
    """
    Calcular factorial usando recursión
    Caso base: n = 0 o n = 1
    Caso recursivo: n * factorial(n-1)
    """
    # Caso base
    if n <= 1:
        return 1
    
    # Caso recursivo
    return n * factorial_recursivo(n - 1)

def factorial_iterativo(n):
    """Versión iterativa para comparación"""
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado

def factorial_tail_recursion(n, acumulador=1):
    """
    Factorial con recursión de cola (tail recursion)
    Más eficiente en algunos lenguajes
    """
    if n <= 1:
        return acumulador
    
    return factorial_tail_recursion(n - 1, n * acumulador)
```

#### Fibonacci
```python
def fibonacci_recursivo(n):
    """
    Fibonacci clásico - O(2^n) tiempo, O(n) espacio
    Muy ineficiente para n grandes
    """
    if n <= 1:
        return n
    
    return fibonacci_recursivo(n - 1) + fibonacci_recursivo(n - 2)

def fibonacci_memoizacion(n, memo={}):
    """
    Fibonacci con memoización - O(n) tiempo, O(n) espacio
    Evita recalcular subproblemas
    """
    if n in memo:
        return memo[n]
    
    if n <= 1:
        return n
    
    memo[n] = fibonacci_memoizacion(n - 1, memo) + fibonacci_memoizacion(n - 2, memo)
    return memo[n]

def fibonacci_iterativo(n):
    """
    Fibonacci iterativo - O(n) tiempo, O(1) espacio
    Más eficiente en memoria
    """
    if n <= 1:
        return n
    
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    
    return b

def fibonacci_generador():
    """
    Generador de números de Fibonacci
    Útil para iterar sobre la secuencia
    """
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b
```

#### Torres de Hanoi
```python
def torres_hanoi(n, origen, destino, auxiliar):
    """
    Resolver el problema de las Torres de Hanoi
    Mover n discos del poste origen al poste destino
    """
    if n == 1:
        print(f"Mover disco 1 de {origen} a {destino}")
        return
    
    # Mover n-1 discos del origen al auxiliar
    torres_hanoi(n - 1, origen, auxiliar, destino)
    
    # Mover el disco n del origen al destino
    print(f"Mover disco {n} de {origen} a {destino}")
    
    # Mover n-1 discos del auxiliar al destino
    torres_hanoi(n - 1, auxiliar, destino, origen)

def torres_hanoi_con_pasos(n, origen, destino, auxiliar):
    """
    Versión que retorna la lista de movimientos
    """
    if n == 1:
        return [(1, origen, destino)]
    
    pasos = []
    
    # Mover n-1 discos del origen al auxiliar
    pasos.extend(torres_hanoi_con_pasos(n - 1, origen, auxiliar, destino))
    
    # Mover el disco n del origen al destino
    pasos.append((n, origen, destino))
    
    # Mover n-1 discos del auxiliar al destino
    pasos.extend(torres_hanoi_con_pasos(n - 1, auxiliar, destino, origen))
    
    return pasos
```

### Recursión en Estructuras de Datos

#### Recorrido de Árboles
```python
class NodoArbol:
    def __init__(self, dato):
        self.dato = dato
        self.izquierdo = None
        self.derecho = None

def recorrido_preorden(nodo):
    """Recorrido preorden: raíz, izquierda, derecha"""
    if nodo is None:
        return []
    
    resultado = [nodo.dato]
    resultado.extend(recorrido_preorden(nodo.izquierdo))
    resultado.extend(recorrido_preorden(nodo.derecho))
    
    return resultado

def recorrido_inorden(nodo):
    """Recorrido inorden: izquierda, raíz, derecha"""
    if nodo is None:
        return []
    
    resultado = []
    resultado.extend(recorrido_inorden(nodo.izquierdo))
    resultado.append(nodo.dato)
    resultado.extend(recorrido_inorden(nodo.derecho))
    
    return resultado

def recorrido_postorden(nodo):
    """Recorrido postorden: izquierda, derecha, raíz"""
    if nodo is None:
        return []
    
    resultado = []
    resultado.extend(recorrido_postorden(nodo.izquierdo))
    resultado.extend(recorrido_postorden(nodo.derecho))
    resultado.append(nodo.dato)
    
    return resultado

def altura_arbol(nodo):
    """Calcular altura del árbol"""
    if nodo is None:
        return -1
    
    altura_izq = altura_arbol(nodo.izquierdo)
    altura_der = altura_arbol(nodo.derecho)
    
    return max(altura_izq, altura_der) + 1

def contar_nodos(nodo):
    """Contar total de nodos en el árbol"""
    if nodo is None:
        return 0
    
    return 1 + contar_nodos(nodo.izquierdo) + contar_nodos(nodo.derecho)
```

#### Recorrido de Grafos
```python
class Grafo:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.lista_adyacencia = [[] for _ in range(num_vertices)]
    
    def agregar_arista(self, origen, destino):
        self.lista_adyacencia[origen].append(destino)
    
    def dfs_recursivo(self, vertice, visitados=None):
        """Recorrido en profundidad recursivo"""
        if visitados is None:
            visitados = [False] * self.num_vertices
        
        visitados[vertice] = True
        print(f"Visitando vértice: {vertice}")
        
        for vecino in self.lista_adyacencia[vertice]:
            if not visitados[vecino]:
                self.dfs_recursivo(vecino, visitados)
    
    def dfs_completo(self):
        """DFS para todos los vértices (para grafos no conectados)"""
        visitados = [False] * self.num_vertices
        
        for vertice in range(self.num_vertices):
            if not visitados[vertice]:
                print(f"\nComponente conectada desde vértice {vertice}:")
                self.dfs_recursivo(vertice, visitados)
```

### Backtracking

#### Problema de las N-Reinas
```python
def es_seguro(tablero, fila, col, n):
    """
    Verificar si es seguro colocar una reina en la posición (fila, col)
    """
    # Verificar fila
    for j in range(col):
        if tablero[fila][j] == 1:
            return False
    
    # Verificar diagonal superior izquierda
    for i, j in zip(range(fila, -1, -1), range(col, -1, -1)):
        if tablero[i][j] == 1:
            return False
    
    # Verificar diagonal inferior izquierda
    for i, j in zip(range(fila, n, 1), range(col, -1, -1)):
        if tablero[i][j] == 1:
            return False
    
    return True

def resolver_n_reinas(tablero, col, n):
    """
    Resolver el problema de las N-reinas usando backtracking
    """
    # Caso base: todas las reinas han sido colocadas
    if col >= n:
        return True
    
    # Considerar esta columna y probar colocar la reina en todas las filas
    for fila in range(n):
        if es_seguro(tablero, fila, col, n):
            # Colocar la reina
            tablero[fila][col] = 1
            
            # Recurrir para colocar el resto de las reinas
            if resolver_n_reinas(tablero, col + 1, n):
                return True
            
            # Si colocar la reina en [fila][col] no lleva a una solución,
            # entonces remover la reina de [fila][col]
            tablero[fila][col] = 0
    
    # Si la reina no puede ser colocada en ninguna fila en esta columna,
    # entonces no hay solución
    return False

def imprimir_tablero(tablero):
    """Imprimir el tablero de forma legible"""
    for fila in tablero:
        print(" ".join("Q" if celda == 1 else "." for celda in fila))

def resolver_n_reinas_completo(n):
    """Resolver y mostrar todas las soluciones"""
    tablero = [[0 for _ in range(n)] for _ in range(n)]
    
    if resolver_n_reinas(tablero, 0, n):
        print(f"Solución para {n}-reinas:")
        imprimir_tablero(tablero)
        return True
    else:
        print(f"No hay solución para {n}-reinas")
        return False
```

#### Problema del Laberinto
```python
def resolver_laberinto(laberinto, inicio, fin):
    """
    Resolver laberinto usando backtracking
    laberinto: matriz donde 0 = camino libre, 1 = pared
    inicio: tupla (fila, col) del punto de inicio
    fin: tupla (fila, col) del punto final
    """
    filas, columnas = len(laberinto), len(laberinto[0])
    visitados = [[False for _ in range(columnas)] for _ in range(filas)]
    camino = []
    
    def es_valido(fila, col):
        """Verificar si la posición es válida"""
        return (0 <= fila < filas and 
                0 <= col < columnas and 
                laberinto[fila][col] == 0 and 
                not visitados[fila][col])
    
    def dfs(fila, col):
        """DFS recursivo para encontrar el camino"""
        # Caso base: llegamos al final
        if (fila, col) == fin:
            camino.append((fila, col))
            return True
        
        # Marcar como visitado
        visitados[fila][col] = True
        camino.append((fila, col))
        
        # Direcciones: arriba, derecha, abajo, izquierda
        direcciones = [(-1, 0), (0, 1), (1, 0), (0, -1)]
        
        for df, dc in direcciones:
            nueva_fila, nueva_col = fila + df, col + dc
            
            if es_valido(nueva_fila, nueva_col):
                if dfs(nueva_fila, nueva_col):
                    return True
        
        # Si no encontramos camino, retroceder
        camino.pop()
        return False
    
    if dfs(inicio[0], inicio[1]):
        return camino
    else:
        return None

def imprimir_laberinto_con_camino(laberinto, camino):
    """Imprimir laberinto con el camino marcado"""
    filas, columnas = len(laberinto), len(laberinto[0])
    
    for fila in range(filas):
        for col in range(columnas):
            if (fila, col) in camino:
                print("X", end=" ")
            elif laberinto[fila][col] == 1:
                print("#", end=" ")
            else:
                print(".", end=" ")
        print()
```

#### Problema de la Suma de Subconjuntos
```python
def suma_subconjuntos(numeros, suma_objetivo):
    """
    Encontrar todos los subconjuntos que sumen la suma objetivo
    """
    def backtrack(inicio, suma_actual, subconjunto_actual):
        # Caso base: encontramos una solución
        if suma_actual == suma_objetivo:
            soluciones.append(subconjunto_actual[:])
            return
        
        # Caso base: suma excede el objetivo
        if suma_actual > suma_objetivo:
            return
        
        # Probar cada número restante
        for i in range(inicio, len(numeros)):
            # Agregar el número al subconjunto
            subconjunto_actual.append(numeros[i])
            
            # Recurrir con el número agregado
            backtrack(i + 1, suma_actual + numeros[i], subconjunto_actual)
            
            # Retroceder: remover el número
            subconjunto_actual.pop()
    
    soluciones = []
    numeros_ordenados = sorted(numeros)  # Ordenar para optimización
    backtrack(0, 0, [])
    return soluciones

def suma_subconjuntos_optimizado(numeros, suma_objetivo):
    """
    Versión optimizada con poda temprana
    """
    def backtrack(inicio, suma_actual, subconjunto_actual):
        # Caso base: encontramos una solución
        if suma_actual == suma_objetivo:
            soluciones.append(subconjunto_actual[:])
            return
        
        # Poda: si la suma actual + suma restante < objetivo, no hay solución
        suma_restante = sum(numeros[inicio:])
        if suma_actual + suma_restante < suma_objetivo:
            return
        
        # Poda: si suma actual > objetivo, retroceder
        if suma_actual > suma_objetivo:
            return
        
        # Probar cada número restante
        for i in range(inicio, len(numeros)):
            # Evitar duplicados si hay números repetidos
            if i > inicio and numeros[i] == numeros[i - 1]:
                continue
            
            subconjunto_actual.append(numeros[i])
            backtrack(i + 1, suma_actual + numeros[i], subconjunto_actual)
            subconjunto_actual.pop()
    
    soluciones = []
    numeros_ordenados = sorted(numeros)
    backtrack(0, 0, [])
    return soluciones
```

## Ejercicios Prácticos

### Ejercicio 1: Generador de Permutaciones
Implementa un generador de todas las permutaciones de una lista:

```python
def generar_permutaciones(elementos):
    """
    Generar todas las permutaciones de una lista
    """
    def backtrack(elementos_restantes, permutacion_actual):
        # Caso base: no quedan elementos
        if not elementos_restantes:
            permutaciones.append(permutacion_actual[:])
            return
        
        # Probar cada elemento como siguiente en la permutación
        for i, elemento in enumerate(elementos_restantes):
            # Agregar elemento a la permutación actual
            permutacion_actual.append(elemento)
            
            # Remover elemento de los elementos restantes
            elementos_restantes.pop(i)
            
            # Recurrir
            backtrack(elementos_restantes, permutacion_actual)
            
            # Retroceder: restaurar estado
            elementos_restantes.insert(i, elemento)
            permutacion_actual.pop()
    
    permutaciones = []
    backtrack(elementos, [])
    return permutaciones

def generar_permutaciones_unicas(elementos):
    """
    Generar permutaciones únicas (evitar duplicados)
    """
    def backtrack(elementos_restantes, permutacion_actual):
        if not elementos_restantes:
            permutaciones.append(permutacion_actual[:])
            return
        
        elementos_usados = set()
        
        for i, elemento in enumerate(elementos_restantes):
            if elemento not in elementos_usados:
                elementos_usados.add(elemento)
                
                permutacion_actual.append(elemento)
                elementos_restantes.pop(i)
                
                backtrack(elementos_restantes, permutacion_actual)
                
                elementos_restantes.insert(i, elemento)
                permutacion_actual.pop()
    
    permutaciones = []
    backtrack(elementos, [])
    return permutaciones

# Ejemplo de uso
numeros = [1, 2, 3]
permutaciones = generar_permutaciones(numeros)
print(f"Permutaciones de {numeros}:")
for p in permutaciones:
    print(p)

numeros_con_duplicados = [1, 1, 2]
permutaciones_unicas = generar_permutaciones_unicas(numeros_con_duplicados)
print(f"\nPermutaciones únicas de {numeros_con_duplicados}:")
for p in permutaciones_unicas:
    print(p)
```

### Ejercicio 2: Resolvedor de Sudoku
Implementa un resolvedor de Sudoku usando backtracking:

```python
def es_valido_sudoku(tablero, fila, col, numero):
    """
    Verificar si es válido colocar 'numero' en la posición (fila, col)
    """
    # Verificar fila
    for j in range(9):
        if tablero[fila][j] == numero:
            return False
    
    # Verificar columna
    for i in range(9):
        if tablero[i][col] == numero:
            return False
    
    # Verificar caja 3x3
    inicio_fila, inicio_col = 3 * (fila // 3), 3 * (col // 3)
    for i in range(inicio_fila, inicio_fila + 3):
        for j in range(inicio_col, inicio_col + 3):
            if tablero[i][j] == numero:
                return False
    
    return True

def encontrar_celda_vacia(tablero):
    """Encontrar la próxima celda vacía (representada por 0)"""
    for i in range(9):
        for j in range(9):
            if tablero[i][j] == 0:
                return i, j
    return None

def resolver_sudoku(tablero):
    """
    Resolver Sudoku usando backtracking
    """
    celda_vacia = encontrar_celda_vacia(tablero)
    
    # Si no hay celdas vacías, el Sudoku está resuelto
    if not celda_vacia:
        return True
    
    fila, col = celda_vacia
    
    # Probar números del 1 al 9
    for numero in range(1, 10):
        if es_valido_sudoku(tablero, fila, col, numero):
            # Colocar el número
            tablero[fila][col] = numero
            
            # Recurrir para resolver el resto
            if resolver_sudoku(tablero):
                return True
            
            # Si no lleva a solución, retroceder
            tablero[fila][col] = 0
    
    # No hay solución con este número
    return False

def imprimir_sudoku(tablero):
    """Imprimir el tablero de Sudoku de forma legible"""
    for i in range(9):
        if i % 3 == 0 and i != 0:
            print("-" * 21)
        
        for j in range(9):
            if j % 3 == 0 and j != 0:
                print("|", end=" ")
            
            if tablero[i][j] == 0:
                print(".", end=" ")
            else:
                print(tablero[i][j], end=" ")
        print()

# Ejemplo de uso
sudoku_ejemplo = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]

print("Sudoku original:")
imprimir_sudoku(sudoku_ejemplo)

if resolver_sudoku(sudoku_ejemplo):
    print("\nSudoku resuelto:")
    imprimir_sudoku(sudoku_ejemplo)
else:
    print("\nNo hay solución para este Sudoku")
```

### Ejercicio 3: Optimización de Funciones Recursivas
Implementa técnicas de optimización para funciones recursivas:

```python
from functools import lru_cache
import sys

def fibonacci_recursivo_optimizado(n):
    """
    Fibonacci con múltiples optimizaciones
    """
    # Configurar límite de recursión para n grandes
    if n > 1000:
        sys.setrecursionlimit(n + 100)
    
    @lru_cache(maxsize=None)
    def fib_rec(n):
        if n <= 1:
            return n
        
        # Optimización: usar fórmula para n pequeños
        if n <= 70:
            return fib_rec(n - 1) + fib_rec(n - 2)
        else:
            # Para n grandes, usar iterativo
            return fibonacci_iterativo(n)
    
    return fib_rec(n)

def ackermann_optimizado(m, n):
    """
    Función de Ackermann con memoización
    """
    memo = {}
    
    def ack(m, n):
        if (m, n) in memo:
            return memo[(m, n)]
        
        if m == 0:
            resultado = n + 1
        elif m == 1:
            resultado = n + 2
        elif m == 2:
            resultado = 2 * n + 3
        elif m == 3:
            resultado = 2**(n + 3) - 3
        elif n == 0:
            resultado = ack(m - 1, 1)
        else:
            resultado = ack(m - 1, ack(m, n - 1))
        
        memo[(m, n)] = resultado
        return resultado
    
    return ack(m, n)

def contar_caminos_optimizado(filas, columnas):
    """
    Contar caminos en una cuadrícula con memoización
    """
    @lru_cache(maxsize=None)
    def contar(f, c):
        if f == 0 or c == 0:
            return 1
        
        return contar(f - 1, c) + contar(f, c - 1)
    
    return contar(filas, columnas)

# Ejemplo de uso
print("Fibonacci optimizado:")
for i in range(10):
    print(f"fib({i}) = {fibonacci_recursivo_optimizado(i)}")

print(f"\nAckermann(3, 4) = {ackermann_optimizado(3, 4)}")

print(f"\nCaminos en cuadrícula 3x3: {contar_caminos_optimizado(3, 3)}")
```

## Optimización de Recursión

### Técnicas de Optimización
1. **Memoización**: almacenar resultados de subproblemas
2. **Tail Recursion**: optimización de recursión de cola
3. **Poda**: eliminar ramas innecesarias del árbol de recursión
4. **Iteración**: convertir recursión en iteración cuando sea posible

### Evitar Problemas Comunes
- **Recursión infinita**: siempre incluir caso base
- **Stack overflow**: usar memoización o convertir a iterativo
- **Recálculo**: evitar resolver el mismo subproblema múltiples veces

## Resumen de la Clase

En esta clase has aprendido:

✅ **Conceptos fundamentales** de recursión y sus componentes
✅ **Implementación de backtracking** para problemas combinatorios
✅ **Optimización de funciones recursivas** con memoización
✅ **Aplicaciones prácticas** en problemas clásicos
✅ **Técnicas para evitar** problemas de rendimiento

## Próxima Clase

En la **Clase 9: Generadores e Iteradores**, aprenderás:
- Creación y uso de generadores
- Implementación de iteradores personalizados
- Generadores de expresiones y lazy evaluation
- Aplicaciones en procesamiento de datos

---

**Navegación del Curso:**
- [← Clase 7: Algoritmos de Ordenamiento](clase_7_algoritmos_ordenamiento.md)
- [Clase 9: Generadores e Iteradores →](clase_9_generadores_iteradores.md)
- [Volver al README del Módulo 3](README.md)
- [Volver al Índice Completo](../../INDICE_COMPLETO.md)
