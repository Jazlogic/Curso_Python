# 📚 Clase 1: Listas Enlazadas y Nodos

## 🧭 Navegación del Módulo

- **➡️ Siguiente**: [Clase 2: Pilas y Colas](clase_2_pilas_colas.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender el concepto de nodos y enlaces
- Implementar listas enlazadas simples y dobles
- Dominar operaciones básicas: inserción, eliminación, búsqueda
- Aplicar listas enlazadas en problemas reales
- Analizar la complejidad temporal de operaciones

---

## 📖 Contenido Teórico

### 1. Conceptos Fundamentales

#### **1.1 ¿Qué es una Lista Enlazada?**

Una **lista enlazada** es una estructura de datos que consiste en un conjunto de nodos, donde cada nodo contiene datos y una referencia (enlace) al siguiente nodo en la secuencia.

**Ventajas:**
- Inserción y eliminación eficientes en cualquier posición
- Tamaño dinámico
- No requiere memoria contigua

**Desventajas:**
- No hay acceso directo a elementos
- Uso de memoria adicional para enlaces
- No es eficiente para búsquedas aleatorias

#### **1.2 Tipos de Listas Enlazadas**

1. **Lista Enlazada Simple**: Cada nodo tiene un enlace al siguiente
2. **Lista Enlazada Doble**: Cada nodo tiene enlaces al anterior y siguiente
3. **Lista Enlazada Circular**: El último nodo enlaza al primero

---

### 2. Implementación de Nodos

#### **2.1 Nodo Básico**

```python
class Nodo:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None
    
    def __str__(self):
        return str(self.dato)

# Crear nodos
nodo1 = Nodo(10)
nodo2 = Nodo(20)
nodo3 = Nodo(30)

# Enlazar nodos
nodo1.siguiente = nodo2
nodo2.siguiente = nodo3

# Recorrer la lista
actual = nodo1
while actual:
    print(actual.dato, end=" -> ")
    actual = actual.siguiente
print("None")
```

#### **2.2 Nodo con Referencia Doble**

```python
class NodoDoble:
    def __init__(self, dato):
        self.dato = dato
        self.anterior = None
        self.siguiente = None
    
    def __str__(self):
        return str(self.dato)

# Crear nodos dobles
nodo1 = NodoDoble(10)
nodo2 = NodoDoble(20)
nodo3 = NodoDoble(30)

# Enlazar nodos (doble enlace)
nodo1.siguiente = nodo2
nodo2.anterior = nodo1
nodo2.siguiente = nodo3
nodo3.anterior = nodo2

# Recorrer hacia adelante
print("Hacia adelante:")
actual = nodo1
while actual:
    print(actual.dato, end=" -> ")
    actual = actual.siguiente
print("None")

# Recorrer hacia atrás
print("Hacia atrás:")
actual = nodo3
while actual:
    print(actual.dato, end=" -> ")
    actual = actual.anterior
print("None")
```

---

### 3. Lista Enlazada Simple

#### **3.1 Implementación Básica**

```python
class ListaEnlazada:
    def __init__(self):
        self.cabeza = None
        self.tamaño = 0
    
    def __str__(self):
        if self.esta_vacia():
            return "Lista vacía"
        
        elementos = []
        actual = self.cabeza
        while actual:
            elementos.append(str(actual.dato))
            actual = actual.siguiente
        
        return " -> ".join(elementos) + " -> None"
    
    def __len__(self):
        return self.tamaño
    
    def esta_vacia(self):
        return self.cabeza is None
    
    def agregar_al_inicio(self, dato):
        """Agrega un nodo al inicio de la lista"""
        nuevo_nodo = Nodo(dato)
        nuevo_nodo.siguiente = self.cabeza
        self.cabeza = nuevo_nodo
        self.tamaño += 1
    
    def agregar_al_final(self, dato):
        """Agrega un nodo al final de la lista"""
        nuevo_nodo = Nodo(dato)
        
        if self.esta_vacia():
            self.cabeza = nuevo_nodo
        else:
            actual = self.cabeza
            while actual.siguiente:
                actual = actual.siguiente
            actual.siguiente = nuevo_nodo
        
        self.tamaño += 1
    
    def insertar_en_posicion(self, dato, posicion):
        """Inserta un nodo en una posición específica"""
        if posicion < 0 or posicion > self.tamaño:
            raise IndexError("Posición fuera de rango")
        
        if posicion == 0:
            self.agregar_al_inicio(dato)
            return
        
        nuevo_nodo = Nodo(dato)
        actual = self.cabeza
        for _ in range(posicion - 1):
            actual = actual.siguiente
        
        nuevo_nodo.siguiente = actual.siguiente
        actual.siguiente = nuevo_nodo
        self.tamaño += 1
    
    def eliminar_del_inicio(self):
        """Elimina el primer nodo de la lista"""
        if self.esta_vacia():
            raise ValueError("No se puede eliminar de una lista vacía")
        
        dato = self.cabeza.dato
        self.cabeza = self.cabeza.siguiente
        self.tamaño -= 1
        return dato
    
    def eliminar_del_final(self):
        """Elimina el último nodo de la lista"""
        if self.esta_vacia():
            raise ValueError("No se puede eliminar de una lista vacía")
        
        if self.tamaño == 1:
            dato = self.cabeza.dato
            self.cabeza = None
            self.tamaño = 0
            return dato
        
        actual = self.cabeza
        while actual.siguiente.siguiente:
            actual = actual.siguiente
        
        dato = actual.siguiente.dato
        actual.siguiente = None
        self.tamaño -= 1
        return dato
    
    def eliminar_en_posicion(self, posicion):
        """Elimina un nodo en una posición específica"""
        if posicion < 0 or posicion >= self.tamaño:
            raise IndexError("Posición fuera de rango")
        
        if posicion == 0:
            return self.eliminar_del_inicio()
        
        actual = self.cabeza
        for _ in range(posicion - 1):
            actual = actual.siguiente
        
        dato = actual.siguiente.dato
        actual.siguiente = actual.siguiente.siguiente
        self.tamaño -= 1
        return dato
    
    def buscar(self, dato):
        """Busca un dato en la lista y retorna su posición"""
        actual = self.cabeza
        posicion = 0
        
        while actual:
            if actual.dato == dato:
                return posicion
            actual = actual.siguiente
            posicion += 1
        
        return -1  # No encontrado
    
    def obtener_en_posicion(self, posicion):
        """Obtiene el dato en una posición específica"""
        if posicion < 0 or posicion >= self.tamaño:
            raise IndexError("Posición fuera de rango")
        
        actual = self.cabeza
        for _ in range(posicion):
            actual = actual.siguiente
        
        return actual.dato
    
    def invertir(self):
        """Invierte el orden de los nodos en la lista"""
        anterior = None
        actual = self.cabeza
        
        while actual:
            siguiente = actual.siguiente
            actual.siguiente = anterior
            anterior = actual
            actual = siguiente
        
        self.cabeza = anterior

# Probar la lista enlazada
lista = ListaEnlazada()
print(f"Lista inicial: {lista}")

# Agregar elementos
lista.agregar_al_final(10)
lista.agregar_al_final(20)
lista.agregar_al_final(30)
print(f"Después de agregar: {lista}")

# Insertar en posición
lista.insertar_en_posicion(15, 1)
print(f"Después de insertar 15 en posición 1: {lista}")

# Buscar elemento
posicion = lista.buscar(20)
print(f"El elemento 20 está en la posición: {posicion}")

# Obtener elemento en posición
dato = lista.obtener_en_posicion(2)
print(f"Elemento en posición 2: {dato}")

# Invertir lista
lista.invertir()
print(f"Lista invertida: {lista}")

# Eliminar elementos
eliminado = lista.eliminar_del_final()
print(f"Eliminado del final: {eliminado}")
print(f"Después de eliminar: {lista}")
```

---

### 4. Lista Enlazada Doble

#### **4.1 Implementación Completa**

```python
class ListaEnlazadaDoble:
    def __init__(self):
        self.cabeza = None
        self.cola = None
        self.tamaño = 0
    
    def __str__(self):
        if self.esta_vacia():
            return "Lista vacía"
        
        elementos = []
        actual = self.cabeza
        while actual:
            elementos.append(str(actual.dato))
            actual = actual.siguiente
        
        return " <-> ".join(elementos)
    
    def __len__(self):
        return self.tamaño
    
    def esta_vacia(self):
        return self.cabeza is None
    
    def agregar_al_inicio(self, dato):
        """Agrega un nodo al inicio de la lista"""
        nuevo_nodo = NodoDoble(dato)
        
        if self.esta_vacia():
            self.cabeza = nuevo_nodo
            self.cola = nuevo_nodo
        else:
            nuevo_nodo.siguiente = self.cabeza
            self.cabeza.anterior = nuevo_nodo
            self.cabeza = nuevo_nodo
        
        self.tamaño += 1
    
    def agregar_al_final(self, dato):
        """Agrega un nodo al final de la lista"""
        nuevo_nodo = NodoDoble(dato)
        
        if self.esta_vacia():
            self.cabeza = nuevo_nodo
            self.cola = nuevo_nodo
        else:
            nuevo_nodo.anterior = self.cola
            self.cola.siguiente = nuevo_nodo
            self.cola = nuevo_nodo
        
        self.tamaño += 1
    
    def eliminar_del_inicio(self):
        """Elimina el primer nodo de la lista"""
        if self.esta_vacia():
            raise ValueError("No se puede eliminar de una lista vacía")
        
        dato = self.cabeza.dato
        
        if self.tamaño == 1:
            self.cabeza = None
            self.cola = None
        else:
            self.cabeza = self.cabeza.siguiente
            self.cabeza.anterior = None
        
        self.tamaño -= 1
        return dato
    
    def eliminar_del_final(self):
        """Elimina el último nodo de la lista"""
        if self.esta_vacia():
            raise ValueError("No se puede eliminar de una lista vacía")
        
        dato = self.cola.dato
        
        if self.tamaño == 1:
            self.cabeza = None
            self.cola = None
        else:
            self.cola = self.cola.anterior
            self.cola.siguiente = None
        
        self.tamaño -= 1
        return dato
    
    def recorrer_hacia_adelante(self):
        """Recorre la lista hacia adelante"""
        actual = self.cabeza
        while actual:
            yield actual.dato
            actual = actual.siguiente
    
    def recorrer_hacia_atras(self):
        """Recorre la lista hacia atrás"""
        actual = self.cola
        while actual:
            yield actual.dato
            actual = actual.anterior

# Probar lista doble
lista_doble = ListaEnlazadaDoble()
print(f"Lista doble inicial: {lista_doble}")

# Agregar elementos
lista_doble.agregar_al_final(10)
lista_doble.agregar_al_final(20)
lista_doble.agregar_al_final(30)
print(f"Después de agregar: {lista_doble}")

# Recorrer hacia adelante
print("Recorrido hacia adelante:")
for dato in lista_doble.recorrer_hacia_adelante():
    print(dato, end=" ")
print()

# Recorrer hacia atrás
print("Recorrido hacia atrás:")
for dato in lista_doble.recorrer_hacia_atras():
    print(dato, end=" ")
print()

# Eliminar del final
eliminado = lista_doble.eliminar_del_final()
print(f"\nEliminado del final: {eliminado}")
print(f"Después de eliminar: {lista_doble}")
```

---

### 5. Lista Enlazada Circular

#### **5.1 Implementación Básica**

```python
class ListaEnlazadaCircular:
    def __init__(self):
        self.cabeza = None
        self.tamaño = 0
    
    def __str__(self):
        if self.esta_vacia():
            return "Lista vacía"
        
        elementos = []
        actual = self.cabeza
        
        # Recorrer hasta volver al inicio
        elementos.append(str(actual.dato))
        actual = actual.siguiente
        
        while actual != self.cabeza:
            elementos.append(str(actual.dato))
            actual = actual.siguiente
        
        return " -> ".join(elementos) + " -> (inicio)"
    
    def __len__(self):
        return self.tamaño
    
    def esta_vacia(self):
        return self.cabeza is None
    
    def agregar_al_inicio(self, dato):
        """Agrega un nodo al inicio de la lista"""
        nuevo_nodo = Nodo(dato)
        
        if self.esta_vacia():
            nuevo_nodo.siguiente = nuevo_nodo  # Se enlaza consigo mismo
            self.cabeza = nuevo_nodo
        else:
            # Encontrar el último nodo
            actual = self.cabeza
            while actual.siguiente != self.cabeza:
                actual = actual.siguiente
            
            nuevo_nodo.siguiente = self.cabeza
            actual.siguiente = nuevo_nodo
            self.cabeza = nuevo_nodo
        
        self.tamaño += 1
    
    def agregar_al_final(self, dato):
        """Agrega un nodo al final de la lista"""
        nuevo_nodo = Nodo(dato)
        
        if self.esta_vacia():
            nuevo_nodo.siguiente = nuevo_nodo
            self.cabeza = nuevo_nodo
        else:
            nuevo_nodo.siguiente = self.cabeza
            actual = self.cabeza
            while actual.siguiente != self.cabeza:
                actual = actual.siguiente
            actual.siguiente = nuevo_nodo
        
        self.tamaño += 1
    
    def recorrer(self):
        """Recorre toda la lista circular"""
        if self.esta_vacia():
            return
        
        actual = self.cabeza
        yield actual.dato
        actual = actual.siguiente
        
        while actual != self.cabeza:
            yield actual.dato
            actual = actual.siguiente

# Probar lista circular
lista_circular = ListaEnlazadaCircular()
print(f"Lista circular inicial: {lista_circular}")

# Agregar elementos
lista_circular.agregar_al_final(10)
lista_circular.agregar_al_final(20)
lista_circular.agregar_al_final(30)
print(f"Después de agregar: {lista_circular}")

# Recorrer la lista
print("Recorrido completo:")
for dato in lista_circular.recorrer():
    print(dato, end=" ")
print()
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Implementar Lista Enlazada con Métodos Avanzados**

Crea una lista enlazada que incluya estos métodos adicionales:

```python
class ListaEnlazadaAvanzada(ListaEnlazada):
    def contar_ocurrencias(self, dato):
        """Cuenta cuántas veces aparece un dato en la lista"""
        pass
    
    def eliminar_duplicados(self):
        """Elimina nodos duplicados de la lista"""
        pass
    
    def obtener_mitad(self):
        """Retorna el nodo del medio de la lista"""
        pass
    
    def es_palindromo(self):
        """Verifica si la lista es un palíndromo"""
        pass

# Implementar y probar los métodos
```

### **Ejercicio 2: Lista Enlazada Ordenada**

Implementa una lista enlazada que mantenga los elementos ordenados:

```python
class ListaEnlazadaOrdenada(ListaEnlazada):
    def insertar_ordenado(self, dato):
        """Inserta un dato manteniendo el orden"""
        pass
    
    def ordenar(self):
        """Ordena la lista usando el algoritmo de burbuja"""
        pass
    
    def fusionar(self, otra_lista):
        """Fusiona dos listas ordenadas"""
        pass

# Crear y probar la lista ordenada
```

### **Ejercicio 3: Lista Enlazada con Índices**

Crea una lista enlazada que permita acceso por índice eficiente:

```python
class ListaEnlazadaConIndices:
    def __init__(self):
        self.cabeza = None
        self.tamaño = 0
        self.indices = {}  # Cache de índices
    
    def agregar_con_indice(self, dato, indice):
        """Agrega un dato en un índice específico"""
        pass
    
    def obtener_por_indice(self, indice):
        """Obtiene un dato por índice usando cache"""
        pass
    
    def actualizar_indices(self):
        """Actualiza el cache de índices"""
        pass

# Implementar y probar el sistema de índices
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Tareas con Prioridades**

Crea un sistema que implemente:

```python
class Tarea:
    def __init__(self, descripcion, prioridad, fecha_limite):
        self.descripcion = descripcion
        self.prioridad = prioridad  # 1=alta, 2=media, 3=baja
        self.fecha_limite = fecha_limite
        self.completada = False

class ListaTareas:
    def __init__(self):
        self.tareas_altas = ListaEnlazada()
        self.tareas_medias = ListaEnlazada()
        self.tareas_bajas = ListaEnlazada()
    
    def agregar_tarea(self, tarea):
        """Agrega una tarea según su prioridad"""
        pass
    
    def obtener_siguiente_tarea(self):
        """Obtiene la siguiente tarea de mayor prioridad"""
        pass
    
    def marcar_completada(self, descripcion):
        """Marca una tarea como completada"""
        pass
    
    def obtener_tareas_por_prioridad(self, prioridad):
        """Obtiene todas las tareas de una prioridad específica"""
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. Navegador Web**
```python
class HistorialNavegacion:
    def __init__(self):
        self.paginas = ListaEnlazadaDoble()
        self.actual = None
    
    def navegar_a(self, url):
        # Agregar nueva página
        pass
    
    def retroceder(self):
        # Ir a página anterior
        pass
    
    def avanzar(self):
        # Ir a página siguiente
        pass
```

### **2. Reproductor de Música**
```python
class Playlist:
    def __init__(self):
        self.canciones = ListaEnlazadaCircular()
        self.actual = None
    
    def agregar_cancion(self, cancion):
        pass
    
    def siguiente_cancion(self):
        pass
    
    def cancion_anterior(self):
        pass
```

---

## 📊 Análisis de Complejidad

### **Operaciones Básicas:**

| Operación | Lista Simple | Lista Doble | Lista Circular |
|-----------|--------------|--------------|----------------|
| **Inserción al inicio** | O(1) | O(1) | O(1) |
| **Inserción al final** | O(n) | O(1) | O(n) |
| **Eliminación del inicio** | O(1) | O(1) | O(1) |
| **Eliminación del final** | O(n) | O(1) | O(n) |
| **Búsqueda** | O(n) | O(n) | O(n) |
| **Acceso por posición** | O(n) | O(n) | O(n) |

---

## 📚 Recursos Adicionales

- [Python Linked Lists](https://realpython.com/linked-lists-python/)
- [Data Structures Visualization](https://visualgo.net/en/list)
- [Big O Complexity Chart](https://www.bigocheatsheet.com/)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Las listas enlazadas son estructuras dinámicas con nodos enlazados
- ✅ Cada nodo contiene datos y referencia(s) al siguiente/anterior
- ✅ Las listas dobles permiten recorrido bidireccional
- ✅ Las listas circulares forman un ciclo continuo
- ✅ La complejidad de acceso es O(n) pero inserción/eliminación O(1) en extremos

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre pilas y colas

---

## 🚀 Siguiente Clase

En la **Clase 2: Pilas y Colas**, aprenderás:
- Estructuras LIFO (Last In, First Out)
- Estructuras FIFO (First In, First Out)
- Implementación de pilas y colas
- Casos de uso en algoritmos y aplicaciones

---

**¡Excelente trabajo! Has dominado las listas enlazadas! 🎉✨**
