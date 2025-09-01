# 📚 Clase 6: Strings y Texto

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 5: Colecciones Básicas](clase_5_colecciones.md)
- **➡️ Siguiente**: [Clase 7: Funciones Básicas](clase_7_funciones.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender la creación y manipulación de strings
- Dominar métodos de string y operaciones básicas
- Aplicar formateo de strings (f-strings, format)
- Entender operaciones con texto y búsqueda
- Implementar validaciones de texto

---

## 📖 Contenido Teórico

### 1. ¿Qué son los Strings?

Los strings son secuencias inmutables de caracteres Unicode. En Python, se pueden crear usando comillas simples, dobles o triples.

```python
# Creación de strings
nombre = 'Juan'
apellido = "Pérez"
direccion = """Calle Mayor, 123
Madrid, España"""

# Concatenación
nombre_completo = nombre + " " + apellido
```

### 2. Métodos de String

#### **2.1 Métodos de Búsqueda y Reemplazo**
```python
texto = "Python es un lenguaje de programación"

# Búsqueda
posicion = texto.find("lenguaje")      # 12
posicion = texto.index("Python")       # 0
existe = "programación" in texto       # True

# Reemplazo
nuevo_texto = texto.replace("Python", "JavaScript")
```

#### **2.2 Métodos de Formato**
```python
texto = "  hola mundo  "

# Limpieza
limpio = texto.strip()                 # "hola mundo"
izquierda = texto.lstrip()             # "hola mundo  "
derecha = texto.rstrip()               # "  hola mundo"

# Transformación
mayusculas = texto.upper()             # "  HOLA MUNDO  "
minusculas = texto.lower()             # "  hola mundo  "
titulo = texto.title()                 # "  Hola Mundo  "
```

#### **2.3 Métodos de División y Unión**
```python
texto = "manzana,banana,naranja"

# División
frutas = texto.split(",")              # ['manzana', 'banana', 'naranja']
palabras = "hola mundo".split()        # ['hola', 'mundo']

# Unión
texto_unido = "-".join(frutas)         # "manzana-banana-naranja"
```

### 3. Formateo de Strings

#### **3.1 F-strings (Python 3.6+)**
```python
nombre = "María"
edad = 25
altura = 1.65

# F-string básico
mensaje = f"Hola {nombre}, tienes {edad} años"
print(mensaje)

# F-string con formato
precio = 19.99
formato_precio = f"El precio es: ${precio:.2f}"
print(formato_precio)

# F-string con expresiones
resultado = f"El doble de {edad} es {edad * 2}"
print(resultado)
```

#### **3.2 Método format()**
```python
# Formato posicional
mensaje = "Hola {}, tienes {} años".format("Juan", 30)

# Formato con nombres
mensaje = "Hola {nombre}, tienes {edad} años".format(
    nombre="Ana", 
    edad=28
)

# Formato con índices
mensaje = "Hola {0}, tienes {1} años".format("Carlos", 35)
```

### 4. Operaciones con Texto

#### **4.1 Validaciones**
```python
texto = "Python123"

# Verificar tipo de caracteres
es_alfanumerico = texto.isalnum()      # True
es_alfabetico = texto.isalpha()        # False
es_numerico = texto.isdigit()          # False
es_mayuscula = texto.isupper()         # False
es_minuscula = texto.islower()         # False

# Verificar inicio y fin
empieza_con = texto.startswith("Py")   # True
termina_con = texto.endswith("23")     # True
```

#### **4.2 Manipulación Avanzada**
```python
# Contar ocurrencias
texto = "hola hola mundo hola"
conteo = texto.count("hola")           # 3

# Encontrar todas las posiciones
posiciones = []
inicio = 0
while True:
    pos = texto.find("hola", inicio)
    if pos == -1:
        break
    posiciones.append(pos)
    inicio = pos + 1

print(f"Posiciones de 'hola': {posiciones}")
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Validador de Texto**
Crea un programa que valide diferentes aspectos de un texto:

```python
def validador_texto():
    texto = input("Ingresa un texto para validar: ")
    
    print("\n=== VALIDACIÓN DE TEXTO ===")
    print(f"Texto original: '{texto}'")
    print(f"Longitud: {len(texto)} caracteres")
    print(f"¿Empieza con mayúscula? {texto[0].isupper() if texto else False}")
    print(f"¿Termina con punto? {texto.endswith('.') if texto else False}")
    print(f"¿Contiene solo letras? {texto.isalpha() if texto else False}")
    print(f"¿Contiene números? {any(c.isdigit() for c in texto)}")
    
    # Estadísticas
    mayusculas = sum(1 for c in texto if c.isupper())
    minusculas = sum(1 for c in texto if c.islower())
    numeros = sum(1 for c in texto if c.isdigit())
    espacios = sum(1 for c in texto if c.isspace())
    
    print(f"\nEstadísticas:")
    print(f"Mayúsculas: {mayusculas}")
    print(f"Minúsculas: {minusculas}")
    print(f"Números: {numeros}")
    print(f"Espacios: {espacios}")

validador_texto()
```

### **Ejercicio 2: Formateador de Texto**
Crea un programa que formatee texto de diferentes maneras:

```python
def formateador_texto():
    texto = input("Ingresa un texto para formatear: ")
    
    print("\n=== FORMATOS DE TEXTO ===")
    print(f"Original: {texto}")
    print(f"Mayúsculas: {texto.upper()}")
    print(f"Minúsculas: {texto.lower()}")
    print(f"Título: {texto.title()}")
    print(f"Capitalizado: {texto.capitalize()}")
    
    # Formateo personalizado
    palabras = texto.split()
    if palabras:
        print(f"Primera palabra: {palabras[0]}")
        print(f"Última palabra: {palabras[-1]}")
        print(f"Palabras en orden inverso: {' '.join(palabras[::-1])}")
    
    # F-string con formato
    longitud = len(texto)
    print(f"\nEl texto '{texto}' tiene {longitud} caracteres")
    
    if longitud > 10:
        print("Es un texto largo")
    elif longitud > 5:
        print("Es un texto mediano")
    else:
        print("Es un texto corto")

formateador_texto()
```

### **Ejercicio 3: Buscador de Palabras**
Crea un programa que busque palabras en un texto:

```python
def buscador_palabras():
    texto = input("Ingresa el texto principal: ")
    palabra_buscar = input("Ingresa la palabra a buscar: ")
    
    print(f"\n=== BÚSQUEDA DE PALABRAS ===")
    print(f"Texto: {texto}")
    print(f"Palabra a buscar: {palabra_buscar}")
    
    # Búsqueda simple
    if palabra_buscar in texto:
        print(f"✓ La palabra '{palabra_buscar}' SÍ está en el texto")
        
        # Encontrar todas las posiciones
        posiciones = []
        inicio = 0
        while True:
            pos = texto.find(palabra_buscar, inicio)
            if pos == -1:
                break
            posiciones.append(pos)
            inicio = pos + 1
        
        print(f"Posiciones encontradas: {posiciones}")
        print(f"Total de ocurrencias: {len(posiciones)}")
        
        # Mostrar contexto
        for pos in posiciones:
            inicio_ctx = max(0, pos - 10)
            fin_ctx = min(len(texto), pos + len(palabra_buscar) + 10)
            contexto = texto[inicio_ctx:fin_ctx]
            print(f"Contexto en posición {pos}: ...{contexto}...")
    
    else:
        print(f"✗ La palabra '{palabra_buscar}' NO está en el texto")
    
    # Búsqueda insensible a mayúsculas
    if palabra_buscar.lower() in texto.lower():
        print("Nota: La palabra existe ignorando mayúsculas/minúsculas")

buscador_palabras()
```

---

## 🎯 Proyecto de la Clase

### **Editor de Texto Simple**

Crea un editor que:
1. Permita ingresar texto
2. Aplique diferentes formatos
3. Busque y reemplace texto
4. Valide el contenido
5. Genere estadísticas

```python
# Estructura del proyecto
def aplicar_formato(texto, formato):
    # Implementar formatos
    pass

def buscar_reemplazar(texto, buscar, reemplazar):
    # Implementar búsqueda y reemplazo
    pass

def generar_estadisticas(texto):
    # Implementar estadísticas
    pass

def main():
    # Programa principal
    pass

if __name__ == "__main__":
    main()
```

---

## 🔍 Casos de Uso Real

### **1. Validación de Formularios**
```python
def validar_email(email):
    if '@' not in email or '.' not in email:
        return False, "Email inválido"
    
    if len(email) < 5:
        return False, "Email demasiado corto"
    
    if email.count('@') > 1:
        return False, "Email no puede tener múltiples @"
    
    return True, "Email válido"
```

### **2. Procesamiento de Texto**
```python
def limpiar_texto(texto):
    # Eliminar espacios extra
    texto = ' '.join(texto.split())
    
    # Capitalizar primera letra
    texto = texto.capitalize()
    
    # Asegurar que termine con punto
    if not texto.endswith('.'):
        texto += '.'
    
    return texto
```

---

## 📚 Recursos Adicionales

- [Python String Methods](https://docs.python.org/3/library/stdtypes.html#string-methods)
- [Python String Formatting](https://docs.python.org/3/tutorial/inputoutput.html#fancier-output-formatting)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los strings son secuencias inmutables de caracteres
- ✅ F-strings son la forma moderna de formatear texto
- ✅ Los métodos de string facilitan la manipulación
- ✅ Las validaciones de texto son esenciales
- ✅ El formateo mejora la presentación

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto
- 🔄 Practicar con diferentes formatos
- 🔄 Prepararse para la siguiente clase sobre funciones

---

## 🚀 Siguiente Clase

En la **Clase 7: Funciones Básicas**, aprenderás:
- Definición de funciones (def)
- Parámetros y argumentos
- Valores de retorno
- Scope local y global
- Funciones lambda

---

**¡Excelente trabajo! Has dominado el manejo de strings en Python! 🎉**
