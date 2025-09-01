# 📚 Clase 4: Estructuras de Control

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 3: Operadores y Expresiones](clase_3_operadores.md)
- **➡️ Siguiente**: [Clase 5: Colecciones Básicas](clase_5_colecciones.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender las estructuras condicionales (if, elif, else)
- Dominar los bucles (for, while) y su control
- Aplicar control de flujo (break, continue, pass)
- Entender el anidamiento de estructuras
- Implementar comprensión de estructuras

---

## 📖 Contenido Teórico

### 1. ¿Qué son las Estructuras de Control?

Las estructuras de control son bloques de código que permiten controlar el flujo de ejecución de un programa. Determinan qué código se ejecuta, cuándo y cuántas veces, basándose en condiciones y criterios específicos.

**Tipos de estructuras de control:**
- **Condicionales**: Ejecutan código según condiciones
- **Bucles**: Repiten código múltiples veces
- **Control de flujo**: Modifican el comportamiento de bucles y condicionales

### 2. Estructuras Condicionales

#### **2.1 Declaración if Básica**
```python
# Sintaxis básica
if condicion:
    # Código a ejecutar si la condición es True
    print("La condición es verdadera")

# Ejemplo práctico
edad = 18
if edad >= 18:
    print("Eres mayor de edad")
    print("Puedes votar")
```

#### **2.2 Declaración if-else**
```python
# Sintaxis if-else
if condicion:
    # Código si la condición es True
    print("Condición verdadera")
else:
    # Código si la condición es False
    print("Condición falsa")

# Ejemplo práctico
edad = 16
if edad >= 18:
    print("Eres mayor de edad")
else:
    print("Eres menor de edad")
    años_faltantes = 18 - edad
    print(f"Te faltan {años_faltantes} años para ser mayor de edad")
```

#### **2.3 Declaración if-elif-else**
```python
# Sintaxis if-elif-else
if condicion1:
    # Código si condicion1 es True
    print("Primera condición verdadera")
elif condicion2:
    # Código si condicion2 es True
    print("Segunda condición verdadera")
elif condicion3:
    # Código si condicion3 es True
    print("Tercera condición verdadera")
else:
    # Código si ninguna condición es True
    print("Ninguna condición es verdadera")

# Ejemplo práctico - Sistema de calificaciones
nota = 85
if nota >= 90:
    print("Calificación: A (Excelente)")
elif nota >= 80:
    print("Calificación: B (Bueno)")
elif nota >= 70:
    print("Calificación: C (Satisfactorio)")
elif nota >= 60:
    print("Calificación: D (Deficiente)")
else:
    print("Calificación: F (Reprobado)")
```

#### **2.4 Condiciones Anidadas**
```python
# Condicionales dentro de condicionales
edad = 25
ingresos = 50000
es_estudiante = False

if edad >= 18:
    if ingresos >= 30000:
        if es_estudiante:
            print("Calificas para préstamo estudiantil")
        else:
            print("Calificas para préstamo personal")
    else:
        print("No calificas por ingresos insuficientes")
else:
    print("No calificas por ser menor de edad")
```

### 3. Bucles (Loops)

#### **3.1 Bucle for**
```python
# Sintaxis básica del for
for elemento in secuencia:
    # Código a ejecutar para cada elemento
    print(elemento)

# Ejemplos prácticos
# Iterar sobre una lista
frutas = ["manzana", "banana", "naranja"]
for fruta in frutas:
    print(f"Me gusta la {fruta}")

# Iterar sobre un rango de números
for i in range(5):
    print(f"Número: {i}")

# Iterar sobre un rango específico
for i in range(1, 11):  # Del 1 al 10
    print(f"Número: {i}")

# Iterar con paso específico
for i in range(0, 20, 2):  # Números pares del 0 al 18
    print(f"Número par: {i}")
```

#### **3.2 Bucle while**
```python
# Sintaxis básica del while
while condicion:
    # Código a ejecutar mientras la condición sea True
    print("Ejecutando bucle...")
    # Importante: modificar la condición para evitar bucles infinitos

# Ejemplo práctico - Contador
contador = 0
while contador < 5:
    print(f"Contador: {contador}")
    contador += 1

# Ejemplo - Validación de entrada
while True:
    edad = input("Ingresa tu edad (debe ser mayor a 0): ")
    if edad.isdigit() and int(edad) > 0:
        break
    print("Edad inválida. Intenta de nuevo.")

print(f"Edad válida: {edad}")
```

#### **3.3 Bucles Anidados**
```python
# Bucles dentro de bucles
for i in range(1, 4):
    for j in range(1, 4):
        print(f"i={i}, j={j}")

# Ejemplo - Tabla de multiplicar
for i in range(1, 6):
    print(f"\nTabla del {i}:")
    for j in range(1, 11):
        resultado = i * j
        print(f"{i} x {j} = {resultado}")
```

### 4. Control de Flujo

#### **4.1 Break - Salir del Bucle**
```python
# Break sale completamente del bucle
for i in range(10):
    if i == 5:
        break  # Sale del bucle cuando i == 5
    print(i)

print("Bucle terminado")

# Ejemplo práctico - Buscar elemento
numeros = [1, 3, 5, 7, 9, 11, 13]
buscar = 7
encontrado = False

for numero in numeros:
    if numero == buscar:
        encontrado = True
        break

if encontrado:
    print(f"El número {buscar} fue encontrado")
else:
    print(f"El número {buscar} no fue encontrado")
```

#### **4.2 Continue - Continuar Iteración**
```python
# Continue salta a la siguiente iteración
for i in range(10):
    if i % 2 == 0:  # Si es par
        continue     # Salta a la siguiente iteración
    print(f"Número impar: {i}")

# Ejemplo práctico - Filtrar números
numeros = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
suma_impares = 0

for numero in numeros:
    if numero % 2 == 0:  # Si es par
        continue          # Salta números pares
    suma_impares += numero

print(f"Suma de números impares: {suma_impares}")
```

#### **4.3 Pass - No Hacer Nada**
```python
# Pass es un placeholder que no hace nada
for i in range(5):
    if i < 3:
        pass  # No hacer nada por ahora
    else:
        print(f"Procesando: {i}")

# Útil para funciones o clases que implementarás después
def funcion_futura():
    pass  # Implementar después

class ClaseFutura:
    pass  # Implementar después
```

### 5. Comprensión de Estructuras

#### **5.1 List Comprehensions**
```python
# Sintaxis básica
# [expresion for elemento in secuencia]

# Crear lista de cuadrados
cuadrados = [x**2 for x in range(10)]
print(cuadrados)  # [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]

# Con condición
pares = [x for x in range(20) if x % 2 == 0]
print(pares)  # [0, 2, 4, 6, 8, 10, 12, 14, 16, 18]

# Con expresión compleja
formateado = [f"El número {x} es {'par' if x % 2 == 0 else 'impar'}" for x in range(5)]
print(formateado)
```

#### **5.2 Dict Comprehensions**
```python
# Sintaxis básica
# {clave: valor for elemento in secuencia}

# Crear diccionario de cuadrados
cuadrados_dict = {x: x**2 for x in range(5)}
print(cuadrados_dict)  # {0: 0, 1: 1, 2: 4, 3: 9, 4: 16}

# Con condición
vocales = {letra: ord(letra) for letra in "aeiou"}
print(vocales)  # {'a': 97, 'e': 101, 'i': 105, 'o': 111, 'u': 117}
```

#### **5.3 Set Comprehensions**
```python
# Sintaxis básica
# {expresion for elemento in secuencia}

# Crear set de caracteres únicos
caracteres_unicos = {letra for letra in "hello world"}
print(caracteres_unicos)  # {'h', 'e', 'l', 'o', ' ', 'w', 'r', 'd'}

# Con condición
numeros_unicos = {x for x in range(20) if x % 3 == 0}
print(numeros_unicos)  # {0, 3, 6, 9, 12, 15, 18}
```

### 6. Estructuras de Control Avanzadas

#### **6.1 Operador Ternario**
```python
# Sintaxis: valor_si_verdadero if condicion else valor_si_falso

# Ejemplo básico
edad = 20
estado = "mayor de edad" if edad >= 18 else "menor de edad"
print(estado)

# Ejemplo con múltiples condiciones
nota = 85
calificacion = "A" if nota >= 90 else "B" if nota >= 80 else "C" if nota >= 70 else "F"
print(f"Calificación: {calificacion}")

# Ejemplo práctico
precio = 150
descuento = precio * 0.1 if precio > 100 else 0
precio_final = precio - descuento
print(f"Precio final: ${precio_final}")
```

#### **6.2 Match Statement (Python 3.10+)**
```python
# Sintaxis moderna para múltiples condiciones
def procesar_comando(comando):
    match comando:
        case "start":
            return "Iniciando sistema..."
        case "stop":
            return "Deteniendo sistema..."
        case "restart":
            return "Reiniciando sistema..."
        case _:
            return "Comando desconocido"

# Ejemplo con patrones
def analizar_punto(x, y):
    match (x, y):
        case (0, 0):
            return "Origen"
        case (0, _):
            return "Eje Y"
        case (_, 0):
            return "Eje X"
        case (_, _):
            return "Otro punto"
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Calculadora de Calificaciones**
Crea un programa que:
1. Pida 5 calificaciones al usuario
2. Calcule el promedio
3. Asigne una letra según el promedio
4. Muestre un mensaje motivacional según la calificación

```python
# Tu código aquí
def calculadora_calificaciones():
    calificaciones = []
    
    # Obtener calificaciones
    for i in range(5):
        while True:
            try:
                cal = float(input(f"Ingresa la calificación {i+1}: "))
                if 0 <= cal <= 100:
                    calificaciones.append(cal)
                    break
                else:
                    print("La calificación debe estar entre 0 y 100")
            except ValueError:
                print("Ingresa un número válido")
    
    # Calcular promedio
    promedio = sum(calificaciones) / len(calificaciones)
    
    # Asignar letra
    if promedio >= 90:
        letra = "A"
        mensaje = "¡Excelente trabajo! Sigue así."
    elif promedio >= 80:
        letra = "B"
        mensaje = "Muy buen trabajo. Puedes mejorar un poco más."
    elif promedio >= 70:
        letra = "C"
        mensaje = "Trabajo satisfactorio. Necesitas esforzarte más."
    elif promedio >= 60:
        letra = "D"
        mensaje = "Trabajo deficiente. Necesitas estudiar más."
    else:
        letra = "F"
        mensaje = "Reprobado. Necesitas ayuda adicional."
    
    # Mostrar resultados
    print(f"\nCalificaciones: {calificaciones}")
    print(f"Promedio: {promedio:.2f}")
    print(f"Letra: {letra}")
    print(f"Mensaje: {mensaje}")

calculadora_calificaciones()
```

### **Ejercicio 2: Generador de Patrones**
Crea un programa que genere patrones usando bucles anidados:
1. Triángulo de asteriscos
2. Cuadrado hueco
3. Pirámide de números
4. Tabla de multiplicar formateada

```python
# Tu código aquí
def generar_patrones():
    print("1. Triángulo de asteriscos:")
    for i in range(5):
        print("*" * (i + 1))
    
    print("\n2. Cuadrado hueco:")
    tamaño = 5
    for i in range(tamaño):
        if i == 0 or i == tamaño - 1:
            print("*" * tamaño)
        else:
            print("*" + " " * (tamaño - 2) + "*")
    
    print("\n3. Pirámide de números:")
    for i in range(1, 6):
        espacios = " " * (5 - i)
        numeros = " ".join(str(j) for j in range(1, i + 1))
        print(espacios + numeros)
    
    print("\n4. Tabla de multiplicar formateada:")
    for i in range(1, 6):
        for j in range(1, 11):
            resultado = i * j
            print(f"{i:2d} x {j:2d} = {resultado:3d}", end="  ")
        print()  # Nueva línea

generar_patrones()
```

### **Ejercicio 3: Validador de Contraseñas Avanzado**
Crea un programa que:
1. Pida una contraseña al usuario
2. Valide múltiples criterios de seguridad
3. Asigne un puntaje de seguridad
4. Sugiera mejoras específicas

```python
# Tu código aquí
def validar_contraseña_avanzado():
    contraseña = input("Ingresa una contraseña: ")
    puntaje = 0
    sugerencias = []
    
    # Criterios de validación
    if len(contraseña) >= 8:
        puntaje += 20
    else:
        sugerencias.append("Aumentar longitud a al menos 8 caracteres")
    
    if any(c.isupper() for c in contraseña):
        puntaje += 20
    else:
        sugerencias.append("Agregar al menos una mayúscula")
    
    if any(c.islower() for c in contraseña):
        puntaje += 20
    else:
        sugerencias.append("Agregar al menos una minúscula")
    
    if any(c.isdigit() for c in contraseña):
        puntaje += 20
    else:
        sugerencias.append("Agregar al menos un número")
    
    caracteres_especiales = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if any(c in caracteres_especiales for c in contraseña):
        puntaje += 20
    else:
        sugerencias.append("Agregar al menos un carácter especial")
    
    # Evaluar puntaje
    if puntaje == 100:
        nivel = "Excelente"
        mensaje = "¡Contraseña muy segura!"
    elif puntaje >= 80:
        nivel = "Buena"
        mensaje = "Contraseña segura, pero puede mejorar"
    elif puntaje >= 60:
        nivel = "Regular"
        mensaje = "Contraseña aceptable, necesita mejoras"
    else:
        nivel = "Débil"
        mensaje = "Contraseña insegura, requiere cambios"
    
    # Mostrar resultados
    print(f"\nPuntaje de seguridad: {puntaje}/100")
    print(f"Nivel: {nivel}")
    print(f"Evaluación: {mensaje}")
    
    if sugerencias:
        print("\nSugerencias de mejora:")
        for i, sugerencia in enumerate(sugerencias, 1):
            print(f"{i}. {sugerencia}")

validar_contraseña_avanzado()
```

### **Ejercicio 4: Juego de Adivinanza**
Crea un juego que:
1. Genere un número aleatorio entre 1 y 100
2. Permita al usuario adivinar el número
3. Dé pistas sobre si el número es mayor o menor
4. Cuente los intentos
5. Permita jugar múltiples veces

```python
# Tu código aquí
import random

def juego_adivinanza():
    while True:
        print("\n=== JUEGO DE ADIVINANZA ===")
        numero_secreto = random.randint(1, 100)
        intentos = 0
        max_intentos = 10
        
        print(f"Tienes {max_intentos} intentos para adivinar el número del 1 al 100")
        
        while intentos < max_intentos:
            try:
                intentos += 1
                intento = int(input(f"Intento {intentos}: "))
                
                if intento < 1 or intento > 100:
                    print("El número debe estar entre 1 y 100")
                    continue
                
                if intento == numero_secreto:
                    print(f"¡Felicidades! Adivinaste en {intentos} intentos")
                    break
                elif intento < numero_secreto:
                    print("El número es mayor")
                else:
                    print("El número es menor")
                
                if intentos < max_intentos:
                    print(f"Te quedan {max_intentos - intentos} intentos")
                
            except ValueError:
                print("Ingresa un número válido")
                intentos -= 1
        
        if intentos >= max_intentos:
            print(f"¡Se acabaron los intentos! El número era {numero_secreto}")
        
        # Preguntar si quiere jugar de nuevo
        jugar_nuevamente = input("\n¿Quieres jugar de nuevo? (s/n): ").lower()
        if jugar_nuevamente != 's':
            print("¡Gracias por jugar!")
            break

juego_adivinanza()
```

### **Ejercicio 5: Analizador de Texto**
Crea un programa que:
1. Pida un texto al usuario
2. Analice estadísticas del texto
3. Identifique patrones específicos
4. Genere un reporte completo

```python
# Tu código aquí
def analizador_texto():
    texto = input("Ingresa un texto para analizar: ")
    
    if not texto.strip():
        print("No se ingresó texto válido")
        return
    
    # Estadísticas básicas
    caracteres = len(texto)
    palabras = len(texto.split())
    lineas = len(texto.splitlines()) if texto.splitlines() else 1
    
    # Contar vocales y consonantes
    vocales = sum(1 for c in texto.lower() if c in 'aeiouáéíóúü')
    consonantes = sum(1 for c in texto.lower() if c.isalpha() and c not in 'aeiouáéíóúü')
    
    # Palabras más largas y cortas
    lista_palabras = [palabra.strip('.,!?;:') for palabra in texto.split() if palabra.strip('.,!?;:')]
    if lista_palabras:
        palabra_mas_larga = max(lista_palabras, key=len)
        palabra_mas_corta = min(lista_palabras, key=len)
    else:
        palabra_mas_larga = palabra_mas_corta = "N/A"
    
    # Frecuencia de caracteres
    frecuencia = {}
    for caracter in texto.lower():
        if caracter.isalpha():
            frecuencia[caracter] = frecuencia.get(caracter, 0) + 1
    
    # Mostrar reporte
    print("\n=== REPORTE DE ANÁLISIS DE TEXTO ===")
    print(f"Caracteres totales: {caracteres}")
    print(f"Palabras: {palabras}")
    print(f"Líneas: {lineas}")
    print(f"Vocales: {vocales}")
    print(f"Consonantes: {consonantes}")
    print(f"Palabra más larga: '{palabra_mas_larga}' ({len(palabra_mas_larga)} caracteres)")
    print(f"Palabra más corta: '{palabra_mas_corta}' ({len(palabra_mas_corta)} caracteres)")
    
    # Mostrar caracteres más frecuentes
    if frecuencia:
        print("\nCaracteres más frecuentes:")
        for caracter, count in sorted(frecuencia.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"'{caracter}': {count} veces")
    
    # Análisis de calidad
    if palabras > 0:
        promedio_palabras = caracteres / palabras
        print(f"\nPromedio de caracteres por palabra: {promedio_palabras:.2f}")
        
        if promedio_palabras > 8:
            print("El texto tiene palabras largas (posiblemente técnico)")
        elif promedio_palabras > 5:
            print("El texto tiene palabras de longitud media")
        else:
            print("El texto tiene palabras cortas (posiblemente conversacional)")

analizador_texto()
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Biblioteca Simple**

Crea un sistema que:
1. Permita agregar, buscar y mostrar libros
2. Valide la entrada del usuario
3. Use estructuras de control para la lógica
4. Implemente un menú interactivo
5. Maneje diferentes tipos de datos

```python
# Estructura del proyecto
class Libro:
    def __init__(self, titulo, autor, año, genero):
        self.titulo = titulo
        self.autor = autor
        self.año = año
        self.genero = genero

def agregar_libro(biblioteca):
    # Implementar lógica de agregar
    pass

def buscar_libro(biblioteca, criterio):
    # Implementar lógica de búsqueda
    pass

def mostrar_biblioteca(biblioteca):
    # Implementar lógica de visualización
    pass

def menu_principal():
    # Implementar menú interactivo
    pass

def main():
    # Programa principal
    pass

if __name__ == "__main__":
    main()
```

---

## 🔍 Casos de Uso Real

### **1. Validación de Formularios Web**
```python
def validar_formulario_registro(datos):
    errores = []
    
    # Validar nombre
    if not datos.get('nombre') or len(datos['nombre']) < 2:
        errores.append("El nombre debe tener al menos 2 caracteres")
    
    # Validar email
    email = datos.get('email', '')
    if '@' not in email or '.' not in email:
        errores.append("Email inválido")
    
    # Validar edad
    try:
        edad = int(datos.get('edad', 0))
        if edad < 13 or edad > 120:
            errores.append("La edad debe estar entre 13 y 120 años")
    except ValueError:
        errores.append("La edad debe ser un número válido")
    
    return len(errores) == 0, errores
```

### **2. Procesamiento de Datos**
```python
def procesar_ventas(ventas):
    total_ventas = 0
    productos_vendidos = {}
    
    for venta in ventas:
        if venta['cantidad'] > 0 and venta['precio'] > 0:
            total_ventas += venta['cantidad'] * venta['precio']
            
            producto = venta['producto']
            if producto in productos_vendidos:
                productos_vendidos[producto] += venta['cantidad']
            else:
                productos_vendidos[producto] = venta['cantidad']
    
    return {
        'total': total_ventas,
        'productos': productos_vendidos,
        'promedio': total_ventas / len(ventas) if ventas else 0
    }
```

### **3. Sistema de Autenticación**
```python
def autenticar_usuario(credenciales, base_datos):
    intentos = 0
    max_intentos = 3
    
    while intentos < max_intentos:
        usuario = input("Usuario: ")
        contraseña = input("Contraseña: ")
        
        if usuario in base_datos and base_datos[usuario] == contraseña:
            print("¡Autenticación exitosa!")
            return True
        
        intentos += 1
        print(f"Credenciales incorrectas. Intentos restantes: {max_intentos - intentos}")
    
    print("Demasiados intentos fallidos. Cuenta bloqueada.")
    return False
```

---

## 📚 Recursos Adicionales

### **Documentación Oficial:**
- [Python Control Flow](https://docs.python.org/3/tutorial/controlflow.html)
- [Python Loops](https://docs.python.org/3/tutorial/controlflow.html#for-statements)

### **Tutoriales:**
- [Real Python - Control Flow](https://realpython.com/python-conditional-statements/)
- [Python Loops Tutorial](https://www.learnpython.org/en/Loops)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Las estructuras condicionales controlan el flujo basado en condiciones
- ✅ Los bucles permiten repetir código múltiples veces
- ✅ Break, continue y pass modifican el comportamiento de los bucles
- ✅ El anidamiento permite crear lógica compleja
- ✅ Las comprensiones simplifican la creación de colecciones
- ✅ El control de flujo es fundamental para programas interactivos

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios de esta clase
- 🔄 Implementar el proyecto de la clase
- 🔄 Practicar con estructuras anidadas
- 🔄 Prepararse para la siguiente clase sobre colecciones

---

## 🚀 Siguiente Clase

En la **Clase 5: Colecciones Básicas**, aprenderás:
- Listas: creación, acceso, modificación
- Tuplas: inmutabilidad y usos
- Diccionarios: pares clave-valor
- Sets: conjuntos únicos
- Operaciones básicas con colecciones

---

**¡Excelente trabajo! Has dominado las estructuras de control en Python! 🎉**

**Recuerda**: Las estructuras de control son la base de la lógica de programación. Practica creando diferentes flujos y algoritmos.
