# 📚 Clase 2: Variables y Tipos de Datos

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 1: Introducción a Python](clase_1_introduccion.md)
- **➡️ Siguiente**: [Clase 3: Operadores y Expresiones](clase_3_operadores.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender cómo declarar y usar variables en Python
- Dominar los diferentes tipos de datos primitivos
- Aprender a convertir entre tipos de datos
- Entender las convenciones de nomenclatura
- Comprender el tipado dinámico de Python

---

## 📖 Contenido Teórico

### 1. ¿Qué son las Variables?

Una variable es un contenedor que almacena datos en la memoria. En Python, las variables son **referencias** a objetos en memoria, no cajas que contienen valores directamente.

**Características de las variables en Python:**
- **Tipado dinámico**: El tipo se determina automáticamente
- **Referencias**: Apuntan a objetos en memoria
- **Reasignación**: Pueden cambiar de tipo durante la ejecución
- **Nombres descriptivos**: Deben ser legibles y significativos

### 2. Declaración de Variables

#### **Sintaxis Básica:**
```python
# Forma básica
nombre = "Juan"
edad = 25
altura = 1.75
es_estudiante = True

# Múltiples variables en una línea
nombre, edad, ciudad = "María", 30, "Madrid"

# Múltiples variables con el mismo valor
x = y = z = 0

# Desempaquetado de secuencias
a, b, c = [1, 2, 3]
```

#### **Reglas de Nomenclatura:**
```python
# ✅ Nombres válidos
nombre_usuario = "Juan"
edad1 = 25
_privado = "variable privada"
Constante = "mayúscula para constantes"

# ❌ Nombres inválidos
2nombre = "Juan"        # No puede empezar con número
mi-nombre = "Juan"      # No puede contener guiones
class = "palabra"       # No puede ser palabra reservada
```

### 3. Tipos de Datos Primitivos

#### **3.1 Números Enteros (int)**
```python
# Enteros positivos y negativos
edad = 25
año = 2024
temperatura = -5
poblacion = 8000000

# Enteros en diferentes bases
binario = 0b1010        # 10 en decimal
octal = 0o755           # 493 en decimal
hexadecimal = 0xFF      # 255 en decimal

# Enteros grandes (Python no tiene límite)
numero_grande = 2**1000
```

#### **3.2 Números de Punto Flotante (float)**
```python
# Números decimales
pi = 3.14159
temperatura = 36.5
altura = 1.75
precio = 19.99

# Notación científica
distancia_sol = 1.496e8     # 149,600,000 km
tamaño_atomo = 1e-10        # 0.0000000001 metros

# Precisión de punto flotante
resultado = 0.1 + 0.2       # 0.30000000000000004
```

#### **3.3 Cadenas de Texto (str)**
```python
# Strings con comillas simples o dobles
nombre = 'Juan'
apellido = "Pérez"
frase = "Python es genial"

# Strings multilínea
poema = """
Roses are red,
Violets are blue,
Python is awesome,
And so are you!
"""

# F-strings (formato moderno)
edad = 25
mensaje = f"Tienes {edad} años"
```

#### **3.4 Valores Booleanos (bool)**
```python
# Valores booleanos
es_verdadero = True
es_falso = False

# Valores que se consideran falsos
falsy_values = [False, None, 0, "", [], (), {}]

# Valores que se consideran verdaderos
truthy_values = [True, 1, "hola", [1, 2], {"a": 1}]
```

#### **3.5 Tipo None**
```python
# None representa la ausencia de valor
valor = None
resultado = None

# Común en funciones que no retornan valor
def funcion_sin_retorno():
    print("Hola")
    # No hay return, retorna None por defecto
```

### 4. Conversiones de Tipos (Type Casting)

#### **4.1 Conversiones Explícitas**
```python
# String a entero
numero_texto = "42"
numero = int(numero_texto)      # 42

# String a float
decimal_texto = "3.14"
decimal = float(decimal_texto)  # 3.14

# Número a string
edad = 25
edad_texto = str(edad)         # "25"

# Float a entero (trunca decimales)
pi = 3.14159
pi_entero = int(pi)            # 3

# Boolean a entero
verdadero = True
numero = int(verdadero)        # 1
```

#### **4.2 Conversiones Implícitas**
```python
# Python convierte automáticamente en operaciones
resultado = 5 + 3.14           # float: 8.14
resultado = "Hola" + str(42)   # string: "Hola42"

# Cuidado con conversiones implícitas
# resultado = "Hola" + 42      # Error: TypeError
```

### 5. Verificación de Tipos

#### **5.1 Función type()**
```python
# Verificar el tipo de una variable
nombre = "Juan"
edad = 25
altura = 1.75

print(type(nombre))     # <class 'str'>
print(type(edad))       # <class 'int'>
print(type(altura))     # <class 'float'>
```

#### **5.2 Función isinstance()**
```python
# Verificar si una variable es de un tipo específico
valor = "Hola"

print(isinstance(valor, str))      # True
print(isinstance(valor, int))      # False
print(isinstance(valor, (str, int)))  # True (múltiples tipos)
```

### 6. Variables Dinámicas y Mutabilidad

#### **6.1 Reasignación de Tipos**
```python
# En Python, las variables pueden cambiar de tipo
variable = "Hola"       # string
print(type(variable))   # <class 'str'>

variable = 42           # ahora es int
print(type(variable))   # <class 'int'>

variable = [1, 2, 3]   # ahora es list
print(type(variable))   # <class 'list'>
```

#### **6.2 Inmutabilidad vs Mutabilidad**
```python
# Tipos inmutables (no se pueden modificar)
nombre = "Juan"
# nombre[0] = "M"      # Error: TypeError

# Tipos mutables (se pueden modificar)
numeros = [1, 2, 3]
numeros[0] = 10         # OK: [10, 2, 3]
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Declaración de Variables**
Crea un programa que declare variables para:
- Tu nombre completo
- Tu edad
- Tu altura en metros
- Tu ciudad de residencia
- Si eres estudiante o no

```python
# Tu código aquí
nombre_completo = "Tu nombre"
edad = 0
altura = 0.0
ciudad = "Tu ciudad"
es_estudiante = True

# Imprime todas las variables con sus tipos
print(f"Nombre: {nombre_completo} - Tipo: {type(nombre_completo)}")
# Continúa con las demás variables...
```

### **Ejercicio 2: Conversiones de Tipo**
Crea un programa que:
1. Pida al usuario un número entero
2. Pida un número decimal
3. Pida una palabra
4. Convierta el entero a float
5. Convierta el decimal a entero
6. Convierta la palabra a mayúsculas
7. Muestre todos los resultados

```python
# Tu código aquí
entero = input("Ingresa un número entero: ")
decimal = input("Ingresa un número decimal: ")
palabra = input("Ingresa una palabra: ")

# Conversiones
entero_float = float(entero)
decimal_int = int(float(decimal))
palabra_mayus = palabra.upper()

# Mostrar resultados
print(f"Entero convertido a float: {entero_float}")
print(f"Decimal convertido a int: {decimal_int}")
print(f"Palabra en mayúsculas: {palabra_mayus}")
```

### **Ejercicio 3: Verificación de Tipos**
Escribe un programa que:
1. Cree variables de diferentes tipos
2. Use `type()` para mostrar el tipo de cada una
3. Use `isinstance()` para verificar tipos específicos
4. Demuestre la diferencia entre ambos métodos

```python
# Variables de ejemplo
texto = "Hola Mundo"
numero = 42
decimal = 3.14
lista = [1, 2, 3]
booleano = True

# Verificaciones con type()
print(f"Tipo de 'texto': {type(texto)}")
print(f"Tipo de 'numero': {type(numero)}")
# Continúa con las demás variables...

# Verificaciones con isinstance()
print(f"'texto' es string: {isinstance(texto, str)}")
print(f"'numero' es int: {isinstance(numero, int)}")
# Continúa con las demás verificaciones...
```

### **Ejercicio 4: Calculadora de Tipos**
Crea un programa que:
1. Pida dos números (uno entero y uno decimal)
2. Realice operaciones matemáticas básicas
3. Muestre el tipo de resultado de cada operación
4. Demuestre cómo Python maneja los tipos en operaciones

```python
# Tu código aquí
entero = int(input("Ingresa un número entero: "))
decimal = float(input("Ingresa un número decimal: "))

# Operaciones
suma = entero + decimal
resta = entero - decimal
multiplicacion = entero * decimal
division = entero / decimal

# Mostrar resultados y tipos
print(f"Suma: {suma} - Tipo: {type(suma)}")
print(f"Resta: {resta} - Tipo: {type(resta)}")
print(f"Multiplicación: {multiplicacion} - Tipo: {type(multiplicacion)}")
print(f"División: {division} - Tipo: {type(division)}")
```

### **Ejercicio 5: Validador de Datos**
Crea un programa que:
1. Pida diferentes tipos de datos al usuario
2. Valide que los datos sean del tipo correcto
3. Convierta los datos al tipo apropiado
4. Maneje errores de conversión
5. Muestre un resumen de todos los datos validados

```python
# Tu código aquí
def validar_entero(mensaje):
    while True:
        try:
            return int(input(mensaje))
        except ValueError:
            print("Error: Debes ingresar un número entero válido")

def validar_decimal(mensaje):
    while True:
        try:
            return float(input(mensaje))
        except ValueError:
            print("Error: Debes ingresar un número decimal válido")

# Obtener datos
edad = validar_entero("Ingresa tu edad: ")
altura = validar_decimal("Ingresa tu altura en metros: ")
nombre = input("Ingresa tu nombre: ")

# Mostrar resumen
print(f"\nResumen de datos:")
print(f"Nombre: {nombre} (tipo: {type(nombre)})")
print(f"Edad: {edad} (tipo: {type(edad)})")
print(f"Altura: {altura} (tipo: {type(altura)})")
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Registro de Estudiantes**

Crea un programa que registre información de estudiantes:

```python
# Estructura del proyecto
class Estudiante:
    def __init__(self):
        self.nombre = ""
        self.edad = 0
        self.nota_promedio = 0.0
        self.activo = True

def registrar_estudiante():
    # Implementar lógica de registro
    pass

def mostrar_estudiante(estudiante):
    # Implementar lógica de visualización
    pass

def main():
    # Programa principal
    pass

if __name__ == "__main__":
    main()
```

**Requisitos:**
1. Usar diferentes tipos de datos
2. Implementar conversiones de tipo
3. Validar entrada del usuario
4. Mostrar tipos de datos
5. Manejar errores de conversión

---

## 🔍 Casos de Uso Real

### **1. Formularios Web**
```python
# Ejemplo de procesamiento de formulario
def procesar_formulario(datos):
    nombre = str(datos.get('nombre', ''))
    edad = int(datos.get('edad', 0))
    altura = float(datos.get('altura', 0.0))
    activo = bool(datos.get('activo', False))
    
    return {
        'nombre': nombre,
        'edad': edad,
        'altura': altura,
        'activo': activo
    }
```

### **2. Configuración de Aplicación**
```python
# Archivo de configuración
config = {
    'puerto': 8080,           # int
    'host': 'localhost',       # str
    'debug': True,             # bool
    'timeout': 30.5,          # float
    'max_conexiones': None     # None
}
```

### **3. Procesamiento de Datos**
```python
# Análisis de datos de ventas
def analizar_ventas(datos):
    total_ventas = 0.0
    cantidad_productos = 0
    
    for venta in datos:
        precio = float(venta['precio'])
        cantidad = int(venta['cantidad'])
        
        total_ventas += precio * cantidad
        cantidad_productos += cantidad
    
    return {
        'total': total_ventas,
        'productos_vendidos': cantidad_productos,
        'promedio': total_ventas / cantidad_productos if cantidad_productos > 0 else 0
    }
```

---

## 📚 Recursos Adicionales

### **Documentación Oficial:**
- [Python Data Types](https://docs.python.org/3/library/stdtypes.html)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [PEP 8 - Naming Conventions](https://www.python.org/dev/peps/pep-0008/#naming-conventions)

### **Tutoriales:**
- [Real Python - Variables](https://realpython.com/python-variables/)
- [Python Variables and Types](https://www.learnpython.org/en/Variables_and_Types)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Las variables son referencias a objetos en memoria
- ✅ Python tiene tipado dinámico automático
- ✅ Los tipos principales son: int, float, str, bool, None
- ✅ Se pueden convertir tipos con funciones como int(), float(), str()
- ✅ type() e isinstance() son útiles para verificar tipos
- ✅ Las variables pueden cambiar de tipo durante la ejecución

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios de esta clase
- 🔄 Implementar el proyecto de la clase
- 🔄 Practicar conversiones de tipos
- 🔄 Prepararse para la siguiente clase sobre operadores

---

## 🚀 Siguiente Clase

En la **Clase 3: Operadores y Expresiones**, aprenderás:
- Operadores aritméticos (+, -, *, /, //, %, **)
- Operadores de comparación (==, !=, <, >, <=, >=)
- Operadores lógicos (and, or, not)
- Operadores de asignación (=, +=, -=, etc.)
- Precedencia de operadores

---

**¡Excelente trabajo! Has dominado las variables y tipos de datos en Python! 🎉**

**Recuerda**: La práctica constante es la clave para internalizar estos conceptos. Experimenta con diferentes tipos y conversiones.
