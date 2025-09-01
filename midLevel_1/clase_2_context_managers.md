# Clase 2: Context Managers

## Descripción

Los Context Managers son una característica poderosa de Python que permite manejar recursos de manera segura y elegante. El statement `with` es la forma más común de usar context managers, pero también puedes crear los tuyos propios para casos específicos.

## Objetivos

- Comprender el protocolo de context managers
- Implementar context managers personalizados
- Usar contextlib para crear context managers más simples
- Manejar context managers anidados
- Aplicar context managers en casos prácticos

## Contenido Teórico

### 1. Protocolo de Context Managers

Un context manager debe implementar los métodos `__enter__` y `__exit__`:

```python
class MiContextManager:
    def __init__(self, nombre):
        self.nombre = nombre
        print(f"Inicializando {self.nombre}")
    
    def __enter__(self):
        print(f"Entrando en {self.nombre}")
        return self  # Retorna el objeto que se usará en el bloque with
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"Saliendo de {self.nombre}")
        if exc_type is not None:
            print(f"Error detectado: {exc_val}")
        return False  # False = no suprimir la excepción

# Uso básico
with MiContextManager("mi_recurso"):
    print("Dentro del bloque with")
    # raise ValueError("Error de prueba")  # Descomenta para probar manejo de errores
```

### 2. Context Managers con contextlib

El módulo `contextlib` proporciona herramientas para crear context managers más fácilmente:

```python
from contextlib import contextmanager

@contextmanager
def mi_context_manager(nombre):
    print(f"Inicializando {nombre}")
    try:
        yield nombre  # Retorna el valor al bloque with
    except Exception as e:
        print(f"Error en {nombre}: {e}")
        raise
    finally:
        print(f"Limpiando {nombre}")

# Uso
with mi_context_manager("recurso_simple") as recurso:
    print(f"Usando {recurso}")
```

### 3. Context Managers Anidados

Los context managers se pueden anidar para manejar múltiples recursos:

```python
class ArchivoManager:
    def __init__(self, nombre_archivo, modo):
        self.nombre_archivo = nombre_archivo
        self.modo = modo
        self.archivo = None
    
    def __enter__(self):
        self.archivo = open(self.nombre_archivo, self.modo)
        return self.archivo
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.archivo:
            self.archivo.close()

class ConexionDB:
    def __init__(self, host, puerto):
        self.host = host
        self.puerto = puerto
        self.conexion = None
    
    def __enter__(self):
        print(f"Conectando a {self.host}:{self.puerto}")
        self.conexion = f"Conexión_{self.host}_{self.puerto}"
        return self.conexion
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"Cerrando conexión a {self.host}:{self.puerto}")
        self.conexion = None

# Uso anidado
with ArchivoManager("datos.txt", "w") as archivo, \
     ConexionDB("localhost", 5432) as db:
    archivo.write("Datos de la base de datos")
    print(f"Escribiendo en archivo usando {db}")
```

### 4. Context Managers para Manejo de Recursos

Los context managers son ideales para manejar recursos que necesitan limpieza:

```python
import threading
import time

class TimerContext:
    def __init__(self, nombre):
        self.nombre = nombre
        self.inicio = None
    
    def __enter__(self):
        self.inicio = time.time()
        print(f"Iniciando timer: {self.nombre}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        tiempo_total = time.time() - self.inicio
        print(f"Timer {self.nombre} completado en {tiempo_total:.4f} segundos")

class LockContext:
    def __init__(self, lock, timeout=None):
        self.lock = lock
        self.timeout = timeout
        self.acquired = False
    
    def __enter__(self):
        self.acquired = self.lock.acquire(timeout=self.timeout)
        if not self.acquired:
            raise TimeoutError("No se pudo adquirir el lock")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.acquired:
            self.lock.release()

# Ejemplo de uso
lock = threading.Lock()

with TimerContext("operacion_critica"), LockContext(lock, timeout=5):
    print("Ejecutando operación crítica")
    time.sleep(1)  # Simular trabajo
```

### 5. Context Managers para Transacciones

Los context managers son excelentes para manejar transacciones:

```python
class TransaccionDB:
    def __init__(self, conexion):
        self.conexion = conexion
        self.completada = False
    
    def __enter__(self):
        print("Iniciando transacción")
        self.conexion.execute("BEGIN TRANSACTION")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            # No hay excepción, hacer commit
            print("Haciendo commit de la transacción")
            self.conexion.execute("COMMIT")
            self.completada = True
        else:
            # Hay excepción, hacer rollback
            print("Haciendo rollback de la transacción")
            self.conexion.execute("ROLLBACK")
        return False  # No suprimir la excepción

# Simulación de conexión a base de datos
class ConexionSimulada:
    def __init__(self):
        self.operaciones = []
    
    def execute(self, comando):
        self.operaciones.append(comando)
        print(f"Ejecutando: {comando}")

# Ejemplo de uso
conexion = ConexionSimulada()

try:
    with TransaccionDB(conexion):
        conexion.execute("INSERT INTO usuarios (nombre) VALUES ('Juan')")
        conexion.execute("UPDATE usuarios SET activo = true WHERE nombre = 'Juan'")
        # raise ValueError("Error simulado")  # Descomenta para probar rollback
except Exception as e:
    print(f"Error en transacción: {e}")

print(f"Operaciones ejecutadas: {conexion.operaciones}")
```

## Ejercicios Prácticos

### Ejercicio 1: Context Manager para Logging

Crea un context manager que registre el tiempo de ejecución de un bloque de código:

```python
import time
import logging
from contextlib import contextmanager

@contextmanager
def logging_context(nombre_operacion, nivel=logging.INFO):
    logger = logging.getLogger(__name__)
    logger.setLevel(nivel)
    
    inicio = time.time()
    logger.info(f"Iniciando {nombre_operacion}")
    
    try:
        yield
        logger.info(f"{nombre_operacion} completada exitosamente")
    except Exception as e:
        logger.error(f"Error en {nombre_operacion}: {e}")
        raise
    finally:
        tiempo_total = time.time() - inicio
        logger.info(f"{nombre_operacion} tomó {tiempo_total:.4f} segundos")

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Ejemplo de uso
with logging_context("procesamiento_datos"):
    time.sleep(0.5)  # Simular trabajo
    print("Procesando datos...")

with logging_context("operacion_critica"):
    time.sleep(0.2)
    raise ValueError("Error simulado")
```

### Ejercicio 2: Context Manager para Manejo de Archivos Temporales

Implementa un context manager que cree archivos temporales y los limpie automáticamente:

```python
import tempfile
import os
from contextlib import contextmanager

@contextmanager
def archivo_temporal(sufijo=".tmp", prefijo="temp_", eliminar=True):
    archivo_temp = None
    try:
        # Crear archivo temporal
        archivo_temp = tempfile.NamedTemporaryFile(
            mode='w+',
            suffix=sufijo,
            prefix=prefijo,
            delete=False
        )
        print(f"Archivo temporal creado: {archivo_temp.name}")
        
        yield archivo_temp
        
    finally:
        if archivo_temp:
            archivo_temp.close()
            if eliminar and os.path.exists(archivo_temp.name):
                os.unlink(archivo_temp.name)
                print(f"Archivo temporal eliminado: {archivo_temp.name}")

# Ejemplo de uso
with archivo_temporal(sufijo=".txt") as archivo:
    archivo.write("Contenido temporal")
    archivo.seek(0)
    contenido = archivo.read()
    print(f"Contenido: {contenido}")

# Verificar que se eliminó
print(f"Archivo existe: {os.path.exists(archivo.name)}")
```

### Ejercicio 3: Context Manager para Cambio de Directorio

Crea un context manager que cambie temporalmente al directorio de trabajo y luego regrese al original:

```python
import os
from contextlib import contextmanager

@contextmanager
def cambiar_directorio(nuevo_directorio):
    directorio_original = os.getcwd()
    try:
        print(f"Cambiando de {directorio_original} a {nuevo_directorio}")
        os.chdir(nuevo_directorio)
        yield
    finally:
        print(f"Regresando a {directorio_original}")
        os.chdir(directorio_original)

# Ejemplo de uso
print(f"Directorio actual: {os.getcwd()}")

with cambiar_directorio("/tmp"):
    print(f"Directorio temporal: {os.getcwd()}")
    # Crear un archivo temporal
    with open("archivo_temp.txt", "w") as f:
        f.write("Archivo creado en directorio temporal")

print(f"Directorio actual después: {os.getcwd()}")
print(f"Archivo temporal existe: {os.path.exists('/tmp/archivo_temp.txt')}")
```

## Proyecto Práctico: Sistema de Gestión de Conexiones

Crea un sistema que use context managers para manejar diferentes tipos de conexiones:

```python
import time
import threading
from contextlib import contextmanager

class GestorConexiones:
    def __init__(self):
        self.conexiones_activas = {}
        self.lock = threading.Lock()
    
    def registrar_conexion(self, tipo, conexion):
        with self.lock:
            if tipo not in self.conexiones_activas:
                self.conexiones_activas[tipo] = []
            self.conexiones_activas[tipo].append(conexion)
            print(f"Conexión {tipo} registrada. Total: {len(self.conexiones_activas[tipo])}")
    
    def cerrar_conexion(self, tipo, conexion):
        with self.lock:
            if tipo in self.conexiones_activas and conexion in self.conexiones_activas[tipo]:
                self.conexiones_activas[tipo].remove(conexion)
                print(f"Conexión {tipo} cerrada. Total: {len(self.conexiones_activas[tipo])}")
    
    def obtener_estadisticas(self):
        with self.lock:
            return {tipo: len(conexiones) for tipo, conexiones in self.conexiones_activas.items()}

# Instancia global
gestor = GestorConexiones()

@contextmanager
def conexion_db(host, puerto, timeout=30):
    conexion = f"Conexión_{host}_{puerto}"
    try:
        print(f"Conectando a {host}:{puerto}")
        time.sleep(0.1)  # Simular tiempo de conexión
        gestor.registrar_conexion("database", conexion)
        yield conexion
    finally:
        print(f"Cerrando conexión a {host}:{puerto}")
        gestor.cerrar_conexion("database", conexion)

@contextmanager
def conexion_api(url, api_key):
    conexion = f"API_{url}"
    try:
        print(f"Conectando a API: {url}")
        time.sleep(0.05)  # Simular tiempo de conexión
        gestor.registrar_conexion("api", conexion)
        yield conexion
    finally:
        print(f"Cerrando conexión a API: {url}")
        gestor.cerrar_conexion("api", conexion)

# Ejemplo de uso
def procesar_datos():
    with conexion_db("localhost", 5432) as db, \
         conexion_api("https://api.ejemplo.com", "key123") as api:
        
        print(f"Procesando datos usando {db} y {api}")
        time.sleep(0.2)  # Simular procesamiento
        
        # Mostrar estadísticas
        stats = gestor.obtener_estadisticas()
        print(f"Estadísticas: {stats}")

# Ejecutar múltiples operaciones
for i in range(3):
    procesar_datos()
    print("---")

# Estadísticas finales
print(f"Estadísticas finales: {gestor.obtener_estadisticas()}")
```

## Ejercicios Adicionales

### Ejercicio 4: Context Manager para Cambio de Configuración

Crea un context manager que cambie temporalmente la configuración del sistema:

```python
import os
from contextlib import contextmanager

@contextmanager
def configuracion_temporal(**configuraciones):
    valores_originales = {}
    
    try:
        # Guardar valores originales y establecer nuevos
        for clave, valor in configuraciones.items():
            if clave in os.environ:
                valores_originales[clave] = os.environ[clave]
            os.environ[clave] = str(valor)
        
        yield
        
    finally:
        # Restaurar valores originales
        for clave, valor in configuraciones.items():
            if clave in valores_originales:
                os.environ[clave] = valores_originales[clave]
            else:
                del os.environ[clave]

# Ejemplo de uso
print(f"PATH original: {os.environ.get('PATH', 'No definido')}")

with configuracion_temporal(PATH="/tmp", DEBUG="true"):
    print(f"PATH temporal: {os.environ.get('PATH')}")
    print(f"DEBUG temporal: {os.environ.get('DEBUG')}")

print(f"PATH después: {os.environ.get('PATH', 'No definido')}")
```

### Ejercicio 5: Context Manager para Manejo de Errores

Implementa un context manager que capture y maneje errores de manera personalizada:

```python
from contextlib import contextmanager

@contextmanager
def manejo_errores(manejar_tipos=(Exception,), callback=None):
    try:
        yield
    except manejar_tipos as e:
        print(f"Error capturado: {e}")
        if callback:
            callback(e)
        # No re-raise por defecto
    except Exception as e:
        print(f"Error no manejado: {e}")
        raise

def callback_error(error):
    print(f"Callback ejecutado para error: {type(error).__name__}")

# Ejemplo de uso
with manejo_errores((ValueError, TypeError), callback_error):
    raise ValueError("Error de valor")

with manejo_errores((ValueError,)):
    raise TypeError("Error de tipo")  # Este se re-raise

print("Continuando después de los errores")
```

## Resumen

En esta clase hemos explorado:

1. **Protocolo de context managers** con `__enter__` y `__exit__`
2. **contextlib** para crear context managers más simples
3. **Context managers anidados** para manejar múltiples recursos
4. **Casos de uso prácticos** como manejo de archivos, conexiones y transacciones
5. **Context managers personalizados** para necesidades específicas

Los context managers son esenciales para escribir código Python robusto y limpio, especialmente cuando se trabaja con recursos que necesitan limpieza automática. En la siguiente clase exploraremos las Metaclasses, una característica avanzada de Python.

## Navegación

- **Anterior**: [Clase 1: Decoradores Avanzados](clase_1_decoradores_avanzados.md)
- **Siguiente**: [Clase 3: Metaclasses](clase_3_metaclasses.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
