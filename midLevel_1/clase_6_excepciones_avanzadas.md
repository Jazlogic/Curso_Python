# Clase 6: Manejo Avanzado de Excepciones

## Descripción

El manejo avanzado de excepciones es fundamental para crear aplicaciones robustas y profesionales. En esta clase aprenderás técnicas avanzadas para manejar errores, crear excepciones personalizadas, y implementar estrategias de recuperación elegantes.

## Objetivos

- Comprender la jerarquía de excepciones en Python
- Crear excepciones personalizadas
- Implementar manejo contextual de excepciones
- Usar técnicas avanzadas de debugging
- Aplicar estrategias de recuperación

## Contenido Teórico

### 1. Jerarquía de Excepciones

Python tiene una jerarquía bien definida de excepciones:

```python
# Excepciones básicas
try:
    resultado = 10 / 0
except ZeroDivisionError as e:
    print(f"Error de división por cero: {e}")
except ArithmeticError as e:
    print(f"Error aritmético: {e}")
except Exception as e:
    print(f"Error general: {e}")

# Jerarquía: ZeroDivisionError < ArithmeticError < Exception < BaseException
```

### 2. Excepciones Personalizadas

Crea excepciones específicas para tu dominio:

```python
class ErrorAplicacion(Exception):
    """Excepción base para errores de la aplicación"""
    def __init__(self, mensaje, codigo_error=None, contexto=None):
        super().__init__(mensaje)
        self.codigo_error = codigo_error
        self.contexto = contexto or {}
    
    def __str__(self):
        if self.codigo_error:
            return f"[{self.codigo_error}] {super().__str__()}"
        return super().__str__()

class ErrorValidacion(ErrorAplicacion):
    """Error de validación de datos"""
    pass

class ErrorConexion(ErrorAplicacion):
    """Error de conexión a servicios externos"""
    pass

class ErrorAutorizacion(ErrorAplicacion):
    """Error de autorización"""
    pass

# Uso
def validar_usuario(edad, email):
    if edad < 0:
        raise ErrorValidacion("La edad no puede ser negativa", "VAL001", {"edad": edad})
    
    if '@' not in email:
        raise ErrorValidacion("Email inválido", "VAL002", {"email": email})

try:
    validar_usuario(-5, "email_invalido")
except ErrorValidacion as e:
    print(f"Error de validación: {e}")
    print(f"Código: {e.codigo_error}")
    print(f"Contexto: {e.contexto}")
```

### 3. Manejo Contextual de Excepciones

Usa context managers para manejar excepciones de manera elegante:

```python
import contextlib
import logging

@contextlib.contextmanager
def manejo_excepciones_contextual(tipo_excepcion, accion_reparacion=None):
    """Context manager para manejo contextual de excepciones"""
    try:
        yield
    except tipo_excepcion as e:
        logging.error(f"Excepción capturada: {e}")
        if accion_reparacion:
            try:
                accion_reparacion(e)
            except Exception as reparacion_error:
                logging.error(f"Error en reparación: {reparacion_error}")
        raise

def reparar_conexion(error):
    print(f"Intentando reparar conexión: {error}")

# Uso
with manejo_excepciones_contextual(ConnectionError, reparar_conexion):
    # Simular error de conexión
    raise ConnectionError("Conexión perdida")
```

### 4. Excepciones con Información de Contexto

Agrega información útil a las excepciones:

```python
import traceback
import sys
from datetime import datetime

class ExcepcionConContexto(Exception):
    def __init__(self, mensaje, contexto=None):
        super().__init__(mensaje)
        self.contexto = contexto or {}
        self.timestamp = datetime.now()
        self.traceback = traceback.extract_stack()
    
    def agregar_contexto(self, clave, valor):
        self.contexto[clave] = valor
    
    def obtener_info_completa(self):
        info = {
            'mensaje': str(self),
            'timestamp': self.timestamp.isoformat(),
            'contexto': self.contexto,
            'traceback': [str(frame) for frame in self.traceback]
        }
        return info

def funcion_con_contexto():
    try:
        # Simular error
        resultado = 10 / 0
    except ZeroDivisionError as e:
        excepcion = ExcepcionConContexto("Error de división por cero")
        excepcion.agregar_contexto('funcion', 'funcion_con_contexto')
        excepcion.agregar_contexto('linea', 'división por cero')
        excepcion.agregar_contexto('variables', {'dividendo': 10, 'divisor': 0})
        raise excepcion

try:
    funcion_con_contexto()
except ExcepcionConContexto as e:
    print("Información completa de la excepción:")
    for clave, valor in e.obtener_info_completa().items():
        print(f"  {clave}: {valor}")
```

### 5. Debugging Avanzado

Técnicas para debugging complejo:

```python
import pdb
import sys
import traceback

class DebuggerAvanzado:
    def __init__(self, activar_breakpoints=True):
        self.activar_breakpoints = activar_breakpoints
        self.breakpoints = set()
        self.variables_observadas = {}
    
    def agregar_breakpoint(self, funcion):
        self.breakpoints.add(funcion.__name__)
    
    def observar_variable(self, nombre, valor):
        self.variables_observadas[nombre] = valor
    
    def debug_function(self, func):
        def wrapper(*args, **kwargs):
            if func.__name__ in self.breakpoints and self.activar_breakpoints:
                print(f"🔍 Breakpoint en {func.__name__}")
                print(f"Argumentos: {args}")
                print(f"Argumentos nombrados: {kwargs}")
                pdb.set_trace()
            
            try:
                resultado = func(*args, **kwargs)
                return resultado
            except Exception as e:
                print(f"❌ Error en {func.__name__}: {e}")
                print("📋 Traceback completo:")
                traceback.print_exc()
                raise
        
        return wrapper

# Uso del debugger
debugger = DebuggerAvanzado()

@debugger.debug_function
def funcion_problematica(x, y):
    debugger.observar_variable('x', x)
    debugger.observar_variable('y', y)
    
    if x < 0:
        raise ValueError("x no puede ser negativo")
    
    return x / y

# Agregar breakpoint
debugger.agregar_breakpoint(funcion_problematica)

# Probar función
try:
    resultado = funcion_problematica(5, 2)
    print(f"Resultado: {resultado}")
except Exception as e:
    print(f"Error capturado: {e}")
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Manejo de Errores de Base de Datos

Implementa un sistema robusto para manejar errores de base de datos:

```python
class ErrorBaseDatos(Exception):
    def __init__(self, mensaje, codigo_sql=None, consulta=None):
        super().__init__(mensaje)
        self.codigo_sql = codigo_sql
        self.consulta = consulta
        self.timestamp = datetime.now()

class ErrorConexionDB(ErrorBaseDatos):
    pass

class ErrorConsultaDB(ErrorBaseDatos):
    pass

class ErrorTransaccionDB(ErrorBaseDatos):
    pass

class ManejadorErroresDB:
    def __init__(self):
        self.reintentos_maximos = 3
        self.delay_reintento = 1
    
    def ejecutar_con_reintentos(self, operacion, *args, **kwargs):
        ultimo_error = None
        
        for intento in range(self.reintentos_maximos):
            try:
                return operacion(*args, **kwargs)
            except ErrorConexionDB as e:
                ultimo_error = e
                if intento < self.reintentos_maximos - 1:
                    print(f"Reintentando conexión (intento {intento + 1})")
                    import time
                    time.sleep(self.delay_reintento)
                    continue
                else:
                    break
            except ErrorConsultaDB as e:
                print(f"Error de consulta: {e}")
                raise
            except ErrorTransaccionDB as e:
                print(f"Error de transacción: {e}")
                raise
        
        raise ultimo_error

# Simulación de operaciones de BD
def simular_consulta_db():
    import random
    if random.random() < 0.7:  # 70% de probabilidad de fallar
        raise ErrorConexionDB("Conexión perdida", "CONN001", "SELECT * FROM usuarios")
    return "Datos recuperados exitosamente"

# Uso
manejador = ManejadorErroresDB()

try:
    resultado = manejador.ejecutar_con_reintentos(simular_consulta_db)
    print(f"Resultado: {resultado}")
except ErrorConexionDB as e:
    print(f"Error final: {e}")
    print(f"Código SQL: {e.codigo_sql}")
    print(f"Consulta: {e.consulta}")
```

### Ejercicio 2: Sistema de Logging de Excepciones

Crea un sistema de logging avanzado para excepciones:

```python
import logging
import json
from pathlib import Path

class LoggerExcepciones:
    def __init__(self, archivo_log="excepciones.log"):
        self.logger = logging.getLogger("excepciones")
        self.logger.setLevel(logging.ERROR)
        
        # Handler para archivo
        handler_archivo = logging.FileHandler(archivo_log)
        handler_archivo.setLevel(logging.ERROR)
        
        # Handler para consola
        handler_consola = logging.StreamHandler()
        handler_consola.setLevel(logging.ERROR)
        
        # Formatter personalizado
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler_archivo.setFormatter(formatter)
        handler_consola.setFormatter(formatter)
        
        self.logger.addHandler(handler_archivo)
        self.logger.addHandler(handler_consola)
    
    def log_excepcion(self, excepcion, contexto=None):
        info_excepcion = {
            'tipo': type(excepcion).__name__,
            'mensaje': str(excepcion),
            'traceback': traceback.format_exc(),
            'contexto': contexto or {},
            'timestamp': datetime.now().isoformat()
        }
        
        self.logger.error(f"Excepción capturada: {json.dumps(info_excepcion, indent=2)}")
        
        # Guardar en archivo JSON separado
        self.guardar_json(info_excepcion)
    
    def guardar_json(self, info_excepcion):
        archivo_json = Path("excepciones_detalladas.json")
        
        excepciones = []
        if archivo_json.exists():
            with open(archivo_json, 'r') as f:
                excepciones = json.load(f)
        
        excepciones.append(info_excepcion)
        
        with open(archivo_json, 'w') as f:
            json.dump(excepciones, f, indent=2)

# Uso
logger_exc = LoggerExcepciones()

def funcion_con_logging():
    try:
        # Simular error
        resultado = 10 / 0
    except Exception as e:
        contexto = {
            'funcion': 'funcion_con_logging',
            'variables': {'dividendo': 10, 'divisor': 0}
        }
        logger_exc.log_excepcion(e, contexto)
        raise

# Probar logging
try:
    funcion_con_logging()
except Exception as e:
    print(f"Error capturado: {e}")
```

### Ejercicio 3: Sistema de Recuperación de Errores

Implementa un sistema que intente recuperarse de diferentes tipos de errores:

```python
class EstrategiaRecuperacion(ABC):
    @abstractmethod
    def puede_recuperar(self, excepcion):
        pass
    
    @abstractmethod
    def recuperar(self, excepcion, contexto):
        pass

class RecuperacionConexion(EstrategiaRecuperacion):
    def puede_recuperar(self, excepcion):
        return isinstance(excepcion, (ConnectionError, TimeoutError))
    
    def recuperar(self, excepcion, contexto):
        print("🔄 Intentando reconectar...")
        import time
        time.sleep(1)
        return "Conexión restaurada"

class RecuperacionArchivo(EstrategiaRecuperacion):
    def puede_recuperar(self, excepcion):
        return isinstance(excepcion, (FileNotFoundError, PermissionError))
    
    def recuperar(self, excepcion, contexto):
        if isinstance(excepcion, FileNotFoundError):
            print("📁 Archivo no encontrado, creando uno nuevo...")
            return "Archivo creado"
        elif isinstance(excepcion, PermissionError):
            print("🔒 Error de permisos, solicitando permisos elevados...")
            return "Permisos otorgados"

class RecuperacionMemoria(EstrategiaRecuperacion):
    def puede_recuperar(self, excepcion):
        return isinstance(excepcion, MemoryError)
    
    def recuperar(self, excepcion, contexto):
        print("🧠 Error de memoria, liberando recursos...")
        import gc
        gc.collect()
        return "Memoria liberada"

class SistemaRecuperacion:
    def __init__(self):
        self.estrategias = [
            RecuperacionConexion(),
            RecuperacionArchivo(),
            RecuperacionMemoria()
        ]
    
    def intentar_recuperar(self, excepcion, contexto=None):
        for estrategia in self.estrategias:
            if estrategia.puede_recuperar(excepcion):
                try:
                    resultado = estrategia.recuperar(excepcion, contexto)
                    print(f"✅ Recuperación exitosa: {resultado}")
                    return True
                except Exception as e:
                    print(f"❌ Fallo en recuperación: {e}")
        
        print("❌ No se pudo recuperar del error")
        return False

# Uso
sistema_recuperacion = SistemaRecuperacion()

def funcion_con_recuperacion():
    try:
        # Simular diferentes tipos de errores
        import random
        errores = [
            ConnectionError("Conexión perdida"),
            FileNotFoundError("Archivo no encontrado"),
            MemoryError("Memoria insuficiente")
        ]
        
        error = random.choice(errores)
        raise error
        
    except Exception as e:
        print(f"🚨 Error capturado: {e}")
        
        contexto = {'funcion': 'funcion_con_recuperacion'}
        if sistema_recuperacion.intentar_recuperar(e, contexto):
            print("🔄 Continuando ejecución...")
        else:
            print("💥 Error fatal, terminando ejecución")
            raise

# Probar sistema de recuperación
for i in range(3):
    print(f"\n--- Intento {i + 1} ---")
    try:
        funcion_con_recuperacion()
    except Exception as e:
        print(f"Error final: {e}")
```

## Proyecto Práctico: Sistema de Manejo de Errores para API

Crea un sistema completo para manejar errores en una API:

```python
import json
import logging
from http import HTTPStatus
from typing import Dict, Any, Optional

class ErrorAPI(Exception):
    def __init__(self, mensaje, codigo_http, codigo_error=None, detalles=None):
        super().__init__(mensaje)
        self.codigo_http = codigo_http
        self.codigo_error = codigo_error
        self.detalles = detalles or {}
    
    def to_dict(self):
        return {
            'error': {
                'mensaje': str(self),
                'codigo': self.codigo_error,
                'codigo_http': self.codigo_http,
                'detalles': self.detalles
            }
        }

class ErrorValidacionAPI(ErrorAPI):
    def __init__(self, mensaje, detalles=None):
        super().__init__(mensaje, HTTPStatus.BAD_REQUEST, "VALIDATION_ERROR", detalles)

class ErrorAutorizacionAPI(ErrorAPI):
    def __init__(self, mensaje="No autorizado"):
        super().__init__(mensaje, HTTPStatus.UNAUTHORIZED, "UNAUTHORIZED")

class ErrorRecursoNoEncontrado(ErrorAPI):
    def __init__(self, recurso, identificador):
        mensaje = f"{recurso} con ID {identificador} no encontrado"
        super().__init__(mensaje, HTTPStatus.NOT_FOUND, "NOT_FOUND", 
                        {'recurso': recurso, 'id': identificador})

class ManejadorErroresAPI:
    def __init__(self):
        self.logger = logging.getLogger("api_errores")
        self.logger.setLevel(logging.ERROR)
    
    def manejar_excepcion(self, excepcion, request_info=None):
        if isinstance(excepcion, ErrorAPI):
            # Error conocido de la API
            return self.crear_respuesta_error(excepcion)
        else:
            # Error inesperado
            error_interno = ErrorAPI(
                "Error interno del servidor",
                HTTPStatus.INTERNAL_SERVER_ERROR,
                "INTERNAL_ERROR"
            )
            
            # Log del error inesperado
            self.logger.error(f"Error inesperado: {excepcion}", 
                            exc_info=True, extra={'request_info': request_info})
            
            return self.crear_respuesta_error(error_interno)
    
    def crear_respuesta_error(self, error):
        return {
            'status': 'error',
            'data': error.to_dict(),
            'timestamp': datetime.now().isoformat()
        }

# Simulación de endpoints de API
class APIEndpoint:
    def __init__(self):
        self.manejador_errores = ManejadorErroresAPI()
    
    def obtener_usuario(self, user_id):
        try:
            if not user_id.isdigit():
                raise ErrorValidacionAPI("ID de usuario debe ser numérico", 
                                       {'user_id': user_id})
            
            if int(user_id) > 1000:
                raise ErrorRecursoNoEncontrado("Usuario", user_id)
            
            return {"id": user_id, "nombre": f"Usuario {user_id}"}
            
        except Exception as e:
            request_info = {'endpoint': '/usuarios', 'user_id': user_id}
            return self.manejador_errores.manejar_excepcion(e, request_info)
    
    def crear_usuario(self, datos):
        try:
            if not datos.get('nombre'):
                raise ErrorValidacionAPI("Nombre es requerido", {'datos': datos})
            
            if not datos.get('email') or '@' not in datos['email']:
                raise ErrorValidacionAPI("Email inválido", {'datos': datos})
            
            return {"id": 123, "nombre": datos['nombre'], "email": datos['email']}
            
        except Exception as e:
            request_info = {'endpoint': '/usuarios', 'metodo': 'POST', 'datos': datos}
            return self.manejador_errores.manejar_excepcion(e, request_info)

# Uso de la API
api = APIEndpoint()

# Probar diferentes escenarios
print("=== Obtener usuario válido ===")
resultado = api.obtener_usuario("123")
print(json.dumps(resultado, indent=2))

print("\n=== Obtener usuario con ID inválido ===")
resultado = api.obtener_usuario("abc")
print(json.dumps(resultado, indent=2))

print("\n=== Obtener usuario inexistente ===")
resultado = api.obtener_usuario("9999")
print(json.dumps(resultado, indent=2))

print("\n=== Crear usuario válido ===")
resultado = api.crear_usuario({"nombre": "Juan", "email": "juan@ejemplo.com"})
print(json.dumps(resultado, indent=2))

print("\n=== Crear usuario sin nombre ===")
resultado = api.crear_usuario({"email": "sin_nombre@ejemplo.com"})
print(json.dumps(resultado, indent=2))
```

## Resumen

En esta clase hemos explorado:

1. **Jerarquía de excepciones** y manejo específico por tipo
2. **Excepciones personalizadas** con información contextual
3. **Manejo contextual** usando context managers
4. **Debugging avanzado** con breakpoints y observación de variables
5. **Sistemas de recuperación** automática de errores
6. **Manejo de errores en APIs** con códigos HTTP apropiados

El manejo avanzado de excepciones es crucial para crear aplicaciones robustas. En la siguiente clase exploraremos la Optimización y Rendimiento.

## Navegación

- **Anterior**: [Clase 5: Patrones de Diseño](clase_5_patrones_diseno.md)
- **Siguiente**: [Clase 7: Optimización y Rendimiento](clase_7_optimizacion_rendimiento.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
