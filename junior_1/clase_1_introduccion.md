# 📚 Clase 1: Introducción a Python

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [README del Módulo](README.md)
- **➡️ Siguiente**: [Clase 2: Variables y Tipos de Datos](clase_2_variables_tipos.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender la historia y evolución de Python
- Instalar y configurar Python en tu sistema
- Escribir y ejecutar tu primer programa
- Familiarizarte con IDEs y editores de código
- Entender las ventajas de Python sobre otros lenguajes

---

## 📖 Contenido Teórico

### 1. ¿Qué es Python?

Python es un lenguaje de programación de alto nivel, interpretado, orientado a objetos y de propósito general. Fue creado por Guido van Rossum y lanzado por primera vez en 1991.

**Características principales:**
- **Interpretado**: No requiere compilación previa
- **Multiplataforma**: Funciona en Windows, macOS y Linux
- **Orientado a objetos**: Soporta programación orientada a objetos
- **Tipado dinámico**: Los tipos se determinan en tiempo de ejecución
- **Sintaxis clara**: Código legible y fácil de entender
- **Gran ecosistema**: Miles de librerías y frameworks disponibles

### 2. Historia y Evolución de Python

#### **Versiones Principales:**
- **Python 1.x (1991-2000)**: Versiones iniciales con características básicas
- **Python 2.x (2000-2020)**: Versión estable y ampliamente utilizada
- **Python 3.x (2008-actualidad)**: Versión moderna con mejoras significativas

#### **Hitos Importantes:**
- **1991**: Primera versión pública
- **2000**: Lanzamiento de Python 2.0
- **2008**: Lanzamiento de Python 3.0
- **2020**: Fin de soporte para Python 2.7
- **2023**: Python 3.12 con mejoras de rendimiento

### 3. ¿Por qué Python?

#### **Ventajas:**
- **Fácil de aprender**: Sintaxis clara y legible
- **Productivo**: Menos código para lograr más
- **Versátil**: Web, data science, AI, automation, etc.
- **Comunidad activa**: Gran soporte y documentación
- **Demanda laboral**: Uno de los lenguajes más solicitados

#### **Casos de Uso:**
- **Desarrollo web**: Django, Flask, FastAPI
- **Data Science**: Pandas, NumPy, Matplotlib
- **Machine Learning**: TensorFlow, PyTorch, Scikit-learn
- **Automatización**: Scripts, bots, herramientas CLI
- **DevOps**: Automatización, testing, deployment

---

## 🛠️ Instalación y Configuración

### 1. Descargar Python

#### **Windows:**
1. Ve a [python.org/downloads](https://www.python.org/downloads/)
2. Descarga la última versión estable (3.11+)
3. Ejecuta el instalador
4. **IMPORTANTE**: Marca "Add Python to PATH"
5. Completa la instalación

#### **macOS:**
```bash
# Usando Homebrew (recomendado)
brew install python

# O descargar desde python.org
```

#### **Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip
```

### 2. Verificar la Instalación

Abre una terminal o command prompt y ejecuta:

```bash
python --version
# o
python3 --version
```

Deberías ver algo como: `Python 3.11.5`

### 3. Instalar pip (Gestor de Paquetes)

```bash
# Verificar si pip está instalado
pip --version

# Si no está instalado, instalarlo
python -m ensurepip --upgrade
```

---

## 🚀 Tu Primer Programa

### 1. Crear el Archivo

Crea un archivo llamado `hola_mundo.py` con el siguiente contenido:

```python
# Mi primer programa en Python
print("¡Hola, Mundo!")
print("Bienvenido al curso de Python")

# Variables básicas
nombre = "Estudiante"
edad = 25
print(f"Mi nombre es {nombre} y tengo {edad} años")

# Operación matemática simple
resultado = 2 + 3
print(f"2 + 3 = {resultado}")
```

### 2. Ejecutar el Programa

#### **Desde la Terminal:**
```bash
python hola_mundo.py
# o
python3 hola_mundo.py
```

#### **Desde un IDE:**
- Abre el archivo en tu editor
- Busca el botón "Run" o "Play"
- O usa la combinación de teclas (Ctrl+F5 en VS Code)

### 3. Resultado Esperado

```
¡Hola, Mundo!
Bienvenido al curso de Python
Mi nombre es Estudiante y tengo 25 años
2 + 3 = 5
```

---

## 💻 IDEs y Editores Recomendados

### 1. **Visual Studio Code (Recomendado para Principiantes)**
- **Ventajas**: Gratuito, extensible, integración con Python
- **Extensiones**: Python, Pylance, Python Docstring Generator
- **Descarga**: [code.visualstudio.com](https://code.visualstudio.com/)

### 2. **PyCharm**
- **Ventajas**: IDE completo, debugging avanzado, refactoring
- **Versiones**: Community (gratuita) y Professional (de pago)
- **Descarga**: [jetbrains.com/pycharm](https://www.jetbrains.com/pycharm/)

### 3. **Jupyter Notebook**
- **Ventajas**: Ideal para data science, ejecución interactiva
- **Instalación**: `pip install jupyter`
- **Uso**: `jupyter notebook`

### 4. **Editores de Texto Simples**
- **Notepad++** (Windows)
- **Sublime Text**
- **Atom**

---

## 🔍 Python vs Otros Lenguajes

### **Comparación con JavaScript:**
```python
# Python
def saludar(nombre):
    return f"¡Hola {nombre}!"

# JavaScript
function saludar(nombre) {
    return `¡Hola ${nombre}!`;
}
```

### **Comparación con Java:**
```python
# Python
class Persona:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def saludar(self):
        return f"¡Hola, soy {self.nombre}!"

# Java
public class Persona {
    private String nombre;
    
    public Persona(String nombre) {
        this.nombre = nombre;
    }
    
    public String saludar() {
        return "¡Hola, soy " + this.nombre + "!";
    }
}
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Instalación y Verificación**
1. Instala Python en tu sistema
2. Verifica la instalación desde la terminal
3. Instala pip si no está incluido
4. Ejecuta `python --version` y `pip --version`

### **Ejercicio 2: Primer Programa**
1. Crea un archivo llamado `mi_primer_programa.py`
2. Escribe un programa que imprima tu nombre y edad
3. Incluye una operación matemática simple
4. Ejecuta el programa desde la terminal

### **Ejercicio 3: Exploración del Entorno**
1. Abre Python en modo interactivo (`python` en terminal)
2. Ejecuta `help()` para ver la ayuda
3. Prueba algunos comandos básicos como `print("Hola")`
4. Usa `exit()` para salir

### **Ejercicio 4: Comparación de IDEs**
1. Instala VS Code o PyCharm Community
2. Crea un proyecto Python simple
3. Escribe y ejecuta código desde el IDE
4. Compara la experiencia con el editor de texto

### **Ejercicio 5: Investigación**
1. Investiga sobre las últimas versiones de Python
2. Busca información sobre PEP 8 (guía de estilo)
3. Identifica 3 frameworks populares de Python
4. Encuentra 3 empresas que usen Python

---

## 🎯 Proyecto de la Clase

### **Calculadora Simple de Saludo**

Crea un programa que:
1. Pida al usuario su nombre
2. Pida su edad
3. Calcule el año de nacimiento aproximado
4. Genere un saludo personalizado
5. Muestre información adicional (signo del zodíaco, etc.)

```python
# Ejemplo de estructura
def obtener_datos_usuario():
    # Implementar lógica aquí
    pass

def calcular_ano_nacimiento(edad):
    # Implementar lógica aquí
    pass

def generar_saludo(nombre, edad, ano_nacimiento):
    # Implementar lógica aquí
    pass

def main():
    # Programa principal
    pass

if __name__ == "__main__":
    main()
```

---

## 📚 Recursos Adicionales

### **Documentación Oficial:**
- [Python.org](https://www.python.org/)
- [Python Tutorial](https://docs.python.org/3/tutorial/)
- [Python Standard Library](https://docs.python.org/3/library/)

### **Tutoriales y Cursos:**
- [Real Python](https://realpython.com/)
- [Python for Everybody](https://www.py4e.com/)
- [Learn Python](https://www.learnpython.org/)

### **Comunidad:**
- [Python Discord](https://discord.gg/python)
- [Reddit r/Python](https://www.reddit.com/r/Python/)
- [Stack Overflow Python](https://stackoverflow.com/questions/tagged/python)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Python es un lenguaje interpretado, multiplataforma y orientado a objetos
- ✅ Python 3.x es la versión moderna y recomendada
- ✅ La instalación incluye Python y pip por defecto
- ✅ VS Code es un excelente editor para principiantes
- ✅ El primer programa debe ser simple y funcional

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios de esta clase
- 🔄 Implementar el proyecto de la clase
- 🔄 Leer la documentación recomendada
- 🔄 Prepararse para la siguiente clase sobre variables y tipos

---

## 🚀 Siguiente Clase

En la **Clase 2: Variables y Tipos de Datos**, aprenderás:
- Cómo declarar y usar variables
- Los diferentes tipos de datos en Python
- Conversiones entre tipos
- Convenciones de nomenclatura
- Variables dinámicas y mutabilidad

---

**¡Felicidades por completar tu primera clase de Python! 🎉**

**Recuerda**: La práctica es la clave del aprendizaje. Dedica tiempo a experimentar con el código y no dudes en consultar la documentación cuando tengas dudas.
