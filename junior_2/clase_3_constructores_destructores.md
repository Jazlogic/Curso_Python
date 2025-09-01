# 🔧 Clase 3: Constructores y Destructores

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 2: Clases y Objetos](clase_2_clases_objetos.md)
- **➡️ Siguiente**: [Clase 4: Métodos y Atributos](clase_4_metodos_atributos.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender el método `__init__` en detalle
- Implementar constructores con parámetros por defecto
- Entender el método `__del__` y gestión del ciclo de vida
- Crear múltiples constructores usando métodos de clase
- Implementar validación en constructores
- Gestionar recursos y limpieza de objetos

---

## 📖 Contenido Teórico

### 1. El Constructor `__init__`

El método `__init__` es el **constructor** de la clase. Se ejecuta automáticamente cuando se crea una nueva instancia de la clase.

#### **1.1 Constructor Básico**

```python
class Persona:
    def __init__(self, nombre, edad):
        """Constructor de la clase Persona"""
        self.nombre = nombre
        self.edad = edad
        print(f"Persona {nombre} creada con edad {edad}")

# Crear instancia - se ejecuta __init__ automáticamente
persona1 = Persona("Ana", 25)  # Imprime: Persona Ana creada con edad 25
persona2 = Persona("Carlos", 30)  # Imprime: Persona Carlos creada con edad 30

print(f"Nombre: {persona1.nombre}, Edad: {persona1.edad}")
print(f"Nombre: {persona2.nombre}, Edad: {persona2.edad}")
```

#### **1.2 Constructor con Parámetros por Defecto**

```python
class Producto:
    def __init__(self, nombre, precio, stock=0, categoria="General"):
        """Constructor con parámetros por defecto"""
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria
        self.activo = True
        self.fecha_creacion = "2024-01-01"  # Valor por defecto
        
        print(f"Producto '{nombre}' creado en categoría '{categoria}'")
    
    def info(self):
        return f"{self.nombre} - ${self.precio} - Stock: {self.stock} - {self.categoria}"

# Crear productos con diferentes parámetros
producto1 = Producto("Laptop", 999.99)  # Solo nombre y precio
producto2 = Producto("Mouse", 29.99, 50)  # Con stock
producto3 = Producto("Teclado", 59.99, 25, "Periféricos")  # Todos los parámetros

print(producto1.info())
print(producto2.info())
print(producto3.info())
```

#### **1.3 Constructor con Validación**

```python
class CuentaBancaria:
    def __init__(self, titular, saldo_inicial=0):
        """Constructor con validación de datos"""
        # Validar que el titular sea una cadena no vacía
        if not isinstance(titular, str) or not titular.strip():
            raise ValueError("El titular debe ser una cadena no vacía")
        
        # Validar que el saldo inicial sea un número
        if not isinstance(saldo_inicial, (int, float)):
            raise ValueError("El saldo inicial debe ser un número")
        
        # Validar que el saldo inicial no sea negativo
        if saldo_inicial < 0:
            raise ValueError("El saldo inicial no puede ser negativo")
        
        # Asignar valores validados
        self.titular = titular.strip()
        self.saldo = saldo_inicial
        self.numero_cuenta = f"CU{id(self) % 10000:04d}"
        self.activa = True
        
        print(f"Cuenta bancaria creada para {self.titular} con saldo ${self.saldo}")
    
    def depositar(self, cantidad):
        """Depositar dinero en la cuenta"""
        if cantidad > 0:
            self.saldo += cantidad
            return f"Depósito de ${cantidad}. Nuevo saldo: ${self.saldo}"
        return "La cantidad debe ser positiva"
    
    def info(self):
        return f"Cuenta {self.numero_cuenta}: {self.titular} - Saldo: ${self.saldo}"

# Crear cuentas válidas
try:
    cuenta1 = CuentaBancaria("Ana García", 1000)
    cuenta2 = CuentaBancaria("Carlos López", 500)
    
    print(cuenta1.info())
    print(cuenta2.info())
    
    # Probar depósitos
    print(cuenta1.depositar(200))
    print(cuenta2.depositar(100))
    
except ValueError as e:
    print(f"Error al crear cuenta: {e}")

# Intentar crear cuenta inválida
try:
    cuenta_invalida = CuentaBancaria("", -100)
except ValueError as e:
    print(f"Error al crear cuenta inválida: {e}")
```

### 2. Múltiples Constructores

Python no soporta múltiples constructores directamente, pero podemos simularlos usando métodos de clase.

#### **2.1 Métodos de Clase como Constructores Alternativos**

```python
from datetime import datetime

class Evento:
    def __init__(self, titulo, fecha, ubicacion, descripcion=""):
        """Constructor principal"""
        self.titulo = titulo
        self.fecha = fecha
        self.ubicacion = ubicacion
        self.descripcion = descripcion
        self.activo = True
        self.participantes = []
    
    @classmethod
    def evento_hoy(cls, titulo, ubicacion, descripcion=""):
        """Constructor alternativo: evento para hoy"""
        fecha_hoy = datetime.now().date()
        return cls(titulo, fecha_hoy, ubicacion, descripcion)
    
    @classmethod
    def evento_mañana(cls, titulo, ubicacion, descripcion=""):
        """Constructor alternativo: evento para mañana"""
        from datetime import timedelta
        fecha_mañana = datetime.now().date() + timedelta(days=1)
        return cls(titulo, fecha_mañana, ubicacion, descripcion)
    
    @classmethod
    def evento_semana(cls, titulo, ubicacion, descripcion=""):
        """Constructor alternativo: evento para la próxima semana"""
        from datetime import timedelta
        fecha_semana = datetime.now().date() + timedelta(weeks=1)
        return cls(titulo, fecha_semana, ubicacion, descripcion)
    
    def agregar_participante(self, nombre):
        """Agregar participante al evento"""
        if nombre not in self.participantes:
            self.participantes.append(nombre)
            return f"Participante '{nombre}' agregado al evento '{self.titulo}'"
        return f"'{nombre}' ya está en la lista de participantes"
    
    def info(self):
        participantes_str = ", ".join(self.participantes) if self.participantes else "Sin participantes"
        return f"Evento: {self.titulo}\nFecha: {self.fecha}\nUbicación: {self.ubicacion}\nDescripción: {self.descripcion}\nParticipantes: {participantes_str}"

# Crear eventos usando diferentes constructores
evento1 = Evento("Reunión de Equipo", datetime(2024, 2, 15).date(), "Oficina Principal", "Reunión semanal del equipo")
evento2 = Evento.evento_hoy("Almuerzo de Negocios", "Restaurante Central", "Almuerzo con cliente importante")
evento3 = Evento.evento_mañana("Presentación", "Sala de Conferencias", "Presentación del proyecto")
evento4 = Evento.evento_semana("Workshop", "Auditorio", "Workshop de Python avanzado")

# Agregar participantes
evento1.agregar_participante("Ana")
evento1.agregar_participante("Carlos")
evento2.agregar_participante("María")
evento3.agregar_participante("Juan")

# Mostrar información de eventos
print("=== EVENTOS CREADOS ===")
print(f"\n{evento1.info()}")
print(f"\n{evento2.info()}")
print(f"\n{evento3.info()}")
print(f"\n{evento4.info()}")
```

#### **2.2 Constructor con Factory Method**

```python
class Configuracion:
    def __init__(self, tema, idioma, debug=False):
        """Constructor principal"""
        self.tema = tema
        self.idioma = idioma
        self.debug = debug
        self.fecha_creacion = datetime.now()
    
    @classmethod
    def configuracion_desarrollo(cls):
        """Configuración para desarrollo"""
        return cls("oscuro", "español", True)
    
    @classmethod
    def configuracion_produccion(cls):
        """Configuración para producción"""
        return cls("claro", "español", False)
    
    @classmethod
    def configuracion_internacional(cls):
        """Configuración internacional"""
        return cls("claro", "inglés", False)
    
    @classmethod
    def configuracion_personalizada(cls, tema, idioma, debug=False):
        """Configuración personalizada con validación"""
        temas_validos = ["claro", "oscuro", "auto"]
        idiomas_validos = ["español", "inglés", "francés", "alemán"]
        
        if tema not in temas_validos:
            raise ValueError(f"Tema '{tema}' no válido. Temas disponibles: {', '.join(temas_validos)}")
        
        if idioma not in idiomas_validos:
            raise ValueError(f"Idioma '{idioma}' no válido. Idiomas disponibles: {', '.join(idiomas_validos)}")
        
        return cls(tema, idioma, debug)
    
    def info(self):
        return f"Tema: {self.tema} | Idioma: {self.idioma} | Debug: {self.debug} | Creado: {self.fecha_creacion.strftime('%Y-%m-%d %H:%M')}"

# Crear configuraciones usando diferentes métodos
config_dev = Configuracion.configuracion_desarrollo()
config_prod = Configuracion.configuracion_produccion()
config_int = Configuracion.configuracion_internacional()

print("=== CONFIGURACIONES PREDEFINIDAS ===")
print(f"Desarrollo: {config_dev.info()}")
print(f"Producción: {config_prod.info()}")
print(f"Internacional: {config_int.info()}")

# Crear configuración personalizada
try:
    config_personal = Configuracion.configuracion_personalizada("oscuro", "francés", True)
    print(f"\nPersonalizada: {config_personal.info()}")
except ValueError as e:
    print(f"Error en configuración personalizada: {e}")

# Intentar crear configuración inválida
try:
    config_invalida = Configuracion.configuracion_personalizada("rojo", "chino")
except ValueError as e:
    print(f"Error en configuración inválida: {e}")
```

### 3. El Destructor `__del__`

El método `__del__` es el **destructor** de la clase. Se ejecuta cuando el objeto es eliminado de la memoria.

#### **3.1 Destructor Básico**

```python
class Recurso:
    def __init__(self, nombre):
        """Constructor"""
        self.nombre = nombre
        self.activo = True
        print(f"Recurso '{nombre}' creado y activado")
    
    def usar(self):
        """Usar el recurso"""
        if self.activo:
            print(f"Usando recurso '{self.nombre}'")
            return True
        return False
    
    def desactivar(self):
        """Desactivar el recurso"""
        self.activo = False
        print(f"Recurso '{self.nombre}' desactivado")
    
    def __del__(self):
        """Destructor - se ejecuta cuando el objeto se elimina"""
        print(f"Recurso '{self.nombre}' siendo eliminado de la memoria")
        # Aquí se pueden liberar recursos del sistema

# Crear y usar recursos
print("=== CREANDO RECURSOS ===")
recurso1 = Recurso("Base de Datos")
recurso2 = Recurso("Archivo de Log")

# Usar recursos
recurso1.usar()
recurso2.usar()

# Desactivar recursos
recurso1.desactivar()
recurso2.desactivar()

print("\n=== FINALIZANDO PROGRAMA ===")
# Los destructores se ejecutarán automáticamente al final del programa
```

#### **3.2 Gestión de Recursos con Context Manager**

```python
class Archivo:
    def __init__(self, nombre, modo="r"):
        """Constructor del archivo"""
        self.nombre = nombre
        self.modo = modo
        self.archivo = None
        print(f"Archivo '{nombre}' preparado en modo '{modo}'")
    
    def abrir(self):
        """Abrir el archivo"""
        try:
            self.archivo = open(self.nombre, self.modo)
            print(f"Archivo '{self.nombre}' abierto exitosamente")
            return True
        except FileNotFoundError:
            print(f"Error: No se encontró el archivo '{self.nombre}'")
            return False
    
    def escribir(self, contenido):
        """Escribir contenido en el archivo"""
        if self.archivo and 'w' in self.modo:
            self.archivo.write(contenido)
            print(f"Contenido escrito en '{self.nombre}'")
        else:
            print(f"No se puede escribir en '{self.nombre}'")
    
    def leer(self):
        """Leer contenido del archivo"""
        if self.archivo and 'r' in self.modo:
            contenido = self.archivo.read()
            print(f"Contenido leído de '{self.nombre}': {contenido}")
            return contenido
        else:
            print(f"No se puede leer de '{self.nombre}'")
            return None
    
    def cerrar(self):
        """Cerrar el archivo"""
        if self.archivo:
            self.archivo.close()
            self.archivo = None
            print(f"Archivo '{self.nombre}' cerrado")
    
    def __enter__(self):
        """Método para context manager (with statement)"""
        self.abrir()
        return self
    
    def __exit__(self, tipo_excepcion, valor_excepcion, traceback):
        """Método para context manager (with statement)"""
        self.cerrar()
        if tipo_excepcion:
            print(f"Error en archivo '{self.nombre}': {valor_excepcion}")
        return False  # No suprimir excepciones
    
    def __del__(self):
        """Destructor - asegurar que el archivo se cierre"""
        if self.archivo:
            print(f"Cerrando archivo '{self.nombre}' en destructor")
            self.archivo.close()

# Usar archivo con context manager (recomendado)
print("=== USANDO CONTEXT MANAGER ===")
try:
    with Archivo("test.txt", "w") as archivo:
        archivo.escribir("Hola, este es un archivo de prueba")
    
    with Archivo("test.txt", "r") as archivo:
        contenido = archivo.leer()
        
except Exception as e:
    print(f"Error: {e}")

# Usar archivo manualmente (menos recomendado)
print("\n=== USO MANUAL ===")
archivo_manual = Archivo("manual.txt", "w")
if archivo_manual.abrir():
    archivo_manual.escribir("Archivo creado manualmente")
    archivo_manual.cerrar()

# El destructor se ejecutará automáticamente
```

### 4. Inicialización Compleja

#### **4.1 Constructor con Inicialización Lazy**

```python
import time

class BaseDatos:
    def __init__(self, host, puerto, usuario, password):
        """Constructor con parámetros de conexión"""
        self.host = host
        self.puerto = puerto
        self.usuario = usuario
        self.password = password
        self.conexion = None
        self.conectado = False
        print(f"Base de datos configurada para {host}:{puerto}")
    
    def conectar(self):
        """Conectar a la base de datos (simulado)"""
        if not self.conectado:
            print(f"Conectando a {self.host}:{puerto}...")
            time.sleep(1)  # Simular tiempo de conexión
            self.conexion = f"Conexión_{self.host}_{self.puerto}"
            self.conectado = True
            print(f"Conectado exitosamente a {self.host}:{puerto}")
        return self.conectado
    
    def desconectar(self):
        """Desconectar de la base de datos"""
        if self.conectado:
            print(f"Desconectando de {self.host}:{puerto}...")
            self.conexion = None
            self.conectado = False
            print(f"Desconectado de {self.host}:{puerto}")
    
    def ejecutar_query(self, query):
        """Ejecutar query en la base de datos"""
        if not self.conectado:
            print("Conectando automáticamente...")
            self.conectar()
        
        print(f"Ejecutando query: {query}")
        return f"Resultado de: {query}"
    
    def __del__(self):
        """Destructor - asegurar desconexión"""
        if self.conectado:
            print(f"Desconectando automáticamente de {self.host}:{puerto}")
            self.desconectar()

# Crear y usar base de datos
print("=== BASE DE DATOS ===")
db = BaseDatos("localhost", 5432, "admin", "password123")

# Ejecutar queries (conexión automática)
resultado1 = db.ejecutar_query("SELECT * FROM usuarios")
resultado2 = db.ejecutar_query("SELECT COUNT(*) FROM productos")

print(f"Query 1: {resultado1}")
print(f"Query 2: {resultado2}")

# Desconectar manualmente
db.desconectar()

print("=== FINALIZANDO ===")
# El destructor se ejecutará automáticamente
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Constructor con Validación**

Crea una clase `Empleado` con constructor que valide:

```python
class Empleado:
    def __init__(self, nombre, edad, salario, departamento):
        # Implementar validaciones:
        # - nombre: string no vacío
        # - edad: entre 18 y 65
        # - salario: número positivo
        # - departamento: string no vacío
        pass
    
    def aumentar_salario(self, porcentaje):
        # Aumentar salario
        pass
    
    def info(self):
        # Mostrar información
        pass

# Probar validaciones
try:
    emp1 = Empleado("Ana", 25, 50000, "Desarrollo")
    emp2 = Empleado("", 30, 60000, "Diseño")  # Error: nombre vacío
except ValueError as e:
    print(f"Error: {e}")

try:
    emp3 = Empleado("Carlos", 16, 40000, "Marketing")  # Error: edad inválida
except ValueError as e:
    print(f"Error: {e}")
```

### **Ejercicio 2: Múltiples Constructores**

Implementa una clase `Fecha` con constructores alternativos:

```python
from datetime import datetime, timedelta

class Fecha:
    def __init__(self, año, mes, dia):
        # Constructor principal
        pass
    
    @classmethod
    def hoy(cls):
        # Constructor: fecha de hoy
        pass
    
    @classmethod
    def mañana(cls):
        # Constructor: fecha de mañana
        pass
    
    @classmethod
    def desde_string(cls, fecha_str):
        # Constructor: desde string "YYYY-MM-DD"
        pass
    
    def formatear(self, formato="%d/%m/%Y"):
        # Formatear fecha
        pass

# Probar constructores
fecha1 = Fecha(2024, 1, 15)
fecha2 = Fecha.hoy()
fecha3 = Fecha.mañana()
fecha4 = Fecha.desde_string("2024-12-25")

print(f"Fecha específica: {fecha1.formatear()}")
print(f"Hoy: {fecha2.formatear()}")
print(f"Mañana: {fecha3.formatear()}")
print(f"Navidad: {fecha4.formatear()}")
```

### **Ejercicio 3: Gestión de Recursos**

Crea una clase `ConexionRed` con gestión de recursos:

```python
class ConexionRed:
    def __init__(self, host, puerto):
        # Constructor
        pass
    
    def conectar(self):
        # Conectar
        pass
    
    def enviar_datos(self, datos):
        # Enviar datos
        pass
    
    def recibir_datos(self):
        # Recibir datos
        pass
    
    def desconectar(self):
        # Desconectar
        pass
    
    def __enter__(self):
        # Context manager
        pass
    
    def __exit__(self, tipo, valor, traceback):
        # Context manager
        pass
    
    def __del__(self):
        # Destructor
        pass

# Probar con context manager
with ConexionRed("192.168.1.1", 8080) as conexion:
    conexion.enviar_datos("Hola servidor")
    respuesta = conexion.recibir_datos()
    print(f"Respuesta: {respuesta}")
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Archivos con Constructores**

Crea un sistema que implemente:

```python
class Archivo:
    def __init__(self, ruta, modo="r"):
        # Constructor principal con validación
        pass
    
    @classmethod
    def crear_temporal(cls, contenido=""):
        # Constructor: archivo temporal
        pass
    
    @classmethod
    def desde_bytes(cls, datos, nombre="archivo"):
        # Constructor: desde datos binarios
        pass
    
    def leer(self):
        # Leer archivo
        pass
    
    def escribir(self, contenido):
        # Escribir archivo
        pass
    
    def __del__(self):
        # Destructor para limpieza
        pass

class GestorArchivos:
    def __init__(self, directorio_base):
        # Constructor
        pass
    
    def listar_archivos(self):
        # Listar archivos
        pass
    
    def buscar_por_extension(self, extension):
        # Buscar por extensión
        pass

# Implementar y probar el sistema
```

---

## 🔍 Casos de Uso Real

### **1. Conexiones de Base de Datos**
```python
class ConexionDB:
    def __init__(self, host, puerto, usuario, password):
        self.host = host
        self.puerto = puerto
        self.usuario = usuario
        self.password = password
        self.conexion = None
    
    def conectar(self):
        # Lógica de conexión
        pass
    
    def __del__(self):
        if self.conexion:
            self.conexion.close()
```

### **2. Archivos y Recursos del Sistema**
```python
class ArchivoConfiguracion:
    def __init__(self, ruta):
        self.ruta = ruta
        self.contenido = None
    
    def cargar(self):
        # Cargar archivo
        pass
    
    def __del__(self):
        # Limpiar recursos
        pass
```

---

## 📚 Recursos Adicionales

- [Python Special Methods](https://docs.python.org/3/reference/datamodel.html#special-method-names)
- [Python Context Managers](https://docs.python.org/3/reference/datamodel.html#context-managers)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ `__init__` es el constructor que se ejecuta al crear objetos
- ✅ Los parámetros por defecto permiten flexibilidad en la creación
- ✅ La validación en constructores asegura objetos válidos
- ✅ Los métodos de clase permiten constructores alternativos
- ✅ `__del__` es el destructor para limpieza de recursos
- ✅ Los context managers (`__enter__`, `__exit__`) son mejores que destructores

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre métodos y atributos

---

## 🚀 Siguiente Clase

En la **Clase 4: Métodos y Atributos**, aprenderás:
- Métodos de instancia, clase y estáticos
- Atributos de instancia vs atributos de clase
- Decoradores `@classmethod` y `@staticmethod`
- Propiedades y getters/setters
- Métodos privados y protegidos

---

**¡Excelente trabajo! Has dominado constructores y destructores! 🎉🔧**
