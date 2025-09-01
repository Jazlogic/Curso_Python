# 🐍 Clase 1: Introducción a la Programación Orientada a Objetos

## 🧭 Navegación del Módulo

- **➡️ Siguiente**: [Clase 2: Clases y Objetos](clase_2_clases_objetos.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender los conceptos fundamentales de POO
- Entender la diferencia entre programación procedural y orientada a objetos
- Identificar las ventajas de la POO
- Reconocer cuándo usar cada paradigma
- Prepararse para implementar POO en Python

---

## 📖 Contenido Teórico

### 1. ¿Qué es la Programación Orientada a Objetos?

La **Programación Orientada a Objetos (POO)** es un paradigma de programación que organiza el código en torno a **objetos** que contienen datos y código. Los objetos son instancias de **clases**, que actúan como plantillas para crear objetos.

#### **1.1 Conceptos Fundamentales**

```python
# En POO, todo se organiza en torno a objetos
class Persona:
    def __init__(self, nombre, edad):
        self.nombre = nombre
        self.edad = edad
    
    def saludar(self):
        return f"¡Hola! Soy {self.nombre} y tengo {self.edad} años"

# Crear un objeto (instancia de la clase)
persona1 = Persona("Ana", 25)
print(persona1.saludar())  # ¡Hola! Soy Ana y tengo 25 años
```

#### **1.2 Pilares de la POO**

La POO se basa en cuatro conceptos principales:

1. **Encapsulación**: Agrupar datos y métodos relacionados
2. **Herencia**: Crear nuevas clases basadas en clases existentes
3. **Polimorfismo**: Usar la misma interfaz para diferentes tipos
4. **Abstracción**: Ocultar la complejidad y mostrar solo lo esencial

### 2. POO vs Programación Procedural

#### **2.1 Programación Procedural (Tradicional)**

```python
# Enfoque procedural - funciones y variables separadas
nombre = "Ana"
edad = 25

def saludar(nombre, edad):
    return f"¡Hola! Soy {nombre} y tengo {edad} años"

def cambiar_edad(nombre, edad, nueva_edad):
    edad = nueva_edad
    return f"{nombre} ahora tiene {edad} años"

# Llamadas a funciones
print(saludar(nombre, edad))
print(cambiar_edad(nombre, edad, 26))
```

#### **2.2 Programación Orientada a Objetos**

```python
# Enfoque POO - datos y comportamiento juntos
class Persona:
    def __init__(self, nombre, edad):
        self.nombre = nombre
        self.edad = edad
    
    def saludar(self):
        return f"¡Hola! Soy {self.nombre} y tengo {self.edad} años"
    
    def cambiar_edad(self, nueva_edad):
        self.edad = nueva_edad
        return f"{self.nombre} ahora tiene {self.edad} años"

# Crear y usar objetos
persona = Persona("Ana", 25)
print(persona.saludar())
print(persona.cambiar_edad(26))
```

### 3. Ventajas de la Programación Orientada a Objetos

#### **3.1 Reutilización de Código**

```python
class Calculadora:
    def sumar(self, a, b):
        return a + b
    
    def restar(self, a, b):
        return a - b
    
    def multiplicar(self, a, b):
        return a * b
    
    def dividir(self, a, b):
        if b != 0:
            return a / b
        return "Error: División por cero"

# Crear múltiples instancias
calc1 = Calculadora()
calc2 = Calculadora()

# Ambas instancias tienen los mismos métodos
print(calc1.sumar(5, 3))  # 8
print(calc2.sumar(10, 7))  # 17
```

#### **3.2 Organización y Mantenimiento**

```python
class Libro:
    def __init__(self, titulo, autor, año):
        self.titulo = titulo
        self.autor = autor
        self.año = año
        self.prestado = False
    
    def prestar(self):
        if not self.prestado:
            self.prestado = True
            return f"'{self.titulo}' ha sido prestado"
        return f"'{self.titulo}' ya está prestado"
    
    def devolver(self):
        if self.prestado:
            self.prestado = False
            return f"'{self.titulo}' ha sido devuelto"
        return f"'{self.titulo}' no estaba prestado"
    
    def info(self):
        estado = "prestado" if self.prestado else "disponible"
        return f"'{self.titulo}' por {self.autor} ({self.año}) - {estado}"

# Crear y usar objetos de libro
libro1 = Libro("Don Quijote", "Miguel de Cervantes", 1605)
libro2 = Libro("1984", "George Orwell", 1949)

print(libro1.info())
print(libro1.prestar())
print(libro1.info())
print(libro1.devolver())
```

#### **3.3 Simulación del Mundo Real**

```python
class Banco:
    def __init__(self, nombre):
        self.nombre = nombre
        self.cuentas = []
    
    def agregar_cuenta(self, cuenta):
        self.cuentas.append(cuenta)
        return f"Cuenta agregada al banco {self.nombre}"
    
    def listar_cuentas(self):
        return [cuenta.info() for cuenta in self.cuentas]

class CuentaBancaria:
    def __init__(self, titular, saldo_inicial=0):
        self.titular = titular
        self.saldo = saldo_inicial
        self.numero = f"CU{id(self) % 10000:04d}"
    
    def depositar(self, cantidad):
        if cantidad > 0:
            self.saldo += cantidad
            return f"Depósito de ${cantidad}. Nuevo saldo: ${self.saldo}"
        return "La cantidad debe ser positiva"
    
    def retirar(self, cantidad):
        if cantidad > 0 and cantidad <= self.saldo:
            self.saldo -= cantidad
            return f"Retiro de ${cantidad}. Nuevo saldo: ${self.saldo}"
        return "Cantidad inválida o saldo insuficiente"
    
    def info(self):
        return f"Cuenta {self.numero}: {self.titular} - Saldo: ${self.saldo}"

# Crear sistema bancario
banco = Banco("Banco Python")
cuenta1 = CuentaBancaria("Ana García", 1000)
cuenta2 = CuentaBancaria("Carlos López", 500)

banco.agregar_cuenta(cuenta1)
banco.agregar_cuenta(cuenta2)

print(cuenta1.depositar(200))
print(cuenta2.retirar(100))
print("\nCuentas en el banco:")
for cuenta in banco.listar_cuentas():
    print(f"  - {cuenta}")
```

### 4. Cuándo Usar POO

#### **4.1 Casos Ideales para POO**

- **Modelado de entidades del mundo real** (usuarios, productos, transacciones)
- **Sistemas complejos** con múltiples componentes relacionados
- **Aplicaciones que requieren mantenimiento** a largo plazo
- **Proyectos en equipo** donde la organización es crucial
- **Sistemas que necesitan extensibilidad** y reutilización

#### **4.2 Casos donde POO puede ser excesivo**

- **Scripts simples** de una sola función
- **Procesamiento de datos** lineal y secuencial
- **Algoritmos matemáticos** puros
- **Prototipos rápidos** de conceptos

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Crear Clase de Estudiante**

Crea una clase `Estudiante` que represente a un estudiante con las siguientes características:

```python
class Estudiante:
    def __init__(self, nombre, edad, carrera):
        # Implementar constructor
        pass
    
    def estudiar(self, materia):
        # Implementar método de estudio
        pass
    
    def tomar_examen(self, materia, calificacion):
        # Implementar método de examen
        pass
    
    def info(self):
        # Mostrar información del estudiante
        pass

# Crear y usar objetos
estudiante1 = Estudiante("María", 20, "Ingeniería")
estudiante2 = Estudiante("Juan", 22, "Medicina")

# Probar métodos
print(estudiante1.estudiar("Matemáticas"))
print(estudiante1.tomar_examen("Matemáticas", 95))
print(estudiante1.info())
```

### **Ejercicio 2: Sistema de Gestión de Tienda**

Implementa un sistema básico de tienda con clases `Producto` y `Tienda`:

```python
class Producto:
    def __init__(self, nombre, precio, stock):
        # Implementar constructor
        pass
    
    def vender(self, cantidad):
        # Implementar venta
        pass
    
    def reponer(self, cantidad):
        # Implementar reposición
        pass

class Tienda:
    def __init__(self, nombre):
        # Implementar constructor
        pass
    
    def agregar_producto(self, producto):
        # Agregar producto a la tienda
        pass
    
    def vender_producto(self, nombre_producto, cantidad):
        # Vender producto
        pass
    
    def inventario(self):
        # Mostrar inventario
        pass

# Crear sistema completo
tienda = Tienda("Mi Tienda")
producto1 = Producto("Laptop", 999.99, 5)
producto2 = Producto("Mouse", 29.99, 20)

tienda.agregar_producto(producto1)
tienda.agregar_producto(producto2)

print(tienda.inventario())
tienda.vender_producto("Laptop", 2)
print(tienda.inventario())
```

### **Ejercicio 3: Comparación POO vs Procedural**

Reescribe el siguiente código procedural usando POO:

```python
# Código procedural a convertir
def calcular_area_rectangulo(base, altura):
    return base * altura

def calcular_perimetro_rectangulo(base, altura):
    return 2 * (base + altura)

def calcular_area_circulo(radio):
    import math
    return math.pi * radio ** 2

def calcular_perimetro_circulo(radio):
    import math
    return 2 * math.pi * radio

# Usar funciones
print(f"Rectángulo 5x3: Área={calcular_area_rectangulo(5, 3)}, Perímetro={calcular_perimetro_rectangulo(5, 3)}")
print(f"Círculo r=4: Área={calcular_area_circulo(4):.2f}, Perímetro={calcular_perimetro_circulo(4):.2f}")

# Convertir a POO:
class Rectangulo:
    def __init__(self, base, altura):
        # Implementar constructor
        pass
    
    def area(self):
        # Implementar cálculo de área
        pass
    
    def perimetro(self):
        # Implementar cálculo de perímetro
        pass

class Circulo:
    def __init__(self, radio):
        # Implementar constructor
        pass
    
    def area(self):
        # Implementar cálculo de área
        pass
    
    def perimetro(self):
        # Implementar cálculo de perímetro
        pass

# Usar clases
rect = Rectangulo(5, 3)
circ = Circulo(4)

print(f"Rectángulo 5x3: Área={rect.area()}, Perímetro={rect.perimetro()}")
print(f"Círculo r=4: Área={circ.area():.2f}, Perímetro={circ.perimetro():.2f}")
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Biblioteca Básico**

Crea un sistema que implemente las clases `Libro`, `Usuario` y `Biblioteca`:

```python
class Libro:
    def __init__(self, titulo, autor, isbn):
        self.titulo = titulo
        self.autor = autor
        self.isbn = isbn
        self.disponible = True
        self.prestado_a = None

class Usuario:
    def __init__(self, nombre, id_usuario):
        self.nombre = nombre
        self.id_usuario = id_usuario
        self.libros_prestados = []

class Biblioteca:
    def __init__(self, nombre):
        self.nombre = nombre
        self.libros = []
        self.usuarios = []
    
    def agregar_libro(self, libro):
        # Implementar
        pass
    
    def registrar_usuario(self, usuario):
        # Implementar
        pass
    
    def prestar_libro(self, isbn, id_usuario):
        # Implementar
        pass
    
    def devolver_libro(self, isbn):
        # Implementar
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. Aplicaciones Web**
```python
# En Flask/Django, cada modelo es una clase
class Usuario:
    def __init__(self, email, password):
        self.email = email
        self.password = password
    
    def autenticar(self, password):
        return self.password == password

class Post:
    def __init__(self, titulo, contenido, autor):
        self.titulo = titulo
        self.contenido = contenido
        self.autor = autor
        self.fecha_creacion = datetime.now()
```

### **2. Juegos**
```python
class Personaje:
    def __init__(self, nombre, vida, energia):
        self.nombre = nombre
        self.vida = vida
        self.energia = energia
    
    def atacar(self, objetivo):
        # Lógica de ataque
        pass
    
    def recibir_daño(self, daño):
        self.vida -= daño
        if self.vida < 0:
            self.vida = 0
```

---

## 📚 Recursos Adicionales

- [Python Classes Documentation](https://docs.python.org/3/tutorial/classes.html)
- [Object-Oriented Programming in Python](https://realpython.com/python3-object-oriented-programming/)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ POO organiza código en objetos y clases
- ✅ Los objetos contienen datos y comportamiento
- ✅ POO facilita reutilización y mantenimiento
- ✅ Es ideal para modelar entidades del mundo real
- ✅ Los cuatro pilares son: Encapsulación, Herencia, Polimorfismo y Abstracción

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre clases y objetos

---

## 🚀 Siguiente Clase

En la **Clase 2: Clases y Objetos**, aprenderás:
- Definición de clases en Python
- Creación de objetos (instancias)
- Atributos de instancia y de clase
- Métodos de instancia
- Constructor `__init__`

---

**¡Excelente trabajo! Has comprendido los fundamentos de la POO! 🎉🐍**
