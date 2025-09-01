# Clase 6: Algoritmos de Búsqueda

## Objetivos de la Clase
- Comprender diferentes estrategias de búsqueda
- Implementar algoritmos de búsqueda eficientes
- Aplicar búsquedas en estructuras de datos complejas
- Optimizar algoritmos de búsqueda para diferentes escenarios

## Contenido Teórico

### ¿Qué son los Algoritmos de Búsqueda?
Los algoritmos de búsqueda son procedimientos sistemáticos para encontrar elementos específicos en una colección de datos. Su eficiencia depende de la estructura de datos y la estrategia utilizada.

**Tipos principales:**
- **Búsqueda secuencial**: revisar elementos uno por uno
- **Búsqueda por división**: dividir el espacio de búsqueda
- **Búsqueda heurística**: usar información adicional para guiar la búsqueda

### Complejidad de Búsquedas
- **Búsqueda lineal**: O(n) - revisar todos los elementos
- **Búsqueda binaria**: O(log n) - dividir por la mitad en cada paso
- **Búsqueda en árbol**: O(log n) para árboles balanceados, O(n) para árboles degenerados
- **Búsqueda en grafo**: O(V + E) donde V son vértices y E son aristas

## Implementación Práctica

### Búsqueda Lineal (Secuencial)

```python
def busqueda_lineal(lista, elemento):
    """
    Búsqueda lineal simple - O(n)
    Retorna el índice del elemento o -1 si no se encuentra
    """
    for i, item in enumerate(lista):
        if item == elemento:
            return i
    return -1

def busqueda_lineal_con_sentinel(lista, elemento):
    """
    Búsqueda lineal con centinela - O(n) pero más eficiente
    """
    # Agregar el elemento al final como centinela
    lista.append(elemento)
    i = 0
    
    while lista[i] != elemento:
        i += 1
    
    # Remover el centinela
    lista.pop()
    
    # Si encontramos el elemento antes del final, está en la lista original
    if i < len(lista):
        return i
    else:
        return -1

def busqueda_lineal_ordenada(lista_ordenada, elemento):
    """
    Búsqueda lineal en lista ordenada - puede parar antes
    """
    for i, item in enumerate(lista_ordenada):
        if item == elemento:
            return i
        elif item > elemento:  # Elemento no está en la lista
            break
    return -1
```

### Búsqueda Binaria

```python
def busqueda_binaria_iterativa(lista_ordenada, elemento):
    """
    Búsqueda binaria iterativa - O(log n)
    Requiere lista ordenada
    """
    izquierda, derecha = 0, len(lista_ordenada) - 1
    
    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        
        if lista_ordenada[medio] == elemento:
            return medio
        elif lista_ordenada[medio] < elemento:
            izquierda = medio + 1
        else:
            derecha = medio - 1
    
    return -1

def busqueda_binaria_recursiva(lista_ordenada, elemento, izquierda=0, derecha=None):
    """
    Búsqueda binaria recursiva - O(log n)
    """
    if derecha is None:
        derecha = len(lista_ordenada) - 1
    
    if izquierda > derecha:
        return -1
    
    medio = (izquierda + derecha) // 2
    
    if lista_ordenada[medio] == elemento:
        return medio
    elif lista_ordenada[medio] < elemento:
        return busqueda_binaria_recursiva(lista_ordenada, elemento, medio + 1, derecha)
    else:
        return busqueda_binaria_recursiva(lista_ordenada, elemento, izquierda, medio - 1)

def busqueda_binaria_primera_ocurrencia(lista_ordenada, elemento):
    """
    Búsqueda binaria para encontrar la primera ocurrencia
    Útil cuando hay elementos duplicados
    """
    izquierda, derecha = 0, len(lista_ordenada) - 1
    resultado = -1
    
    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        
        if lista_ordenada[medio] == elemento:
            resultado = medio
            derecha = medio - 1  # Buscar más a la izquierda
        elif lista_ordenada[medio] < elemento:
            izquierda = medio + 1
        else:
            derecha = medio - 1
    
    return resultado

def busqueda_binaria_ultima_ocurrencia(lista_ordenada, elemento):
    """
    Búsqueda binaria para encontrar la última ocurrencia
    """
    izquierda, derecha = 0, len(lista_ordenada) - 1
    resultado = -1
    
    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        
        if lista_ordenada[medio] == elemento:
            resultado = medio
            izquierda = medio + 1  # Buscar más a la derecha
        elif lista_ordenada[medio] < elemento:
            izquierda = medio + 1
        else:
            derecha = medio - 1
    
    return resultado
```

### Búsqueda en Árboles Binarios

```python
class NodoArbol:
    def __init__(self, dato):
        self.dato = dato
        self.izquierdo = None
        self.derecho = None

class ArbolBusqueda:
    def __init__(self):
        self.raiz = None
    
    def insertar(self, dato):
        """Insertar dato en el árbol"""
        if self.raiz is None:
            self.raiz = NodoArbol(dato)
        else:
            self._insertar_recursivo(self.raiz, dato)
    
    def _insertar_recursivo(self, nodo, dato):
        """Insertar recursivamente manteniendo orden BST"""
        if dato < nodo.dato:
            if nodo.izquierdo is None:
                nodo.izquierdo = NodoArbol(dato)
            else:
                self._insertar_recursivo(nodo.izquierdo, dato)
        else:
            if nodo.derecho is None:
                nodo.derecho = NodoArbol(dato)
            else:
                self._insertar_recursivo(nodo.derecho, dato)
    
    def buscar(self, dato):
        """Buscar dato en el árbol - O(log n) promedio"""
        return self._buscar_recursivo(self.raiz, dato)
    
    def _buscar_recursivo(self, nodo, dato):
        """Búsqueda recursiva en BST"""
        if nodo is None or nodo.dato == dato:
            return nodo
        
        if dato < nodo.dato:
            return self._buscar_recursivo(nodo.izquierdo, dato)
        else:
            return self._buscar_recursivo(nodo.derecho, dato)
    
    def buscar_iterativa(self, dato):
        """Búsqueda iterativa en BST"""
        nodo_actual = self.raiz
        
        while nodo_actual is not None:
            if nodo_actual.dato == dato:
                return nodo_actual
            elif dato < nodo_actual.dato:
                nodo_actual = nodo_actual.izquierdo
            else:
                nodo_actual = nodo_actual.derecho
        
        return None
    
    def buscar_minimo(self):
        """Encontrar el elemento mínimo"""
        if self.raiz is None:
            return None
        
        nodo_actual = self.raiz
        while nodo_actual.izquierdo is not None:
            nodo_actual = nodo_actual.izquierdo
        
        return nodo_actual.dato
    
    def buscar_maximo(self):
        """Encontrar el elemento máximo"""
        if self.raiz is None:
            return None
        
        nodo_actual = self.raiz
        while nodo_actual.derecho is not None:
            nodo_actual = nodo_actual.derecho
        
        return nodo_actual.dato
```

### Búsqueda en Grafos

```python
class Grafo:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.lista_adyacencia = [[] for _ in range(num_vertices)]
    
    def agregar_arista(self, origen, destino):
        """Agregar arista al grafo"""
        self.lista_adyacencia[origen].append(destino)
    
    def dfs_busqueda(self, vertice_inicial, elemento_buscar):
        """
        Búsqueda en profundidad (DFS) para encontrar un elemento
        """
        visitados = [False] * self.num_vertices
        return self._dfs_recursivo(vertice_inicial, elemento_buscar, visitados)
    
    def _dfs_recursivo(self, vertice, elemento_buscar, visitados):
        """DFS recursivo para búsqueda"""
        visitados[vertice] = True
        
        # Si encontramos el elemento
        if vertice == elemento_buscar:
            return vertice
        
        # Explorar todos los vecinos
        for vecino in self.lista_adyacencia[vertice]:
            if not visitados[vecino]:
                resultado = self._dfs_recursivo(vecino, elemento_buscar, visitados)
                if resultado is not None:
                    return resultado
        
        return None
    
    def bfs_busqueda(self, vertice_inicial, elemento_buscar):
        """
        Búsqueda en anchura (BFS) para encontrar un elemento
        """
        visitados = [False] * self.num_vertices
        cola = [vertice_inicial]
        visitados[vertice_inicial] = True
        
        while cola:
            vertice = cola.pop(0)
            
            # Si encontramos el elemento
            if vertice == elemento_buscar:
                return vertice
            
            # Explorar todos los vecinos
            for vecino in self.lista_adyacencia[vertice]:
                if not visitados[vecino]:
                    cola.append(vecino)
                    visitados[vecino] = True
        
        return None
    
    def busqueda_bidireccional(self, origen, destino):
        """
        Búsqueda bidireccional - busca desde ambos extremos
        """
        visitados_origen = [False] * self.num_vertices
        visitados_destino = [False] * self.num_vertices
        
        cola_origen = [origen]
        cola_destino = [destino]
        
        visitados_origen[origen] = True
        visitados_destino[destino] = True
        
        while cola_origen and cola_destino:
            # Explorar desde origen
            if cola_origen:
                vertice = cola_origen.pop(0)
                for vecino in self.lista_adyacencia[vertice]:
                    if not visitados_origen[vecino]:
                        visitados_origen[vecino] = True
                        cola_origen.append(vecino)
                        
                        # Si encontramos intersección
                        if visitados_destino[vecino]:
                            return vecino
            
            # Explorar desde destino
            if cola_destino:
                vertice = cola_destino.pop(0)
                for vecino in self.lista_adyacencia[vertice]:
                    if not visitados_destino[vecino]:
                        visitados_destino[vecino] = True
                        cola_destino.append(vecino)
                        
                        # Si encontramos intersección
                        if visitados_origen[vecino]:
                            return vecino
        
        return None  # No hay camino
```

### Búsqueda Heurística

```python
class NodoBusqueda:
    def __init__(self, estado, padre=None, accion=None, costo=0):
        self.estado = estado
        self.padre = padre
        self.accion = accion
        self.costo = costo
        self.heuristica = 0
    
    def __lt__(self, otro):
        return (self.costo + self.heuristica) < (otro.costo + otro.heuristica)

def busqueda_a_estrella(estado_inicial, estado_objetivo, obtener_vecinos, heuristica):
    """
    Algoritmo A* para búsqueda heurística
    """
    from heapq import heappush, heappop
    
    nodo_inicial = NodoBusqueda(estado_inicial)
    nodo_inicial.heuristica = heuristica(estado_inicial, estado_objetivo)
    
    frontera = [nodo_inicial]
    visitados = set()
    
    while frontera:
        nodo_actual = heappop(frontera)
        
        if nodo_actual.estado == estado_objetivo:
            return reconstruir_camino(nodo_actual)
        
        if nodo_actual.estado in visitados:
            continue
        
        visitados.add(nodo_actual.estado)
        
        # Explorar vecinos
        for accion, estado_vecino, costo_accion in obtener_vecinos(nodo_actual.estado):
            if estado_vecino not in visitados:
                nodo_vecino = NodoBusqueda(
                    estado_vecino,
                    nodo_actual,
                    accion,
                    nodo_actual.costo + costo_accion
                )
                nodo_vecino.heuristica = heuristica(estado_vecino, estado_objetivo)
                heappush(frontera, nodo_vecino)
    
    return None  # No se encontró camino

def reconstruir_camino(nodo_final):
    """Reconstruir el camino desde el nodo final"""
    camino = []
    nodo_actual = nodo_final
    
    while nodo_actual:
        camino.append((nodo_actual.estado, nodo_actual.accion))
        nodo_actual = nodo_actual.padre
    
    return list(reversed(camino))
```

## Ejercicios Prácticos

### Ejercicio 1: Búsqueda en Lista Ordenada con Rotación
Implementa búsqueda binaria en una lista que ha sido rotada:

```python
def buscar_en_lista_rotada(lista, elemento):
    """
    Buscar en lista ordenada que ha sido rotada
    Ejemplo: [4, 5, 6, 7, 0, 1, 2] (rotada en el índice 3)
    """
    izquierda, derecha = 0, len(lista) - 1
    
    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        
        if lista[medio] == elemento:
            return medio
        
        # La mitad izquierda está ordenada
        if lista[izquierda] <= lista[medio]:
            if lista[izquierda] <= elemento < lista[medio]:
                derecha = medio - 1
            else:
                izquierda = medio + 1
        # La mitad derecha está ordenada
        else:
            if lista[medio] < elemento <= lista[derecha]:
                izquierda = medio + 1
            else:
                derecha = medio - 1
    
    return -1

# Ejemplo de uso
lista_rotada = [4, 5, 6, 7, 0, 1, 2]
print(f"Buscando 0: {buscar_en_lista_rotada(lista_rotada, 0)}")  # 4
print(f"Buscando 3: {buscar_en_lista_rotada(lista_rotada, 3)}")  # -1
```

### Ejercicio 2: Búsqueda de Palabras en Texto
Implementa búsqueda eficiente de palabras en un texto:

```python
class BuscadorTexto:
    def __init__(self, texto):
        self.texto = texto
        self.palabras = texto.lower().split()
        self.indice_palabras = self._crear_indice()
    
    def _crear_indice(self):
        """Crear índice de palabras con sus posiciones"""
        indice = {}
        for i, palabra in enumerate(self.palabras):
            palabra_limpia = palabra.strip('.,!?;:')
            if palabra_limpia not in indice:
                indice[palabra_limpia] = []
            indice[palabra_limpia].append(i)
        return indice
    
    def buscar_palabra(self, palabra):
        """Buscar palabra en el texto"""
        palabra = palabra.lower().strip('.,!?;:')
        if palabra in self.indice_palabras:
            posiciones = self.indice_palabras[palabra]
            return [(pos, self.palabras[pos]) for pos in posiciones]
        return []
    
    def buscar_frase(self, frase):
        """Buscar frase completa en el texto"""
        palabras_frase = frase.lower().split()
        if len(palabras_frase) == 0:
            return []
        
        # Buscar primera palabra
        posiciones_primera = self.indice_palabras.get(palabras_frase[0], [])
        resultados = []
        
        for pos in posiciones_primera:
            # Verificar si la frase completa está en esta posición
            if pos + len(palabras_frase) <= len(self.palabras):
                frase_encontrada = self.palabras[pos:pos + len(palabras_frase)]
                if frase_encontrada == palabras_frase:
                    resultados.append((pos, ' '.join(frase_encontrada)))
        
        return resultados
    
    def estadisticas_busqueda(self):
        """Estadísticas del índice"""
        return {
            'total_palabras': len(self.palabras),
            'palabras_unicas': len(self.indice_palabras),
            'palabras_mas_frecuentes': sorted(
                [(palabra, len(posiciones)) for palabra, posiciones in self.indice_palabras.items()],
                key=lambda x: x[1],
                reverse=True
            )[:10]
        }

# Ejemplo de uso
texto = "Python es un lenguaje de programación. Python es fácil de aprender. Python es poderoso."
buscador = BuscadorTexto(texto)
print("Buscando 'Python':", buscador.buscar_palabra('Python'))
print("Buscando 'es fácil':", buscador.buscar_frase('es fácil'))
print("Estadísticas:", buscador.estadisticas_busqueda())
```

### Ejercicio 3: Sistema de Recomendaciones con Búsqueda
Implementa un sistema de recomendaciones basado en búsqueda:

```python
class Producto:
    def __init__(self, id, nombre, categoria, precio, tags):
        self.id = id
        self.nombre = nombre
        self.categoria = categoria
        self.precio = precio
        self.tags = set(tags)
    
    def __str__(self):
        return f"{self.nombre} (${self.precio})"

class SistemaRecomendaciones:
    def __init__(self):
        self.productos = []
        self.indice_categoria = {}
        self.indice_tags = {}
        self.indice_precio = []
    
    def agregar_producto(self, producto):
        """Agregar producto al sistema"""
        self.productos.append(producto)
        
        # Indexar por categoría
        if producto.categoria not in self.indice_categoria:
            self.indice_categoria[producto.categoria] = []
        self.indice_categoria[producto.categoria].append(producto)
        
        # Indexar por tags
        for tag in producto.tags:
            if tag not in self.indice_tags:
                self.indice_tags[tag] = []
            self.indice_tags[tag].append(producto)
        
        # Indexar por precio (mantener ordenado)
        self.indice_precio.append(producto)
        self.indice_precio.sort(key=lambda p: p.precio)
    
    def buscar_por_categoria(self, categoria):
        """Buscar productos por categoría"""
        return self.indice_categoria.get(categoria, [])
    
    def buscar_por_tags(self, tags):
        """Buscar productos que contengan todos los tags especificados"""
        if not tags:
            return []
        
        # Encontrar productos que tengan el primer tag
        productos_candidatos = set(self.indice_tags.get(tags[0], []))
        
        # Intersectar con productos que tengan los demás tags
        for tag in tags[1:]:
            productos_tag = set(self.indice_tags.get(tag, []))
            productos_candidatos &= productos_tag
        
        return list(productos_candidatos)
    
    def buscar_por_rango_precio(self, precio_min, precio_max):
        """Buscar productos en rango de precio usando búsqueda binaria"""
        # Encontrar límite inferior
        izquierda, derecha = 0, len(self.indice_precio) - 1
        inicio = len(self.indice_precio)
        
        while izquierda <= derecha:
            medio = (izquierda + derecha) // 2
            if self.indice_precio[medio].precio >= precio_min:
                inicio = medio
                derecha = medio - 1
            else:
                izquierda = medio + 1
        
        # Encontrar límite superior
        izquierda, derecha = 0, len(self.indice_precio) - 1
        fin = -1
        
        while izquierda <= derecha:
            medio = (izquierda + derecha) // 2
            if self.indice_precio[medio].precio <= precio_max:
                fin = medio
                izquierda = medio + 1
            else:
                derecha = medio - 1
        
        if inicio <= fin:
            return self.indice_precio[inicio:fin + 1]
        return []
    
    def recomendar_similares(self, producto, limite=5):
        """Recomendar productos similares basado en tags y categoría"""
        productos_similares = []
        
        # Buscar por categoría
        productos_categoria = self.buscar_por_categoria(producto.categoria)
        for p in productos_categoria:
            if p.id != producto.id:
                similitud = len(producto.tags & p.tags)  # Intersección de tags
                productos_similares.append((p, similitud))
        
        # Ordenar por similitud y retornar los mejores
        productos_similares.sort(key=lambda x: x[1], reverse=True)
        return [p[0] for p in productos_similares[:limite]]

# Ejemplo de uso
sistema = SistemaRecomendaciones()

# Agregar productos
sistema.agregar_producto(Producto(1, "Laptop Gaming", "Electrónicos", 1200, ["gaming", "portátil", "rápido"]))
sistema.agregar_producto(Producto(2, "Mouse Gaming", "Electrónicos", 80, ["gaming", "ergonómico"]))
sistema.agregar_producto(Producto(3, "Teclado Mecánico", "Electrónicos", 150, ["gaming", "mecánico", "ergonómico"]))
sistema.agregar_producto(Producto(4, "Libro Python", "Libros", 30, ["programación", "python", "educativo"]))

print("Productos gaming:", [str(p) for p in sistema.buscar_por_tags(["gaming"])])
print("Productos $50-$200:", [str(p) for p in sistema.buscar_por_rango_precio(50, 200)])
print("Similares a Laptop:", [str(p) for p in sistema.recomendar_similares(sistema.productos[0])])
```

## Resumen de la Clase

En esta clase has aprendido:

✅ **Algoritmos de búsqueda básicos** como lineal y binaria
✅ **Búsqueda en estructuras complejas** como árboles y grafos
✅ **Búsqueda heurística** con algoritmos como A*
✅ **Optimización de búsquedas** para diferentes escenarios
✅ **Aplicaciones prácticas** en sistemas de recomendaciones y búsqueda de texto

## Próxima Clase

En la **Clase 7: Algoritmos de Ordenamiento**, aprenderás:
- Algoritmos de ordenamiento básicos (bubble, selection, insertion)
- Algoritmos de ordenamiento avanzados (merge, quick, heap)
- Análisis de complejidad y estabilidad
- Ordenamiento en estructuras de datos complejas

---

**Navegación del Curso:**
- [← Clase 5: Tablas Hash](clase_5_tablas_hash.md)
- [Clase 7: Algoritmos de Ordenamiento →](clase_7_algoritmos_ordenamiento.md)
- [Volver al README del Módulo 3](README.md)
- [Volver al Índice Completo](../../INDICE_COMPLETO.md)
