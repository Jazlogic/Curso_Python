# ✨ Clase 8: Métodos Especiales

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 7: Encapsulación](clase_7_encapsulacion.md)
- **➡️ Siguiente**: [Clase 9: Decoradores Avanzados](clase_9_decoradores_avanzados.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender los métodos mágicos en Python
- Implementar operadores personalizados
- Crear conversiones de tipos personalizadas
- Implementar representación de objetos
- Crear comparaciones personalizadas

---

## 📖 Contenido Teórico

### 1. Métodos Mágicos Básicos

Los **métodos mágicos** (o métodos especiales) permiten personalizar el comportamiento de las clases con operadores y funciones integradas.

#### **1.1 Constructor y Destructor**

```python
class Libro:
    def __init__(self, titulo, autor, precio):
        self.titulo = titulo
        self.autor = autor
        self.precio = precio
        print(f"Libro '{titulo}' creado")
    
    def __del__(self):
        print(f"Libro '{self.titulo}' eliminado")
    
    def __str__(self):
        return f"'{self.titulo}' por {self.autor} - ${self.precio:.2f}"
    
    def __repr__(self):
        return f"Libro('{self.titulo}', '{self.autor}', {self.precio})"

# Crear y usar libro
libro = Libro("Don Quijote", "Cervantes", 25.99)
print(libro)
print(repr(libro))

# El destructor se ejecutará al final
```

#### **1.2 Operadores Aritméticos**

```python
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __add__(self, otro):
        """Suma de vectores"""
        if isinstance(otro, Vector):
            return Vector(self.x + otro.x, self.y + otro.y)
        return NotImplemented
    
    def __sub__(self, otro):
        """Resta de vectores"""
        if isinstance(otro, Vector):
            return Vector(self.x - otro.x, self.y - otro.y)
        return NotImplemented
    
    def __mul__(self, escalar):
        """Multiplicación por escalar"""
        if isinstance(escalar, (int, float)):
            return Vector(self.x * escalar, self.y * escalar)
        return NotImplemented
    
    def __rmul__(self, escalar):
        """Multiplicación por escalar (lado derecho)"""
        return self * escalar
    
    def __str__(self):
        return f"Vector({self.x}, {self.y})"
    
    def __eq__(self, otro):
        """Comparación de igualdad"""
        if isinstance(otro, Vector):
            return self.x == otro.x and self.y == otro.y
        return False

# Crear vectores
v1 = Vector(3, 4)
v2 = Vector(1, 2)

# Operaciones
v3 = v1 + v2
v4 = v1 - v2
v5 = v1 * 2
v6 = 3 * v1

print(f"v1 = {v1}")
print(f"v2 = {v2}")
print(f"v1 + v2 = {v3}")
print(f"v1 - v2 = {v4}")
print(f"v1 * 2 = {v5}")
print(f"3 * v1 = {v6}")
print(f"v1 == v2: {v1 == v2}")
```

### 2. Operadores de Comparación

```python
class Producto:
    def __init__(self, nombre, precio, stock):
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
    
    def __lt__(self, otro):
        """Menor que - comparar por precio"""
        if isinstance(otro, Producto):
            return self.precio < otro.precio
        return NotImplemented
    
    def __le__(self, otro):
        """Menor o igual que"""
        if isinstance(otro, Producto):
            return self.precio <= otro.precio
        return NotImplemented
    
    def __gt__(self, otro):
        """Mayor que"""
        if isinstance(otro, Producto):
            return self.precio > otro.precio
        return NotImplemented
    
    def __ge__(self, otro):
        """Mayor o igual que"""
        if isinstance(otro, Producto):
            return self.precio >= otro.precio
        return NotImplemented
    
    def __eq__(self, otro):
        """Igual que"""
        if isinstance(otro, Producto):
            return self.precio == otro.precio and self.stock == otro.stock
        return False
    
    def __ne__(self, otro):
        """No igual que"""
        return not self == otro
    
    def __str__(self):
        return f"{self.nombre} - ${self.precio:.2f} - Stock: {self.stock}"

# Crear productos
p1 = Producto("Laptop", 999.99, 5)
p2 = Producto("Mouse", 29.99, 20)
p3 = Producto("Teclado", 59.99, 15)

# Comparaciones
print(f"p1: {p1}")
print(f"p2: {p2}")
print(f"p3: {p3}")

print(f"\np1 < p2: {p1 < p2}")
print(f"p2 < p3: {p2 < p3}")
print(f"p1 > p3: {p1 > p3}")
print(f"p1 == p2: {p1 == p2}")

# Ordenar productos
productos = [p1, p2, p3]
ordenados = sorted(productos)
print(f"\nProductos ordenados por precio:")
for p in ordenados:
    print(f"  {p}")
```

### 3. Conversión de Tipos

```python
class Fraccion:
    def __init__(self, numerador, denominador):
        if denominador == 0:
            raise ValueError("El denominador no puede ser cero")
        self.numerador = numerador
        self.denominador = denominador
        self._simplificar()
    
    def _simplificar(self):
        """Simplificar la fracción"""
        import math
        mcd = math.gcd(abs(self.numerador), abs(self.denominador))
        self.numerador //= mcd
        self.denominador //= mcd
    
    def __float__(self):
        """Convertir a float"""
        return self.numerador / self.denominador
    
    def __int__(self):
        """Convertir a int"""
        return self.numerador // self.denominador
    
    def __str__(self):
        if self.denominador == 1:
            return str(self.numerador)
        return f"{self.numerador}/{self.denominador}"
    
    def __repr__(self):
        return f"Fraccion({self.numerador}, {self.denominador})"
    
    def __add__(self, otro):
        if isinstance(otro, Fraccion):
            nuevo_num = self.numerador * otro.denominador + otro.numerador * self.denominador
            nuevo_den = self.denominador * otro.denominador
            return Fraccion(nuevo_num, nuevo_den)
        elif isinstance(otro, (int, float)):
            return self + Fraccion(int(otro), 1)
        return NotImplemented
    
    def __radd__(self, otro):
        return self + otro

# Crear fracciones
f1 = Fraccion(3, 4)
f2 = Fraccion(1, 2)

print(f"f1 = {f1}")
print(f"f2 = {f2}")

# Conversiones
print(f"f1 como float: {float(f1):.3f}")
print(f"f1 como int: {int(f1)}")

# Operaciones
f3 = f1 + f2
f4 = f1 + 2

print(f"f1 + f2 = {f3}")
print(f"f1 + 2 = {f4}")
```

### 4. Métodos de Contenedor

```python
class Biblioteca:
    def __init__(self, nombre):
        self.nombre = nombre
        self.libros = []
    
    def __len__(self):
        """Número de libros en la biblioteca"""
        return len(self.libros)
    
    def __getitem__(self, indice):
        """Acceder a libro por índice"""
        return self.libros[indice]
    
    def __setitem__(self, indice, libro):
        """Asignar libro por índice"""
        self.libros[indice] = libro
    
    def __delitem__(self, indice):
        """Eliminar libro por índice"""
        del self.libros[indice]
    
    def __contains__(self, libro):
        """Verificar si contiene un libro"""
        return libro in self.libros
    
    def __iter__(self):
        """Iterar sobre los libros"""
        return iter(self.libros)
    
    def agregar_libro(self, libro):
        self.libros.append(libro)
        return f"Libro '{libro.titulo}' agregado a {self.nombre}"
    
    def __str__(self):
        return f"Biblioteca '{self.nombre}' con {len(self)} libros"

# Crear biblioteca
biblio = Biblioteca("Mi Biblioteca")

# Agregar libros
libros = [
    Libro("Python Básico", "Autor 1", 29.99),
    Libro("Python Avanzado", "Autor 2", 39.99),
    Libro("Machine Learning", "Autor 3", 49.99)
]

for libro in libros:
    biblio.agregar_libro(libro)

print(biblio)
print(f"Número de libros: {len(biblio)}")

# Acceso por índice
print(f"Primer libro: {biblio[0]}")
print(f"Último libro: {biblio[-1]}")

# Iteración
print(f"\nLibros en la biblioteca:")
for i, libro in enumerate(biblio):
    print(f"  {i+1}. {libro}")

# Verificar contenido
libro_buscar = Libro("Python Básico", "Autor 1", 29.99)
print(f"\n¿Contiene 'Python Básico'? {libro_buscar in biblio}")

# Modificar libro
biblio[1] = Libro("Python Intermedio", "Autor 2", 34.99)
print(f"\nDespués de modificar: {biblio[1]}")

# Eliminar libro
del biblio[0]
print(f"\nDespués de eliminar: {biblio}")
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Clase Matriz con Operadores**

Crea una clase `Matriz` con operadores aritméticos:

```python
class Matriz:
    def __init__(self, filas, columnas, datos=None):
        # Constructor
        pass
    
    def __add__(self, otra):
        # Suma de matrices
        pass
    
    def __sub__(self, otra):
        # Resta de matrices
        pass
    
    def __mul__(self, escalar):
        # Multiplicación por escalar
        pass
    
    def __str__(self):
        # Representación en string
        pass

# Probar la clase
m1 = Matriz(2, 2, [[1, 2], [3, 4]])
m2 = Matriz(2, 2, [[5, 6], [7, 8]])

print(m1 + m2)
print(m1 * 2)
```

### **Ejercicio 2: Clase Conjunto con Operadores**

Implementa una clase `Conjunto` con operadores de conjunto:

```python
class Conjunto:
    def __init__(self, elementos=None):
        # Constructor
        pass
    
    def __contains__(self, elemento):
        # Verificar pertenencia
        pass
    
    def __add__(self, otro):
        # Unión de conjuntos
        pass
    
    def __sub__(self, otro):
        # Diferencia de conjuntos
        pass
    
    def __len__(self):
        # Tamaño del conjunto
        pass

# Probar la clase
c1 = Conjunto([1, 2, 3, 4])
c2 = Conjunto([3, 4, 5, 6])

print(c1 + c2)  # Unión
print(c1 - c2)  # Diferencia
```

### **Ejercicio 3: Clase Fecha con Operadores**

Crea una clase `Fecha` con operadores de comparación:

```python
from datetime import datetime, timedelta

class Fecha:
    def __init__(self, año, mes, dia):
        # Constructor
        pass
    
    def __lt__(self, otra):
        # Menor que
        pass
    
    def __eq__(self, otra):
        # Igual que
        pass
    
    def __add__(self, dias):
        # Sumar días
        pass
    
    def __sub__(self, otra):
        # Diferencia en días
        pass

# Probar la clase
f1 = Fecha(2024, 1, 15)
f2 = Fecha(2024, 2, 15)

print(f1 < f2)
print(f2 - f1)
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Inventario con Métodos Especiales**

Crea un sistema que implemente:

```python
class Producto:
    def __init__(self, codigo, nombre, precio, stock):
        # Constructor
        pass
    
    def __str__(self):
        # Representación en string
        pass
    
    def __lt__(self, otro):
        # Comparar por precio
        pass
    
    def __add__(self, otro):
        # Combinar productos
        pass

class Inventario:
    def __init__(self):
        # Constructor
        pass
    
    def __len__(self):
        # Número de productos
        pass
    
    def __getitem__(self, codigo):
        # Acceder por código
        pass
    
    def __contains__(self, producto):
        # Verificar si contiene
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. Matemáticas y Cálculos**
```python
class NumeroComplejo:
    def __init__(self, real, imaginario):
        self.real = real
        self.imaginario = imaginario
    
    def __add__(self, otro):
        return NumeroComplejo(self.real + otro.real, self.imaginario + otro.imaginario)
    
    def __mul__(self, otro):
        real = self.real * otro.real - self.imaginario * otro.imaginario
        imaginario = self.real * otro.imaginario + self.imaginario * otro.real
        return NumeroComplejo(real, imaginario)
```

### **2. Colecciones Personalizadas**
```python
class ListaOrdenada:
    def __init__(self):
        self.elementos = []
    
    def __getitem__(self, indice):
        return self.elementos[indice]
    
    def __setitem__(self, indice, valor):
        self.elementos[indice] = valor
        self.elementos.sort()
```

---

## 📚 Recursos Adicionales

- [Python Special Methods](https://docs.python.org/3/reference/datamodel.html#special-method-names)
- [Python Magic Methods](https://rszalski.github.io/magicmethods/)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los métodos mágicos personalizan el comportamiento de las clases
- ✅ `__init__`, `__del__` controlan la creación y destrucción
- ✅ `__str__`, `__repr__` controlan la representación
- ✅ Los operadores aritméticos se personalizan con `__add__`, `__sub__`, etc.
- ✅ Los operadores de comparación se personalizan con `__lt__`, `__eq__`, etc.
- ✅ Los métodos de contenedor permiten usar clases como listas

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre decoradores avanzados

---

## 🚀 Siguiente Clase

En la **Clase 9: Decoradores Avanzados**, aprenderás:
- Decoradores con parámetros
- Decoradores de clase
- Decoradores anidados
- Decoradores con estado
- Casos de uso avanzados

---

**¡Excelente trabajo! Has dominado los métodos especiales! 🎉✨**
