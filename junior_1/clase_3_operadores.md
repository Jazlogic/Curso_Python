# 📚 Clase 3: Operadores y Expresiones

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 2: Variables y Tipos de Datos](clase_2_variables_tipos.md)
- **➡️ Siguiente**: [Clase 4: Estructuras de Control](clase_4_estructuras_control.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender los diferentes tipos de operadores en Python
- Dominar operadores aritméticos y matemáticos
- Aplicar operadores de comparación y lógicos
- Entender operadores de asignación y bit a bit
- Comprender la precedencia de operadores

---

## 📖 Contenido Teórico

### 1. ¿Qué son los Operadores?

Los operadores son símbolos especiales que realizan operaciones específicas en uno o más operandos (valores). En Python, los operadores se clasifican en varias categorías según su función.

**Clasificación de operadores:**
- **Aritméticos**: Realizan operaciones matemáticas
- **De comparación**: Comparan valores
- **Lógicos**: Combinan condiciones booleanas
- **De asignación**: Asignan valores a variables
- **Bit a bit**: Operan a nivel de bits
- **De identidad**: Verifican identidad de objetos
- **De pertenencia**: Verifican pertenencia a secuencias

### 2. Operadores Aritméticos

#### **2.1 Operadores Básicos**
```python
# Suma (+)
resultado = 10 + 5        # 15

# Resta (-)
resultado = 10 - 5        # 5

# Multiplicación (*)
resultado = 10 * 5        # 50

# División (/)
resultado = 10 / 3        # 3.3333333333333335

# División entera (//)
resultado = 10 // 3       # 3

# Módulo (%)
resultado = 10 % 3        # 1

# Potencia (**)
resultado = 2 ** 3        # 8
```

#### **2.2 Ejemplos Prácticos**
```python
# Cálculo de área de un círculo
radio = 5
pi = 3.14159
area = pi * radio ** 2
print(f"Área del círculo: {area}")

# Cálculo de porcentaje
precio_original = 100
descuento = 20
precio_final = precio_original * (1 - descuento / 100)
print(f"Precio con descuento: {precio_final}")

# Conversión de temperatura
celsius = 25
fahrenheit = (celsius * 9/5) + 32
print(f"{celsius}°C = {fahrenheit}°F")
```

### 3. Operadores de Comparación

#### **3.1 Operadores de Comparación Básicos**
```python
# Igual a (==)
resultado = 5 == 5        # True
resultado = "hola" == "Hola"  # False

# Diferente de (!=)
resultado = 5 != 3        # True
resultado = "hola" != "hola"  # False

# Mayor que (>)
resultado = 10 > 5        # True
resultado = 5 > 10        # False

# Menor que (<)
resultado = 5 < 10        # True
resultado = 10 < 5        # False

# Mayor o igual que (>=)
resultado = 10 >= 10      # True
resultado = 10 >= 5       # True

# Menor o igual que (<=)
resultado = 5 <= 10       # True
resultado = 5 <= 5        # True
```

#### **3.2 Comparaciones Múltiples**
```python
# Comparaciones encadenadas
edad = 25
resultado = 18 <= edad <= 65    # True

# Comparaciones con strings
nombre1 = "Ana"
nombre2 = "Ana"
resultado = nombre1 == nombre2   # True

# Comparaciones con diferentes tipos
numero = 5
texto = "5"
resultado = numero == int(texto) # True
```

### 4. Operadores Lógicos

#### **4.1 Operadores Lógicos Básicos**
```python
# AND (and) - Ambas condiciones deben ser True
resultado = True and True        # True
resultado = True and False       # False
resultado = False and True       # False
resultado = False and False      # False

# OR (or) - Al menos una condición debe ser True
resultado = True or True         # True
resultado = True or False        # True
resultado = False or True        # True
resultado = False or False       # False

# NOT (not) - Invierte el valor booleano
resultado = not True             # False
resultado = not False            # True
resultado = not (5 > 3)         # False
```

#### **4.2 Ejemplos Prácticos de Operadores Lógicos**
```python
# Validación de edad
edad = 25
es_estudiante = True
puede_votar = edad >= 18 and es_estudiante
print(f"¿Puede votar? {puede_votar}")

# Validación de contraseña
contraseña = "abc123"
longitud_ok = len(contraseña) >= 8
tiene_numeros = any(c.isdigit() for c in contraseña)
contraseña_valida = longitud_ok and tiene_numeros
print(f"¿Contraseña válida? {contraseña_valida}")

# Validación de acceso
es_admin = False
es_moderador = True
puede_acceder = es_admin or es_moderador
print(f"¿Puede acceder? {puede_acceder}")
```

### 5. Operadores de Asignación

#### **5.1 Operadores de Asignación Básicos**
```python
# Asignación simple (=)
x = 10

# Asignación con suma (+=)
x += 5        # Equivale a: x = x + 5
print(x)      # 15

# Asignación con resta (-=)
x -= 3        # Equivale a: x = x - 3
print(x)      # 12

# Asignación con multiplicación (*=)
x *= 2        # Equivale a: x = x * 2
print(x)      # 24

# Asignación con división (/=)
x /= 4        # Equivale a: x = x / 4
print(x)      # 6.0

# Asignación con división entera (//=)
x //= 2       # Equivale a: x = x // 2
print(x)      # 3.0

# Asignación con módulo (%=)
x %= 2        # Equivale a: x = x % 2
print(x)      # 1.0

# Asignación con potencia (**=)
x **= 3       # Equivale a: x = x ** 3
print(x)      # 1.0
```

#### **5.2 Ejemplos Prácticos**
```python
# Contador incremental
contador = 0
contador += 1        # contador = 1
contador += 1        # contador = 2
contador += 1        # contador = 3
print(f"Contador: {contador}")

# Acumulador de suma
suma_total = 0
numeros = [1, 2, 3, 4, 5]

for numero in numeros:
    suma_total += numero

print(f"Suma total: {suma_total}")

# Multiplicador acumulativo
producto = 1
factores = [2, 3, 4]

for factor in factores:
    producto *= factor

print(f"Producto: {producto}")
```

### 6. Operadores de Identidad y Pertenencia

#### **6.1 Operadores de Identidad**
```python
# is - Verifica si dos objetos son el mismo
a = [1, 2, 3]
b = [1, 2, 3]
c = a

print(a is b)        # False (objetos diferentes)
print(a is c)        # True (mismo objeto)

# is not - Verifica si dos objetos NO son el mismo
print(a is not b)    # True
print(a is not c)    # False
```

#### **6.2 Operadores de Pertenencia**
```python
# in - Verifica si un elemento está en una secuencia
frutas = ["manzana", "banana", "naranja"]
resultado = "manzana" in frutas      # True
resultado = "pera" in frutas         # False

# not in - Verifica si un elemento NO está en una secuencia
resultado = "pera" not in frutas     # True
resultado = "manzana" not in frutas  # False

# Ejemplos prácticos
texto = "Python es genial"
resultado = "Python" in texto        # True
resultado = "Java" in texto          # False
```

### 7. Operadores Bit a Bit

#### **7.1 Operadores Bit a Bit Básicos**
```python
# AND bit a bit (&)
resultado = 5 & 3        # 101 & 011 = 001 = 1

# OR bit a bit (|)
resultado = 5 | 3        # 101 | 011 = 111 = 7

# XOR bit a bit (^)
resultado = 5 ^ 3        # 101 ^ 011 = 110 = 6

# NOT bit a bit (~)
resultado = ~5           # ~00000101 = 11111010 = -6

# Desplazamiento a la izquierda (<<)
resultado = 5 << 1       # 101 << 1 = 1010 = 10

# Desplazamiento a la derecha (>>)
resultado = 5 >> 1       # 101 >> 1 = 10 = 2
```

### 8. Precedencia de Operadores

#### **8.1 Orden de Precedencia (de mayor a menor)**
```python
# 1. Paréntesis ()
# 2. Potencia **
# 3. Multiplicación *, División /, División entera //, Módulo %
# 4. Suma +, Resta -
# 5. Desplazamiento <<, >>
# 6. AND bit a bit &
# 7. XOR bit a bit ^
# 8. OR bit a bit |
# 9. Comparaciones ==, !=, <, >, <=, >=
# 10. Operadores de identidad is, is not
# 11. Operadores de pertenencia in, not in
# 12. NOT lógico not
# 13. AND lógico and
# 14. OR lógico or
```

#### **8.2 Ejemplos de Precedencia**
```python
# Sin paréntesis (seguir precedencia)
resultado = 2 + 3 * 4        # 2 + 12 = 14

# Con paréntesis (forzar orden)
resultado = (2 + 3) * 4      # 5 * 4 = 20

# Expresión compleja
resultado = 5 + 3 * 2 ** 2   # 5 + 3 * 4 = 5 + 12 = 17

# Expresión con paréntesis
resultado = (5 + 3) * 2 ** 2 # 8 * 4 = 32
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Calculadora Básica**
Crea un programa que:
1. Pida dos números al usuario
2. Realice las 4 operaciones básicas (+, -, *, /)
3. Muestre los resultados con formato claro
4. Incluya división entera y módulo

```python
# Tu código aquí
def calculadora_basica():
    num1 = float(input("Ingresa el primer número: "))
    num2 = float(input("Ingresa el segundo número: "))
    
    print(f"\nResultados de las operaciones:")
    print(f"{num1} + {num2} = {num1 + num2}")
    print(f"{num1} - {num2} = {num1 - num2}")
    print(f"{num1} * {num2} = {num1 * num2}")
    print(f"{num1} / {num2} = {num1 / num2}")
    print(f"{num1} // {num2} = {num1 // num2}")
    print(f"{num1} % {num2} = {num1 % num2}")
    print(f"{num1} ** {num2} = {num1 ** num2}")

calculadora_basica()
```

### **Ejercicio 2: Validador de Contraseña**
Crea un programa que valide una contraseña según estos criterios:
1. Al menos 8 caracteres
2. Al menos una letra mayúscula
3. Al menos una letra minúscula
4. Al menos un número
5. Al menos un carácter especial

```python
# Tu código aquí
def validar_contraseña(contraseña):
    if len(contraseña) < 8:
        return False, "La contraseña debe tener al menos 8 caracteres"
    
    if not any(c.isupper() for c in contraseña):
        return False, "Debe contener al menos una mayúscula"
    
    if not any(c.islower() for c in contraseña):
        return False, "Debe contener al menos una minúscula"
    
    if not any(c.isdigit() for c in contraseña):
        return False, "Debe contener al menos un número"
    
    caracteres_especiales = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if not any(c in caracteres_especiales for c in contraseña):
        return False, "Debe contener al menos un carácter especial"
    
    return True, "Contraseña válida"

# Probar la función
contraseña = input("Ingresa una contraseña: ")
es_valida, mensaje = validar_contraseña(contraseña)
print(f"Resultado: {mensaje}")
```

### **Ejercicio 3: Calculadora de Descuentos**
Crea un programa que:
1. Pida el precio original de un producto
2. Pida el porcentaje de descuento
3. Calcule el precio final
4. Aplique descuentos adicionales si el precio es mayor a cierto valor
5. Muestre todos los cálculos

```python
# Tu código aquí
def calcular_descuentos():
    precio_original = float(input("Ingresa el precio original: "))
    descuento_porcentaje = float(input("Ingresa el porcentaje de descuento: "))
    
    # Descuento básico
    descuento_basico = precio_original * (descuento_porcentaje / 100)
    precio_con_descuento = precio_original - descuento_basico
    
    # Descuento adicional si el precio es alto
    descuento_adicional = 0
    if precio_original > 100:
        descuento_adicional = precio_con_descuento * 0.05
        precio_con_descuento -= descuento_adicional
    
    # Mostrar resultados
    print(f"\nResumen de descuentos:")
    print(f"Precio original: ${precio_original:.2f}")
    print(f"Descuento básico ({descuento_porcentaje}%): ${descuento_basico:.2f}")
    if descuento_adicional > 0:
        print(f"Descuento adicional (5%): ${descuento_adicional:.2f}")
    print(f"Precio final: ${precio_con_descuento:.2f}")

calcular_descuentos()
```

### **Ejercicio 4: Comparador de Números**
Crea un programa que:
1. Pida tres números al usuario
2. Compare los números entre sí
3. Identifique el mayor, el menor y el del medio
4. Verifique si forman una secuencia aritmética
5. Muestre todas las comparaciones

```python
# Tu código aquí
def comparar_numeros():
    num1 = float(input("Ingresa el primer número: "))
    num2 = float(input("Ingresa el segundo número: "))
    num3 = float(input("Ingresa el tercer número: "))
    
    # Encontrar mayor, menor y medio
    mayor = max(num1, num2, num3)
    menor = min(num1, num2, num3)
    medio = num1 + num2 + num3 - mayor - menor
    
    print(f"\nAnálisis de números:")
    print(f"Mayor: {mayor}")
    print(f"Medio: {medio}")
    print(f"Menor: {menor}")
    
    # Verificar secuencia aritmética
    diferencia1 = mayor - medio
    diferencia2 = medio - menor
    
    if diferencia1 == diferencia2:
        print(f"Los números forman una secuencia aritmética con diferencia {diferencia1}")
    else:
        print("Los números NO forman una secuencia aritmética")
    
    # Comparaciones adicionales
    print(f"\nComparaciones:")
    print(f"{mayor} > {medio} > {menor}: {mayor > medio > menor}")
    print(f"{mayor} >= {medio} >= {menor}: {mayor >= medio >= menor}")

comparar_numeros()
```

### **Ejercicio 5: Operadores Lógicos Avanzados**
Crea un programa que:
1. Pida la edad, ingresos y estado civil del usuario
2. Aplique diferentes reglas lógicas para determinar:
   - Si puede solicitar un préstamo
   - Si califica para descuentos especiales
   - Si puede acceder a ciertos servicios
3. Use operadores lógicos complejos
4. Muestre todas las evaluaciones

```python
# Tu código aquí
def evaluar_calificaciones():
    edad = int(input("Ingresa tu edad: "))
    ingresos = float(input("Ingresa tus ingresos mensuales: "))
    estado_civil = input("Ingresa tu estado civil (soltero/casado/divorciado): ").lower()
    
    # Reglas para préstamo
    puede_prestamo = (edad >= 18 and edad <= 65) and ingresos >= 2000
    
    # Reglas para descuentos
    descuento_joven = edad < 25 and ingresos < 3000
    descuento_familiar = estado_civil == "casado" and ingresos >= 4000
    
    # Reglas para servicios
    servicio_premium = ingresos >= 5000 or (edad >= 50 and ingresos >= 3000)
    servicio_basico = ingresos >= 1000 and edad >= 18
    
    # Mostrar resultados
    print(f"\nEvaluación de calificaciones:")
    print(f"¿Puede solicitar préstamo? {puede_prestamo}")
    print(f"¿Califica para descuento joven? {descuento_joven}")
    print(f"¿Califica para descuento familiar? {descuento_familiar}")
    print(f"¿Puede acceder a servicio premium? {servicio_premium}")
    print(f"¿Puede acceder a servicio básico? {servicio_basico}")
    
    # Evaluación general
    calificacion_general = puede_prestamo or descuento_joven or descuento_familiar
    print(f"¿Tiene alguna calificación especial? {calificacion_general}")

evaluar_calificaciones()
```

---

## 🎯 Proyecto de la Clase

### **Calculadora Avanzada con Validaciones**

Crea una calculadora que:
1. Acepte operaciones matemáticas complejas
2. Valide la entrada del usuario
3. Maneje errores de división por cero
4. Implemente operadores de comparación
5. Use operadores lógicos para validaciones

```python
# Estructura del proyecto
def validar_entrada(entrada):
    # Implementar validación
    pass

def calcular(operacion, num1, num2):
    # Implementar cálculos
    pass

def comparar_numeros(num1, num2):
    # Implementar comparaciones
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
def validar_formulario_usuario(datos):
    nombre = datos.get('nombre', '')
    email = datos.get('email', '')
    edad = datos.get('edad', 0)
    
    # Validaciones
    nombre_valido = len(nombre) >= 2 and nombre.isalpha()
    email_valido = '@' in email and '.' in email
    edad_valida = 18 <= edad <= 120
    
    return nombre_valido and email_valido and edad_valida
```

### **2. Cálculos Financieros**
```python
def calcular_interes_compuesto(principal, tasa, tiempo, compuestos_por_ano):
    tasa_decimal = tasa / 100
    monto = principal * (1 + tasa_decimal / compuestos_por_ano) ** (compuestos_por_ano * tiempo)
    interes = monto - principal
    
    return {
        'monto_final': monto,
        'interes_ganado': interes,
        'tasa_efectiva': ((monto / principal) ** (1 / tiempo) - 1) * 100
    }
```

### **3. Validación de Configuración**
```python
def validar_configuracion(config):
    puerto_valido = 1024 <= config.get('puerto', 0) <= 65535
    host_valido = config.get('host') in ['localhost', '127.0.0.1', '0.0.0.0']
    debug_valido = isinstance(config.get('debug'), bool)
    
    return puerto_valido and host_valido and debug_valido
```

---

## 📚 Recursos Adicionales

### **Documentación Oficial:**
- [Python Operators](https://docs.python.org/3/reference/expressions.html#operator-precedence)
- [Python Comparison Operators](https://docs.python.org/3/reference/expressions.html#comparisons)

### **Tutoriales:**
- [Real Python - Operators](https://realpython.com/python-operators-expressions/)
- [Python Operators Tutorial](https://www.learnpython.org/en/Basic_Operators)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los operadores realizan operaciones específicas en operandos
- ✅ Los operadores aritméticos incluyen +, -, *, /, //, %, **
- ✅ Los operadores de comparación retornan valores booleanos
- ✅ Los operadores lógicos combinan condiciones (and, or, not)
- ✅ Los operadores de asignación modifican variables (+=, -=, etc.)
- ✅ La precedencia determina el orden de evaluación

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios de esta clase
- 🔄 Implementar el proyecto de la clase
- 🔄 Practicar con operadores complejos
- 🔄 Prepararse para la siguiente clase sobre estructuras de control

---

## 🚀 Siguiente Clase

En la **Clase 4: Estructuras de Control**, aprenderás:
- Condicionales (if, elif, else)
- Bucles (for, while)
- Control de flujo (break, continue, pass)
- Anidamiento de estructuras
- Comprensión de estructuras

---

**¡Excelente trabajo! Has dominado los operadores y expresiones en Python! 🎉**

**Recuerda**: Los operadores son la base para crear lógica en tus programas. Practica combinándolos de diferentes maneras.
