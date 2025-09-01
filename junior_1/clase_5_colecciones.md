# 📚 Clase 5: Colecciones Básicas

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 4: Estructuras de Control](clase_4_estructuras_control.md)
- **➡️ Siguiente**: [Clase 6: Strings y Texto](clase_6_strings.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender las diferentes colecciones de datos en Python
- Dominar listas: creación, acceso, modificación
- Entender tuplas: inmutabilidad y usos
- Aplicar diccionarios: pares clave-valor
- Trabajar con sets: conjuntos únicos

---

## 📖 Contenido Teórico

### 1. ¿Qué son las Colecciones?

Las colecciones son estructuras de datos que permiten almacenar múltiples valores de manera organizada. Python tiene cuatro tipos principales de colecciones:

- **Listas**: Secuencias mutables ordenadas
- **Tuplas**: Secuencias inmutables ordenadas
- **Diccionarios**: Colecciones de pares clave-valor
- **Sets**: Colecciones de elementos únicos no ordenados

### 2. Listas

#### **2.1 Creación y Acceso**
```python
# Crear listas
numeros = [1, 2, 3, 4, 5]
frutas = ["manzana", "banana", "naranja"]
mixta = [1, "hola", 3.14, True]

# Acceder a elementos
primer_elemento = numeros[0]      # 1
ultimo_elemento = numeros[-1]     # 5
subconjunto = numeros[1:4]        # [2, 3, 4]

# Modificar elementos
numeros[0] = 10                   # [10, 2, 3, 4, 5]
numeros.append(6)                 # Agregar al final
numeros.insert(1, 15)            # Insertar en posición específica
```

#### **2.2 Métodos de Lista**
```python
# Métodos de modificación
lista = [1, 2, 3]
lista.append(4)                   # [1, 2, 3, 4]
lista.extend([5, 6])             # [1, 2, 3, 4, 5, 6]
lista.remove(3)                   # [1, 2, 4, 5, 6]
elemento = lista.pop()            # 6, lista = [1, 2, 4, 5]

# Métodos de información
longitud = len(lista)             # 4
indice = lista.index(2)          # 1
conteo = lista.count(1)          # 1
```

### 3. Tuplas

#### **3.1 Características y Uso**
```python
# Crear tuplas
coordenadas = (10, 20)
colores = ("rojo", "verde", "azul")
punto = (3.14, 2.71)

# Inmutabilidad
# coordenadas[0] = 15  # Error: las tuplas son inmutables

# Desempaquetado
x, y = coordenadas
r, g, b = colores

# Tuplas de un elemento
singleton = (42,)  # Nota la coma
```

#### **3.2 Casos de Uso**
```python
# Coordenadas de puntos
puntos = [(0, 0), (1, 1), (2, 4), (3, 9)]

# Información de personas
personas = [
    ("Juan", 25, "Madrid"),
    ("María", 30, "Barcelona"),
    ("Carlos", 35, "Valencia")
]

# Iterar sobre tuplas
for nombre, edad, ciudad in personas:
    print(f"{nombre} tiene {edad} años y vive en {ciudad}")
```

### 4. Diccionarios

#### **4.1 Creación y Acceso**
```python
# Crear diccionarios
persona = {
    "nombre": "Juan",
    "edad": 25,
    "ciudad": "Madrid",
    "profesion": "Desarrollador"
}

# Acceder a valores
nombre = persona["nombre"]
edad = persona.get("edad", 0)  # Con valor por defecto

# Modificar y agregar
persona["edad"] = 26
persona["email"] = "juan@email.com"
```

#### **4.2 Métodos de Diccionario**
```python
# Métodos útiles
claves = persona.keys()           # dict_keys(['nombre', 'edad', 'ciudad', 'profesion'])
valores = persona.values()        # dict_values(['Juan', 26, 'Madrid', 'Desarrollador'])
items = persona.items()           # dict_items([('nombre', 'Juan'), ...])

# Verificar existencia
if "nombre" in persona:
    print("La clave existe")

# Obtener con valor por defecto
telefono = persona.get("telefono", "No especificado")
```

### 5. Sets

#### **5.1 Características y Operaciones**
```python
# Crear sets
numeros = {1, 2, 3, 4, 5}
vocales = {"a", "e", "i", "o", "u"}

# Operaciones de conjunto
numeros.add(6)                    # Agregar elemento
numeros.remove(1)                 # Remover elemento (error si no existe)
numeros.discard(10)               # Remover elemento (sin error)

# Operaciones matemáticas
set1 = {1, 2, 3, 4}
set2 = {3, 4, 5, 6}
union = set1 | set2               # {1, 2, 3, 4, 5, 6}
interseccion = set1 & set2        # {3, 4}
diferencia = set1 - set2          # {1, 2}
```

#### **5.2 Casos de Uso**
```python
# Eliminar duplicados
numeros_con_duplicados = [1, 2, 2, 3, 3, 4, 5, 5]
numeros_unicos = list(set(numeros_con_duplicados))

# Verificar pertenencia
usuarios_activos = {"usuario1", "usuario2", "usuario3"}
if "usuario1" in usuarios_activos:
    print("Usuario activo")

# Operaciones de conjunto
permisos_usuario = {"read", "write"}
permisos_requeridos = {"read", "write", "execute"}
tiene_permisos = permisos_requeridos.issubset(permisos_usuario)
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Gestor de Lista de Compras**
Crea un programa que permita:
1. Agregar productos a una lista
2. Marcar productos como comprados
3. Mostrar productos pendientes y comprados
4. Calcular el total de productos

```python
def gestor_compras():
    lista_compras = []
    productos_comprados = []
    
    while True:
        print("\n=== GESTOR DE LISTA DE COMPRAS ===")
        print("1. Agregar producto")
        print("2. Marcar como comprado")
        print("3. Ver productos pendientes")
        print("4. Ver productos comprados")
        print("5. Salir")
        
        opcion = input("Selecciona una opción: ")
        
        if opcion == "1":
            producto = input("Ingresa el producto: ")
            lista_compras.append(producto)
            print(f"Producto '{producto}' agregado")
        
        elif opcion == "2":
            if lista_compras:
                print("Productos pendientes:")
                for i, producto in enumerate(lista_compras, 1):
                    print(f"{i}. {producto}")
                
                try:
                    indice = int(input("Selecciona el número del producto: ")) - 1
                    if 0 <= indice < len(lista_compras):
                        producto_comprado = lista_compras.pop(indice)
                        productos_comprados.append(producto_comprado)
                        print(f"Producto '{producto_comprado}' marcado como comprado")
                    else:
                        print("Índice inválido")
                except ValueError:
                    print("Ingresa un número válido")
            else:
                print("No hay productos pendientes")
        
        elif opcion == "3":
            if lista_compras:
                print("Productos pendientes:")
                for producto in lista_compras:
                    print(f"- {producto}")
            else:
                print("No hay productos pendientes")
        
        elif opcion == "4":
            if productos_comprados:
                print("Productos comprados:")
                for producto in productos_comprados:
                    print(f"- {producto}")
            else:
                print("No hay productos comprados")
        
        elif opcion == "5":
            print("¡Hasta luego!")
            break
        
        else:
            print("Opción inválida")

gestor_compras()
```

### **Ejercicio 2: Agenda de Contactos**
Crea una agenda que permita:
1. Agregar contactos con nombre, teléfono y email
2. Buscar contactos por nombre
3. Mostrar todos los contactos
4. Eliminar contactos

```python
def agenda_contactos():
    contactos = {}
    
    while True:
        print("\n=== AGENDA DE CONTACTOS ===")
        print("1. Agregar contacto")
        print("2. Buscar contacto")
        print("3. Mostrar todos los contactos")
        print("4. Eliminar contacto")
        print("5. Salir")
        
        opcion = input("Selecciona una opción: ")
        
        if opcion == "1":
            nombre = input("Nombre: ")
            telefono = input("Teléfono: ")
            email = input("Email: ")
            
            contactos[nombre] = {
                "telefono": telefono,
                "email": email
            }
            print(f"Contacto '{nombre}' agregado exitosamente")
        
        elif opcion == "2":
            nombre = input("Nombre a buscar: ")
            if nombre in contactos:
                contacto = contactos[nombre]
                print(f"Nombre: {nombre}")
                print(f"Teléfono: {contacto['telefono']}")
                print(f"Email: {contacto['email']}")
            else:
                print("Contacto no encontrado")
        
        elif opcion == "3":
            if contactos:
                print("Todos los contactos:")
                for nombre, info in contactos.items():
                    print(f"\nNombre: {nombre}")
                    print(f"Teléfono: {info['telefono']}")
                    print(f"Email: {info['email']}")
            else:
                print("No hay contactos en la agenda")
        
        elif opcion == "4":
            nombre = input("Nombre del contacto a eliminar: ")
            if nombre in contactos:
                del contactos[nombre]
                print(f"Contacto '{nombre}' eliminado")
            else:
                print("Contacto no encontrado")
        
        elif opcion == "5":
            print("¡Hasta luego!")
            break
        
        else:
            print("Opción inválida")

agenda_contactos()
```

### **Ejercicio 3: Analizador de Texto con Colecciones**
Crea un programa que:
1. Analice un texto ingresado por el usuario
2. Cuente palabras, caracteres únicos y frecuencia
3. Use diferentes tipos de colecciones
4. Genere estadísticas detalladas

```python
def analizador_texto_avanzado():
    texto = input("Ingresa un texto para analizar: ")
    
    if not texto.strip():
        print("No se ingresó texto válido")
        return
    
    # Lista de palabras
    palabras = texto.split()
    
    # Set de caracteres únicos
    caracteres_unicos = set(texto.lower())
    
    # Diccionario de frecuencia de palabras
    frecuencia_palabras = {}
    for palabra in palabras:
        palabra_limpia = palabra.strip('.,!?;:').lower()
        if palabra_limpia:
            frecuencia_palabras[palabra_limpia] = frecuencia_palabras.get(palabra_limpia, 0) + 1
    
    # Tupla de estadísticas
    estadisticas = (
        len(texto),                    # Total caracteres
        len(palabras),                 # Total palabras
        len(caracteres_unicos),        # Caracteres únicos
        len(frecuencia_palabras)       # Palabras únicas
    )
    
    # Mostrar resultados
    print("\n=== ANÁLISIS DE TEXTO AVANZADO ===")
    print(f"Total de caracteres: {estadisticas[0]}")
    print(f"Total de palabras: {estadisticas[1]}")
    print(f"Caracteres únicos: {estadisticas[2]}")
    print(f"Palabras únicas: {estadisticas[3]}")
    
    print(f"\nCaracteres únicos: {sorted(caracteres_unicos)}")
    
    print("\nFrecuencia de palabras (top 5):")
    palabras_ordenadas = sorted(frecuencia_palabras.items(), key=lambda x: x[1], reverse=True)
    for palabra, frecuencia in palabras_ordenadas[:5]:
        print(f"'{palabra}': {frecuencia} veces")
    
    # Análisis adicional
    palabras_largas = [palabra for palabra in palabras if len(palabra) > 8]
    if palabras_largas:
        print(f"\nPalabras largas (>8 caracteres): {palabras_largas}")

analizador_texto_avanzado()
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Inventario Simple**

Crea un sistema que:
1. Use listas para productos
2. Use diccionarios para detalles de productos
3. Use sets para categorías únicas
4. Use tuplas para información inmutable
5. Implemente operaciones CRUD básicas

```python
# Estructura del proyecto
def crear_producto():
    # Implementar creación
    pass

def buscar_producto(inventario, codigo):
    # Implementar búsqueda
    pass

def actualizar_stock(inventario, codigo, cantidad):
    # Implementar actualización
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
def procesar_ventas_diarias(ventas):
    # Lista de ventas
    total_diario = sum(venta['monto'] for venta in ventas)
    
    # Diccionario de productos vendidos
    productos_vendidos = {}
    for venta in ventas:
        producto = venta['producto']
        if producto in productos_vendidos:
            productos_vendidos[producto] += venta['cantidad']
        else:
            productos_vendidos[producto] = venta['cantidad']
    
    # Set de categorías únicas
    categorias = {venta['categoria'] for venta in ventas}
    
    return {
        'total': total_diario,
        'productos': productos_vendidos,
        'categorias': list(categorias)
    }
```

### **2. Configuración de Aplicación**
```python
# Configuración usando diferentes colecciones
config = {
    'servidor': {
        'host': 'localhost',
        'puerto': 8080,
        'timeout': 30
    },
    'base_datos': {
        'host': 'db.localhost',
        'puerto': 5432,
        'nombre': 'mi_app'
    },
    'caracteristicas': ['logging', 'caching', 'monitoring'],
    'usuarios_admin': {'admin', 'superuser', 'root'}
}
```

---

## 📚 Recursos Adicionales

- [Python Data Structures](https://docs.python.org/3/tutorial/datastructures.html)
- [Python Collections](https://docs.python.org/3/library/collections.html)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Las listas son secuencias mutables y ordenadas
- ✅ Las tuplas son secuencias inmutables
- ✅ Los diccionarios almacenan pares clave-valor
- ✅ Los sets contienen elementos únicos no ordenados
- ✅ Cada colección tiene métodos y operaciones específicas

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto
- 🔄 Practicar con diferentes colecciones
- 🔄 Prepararse para la siguiente clase sobre strings

---

## 🚀 Siguiente Clase

En la **Clase 6: Strings y Texto**, aprenderás:
- Creación y manipulación de strings
- Métodos de string
- Formateo de strings
- F-strings
- Operaciones con texto

---

**¡Excelente trabajo! Has dominado las colecciones básicas en Python! 🎉**
