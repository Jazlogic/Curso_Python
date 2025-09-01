# Clase 4: Descriptores y Propiedades

## Descripción

Los descriptores son un mecanismo poderoso de Python que permite controlar el acceso a los atributos de una clase. Las propiedades son un caso especial de descriptores que proporcionan una interfaz elegante para getters y setters. En esta clase aprenderás a crear y usar descriptores personalizados para implementar comportamientos avanzados.

## Objetivos

- Comprender el protocolo de descriptores
- Implementar descriptores de datos y no-datos
- Crear propiedades avanzadas
- Usar descriptores para validación y computación
- Aplicar descriptores en casos prácticos

## Contenido Teórico

### 1. Protocolo de Descriptores

Un descriptor es un objeto que define los métodos `__get__`, `__set__`, o `__delete__`:

```python
class MiDescriptor:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        print(f"Accediendo a {self.nombre}")
        return instancia.__dict__.get(self.nombre)
    
    def __set__(self, instancia, valor):
        print(f"Estableciendo {self.nombre} = {valor}")
        instancia.__dict__[self.nombre] = valor
    
    def __delete__(self, instancia):
        print(f"Eliminando {self.nombre}")
        del instancia.__dict__[self.nombre]

class MiClase:
    atributo = MiDescriptor("atributo")
    
    def __init__(self):
        self.atributo = "valor_inicial"

# Uso del descriptor
obj = MiClase()
print(obj.atributo)  # Accede al descriptor
obj.atributo = "nuevo_valor"  # Establece valor
del obj.atributo  # Elimina atributo
```

### 2. Descriptores de Datos vs No-Datos

Los descriptores de datos implementan `__set__`, mientras que los no-datos solo implementan `__get__`:

```python
class DescriptorDatos:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        return instancia.__dict__.get(self.nombre)
    
    def __set__(self, instancia, valor):
        instancia.__dict__[self.nombre] = valor

class DescriptorNoDatos:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        return f"Valor calculado para {self.nombre}"

class ClaseConDescriptores:
    atributo_datos = DescriptorDatos("atributo_datos")
    atributo_no_datos = DescriptorNoDatos("atributo_no_datos")
    
    def __init__(self):
        self.atributo_datos = "valor_datos"

# Los descriptores de datos tienen prioridad sobre __dict__
# Los descriptores no-datos solo se ejecutan si no hay atributo en __dict__
obj = ClaseConDescriptores()
print(f"Descriptor datos: {obj.atributo_datos}")
print(f"Descriptor no-datos: {obj.atributo_no_datos}")
```

### 3. Propiedades Avanzadas

Las propiedades pueden tener getters, setters y deleters personalizados:

```python
class PropiedadAvanzada:
    def __init__(self, nombre):
        self.nombre = nombre
        self._valor = None
    
    @property
    def valor(self):
        print(f"Obteniendo {self.nombre}")
        return self._valor
    
    @valor.setter
    def valor(self, nuevo_valor):
        print(f"Estableciendo {self.nombre} = {nuevo_valor}")
        if isinstance(nuevo_valor, (int, float)) and nuevo_valor < 0:
            raise ValueError("El valor no puede ser negativo")
        self._valor = nuevo_valor
    
    @valor.deleter
    def valor(self):
        print(f"Eliminando {self.nombre}")
        self._valor = None

class Producto:
    precio = PropiedadAvanzada("precio")
    
    def __init__(self, precio):
        self.precio = precio

# Uso de la propiedad
producto = Producto(100)
print(f"Precio: {producto.precio}")
producto.precio = 150
# producto.precio = -50  # Esto fallará
del producto.precio
```

### 4. Descriptores para Validación

Los descriptores pueden validar automáticamente los valores asignados:

```python
class DescriptorValidacion:
    def __init__(self, nombre, tipo, validadores=None):
        self.nombre = nombre
        self.tipo = tipo
        self.validadores = validadores or []
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        return instancia.__dict__.get(self.nombre)
    
    def __set__(self, instancia, valor):
        # Validar tipo
        if not isinstance(valor, self.tipo):
            raise TypeError(f"{self.nombre} debe ser de tipo {self.tipo}")
        
        # Ejecutar validadores personalizados
        for validador in self.validadores:
            if not validador(valor):
                raise ValueError(f"Validación falló para {self.nombre}: {valor}")
        
        instancia.__dict__[self.nombre] = valor

# Funciones validadoras
def es_positivo(valor):
    return valor > 0

def es_email_valido(valor):
    return '@' in valor and '.' in valor

class Usuario:
    edad = DescriptorValidacion("edad", int, [es_positivo])
    email = DescriptorValidacion("email", str, [es_email_valido])
    
    def __init__(self, edad, email):
        self.edad = edad
        self.email = email

# Probar validaciones
try:
    usuario = Usuario(25, "usuario@ejemplo.com")
    print("Usuario válido creado")
    usuario.edad = -5  # Esto fallará
except ValueError as e:
    print(f"Error de validación: {e}")
```

### 5. Descriptores para Computación

Los descriptores pueden calcular valores dinámicamente:

```python
class DescriptorComputado:
    def __init__(self, nombre, computador):
        self.nombre = nombre
        self.computador = computador
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        return self.computador(instancia)
    
    def __set__(self, instancia, valor):
        raise AttributeError(f"No se puede establecer {self.nombre}")

class Rectangulo:
    def __init__(self, ancho, alto):
        self.ancho = ancho
        self.alto = alto
    
    @property
    def area(self):
        return self.ancho * self.alto
    
    @property
    def perimetro(self):
        return 2 * (self.ancho + self.alto)
    
    # Usando descriptor para diagonal
    diagonal = DescriptorComputado("diagonal", lambda self: (self.ancho**2 + self.alto**2)**0.5)

# Uso
rect = Rectangulo(3, 4)
print(f"Área: {rect.area}")
print(f"Perímetro: {rect.perimetro}")
print(f"Diagonal: {rect.diagonal}")

# rect.diagonal = 10  # Esto fallará
```

## Ejercicios Prácticos

### Ejercicio 1: Descriptor de Cache

Crea un descriptor que cachee los resultados de métodos costosos:

```python
import time
from functools import wraps

class CacheDescriptor:
    def __init__(self, nombre):
        self.nombre = nombre
        self._cache = {}
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        
        # Crear clave única para la instancia
        clave = id(instancia)
        
        if clave not in self._cache:
            # Ejecutar método y cachear resultado
            metodo = getattr(instancia, self.nombre)
            resultado = metodo()
            self._cache[clave] = resultado
            print(f"Resultado cacheado para {self.nombre}")
        else:
            print(f"Resultado obtenido del cache para {self.nombre}")
        
        return self._cache[clave]
    
    def __set__(self, instancia, valor):
        raise AttributeError("No se puede establecer un descriptor de cache")
    
    def limpiar_cache(self, instancia=None):
        if instancia is None:
            self._cache.clear()
        else:
            clave = id(instancia)
            self._cache.pop(clave, None)

class Calculadora:
    def __init__(self):
        self._cache_descriptor = CacheDescriptor("calculo_costoso")
    
    @property
    def calculo_costoso(self):
        # Simular cálculo costoso
        time.sleep(1)
        return sum(i**2 for i in range(1000))
    
    def limpiar_cache(self):
        self._cache_descriptor.limpiar_cache(self)

# Probar cache
calc = Calculadora()

# Primera llamada (lenta)
inicio = time.time()
resultado1 = calc.calculo_costoso
tiempo1 = time.time() - inicio

# Segunda llamada (rápida, desde cache)
inicio = time.time()
resultado2 = calc.calculo_costoso
tiempo2 = time.time() - inicio

print(f"Primera llamada: {tiempo1:.2f}s")
print(f"Segunda llamada: {tiempo2:.2f}s")
print(f"¿Resultados iguales? {resultado1 == resultado2}")
```

### Ejercicio 2: Descriptor de Logging

Implementa un descriptor que registre automáticamente el acceso a atributos:

```python
import logging
from datetime import datetime

class LoggingDescriptor:
    def __init__(self, nombre, nivel=logging.INFO):
        self.nombre = nombre
        self.nivel = nivel
        self.logger = logging.getLogger(__name__)
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        
        valor = instancia.__dict__.get(self.nombre)
        timestamp = datetime.now().isoformat()
        
        self.logger.log(self.nivel, 
                       f"GET {self.nombre} = {valor} en {timestamp}")
        return valor
    
    def __set__(self, instancia, valor):
        valor_anterior = instancia.__dict__.get(self.nombre)
        timestamp = datetime.now().isoformat()
        
        self.logger.log(self.nivel, 
                       f"SET {self.nombre}: {valor_anterior} -> {valor} en {timestamp}")
        instancia.__dict__[self.nombre] = valor
    
    def __delete__(self, instancia):
        valor_anterior = instancia.__dict__.get(self.nombre)
        timestamp = datetime.now().isoformat()
        
        self.logger.log(self.nivel, 
                       f"DELETE {self.nombre} = {valor_anterior} en {timestamp}")
        del instancia.__dict__[self.nombre]

# Configurar logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(levelname)s - %(message)s')

class Configuracion:
    puerto = LoggingDescriptor("puerto")
    host = LoggingDescriptor("host")
    
    def __init__(self):
        self.puerto = 8080
        self.host = "localhost"

# Probar logging
config = Configuracion()
print(f"Puerto: {config.puerto}")
config.puerto = 9000
config.host = "127.0.0.1"
del config.puerto
```

### Ejercicio 3: Descriptor de Validación de Rango

Crea un descriptor que valide que los valores estén dentro de un rango específico:

```python
class RangoDescriptor:
    def __init__(self, nombre, min_valor=None, max_valor=None, tipo=None):
        self.nombre = nombre
        self.min_valor = min_valor
        self.max_valor = max_valor
        self.tipo = tipo
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        return instancia.__dict__.get(self.nombre)
    
    def __set__(self, instancia, valor):
        # Validar tipo
        if self.tipo and not isinstance(valor, self.tipo):
            raise TypeError(f"{self.nombre} debe ser de tipo {self.tipo}")
        
        # Validar rango mínimo
        if self.min_valor is not None and valor < self.min_valor:
            raise ValueError(f"{self.nombre} debe ser >= {self.min_valor}")
        
        # Validar rango máximo
        if self.max_valor is not None and valor > self.max_valor:
            raise ValueError(f"{self.nombre} debe ser <= {self.max_valor}")
        
        instancia.__dict__[self.nombre] = valor

class Temperatura:
    celsius = RangoDescriptor("celsius", -273.15, None, float)
    fahrenheit = RangoDescriptor("fahrenheit", -459.67, None, float)
    
    def __init__(self, celsius):
        self.celsius = celsius
    
    @property
    def fahrenheit(self):
        return self.celsius * 9/5 + 32
    
    @fahrenheit.setter
    def fahrenheit(self, valor):
        self.celsius = (valor - 32) * 5/9

# Probar validaciones
try:
    temp = Temperatura(25)
    print(f"Temperatura en Celsius: {temp.celsius}°C")
    print(f"Temperatura en Fahrenheit: {temp.fahrenheit}°F")
    
    temp.celsius = 100
    temp.fahrenheit = 212
    
    # Esto debería fallar
    temp.celsius = -300
except ValueError as e:
    print(f"Error de validación: {e}")
```

## Proyecto Práctico: Sistema de Configuración con Descriptores

Crea un sistema de configuración que use descriptores para validación y logging automático:

```python
import json
import logging
from pathlib import Path

class ConfigDescriptor:
    def __init__(self, nombre, tipo, default=None, validadores=None):
        self.nombre = nombre
        self.tipo = tipo
        self.default = default
        self.validadores = validadores or []
        self.logger = logging.getLogger(__name__)
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        
        valor = instancia.__dict__.get(self.nombre, self.default)
        self.logger.debug(f"Obteniendo {self.nombre}: {valor}")
        return valor
    
    def __set__(self, instancia, valor):
        # Validar tipo
        if not isinstance(valor, self.tipo):
            raise TypeError(f"{self.nombre} debe ser de tipo {self.tipo}")
        
        # Ejecutar validadores
        for validador in self.validadores:
            if not validador(valor):
                raise ValueError(f"Validación falló para {self.nombre}: {valor}")
        
        valor_anterior = instancia.__dict__.get(self.nombre)
        instancia.__dict__[self.nombre] = valor
        
        self.logger.info(f"Configuración {self.nombre} cambiada: {valor_anterior} -> {valor}")
        
        # Guardar automáticamente
        if hasattr(instancia, 'guardar'):
            instancia.guardar()

# Validadores
def puerto_valido(valor):
    return 1 <= valor <= 65535

def host_valido(valor):
    return valor in ['localhost', '127.0.0.1'] or '.' in valor

def nivel_log_valido(valor):
    return valor in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']

class ConfiguracionApp:
    puerto = ConfigDescriptor("puerto", int, 8080, [puerto_valido])
    host = ConfigDescriptor("host", str, "localhost", [host_valido])
    nivel_log = ConfigDescriptor("nivel_log", str, "INFO", [nivel_log_valido])
    debug = ConfigDescriptor("debug", bool, False)
    
    def __init__(self, archivo_config="config.json"):
        self.archivo_config = Path(archivo_config)
        self.cargar()
    
    def cargar(self):
        if self.archivo_config.exists():
            with open(self.archivo_config, 'r') as f:
                datos = json.load(f)
                for clave, valor in datos.items():
                    if hasattr(self, clave):
                        setattr(self, clave, valor)
    
    def guardar(self):
        datos = {
            'puerto': self.puerto,
            'host': self.host,
            'nivel_log': self.nivel_log,
            'debug': self.debug
        }
        
        with open(self.archivo_config, 'w') as f:
            json.dump(datos, f, indent=2)
        
        self.logger.info(f"Configuración guardada en {self.archivo_config}")
    
    def mostrar(self):
        print("Configuración actual:")
        print(f"  Puerto: {self.puerto}")
        print(f"  Host: {self.host}")
        print(f"  Nivel de Log: {self.nivel_log}")
        print(f"  Debug: {self.debug}")

# Configurar logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(levelname)s - %(message)s')

# Usar el sistema de configuración
config = ConfiguracionApp()
config.mostrar()

# Cambiar configuración (se guardará automáticamente)
config.puerto = 9000
config.host = "0.0.0.0"
config.debug = True

config.mostrar()
```

## Ejercicios Adicionales

### Ejercicio 4: Descriptor de Lazy Loading

Implementa un descriptor que cargue datos solo cuando se acceda por primera vez:

```python
class LazyDescriptor:
    def __init__(self, nombre, cargador):
        self.nombre = nombre
        self.cargador = cargador
        self._cache = {}
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        
        clave = id(instancia)
        if clave not in self._cache:
            print(f"Cargando {self.nombre} para {instancia}")
            self._cache[clave] = self.cargador(instancia)
        
        return self._cache[clave]
    
    def __set__(self, instancia, valor):
        raise AttributeError(f"No se puede establecer {self.nombre}")

class BaseDatos:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def cargar_usuarios(self):
        # Simular carga costosa desde base de datos
        import time
        time.sleep(1)
        return [f"Usuario_{i}" for i in range(100)]
    
    def cargar_productos(self):
        # Simular carga costosa desde base de datos
        import time
        time.sleep(1)
        return [f"Producto_{i}" for i in range(50)]

class GestorDatos:
    usuarios = LazyDescriptor("usuarios", lambda self: self.db.cargar_usuarios())
    productos = LazyDescriptor("productos", lambda self: self.db.cargar_productos())
    
    def __init__(self, nombre_db):
        self.db = BaseDatos(nombre_db)

# Probar lazy loading
gestor = GestorDatos("mi_base_datos")

# Los datos se cargan solo cuando se accede
print("Accediendo a usuarios...")
usuarios = gestor.usuarios
print(f"Usuarios cargados: {len(usuarios)}")

print("Accediendo a productos...")
productos = gestor.productos
print(f"Productos cargados: {len(productos)}")

# Segunda vez es instantáneo (desde cache)
usuarios2 = gestor.usuarios
print("Segunda vez accediendo a usuarios (desde cache)")
```

### Ejercicio 5: Descriptor de Transacción

Crea un descriptor que maneje transacciones automáticamente:

```python
class TransaccionDescriptor:
    def __init__(self, nombre):
        self.nombre = nombre
        self._valores_originales = {}
    
    def __get__(self, instancia, propietario):
        if instancia is None:
            return self
        return instancia.__dict__.get(self.nombre)
    
    def __set__(self, instancia, valor):
        # Guardar valor original si es la primera vez
        clave = id(instancia)
        if clave not in self._valores_originales:
            self._valores_originales[clave] = instancia.__dict__.get(self.nombre)
        
        instancia.__dict__[self.nombre] = valor
    
    def commit(self, instancia):
        """Confirmar cambios"""
        clave = id(instancia)
        if clave in self._valores_originales:
            del self._valores_originales[clave]
        print(f"Transacción confirmada para {self.nombre}")
    
    def rollback(self, instancia):
        """Revertir cambios"""
        clave = id(instancia)
        if clave in self._valores_originales:
            valor_original = self._valores_originales[clave]
            instancia.__dict__[self.nombre] = valor_original
            del self._valores_originales[clave]
            print(f"Transacción revertida para {self.nombre}")

class CuentaBancaria:
    saldo = TransaccionDescriptor("saldo")
    
    def __init__(self, saldo_inicial):
        self.saldo = saldo_inicial
    
    def transferir(self, monto):
        if self.saldo >= monto:
            self.saldo -= monto
            return True
        return False
    
    def commit_transaccion(self):
        self.saldo.commit(self)
    
    def rollback_transaccion(self):
        self.saldo.rollback(self)

# Probar transacciones
cuenta = CuentaBancaria(1000)
print(f"Saldo inicial: ${cuenta.saldo}")

# Hacer transferencia
if cuenta.transferir(500):
    print(f"Transferencia exitosa. Saldo: ${cuenta.saldo}")
    
    # Confirmar transacción
    cuenta.commit_transaccion()
else:
    print("Transferencia fallida")
    # Revertir transacción
    cuenta.rollback_transaccion()
    print(f"Saldo después de rollback: ${cuenta.saldo}")
```

## Resumen

En esta clase hemos explorado:

1. **Protocolo de descriptores** con `__get__`, `__set__`, y `__delete__`
2. **Descriptores de datos vs no-datos** y sus diferencias de prioridad
3. **Propiedades avanzadas** con getters, setters y deleters personalizados
4. **Descriptores para validación** automática de tipos y valores
5. **Descriptores para computación** de valores dinámicos
6. **Casos de uso prácticos** como cache, logging, validación de rango y lazy loading

Los descriptores son una herramienta poderosa que permite crear APIs elegantes y comportamientos automáticos. En la siguiente clase exploraremos los Patrones de Diseño en Python.

## Navegación

- **Anterior**: [Clase 3: Metaclasses](clase_3_metaclasses.md)
- **Siguiente**: [Clase 5: Patrones de Diseño](clase_5_patrones_diseno.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
