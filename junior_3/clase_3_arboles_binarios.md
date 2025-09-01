# 📚 Clase 3: Árboles Binarios

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 2: Pilas y Colas](clase_2_pilas_colas.md)
- **➡️ Siguiente**: [Clase 4: Grafos y Algoritmos](clase_4_grafos.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender conceptos de árboles y nodos
- Implementar árboles binarios de búsqueda (BST)
- Dominar recorridos: inorden, preorden, postorden
- Aplicar operaciones: inserción, eliminación, búsqueda
- Analizar la complejidad temporal de operaciones

---

## 📖 Contenido Teórico

### 1. Conceptos Fundamentales

#### **1.1 ¿Qué es un Árbol?**

Un **árbol** es una estructura de datos jerárquica que consiste en nodos conectados por enlaces. Cada nodo puede tener múltiples hijos, pero solo un padre (excepto la raíz).

**Terminología:**
- **Nodo**: Elemento del árbol que contiene datos
- **Raíz**: Nodo superior del árbol (sin padre)
- **Hoja**: Nodo sin hijos
- **Nivel**: Distancia desde la raíz
- **Altura**: Número máximo de niveles
- **Grado**: Número máximo de hijos de un nodo

#### **1.2 Árbol Binario**

Un **árbol binario** es un árbol donde cada nodo tiene como máximo dos hijos:
- **Hijo izquierdo**: Nodo hijo del lado izquierdo
- **Hijo derecho**: Nodo hijo del lado derecho

**Tipos de Árboles Binarios:**
1. **Árbol Binario Común**: Sin restricciones especiales
2. **Árbol Binario de Búsqueda (BST)**: Valores ordenados
3. **Árbol Binario Completo**: Todos los niveles llenos
4. **Árbol Binario Perfecto**: Todas las hojas al mismo nivel

---

### 2. Implementación de Nodos

#### **2.1 Nodo de Árbol Binario**

```python
class NodoArbol:
    def __init__(self, dato):
        self.dato = dato
        self.izquierdo = None
        self.derecho = None
        self.padre = None  # Opcional, para facilitar operaciones
    
    def __str__(self):
        return str(self.dato)
    
    def es_hoja(self):
        """Verifica si el nodo es una hoja"""
        return self.izquierdo is None and self.derecho is None
    
    def tiene_un_hijo(self):
        """Verifica si el nodo tiene exactamente un hijo"""
        return (self.izquierdo is None and self.derecho is not None) or \
               (self.izquierdo is not None and self.derecho is None)
    
    def tiene_dos_hijos(self):
        """Verifica si el nodo tiene dos hijos"""
        return self.izquierdo is not None and self.derecho is not None

# Crear nodos
raiz = NodoArbol(10)
raiz.izquierdo = NodoArbol(5)
raiz.derecho = NodoArbol(15)

# Configurar padres
raiz.izquierdo.padre = raiz
raiz.derecho.padre = raiz

print(f"Raíz: {raiz}")
print(f"Hijo izquierdo: {raiz.izquierdo}")
print(f"Hijo derecho: {raiz.derecho}")
print(f"¿Raíz es hoja? {raiz.es_hoja()}")
print(f"¿Hijo izquierdo es hoja? {raiz.izquierdo.es_hoja()}")
```

---

### 3. Árbol Binario de Búsqueda (BST)

#### **3.1 Implementación Básica**

```python
class ArbolBinarioBusqueda:
    def __init__(self):
        self.raiz = None
        self.tamaño = 0
    
    def __str__(self):
        if self.raiz is None:
            return "Árbol vacío"
        return self._visualizar_arbol(self.raiz, "", True)
    
    def _visualizar_arbol(self, nodo, prefijo, es_ultimo):
        """Método auxiliar para visualizar el árbol"""
        if nodo is None:
            return ""
        
        resultado = prefijo
        if es_ultimo:
            resultado += "└── "
        else:
            resultado += "├── "
        resultado += str(nodo.dato) + "\n"
        
        if nodo.izquierdo:
            resultado += self._visualizar_arbol(nodo.izquierdo, prefijo + ("    " if es_ultimo else "│   "), False)
        if nodo.derecho:
            resultado += self._visualizar_arbol(nodo.derecho, prefijo + ("    " if es_ultimo else "│   "), True)
        
        return resultado
    
    def __len__(self):
        return self.tamaño
    
    def esta_vacio(self):
        return self.raiz is None
    
    def insertar(self, dato):
        """Inserta un nuevo dato en el árbol"""
        if self.esta_vacio():
            self.raiz = NodoArbol(dato)
            self.tamaño = 1
            return True
        
        return self._insertar_recursivo(self.raiz, dato)
    
    def _insertar_recursivo(self, nodo, dato):
        """Método auxiliar recursivo para inserción"""
        if dato < nodo.dato:
            if nodo.izquierdo is None:
                nuevo_nodo = NodoArbol(dato)
                nuevo_nodo.padre = nodo
                nodo.izquierdo = nuevo_nodo
                self.tamaño += 1
                return True
            else:
                return self._insertar_recursivo(nodo.izquierdo, dato)
        elif dato > nodo.dato:
            if nodo.derecho is None:
                nuevo_nodo = NodoArbol(dato)
                nuevo_nodo.padre = nodo
                nodo.derecho = nuevo_nodo
                self.tamaño += 1
                return True
            else:
                return self._insertar_recursivo(nodo.derecho, dato)
        else:
            # El dato ya existe
            return False
    
    def buscar(self, dato):
        """Busca un dato en el árbol"""
        return self._buscar_recursivo(self.raiz, dato)
    
    def _buscar_recursivo(self, nodo, dato):
        """Método auxiliar recursivo para búsqueda"""
        if nodo is None:
            return None
        
        if dato == nodo.dato:
            return nodo
        elif dato < nodo.dato:
            return self._buscar_recursivo(nodo.izquierdo, dato)
        else:
            return self._buscar_recursivo(nodo.derecho, dato)
    
    def contiene(self, dato):
        """Verifica si el árbol contiene un dato"""
        return self.buscar(dato) is not None

# Probar el árbol BST
arbol = ArbolBinarioBusqueda()
print(f"Árbol inicial: {arbol}")

# Insertar elementos
elementos = [50, 30, 70, 20, 40, 60, 80, 10, 25, 35, 45, 55, 65, 75, 85]

for elemento in elementos:
    arbol.insertar(elemento)

print(f"Árbol después de insertar: {arbol}")
print(f"Tamaño del árbol: {len(arbol)}")

# Buscar elementos
print(f"¿Contiene 25? {arbol.contiene(25)}")
print(f"¿Contiene 90? {arbol.contiene(90)}")

nodo_encontrado = arbol.buscar(40)
if nodo_encontrado:
    print(f"Nodo encontrado: {nodo_encontrado}")
    print(f"¿Es hoja? {nodo_encontrado.es_hoja()}")
    print(f"¿Tiene un hijo? {nodo_encontrado.tiene_un_hijo()}")
```

---

### 4. Recorridos del Árbol

#### **4.1 Recorrido Inorden (LVR)**

```python
def recorrido_inorden(self):
    """Recorrido inorden: izquierda, raíz, derecha"""
    resultado = []
    self._inorden_recursivo(self.raiz, resultado)
    return resultado

def _inorden_recursivo(self, nodo, resultado):
    """Método auxiliar para recorrido inorden"""
    if nodo is not None:
        self._inorden_recursivo(nodo.izquierdo, resultado)
        resultado.append(nodo.dato)
        self._inorden_recursivo(nodo.derecho, resultado)

# Agregar métodos al árbol
ArbolBinarioBusqueda.recorrido_inorden = recorrido_inorden
ArbolBinarioBusqueda._inorden_recursivo = _inorden_recursivo

# Probar recorrido inorden
print("Recorrido inorden:")
inorden = arbol.recorrido_inorden()
print(inorden)
```

#### **4.2 Recorrido Preorden (VLR)**

```python
def recorrido_preorden(self):
    """Recorrido preorden: raíz, izquierda, derecha"""
    resultado = []
    self._preorden_recursivo(self.raiz, resultado)
    return resultado

def _preorden_recursivo(self, nodo, resultado):
    """Método auxiliar para recorrido preorden"""
    if nodo is not None:
        resultado.append(nodo.dato)
        self._preorden_recursivo(nodo.izquierdo, resultado)
        self._preorden_recursivo(nodo.derecho, resultado)

# Agregar métodos al árbol
ArbolBinarioBusqueda.recorrido_preorden = recorrido_preorden
ArbolBinarioBusqueda._preorden_recursivo = _preorden_recursivo

# Probar recorrido preorden
print("Recorrido preorden:")
preorden = arbol.recorrido_preorden()
print(preorden)
```

#### **4.3 Recorrido Postorden (LRV)**

```python
def recorrido_postorden(self):
    """Recorrido postorden: izquierda, derecha, raíz"""
    resultado = []
    self._postorden_recursivo(self.raiz, resultado)
    return resultado

def _postorden_recursivo(self, nodo, resultado):
    """Método auxiliar para recorrido postorden"""
    if nodo is not None:
        self._postorden_recursivo(nodo.izquierdo, resultado)
        self._postorden_recursivo(nodo.derecho, resultado)
        resultado.append(nodo.dato)

# Agregar métodos al árbol
ArbolBinarioBusqueda.recorrido_postorden = recorrido_postorden
ArbolBinarioBusqueda._postorden_recursivo = _postorden_recursivo

# Probar recorrido postorden
print("Recorrido postorden:")
postorden = arbol.recorrido_postorden()
print(postorden)
```

#### **4.4 Recorrido por Niveles (BFS)**

```python
def recorrido_por_niveles(self):
    """Recorrido por niveles usando BFS"""
    if self.esta_vacio():
        return []
    
    resultado = []
    cola = [self.raiz]
    
    while cola:
        nivel_actual = []
        tamaño_nivel = len(cola)
        
        for _ in range(tamaño_nivel):
            nodo = cola.pop(0)
            nivel_actual.append(nodo.dato)
            
            if nodo.izquierdo:
                cola.append(nodo.izquierdo)
            if nodo.derecho:
                cola.append(nodo.derecho)
        
        resultado.append(nivel_actual)
    
    return resultado

# Agregar método al árbol
ArbolBinarioBusqueda.recorrido_por_niveles = recorrido_por_niveles

# Probar recorrido por niveles
print("Recorrido por niveles:")
niveles = arbol.recorrido_por_niveles()
for i, nivel in enumerate(niveles):
    print(f"Nivel {i}: {nivel}")
```

---

### 5. Operaciones Avanzadas

#### **5.1 Encontrar Mínimo y Máximo**

```python
def encontrar_minimo(self):
    """Encuentra el valor mínimo en el árbol"""
    if self.esta_vacio():
        return None
    
    actual = self.raiz
    while actual.izquierdo:
        actual = actual.izquierdo
    
    return actual.dato

def encontrar_maximo(self):
    """Encuentra el valor máximo en el árbol"""
    if self.esta_vacio():
        return None
    
    actual = self.raiz
    while actual.derecho:
        actual = actual.derecho
    
    return actual.dato

# Agregar métodos al árbol
ArbolBinarioBusqueda.encontrar_minimo = encontrar_minimo
ArbolBinarioBusqueda.encontrar_maximo = encontrar_maximo

# Probar búsqueda de mínimo y máximo
print(f"Valor mínimo: {arbol.encontrar_minimo()}")
print(f"Valor máximo: {arbol.encontrar_maximo()}")
```

#### **5.2 Calcular Altura del Árbol**

```python
def altura(self):
    """Calcula la altura del árbol"""
    return self._altura_recursiva(self.raiz)

def _altura_recursiva(self, nodo):
    """Método auxiliar para calcular altura"""
    if nodo is None:
        return -1
    
    altura_izq = self._altura_recursiva(nodo.izquierdo)
    altura_der = self._altura_recursiva(nodo.derecho)
    
    return max(altura_izq, altura_der) + 1

# Agregar métodos al árbol
ArbolBinarioBusqueda.altura = altura
ArbolBinarioBusqueda._altura_recursiva = _altura_recursiva

# Probar cálculo de altura
print(f"Altura del árbol: {arbol.altura()}")
```

#### **5.3 Contar Nodos**

```python
def contar_nodos(self):
    """Cuenta el número total de nodos"""
    return self._contar_nodos_recursivo(self.raiz)

def _contar_nodos_recursivo(self, nodo):
    """Método auxiliar para contar nodos"""
    if nodo is None:
        return 0
    
    return 1 + self._contar_nodos_recursivo(nodo.izquierdo) + \
               self._contar_nodos_recursivo(nodo.derecho)

def contar_hojas(self):
    """Cuenta el número de hojas"""
    return self._contar_hojas_recursivo(self.raiz)

def _contar_hojas_recursivo(self, nodo):
    """Método auxiliar para contar hojas"""
    if nodo is None:
        return 0
    
    if nodo.es_hoja():
        return 1
    
    return self._contar_hojas_recursivo(nodo.izquierdo) + \
           self._contar_hojas_recursivo(nodo.derecho)

# Agregar métodos al árbol
ArbolBinarioBusqueda.contar_nodos = contar_nodos
ArbolBinarioBusqueda._contar_nodos_recursivo = _contar_nodos_recursivo
ArbolBinarioBusqueda.contar_hojas = contar_hojas
ArbolBinarioBusqueda._contar_hojas_recursivo = _contar_hojas_recursivo

# Probar conteo de nodos
print(f"Total de nodos: {arbol.contar_nodos()}")
print(f"Total de hojas: {arbol.contar_hojas()}")
```

---

### 6. Eliminación de Nodos

#### **6.1 Implementación de Eliminación**

```python
def eliminar(self, dato):
    """Elimina un nodo del árbol"""
    nodo_a_eliminar = self.buscar(dato)
    if nodo_a_eliminar is None:
        return False
    
    self._eliminar_nodo(nodo_a_eliminar)
    self.tamaño -= 1
    return True

def _eliminar_nodo(self, nodo):
    """Método auxiliar para eliminar nodo"""
    # Caso 1: Nodo es una hoja
    if nodo.es_hoja():
        self._eliminar_hoja(nodo)
    
    # Caso 2: Nodo tiene un hijo
    elif nodo.tiene_un_hijo():
        self._eliminar_nodo_con_un_hijo(nodo)
    
    # Caso 3: Nodo tiene dos hijos
    else:
        self._eliminar_nodo_con_dos_hijos(nodo)

def _eliminar_hoja(self, nodo):
    """Elimina un nodo hoja"""
    if nodo == self.raiz:
        self.raiz = None
    elif nodo == nodo.padre.izquierdo:
        nodo.padre.izquierdo = None
    else:
        nodo.padre.derecho = None

def _eliminar_nodo_con_un_hijo(self, nodo):
    """Elimina un nodo con un hijo"""
    hijo = nodo.izquierdo if nodo.izquierdo else nodo.derecho
    
    if nodo == self.raiz:
        self.raiz = hijo
        hijo.padre = None
    elif nodo == nodo.padre.izquierdo:
        nodo.padre.izquierdo = hijo
        hijo.padre = nodo.padre
    else:
        nodo.padre.derecho = hijo
        hijo.padre = nodo.padre

def _eliminar_nodo_con_dos_hijos(self, nodo):
    """Elimina un nodo con dos hijos"""
    # Encontrar el sucesor inorden (menor valor en subárbol derecho)
    sucesor = self._encontrar_sucesor(nodo)
    
    # Copiar el valor del sucesor al nodo actual
    nodo.dato = sucesor.dato
    
    # Eliminar el sucesor (que será una hoja o nodo con un hijo)
    if sucesor.es_hoja():
        self._eliminar_hoja(sucesor)
    else:
        self._eliminar_nodo_con_un_hijo(sucesor)

def _encontrar_sucesor(self, nodo):
    """Encuentra el sucesor inorden de un nodo"""
    actual = nodo.derecho
    while actual.izquierdo:
        actual = actual.izquierdo
    return actual

# Agregar métodos al árbol
ArbolBinarioBusqueda.eliminar = eliminar
ArbolBinarioBusqueda._eliminar_nodo = _eliminar_nodo
ArbolBinarioBusqueda._eliminar_hoja = _eliminar_hoja
ArbolBinarioBusqueda._eliminar_nodo_con_un_hijo = _eliminar_nodo_con_un_hijo
ArbolBinarioBusqueda._eliminar_nodo_con_dos_hijos = _eliminar_nodo_con_dos_hijos
ArbolBinarioBusqueda._encontrar_sucesor = _encontrar_sucesor

# Probar eliminación
print(f"\nEliminando el nodo 30...")
arbol.eliminar(30)
print(f"Árbol después de eliminar 30:")
print(arbol)

print(f"Recorrido inorden después de eliminar:")
print(arbol.recorrido_inorden())
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Implementar Árbol AVL Básico**

Crea un árbol AVL que mantenga el balance:

```python
class ArbolAVL(ArbolBinarioBusqueda):
    def __init__(self):
        super().__init__()
    
    def factor_balance(self, nodo):
        """Calcula el factor de balance de un nodo"""
        pass
    
    def rotar_derecha(self, nodo):
        """Realiza rotación derecha"""
        pass
    
    def rotar_izquierda(self, nodo):
        """Realiza rotación izquierda"""
        pass
    
    def balancear(self, nodo):
        """Balancea el árbol después de inserción"""
        pass

# Implementar y probar el árbol AVL
```

### **Ejercicio 2: Árbol de Expresiones**

Implementa un árbol para evaluar expresiones matemáticas:

```python
class NodoExpresion:
    def __init__(self, valor, tipo):
        self.valor = valor  # Número u operador
        self.tipo = tipo    # 'numero' o 'operador'
        self.izquierdo = None
        self.derecho = None

class ArbolExpresion:
    def __init__(self):
        self.raiz = None
    
    def construir_desde_postfija(self, expresion_postfija):
        """Construye árbol desde notación postfija"""
        pass
    
    def evaluar(self):
        """Evalúa la expresión del árbol"""
        pass

# Implementar y probar el árbol de expresiones
```

### **Ejercicio 3: Árbol de Decisión**

Crea un árbol de decisión simple:

```python
class NodoDecision:
    def __init__(self, pregunta):
        self.pregunta = pregunta
        self.izquierdo = None  # Respuesta "Sí"
        self.derecho = None    # Respuesta "No"

class ArbolDecision:
    def __init__(self):
        self.raiz = None
    
    def hacer_pregunta(self, nodo):
        """Hace una pregunta y navega por el árbol"""
        pass
    
    def agregar_decision(self, pregunta, respuesta_si, respuesta_no):
        """Agrega una nueva decisión al árbol"""
        pass

# Implementar y probar el árbol de decisión
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Contactos con BST**

Crea un sistema que implemente:

```python
class Contacto:
    def __init__(self, nombre, telefono, email):
        self.nombre = nombre
        self.telefono = telefono
        self.email = email
    
    def __lt__(self, otro):
        return self.nombre < otro.nombre

class AgendaContactos:
    def __init__(self):
        self.arbol = ArbolBinarioBusqueda()
    
    def agregar_contacto(self, contacto):
        """Agrega un contacto a la agenda"""
        pass
    
    def buscar_contacto(self, nombre):
        """Busca un contacto por nombre"""
        pass
    
    def eliminar_contacto(self, nombre):
        """Elimina un contacto por nombre"""
        pass
    
    def listar_contactos(self):
        """Lista todos los contactos en orden alfabético"""
        pass
    
    def contactos_por_letra(self, letra):
        """Encuentra contactos que empiecen con una letra"""
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. Base de Datos**
```python
class BaseDatosIndice:
    def __init__(self):
        self.indice = ArbolBinarioBusqueda()
    
    def insertar_registro(self, clave, datos):
        self.indice.insertar((clave, datos))
    
    def buscar_registro(self, clave):
        return self.indice.buscar(clave)
```

### **2. Sistema de Archivos**
```python
class SistemaArchivos:
    def __init__(self):
        self.directorios = ArbolBinarioBusqueda()
    
    def crear_directorio(self, nombre, ruta):
        # Crear estructura de directorios
        pass
    
    def buscar_archivo(self, nombre):
        # Buscar archivo en el árbol
        pass
```

---

## 📊 Análisis de Complejidad

### **Operaciones del BST:**

| Operación | Mejor Caso | Caso Promedio | Peor Caso |
|-----------|------------|----------------|-----------|
| **Búsqueda** | O(1) | O(log n) | O(n) |
| **Inserción** | O(1) | O(log n) | O(n) |
| **Eliminación** | O(1) | O(log n) | O(n) |
| **Recorrido** | O(n) | O(n) | O(n) |

**Nota:** El peor caso ocurre cuando el árbol se degenera en una lista enlazada.

---

## 📚 Recursos Adicionales

- [Python Binary Trees](https://realpython.com/python-binary-tree/)
- [Binary Tree Visualization](https://visualgo.net/en/bst)
- [Tree Traversal](https://en.wikipedia.org/wiki/Tree_traversal)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los árboles binarios son estructuras jerárquicas con máximo 2 hijos por nodo
- ✅ Los BST mantienen valores ordenados para búsquedas eficientes
- ✅ Los recorridos inorden, preorden y postorden visitan nodos en diferentes órdenes
- ✅ La inserción y búsqueda tienen complejidad O(log n) en el caso promedio
- ✅ La eliminación requiere manejar tres casos: hoja, un hijo, dos hijos

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre grafos y algoritmos

---

## 🚀 Siguiente Clase

En la **Clase 4: Grafos y Algoritmos**, aprenderás:
- Representación de grafos
- Algoritmos de búsqueda: DFS y BFS
- Algoritmo de Dijkstra para caminos más cortos
- Aplicaciones en redes y mapas

---

**¡Excelente trabajo! Has dominado los árboles binarios! 🎉✨**
