# 🔒 Clase 7: Encapsulación

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 6: Polimorfismo](clase_6_polimorfismo.md)
- **➡️ Siguiente**: [Clase 8: Métodos Especiales](clase_8_metodos_especiales.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender el concepto de encapsulación en POO
- Implementar atributos privados y protegidos
- Usar getters y setters
- Implementar propiedades en Python
- Controlar el acceso a métodos y atributos

---

## 📖 Contenido Teórico

### 1. Concepto de Encapsulación

La **encapsulación** es el principio de ocultar los detalles internos de implementación y proporcionar una interfaz controlada para acceder a los datos.

#### **1.1 Atributos Privados y Protegidos**

```python
class CuentaBancaria:
    def __init__(self, titular, saldo_inicial=0):
        self._titular = titular          # Atributo protegido
        self.__saldo = saldo_inicial     # Atributo privado
        self.__pin = "1234"              # Atributo privado
        self._activa = True              # Atributo protegido
    
    def depositar(self, cantidad, pin):
        if self.__verificar_pin(pin):
            if cantidad > 0:
                self.__saldo += cantidad
                return f"Depósito exitoso. Nuevo saldo: ${self.__saldo:.2f}"
            return "La cantidad debe ser positiva"
        return "PIN incorrecto"
    
    def retirar(self, cantidad, pin):
        if self.__verificar_pin(pin):
            if cantidad > 0 and cantidad <= self.__saldo:
                self.__saldo -= cantidad
                return f"Retiro exitoso. Nuevo saldo: ${self.__saldo:.2f}"
            return "Cantidad inválida o saldo insuficiente"
        return "PIN incorrecto"
    
    def __verificar_pin(self, pin):
        """Método privado para verificar PIN"""
        return pin == self.__pin
    
    def cambiar_pin(self, pin_actual, nuevo_pin):
        if self.__verificar_pin(pin_actual):
            self.__pin = nuevo_pin
            return "PIN cambiado exitosamente"
        return "PIN actual incorrecto"
    
    @property
    def saldo(self):
        """Propiedad de solo lectura para el saldo"""
        return self.__saldo
    
    @property
    def titular(self):
        """Propiedad de solo lectura para el titular"""
        return self._titular
    
    @property
    def activa(self):
        """Propiedad para el estado de la cuenta"""
        return self._activa
    
    @activa.setter
    def activa(self, valor):
        """Setter para activar/desactivar cuenta"""
        if isinstance(valor, bool):
            self._activa = valor
            return f"Cuenta {'activada' if valor else 'desactivada'}"
        return "El valor debe ser True o False"

# Crear cuenta
cuenta = CuentaBancaria("Ana García", 1000)

print("=== OPERACIONES BÁSICAS ===")
print(cuenta.depositar(500, "1234"))
print(cuenta.retirar(200, "1234"))

# Acceder a propiedades
print(f"\nSaldo actual: ${cuenta.saldo:.2f}")
print(f"Titular: {cuenta.titular}")
print(f"Estado: {'Activa' if cuenta.activa else 'Inactiva'}")

# Cambiar PIN
print(f"\n{cuenta.cambiar_pin('1234', '5678')}")

# Intentar acceder a atributos privados (fallará)
try:
    print(cuenta.__saldo)
except AttributeError as e:
    print(f"Error al acceder a atributo privado: {e}")

# Desactivar cuenta
print(f"\n{cuenta.activa = False}")
```

### 2. Getters y Setters Tradicionales

```python
class Empleado:
    def __init__(self, nombre, salario):
        self._nombre = nombre
        self._salario = salario
        self._departamento = "General"
    
    # Getter para nombre
    def get_nombre(self):
        return self._nombre
    
    # Setter para nombre con validación
    def set_nombre(self, nuevo_nombre):
        if isinstance(nuevo_nombre, str) and nuevo_nombre.strip():
            self._nombre = nuevo_nombre.strip()
            return f"Nombre cambiado a: {self._nombre}"
        return "El nombre debe ser una cadena no vacía"
    
    # Getter para salario
    def get_salario(self):
        return self._salario
    
    # Setter para salario con validación
    def set_salario(self, nuevo_salario):
        if isinstance(nuevo_salario, (int, float)) and nuevo_salario >= 0:
            self._salario = nuevo_salario
            return f"Salario cambiado a: ${self._salario:.2f}"
        return "El salario debe ser un número no negativo"
    
    # Getter para departamento
    def get_departamento(self):
        return self._departamento
    
    # Setter para departamento
    def set_departamento(self, nuevo_departamento):
        departamentos_validos = ["Desarrollo", "Diseño", "Marketing", "Ventas", "General"]
        if nuevo_departamento in departamentos_validos:
            self._departamento = nuevo_departamento
            return f"Departamento cambiado a: {self._departamento}"
        return f"Departamento inválido. Válidos: {', '.join(departamentos_validos)}"
    
    def info(self):
        return f"{self._nombre} - {self._departamento} - ${self._salario:.2f}"

# Crear empleado
emp = Empleado("Carlos López", 50000)

print("=== EMPLEADO INICIAL ===")
print(emp.info())

# Usar getters y setters
print(f"\nNombre actual: {emp.get_nombre()}")
print(emp.set_nombre("Carlos Rodríguez"))

print(f"\nSalario actual: ${emp.get_salario():.2f}")
print(emp.set_salario(55000))

print(f"\nDepartamento actual: {emp.get_departamento()}")
print(emp.set_departamento("Desarrollo"))

print(f"\n=== DESPUÉS DE CAMBIOS ===")
print(emp.info())

# Intentar valores inválidos
print(f"\n{emp.set_salario(-1000)}")
print(emp.set_departamento("Departamento Inexistente"))
```

### 3. Propiedades en Python

```python
class Producto:
    def __init__(self, nombre, precio, stock):
        self._nombre = nombre
        self._precio = precio
        self._stock = stock
        self._activo = True
    
    @property
    def nombre(self):
        return self._nombre
    
    @nombre.setter
    def nombre(self, valor):
        if isinstance(valor, str) and valor.strip():
            self._nombre = valor.strip()
        else:
            raise ValueError("El nombre debe ser una cadena no vacía")
    
    @property
    def precio(self):
        return self._precio
    
    @precio.setter
    def precio(self, valor):
        if isinstance(valor, (int, float)) and valor >= 0:
            self._precio = valor
        else:
            raise ValueError("El precio debe ser un número no negativo")
    
    @property
    def stock(self):
        return self._stock
    
    @stock.setter
    def stock(self, valor):
        if isinstance(valor, int) and valor >= 0:
            self._stock = valor
        else:
            raise ValueError("El stock debe ser un entero no negativo")
    
    @property
    def activo(self):
        return self._activo
    
    @property
    def valor_total(self):
        """Propiedad calculada de solo lectura"""
        return self._precio * self._stock
    
    @property
    def disponible(self):
        """Propiedad calculada de solo lectura"""
        return self._stock > 0 and self._activo
    
    def info(self):
        estado = "Activo" if self._activo else "Inactivo"
        disponible = "Sí" if self.disponible else "No"
        return f"{self._nombre} - ${self._precio:.2f} - Stock: {self._stock} - {estado} - Disponible: {disponible} - Valor Total: ${self.valor_total:.2f}"

# Crear producto
producto = Producto("Laptop", 999.99, 5)

print("=== PRODUCTO INICIAL ===")
print(producto.info())

# Usar propiedades
print(f"\nNombre: {producto.nombre}")
print(f"Precio: ${producto.precio:.2f}")
print(f"Stock: {producto.stock}")
print(f"¿Disponible? {producto.disponible}")
print(f"Valor total: ${producto.valor_total:.2f}")

# Cambiar valores usando propiedades
try:
    producto.nombre = "Laptop Gaming"
    producto.precio = 1299.99
    producto.stock = 3
    
    print(f"\n=== DESPUÉS DE CAMBIOS ===")
    print(producto.info())
    
except ValueError as e:
    print(f"Error: {e}")

# Intentar cambiar propiedades de solo lectura
try:
    producto.valor_total = 5000
except AttributeError as e:
    print(f"\nError al cambiar propiedad de solo lectura: {e}")
```

### 4. Control de Acceso a Métodos

```python
class SistemaSeguro:
    def __init__(self, nombre):
        self.nombre = nombre
        self._usuarios = []
        self._configuracion = {}
        self.__clave_maestra = "clave_secreta_123"
    
    def _validar_acceso(self, usuario, clave):
        """Método protegido para validar acceso"""
        return usuario in self._usuarios and clave == self.__clave_maestra
    
    def __generar_token(self, usuario):
        """Método privado para generar token"""
        import hashlib
        import time
        timestamp = str(int(time.time()))
        return hashlib.md5(f"{usuario}{timestamp}{self.__clave_maestra}".encode()).hexdigest()
    
    def agregar_usuario(self, usuario, clave_maestra):
        """Método público para agregar usuario"""
        if clave_maestra == self.__clave_maestra:
            if usuario not in self._usuarios:
                self._usuarios.append(usuario)
                return f"Usuario '{usuario}' agregado exitosamente"
            return f"El usuario '{usuario}' ya existe"
        return "Clave maestra incorrecta"
    
    def autenticar(self, usuario, clave):
        """Método público para autenticación"""
        if self._validar_acceso(usuario, clave):
            token = self.__generar_token(usuario)
            return f"Usuario '{usuario}' autenticado. Token: {token}"
        return "Autenticación fallida"
    
    def cambiar_configuracion(self, clave, valor, usuario, clave_usuario):
        """Método público que usa métodos protegidos y privados"""
        if self._validar_acceso(usuario, clave_usuario):
            self._configuracion[clave] = valor
            return f"Configuración '{clave}' cambiada a '{valor}'"
        return "Acceso denegado"
    
    def obtener_configuracion(self, clave, usuario, clave_usuario):
        """Método público que accede a datos protegidos"""
        if self._validar_acceso(usuario, clave_usuario):
            return self._configuracion.get(clave, "Clave no encontrada")
        return "Acceso denegado"
    
    def info(self):
        return f"Sistema: {self.nombre} - Usuarios: {len(self._usuarios)} - Configuraciones: {len(self._configuracion)}"

# Crear sistema
sistema = SistemaSeguro("Sistema Principal")

print("=== SISTEMA CREADO ===")
print(sistema.info())

# Agregar usuario
print(f"\n{sistema.agregar_usuario('admin', 'clave_secreta_123')}")

# Autenticar usuario
print(f"\n{sistema.autenticar('admin', 'clave_secreta_123')}")

# Cambiar configuración
print(f"\n{sistema.cambiar_configuracion('nivel_seguridad', 'alto', 'admin', 'clave_secreta_123')}")
print(f"{sistema.cambiar_configuracion('timeout', 3600, 'admin', 'clave_secreta_123')}")

# Obtener configuración
print(f"\nNivel de seguridad: {sistema.obtener_configuracion('nivel_seguridad', 'admin', 'clave_secreta_123')}")
print(f"Timeout: {sistema.obtener_configuracion('timeout', 'admin', 'clave_secreta_123')}")

# Mostrar información actualizada
print(f"\n=== DESPUÉS DE CAMBIOS ===")
print(sistema.info())

# Intentar acceder a métodos privados (fallará)
try:
    sistema.__generar_token("admin")
except AttributeError as e:
    print(f"\nError al acceder a método privado: {e}")
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Clase Usuario con Encapsulación**

Crea una clase `Usuario` con atributos encapsulados:

```python
class Usuario:
    def __init__(self, username, email, edad):
        # Implementar constructor con atributos protegidos
        pass
    
    @property
    def username(self):
        # Getter para username
        pass
    
    @username.setter
    def username(self, valor):
        # Setter con validación
        pass
    
    @property
    def email(self):
        # Getter para email
        pass
    
    @email.setter
    def email(self, valor):
        # Setter con validación de formato
        pass
    
    @property
    def edad(self):
        # Getter para edad
        pass
    
    @edad.setter
    def edad(self, valor):
        # Setter con validación de rango
        pass
    
    @property
    def es_mayor_de_edad(self):
        # Propiedad calculada
        pass

# Probar la clase
usuario = Usuario("juan123", "juan@email.com", 25)
print(f"Username: {usuario.username}")
print(f"¿Es mayor de edad? {usuario.es_mayor_de_edad}")

usuario.username = "juan_actualizado"
usuario.edad = 30
print(f"Nuevo username: {usuario.username}")
print(f"Nueva edad: {usuario.edad}")
```

### **Ejercicio 2: Clase Banco con Métodos Privados**

Implementa una clase `Banco` con métodos encapsulados:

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

### **Ejercicio 3: Clase Configuracion con Propiedades**

Crea una clase `Configuracion` con propiedades:

```python
class Configuracion:
    def __init__(self):
        # Constructor con atributos privados
        pass
    
    @property
    def tema(self):
        # Propiedad para tema
        pass
    
    @tema.setter
    def tema(self, valor):
        # Setter con validación
        pass
    
    @property
    def idioma(self):
        # Propiedad para idioma
        pass
    
    @idioma.setter
    def idioma(self, valor):
        # Setter con validación
        pass
    
    @property
    def debug(self):
        # Propiedad para debug
        pass
    
    @debug.setter
    def debug(self, valor):
        # Setter con validación
        pass

# Probar la clase
config = Configuracion()
config.tema = "oscuro"
config.idioma = "español"
config.debug = True

print(f"Tema: {config.tema}")
print(f"Idioma: {config.idioma}")
print(f"Debug: {config.debug}")
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Biblioteca con Encapsulación**

Crea un sistema que implemente:

```python
class Libro:
    def __init__(self, titulo, autor, isbn):
        # Constructor con atributos encapsulados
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
    def __init__(self, nombre):
        # Constructor
        pass
    
    def _validar_libro(self, libro):
        # Método protegido para validar libro
        pass
    
    def __generar_id_prestamo(self):
        # Método privado para generar ID
        pass
    
    def agregar_libro(self, libro):
        # Método público
        pass
    
    def prestar_libro(self, isbn, usuario):
        # Método público que usa métodos privados
        pass

# Implementar y probar el sistema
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
```

---

## 📚 Recursos Adicionales

- [Python Properties](https://docs.python.org/3/library/functions.html#property)
- [Python Encapsulation](https://docs.python.org/3/tutorial/classes.html#private-variables)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ La encapsulación oculta detalles internos de implementación
- ✅ Los atributos privados (`__`) solo son accesibles desde dentro de la clase
- ✅ Los atributos protegidos (`_`) son accesibles desde la clase y subclases
- ✅ Las propiedades (`@property`) permiten control de acceso a atributos
- ✅ Los métodos privados y protegidos controlan la funcionalidad interna

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre métodos especiales

---

## 🚀 Siguiente Clase

En la **Clase 8: Métodos Especiales**, aprenderás:
- Métodos mágicos en Python
- Operadores personalizados
- Conversión de tipos
- Representación de objetos
- Comparaciones personalizadas

---

**¡Excelente trabajo! Has dominado la encapsulación! 🎉🔒**
