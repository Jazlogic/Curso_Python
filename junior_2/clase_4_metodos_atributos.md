# 🔧 Clase 4: Métodos y Atributos

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 3: Constructores y Destructores](clase_3_constructores_destructores.md)
- **➡️ Siguiente**: [Clase 5: Herencia](clase_5_herencia.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender los diferentes tipos de métodos en Python
- Implementar métodos de instancia, clase y estáticos
- Distinguir entre atributos de instancia y de clase
- Usar decoradores `@classmethod` y `@staticmethod`
- Implementar propiedades y getters/setters
- Crear métodos privados y protegidos

---

## 📖 Contenido Teórico

### 1. Tipos de Métodos en Python

Python tiene tres tipos principales de métodos: métodos de instancia, métodos de clase y métodos estáticos.

#### **1.1 Métodos de Instancia**

Los métodos de instancia son los más comunes. Reciben `self` como primer parámetro y pueden acceder a los atributos de la instancia.

```python
class Empleado:
    def __init__(self, nombre, salario, departamento):
        self.nombre = nombre
        self.salario = salario
        self.departamento = departamento
        self.activo = True
    
    def aumentar_salario(self, porcentaje):
        """Método de instancia que modifica el estado del objeto"""
        if porcentaje > 0:
            self.salario *= (1 + porcentaje / 100)
            return f"Salario de {self.nombre} aumentado a ${self.salario:.2f}"
        return "El porcentaje debe ser positivo"
    
    def cambiar_departamento(self, nuevo_departamento):
        """Método de instancia que modifica atributos"""
        departamento_anterior = self.departamento
        self.departamento = nuevo_departamento
        return f"{self.nombre} movido de {departamento_anterior} a {nuevo_departamento}"
    
    def info(self):
        """Método de instancia que accede a atributos"""
        estado = "Activo" if self.activo else "Inactivo"
        return f"{self.nombre} - {self.departamento} - ${self.salario:.2f} - {estado}"

# Crear y usar empleados
emp1 = Empleado("Ana García", 50000, "Desarrollo")
emp2 = Empleado("Carlos López", 60000, "Diseño")

print("=== EMPLEADOS INICIALES ===")
print(emp1.info())
print(emp2.info())

# Usar métodos de instancia
print(f"\n{emp1.aumentar_salario(10)}")
print(f"{emp1.cambiar_departamento('QA')}")
print(f"{emp2.aumentar_salario(5)}")

print("\n=== EMPLEADOS DESPUÉS DE CAMBIOS ===")
print(emp1.info())
print(emp2.info())
```

#### **1.2 Métodos de Clase (`@classmethod`)**

Los métodos de clase reciben la clase como primer parámetro (`cls`) y pueden acceder a atributos de clase.

```python
class Configuracion:
    # Atributos de clase
    tema = "claro"
    idioma = "español"
    debug = False
    contador_configuraciones = 0
    
    def __init__(self, usuario):
        self.usuario = usuario
        self.configuraciones_personales = {}
        Configuracion.contador_configuraciones += 1
    
    @classmethod
    def cambiar_tema_global(cls, nuevo_tema):
        """Método de clase que modifica atributos de clase"""
        temas_validos = ["claro", "oscuro", "auto"]
        if nuevo_tema in temas_validos:
            cls.tema = nuevo_tema
            return f"Tema global cambiado a: {nuevo_tema}"
        return f"Tema '{nuevo_tema}' no válido. Temas disponibles: {', '.join(temas_validos)}"
    
    @classmethod
    def cambiar_idioma_global(cls, nuevo_idioma):
        """Método de clase que modifica atributos de clase"""
        idiomas_validos = ["español", "inglés", "francés"]
        if nuevo_idioma in idiomas_validos:
            cls.idioma = nuevo_idioma
            return f"Idioma global cambiado a: {nuevo_idioma}"
        return f"Idioma '{nuevo_idioma}' no válido. Idiomas disponibles: {', '.join(idiomas_validos)}"
    
    @classmethod
    def estadisticas_globales(cls):
        """Método de clase que accede a atributos de clase"""
        return f"Configuraciones creadas: {cls.contador_configuraciones}\nTema actual: {cls.tema}\nIdioma actual: {cls.idioma}\nDebug: {cls.debug}"
    
    def configuracion_personal(self, clave, valor):
        """Método de instancia que modifica atributos de instancia"""
        self.configuraciones_personales[clave] = valor
        return f"Configuración personal '{clave}' establecida para {self.usuario}"
    
    def info(self):
        """Método de instancia que accede a atributos de instancia y clase"""
        config_personal = ", ".join([f"{k}: {v}" for k, v in self.configuraciones_personales.items()]) if self.configuraciones_personales else "Sin configuraciones personales"
        return f"Usuario: {self.usuario}\nTema: {self.tema}\nIdioma: {self.idioma}\nConfiguraciones personales: {config_personal}"

# Crear configuraciones
config1 = Configuracion("usuario1")
config2 = Configuracion("usuario2")

print("=== CONFIGURACIONES INICIALES ===")
print(config1.info())
print(f"\n{config2.info()}")

# Usar métodos de clase
print(f"\n{Configuracion.cambiar_tema_global('oscuro')}")
print(f"{Configuracion.cambiar_idioma_global('inglés')}")

# Configuraciones personales
config1.configuracion_personal("notificaciones", True)
config2.configuracion_personal("sonido", False)

print("\n=== CONFIGURACIONES DESPUÉS DE CAMBIOS ===")
print(config1.info())
print(f"\n{config2.info()}")

# Estadísticas globales
print(f"\n{Configuracion.estadisticas_globales()}")
```

#### **1.3 Métodos Estáticos (`@staticmethod`)**

Los métodos estáticos no reciben `self` ni `cls`. Son funciones que están dentro de la clase pero no dependen del estado de la instancia o de la clase.

```python
import math
from datetime import datetime

class UtilidadesMatematicas:
    def __init__(self, nombre):
        self.nombre = nombre
        self.operaciones_realizadas = 0
    
    def operacion_instancia(self, a, b):
        """Método de instancia que modifica el estado"""
        self.operaciones_realizadas += 1
        return a + b
    
    @staticmethod
    def factorial(n):
        """Método estático que no depende del estado"""
        if n < 0:
            return "Error: No hay factorial de números negativos"
        if n == 0 or n == 1:
            return 1
        resultado = 1
        for i in range(2, n + 1):
            resultado *= i
        return resultado
    
    @staticmethod
    def es_primo(n):
        """Método estático que no depende del estado"""
        if n < 2:
            return False
        for i in range(2, int(math.sqrt(n)) + 1):
            if n % i == 0:
                return False
        return True
    
    @staticmethod
    def fibonacci(n):
        """Método estático que no depende del estado"""
        if n <= 0:
            return []
        elif n == 1:
            return [0]
        elif n == 2:
            return [0, 1]
        
        secuencia = [0, 1]
        for i in range(2, n):
            siguiente = secuencia[i-1] + secuencia[i-2]
            secuencia.append(siguiente)
        return secuencia
    
    @staticmethod
    def calcular_area_circulo(radio):
        """Método estático que no depende del estado"""
        if radio < 0:
            return "Error: El radio no puede ser negativo"
        return math.pi * radio ** 2
    
    def info(self):
        """Método de instancia que accede al estado"""
        return f"Utilidades Matemáticas '{self.nombre}' - Operaciones realizadas: {self.operaciones_realizadas}"

# Crear instancia
util = UtilidadesMatematicas("Calculadora Principal")

# Usar métodos estáticos (no necesitan instancia)
print("=== MÉTODOS ESTÁTICOS ===")
print(f"Factorial de 5: {UtilidadesMatematicas.factorial(5)}")
print(f"¿7 es primo? {UtilidadesMatematicas.es_primo(7)}")
print(f"¿15 es primo? {UtilidadesMatematicas.es_primo(15)}")
print(f"Fibonacci de 8 términos: {UtilidadesMatematicas.fibonacci(8)}")
print(f"Área de círculo r=4: {UtilidadesMatematicas.calcular_area_circulo(4):.2f}")

# También se pueden llamar desde la instancia
print(f"\n=== DESDE INSTANCIA ===")
print(f"Factorial de 6: {util.factorial(6)}")
print(f"¿13 es primo? {util.es_primo(13)}")

# Usar método de instancia
print(f"\n{util.operacion_instancia(10, 20)}")
print(f"{util.info()}")
```

### 2. Atributos de Instancia vs Atributos de Clase

#### **2.1 Diferencias Clave**

```python
class Producto:
    # Atributos de clase - compartidos por todas las instancias
    categoria_default = "General"
    impuesto = 0.16  # 16%
    contador_productos = 0
    
    def __init__(self, nombre, precio, categoria=None):
        # Atributos de instancia - únicos para cada objeto
        self.nombre = nombre
        self.precio = precio
        self.categoria = categoria or self.categoria_default
        self.activo = True
        self.id_producto = None
        
        # Incrementar contador de clase
        Producto.contador_productos += 1
        self.id_producto = Producto.contador_productos
    
    def calcular_precio_final(self):
        """Método de instancia que usa atributos de instancia y clase"""
        precio_con_impuesto = self.precio * (1 + self.impuesto)
        return f"Precio base: ${self.precio:.2f} | Impuesto: ${self.precio * self.impuesto:.2f} | Total: ${precio_con_impuesto:.2f}"
    
    @classmethod
    def cambiar_impuesto(cls, nuevo_impuesto):
        """Método de clase que modifica atributos de clase"""
        if 0 <= nuevo_impuesto <= 1:
            cls.impuesto = nuevo_impuesto
            return f"Impuesto cambiado a: {nuevo_impuesto * 100}%"
        return "El impuesto debe estar entre 0 y 1"
    
    @classmethod
    def estadisticas(cls):
        """Método de clase que accede a atributos de clase"""
        return f"Total productos: {cls.contador_productos}\nImpuesto actual: {cls.impuesto * 100}%\nCategoría por defecto: {cls.categoria_default}"
    
    def cambiar_categoria(self, nueva_categoria):
        """Método de instancia que modifica atributos de instancia"""
        categoria_anterior = self.categoria
        self.categoria = nueva_categoria
        return f"Producto '{self.nombre}' movido de '{categoria_anterior}' a '{nueva_categoria}'"
    
    def info(self):
        """Método de instancia que muestra información del objeto"""
        return f"ID: {self.id_producto} | {self.nombre} | ${self.precio:.2f} | {self.categoria} | Activo: {self.activo}"

# Crear productos
producto1 = Producto("Laptop", 999.99, "Electrónicos")
producto2 = Producto("Mouse", 29.99)  # Usa categoría por defecto
producto3 = Producto("Teclado", 59.99, "Periféricos")

print("=== PRODUCTOS CREADOS ===")
print(producto1.info())
print(producto2.info())
print(producto3.info())

# Calcular precios con impuesto
print(f"\n=== PRECIOS CON IMPUESTO ===")
print(f"{producto1.nombre}: {producto1.calcular_precio_final()}")
print(f"{producto2.nombre}: {producto2.calcular_precio_final()}")
print(f"{producto3.nombre}: {producto3.calcular_precio_final()}")

# Cambiar impuesto global (afecta a todos)
print(f"\n{Producto.cambiar_impuesto(0.20)}")

# Recalcular precios
print(f"\n=== PRECIOS CON NUEVO IMPUESTO ===")
print(f"{producto1.nombre}: {producto1.calcular_precio_final()}")
print(f"{producto2.nombre}: {producto2.calcular_precio_final()}")

# Cambiar categoría de producto específico
print(f"\n{producto2.cambiar_categoria('Accesorios')}")
print(f"{producto2.info()}")

# Estadísticas globales
print(f"\n{Producto.estadisticas()}")

# Acceder a atributos de clase desde instancias
print(f"\nImpuesto desde producto1: {producto1.impuesto}")
print(f"Impuesto desde producto2: {producto2.impuesto}")
print(f"Impuesto desde clase: {Producto.impuesto}")
```

### 3. Propiedades y Getters/Setters

#### **3.1 Uso de `@property`**

```python
class Persona:
    def __init__(self, nombre, edad):
        self._nombre = nombre  # Atributo "privado"
        self._edad = edad      # Atributo "privado"
    
    @property
    def nombre(self):
        """Getter para el nombre"""
        return self._nombre
    
    @nombre.setter
    def nombre(self, nuevo_nombre):
        """Setter para el nombre con validación"""
        if not isinstance(nuevo_nombre, str) or not nuevo_nombre.strip():
            raise ValueError("El nombre debe ser una cadena no vacía")
        self._nombre = nuevo_nombre.strip()
    
    @property
    def edad(self):
        """Getter para la edad"""
        return self._edad
    
    @edad.setter
    def edad(self, nueva_edad):
        """Setter para la edad con validación"""
        if not isinstance(nueva_edad, int):
            raise ValueError("La edad debe ser un número entero")
        if nueva_edad < 0 or nueva_edad > 150:
            raise ValueError("La edad debe estar entre 0 y 150")
        self._edad = nueva_edad
    
    @property
    def es_mayor_de_edad(self):
        """Propiedad calculada (solo lectura)"""
        return self._edad >= 18
    
    @property
    def categoria_edad(self):
        """Propiedad calculada (solo lectura)"""
        if self._edad < 13:
            return "Niño"
        elif self._edad < 20:
            return "Adolescente"
        elif self._edad < 65:
            return "Adulto"
        else:
            return "Adulto Mayor"
    
    def info(self):
        return f"Nombre: {self._nombre}, Edad: {self._edad}, Mayor de edad: {self.es_mayor_de_edad}, Categoría: {self.categoria_edad}"

# Crear persona
persona = Persona("Ana", 25)

print("=== PERSONA INICIAL ===")
print(persona.info())

# Usar propiedades como atributos normales
print(f"\nNombre: {persona.nombre}")
print(f"Edad: {persona.edad}")
print(f"¿Es mayor de edad? {persona.es_mayor_de_edad}")
print(f"Categoría de edad: {persona.categoria_edad}")

# Cambiar valores usando setters
try:
    persona.nombre = "Ana García"
    persona.edad = 26
    print(f"\n=== DESPUÉS DE CAMBIOS ===")
    print(persona.info())
except ValueError as e:
    print(f"Error: {e}")

# Intentar cambiar valores inválidos
try:
    persona.nombre = ""  # Error: nombre vacío
except ValueError as e:
    print(f"Error al cambiar nombre: {e}")

try:
    persona.edad = 200  # Error: edad inválida
except ValueError as e:
    print(f"Error al cambiar edad: {e}")

# Las propiedades calculadas son de solo lectura
try:
    persona.es_mayor_de_edad = False  # Error: no se puede modificar
except AttributeError as e:
    print(f"Error: {e}")
```

#### **3.2 Propiedades con Lógica Compleja**

```python
class CuentaBancaria:
    def __init__(self, titular, saldo_inicial=0):
        self._titular = titular
        self._saldo = saldo_inicial
        self._activa = True
        self._transacciones = []
    
    @property
    def titular(self):
        return self._titular
    
    @property
    def saldo(self):
        return self._saldo
    
    @property
    def activa(self):
        return self._activa
    
    @property
    def transacciones(self):
        """Retorna una copia de las transacciones (protección)"""
        return self._transacciones.copy()
    
    @property
    def saldo_formateado(self):
        """Propiedad que formatea el saldo"""
        return f"${self._saldo:,.2f}"
    
    @property
    def estadisticas(self):
        """Propiedad que calcula estadísticas"""
        if not self._transacciones:
            return "Sin transacciones"
        
        total_depositos = sum(t['monto'] for t in self._transacciones if t['tipo'] == 'deposito')
        total_retiros = sum(t['monto'] for t in self._transacciones if t['tipo'] == 'retiro')
        
        return {
            'total_transacciones': len(self._transacciones),
            'total_depositos': total_depositos,
            'total_retiros': total_retiros,
            'saldo_actual': self._saldo
        }
    
    def depositar(self, cantidad):
        """Depositar dinero"""
        if cantidad > 0 and self._activa:
            self._saldo += cantidad
            self._transacciones.append({
                'tipo': 'deposito',
                'monto': cantidad,
                'saldo_anterior': self._saldo - cantidad,
                'saldo_nuevo': self._saldo
            })
            return f"Depósito de ${cantidad:.2f}. Nuevo saldo: {self.saldo_formateado}"
        return "Cantidad inválida o cuenta inactiva"
    
    def retirar(self, cantidad):
        """Retirar dinero"""
        if cantidad > 0 and self._activa and cantidad <= self._saldo:
            self._saldo -= cantidad
            self._transacciones.append({
                'tipo': 'retiro',
                'monto': cantidad,
                'saldo_anterior': self._saldo + cantidad,
                'saldo_nuevo': self._saldo
            })
            return f"Retiro de ${cantidad:.2f}. Nuevo saldo: {self.saldo_formateado}"
        return "Cantidad inválida, cuenta inactiva o saldo insuficiente"
    
    def desactivar(self):
        """Desactivar cuenta"""
        if self._activa:
            self._activa = False
            return f"Cuenta de {self._titular} desactivada"
        return "La cuenta ya está desactivada"
    
    def activar(self):
        """Activar cuenta"""
        if not self._activa:
            self._activa = True
            return f"Cuenta de {self._titular} activada"
        return "La cuenta ya está activa"
    
    def info(self):
        estado = "Activa" if self._activa else "Inactiva"
        return f"Titular: {self._titular} | Saldo: {self.saldo_formateado} | Estado: {estate} | Transacciones: {len(self._transacciones)}"

# Crear y usar cuenta
cuenta = CuentaBancaria("Juan Pérez", 1000)

print("=== CUENTA INICIAL ===")
print(cuenta.info())

# Realizar transacciones
print(f"\n{cuenta.depositar(500)}")
print(f"{cuenta.retirar(200)}")
print(f"{cuenta.depositar(1000)}")
print(f"{cuenta.retirar(300)}")

# Mostrar información actualizada
print(f"\n=== DESPUÉS DE TRANSACCIONES ===")
print(cuenta.info())

# Usar propiedades
print(f"\n=== PROPIEDADES ===")
print(f"Saldo formateado: {cuenta.saldo_formateado}")
print(f"Estadísticas: {cuenta.estadisticas}")
print(f"Transacciones: {cuenta.transacciones}")

# Desactivar cuenta
print(f"\n{cuenta.desactivar()}")
print(f"Estado: {cuenta.activa}")

# Intentar transacción en cuenta inactiva
print(f"{cuenta.depositar(100)}")  # No funcionará
```

### 4. Métodos Privados y Protegidos

#### **4.1 Convenciones de Nomenclatura**

```python
class SistemaSeguro:
    def __init__(self, nombre):
        self.nombre = nombre
        self._configuracion_interna = {}  # Atributo protegido
        self.__clave_maestra = "clave_secreta_123"  # Atributo privado
        self._inicializar_sistema()
    
    def _inicializar_sistema(self):
        """Método protegido - solo para uso interno de la clase"""
        self._configuracion_interna = {
            'nivel_seguridad': 'alto',
            'timeout_sesion': 3600,
            'max_intentos': 3
        }
        print(f"Sistema '{self.nombre}' inicializado")
    
    def __validar_clave(self, clave):
        """Método privado - solo para uso interno de la clase"""
        return clave == self.__clave_maestra
    
    def __generar_token(self, usuario):
        """Método privado - solo para uso interno de la clase"""
        import hashlib
        import time
        timestamp = str(int(time.time()))
        return hashlib.md5(f"{usuario}{timestamp}{self.__clave_maestra}".encode()).hexdigest()
    
    def autenticar(self, usuario, clave):
        """Método público que usa métodos privados"""
        if self.__validar_clave(clave):
            token = self.__generar_token(usuario)
            return f"Usuario '{usuario}' autenticado. Token: {token}"
        return "Autenticación fallida"
    
    def cambiar_configuracion(self, clave, valor):
        """Método público que modifica atributos protegidos"""
        if clave in self._configuracion_interna:
            valor_anterior = self._configuracion_interna[clave]
            self._configuracion_interna[clave] = valor
            return f"Configuración '{clave}' cambiada de '{valor_anterior}' a '{valor}'"
        return f"Clave de configuración '{clave}' no encontrada"
    
    def obtener_configuracion(self, clave):
        """Método público que accede a atributos protegidos"""
        return self._configuracion_interna.get(clave, "Clave no encontrada")
    
    def info(self):
        """Método público que muestra información del sistema"""
        config_str = ", ".join([f"{k}: {v}" for k, v in self._configuracion_interna.items()])
        return f"Sistema: {self.nombre}\nConfiguración: {config_str}"

# Crear sistema
sistema = SistemaSeguro("Sistema Principal")

print("=== SISTEMA CREADO ===")
print(sistema.info())

# Usar métodos públicos
print(f"\n{sistema.autenticar('admin', 'clave_secreta_123')}")
print(f"{sistema.autenticar('admin', 'clave_incorrecta')}")

# Cambiar configuración
print(f"\n{sistema.cambiar_configuracion('nivel_seguridad', 'máximo')}")
print(f"{sistema.cambiar_configuracion('timeout_sesion', 7200)}")

# Obtener configuración
print(f"\nNivel de seguridad: {sistema.obtener_configuracion('nivel_seguridad')}")
print(f"Timeout de sesión: {sistema.obtener_configuracion('timeout_sesion')}")

# Mostrar información actualizada
print(f"\n=== DESPUÉS DE CAMBIOS ===")
print(sistema.info())

# Intentar acceder a métodos privados (no funcionará)
try:
    sistema.__validar_clave("test")
except AttributeError as e:
    print(f"\nError al acceder a método privado: {e}")

# Intentar acceder a atributos privados (no funcionará)
try:
    print(sistema.__clave_maestra)
except AttributeError as e:
    print(f"Error al acceder a atributo privado: {e}")
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Clase Calculadora con Diferentes Tipos de Métodos**

Crea una clase `Calculadora` que implemente:

```python
class Calculadora:
    # Atributos de clase
    historial_global = []
    operaciones_disponibles = ['suma', 'resta', 'multiplicacion', 'division']
    
    def __init__(self, nombre):
        # Constructor
        pass
    
    # Métodos de instancia
    def sumar(self, a, b):
        # Implementar suma
        pass
    
    def restar(self, a, b):
        # Implementar resta
        pass
    
    # Métodos de clase
    @classmethod
    def cambiar_operaciones(cls, nuevas_operaciones):
        # Cambiar operaciones disponibles
        pass
    
    @classmethod
    def estadisticas_globales(cls):
        # Mostrar estadísticas globales
        pass
    
    # Métodos estáticos
    @staticmethod
    def validar_numeros(a, b):
        # Validar que sean números
        pass
    
    @staticmethod
    def formatear_resultado(resultado):
        # Formatear resultado
        pass

# Probar todos los tipos de métodos
calc1 = Calculadora("Calculadora 1")
calc2 = Calculadora("Calculadora 2")

print(calc1.sumar(10, 5))
print(calc2.restar(20, 8))

Calculadora.cambiar_operaciones(['suma', 'resta', 'potencia'])
print(Calculadora.estadisticas_globales())
```

### **Ejercicio 2: Clase Usuario con Propiedades**

Implementa una clase `Usuario` con propiedades:

```python
class Usuario:
    def __init__(self, username, email, edad):
        # Constructor
        pass
    
    @property
    def username(self):
        # Getter para username
        pass
    
    @username.setter
    def username(self, nuevo_username):
        # Setter con validación
        pass
    
    @property
    def email(self):
        # Getter para email
        pass
    
    @email.setter
    def email(self, nuevo_email):
        # Setter con validación de formato
        pass
    
    @property
    def edad(self):
        # Getter para edad
        pass
    
    @edad.setter
    def edad(self, nueva_edad):
        # Setter con validación de rango
        pass
    
    @property
    def es_mayor_de_edad(self):
        # Propiedad calculada
        pass
    
    @property
    def categoria_usuario(self):
        # Propiedad calculada basada en edad
        pass

# Probar propiedades
usuario = Usuario("juan123", "juan@email.com", 25)
print(f"Username: {usuario.username}")
print(f"¿Es mayor de edad? {usuario.es_mayor_de_edad}")
print(f"Categoría: {usuario.categoria_usuario}")

usuario.username = "juan_actualizado"
usuario.edad = 30
print(f"Nuevo username: {usuario.username}")
print(f"Nueva edad: {usuario.edad}")
```

### **Ejercicio 3: Clase Banco con Métodos Privados y Protegidos**

Crea una clase `Banco` que implemente:

```python
class Banco:
    def __init__(self, nombre):
        # Constructor
        pass
    
    def _validar_cuenta(self, numero_cuenta):
        # Método protegido para validar cuenta
        pass
    
    def __generar_numero_cuenta(self):
        # Método privado para generar número
        pass
    
    def __validar_transaccion(self, monto):
        # Método privado para validar transacción
        pass
    
    def abrir_cuenta(self, titular, saldo_inicial=0):
        # Método público que usa métodos privados
        pass
    
    def realizar_transaccion(self, numero_cuenta, monto, tipo):
        # Método público que usa métodos privados y protegidos
        pass

# Implementar y probar el sistema
banco = Banco("Mi Banco")
cuenta1 = banco.abrir_cuenta("Ana", 1000)
cuenta2 = banco.abrir_cuenta("Carlos", 500)

banco.realizar_transaccion(cuenta1, 200, "deposito")
banco.realizar_transaccion(cuenta2, 100, "retiro")
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Biblioteca con Diferentes Tipos de Métodos**

Crea un sistema que implemente:

```python
class Libro:
    def __init__(self, titulo, autor, isbn):
        # Constructor
        pass
    
    @property
    def disponible(self):
        # Propiedad para disponibilidad
        pass
    
    @property
    def estado(self):
        # Propiedad calculada
        pass

class Biblioteca:
    # Atributos de clase
    total_libros = 0
    total_prestamos = 0
    
    def __init__(self, nombre):
        # Constructor
        pass
    
    # Métodos de instancia
    def agregar_libro(self, libro):
        # Agregar libro
        pass
    
    def prestar_libro(self, isbn, usuario):
        # Prestar libro
        pass
    
    # Métodos de clase
    @classmethod
    def estadisticas_globales(cls):
        # Estadísticas globales
        pass
    
    # Métodos estáticos
    @staticmethod
    def validar_isbn(isbn):
        # Validar formato ISBN
        pass
    
    @staticmethod
    def formatear_fecha(fecha):
        # Formatear fecha
        pass

# Implementar y probar el sistema completo
```

---

## 🔍 Casos de Uso Real

### **1. Frameworks Web**
```python
class ModeloUsuario:
    def __init__(self, nombre, email):
        self._nombre = nombre
        self._email = email
    
    @property
    def nombre(self):
        return self._nombre
    
    @nombre.setter
    def nombre(self, valor):
        if not valor.strip():
            raise ValueError("Nombre no puede estar vacío")
        self._nombre = valor.strip()
    
    @classmethod
    def desde_dict(cls, datos):
        return cls(datos['nombre'], datos['email'])
    
    @staticmethod
    def validar_email(email):
        return '@' in email and '.' in email
```

### **2. APIs y Servicios**
```python
class ServicioAPI:
    def __init__(self, api_key):
        self._api_key = api_key
        self._conexion = None
    
    def _establecer_conexion(self):
        # Método protegido
        pass
    
    def __validar_respuesta(self, respuesta):
        # Método privado
        pass
    
    @classmethod
    def crear_desde_config(cls, config):
        return cls(config['api_key'])
    
    @staticmethod
    def formatear_url(base_url, endpoint):
        return f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
```

---

## 📚 Recursos Adicionales

- [Python Properties](https://docs.python.org/3/library/functions.html#property)
- [Python Class Methods](https://docs.python.org/3/library/functions.html#classmethod)
- [Python Static Methods](https://docs.python.org/3/library/functions.html#staticmethod)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ Los métodos de instancia reciben `self` y operan sobre el objeto
- ✅ Los métodos de clase reciben `cls` y operan sobre la clase
- ✅ Los métodos estáticos no reciben `self` ni `cls`
- ✅ `@property` permite usar métodos como atributos
- ✅ Los atributos de instancia son únicos para cada objeto
- ✅ Los atributos de clase son compartidos por todas las instancias

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre herencia

---

## 🚀 Siguiente Clase

En la **Clase 5: Herencia**, aprenderás:
- Concepto de herencia en POO
- Herencia simple y múltiple
- Método `super()` para llamar métodos de la clase padre
- Sobrescritura de métodos
- Jerarquía de clases

---

**¡Excelente trabajo! Has dominado métodos y atributos! 🎉🔧**
