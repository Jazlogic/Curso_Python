# 📚 Clase 2: Pilas y Colas

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 1: Listas Enlazadas y Nodos](clase_1_listas_enlazadas.md)
- **➡️ Siguiente**: [Clase 3: Árboles Binarios](clase_3_arboles_binarios.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender las estructuras LIFO y FIFO
- Implementar pilas y colas desde cero
- Dominar casos de uso en algoritmos
- Aplicar pilas y colas en problemas reales
- Analizar la complejidad temporal de operaciones

---

## 📖 Contenido Teórico

### 1. Conceptos Fundamentales

#### **1.1 ¿Qué es una Pila (Stack)?**

Una **pila** es una estructura de datos que sigue el principio **LIFO** (Last In, First Out). Es como una pila de platos: el último plato colocado es el primero en ser retirado.

**Operaciones Principales:**
- `push()`: Agregar elemento al tope
- `pop()`: Retirar elemento del tope
- `peek()`: Ver elemento del tope sin retirarlo
- `is_empty()`: Verificar si está vacía
- `size()`: Obtener tamaño

**Casos de Uso:**
- Navegación web (botón atrás)
- Deshacer operaciones
- Evaluación de expresiones
- Recursión en programación

#### **1.2 ¿Qué es una Cola (Queue)?**

Una **cola** es una estructura de datos que sigue el principio **FIFO** (First In, First Out). Es como una fila de personas: el primero en llegar es el primero en ser atendido.

**Operaciones Principales:**
- `enqueue()`: Agregar elemento al final
- `dequeue()`: Retirar elemento del frente
- `front()`: Ver elemento del frente sin retirarlo
- `is_empty()`: Verificar si está vacía
- `size()`: Obtener tamaño

**Casos de Uso:**
- Procesamiento de tareas
- Búsqueda en anchura (BFS)
- Simulación de líneas de espera
- Buffers de datos

---

### 2. Implementación de Pilas

#### **2.1 Pila con Lista de Python**

```python
class Pila:
    def __init__(self):
        self.elementos = []
    
    def __str__(self):
        return f"Pila: {self.elementos}"
    
    def __len__(self):
        return len(self.elementos)
    
    def esta_vacia(self):
        return len(self.elementos) == 0
    
    def push(self, elemento):
        """Agrega un elemento al tope de la pila"""
        self.elementos.append(elemento)
        print(f"Elemento {elemento} agregado al tope")
    
    def pop(self):
        """Retira y retorna el elemento del tope"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer pop de una pila vacía")
        
        elemento = self.elementos.pop()
        print(f"Elemento {elemento} retirado del tope")
        return elemento
    
    def peek(self):
        """Retorna el elemento del tope sin retirarlo"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer peek de una pila vacía")
        
        return self.elementos[-1]
    
    def limpiar(self):
        """Limpia todos los elementos de la pila"""
        self.elementos.clear()
        print("Pila limpiada")
    
    def buscar(self, elemento):
        """Busca un elemento en la pila y retorna su posición desde el tope"""
        for i, elem in enumerate(reversed(self.elementos)):
            if elem == elemento:
                return i
        return -1

# Probar la pila
pila = Pila()
print(f"Pila inicial: {pila}")

# Agregar elementos
pila.push(10)
pila.push(20)
pila.push(30)
print(f"Después de agregar: {pila}")

# Ver tope
print(f"Elemento en el tope: {pila.peek()}")

# Retirar elementos
elemento = pila.pop()
print(f"Elemento retirado: {elemento}")
print(f"Después de pop: {pila}")

# Buscar elemento
posicion = pila.buscar(20)
print(f"Elemento 20 está a {posicion} posiciones del tope")
```

#### **2.2 Pila con Lista Enlazada**

```python
class PilaConListaEnlazada:
    def __init__(self):
        self.cabeza = None
        self.tamaño = 0
    
    def __str__(self):
        if self.esta_vacia():
            return "Pila vacía"
        
        elementos = []
        actual = self.cabeza
        while actual:
            elementos.append(str(actual.dato))
            actual = actual.siguiente
        
        return f"Pila: {' -> '.join(reversed(elementos))}"
    
    def __len__(self):
        return self.tamaño
    
    def esta_vacia(self):
        return self.cabeza is None
    
    def push(self, elemento):
        """Agrega un elemento al tope de la pila"""
        nuevo_nodo = Nodo(elemento)
        nuevo_nodo.siguiente = self.cabeza
        self.cabeza = nuevo_nodo
        self.tamaño += 1
        print(f"Elemento {elemento} agregado al tope")
    
    def pop(self):
        """Retira y retorna el elemento del tope"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer pop de una pila vacía")
        
        elemento = self.cabeza.dato
        self.cabeza = self.cabeza.siguiente
        self.tamaño -= 1
        print(f"Elemento {elemento} retirado del tope")
        return elemento
    
    def peek(self):
        """Retorna el elemento del tope sin retirarlo"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer peek de una pila vacía")
        
        return self.cabeza.dato

# Probar pila con lista enlazada
pila_linked = PilaConListaEnlazada()
print(f"Pila inicial: {pila_linked}")

# Agregar elementos
pila_linked.push(100)
pila_linked.push(200)
pila_linked.push(300)
print(f"Después de agregar: {pila_linked}")

# Ver tope
print(f"Elemento en el tope: {pila_linked.peek()}")

# Retirar elementos
elemento = pila_linked.pop()
print(f"Elemento retirado: {elemento}")
print(f"Después de pop: {pila_linked}")
```

---

### 3. Implementación de Colas

#### **3.1 Cola Básica con Lista**

```python
class Cola:
    def __init__(self):
        self.elementos = []
    
    def __str__(self):
        return f"Cola: {self.elementos}"
    
    def __len__(self):
        return len(self.elementos)
    
    def esta_vacia(self):
        return len(self.elementos) == 0
    
    def enqueue(self, elemento):
        """Agrega un elemento al final de la cola"""
        self.elementos.append(elemento)
        print(f"Elemento {elemento} agregado al final")
    
    def dequeue(self):
        """Retira y retorna el elemento del frente"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer dequeue de una cola vacía")
        
        elemento = self.elementos.pop(0)
        print(f"Elemento {elemento} retirado del frente")
        return elemento
    
    def front(self):
        """Retorna el elemento del frente sin retirarlo"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer front de una cola vacía")
        
        return self.elementos[0]
    
    def back(self):
        """Retorna el elemento del final sin retirarlo"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer back de una cola vacía")
        
        return self.elementos[-1]
    
    def limpiar(self):
        """Limpia todos los elementos de la cola"""
        self.elementos.clear()
        print("Cola limpiada")

# Probar la cola
cola = Cola()
print(f"Cola inicial: {cola}")

# Agregar elementos
cola.enqueue("Ana")
cola.enqueue("Bob")
cola.enqueue("Carlos")
print(f"Después de agregar: {cola}")

# Ver frente y final
print(f"Elemento en el frente: {cola.front()}")
print(f"Elemento en el final: {cola.back()}")

# Retirar elementos
elemento = cola.dequeue()
print(f"Elemento retirado: {elemento}")
print(f"Después de dequeue: {cola}")
```

#### **3.2 Cola con Lista Enlazada**

```python
class ColaConListaEnlazada:
    def __init__(self):
        self.frente = None
        self.final = None
        self.tamaño = 0
    
    def __str__(self):
        if self.esta_vacia():
            return "Cola vacía"
        
        elementos = []
        actual = self.frente
        while actual:
            elementos.append(str(actual.dato))
            actual = actual.siguiente
        
        return f"Cola: {' -> '.join(elementos)}"
    
    def __len__(self):
        return self.tamaño
    
    def esta_vacia(self):
        return self.frente is None
    
    def enqueue(self, elemento):
        """Agrega un elemento al final de la cola"""
        nuevo_nodo = Nodo(elemento)
        
        if self.esta_vacia():
            self.frente = nuevo_nodo
            self.final = nuevo_nodo
        else:
            self.final.siguiente = nuevo_nodo
            self.final = nuevo_nodo
        
        self.tamaño += 1
        print(f"Elemento {elemento} agregado al final")
    
    def dequeue(self):
        """Retira y retorna el elemento del frente"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer dequeue de una cola vacía")
        
        elemento = self.frente.dato
        
        if self.frente == self.final:
            self.frente = None
            self.final = None
        else:
            self.frente = self.frente.siguiente
        
        self.tamaño -= 1
        print(f"Elemento {elemento} retirado del frente")
        return elemento
    
    def front(self):
        """Retorna el elemento del frente sin retirarlo"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer front de una cola vacía")
        
        return self.frente.dato
    
    def back(self):
        """Retorna el elemento del final sin retirarlo"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer back de una cola vacía")
        
        return self.final.dato

# Probar cola con lista enlazada
cola_linked = ColaConListaEnlazada()
print(f"Cola inicial: {cola_linked}")

# Agregar elementos
cola_linked.enqueue("Primero")
cola_linked.enqueue("Segundo")
cola_linked.enqueue("Tercero")
print(f"Después de agregar: {cola_linked}")

# Ver frente y final
print(f"Elemento en el frente: {cola_linked.front()}")
print(f"Elemento en el final: {cola_linked.back()}")

# Retirar elementos
elemento = cola_linked.dequeue()
print(f"Elemento retirado: {elemento}")
print(f"Después de dequeue: {cola_linked}")
```

---

### 4. Cola de Prioridad

#### **4.1 Implementación Básica**

```python
class ColaPrioridad:
    def __init__(self):
        self.elementos = []
    
    def __str__(self):
        return f"Cola de Prioridad: {self.elementos}"
    
    def __len__(self):
        return len(self.elementos)
    
    def esta_vacia(self):
        return len(self.elementos) == 0
    
    def enqueue(self, elemento, prioridad):
        """Agrega un elemento con su prioridad"""
        # Prioridad más baja = mayor prioridad
        self.elementos.append((prioridad, elemento))
        # Ordenar por prioridad (menor número = mayor prioridad)
        self.elementos.sort(key=lambda x: x[0])
        print(f"Elemento {elemento} agregado con prioridad {prioridad}")
    
    def dequeue(self):
        """Retira y retorna el elemento de mayor prioridad"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer dequeue de una cola vacía")
        
        prioridad, elemento = self.elementos.pop(0)
        print(f"Elemento {elemento} (prioridad {prioridad}) retirado")
        return elemento
    
    def peek(self):
        """Retorna el elemento de mayor prioridad sin retirarlo"""
        if self.esta_vacia():
            raise IndexError("No se puede hacer peek de una cola vacía")
        
        prioridad, elemento = self.elementos[0]
        return elemento

# Probar cola de prioridad
cola_prioridad = ColaPrioridad()
print(f"Cola de prioridad inicial: {cola_prioridad}")

# Agregar elementos con prioridades
cola_prioridad.enqueue("Tarea urgente", 1)
cola_prioridad.enqueue("Tarea normal", 3)
cola_prioridad.enqueue("Tarea importante", 2)
print(f"Después de agregar: {cola_prioridad}")

# Retirar elementos (por prioridad)
while not cola_prioridad.esta_vacia():
    elemento = cola_prioridad.dequeue()
    print(f"Procesando: {elemento}")
```

---

### 5. Aplicaciones Prácticas

#### **5.1 Evaluador de Expresiones con Pila**

```python
class EvaluadorExpresiones:
    def __init__(self):
        self.operadores = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}
    
    def evaluar_expresion(self, expresion):
        """Evalúa una expresión matemática en notación postfija"""
        pila = Pila()
        tokens = expresion.split()
        
        for token in tokens:
            if token.isdigit():
                pila.push(int(token))
            elif token in self.operadores:
                if len(pila) < 2:
                    raise ValueError("Expresión inválida")
                
                b = pila.pop()
                a = pila.pop()
                
                if token == '+':
                    resultado = a + b
                elif token == '-':
                    resultado = a - b
                elif token == '*':
                    resultado = a * b
                elif token == '/':
                    if b == 0:
                        raise ValueError("División por cero")
                    resultado = a / b
                elif token == '^':
                    resultado = a ** b
                
                pila.push(resultado)
            else:
                raise ValueError(f"Token inválido: {token}")
        
        if len(pila) != 1:
            raise ValueError("Expresión inválida")
        
        return pila.pop()

# Probar evaluador de expresiones
evaluador = EvaluadorExpresiones()

# Expresión: 3 4 + 2 * (equivalente a (3 + 4) * 2)
resultado = evaluador.evaluar_expresion("3 4 + 2 *")
print(f"Resultado de '3 4 + 2 *': {resultado}")

# Expresión: 5 2 ^ 3 + (equivalente a 5^2 + 3)
resultado = evaluador.evaluar_expresion("5 2 ^ 3 +")
print(f"Resultado de '5 2 ^ 3 +': {resultado}")
```

#### **5.2 Simulador de Navegación Web**

```python
class NavegadorWeb:
    def __init__(self):
        self.historial_adelante = Pila()
        self.historial_atras = Pila()
        self.pagina_actual = None
    
    def navegar_a(self, url):
        """Navega a una nueva URL"""
        if self.pagina_actual:
            self.historial_atras.push(self.pagina_actual)
        
        self.pagina_actual = url
        self.historial_adelante.limpiar()  # Limpiar historial hacia adelante
        print(f"Navegando a: {url}")
    
    def retroceder(self):
        """Retrocede a la página anterior"""
        if self.historial_atras.esta_vacia():
            print("No hay páginas para retroceder")
            return None
        
        if self.pagina_actual:
            self.historial_adelante.push(self.pagina_actual)
        
        self.pagina_actual = self.historial_atras.pop()
        print(f"Retrocediendo a: {self.pagina_actual}")
        return self.pagina_actual
    
    def avanzar(self):
        """Avanza a la página siguiente"""
        if self.historial_adelante.esta_vacia():
            print("No hay páginas para avanzar")
            return None
        
        if self.pagina_actual:
            self.historial_atras.push(self.pagina_actual)
        
        self.pagina_actual = self.historial_adelante.pop()
        print(f"Avanzando a: {self.pagina_actual}")
        return self.pagina_actual
    
    def mostrar_estado(self):
        """Muestra el estado actual del navegador"""
        print(f"\n=== Estado del Navegador ===")
        print(f"Página actual: {self.pagina_actual}")
        print(f"Páginas para retroceder: {len(self.historial_atras)}")
        print(f"Páginas para avanzar: {len(self.historial_adelante)}")

# Probar navegador web
navegador = NavegadorWeb()

# Navegar a varias páginas
navegador.navegar_a("google.com")
navegador.navegar_a("youtube.com")
navegador.navegar_a("github.com")

navegador.mostrar_estado()

# Retroceder
navegador.retroceder()
navegador.mostrar_estado()

# Avanzar
navegador.avanzar()
navegador.mostrar_estado()
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Implementar Pila con Capacidad Limitada**

Crea una pila que tenga un tamaño máximo:

```python
class PilaLimitada:
    def __init__(self, capacidad_maxima):
        self.capacidad_maxima = capacidad_maxima
        self.elementos = []
    
    def push(self, elemento):
        """Agrega elemento solo si hay espacio"""
        pass
    
    def esta_llena(self):
        """Verifica si la pila está llena"""
        pass
    
    def espacio_disponible(self):
        """Retorna el espacio disponible"""
        pass

# Implementar y probar la pila limitada
```

### **Ejercicio 2: Cola Circular**

Implementa una cola circular que reutilice espacios:

```python
class ColaCircular:
    def __init__(self, capacidad):
        self.capacidad = capacidad
        self.elementos = [None] * capacidad
        self.frente = 0
        self.final = 0
        self.tamaño = 0
    
    def enqueue(self, elemento):
        """Agrega elemento a la cola circular"""
        pass
    
    def dequeue(self):
        """Retira elemento de la cola circular"""
        pass
    
    def esta_llena(self):
        """Verifica si la cola está llena"""
        pass

# Implementar y probar la cola circular
```

### **Ejercicio 3: Pila de Mínimos**

Crea una pila que siempre retorne el elemento mínimo:

```python
class PilaMinimos:
    def __init__(self):
        self.elementos = []
        self.minimos = []
    
    def push(self, elemento):
        """Agrega elemento y actualiza el mínimo"""
        pass
    
    def pop(self):
        """Retira elemento y actualiza el mínimo"""
        pass
    
    def get_min(self):
        """Retorna el elemento mínimo"""
        pass

# Implementar y probar la pila de mínimos
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Impresiones**

Crea un sistema que implemente:

```python
class TrabajoImpresion:
    def __init__(self, nombre, paginas, prioridad):
        self.nombre = nombre
        self.paginas = paginas
        self.prioridad = prioridad  # 1=alta, 2=normal, 3=baja
        self.timestamp = time.time()

class GestorImpresion:
    def __init__(self):
        self.cola_prioridad = ColaPrioridad()
        self.historial = Pila()
    
    def agregar_trabajo(self, trabajo):
        """Agrega un trabajo de impresión"""
        pass
    
    def procesar_siguiente(self):
        """Procesa el siguiente trabajo"""
        pass
    
    def cancelar_trabajo(self, nombre):
        """Cancela un trabajo específico"""
        pass
    
    def mostrar_estado(self):
        """Muestra el estado de la cola"""
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. Sistema Operativo**
```python
class GestorProcesos:
    def __init__(self):
        self.cola_listos = Cola()
        self.cola_bloqueados = Cola()
    
    def nuevo_proceso(self, proceso):
        self.cola_listos.enqueue(proceso)
    
    def ejecutar_proceso(self):
        return self.cola_listos.dequeue()
```

### **2. Compilador**
```python
class AnalizadorSintactico:
    def __init__(self):
        self.pila = Pila()
    
    def analizar_tokens(self, tokens):
        for token in tokens:
            if token == '(':
                self.pila.push(token)
            elif token == ')':
                if self.pila.esta_vacia():
                    return False
                self.pila.pop()
        return self.pila.esta_vacia()
```

---

## 📊 Análisis de Complejidad

### **Operaciones de Pila:**

| Operación | Complejidad |
|-----------|-------------|
| **push()** | O(1) |
| **pop()** | O(1) |
| **peek()** | O(1) |
| **is_empty()** | O(1) |
| **size()** | O(1) |

### **Operaciones de Cola:**

| Operación | Complejidad |
|-----------|-------------|
| **enqueue()** | O(1) |
| **dequeue()** | O(1) |
| **front()** | O(1) |
| **back()** | O(1) |
| **is_empty()** | O(1) |

---

## 📚 Recursos Adicionales

- [Python Stacks and Queues](https://realpython.com/queue-in-python/)
- [Data Structures Visualization](https://visualgo.net/en/stack)
- [Stack vs Queue](https://www.geeksforgeeks.org/difference-between-stack-and-queue/)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Las pilas siguen el principio LIFO (Last In, First Out)
- ✅ Las colas siguen el principio FIFO (First In, First Out)
- ✅ Las pilas son ideales para navegación y deshacer operaciones
- ✅ Las colas son perfectas para procesamiento secuencial
- ✅ Ambas estructuras tienen operaciones O(1) para inserción/eliminación

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre árboles binarios

---

## 🚀 Siguiente Clase

En la **Clase 3: Árboles Binarios**, aprenderás:
- Conceptos de árboles y nodos
- Árboles binarios de búsqueda (BST)
- Recorridos: inorden, preorden, postorden
- Operaciones: inserción, eliminación, búsqueda

---

**¡Excelente trabajo! Has dominado las pilas y colas! 🎉✨**
