# 📚 Clase 8: Scope y Namespaces

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 7: Funciones Básicas](clase_7_funciones.md)
- **➡️ Siguiente**: [Clase 9: Módulos Básicos](clase_9_modulos.md)
- **🏠 [Volver al Inicio](../../README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender la regla LEGB (Local, Enclosing, Global, Built-in)
- Entender el ámbito de variables en Python
- Aplicar modificaciones de variables globales
- Implementar closures básicos
- Dominar namespaces en Python

---

## 📖 Contenido Teórico

### 1. ¿Qué es el Scope?

El scope (ámbito) determina dónde se puede acceder a una variable en el código. Python sigue la regla LEGB para resolver nombres de variables.

```python
# Variable global
x = 10

def funcion():
    # Variable local
    y = 20
    print(f"x global: {x}")  # Accede a variable global
    print(f"y local: {y}")   # Accede a variable local

funcion()
# print(y)  # Error: y no está definida en este scope
```

### 2. Regla LEGB

#### **2.1 Local (L)**
```python
def funcion_local():
    x = 100  # Variable local
    print(f"x local: {x}")

funcion_local()
# print(x)  # Error: x no está disponible fuera de la función
```

#### **2.2 Enclosing (E)**
```python
def funcion_externa():
    x = 50  # Variable en scope intermedio
    
    def funcion_interna():
        print(f"x desde función interna: {x}")  # Accede a x de función_externa
    
    funcion_interna()

funcion_externa()
```

#### **2.3 Global (G)**
```python
# Variables globales
contador = 0
nombre = "Python"

def funcion_global():
    print(f"Contador global: {contador}")
    print(f"Nombre global: {nombre}")

funcion_global()
```

#### **2.4 Built-in (B)**
```python
# Funciones built-in
print("Hola")      # print es una función built-in
len([1, 2, 3])    # len es una función built-in
str(42)            # str es una función built-in

# No redefinir nombres built-in
# str = "mi_string"  # ¡Peligroso!
```

### 3. Modificar Variables Globales

#### **3.1 Palabra Clave global**
```python
contador = 0

def incrementar_contador():
    global contador  # Declarar que usaremos la variable global
    contador += 1
    print(f"Contador incrementado: {contador}")

def resetear_contador():
    global contador
    contador = 0
    print(f"Contador reseteado: {contador}")

print(f"Contador inicial: {contador}")
incrementar_contador()
incrementar_contador()
resetear_contador()
```

#### **3.2 Palabra Clave nonlocal**
```python
def funcion_externa():
    x = 10
    
    def funcion_intermedia():
        x = 20
        
        def funcion_interna():
            nonlocal x  # Modifica x de funcion_intermedia
            x = 30
            print(f"x en función interna: {x}")
        
        funcion_interna()
        print(f"x en función intermedia: {x}")
    
    funcion_intermedia()
    print(f"x en función externa: {x}")

funcion_externa()
```

### 4. Closures

#### **4.1 Concepto Básico**
```python
def crear_multiplicador(factor):
    def multiplicar(numero):
        return numero * factor
    return multiplicar

# Crear funciones especializadas
duplicar = crear_multiplicador(2)
triplicar = crear_multiplicador(3)

print(duplicar(5))   # 10
print(triplicar(5))  # 15
```

#### **4.2 Closures con Estado**
```python
def crear_contador():
    contador = 0
    
    def incrementar():
        nonlocal contador
        contador += 1
        return contador
    
    def obtener_valor():
        return contador
    
    def resetear():
        nonlocal contador
        contador = 0
    
    return incrementar, obtener_valor, resetear

inc, get, reset = crear_contador()
print(inc())  # 1
print(inc())  # 2
print(get())  # 2
reset()
print(get())  # 0
```

### 5. Namespaces

#### **5.1 Concepto de Namespace**
```python
# Namespace global
x = 10
y = "hola"

def funcion():
    # Namespace local
    z = 30
    print(f"Variables locales: {locals()}")
    print(f"Variables globales: {globals()}")

# Ver namespaces
print(f"Namespace global: {globals()}")
funcion()
```

#### **5.2 Namespaces de Módulos**
```python
# Archivo: mi_modulo.py
PI = 3.14159
VERSION = "1.0"

def saludar(nombre):
    return f"Hola {nombre}"

# En otro archivo
import mi_modulo
print(mi_modulo.PI)
print(mi_modulo.VERSION)
print(mi_modulo.saludar("Juan"))
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Demostración de Scope LEGB**
Crea un programa que demuestre la regla LEGB:

```python
def demostracion_legb():
    # Built-in (B)
    print("=== DEMOSTRACIÓN DE SCOPE LEGB ===\n")
    
    # Global (G)
    variable_global = "Soy global"
    
    def funcion_externa():
        # Enclosing (E)
        variable_enclosing = "Soy enclosing"
        
        def funcion_interna():
            # Local (L)
            variable_local = "Soy local"
            
            print("Desde función interna:")
            print(f"  Local: {variable_local}")
            print(f"  Enclosing: {variable_enclosing}")
            print(f"  Global: {variable_global}")
            print(f"  Built-in: {len([1, 2, 3])}")  # len es built-in
        
        print("Desde función externa:")
        print(f"  Enclosing: {variable_enclosing}")
        print(f"  Global: {variable_global}")
        # print(f"  Local: {variable_local}")  # Error: no está definida
        
        funcion_interna()
    
    print("Desde scope global:")
    print(f"  Global: {variable_global}")
    # print(f"  Enclosing: {variable_enclosing}")  # Error: no está definida
    # print(f"  Local: {variable_local}")  # Error: no está definida
    
    funcion_externa()

demostracion_legb()
```

### **Ejercicio 2: Sistema de Contadores con Closures**
Crea un sistema de contadores usando closures:

```python
def sistema_contadores():
    def crear_contador(nombre):
        contador = 0
        
        def incrementar():
            nonlocal contador
            contador += 1
            return contador
        
        def decrementar():
            nonlocal contador
            contador -= 1
            return contador
        
        def obtener_valor():
            return contador
        
        def resetear():
            nonlocal contador
            contador = 0
        
        def obtener_info():
            return f"{nombre}: {contador}"
        
        return {
            'incrementar': incrementar,
            'decrementar': decrementar,
            'obtener_valor': obtener_valor,
            'resetear': resetear,
            'obtener_info': obtener_info
        }
    
    # Crear diferentes contadores
    contador_usuarios = crear_contador("Usuarios")
    contador_productos = crear_contador("Productos")
    contador_ventas = crear_contador("Ventas")
    
    # Simular operaciones
    print("=== SISTEMA DE CONTADORES ===\n")
    
    # Operaciones con contador de usuarios
    contador_usuarios['incrementar']()
    contador_usuarios['incrementar']()
    print(contador_usuarios['obtener_info']())
    
    # Operaciones con contador de productos
    contador_productos['incrementar']()
    contador_productos['incrementar']()
    contador_productos['incrementar']()
    contador_productos['decrementar']()
    print(contador_productos['obtener_info']())
    
    # Operaciones con contador de ventas
    contador_ventas['incrementar']()
    contador_ventas['incrementar']()
    contador_ventas['incrementar']()
    contador_ventas['incrementar']()
    print(contador_ventas['obtener_info']())
    
    # Resetear contador de ventas
    contador_ventas['resetear']()
    print(f"Después de resetear: {contador_ventas['obtener_info']()}")

sistema_contadores()
```

### **Ejercicio 3: Gestor de Configuración con Namespaces**
Crea un gestor de configuración que demuestre namespaces:

```python
def gestor_configuracion():
    # Namespace de configuración global
    config_global = {
        'app_name': 'Mi Aplicación',
        'version': '1.0.0',
        'debug': False
    }
    
    def crear_config_modulo(nombre_modulo):
        # Namespace de configuración del módulo
        config_modulo = {
            'enabled': True,
            'timeout': 30,
            'retries': 3
        }
        
        def obtener_config(clave, valor_por_defecto=None):
            # Buscar en namespace del módulo primero
            if clave in config_modulo:
                return config_modulo[clave]
            # Luego buscar en configuración global
            elif clave in config_global:
                return config_global[clave]
            # Finalmente usar valor por defecto
            else:
                return valor_por_defecto
        
        def modificar_config(clave, valor):
            config_modulo[clave] = valor
        
        def mostrar_config():
            print(f"\nConfiguración del módulo '{nombre_modulo}':")
            for clave, valor in config_modulo.items():
                print(f"  {clave}: {valor}")
        
        return {
            'obtener': obtener_config,
            'modificar': modificar_config,
            'mostrar': mostrar_config
        }
    
    # Crear configuraciones para diferentes módulos
    config_db = crear_config_modulo('database')
    config_api = crear_config_modulo('api')
    
    # Configurar módulo de base de datos
    config_db['modificar']('host', 'localhost')
    config_db['modificar']('port', 5432)
    config_db['modificar']('database', 'mi_app')
    
    # Configurar módulo de API
    config_api['modificar']('base_url', 'https://api.miapp.com')
    config_api['modificar']('api_key', 'abc123')
    
    # Mostrar configuraciones
    print("=== GESTOR DE CONFIGURACIÓN ===\n")
    
    print("Configuración global:")
    for clave, valor in config_global.items():
        print(f"  {clave}: {valor}")
    
    config_db['mostrar']()
    config_api['mostrar']()
    
    # Demostrar acceso a configuraciones
    print(f"\nEjemplos de acceso:")
    print(f"Host DB: {config_db['obtener']('host')}")
    print(f"API URL: {config_api['obtener']('base_url')}")
    print(f"App Name: {config_db['obtener']('app_name')}")  # Desde global
    print(f"Timeout DB: {config_db['obtener']('timeout')}")  # Desde módulo

gestor_configuracion()
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Logging con Closures**

Crea un sistema que:
1. Use closures para mantener estado de logs
2. Implemente diferentes niveles de logging
3. Maneje scope de variables correctamente
4. Use namespaces para organizar logs
5. Implemente filtros y formateadores

```python
# Estructura del proyecto
def crear_logger(nombre):
    # Implementar logger con closure
    pass

def crear_filtro(nivel):
    # Implementar filtro
    pass

def main():
    # Programa principal
    pass

if __name__ == "__main__":
    main()
```

---

## 🔍 Casos de Uso Real

### **1. Sistema de Caché**
```python
def crear_cache():
    cache = {}
    
    def obtener(clave):
        return cache.get(clave)
    
    def almacenar(clave, valor):
        cache[clave] = valor
    
    def limpiar():
        cache.clear()
    
    def obtener_estadisticas():
        return {
            'tamaño': len(cache),
            'claves': list(cache.keys())
        }
    
    return obtener, almacenar, limpiar, obtener_estadisticas

# Uso
get, set, clear, stats = crear_cache()
set('usuario', {'id': 1, 'nombre': 'Juan'})
print(get('usuario'))
print(stats())
```

### **2. Factory de Conexiones**
```python
def crear_factory_conexiones():
    conexiones = []
    
    def crear_conexion(host, puerto):
        conexion = {'host': host, 'puerto': puerto, 'activa': True}
        conexiones.append(conexion)
        return len(conexiones) - 1
    
    def cerrar_conexion(id_conexion):
        if 0 <= id_conexion < len(conexiones):
            conexiones[id_conexion]['activa'] = False
    
    def listar_conexiones():
        return [c for c in conexiones if c['activa']]
    
    return crear_conexion, cerrar_conexion, listar_conexiones
```

---

## 📚 Recursos Adicionales

- [Python Scopes and Namespaces](https://docs.python.org/3/tutorial/classes.html#python-scopes-and-namespaces)
- [Python Global and Nonlocal](https://docs.python.org/3/tutorial/classes.html#python-scopes-and-namespaces)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ La regla LEGB determina el orden de búsqueda de variables
- ✅ global permite modificar variables globales
- ✅ nonlocal permite modificar variables de funciones anidadas
- ✅ Los closures mantienen estado entre llamadas
- ✅ Los namespaces organizan nombres y variables

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto
- 🔄 Practicar con diferentes scopes
- 🔄 Prepararse para la siguiente clase sobre módulos

---

## 🚀 Siguiente Clase

En la **Clase 9: Módulos Básicos**, aprenderás:
- Importar módulos
- Módulos estándar útiles
- Crear módulos propios
- Paquetes básicos
- Best practices de importación

---

**¡Excelente trabajo! Has dominado el scope y namespaces en Python! 🎉**
