# 🏗️ Clase 2: Clases y Objetos

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 1: Introducción a la POO](clase_1_introduccion_poo.md)
- **➡️ Siguiente**: [Clase 3: Constructores y Destructores](clase_3_constructores_destructores.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender la definición de clases en Python
- Aprender a crear objetos (instancias) de clases
- Distinguir entre atributos de instancia y de clase
- Implementar métodos de instancia
- Entender el constructor `__init__`
- Crear clases simples y funcionales

---

## 📖 Contenido Teórico

### 1. Definición de Clases en Python

Una **clase** es una plantilla o molde que define las características (atributos) y comportamientos (métodos) que tendrán los objetos creados a partir de ella.

#### **1.1 Sintaxis Básica de una Clase**

```python
class NombreClase:
    """Docstring de la clase - documenta su propósito"""
    
    # Atributos de clase (compartidos por todas las instancias)
    atributo_clase = "valor_compartido"
    
    def __init__(self, parametro1, parametro2):
        # Constructor - se ejecuta al crear un objeto
        self.parametro1 = parametro1  # Atributo de instancia
        self.parametro2 = parametro2  # Atributo de instancia
    
    def metodo_instancia(self):
        # Método de instancia
        return f"Valores: {self.parametro1}, {self.parametro2}"
    
    def metodo_con_parametros(self, nuevo_valor):
        # Método que recibe parámetros adicionales
        self.parametro1 = nuevo_valor
        return f"Parámetro1 actualizado a: {self.parametro1}"
```

#### **1.2 Ejemplo Práctico: Clase Coche**

```python
class Coche:
    """Clase que representa un coche con sus características básicas"""
    
    # Atributo de clase - compartido por todos los coches
    tipo_vehiculo = "Automóvil"
    
    def __init__(self, marca, modelo, año, color):
        # Constructor - inicializa los atributos de instancia
        self.marca = marca
        self.modelo = modelo
        self.año = año
        self.color = color
        self.encendido = False
        self.velocidad = 0
    
    def encender(self):
        """Método para encender el coche"""
        if not self.encendido:
            self.encendido = True
            return f"El {self.marca} {self.modelo} se ha encendido"
        return f"El {self.marca} {self.modelo} ya está encendido"
    
    def apagar(self):
        """Método para apagar el coche"""
        if self.encendido:
            self.encendido = False
            self.velocidad = 0
            return f"El {self.marca} {self.modelo} se ha apagado"
        return f"El {self.marca} {self.modelo} ya está apagado"
    
    def acelerar(self, incremento):
        """Método para acelerar el coche"""
        if self.encendido:
            self.velocidad += incremento
            return f"Velocidad actual: {self.velocidad} km/h"
        return "No se puede acelerar, el coche está apagado"
    
    def frenar(self, decremento):
        """Método para frenar el coche"""
        if self.velocidad > 0:
            self.velocidad = max(0, self.velocidad - decremento)
            return f"Velocidad actual: {self.velocidad} km/h"
        return "El coche ya está detenido"
    
    def info(self):
        """Método para mostrar información del coche"""
        estado = "Encendido" if self.encendido else "Apagado"
        return f"{self.marca} {self.modelo} ({self.año}) - Color: {self.color} - Estado: {estado} - Velocidad: {self.velocidad} km/h"

# Crear objetos (instancias) de la clase Coche
coche1 = Coche("Toyota", "Corolla", 2020, "Blanco")
coche2 = Coche("Honda", "Civic", 2019, "Negro")

# Usar métodos de los objetos
print(coche1.info())
print(coche1.encender())
print(coche1.acelerar(50))
print(coche1.frenar(20))
print(coche1.apagar())
print(coche1.info())

print("\n" + "="*50 + "\n")

print(coche2.info())
print(coche2.encender())
print(coche2.acelerar(30))
print(coche2.info())

# Acceder a atributos de clase
print(f"\nTipo de vehículo: {Coche.tipo_vehiculo}")
print(f"Tipo de vehículo (coche1): {coche1.tipo_vehiculo}")
```

### 2. Creación de Objetos (Instancias)

#### **2.1 Proceso de Creación de Objetos**

```python
class Persona:
    def __init__(self, nombre, edad, profesion):
        self.nombre = nombre
        self.edad = edad
        self.profesion = profesion
        self.habilidades = []
    
    def agregar_habilidad(self, habilidad):
        if habilidad not in self.habilidades:
            self.habilidades.append(habilidad)
            return f"Habilidad '{habilidad}' agregada a {self.nombre}"
        return f"{self.nombre} ya tiene la habilidad '{habilidad}'"
    
    def mostrar_habilidades(self):
        if self.habilidades:
            return f"Habilidades de {self.nombre}: {', '.join(self.habilidades)}"
        return f"{self.nombre} no tiene habilidades registradas"

# Crear múltiples instancias de la clase Persona
persona1 = Persona("Ana", 28, "Desarrolladora")
persona2 = Persona("Carlos", 32, "Diseñador")
persona3 = Persona("María", 25, "Analista")

# Cada objeto es independiente
persona1.agregar_habilidad("Python")
persona1.agregar_habilidad("JavaScript")
persona2.agregar_habilidad("Photoshop")
persona2.agregar_habilidad("Illustrator")
persona3.agregar_habilidad("Excel")
persona3.agregar_habilidad("SQL")

# Mostrar información de cada persona
print(persona1.mostrar_habilidades())
print(persona2.mostrar_habilidades())
print(persona3.mostrar_habilidades())

# Verificar que son objetos diferentes
print(f"\npersona1 es persona2: {persona1 is persona2}")
print(f"persona1 es persona3: {persona1 is persona3}")
```

#### **2.2 Comparación de Objetos**

```python
class Producto:
    def __init__(self, nombre, precio, categoria):
        self.nombre = nombre
        self.precio = precio
        self.categoria = categoria
    
    def __eq__(self, otro):
        # Método para comparar productos
        if isinstance(otro, Producto):
            return (self.nombre == otro.nombre and 
                   self.precio == otro.precio and 
                   self.categoria == otro.categoria)
        return False
    
    def __str__(self):
        return f"{self.nombre} - ${self.precio} ({self.categoria})"

# Crear productos
producto1 = Producto("Laptop", 999.99, "Electrónicos")
producto2 = Producto("Laptop", 999.99, "Electrónicos")
producto3 = Producto("Mouse", 29.99, "Electrónicos")

# Comparar objetos
print(f"producto1: {producto1}")
print(f"producto2: {producto2}")
print(f"producto3: {producto3}")

print(f"\nproducto1 == producto2: {producto1 == producto2}")
print(f"producto1 == producto3: {producto1 == producto3}")
print(f"producto1 is producto2: {producto1 is producto2}")  # Diferentes objetos en memoria
```

### 3. Atributos de Instancia vs Atributos de Clase

#### **3.1 Diferencias Clave**

```python
class Empleado:
    # Atributo de clase - compartido por todas las instancias
    empresa = "TechCorp"
    contador_empleados = 0
    
    def __init__(self, nombre, salario, departamento):
        # Atributos de instancia - únicos para cada objeto
        self.nombre = nombre
        self.salario = salario
        self.departamento = departamento
        self.id_empleado = None
        
        # Incrementar contador de empleados
        Empleado.contador_empleados += 1
        self.id_empleado = Empleado.contador_empleados
    
    def aumentar_salario(self, porcentaje):
        """Aumentar salario del empleado específico"""
        self.salario *= (1 + porcentaje / 100)
        return f"Salario de {self.nombre} aumentado a ${self.salario:.2f}"
    
    def cambiar_empresa(self, nueva_empresa):
        """Cambiar empresa para todos los empleados"""
        Empleado.empresa = nueva_empresa
        return f"Empresa cambiada a: {Empleado.empresa}"
    
    def info(self):
        return f"ID: {self.id_empleado} | {self.nombre} | {self.departamento} | ${self.salario:.2f} | {self.empresa}"

# Crear empleados
emp1 = Empleado("Ana García", 50000, "Desarrollo")
emp2 = Empleado("Carlos López", 60000, "Diseño")
emp3 = Empleado("María Rodríguez", 55000, "Marketing")

# Mostrar información inicial
print("=== EMPLEADOS INICIALES ===")
print(emp1.info())
print(emp2.info())
print(emp3.info())
print(f"Total empleados: {Empleado.contador_empleados}")

# Cambiar empresa (afecta a todos)
print(f"\n{emp1.cambiar_empresa('InnovateTech')}")

# Aumentar salario (solo afecta al empleado específico)
print(f"{emp1.aumentar_salario(10)}")
print(f"{emp2.aumentar_salario(5)}")

# Mostrar información después de cambios
print("\n=== EMPLEADOS DESPUÉS DE CAMBIOS ===")
print(emp1.info())
print(emp2.info())
print(emp3.info())

# Acceder a atributos de clase desde instancias
print(f"\nEmpresa desde emp1: {emp1.empresa}")
print(f"Empresa desde emp2: {emp2.empresa}")
print(f"Empresa desde clase: {Empleado.empresa}")
```

#### **3.2 Modificación de Atributos de Clase**

```python
class Configuracion:
    # Atributos de clase
    tema = "claro"
    idioma = "español"
    debug = False
    
    def __init__(self, usuario):
        self.usuario = usuario
        self.configuraciones_personales = {}
    
    def cambiar_tema(self, nuevo_tema):
        """Cambiar tema para todos los usuarios"""
        Configuracion.tema = nuevo_tema
        return f"Tema cambiado a: {nuevo_tema}"
    
    def cambiar_idioma(self, nuevo_idioma):
        """Cambiar idioma para todos los usuarios"""
        Configuracion.idioma = nuevo_idioma
        return f"Idioma cambiado a: {nuevo_idioma}"
    
    def configuracion_personal(self, clave, valor):
        """Configuración específica del usuario"""
        self.configuraciones_personales[clave] = valor
        return f"Configuración personal '{clave}' establecida para {self.usuario}"
    
    def obtener_configuracion(self, clave):
        """Obtener configuración (personal o global)"""
        if clave in self.configuraciones_personales:
            return f"Personal: {self.configuraciones_personales[clave]}"
        elif hasattr(Configuracion, clave):
            return f"Global: {getattr(Configuracion, clave)}"
        else:
            return f"Configuración '{clave}' no encontrada"

# Crear configuraciones para diferentes usuarios
config1 = Configuracion("usuario1")
config2 = Configuracion("usuario2")

# Cambios globales
print(config1.cambiar_tema("oscuro"))
print(config2.cambiar_idioma("inglés"))

# Configuraciones personales
print(config1.configuracion_personal("notificaciones", True))
print(config2.configuracion_personal("sonido", False))

# Obtener configuraciones
print(f"\nConfiguraciones para {config1.usuario}:")
print(f"Tema: {config1.obtener_configuracion('tema')}")
print(f"Idioma: {config1.obtener_configuracion('idioma')}")
print(f"Notificaciones: {config1.obtener_configuracion('notificaciones')}")

print(f"\nConfiguraciones para {config2.usuario}:")
print(f"Tema: {config2.obtener_configuracion('tema')}")
print(f"Idioma: {config2.obtener_configuracion('idioma')}")
print(f"Sonido: {config2.obtener_configuracion('sonido')}")
```

### 4. Métodos de Instancia

#### **4.1 Tipos de Métodos**

```python
class Calculadora:
    def __init__(self, nombre):
        self.nombre = nombre
        self.historial = []
    
    def sumar(self, a, b):
        """Método de instancia que recibe parámetros"""
        resultado = a + b
        self.historial.append(f"{a} + {b} = {resultado}")
        return resultado
    
    def restar(self, a, b):
        """Método de instancia que recibe parámetros"""
        resultado = a - b
        self.historial.append(f"{a} - {b} = {resultado}")
        return resultado
    
    def multiplicar(self, a, b):
        """Método de instancia que recibe parámetros"""
        resultado = a * b
        self.historial.append(f"{a} * {b} = {resultado}")
        return resultado
    
    def dividir(self, a, b):
        """Método de instancia con validación"""
        if b == 0:
            self.historial.append(f"Error: División por cero ({a} / {b})")
            return "Error: División por cero"
        resultado = a / b
        self.historial.append(f"{a} / {b} = {resultado}")
        return resultado
    
    def limpiar_historial(self):
        """Método de instancia sin parámetros"""
        self.historial.clear()
        return f"Historial de {self.nombre} limpiado"
    
    def mostrar_historial(self):
        """Método de instancia que retorna información"""
        if not self.historial:
            return f"No hay operaciones en el historial de {self.nombre}"
        
        historial_str = f"Historial de {self.nombre}:\n"
        for i, operacion in enumerate(self.historial, 1):
            historial_str += f"  {i}. {operacion}\n"
        return historial_str
    
    def estadisticas(self):
        """Método de instancia que analiza datos"""
        if not self.historial:
            return f"No hay operaciones para analizar en {self.nombre}"
        
        total_operaciones = len(self.historial)
        operaciones_exitosas = len([op for op in self.historial if "Error" not in op])
        operaciones_con_error = total_operaciones - operaciones_exitosas
        
        return f"Estadísticas de {self.nombre}:\n" \
               f"  Total operaciones: {total_operaciones}\n" \
               f"  Operaciones exitosas: {operaciones_exitosas}\n" \
               f"  Operaciones con error: {operaciones_con_error}"

# Crear y usar calculadora
calc = Calculadora("Calculadora Principal")

# Realizar operaciones
print(calc.sumar(10, 5))
print(calc.restar(20, 8))
print(calc.multiplicar(6, 7))
print(calc.dividir(100, 4))
print(calc.dividir(10, 0))  # Error

# Mostrar historial y estadísticas
print(f"\n{calc.mostrar_historial()}")
print(f"\n{calc.estadisticas()}")

# Limpiar historial
print(f"\n{calc.limpiar_historial()}")
print(f"\n{calc.mostrar_historial()}")
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Clase Rectángulo**

Crea una clase `Rectangulo` con los siguientes métodos:

```python
class Rectangulo:
    def __init__(self, base, altura):
        # Implementar constructor
        pass
    
    def area(self):
        # Calcular área
        pass
    
    def perimetro(self):
        # Calcular perímetro
        pass
    
    def es_cuadrado(self):
        # Verificar si es cuadrado
        pass
    
    def cambiar_dimensiones(self, nueva_base, nueva_altura):
        # Cambiar dimensiones
        pass
    
    def info(self):
        # Mostrar información
        pass

# Crear y probar rectángulos
rect1 = Rectangulo(5, 3)
rect2 = Rectangulo(4, 4)

print(rect1.info())
print(f"¿Es cuadrado? {rect1.es_cuadrado()}")
print(rect1.cambiar_dimensiones(6, 4))
print(rect1.info())

print(f"\n{rect2.info()}")
print(f"¿Es cuadrado? {rect2.es_cuadrado()}")
```

### **Ejercicio 2: Clase Banco y Cuenta**

Implementa un sistema bancario simple:

```python
class Cuenta:
    def __init__(self, titular, saldo_inicial=0):
        # Implementar constructor
        pass
    
    def depositar(self, cantidad):
        # Implementar depósito
        pass
    
    def retirar(self, cantidad):
        # Implementar retiro
        pass
    
    def transferir(self, otra_cuenta, cantidad):
        # Implementar transferencia
        pass
    
    def saldo(self):
        # Obtener saldo
        pass

class Banco:
    def __init__(self, nombre):
        # Implementar constructor
        pass
    
    def abrir_cuenta(self, titular, saldo_inicial=0):
        # Abrir nueva cuenta
        pass
    
    def cerrar_cuenta(self, titular):
        # Cerrar cuenta
        pass
    
    def listar_cuentas(self):
        # Listar todas las cuentas
        pass

# Crear y probar sistema bancario
banco = Banco("Banco Python")
cuenta1 = banco.abrir_cuenta("Ana", 1000)
cuenta2 = banco.abrir_cuenta("Carlos", 500)

cuenta1.depositar(200)
cuenta1.transferir(cuenta2, 150)
print(banco.listar_cuentas())
```

### **Ejercicio 3: Clase Libro con Categorías**

Crea una clase `Libro` con sistema de categorías:

```python
class Libro:
    def __init__(self, titulo, autor, año, categoria):
        # Implementar constructor
        pass
    
    def cambiar_categoria(self, nueva_categoria):
        # Cambiar categoría
        pass
    
    def es_antiguo(self):
        # Verificar si es libro antiguo (>50 años)
        pass
    
    def info_completa(self):
        # Mostrar información completa
        pass

class Biblioteca:
    def __init__(self, nombre):
        # Implementar constructor
        pass
    
    def agregar_libro(self, libro):
        # Agregar libro
        pass
    
    def buscar_por_categoria(self, categoria):
        # Buscar libros por categoría
        pass
    
    def libros_antiguos(self):
        # Obtener libros antiguos
        pass

# Crear y probar biblioteca
biblioteca = Biblioteca("Mi Biblioteca")
libro1 = Libro("Don Quijote", "Cervantes", 1605, "Novela")
libro2 = Libro("1984", "Orwell", 1949, "Ciencia Ficción")
libro3 = Libro("Python Crash Course", "Matthes", 2019, "Tecnología")

biblioteca.agregar_libro(libro1)
biblioteca.agregar_libro(libro2)
biblioteca.agregar_libro(libro3)

print("Libros por categoría 'Novela':")
for libro in biblioteca.buscar_por_categoria("Novela"):
    print(f"  - {libro.info_completa()}")

print("\nLibros antiguos:")
for libro in biblioteca.libros_antiguos():
    print(f"  - {libro.info_completa()}")
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Estudiantes**

Crea un sistema completo que implemente:

```python
class Estudiante:
    def __init__(self, nombre, edad, carrera):
        # Implementar constructor
        pass
    
    def agregar_materia(self, materia):
        # Agregar materia al estudiante
        pass
    
    def tomar_examen(self, materia, calificacion):
        # Tomar examen en una materia
        pass
    
    def promedio(self):
        # Calcular promedio general
        pass

class Materia:
    def __init__(self, nombre, creditos):
        # Implementar constructor
        pass
    
    def agregar_estudiante(self, estudiante):
        # Agregar estudiante a la materia
        pass
    
    def promedio_materia(self):
        # Calcular promedio de la materia
        pass

class Universidad:
    def __init__(self, nombre):
        # Implementar constructor
        pass
    
    def registrar_estudiante(self, estudiante):
        # Registrar estudiante
        pass
    
    def registrar_materia(self, materia):
        # Registrar materia
        pass
    
    def mejores_estudiantes(self, top=5):
        # Obtener mejores estudiantes
        pass

# Implementar y probar el sistema completo
```

---

## 🔍 Casos de Uso Real

### **1. Modelado de Entidades de Negocio**
```python
class Cliente:
    def __init__(self, nombre, email, telefono):
        self.nombre = nombre
        self.email = email
        self.telefono = telefono
        self.pedidos = []
    
    def hacer_pedido(self, productos):
        # Lógica de pedido
        pass

class Producto:
    def __init__(self, codigo, nombre, precio):
        self.codigo = codigo
        self.nombre = nombre
        self.precio = precio
        self.stock = 0
    
    def actualizar_stock(self, cantidad):
        self.stock += cantidad
```

### **2. Sistemas de Usuarios**
```python
class Usuario:
    def __init__(self, username, email):
        self.username = username
        self.email = email
        self.activo = True
        self.fecha_registro = datetime.now()
    
    def desactivar(self):
        self.activo = False
    
    def cambiar_email(self, nuevo_email):
        self.email = nuevo_email
```

---

## 📚 Recursos Adicionales

- [Python Classes Documentation](https://docs.python.org/3/tutorial/classes.html)
- [Python Object-Oriented Programming](https://realpython.com/python3-object-oriented-programming/)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Las clases son plantillas para crear objetos
- ✅ Los objetos son instancias de clases con datos únicos
- ✅ Los atributos de instancia son únicos para cada objeto
- ✅ Los atributos de clase son compartidos por todas las instancias
- ✅ Los métodos de instancia operan sobre los datos del objeto
- ✅ El constructor `__init__` inicializa los objetos

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre constructores y destructores

---

## 🚀 Siguiente Clase

En la **Clase 3: Constructores y Destructores**, aprenderás:
- Método `__init__` en detalle
- Método `__del__` y gestión del ciclo de vida
- Inicialización de objetos
- Parámetros por defecto en constructores
- Múltiples constructores

---

**¡Excelente trabajo! Has dominado la creación de clases y objetos! 🎉🏗️**
