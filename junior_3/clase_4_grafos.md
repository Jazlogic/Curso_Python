# 📚 Clase 4: Grafos y Algoritmos

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 3: Árboles Binarios](clase_3_arboles_binarios.md)
- **➡️ Siguiente**: [Clase 5: Tablas Hash](clase_5_tablas_hash.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender la representación de grafos
- Implementar algoritmos de búsqueda: DFS y BFS
- Dominar el algoritmo de Dijkstra para caminos más cortos
- Aplicar grafos en problemas de redes y mapas
- Analizar la complejidad temporal de algoritmos de grafos

---

## 📖 Contenido Teórico

### 1. Conceptos Fundamentales

#### **1.1 ¿Qué es un Grafo?**

Un **grafo** es una estructura de datos que consiste en un conjunto de nodos (vértices) conectados por enlaces (aristas). Los grafos se utilizan para modelar relaciones entre objetos.

**Terminología:**
- **Vértice (Nodo)**: Elemento del grafo
- **Arista (Edge)**: Conexión entre dos vértices
- **Grafo Dirigido**: Las aristas tienen dirección
- **Grafo No Dirigido**: Las aristas no tienen dirección
- **Grafo Ponderado**: Las aristas tienen pesos
- **Ciclo**: Camino que regresa al vértice inicial

#### **1.2 Tipos de Grafos**

1. **Grafo Simple**: Sin bucles ni aristas múltiples
2. **Grafo Completo**: Todos los vértices están conectados
3. **Grafo Bipartito**: Los vértices se dividen en dos conjuntos
4. **Grafo Árbol**: Grafo conectado sin ciclos
5. **Grafo Ciclo**: Grafo donde todos los vértices forman un ciclo

---

### 2. Representación de Grafos

#### **2.1 Matriz de Adyacencia**

```python
class GrafoMatriz:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.matriz = [[0] * num_vertices for _ in range(num_vertices)]
        self.es_dirigido = False
    
    def agregar_arista(self, origen, destino, peso=1):
        """Agrega una arista al grafo"""
        if 0 <= origen < self.num_vertices and 0 <= destino < self.num_vertices:
            self.matriz[origen][destino] = peso
            if not self.es_dirigido:
                self.matriz[destino][origen] = peso
    
    def eliminar_arista(self, origen, destino):
        """Elimina una arista del grafo"""
        if 0 <= origen < self.num_vertices and 0 <= destino < self.num_vertices:
            self.matriz[origen][destino] = 0
            if not self.es_dirigido:
                self.matriz[destino][origen] = 0
    
    def existe_arista(self, origen, destino):
        """Verifica si existe una arista"""
        if 0 <= origen < self.num_vertices and 0 <= destino < self.num_vertices:
            return self.matriz[origen][destino] != 0
        return False
    
    def obtener_peso(self, origen, destino):
        """Obtiene el peso de una arista"""
        if 0 <= origen < self.num_vertices and 0 <= destino < self.num_vertices:
            return self.matriz[origen][destino]
        return None
    
    def obtener_vecinos(self, vertice):
        """Obtiene los vecinos de un vértice"""
        if 0 <= vertice < self.num_vertices:
            vecinos = []
            for i in range(self.num_vertices):
                if self.matriz[vertice][i] != 0:
                    vecinos.append(i)
            return vecinos
        return []
    
    def __str__(self):
        resultado = "Matriz de Adyacencia:\n"
        resultado += "   " + " ".join(f"{i:2}" for i in range(self.num_vertices)) + "\n"
        for i in range(self.num_vertices):
            resultado += f"{i:2} " + " ".join(f"{self.matriz[i][j]:2}" for j in range(self.num_vertices)) + "\n"
        return resultado

# Probar grafo con matriz de adyacencia
grafo_matriz = GrafoMatriz(5)
print(f"Grafo inicial: {grafo_matriz}")

# Agregar aristas
grafo_matriz.agregar_arista(0, 1, 2)
grafo_matriz.agregar_arista(0, 2, 3)
grafo_matriz.agregar_arista(1, 2, 1)
grafo_matriz.agregar_arista(1, 3, 4)
grafo_matriz.agregar_arista(2, 3, 2)
grafo_matriz.agregar_arista(2, 4, 5)
grafo_matriz.agregar_arista(3, 4, 1)

print(f"Grafo después de agregar aristas: {grafo_matriz}")

# Verificar aristas
print(f"¿Existe arista (0,1)? {grafo_matriz.existe_arista(0, 1)}")
print(f"¿Existe arista (1,0)? {grafo_matriz.existe_arista(1, 0)}")
print(f"Peso de arista (0,2): {grafo_matriz.obtener_peso(0, 2)}")

# Obtener vecinos
print(f"Vecinos del vértice 2: {grafo_matriz.obtener_vecinos(2)}")
```

#### **2.2 Lista de Adyacencia**

```python
class GrafoLista:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.lista_adyacencia = [[] for _ in range(num_vertices)]
        self.es_dirigido = False
    
    def agregar_arista(self, origen, destino, peso=1):
        """Agrega una arista al grafo"""
        if 0 <= origen < self.num_vertices and 0 <= destino < self.num_vertices:
            self.lista_adyacencia[origen].append((destino, peso))
            if not self.es_dirigido:
                self.lista_adyacencia[destino].append((origen, peso))
    
    def eliminar_arista(self, origen, destino):
        """Elimina una arista del grafo"""
        if 0 <= origen < self.num_vertices and 0 <= destino < self.num_vertices:
            # Eliminar arista (origen, destino)
            self.lista_adyacencia[origen] = [
                (v, p) for v, p in self.lista_adyacencia[origen] if v != destino
            ]
            
            if not self.es_dirigido:
                # Eliminar arista (destino, origen)
                self.lista_adyacencia[destino] = [
                    (v, p) for v, p in self.lista_adyacencia[destino] if v != origen
                ]
    
    def obtener_vecinos(self, vertice):
        """Obtiene los vecinos de un vértice"""
        if 0 <= vertice < self.num_vertices:
            return self.lista_adyacencia[vertice]
        return []
    
    def obtener_grado(self, vertice):
        """Obtiene el grado de un vértice"""
        if 0 <= vertice < self.num_vertices:
            return len(self.lista_adyacencia[vertice])
        return 0
    
    def __str__(self):
        resultado = "Lista de Adyacencia:\n"
        for i in range(self.num_vertices):
            resultado += f"Vértice {i}: {self.lista_adyacencia[i]}\n"
        return resultado

# Probar grafo con lista de adyacencia
grafo_lista = GrafoLista(5)
print(f"Grafo inicial: {grafo_lista}")

# Agregar aristas
grafo_lista.agregar_arista(0, 1, 2)
grafo_lista.agregar_arista(0, 2, 3)
grafo_lista.agregar_arista(1, 2, 1)
grafo_lista.agregar_arista(1, 3, 4)
grafo_lista.agregar_arista(2, 3, 2)
grafo_lista.agregar_arista(2, 4, 5)
grafo_lista.agregar_arista(3, 4, 1)

print(f"Grafo después de agregar aristas: {grafo_lista}")

# Obtener información
print(f"Grado del vértice 2: {grafo_lista.obtener_grado(2)}")
print(f"Vecinos del vértice 1: {grafo_lista.obtener_vecinos(1)}")
```

---

### 3. Algoritmos de Búsqueda

#### **3.1 Búsqueda en Profundidad (DFS)**

```python
class GrafoDFS:
    def __init__(self, grafo):
        self.grafo = grafo
        self.visitados = set()
    
    def dfs_recursivo(self, vertice_inicial):
        """Búsqueda en profundidad recursiva"""
        self.visitados.clear()
        resultado = []
        self._dfs_recursivo_aux(vertice_inicial, resultado)
        return resultado
    
    def _dfs_recursivo_aux(self, vertice, resultado):
        """Método auxiliar para DFS recursivo"""
        if vertice in self.visitados:
            return
        
        self.visitados.add(vertice)
        resultado.append(vertice)
        
        # Obtener vecinos y ordenarlos para consistencia
        vecinos = sorted([v for v, _ in self.grafo.obtener_vecinos(vertice)])
        
        for vecino in vecinos:
            if vecino not in self.visitados:
                self._dfs_recursivo_aux(vecino, resultado)
    
    def dfs_iterativo(self, vertice_inicial):
        """Búsqueda en profundidad iterativa usando pila"""
        self.visitados.clear()
        resultado = []
        pila = [vertice_inicial]
        
        while pila:
            vertice = pila.pop()
            
            if vertice not in self.visitados:
                self.visitados.add(vertice)
                resultado.append(vertice)
                
                # Obtener vecinos y ordenarlos para consistencia
                vecinos = sorted([v for v, _ in self.grafo.obtener_vecinos(vertice)], reverse=True)
                
                for vecino in vecinos:
                    if vecino not in self.visitados:
                        pila.append(vecino)
        
        return resultado

# Probar DFS
grafo_dfs = GrafoLista(6)
grafo_dfs.agregar_arista(0, 1)
grafo_dfs.agregar_arista(0, 2)
grafo_dfs.agregar_arista(1, 3)
grafo_dfs.agregar_arista(1, 4)
grafo_dfs.agregar_arista(2, 5)

print(f"Grafo para DFS: {grafo_dfs}")

dfs_algoritmo = GrafoDFS(grafo_dfs)

# DFS recursivo
dfs_rec = dfs_algoritmo.dfs_recursivo(0)
print(f"DFS Recursivo desde vértice 0: {dfs_rec}")

# DFS iterativo
dfs_iter = dfs_algoritmo.dfs_iterativo(0)
print(f"DFS Iterativo desde vértice 0: {dfs_iter}")
```

#### **3.2 Búsqueda en Anchura (BFS)**

```python
class GrafoBFS:
    def __init__(self, grafo):
        self.grafo = grafo
        self.visitados = set()
    
    def bfs(self, vertice_inicial):
        """Búsqueda en anchura usando cola"""
        self.visitados.clear()
        resultado = []
        cola = [vertice_inicial]
        self.visitados.add(vertice_inicial)
        
        while cola:
            vertice = cola.pop(0)
            resultado.append(vertice)
            
            # Obtener vecinos y ordenarlos para consistencia
            vecinos = sorted([v for v, _ in self.grafo.obtener_vecinos(vertice)])
            
            for vecino in vecinos:
                if vecino not in self.visitados:
                    self.visitados.add(vecino)
                    cola.append(vecino)
        
        return resultado
    
    def bfs_por_niveles(self, vertice_inicial):
        """BFS que retorna nodos por niveles"""
        self.visitados.clear()
        niveles = []
        cola = [vertice_inicial]
        self.visitados.add(vertice_inicial)
        
        while cola:
            nivel_actual = []
            tamaño_nivel = len(cola)
            
            for _ in range(tamaño_nivel):
                vertice = cola.pop(0)
                nivel_actual.append(vertice)
                
                # Obtener vecinos y ordenarlos para consistencia
                vecinos = sorted([v for v, _ in self.grafo.obtener_vecinos(vertice)])
                
                for vecino in vecinos:
                    if vecino not in self.visitados:
                        self.visitados.add(vecino)
                        cola.append(vecino)
            
            niveles.append(nivel_actual)
        
        return niveles

# Probar BFS
grafo_bfs = GrafoLista(6)
grafo_bfs.agregar_arista(0, 1)
grafo_bfs.agregar_arista(0, 2)
grafo_bfs.agregar_arista(1, 3)
grafo_bfs.agregar_arista(1, 4)
grafo_bfs.agregar_arista(2, 5)

print(f"Grafo para BFS: {grafo_bfs}")

bfs_algoritmo = GrafoBFS(grafo_bfs)

# BFS simple
bfs_resultado = bfs_algoritmo.bfs(0)
print(f"BFS desde vértice 0: {bfs_resultado}")

# BFS por niveles
bfs_niveles = bfs_algoritmo.bfs_por_niveles(0)
print(f"BFS por niveles desde vértice 0:")
for i, nivel in enumerate(bfs_niveles):
    print(f"  Nivel {i}: {nivel}")
```

---

### 4. Algoritmo de Dijkstra

#### **4.1 Implementación del Algoritmo**

```python
import heapq

class GrafoDijkstra:
    def __init__(self, grafo):
        self.grafo = grafo
    
    def dijkstra(self, vertice_origen):
        """Algoritmo de Dijkstra para caminos más cortos"""
        if vertice_origen >= self.grafo.num_vertices:
            return None, None
        
        # Inicializar distancias y predecesores
        distancias = [float('inf')] * self.grafo.num_vertices
        predecesores = [-1] * self.grafo.num_vertices
        distancias[vertice_origen] = 0
        
        # Cola de prioridad para vértices no procesados
        cola_prioridad = [(0, vertice_origen)]
        vertices_procesados = set()
        
        while cola_prioridad:
            distancia_actual, vertice_actual = heapq.heappop(cola_prioridad)
            
            # Si ya procesamos este vértice, continuar
            if vertice_actual in vertices_procesados:
                continue
            
            vertices_procesados.add(vertice_actual)
            
            # Explorar vecinos del vértice actual
            for vecino, peso in self.grafo.obtener_vecinos(vertice_actual):
                if vecino in vertices_procesados:
                    continue
                
                nueva_distancia = distancia_actual + peso
                
                if nueva_distancia < distancias[vecino]:
                    distancias[vecino] = nueva_distancia
                    predecesores[vecino] = vertice_actual
                    heapq.heappush(cola_prioridad, (nueva_distancia, vecino))
        
        return distancias, predecesores
    
    def obtener_camino(self, predecesores, vertice_destino):
        """Reconstruye el camino desde el origen hasta el destino"""
        if predecesores[vertice_destino] == -1:
            return []
        
        camino = []
        vertice_actual = vertice_destino
        
        while vertice_actual != -1:
            camino.append(vertice_actual)
            vertice_actual = predecesores[vertice_actual]
        
        return list(reversed(camino))
    
    def mostrar_caminos(self, vertice_origen):
        """Muestra todos los caminos más cortos desde el origen"""
        distancias, predecesores = self.dijkstra(vertice_origen)
        
        if distancias is None:
            print("Vértice origen inválido")
            return
        
        print(f"Caminos más cortos desde el vértice {vertice_origen}:")
        print("-" * 50)
        
        for i in range(self.grafo.num_vertices):
            if i == vertice_origen:
                print(f"Vértice {i}: Origen (distancia: 0)")
            elif distancias[i] == float('inf'):
                print(f"Vértice {i}: No alcanzable")
            else:
                camino = self.obtener_camino(predecesores, i)
                print(f"Vértice {i}: {camino} (distancia: {distancias[i]})")

# Probar algoritmo de Dijkstra
grafo_dijkstra = GrafoLista(6)
grafo_dijkstra.agregar_arista(0, 1, 2)
grafo_dijkstra.agregar_arista(0, 2, 4)
grafo_dijkstra.agregar_arista(1, 2, 1)
grafo_dijkstra.agregar_arista(1, 3, 7)
grafo_dijkstra.agregar_arista(2, 3, 3)
grafo_dijkstra.agregar_arista(2, 4, 5)
grafo_dijkstra.agregar_arista(3, 4, 2)
grafo_dijkstra.agregar_arista(3, 5, 6)
grafo_dijkstra.agregar_arista(4, 5, 1)

print(f"Grafo para Dijkstra: {grafo_dijkstra}")

dijkstra_algoritmo = GrafoDijkstra(grafo_dijkstra)

# Calcular caminos más cortos
dijkstra_algoritmo.mostrar_caminos(0)
```

---

### 5. Aplicaciones Prácticas

#### **5.1 Sistema de Redes Sociales**

```python
class UsuarioRedSocial:
    def __init__(self, id_usuario, nombre):
        self.id = id_usuario
        self.nombre = nombre
        self.amigos = set()
    
    def agregar_amigo(self, amigo_id):
        self.amigos.add(amigo_id)
    
    def __str__(self):
        return f"Usuario {self.id}: {self.nombre}"

class RedSocial:
    def __init__(self):
        self.usuarios = {}
        self.grafo = GrafoLista(1000)  # Máximo 1000 usuarios
    
    def agregar_usuario(self, id_usuario, nombre):
        """Agrega un nuevo usuario a la red"""
        if id_usuario not in self.usuarios:
            self.usuarios[id_usuario] = UsuarioRedSocial(id_usuario, nombre)
            return True
        return False
    
    def agregar_amistad(self, id_usuario1, id_usuario2):
        """Establece una amistad entre dos usuarios"""
        if id_usuario1 in self.usuarios and id_usuario2 in self.usuarios:
            self.usuarios[id_usuario1].agregar_amigo(id_usuario2)
            self.usuarios[id_usuario2].agregar_amigo(id_usuario1)
            
            # Agregar arista al grafo
            self.grafo.agregar_arista(id_usuario1, id_usuario2)
            return True
        return False
    
    def obtener_amigos(self, id_usuario):
        """Obtiene la lista de amigos de un usuario"""
        if id_usuario in self.usuarios:
            return [self.usuarios[amigo_id].nombre for amigo_id in self.usuarios[id_usuario].amigos]
        return []
    
    def sugerir_amigos(self, id_usuario, num_sugerencias=3):
        """Sugiere amigos basándose en amigos de amigos"""
        if id_usuario not in self.usuarios:
            return []
        
        amigos_actuales = self.usuarios[id_usuario].amigos
        sugerencias = {}
        
        # Contar amigos de amigos
        for amigo_id in amigos_actuales:
            if amigo_id in self.usuarios:
                for amigo_del_amigo in self.usuarios[amigo_id].amigos:
                    if (amigo_del_amigo != id_usuario and 
                        amigo_del_amigo not in amigos_actuales):
                        sugerencias[amigo_del_amigo] = sugerencias.get(amigo_del_amigo, 0) + 1
        
        # Ordenar por número de amigos en común
        sugerencias_ordenadas = sorted(sugerencias.items(), key=lambda x: x[1], reverse=True)
        
        return [self.usuarios[user_id].nombre for user_id, _ in sugerencias_ordenadas[:num_sugerencias]]

# Probar red social
red = RedSocial()

# Agregar usuarios
red.agregar_usuario(1, "Ana")
red.agregar_usuario(2, "Bob")
red.agregar_usuario(3, "Carlos")
red.agregar_usuario(4, "Diana")
red.agregar_usuario(5, "Eva")

# Establecer amistades
red.agregar_amistad(1, 2)  # Ana - Bob
red.agregar_amistad(1, 3)  # Ana - Carlos
red.agregar_amistad(2, 4)  # Bob - Diana
red.agregar_amistad(3, 4)  # Carlos - Diana
red.agregar_amistad(4, 5)  # Diana - Eva

# Obtener información
print(f"Amigos de Ana: {red.obtener_amigos(1)}")
print(f"Amigos de Bob: {red.obtener_amigos(2)}")
print(f"Amigos de Diana: {red.obtener_amigos(4)}")

# Sugerir amigos
print(f"Sugerencias para Ana: {red.sugerir_amigos(1)}")
print(f"Sugerencias para Eva: {red.sugerir_amigos(5)}")
```

#### **5.2 Sistema de Navegación**

```python
class Ciudad:
    def __init__(self, nombre):
        self.nombre = nombre

class SistemaNavegacion:
    def __init__(self):
        self.ciudades = {}
        self.grafo = GrafoLista(100)  # Máximo 100 ciudades
        self.indice_ciudades = {}
        self.contador_ciudades = 0
    
    def agregar_ciudad(self, nombre):
        """Agrega una nueva ciudad al sistema"""
        if nombre not in self.indice_ciudades:
            ciudad = Ciudad(nombre)
            self.ciudades[self.contador_ciudades] = ciudad
            self.indice_ciudades[nombre] = self.contador_ciudades
            self.contador_ciudades += 1
            return True
        return False
    
    def agregar_ruta(self, ciudad1, ciudad2, distancia):
        """Agrega una ruta entre dos ciudades"""
        if ciudad1 in self.indice_ciudades and ciudad2 in self.indice_ciudades:
            id1 = self.indice_ciudades[ciudad1]
            id2 = self.indice_ciudades[ciudad2]
            self.grafo.agregar_arista(id1, id2, distancia)
            return True
        return False
    
    def encontrar_ruta_mas_corta(self, ciudad_origen, ciudad_destino):
        """Encuentra la ruta más corta entre dos ciudades"""
        if (ciudad_origen not in self.indice_ciudades or 
            ciudad_destino not in self.indice_ciudades):
            return None, None
        
        id_origen = self.indice_ciudades[ciudad_origen]
        id_destino = self.indice_ciudades[ciudad_destino]
        
        dijkstra_algoritmo = GrafoDijkstra(self.grafo)
        distancias, predecesores = dijkstra_algoritmo.dijkstra(id_origen)
        
        if distancias[id_destino] == float('inf'):
            return None, None
        
        # Reconstruir camino
        camino_ids = dijkstra_algoritmo.obtener_camino(predecesores, id_destino)
        camino_ciudades = [self.ciudades[id_ciudad].nombre for id_ciudad in camino_ids]
        
        return camino_ciudades, distancias[id_destino]
    
    def mostrar_ciudades_conectadas(self, ciudad):
        """Muestra todas las ciudades conectadas a una ciudad"""
        if ciudad not in self.indice_ciudades:
            print(f"Ciudad '{ciudad}' no encontrada")
            return
        
        id_ciudad = self.indice_ciudades[ciudad]
        vecinos = self.grafo.obtener_vecinos(id_ciudad)
        
        print(f"Ciudades conectadas a '{ciudad}':")
        for id_vecino, distancia in vecinos:
            nombre_vecino = self.ciudades[id_vecino].nombre
            print(f"  - {nombre_vecino} (distancia: {distancia} km)")

# Probar sistema de navegación
navegacion = SistemaNavegacion()

# Agregar ciudades
navegacion.agregar_ciudad("Madrid")
navegacion.agregar_ciudad("Barcelona")
navegacion.agregar_ciudad("Valencia")
navegacion.agregar_ciudad("Sevilla")
navegacion.agregar_ciudad("Bilbao")

# Agregar rutas
navegacion.agregar_ruta("Madrid", "Barcelona", 500)
navegacion.agregar_ruta("Madrid", "Valencia", 350)
navegacion.agregar_ruta("Madrid", "Sevilla", 400)
navegacion.agregar_ruta("Barcelona", "Valencia", 300)
navegacion.agregar_ruta("Valencia", "Sevilla", 600)
navegacion.agregar_ruta("Madrid", "Bilbao", 400)
navegacion.agregar_ruta("Barcelona", "Bilbao", 600)

# Encontrar rutas
print("=== Sistema de Navegación ===")
print()

# Ruta más corta
camino, distancia = navegacion.encontrar_ruta_mas_corta("Madrid", "Sevilla")
if camino:
    print(f"Ruta más corta de Madrid a Sevilla:")
    print(f"  Camino: {' -> '.join(camino)}")
    print(f"  Distancia total: {distancia} km")
else:
    print("No se encontró ruta")

print()

# Ciudades conectadas
navegacion.mostrar_ciudades_conectadas("Madrid")
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Implementar Grafo con Detección de Ciclos**

Crea un grafo que detecte ciclos:

```python
class GrafoConCiclos:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.lista_adyacencia = [[] for _ in range(num_vertices)]
    
    def agregar_arista(self, origen, destino):
        pass
    
    def tiene_ciclo(self):
        """Detecta si el grafo tiene ciclos"""
        pass
    
    def _dfs_ciclo(self, vertice, visitados, rec_stack):
        """DFS para detectar ciclos"""
        pass

# Implementar y probar la detección de ciclos
```

### **Ejercicio 2: Grafo Bipartito**

Implementa un grafo que verifique si es bipartito:

```python
class GrafoBipartito:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.lista_adyacencia = [[] for _ in range(num_vertices)]
    
    def es_bipartito(self):
        """Verifica si el grafo es bipartito"""
        pass
    
    def colorear_vertices(self):
        """Colorea los vértices en dos colores"""
        pass

# Implementar y probar el grafo bipartito
```

### **Ejercicio 3: Algoritmo de Prim para MST**

Implementa el algoritmo de Prim para árbol de expansión mínima:

```python
class GrafoMST:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.lista_adyacencia = [[] for _ in range(num_vertices)]
    
    def prim_mst(self, vertice_inicial):
        """Algoritmo de Prim para MST"""
        pass
    
    def mostrar_mst(self, mst):
        """Muestra el árbol de expansión mínima"""
        pass

# Implementar y probar el algoritmo de Prim
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Red de Computadoras**

Crea un sistema que implemente:

```python
class Computadora:
    def __init__(self, id, nombre, tipo):
        self.id = id
        self.nombre = nombre
        self.tipo = tipo  # 'servidor', 'cliente', 'router'

class RedComputadoras:
    def __init__(self):
        self.computadoras = {}
        self.grafo = GrafoLista(100)
    
    def agregar_computadora(self, computadora):
        pass
    
    def conectar_computadoras(self, id1, id2, latencia):
        pass
    
    def encontrar_ruta_optima(self, origen, destino):
        pass
    
    def analizar_topologia(self):
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. Redes de Computadoras**
```python
class Router:
    def __init__(self, id, nombre):
        self.id = id
        self.nombre = nombre
        self.tabla_rutas = {}
    
    def calcular_rutas(self, grafo):
        # Implementar algoritmo de enrutamiento
        pass
```

### **2. Redes Sociales**
```python
class AnalizadorRedSocial:
    def __init__(self, grafo):
        self.grafo = grafo
    
    def encontrar_comunidades(self):
        # Implementar detección de comunidades
        pass
    
    def calcular_centralidad(self):
        # Implementar métricas de centralidad
        pass
```

---

## 📊 Análisis de Complejidad

### **Algoritmos de Grafos:**

| Algoritmo | Complejidad Temporal | Complejidad Espacial |
|-----------|---------------------|----------------------|
| **DFS** | O(V + E) | O(V) |
| **BFS** | O(V + E) | O(V) |
| **Dijkstra** | O((V + E) log V) | O(V) |
| **Detección de Ciclos** | O(V + E) | O(V) |
| **Verificación Bipartito** | O(V + E) | O(V) |

**Nota:** V = número de vértices, E = número de aristas

---

## 📚 Recursos Adicionales

- [Python Graph Algorithms](https://networkx.github.io/)
- [Graph Visualization](https://visualgo.net/en/graphds)
- [Dijkstra's Algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los grafos modelan relaciones entre objetos usando vértices y aristas
- ✅ La matriz de adyacencia es eficiente para grafos densos
- ✅ La lista de adyacencia es eficiente para grafos dispersos
- ✅ DFS explora en profundidad, BFS explora en anchura
- ✅ El algoritmo de Dijkstra encuentra caminos más cortos en grafos ponderados

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre tablas hash

---

## 🚀 Siguiente Clase

En la **Clase 5: Tablas Hash**, aprenderás:
- Funciones hash y colisiones
- Implementación de diccionarios personalizados
- Resolución de colisiones: encadenamiento y direccionamiento abierto
- Análisis de rendimiento

---

**¡Excelente trabajo! Has dominado los grafos y algoritmos! 🎉✨**
