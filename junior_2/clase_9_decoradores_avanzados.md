# ✨ Clase 9: Decoradores Avanzados

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 8: Métodos Especiales](clase_8_metodos_especiales.md)
- **➡️ Siguiente**: [Clase 10: Proyecto Integrador](clase_10_proyecto.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender decoradores con parámetros
- Implementar decoradores de clase
- Crear decoradores anidados
- Implementar decoradores con estado
- Aplicar casos de uso avanzados

---

## 📖 Contenido Teórico

### 1. Decoradores con Parámetros

Los decoradores pueden recibir parámetros para personalizar su comportamiento.

#### **1.1 Decorador con Parámetros Básico**

```python
def repetir(veces):
    """Decorador que repite la ejecución de una función"""
    def decorador(funcion):
        def wrapper(*args, **kwargs):
            for i in range(veces):
                print(f"Ejecución {i+1}:")
                resultado = funcion(*args, **kwargs)
            return resultado
        return wrapper
    return decorador

@repetir(3)
def saludar(nombre):
    print(f"¡Hola {nombre}!")
    return f"Saludo enviado a {nombre}"

# Usar el decorador
resultado = saludar("Ana")
print(f"Resultado: {resultado}")
```

#### **1.2 Decorador con Validación**

```python
def validar_tipo(tipo_esperado):
    """Decorador que valida el tipo de parámetro"""
    def decorador(funcion):
        def wrapper(*args, **kwargs):
            # Validar primer argumento
            if args and not isinstance(args[0], tipo_esperado):
                raise TypeError(f"Se esperaba {tipo_esperado}, se recibió {type(args[0])}")
            return funcion(*args, **kwargs)
        return wrapper
    return decorador

@validar_tipo(str)
def procesar_texto(texto):
    return texto.upper()

@validar_tipo(int)
def calcular_cuadrado(numero):
    return numero ** 2

# Probar decoradores
try:
    print(procesar_texto("hola mundo"))
    print(calcular_cuadrado(5))
    # Esto fallará:
    # procesar_texto(123)
except TypeError as e:
    print(f"Error: {e}")
```

### 2. Decoradores de Clase

Los decoradores pueden aplicarse a clases completas.

#### **2.1 Decorador de Clase Básico**

```python
def singleton(cls):
    """Decorador que convierte una clase en singleton"""
    instancias = {}
    
    def obtener_instancia(*args, **kwargs):
        if cls not in instancias:
            instancias[cls] = cls(*args, **kwargs)
        return instancias[cls]
    
    return obtener_instancia

@singleton
class Configuracion:
    def __init__(self):
        self.tema = "oscuro"
        self.idioma = "español"
        print("Configuración inicializada")
    
    def cambiar_tema(self, tema):
        self.tema = tema
        print(f"Tema cambiado a: {tema}")

# Crear instancias
config1 = Configuracion()
config2 = Configuracion()

print(f"¿Son la misma instancia? {config1 is config2}")
config1.cambiar_tema("claro")
print(f"Tema en config2: {config2.tema}")
```

#### **2.2 Decorador de Clase con Metadatos**

```python
def documentar_clase(descripcion):
    """Decorador que agrega documentación a una clase"""
    def decorador(cls):
        cls.__doc__ = descripcion
        cls.__clase_decorada__ = True
        return cls
    return decorador

@documentar_clase("Clase para gestionar usuarios del sistema")
class Usuario:
    def __init__(self, nombre, email):
        self.nombre = nombre
        self.email = email
    
    def mostrar_info(self):
        return f"Usuario: {self.nombre} ({self.email})"

# Verificar documentación
print(f"Documentación: {Usuario.__doc__}")
print(f"¿Está decorada? {getattr(Usuario, '__clase_decorada__', False)}")

usuario = Usuario("Juan", "juan@email.com")
print(usuario.mostrar_info())
```

### 3. Decoradores Anidados

Los decoradores se pueden combinar y anidar.

#### **3.1 Múltiples Decoradores**

```python
def log(funcion):
    """Decorador para logging"""
    def wrapper(*args, **kwargs):
        print(f"Llamando a {funcion.__name__} con args: {args}")
        resultado = funcion(*args, **kwargs)
        print(f"Resultado: {resultado}")
        return resultado
    return wrapper

def cache(funcion):
    """Decorador para cachear resultados"""
    cache_data = {}
    
    def wrapper(*args, **kwargs):
        clave = str(args) + str(kwargs)
        if clave not in cache_data:
            cache_data[clave] = funcion(*args, **kwargs)
            print(f"Calculando resultado para {args}")
        else:
            print(f"Usando resultado cacheado para {args}")
        return cache_data[clave]
    
    return wrapper

@log
@cache
def fibonacci(n):
    """Calcula el n-ésimo número de Fibonacci"""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Probar decoradores anidados
print("Primera llamada:")
resultado1 = fibonacci(5)

print("\nSegunda llamada (debería usar cache):")
resultado2 = fibonacci(5)

print(f"\nResultados: {resultado1}, {resultado2}")
```

#### **3.2 Decorador con Prioridad**

```python
def prioridad(orden):
    """Decorador que asigna prioridad a funciones"""
    def decorador(funcion):
        funcion.prioridad = orden
        return funcion
    return decorador

@prioridad(1)
def funcion_alta():
    return "Alta prioridad"

@prioridad(3)
def funcion_baja():
    return "Baja prioridad"

@prioridad(2)
def funcion_media():
    return "Prioridad media"

# Ordenar funciones por prioridad
funciones = [funcion_alta, funcion_baja, funcion_media]
ordenadas = sorted(funciones, key=lambda f: f.prioridad)

print("Funciones ordenadas por prioridad:")
for func in ordenadas:
    print(f"  Prioridad {func.prioridad}: {func()}")
```

### 4. Decoradores con Estado

Los decoradores pueden mantener estado entre llamadas.

#### **4.1 Decorador con Contador**

```python
def contar_llamadas(funcion):
    """Decorador que cuenta las veces que se llama una función"""
    def wrapper(*args, **kwargs):
        wrapper.contador += 1
        print(f"Llamada #{wrapper.contador} a {funcion.__name__}")
        return funcion(*args, **kwargs)
    
    wrapper.contador = 0
    return wrapper

@contar_llamadas
def saludar_usuario(nombre):
    return f"¡Hola {nombre}!"

# Llamar múltiples veces
print(saludar_usuario("Ana"))
print(saludar_usuario("Bob"))
print(saludar_usuario("Carlos"))
print(f"Total de llamadas: {saludar_usuario.contador}")
```

#### **4.2 Decorador con Historial**

```python
def historial(funcion):
    """Decorador que mantiene historial de llamadas"""
    def wrapper(*args, **kwargs):
        # Agregar llamada al historial
        llamada = {
            'funcion': funcion.__name__,
            'args': args,
            'kwargs': kwargs,
            'timestamp': __import__('datetime').datetime.now()
        }
        wrapper.historial.append(llamada)
        
        # Ejecutar función
        resultado = funcion(*args, **kwargs)
        llamada['resultado'] = resultado
        
        return resultado
    
    wrapper.historial = []
    return wrapper

@historial
def calcular_promedio(*numeros):
    return sum(numeros) / len(numeros) if numeros else 0

@historial
def saludar(nombre):
    return f"¡Hola {nombre}!"

# Usar funciones
print(calcular_promedio(1, 2, 3, 4, 5))
print(saludar("Mundo"))
print(calcular_promedio(10, 20))

# Mostrar historial
print(f"\nHistorial de calcular_promedio:")
for llamada in calcular_promedio.historial:
    print(f"  {llamada['timestamp'].strftime('%H:%M:%S')}: {llamada['args']} -> {llamada['resultado']}")

print(f"\nHistorial de saludar:")
for llamada in saludar.historial:
    print(f"  {llamada['timestamp'].strftime('%H:%M:%S')}: {llamada['args']} -> {llamada['resultado']}")
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Decorador de Validación Avanzada**

Crea un decorador que valide múltiples tipos de parámetros:

```python
def validar_parametros(**validaciones):
    """Decorador que valida tipos de parámetros por nombre"""
    def decorador(funcion):
        def wrapper(*args, **kwargs):
            # Implementar validación
            pass
        return wrapper
    return decorador

@validar_parametros(nombre=str, edad=int, activo=bool)
def crear_usuario(nombre, edad, activo):
    return f"Usuario {nombre} creado con edad {edad} y estado {activo}"

# Probar el decorador
```

### **Ejercicio 2: Decorador de Medición de Rendimiento**

Implementa un decorador que mida el tiempo de ejecución:

```python
import time

def medir_tiempo(funcion):
    """Decorador que mide el tiempo de ejecución"""
    def wrapper(*args, **kwargs):
        # Implementar medición
        pass
    return wrapper

@medir_tiempo
def funcion_lenta():
    time.sleep(1)
    return "Completado"

# Probar el decorador
```

### **Ejercicio 3: Decorador de Reintentos**

Crea un decorador que reintente la ejecución en caso de error:

```python
def reintentar(intentos=3, delay=1):
    """Decorador que reintenta la ejecución en caso de error"""
    def decorador(funcion):
        def wrapper(*args, **kwargs):
            # Implementar reintentos
            pass
        return wrapper
    return decorador

@reintentar(intentos=3, delay=0.5)
def funcion_inestable():
    import random
    if random.random() < 0.7:
        raise Exception("Error aleatorio")
    return "Éxito"

# Probar el decorador
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Logging con Decoradores**

Crea un sistema que implemente:

```python
def log_nivel(nivel="INFO"):
    """Decorador que registra llamadas con nivel específico"""
    pass

def log_archivo(nombre_archivo):
    """Decorador que guarda logs en archivo"""
    pass

def log_tiempo(funcion):
    """Decorador que registra tiempo de ejecución"""
    pass

class SistemaLogging:
    def __init__(self):
        pass
    
    def registrar(self, nivel, mensaje):
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. API REST con Decoradores**
```python
def ruta(endpoint):
    """Decorador para definir rutas de API"""
    def decorador(funcion):
        funcion.endpoint = endpoint
        return funcion
    return decorador

@ruta("/usuarios")
def obtener_usuarios():
    return ["usuario1", "usuario2"]
```

### **2. Autenticación con Decoradores**
```python
def requiere_autenticacion(funcion):
    """Decorador que verifica autenticación"""
    def wrapper(*args, **kwargs):
        # Verificar token/sesión
        if not usuario_autenticado():
            raise Exception("No autenticado")
        return funcion(*args, **kwargs)
    return wrapper
```

---

## 📚 Recursos Adicionales

- [Python Decorators](https://docs.python.org/3/glossary.html#term-decorator)
- [Real Python - Decorators](https://realpython.com/primer-on-python-decorators/)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los decoradores pueden recibir parámetros para personalización
- ✅ Los decoradores de clase modifican el comportamiento de clases completas
- ✅ Los decoradores se pueden anidar y combinar
- ✅ Los decoradores pueden mantener estado entre llamadas
- ✅ Los decoradores son útiles para logging, validación y medición

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para el proyecto integrador del módulo

---

## 🚀 Siguiente Clase

En la **Clase 10: Proyecto Integrador**, implementarás:
- Sistema de Gestión de Biblioteca completo
- Aplicación de todos los conceptos del módulo
- Integración de POO, herencia, polimorfismo y decoradores
- Proyecto final del módulo

---

**¡Excelente trabajo! Has dominado los decoradores avanzados! 🎉✨**
