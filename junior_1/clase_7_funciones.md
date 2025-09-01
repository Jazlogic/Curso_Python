# 📚 Clase 7: Funciones Básicas

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 6: Strings y Texto](clase_6_strings.md)
- **➡️ Siguiente**: [Clase 8: Scope y Namespaces](clase_8_scope.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender la definición y uso de funciones
- Dominar parámetros y argumentos
- Entender valores de retorno
- Aplicar scope local y global
- Implementar funciones lambda

---

## 📖 Contenido Teórico

### 1. ¿Qué son las Funciones?

Las funciones son bloques de código reutilizables que realizan una tarea específica. Permiten organizar el código, evitar repetición y facilitar el mantenimiento.

```python
# Definición básica
def saludar():
    print("¡Hola!")

# Llamada a la función
saludar()  # Imprime: ¡Hola!
```

### 2. Definición de Funciones

#### **2.1 Sintaxis Básica**
```python
def nombre_funcion(parametros):
    # Cuerpo de la función
    # Código a ejecutar
    return valor  # Opcional

# Ejemplo
def calcular_area_rectangulo(base, altura):
    area = base * altura
    return area

# Uso
resultado = calcular_area_rectangulo(5, 3)
print(f"El área es: {resultado}")
```

#### **2.2 Parámetros y Argumentos**
```python
# Parámetros posicionales
def saludar_persona(nombre, edad):
    print(f"Hola {nombre}, tienes {edad} años")

# Llamada con argumentos posicionales
saludar_persona("Juan", 25)

# Argumentos con nombre
saludar_persona(edad=30, nombre="María")

# Parámetros con valores por defecto
def saludar_persona_defecto(nombre="Usuario", edad=18):
    print(f"Hola {nombre}, tienes {edad} años")

saludar_persona_defecto()  # Usa valores por defecto
saludar_persona_defecto("Ana")  # Solo cambia nombre
```

### 3. Valores de Retorno

#### **3.1 Return Básico**
```python
def sumar(a, b):
    resultado = a + b
    return resultado

# Capturar el valor retornado
suma = sumar(10, 5)
print(f"La suma es: {suma}")

# Función sin return (retorna None)
def funcion_sin_retorno():
    print("Esta función no retorna nada")

resultado = funcion_sin_retorno()
print(f"Resultado: {resultado}")  # None
```

#### **3.2 Múltiples Valores de Retorno**
```python
def obtener_info_persona(nombre, edad):
    es_mayor = edad >= 18
    categoria = "adulto" if es_mayor else "menor"
    return nombre, edad, es_mayor, categoria

# Desempaquetar múltiples valores
nombre, edad, es_mayor, categoria = obtener_info_persona("Carlos", 20)
print(f"{nombre} es {categoria}")

# O usar directamente
info = obtener_info_persona("Ana", 16)
print(f"Info: {info}")
```

### 4. Scope y Variables

#### **4.1 Variables Locales y Globales**
```python
# Variable global
contador = 0

def incrementar_contador():
    # Variable local
    contador_local = 10
    print(f"Contador local: {contador_local}")
    
    # Acceder a variable global
    global contador
    contador += 1
    print(f"Contador global: {contador}")

incrementar_contador()
print(f"Contador después: {contador}")
```

#### **4.2 Nonlocal para Variables Anidadas**
```python
def funcion_externa():
    x = 10
    
    def funcion_interna():
        nonlocal x
        x = 20
        print(f"Valor interno: {x}")
    
    funcion_interna()
    print(f"Valor externo: {x}")

funcion_externa()
```

### 5. Funciones Lambda

#### **5.1 Sintaxis y Uso**
```python
# Función lambda básica
cuadrado = lambda x: x ** 2
print(cuadrado(5))  # 25

# Lambda con múltiples parámetros
suma = lambda a, b: a + b
print(suma(3, 7))  # 10

# Lambda con condicionales
es_par = lambda x: "Par" if x % 2 == 0 else "Impar"
print(es_par(4))  # Par
print(es_par(7))  # Impar
```

#### **5.2 Uso con Funciones de Orden Superior**
```python
# Con map()
numeros = [1, 2, 3, 4, 5]
cuadrados = list(map(lambda x: x**2, numeros))
print(cuadrados)  # [1, 4, 9, 16, 25]

# Con filter()
pares = list(filter(lambda x: x % 2 == 0, numeros))
print(pares)  # [2, 4]

# Con sorted()
nombres = ["Ana", "Juan", "María", "Carlos"]
ordenados = sorted(nombres, key=lambda x: len(x))
print(ordenados)  # ['Ana', 'Juan', 'María', 'Carlos']
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Calculadora de Funciones**
Crea funciones para diferentes operaciones matemáticas:

```python
def calculadora_avanzada():
    def suma(a, b):
        return a + b
    
    def resta(a, b):
        return a - b
    
    def multiplicacion(a, b):
        return a * b
    
    def division(a, b):
        if b == 0:
            return "Error: División por cero"
        return a / b
    
    def potencia(base, exponente):
        return base ** exponente
    
    def raiz_cuadrada(numero):
        if numero < 0:
            return "Error: No hay raíz cuadrada de números negativos"
        return numero ** 0.5
    
    # Menú interactivo
    while True:
        print("\n=== CALCULADORA AVANZADA ===")
        print("1. Suma")
        print("2. Resta")
        print("3. Multiplicación")
        print("4. División")
        print("5. Potencia")
        print("6. Raíz cuadrada")
        print("7. Salir")
        
        opcion = input("Selecciona una operación: ")
        
        if opcion == "7":
            print("¡Hasta luego!")
            break
        
        if opcion in ["1", "2", "3", "4", "5"]:
            try:
                a = float(input("Primer número: "))
                b = float(input("Segundo número: "))
                
                if opcion == "1":
                    resultado = suma(a, b)
                elif opcion == "2":
                    resultado = resta(a, b)
                elif opcion == "3":
                    resultado = multiplicacion(a, b)
                elif opcion == "4":
                    resultado = division(a, b)
                elif opcion == "5":
                    resultado = potencia(a, b)
                
                print(f"Resultado: {resultado}")
                
            except ValueError:
                print("Error: Ingresa números válidos")
        
        elif opcion == "6":
            try:
                numero = float(input("Número: "))
                resultado = raiz_cuadrada(numero)
                print(f"Resultado: {resultado}")
            except ValueError:
                print("Error: Ingresa un número válido")
        
        else:
            print("Opción inválida")

calculadora_avanzada()
```

### **Ejercicio 2: Validador de Datos con Funciones**
Crea funciones para validar diferentes tipos de datos:

```python
def validador_datos():
    def validar_email(email):
        if '@' not in email or '.' not in email:
            return False, "Email debe contener @ y ."
        if len(email) < 5:
            return False, "Email demasiado corto"
        if email.count('@') > 1:
            return False, "Email no puede tener múltiples @"
        return True, "Email válido"
    
    def validar_telefono(telefono):
        # Eliminar espacios y guiones
        telefono_limpio = ''.join(filter(str.isdigit, telefono))
        
        if len(telefono_limpio) < 7:
            return False, "Teléfono demasiado corto"
        if len(telefono_limpio) > 15:
            return False, "Teléfono demasiado largo"
        return True, "Teléfono válido"
    
    def validar_edad(edad_str):
        try:
            edad = int(edad_str)
            if edad < 0:
                return False, "La edad no puede ser negativa"
            if edad > 150:
                return False, "La edad no puede ser mayor a 150"
            return True, "Edad válida"
        except ValueError:
            return False, "La edad debe ser un número"
    
    def validar_contraseña(contraseña):
        errores = []
        
        if len(contraseña) < 8:
            errores.append("Mínimo 8 caracteres")
        if not any(c.isupper() for c in contraseña):
            errores.append("Al menos una mayúscula")
        if not any(c.islower() for c in contraseña):
            errores.append("Al menos una minúscula")
        if not any(c.isdigit() for c in contraseña):
            errores.append("Al menos un número")
        
        if errores:
            return False, "Errores: " + ", ".join(errores)
        return True, "Contraseña válida"
    
    # Menú de validación
    while True:
        print("\n=== VALIDADOR DE DATOS ===")
        print("1. Validar email")
        print("2. Validar teléfono")
        print("3. Validar edad")
        print("4. Validar contraseña")
        print("5. Salir")
        
        opcion = input("Selecciona una validación: ")
        
        if opcion == "5":
            print("¡Hasta luego!")
            break
        
        if opcion == "1":
            email = input("Ingresa un email: ")
            es_valido, mensaje = validar_email(email)
            print(f"Resultado: {mensaje}")
        
        elif opcion == "2":
            telefono = input("Ingresa un teléfono: ")
            es_valido, mensaje = validar_telefono(telefono)
            print(f"Resultado: {mensaje}")
        
        elif opcion == "3":
            edad = input("Ingresa una edad: ")
            es_valido, mensaje = validar_edad(edad)
            print(f"Resultado: {mensaje}")
        
        elif opcion == "4":
            contraseña = input("Ingresa una contraseña: ")
            es_valido, mensaje = validar_contraseña(contraseña)
            print(f"Resultado: {mensaje}")
        
        else:
            print("Opción inválida")

validador_datos()
```

### **Ejercicio 3: Generador de Funciones con Lambda**
Crea un programa que genere y use funciones lambda dinámicamente:

```python
def generador_funciones_lambda():
    print("=== GENERADOR DE FUNCIONES LAMBDA ===\n")
    
    # Lista de números para probar
    numeros = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    print(f"Números de prueba: {numeros}")
    
    # Función lambda para filtrar números pares
    es_par = lambda x: x % 2 == 0
    numeros_pares = list(filter(es_par, numeros))
    print(f"Números pares: {numeros_pares}")
    
    # Función lambda para elevar al cuadrado
    cuadrado = lambda x: x ** 2
    cuadrados = list(map(cuadrado, numeros))
    print(f"Cuadrados: {cuadrados}")
    
    # Función lambda para verificar si es primo
    def es_primo(n):
        if n < 2:
            return False
        for i in range(2, int(n ** 0.5) + 1):
            if n % i == 0:
                return False
        return True
    
    numeros_primos = list(filter(es_primo, numeros))
    print(f"Números primos: {numeros_primos}")
    
    # Función lambda para calcular factorial
    factorial = lambda n: 1 if n <= 1 else n * factorial(n - 1)
    
    print("\nFactoriales de los primeros 5 números:")
    for i in range(1, 6):
        print(f"Factorial de {i}: {factorial(i)}")
    
    # Función lambda para ordenar por criterios personalizados
    palabras = ["python", "java", "javascript", "c++", "ruby"]
    print(f"\nPalabras originales: {palabras}")
    
    # Ordenar por longitud
    ordenadas_por_longitud = sorted(palabras, key=lambda x: len(x))
    print(f"Ordenadas por longitud: {ordenadas_por_longitud}")
    
    # Ordenar por número de vocales
    vocales = lambda x: sum(1 for c in x.lower() if c in 'aeiou')
    ordenadas_por_vocales = sorted(palabras, key=vocales)
    print(f"Ordenadas por vocales: {ordenadas_por_vocales}")

generador_funciones_lambda()
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Biblioteca con Funciones**

Crea un sistema que:
1. Use funciones para diferentes operaciones
2. Implemente validaciones con funciones
3. Use funciones lambda para filtros
4. Maneje scope de variables correctamente
5. Implemente funciones de utilidad

```python
# Estructura del proyecto
def agregar_libro(biblioteca, titulo, autor, año):
    # Implementar lógica
    pass

def buscar_libro(biblioteca, criterio):
    # Implementar búsqueda
    pass

def filtrar_por_criterio(biblioteca, filtro_lambda):
    # Implementar filtrado
    pass

def main():
    # Programa principal
    pass

if __name__ == "__main__":
    main()
```

---

## 🔍 Casos de Uso Real

### **1. Procesamiento de Datos**
```python
def procesar_usuarios(usuarios, filtro_func, transformar_func):
    # Filtrar usuarios según criterio
    usuarios_filtrados = list(filter(filtro_func, usuarios))
    
    # Transformar datos
    usuarios_procesados = list(map(transformar_func, usuarios_filtrados))
    
    return usuarios_procesados

# Uso
usuarios = [{"nombre": "Juan", "edad": 25}, {"nombre": "Ana", "edad": 30}]
usuarios_jovenes = procesar_usuarios(
    usuarios,
    lambda u: u["edad"] < 30,
    lambda u: f"{u['nombre']} ({u['edad']} años)"
)
```

### **2. Validación de Configuración**
```python
def validar_configuracion(config, validadores):
    errores = []
    
    for campo, validador in validadores.items():
        if campo in config:
            es_valido, mensaje = validador(config[campo])
            if not es_valido:
                errores.append(f"{campo}: {mensaje}")
        else:
            errores.append(f"Campo '{campo}' requerido")
    
    return len(errores) == 0, errores

# Validadores como funciones
validadores = {
    "puerto": lambda x: (1024 <= x <= 65535, "Puerto debe estar entre 1024 y 65535"),
    "host": lambda x: (x in ["localhost", "127.0.0.1"], "Host inválido"),
    "debug": lambda x: (isinstance(x, bool), "Debug debe ser booleano")
}
```

---

## 📚 Recursos Adicionales

- [Python Functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
- [Python Lambda](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Las funciones organizan y reutilizan código
- ✅ Los parámetros pueden tener valores por defecto
- ✅ Return permite devolver valores de la función
- ✅ El scope determina la visibilidad de variables
- ✅ Las funciones lambda son funciones anónimas

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto
- 🔄 Practicar con diferentes tipos de funciones
- 🔄 Prepararse para la siguiente clase sobre scope

---

## 🚀 Siguiente Clase

En la **Clase 8: Scope y Namespaces**, aprenderás:
- Regla LEGB (Local, Enclosing, Global, Built-in)
- Ámbito de variables
- Modificar variables globales
- Closures básicos
- Namespaces en Python

---

**¡Excelente trabajo! Has dominado las funciones básicas en Python! 🎉**
