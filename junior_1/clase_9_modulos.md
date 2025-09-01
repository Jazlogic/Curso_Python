# 📚 Clase 9: Módulos Básicos

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 8: Scope y Namespaces](clase_8_scope.md)
- **➡️ Siguiente**: [Clase 10: Proyecto Integrador](clase_10_proyecto.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender cómo importar y usar módulos
- Dominar módulos estándar útiles
- Crear módulos propios
- Entender paquetes básicos
- Aplicar best practices de importación

---

## 📖 Contenido Teórico

### 1. ¿Qué son los Módulos?

Los módulos son archivos Python que contienen funciones, clases y variables reutilizables. Permiten organizar el código y evitar repetición.

```python
# Importar módulo completo
import math

# Usar funciones del módulo
print(math.pi)
print(math.sqrt(16))

# Importar funciones específicas
from math import pi, sqrt
print(pi)
print(sqrt(25))
```

### 2. Importación de Módulos

#### **2.1 Diferentes Formas de Importar**
```python
# Importación completa
import os
import sys
import datetime

# Importación con alias
import math as m
import datetime as dt

# Importación de funciones específicas
from math import pi, e, sqrt
from datetime import datetime, date

# Importación de todo (¡cuidado!)
from math import *
```

#### **2.2 Importación Condicional**
```python
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    print("NumPy no está disponible")

if NUMPY_AVAILABLE:
    array = np.array([1, 2, 3])
else:
    array = [1, 2, 3]
```

### 3. Módulos Estándar Útiles

#### **3.1 Módulo os - Sistema Operativo**
```python
import os

# Información del sistema
print(f"Sistema operativo: {os.name}")
print(f"Directorio actual: {os.getcwd()}")

# Crear y cambiar directorios
os.makedirs("nuevo_directorio", exist_ok=True)
os.chdir("nuevo_directorio")

# Listar archivos
archivos = os.listdir(".")
print(f"Archivos en el directorio: {archivos}")

# Rutas
ruta_completa = os.path.join("carpeta", "archivo.txt")
print(f"Ruta construida: {ruta_completa}")
```

#### **3.2 Módulo sys - Sistema**
```python
import sys

# Información del sistema
print(f"Versión de Python: {sys.version}")
print(f"Plataforma: {sys.platform}")

# Argumentos de línea de comandos
print(f"Argumentos: {sys.argv}")

# Rutas de búsqueda de módulos
print(f"Rutas de búsqueda: {sys.path}")
```

#### **3.3 Módulo datetime - Fechas y Tiempo**
```python
from datetime import datetime, date, timedelta

# Fecha y hora actual
ahora = datetime.now()
print(f"Fecha y hora actual: {ahora}")

# Fecha específica
fecha = date(2024, 1, 15)
print(f"Fecha específica: {fecha}")

# Operaciones con fechas
mañana = ahora + timedelta(days=1)
print(f"Mañana: {mañana}")

# Formateo de fechas
formato = ahora.strftime("%d/%m/%Y %H:%M:%S")
print(f"Formato personalizado: {formato}")
```

#### **3.4 Módulo random - Números Aleatorios**
```python
import random

# Números aleatorios
numero = random.randint(1, 100)
print(f"Número aleatorio entre 1 y 100: {numero}")

# Selección aleatoria
colores = ["rojo", "verde", "azul", "amarillo"]
color_elegido = random.choice(colores)
print(f"Color elegido: {color_elegido}")

# Mezclar lista
numeros = [1, 2, 3, 4, 5]
random.shuffle(numeros)
print(f"Lista mezclada: {numeros}")

# Semilla para reproducibilidad
random.seed(42)
print(f"Con semilla 42: {random.randint(1, 10)}")
```

### 4. Crear Módulos Propios

#### **4.1 Estructura de un Módulo**
```python
# archivo: mi_modulo.py

# Docstring del módulo
"""
Este es un módulo de ejemplo que contiene funciones útiles.
"""

# Variables del módulo
VERSION = "1.0.0"
AUTOR = "Tu Nombre"

# Funciones del módulo
def saludar(nombre):
    """Saluda a una persona por su nombre."""
    return f"¡Hola {nombre}!"

def calcular_promedio(numeros):
    """Calcula el promedio de una lista de números."""
    if not numeros:
        return 0
    return sum(numeros) / len(numeros)

def es_primo(numero):
    """Verifica si un número es primo."""
    if numero < 2:
        return False
    for i in range(2, int(numero ** 0.5) + 1):
        if numero % i == 0:
            return False
    return True

# Código que se ejecuta solo cuando se ejecuta directamente
if __name__ == "__main__":
    print("Ejecutando módulo directamente")
    print(saludar("Mundo"))
    print(f"Promedio de [1, 2, 3, 4, 5]: {calcular_promedio([1, 2, 3, 4, 5])}")
    print(f"¿7 es primo? {es_primo(7)}")
```

#### **4.2 Usar el Módulo Propio**
```python
# En otro archivo
import mi_modulo

# Usar funciones del módulo
print(mi_modulo.saludar("Juan"))
print(f"Versión: {mi_modulo.VERSION}")

# Importar funciones específicas
from mi_modulo import calcular_promedio, es_primo
numeros = [10, 20, 30, 40, 50]
print(f"Promedio: {calcular_promedio(numeros)}")
print(f"¿17 es primo? {es_primo(17)}")
```

### 5. Paquetes Básicos

#### **5.1 Estructura de un Paquete**
```
mi_paquete/
├── __init__.py
├── modulo1.py
├── modulo2.py
└── subpaquete/
    ├── __init__.py
    └── modulo3.py
```

#### **5.2 Archivo __init__.py**
```python
# archivo: __init__.py
"""
Paquete mi_paquete
"""

__version__ = "1.0.0"
__author__ = "Tu Nombre"

# Importar funciones principales para facilitar el uso
from .modulo1 import funcion_principal
from .modulo2 import clase_principal

# Lista de funciones disponibles
__all__ = ['funcion_principal', 'clase_principal']
```

#### **5.3 Usar el Paquete**
```python
# Importar desde el paquete
from mi_paquete import funcion_principal
from mi_paquete.subpaquete import modulo3

# O importar módulos específicos
import mi_paquete.modulo1 as mod1
import mi_paquete.subpaquete.modulo3 as mod3
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Explorador de Sistema con Módulos**
Crea un programa que explore el sistema usando módulos estándar:

```python
def explorador_sistema():
    import os
    import sys
    import platform
    from datetime import datetime
    
    print("=== EXPLORADOR DE SISTEMA ===\n")
    
    # Información del sistema
    print("Información del Sistema:")
    print(f"  Plataforma: {platform.system()}")
    print(f"  Versión: {platform.version()}")
    print(f"  Arquitectura: {platform.machine()}")
    print(f"  Procesador: {platform.processor()}")
    
    # Información de Python
    print(f"\nInformación de Python:")
    print(f"  Versión: {sys.version}")
    print(f"  Ejecutable: {sys.executable}")
    print(f"  Plataforma: {sys.platform}")
    
    # Información del directorio
    print(f"\nInformación del Directorio:")
    print(f"  Directorio actual: {os.getcwd()}")
    print(f"  Usuario: {os.getlogin()}")
    print(f"  Variables de entorno HOME: {os.getenv('HOME', 'No definida')}")
    
    # Listar archivos del directorio actual
    print(f"\nArchivos en el directorio actual:")
    try:
        archivos = os.listdir(".")
        for archivo in archivos[:10]:  # Mostrar solo los primeros 10
            ruta_completa = os.path.join(".", archivo)
            if os.path.isfile(ruta_completa):
                tamaño = os.path.getsize(ruta_completa)
                print(f"  📄 {archivo} ({tamaño} bytes)")
            elif os.path.isdir(ruta_completa):
                print(f"  📁 {archivo}/")
        
        if len(archivos) > 10:
            print(f"  ... y {len(archivos) - 10} archivos más")
    
    except PermissionError:
        print("  No se puede acceder al directorio")
    
    # Fecha y hora
    print(f"\nFecha y Hora:")
    ahora = datetime.now()
    print(f"  Actual: {ahora.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"  Timestamp: {ahora.timestamp()}")

explorador_sistema()
```

### **Ejercicio 2: Generador de Datos Aleatorios**
Crea un programa que genere diferentes tipos de datos aleatorios:

```python
def generador_datos_aleatorios():
    import random
    import string
    from datetime import datetime, timedelta
    
    print("=== GENERADOR DE DATOS ALEATORIOS ===\n")
    
    # Generar números aleatorios
    print("Números Aleatorios:")
    print(f"  Entero (1-100): {random.randint(1, 100)}")
    print(f"  Float (0-1): {random.random():.4f}")
    print(f"  Float (10-20): {random.uniform(10, 20):.2f}")
    print(f"  Número par (0-50): {random.randrange(0, 51, 2)}")
    
    # Generar texto aleatorio
    print(f"\nTexto Aleatorio:")
    letras = string.ascii_letters + string.digits
    texto_aleatorio = ''.join(random.choice(letras) for _ in range(10))
    print(f"  String aleatorio: {texto_aleatorio}")
    
    palabras = ["python", "programación", "desarrollo", "software", "código"]
    palabra_aleatoria = random.choice(palabras)
    print(f"  Palabra aleatoria: {palabra_aleatoria}")
    
    # Generar fechas aleatorias
    print(f"\nFechas Aleatorias:")
    fecha_inicio = datetime(2020, 1, 1)
    fecha_fin = datetime(2024, 12, 31)
    
    dias_aleatorios = random.randint(0, (fecha_fin - fecha_inicio).days)
    fecha_aleatoria = fecha_inicio + timedelta(days=dias_aleatorios)
    print(f"  Fecha aleatoria: {fecha_aleatoria.strftime('%d/%m/%Y')}")
    
    # Generar listas aleatorias
    print(f"\nListas Aleatorias:")
    numeros = list(range(1, 11))
    random.shuffle(numeros)
    print(f"  Lista mezclada: {numeros}")
    
    muestra = random.sample(numeros, 5)
    print(f"  Muestra de 5 elementos: {muestra}")
    
    # Generar contraseñas
    print(f"\nContraseñas Aleatorias:")
    contraseña_simple = ''.join(random.choice(string.ascii_lowercase) for _ in range(8))
    print(f"  Simple (8 minúsculas): {contraseña_simple}")
    
    contraseña_compleja = ''.join(random.choice(string.ascii_letters + string.digits + "!@#$%") for _ in range(12))
    print(f"  Compleja (12 caracteres): {contraseña_compleja}")
    
    # Simular lanzamiento de dados
    print(f"\nLanzamiento de Dados:")
    dado1 = random.randint(1, 6)
    dado2 = random.randint(1, 6)
    print(f"  Dado 1: {dado1}")
    print(f"  Dado 2: {dado2}")
    print(f"  Suma: {dado1 + dado2}")

generador_datos_aleatorios()
```

### **Ejercicio 3: Crear y Usar Módulo Propio**
Crea un módulo de utilidades matemáticas y úsalo:

```python
# Primero, crear el módulo (guardar como 'utilidades_matematicas.py')
def crear_modulo_matematicas():
    # Crear el archivo del módulo
    codigo_modulo = '''"""
Módulo de utilidades matemáticas
"""

import math

def factorial(n):
    """Calcula el factorial de un número."""
    if n < 0:
        return "Error: No hay factorial de números negativos"
    if n == 0 or n == 1:
        return 1
    resultado = 1
    for i in range(2, n + 1):
        resultado *= i
    return resultado

def es_primo(n):
    """Verifica si un número es primo."""
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

def fibonacci(n):
    """Genera la secuencia de Fibonacci hasta n términos."""
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    elif n == 2:
        return [0, 1]
    
    secuencia = [0, 1]
    for i in range(2, n):
        siguiente = secuencia[i-1] + secuencia[i-2]
        secuencia.append(siguiente)
    return secuencia

def mcd(a, b):
    """Calcula el máximo común divisor usando el algoritmo de Euclides."""
    while b:
        a, b = b, a % b
    return a

def mcm(a, b):
    """Calcula el mínimo común múltiplo."""
    return abs(a * b) // mcd(a, b)

# Constantes matemáticas
PI = math.pi
E = math.e
PHI = (1 + math.sqrt(5)) / 2  # Número áureo

if __name__ == "__main__":
    print("Módulo de utilidades matemáticas")
    print(f"Factorial de 5: {factorial(5)}")
    print(f"¿7 es primo? {es_primo(7)}")
    print(f"Fibonacci de 8 términos: {fibonacci(8)}")
    print(f"MCD de 48 y 18: {mcd(48, 18)}")
    print(f"MCM de 12 y 18: {mcm(12, 18)}")
    print(f"PI: {PI}")
    print(f"E: {E}")
    print(f"PHI: {PHI}")
'''
    
    # Escribir el módulo a un archivo
    with open('utilidades_matematicas.py', 'w', encoding='utf-8') as f:
        f.write(codigo_modulo)
    
    print("Módulo 'utilidades_matematicas.py' creado exitosamente")

def usar_modulo_matematicas():
    try:
        # Importar el módulo creado
        import utilidades_matematicas as um
        
        print("=== USANDO MÓDULO DE UTILIDADES MATEMÁTICAS ===\n")
        
        # Usar funciones del módulo
        print("Cálculos Matemáticos:")
        print(f"  Factorial de 6: {um.factorial(6)}")
        print(f"  ¿13 es primo? {um.es_primo(13)}")
        print(f"  ¿15 es primo? {um.es_primo(15)}")
        
        print(f"\nSecuencia de Fibonacci:")
        fib_10 = um.fibonacci(10)
        print(f"  Primeros 10 términos: {fib_10}")
        print(f"  Suma de los primeros 10: {sum(fib_10)}")
        
        print(f"\nMáximo Común Divisor y Mínimo Común Múltiplo:")
        print(f"  MCD(36, 48): {um.mcd(36, 48)}")
        print(f"  MCM(36, 48): {um.mcm(36, 48)}")
        
        print(f"\nConstantes Matemáticas:")
        print(f"  PI: {um.PI:.6f}")
        print(f"  E: {um.E:.6f}")
        print(f"  PHI (número áureo): {um.PHI:.6f}")
        
        # Importar funciones específicas
        from utilidades_matematicas import factorial, es_primo
        
        print(f"\nUsando funciones importadas directamente:")
        print(f"  Factorial de 7: {factorial(7)}")
        print(f"  ¿17 es primo? {es_primo(17)}")
        
    except ImportError:
        print("Error: No se pudo importar el módulo")
        print("Asegúrate de que 'utilidades_matematicas.py' esté en el mismo directorio")

# Ejecutar el ejercicio
if __name__ == "__main__":
    crear_modulo_matematicas()
    print("\n" + "="*50 + "\n")
    usar_modulo_matematicas()
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Archivos con Módulos**

Crea un sistema que:
1. Use módulos estándar para operaciones de archivos
2. Implemente un módulo propio de utilidades
3. Organice funcionalidades en paquetes
4. Maneje diferentes tipos de archivos
5. Implemente logging y configuración

```python
# Estructura del proyecto
def crear_modulo_utilidades():
    # Implementar módulo de utilidades
    pass

def crear_paquete_archivos():
    # Implementar paquete para gestión de archivos
    pass

def main():
    # Programa principal
    pass

if __name__ == "__main__":
    main()
```

---

## 🔍 Casos de Uso Real

### **1. Configuración de Aplicación**
```python
# config.py
import os
from pathlib import Path

class Config:
    BASE_DIR = Path(__file__).parent
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///app.db')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    @classmethod
    def get_database_path(cls):
        return cls.BASE_DIR / 'database' / 'app.db'
```

### **2. Utilidades de Archivos**
```python
# utils/file_utils.py
import os
import shutil
from pathlib import Path

def crear_directorio_si_no_existe(ruta):
    Path(ruta).mkdir(parents=True, exist_ok=True)

def copiar_archivo(origen, destino):
    shutil.copy2(origen, destino)

def obtener_tamaño_archivo(ruta):
    return os.path.getsize(ruta)

def listar_archivos_por_extension(directorio, extension):
    return list(Path(directorio).glob(f"*.{extension}"))
```

---

## 📚 Recursos Adicionales

- [Python Modules](https://docs.python.org/3/tutorial/modules.html)
- [Python Standard Library](https://docs.python.org/3/library/)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los módulos organizan y reutilizan código
- ✅ Los módulos estándar proporcionan funcionalidades útiles
- ✅ Se pueden crear módulos y paquetes propios
- ✅ La importación puede ser completa o específica
- ✅ Los paquetes organizan módulos relacionados

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto
- 🔄 Crear módulos propios
- 🔄 Prepararse para el proyecto integrador

---

## 🚀 Siguiente Clase

En la **Clase 10: Proyecto Integrador**, implementarás:
- Calculadora básica con Python
- Integración de todos los conceptos
- Manejo de entrada del usuario
- Validación de datos
- Interfaz de línea de comandos

---

**¡Excelente trabajo! Has dominado los módulos básicos en Python! 🎉**
