# 🧬 Clase 5: Herencia

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 4: Métodos y Atributos](clase_4_metodos_atributos.md)
- **➡️ Siguiente**: [Clase 6: Polimorfismo](clase_6_polimorfismo.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender el concepto de herencia en POO
- Implementar herencia simple y múltiple
- Usar el método `super()` para llamar métodos de la clase padre
- Sobrescribir métodos de la clase padre
- Crear jerarquías de clases
- Entender la relación "es-un" vs "tiene-un"

---

## 📖 Contenido Teórico

### 1. Concepto de Herencia

La **herencia** es un mecanismo que permite crear nuevas clases basadas en clases existentes, reutilizando código y estableciendo relaciones jerárquicas.

#### **1.1 Herencia Simple Básica**

```python
class Animal:
    """Clase padre/base"""
    def __init__(self, nombre, edad):
        self.nombre = nombre
        self.edad = edad
        self.vivo = True
    
    def comer(self):
        return f"{self.nombre} está comiendo"
    
    def dormir(self):
        return f"{self.nombre} está durmiendo"
    
    def info(self):
        estado = "Vivo" if self.vivo else "Muerto"
        return f"Animal: {self.nombre}, Edad: {self.edad}, Estado: {estado}"

class Perro(Animal):
    """Clase hija que hereda de Animal"""
    def __init__(self, nombre, edad, raza):
        # Llamar al constructor de la clase padre
        super().__init__(nombre, edad)
        self.raza = raza
        self.ladrando = False
    
    def ladrar(self):
        """Método específico de Perro"""
        self.ladrando = True
        return f"{self.nombre} está ladrando: ¡Guau! ¡Guau!"
    
    def parar_ladrar(self):
        """Método específico de Perro"""
        self.ladrando = False
        return f"{self.nombre} dejó de ladrar"
    
    def info(self):
        """Sobrescribir método de la clase padre"""
        info_base = super().info()
        estado_ladrido = "ladrando" if self.ladrando else "tranquilo"
        return f"{info_base}, Raza: {self.raza}, Estado: {estado_ladrido}"

class Gato(Animal):
    """Clase hija que hereda de Animal"""
    def __init__(self, nombre, edad, color):
        super().__init__(nombre, edad)
        self.color = color
        self.maullando = False
    
    def maullar(self):
        """Método específico de Gato"""
        self.maullando = True
        return f"{self.nombre} está maullando: ¡Miau! ¡Miau!"
    
    def parar_maullar(self):
        """Método específico de Gato"""
        self.maullando = False
        return f"{self.nombre} dejó de maullar"
    
    def ronronear(self):
        """Método específico de Gato"""
        return f"{self.nombre} está ronroneando: Prrrrr..."
    
    def info(self):
        """Sobrescribir método de la clase padre"""
        info_base = super().info()
        estado_maullido = "maullando" if self.maullando else "tranquilo"
        return f"{info_base}, Color: {self.color}, Estado: {estado_maullido}"

# Crear instancias
animal_generico = Animal("Animal Genérico", 5)
perro = Perro("Buddy", 3, "Golden Retriever")
gato = Gato("Whiskers", 2, "Naranja")

print("=== ANIMALES CREADOS ===")
print(animal_generico.info())
print(perro.info())
print(gato.info())

# Usar métodos heredados
print(f"\n=== MÉTODOS HEREDADOS ===")
print(perro.comer())
print(perro.dormir())
print(gato.comer())
print(gato.dormir())

# Usar métodos específicos
print(f"\n=== MÉTODOS ESPECÍFICOS ===")
print(perro.ladrar())
print(gato.maullar())
print(gato.ronronear())

# Mostrar información actualizada
print(f"\n=== ESTADO ACTUALIZADO ===")
print(perro.info())
print(gato.info())

# Parar comportamientos
print(f"\n{perro.parar_ladrar()}")
print(f"{gato.parar_maullar()}")

print(f"\n=== ESTADO FINAL ===")
print(perro.info())
print(gato.info())
```

#### **1.2 Herencia con Métodos Especiales**

```python
class Vehiculo:
    """Clase padre para vehículos"""
    def __init__(self, marca, modelo, año):
        self.marca = marca
        self.modelo = modelo
        self.año = año
        self.encendido = False
        self.velocidad = 0
    
    def encender(self):
        if not self.encendido:
            self.encendido = True
            return f"{self.marca} {self.modelo} se ha encendido"
        return f"{self.marca} {self.modelo} ya está encendido"
    
    def apagar(self):
        if self.encendido:
            self.encendido = False
            self.velocidad = 0
            return f"{self.marca} {self.modelo} se ha apagado"
        return f"{self.marca} {self.modelo} ya está apagado"
    
    def acelerar(self, incremento):
        if self.encendido:
            self.velocidad += incremento
            return f"Velocidad actual: {self.velocidad} km/h"
        return "No se puede acelerar, el vehículo está apagado"
    
    def frenar(self, decremento):
        if self.velocidad > 0:
            self.velocidad = max(0, self.velocidad - decremento)
            return f"Velocidad actual: {self.velocidad} km/h"
        return "El vehículo ya está detenido"
    
    def __str__(self):
        estado = "Encendido" if self.encendido else "Apagado"
        return f"{self.marca} {self.modelo} ({self.año}) - {estado} - {self.velocidad} km/h"
    
    def __eq__(self, otro):
        if isinstance(otro, Vehiculo):
            return (self.marca == otro.marca and 
                   self.modelo == otro.modelo and 
                   self.año == otro.año)
        return False

class Coche(Vehiculo):
    """Clase hija para coches"""
    def __init__(self, marca, modelo, año, color, num_puertas):
        super().__init__(marca, modelo, año)
        self.color = color
        self.num_puertas = num_puertas
        self.maletero_abierto = False
    
    def abrir_maletero(self):
        if not self.maletero_abierto:
            self.maletero_abierto = True
            return f"Maletero del {self.marca} {self.modelo} abierto"
        return f"El maletero del {self.marca} {self.modelo} ya está abierto"
    
    def cerrar_maletero(self):
        if self.maletero_abierto:
            self.maletero_abierto = False
            return f"Maletero del {self.marca} {self.modelo} cerrado"
        return f"El maletero del {self.marca} {self.modelo} ya está cerrado"
    
    def __str__(self):
        info_base = super().__str__()
        estado_maletero = "abierto" if self.maletero_abierto else "cerrado"
        return f"{info_base} - Color: {self.color} - Puertas: {self.num_puertas} - Maletero: {estado_maletero}"

class Moto(Vehiculo):
    """Clase hija para motos"""
    def __init__(self, marca, modelo, año, cilindrada):
        super().__init__(marca, modelo, año)
        self.cilindrada = cilindrada
        self.casco_colocado = False
    
    def colocar_casco(self):
        if not self.casco_colocado:
            self.casco_colocado = True
            return f"Casco colocado en {self.marca} {self.modelo}"
        return f"El casco ya está colocado en {self.marca} {self.modelo}"
    
    def quitar_casco(self):
        if self.casco_colocado:
            self.casco_colocado = False
            return f"Casco quitado de {self.marca} {self.modelo}"
        return f"No hay casco colocado en {self.marca} {self.modelo}"
    
    def __str__(self):
        info_base = super().__str__()
        estado_casco = "colocado" if self.casco_colocado else "no colocado"
        return f"{info_base} - Cilindrada: {self.cilindrada}cc - Casco: {estado_casco}"

# Crear vehículos
coche = Coche("Toyota", "Corolla", 2020, "Blanco", 4)
moto = Moto("Honda", "CBR600", 2019, 600)

print("=== VEHÍCULOS CREADOS ===")
print(coche)
print(moto)

# Usar métodos heredados
print(f"\n=== MÉTODOS HEREDADOS ===")
print(coche.encender())
print(moto.encender())
print(coche.acelerar(50))
print(moto.acelerar(80))

# Usar métodos específicos
print(f"\n=== MÉTODOS ESPECÍFICOS ===")
print(coche.abrir_maletero())
print(moto.colocar_casco())

# Mostrar estado actualizado
print(f"\n=== ESTADO ACTUALIZADO ===")
print(coche)
print(moto)

# Comparar vehículos
print(f"\n=== COMPARACIONES ===")
coche2 = Coche("Toyota", "Corolla", 2020, "Negro", 4)
print(f"coche == coche2: {coche == coche2}")
print(f"coche == moto: {coche == moto}")
```

### 2. Herencia Múltiple

#### **2.1 Herencia Múltiple Básica**

```python
class Dispositivo:
    """Clase base para dispositivos electrónicos"""
    def __init__(self, nombre, marca):
        self.nombre = nombre
        self.marca = marca
        self.encendido = False
        self.bateria = 100
    
    def encender(self):
        if not self.encendido:
            self.encendido = True
            return f"{self.nombre} se ha encendido"
        return f"{self.nombre} ya está encendido"
    
    def apagar(self):
        if self.encendido:
            self.encendido = False
            return f"{self.nombre} se ha apagado"
        return f"{self.nombre} ya está apagado"
    
    def cargar_bateria(self, porcentaje):
        if 0 <= porcentaje <= 100:
            self.bateria = min(100, self.bateria + porcentaje)
            return f"Batería cargada al {self.bateria}%"
        return "Porcentaje de carga inválido"

class Telefono:
    """Clase para funcionalidades de teléfono"""
    def __init__(self):
        self.numero = None
        self.llamadas_realizadas = []
    
    def hacer_llamada(self, numero):
        if self.numero:
            self.llamadas_realizadas.append(numero)
            return f"Llamando al {numero} desde {self.numero}"
        return "No hay número configurado"
    
    def configurar_numero(self, numero):
        self.numero = numero
        return f"Número configurado: {self.numero}"

class Camara:
    """Clase para funcionalidades de cámara"""
    def __init__(self):
        self.fotos_tomadas = 0
        self.videos_grabados = 0
    
    def tomar_foto(self):
        self.fotos_tomadas += 1
        return f"Foto #{self.fotos_tomadas} tomada"
    
    def grabar_video(self, duracion_segundos):
        self.videos_grabados += 1
        return f"Video #{self.videos_grabados} grabado ({duracion_segundos}s)"

class Smartphone(Dispositivo, Telefono, Camara):
    """Clase que hereda de múltiples clases"""
    def __init__(self, nombre, marca, modelo):
        # Llamar constructores de las clases padre
        Dispositivo.__init__(self, nombre, marca)
        Telefono.__init__(self)
        Camara.__init__(self)
        self.modelo = modelo
        self.apps_instaladas = []
    
    def instalar_app(self, nombre_app):
        if nombre_app not in self.apps_instaladas:
            self.apps_instaladas.append(nombre_app)
            return f"App '{nombre_app}' instalada"
        return f"App '{nombre_app}' ya está instalada"
    
    def desinstalar_app(self, nombre_app):
        if nombre_app in self.apps_instaladas:
            self.apps_instaladas.remove(nombre_app)
            return f"App '{nombre_app}' desinstalada"
        return f"App '{nombre_app}' no está instalada"
    
    def info(self):
        estado = "Encendido" if self.encendido else "Apagado"
        apps_str = ", ".join(self.apps_instaladas) if self.apps_instaladas else "Sin apps"
        return f"Smartphone: {self.marca} {self.modelo}\nEstado: {estate}\nBatería: {self.bateria}%\nNúmero: {self.numero or 'No configurado'}\nFotos: {self.fotos_tomadas}, Videos: {self.videos_grabados}\nApps: {apps_str}"

# Crear smartphone
smartphone = Smartphone("iPhone", "Apple", "14 Pro")

print("=== SMARTPHONE CREADO ===")
print(smartphone.info())

# Usar métodos de Dispositivo
print(f"\n=== FUNCIONALIDADES DE DISPOSITIVO ===")
print(smartphone.encender())
print(smartphone.cargar_bateria(20))

# Usar métodos de Telefono
print(f"\n=== FUNCIONALIDADES DE TELÉFONO ===")
print(smartphone.configurar_numero("+34 123 456 789"))
print(smartphone.hacer_llamada("+34 987 654 321"))

# Usar métodos de Camara
print(f"\n=== FUNCIONALIDADES DE CÁMARA ===")
print(smartphone.tomar_foto())
print(smartphone.tomar_foto())
print(smartphone.grabar_video(30))

# Usar métodos específicos de Smartphone
print(f"\n=== FUNCIONALIDADES DE SMARTPHONE ===")
print(smartphone.instalar_app("WhatsApp"))
print(smartphone.instalar_app("Instagram"))
print(smartphone.instalar_app("Netflix"))

# Mostrar información actualizada
print(f"\n=== ESTADO ACTUALIZADO ===")
print(smartphone.info())

# Verificar herencia
print(f"\n=== VERIFICACIÓN DE HERENCIA ===")
print(f"¿Es Dispositivo? {isinstance(smartphone, Dispositivo)}")
print(f"¿Es Telefono? {isinstance(smartphone, Telefono)}")
print(f"¿Es Camara? {isinstance(smartphone, Camara)}")
print(f"¿Es Smartphone? {isinstance(smartphone, Smartphone)}")
```

#### **2.2 Resolución de Métodos (MRO)**

```python
class A:
    def metodo(self):
        return "Método de clase A"
    
    def metodo_comun(self):
        return "Método común de A"

class B:
    def metodo(self):
        return "Método de clase B"
    
    def metodo_comun(self):
        return "Método común de B"

class C(A, B):
    def metodo(self):
        return "Método de clase C"
    
    def llamar_metodo_padre(self):
        # Llamar método de la primera clase padre (A)
        return A.metodo(self)
    
    def llamar_metodo_segundo_padre(self):
        # Llamar método de la segunda clase padre (B)
        return B.metodo(self)
    
    def usar_super(self):
        # Usar super() para llamar al siguiente método en la cadena
        return super().metodo()

# Crear instancia
c = C()

print("=== RESOLUCIÓN DE MÉTODOS ===")
print(f"c.metodo(): {c.metodo()}")
print(f"c.metodo_comun(): {c.metodo_comun()}")

print(f"\n=== LLAMADAS EXPLÍCITAS ===")
print(f"c.llamar_metodo_padre(): {c.llamar_metodo_padre()}")
print(f"c.llamar_metodo_segundo_padre(): {c.llamar_metodo_segundo_padre()}")
print(f"c.usar_super(): {c.usar_super()}")

# Verificar MRO (Method Resolution Order)
print(f"\n=== MRO (Method Resolution Order) ===")
print(f"MRO de C: {C.__mro__}")
print(f"MRO de C (nombres): {[cls.__name__ for cls in C.__mro__]}")

# Explicar el MRO
print(f"\n=== EXPLICACIÓN DEL MRO ===")
print("El MRO determina el orden en que se buscan los métodos:")
for i, cls in enumerate(C.__mro__):
    print(f"  {i+1}. {cls.__name__}")
```

### 3. Uso Avanzado de `super()`

#### **3.1 `super()` en Métodos de Clase**

```python
class Empleado:
    """Clase base para empleados"""
    def __init__(self, nombre, salario):
        self.nombre = nombre
        self.salario = salario
        self.activo = True
    
    def aumentar_salario(self, porcentaje):
        if porcentaje > 0:
            self.salario *= (1 + porcentaje / 100)
            return f"Salario de {self.nombre} aumentado a ${self.salario:.2f}"
        return "El porcentaje debe ser positivo"
    
    def info(self):
        estado = "Activo" if self.activo else "Inactivo"
        return f"{self.nombre} - ${self.salario:.2f} - {estate}"
    
    @classmethod
    def crear_empleado(cls, nombre, salario):
        return cls(nombre, salario)

class EmpleadoTiempoCompleto(Empleado):
    """Empleado de tiempo completo"""
    def __init__(self, nombre, salario, departamento, horas_semana=40):
        super().__init__(nombre, salario)
        self.departamento = departamento
        self.horas_semana = horas_semana
    
    def cambiar_departamento(self, nuevo_departamento):
        departamento_anterior = self.departamento
        self.departamento = nuevo_departamento
        return f"{self.nombre} movido de {departamento_anterior} a {nuevo_departamento}"
    
    def info(self):
        info_base = super().info()
        return f"{info_base} - {self.departamento} - {self.horas_semana}h/semana"
    
    @classmethod
    def crear_empleado(cls, nombre, salario, departamento, horas_semana=40):
        return super().crear_empleado(nombre, salario, departamento, horas_semana)

class EmpleadoTiempoParcial(Empleado):
    """Empleado de tiempo parcial"""
    def __init__(self, nombre, salario, horas_semana=20):
        super().__init__(nombre, salario)
        self.horas_semana = horas_semana
        # Ajustar salario para tiempo parcial
        self.salario *= (horas_semana / 40)
    
    def cambiar_horas(self, nuevas_horas):
        if 1 <= nuevas_horas <= 39:
            factor = nuevas_horas / self.horas_semana
            self.salario *= factor
            self.horas_semana = nuevas_horas
            return f"Horas cambiadas a {nuevas_horas}/semana. Nuevo salario: ${self.salario:.2f}"
        return "Las horas deben estar entre 1 y 39"
    
    def info(self):
        info_base = super().info()
        return f"{info_base} - {self.horas_semana}h/semana (Tiempo Parcial)"

# Crear empleados usando métodos de clase
emp1 = EmpleadoTiempoCompleto.crear_empleado("Ana", 50000, "Desarrollo")
emp2 = EmpleadoTiempoParcial.crear_empleado("Carlos", 40000)

print("=== EMPLEADOS CREADOS ===")
print(emp1.info())
print(emp2.info())

# Usar métodos heredados
print(f"\n=== AUMENTOS DE SALARIO ===")
print(emp1.aumentar_salario(10))
print(emp2.aumentar_salario(15))

# Usar métodos específicos
print(f"\n=== FUNCIONALIDADES ESPECÍFICAS ===")
print(emp1.cambiar_departamento("QA"))
print(emp2.cambiar_horas(25))

# Mostrar información actualizada
print(f"\n=== ESTADO ACTUALIZADO ===")
print(emp1.info())
print(emp2.info())
```

### 4. Herencia y Composición

#### **4.1 Herencia vs Composición**

```python
# Herencia: "es-un"
class VehiculoMotorizado:
    def __init__(self, marca, modelo):
        self.marca = marca
        self.modelo = modelo
        self.motor = Motor("Gasolina", 1000)
    
    def encender_motor(self):
        return self.motor.encender()
    
    def apagar_motor(self):
        return self.motor.apagar()

class Coche(VehiculoMotorizado):
    def __init__(self, marca, modelo, color):
        super().__init__(marca, modelo)
        self.color = color

# Composición: "tiene-un"
class Motor:
    def __init__(self, tipo, potencia):
        self.tipo = tipo
        self.potencia = potencia
        self.encendido = False
    
    def encender(self):
        if not self.encendido:
            self.encendido = True
            return f"Motor {self.tipo} de {self.potencia}cc encendido"
        return f"Motor ya está encendido"
    
    def apagar(self):
        if self.encendido:
            self.encendido = False
            return f"Motor apagado"
        return f"Motor ya está apagado"

class Vehiculo:
    def __init__(self, marca, modelo):
        self.marca = marca
        self.modelo = modelo
        self.motor = None  # Composición
    
    def instalar_motor(self, motor):
        self.motor = motor
        return f"Motor instalado en {self.marca} {self.modelo}"
    
    def encender_motor(self):
        if self.motor:
            return self.motor.encender()
        return "No hay motor instalado"
    
    def apagar_motor(self):
        if self.motor:
            return self.motor.apagar()
        return "No hay motor instalado"

class CocheComposicion(Vehiculo):
    def __init__(self, marca, modelo, color):
        super().__init__(marca, modelo)
        self.color = color

# Crear instancias
print("=== HERENCIA ===")
coche_herencia = Coche("Toyota", "Corolla", "Blanco")
print(coche_herencia.encender_motor())
print(coche_herencia.apagar_motor())

print("\n=== COMPOSICIÓN ===")
coche_composicion = CocheComposicion("Honda", "Civic", "Negro")
motor_gasolina = Motor("Gasolina", 1500)
motor_electrico = Motor("Eléctrico", 200)

print(coche_composicion.instalar_motor(motor_gasolina))
print(coche_composicion.encender_motor())
print(coche_composicion.apagar_motor())

print(f"\n{coche_composicion.instalar_motor(motor_electrico)}")
print(coche_composicion.encender_motor())
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Jerarquía de Formas Geométricas**

Crea una jerarquía de clases para formas geométricas:

```python
class Forma:
    def __init__(self, color):
        # Constructor base
        pass
    
    def area(self):
        # Método abstracto
        pass
    
    def perimetro(self):
        # Método abstracto
        pass

class Rectangulo(Forma):
    def __init__(self, base, altura, color):
        # Constructor con super()
        pass
    
    def area(self):
        # Implementar área
        pass
    
    def perimetro(self):
        # Implementar perímetro
        pass

class Circulo(Forma):
    def __init__(self, radio, color):
        # Constructor con super()
        pass
    
    def area(self):
        # Implementar área
        pass
    
    def perimetro(self):
        # Implementar perímetro
        pass

class Triangulo(Forma):
    def __init__(self, base, altura, color):
        # Constructor con super()
        pass
    
    def area(self):
        # Implementar área
        pass

# Crear y probar formas
rect = Rectangulo(5, 3, "Rojo")
circ = Circulo(4, "Azul")
tri = Triangulo(6, 4, "Verde")

print(f"Rectángulo: Área={rect.area()}, Perímetro={rect.perimetro()}")
print(f"Círculo: Área={circ.area():.2f}, Perímetro={circ.perimetro():.2f}")
print(f"Triángulo: Área={tri.area()}")
```

### **Ejercicio 2: Sistema de Empleados con Herencia**

Implementa un sistema de empleados:

```python
class Empleado:
    def __init__(self, nombre, salario):
        # Constructor base
        pass
    
    def calcular_salario_mensual(self):
        # Salario base
        pass

class EmpleadoTiempoCompleto(Empleado):
    def __init__(self, nombre, salario, departamento):
        # Constructor con super()
        pass
    
    def calcular_salario_mensual(self):
        # Salario completo
        pass

class EmpleadoTiempoParcial(Empleado):
    def __init__(self, nombre, salario, horas_semana):
        # Constructor con super()
        pass
    
    def calcular_salario_mensual(self):
        # Salario proporcional
        pass

class Gerente(EmpleadoTiempoCompleto):
    def __init__(self, nombre, salario, departamento, bonificacion):
        # Constructor con super()
        pass
    
    def calcular_salario_mensual(self):
        # Salario + bonificación
        pass

# Crear y probar empleados
emp1 = EmpleadoTiempoCompleto("Ana", 50000, "Desarrollo")
emp2 = EmpleadoTiempoParcial("Carlos", 40000, 20)
ger = Gerente("María", 80000, "IT", 0.15)

print(f"Salario mensual {emp1.nombre}: ${emp1.calcular_salario_mensual():.2f}")
print(f"Salario mensual {emp2.nombre}: ${emp2.calcular_salario_mensual():.2f}")
print(f"Salario mensual {ger.nombre}: ${ger.calcular_salario_mensual():.2f}")
```

### **Ejercicio 3: Herencia Múltiple con Dispositivos**

Crea un sistema de dispositivos con herencia múltiple:

```python
class Dispositivo:
    def __init__(self, nombre):
        # Constructor base
        pass

class Conectable:
    def __init__(self):
        # Constructor para conectividad
        pass
    
    def conectar(self):
        # Método de conexión
        pass

class Alimentable:
    def __init__(self):
        # Constructor para alimentación
        pass
    
    def cargar(self):
        # Método de carga
        pass

class Smartphone(Dispositivo, Conectable, Alimentable):
    def __init__(self, nombre, marca):
        # Constructor con múltiples super()
        pass
    
    def info(self):
        # Mostrar información completa
        pass

# Implementar y probar el sistema
phone = Smartphone("iPhone", "Apple")
phone.conectar()
phone.cargar()
print(phone.info())
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Biblioteca con Herencia**

Crea un sistema que implemente:

```python
class Item:
    def __init__(self, titulo, autor):
        # Clase base para items
        pass
    
    def prestar(self):
        # Método base
        pass

class Libro(Item):
    def __init__(self, titulo, autor, isbn):
        # Constructor con super()
        pass

class Revista(Item):
    def __init__(self, titulo, autor, numero):
        # Constructor con super()
        pass

class DVD(Item):
    def __init__(self, titulo, autor, duracion):
        # Constructor con super()
        pass

class Usuario:
    def __init__(self, nombre):
        # Constructor
        pass

class Estudiante(Usuario):
    def __init__(self, nombre, carrera):
        # Constructor con super()
        pass

class Profesor(Usuario):
    def __init__(self, nombre, departamento):
        # Constructor con super()
        pass

# Implementar y probar el sistema completo
```

---

## 🔍 Casos de Uso Real

### **1. Frameworks Web**
```python
class ModeloBase:
    def __init__(self):
        self.id = None
    
    def guardar(self):
        # Lógica de guardado
        pass

class Usuario(ModeloBase):
    def __init__(self, nombre, email):
        super().__init__()
        self.nombre = nombre
        self.email = email

class Producto(ModeloBase):
    def __init__(self, nombre, precio):
        super().__init__()
        self.nombre = nombre
        self.precio = precio
```

### **2. APIs y Servicios**
```python
class ServicioBase:
    def __init__(self, config):
        self.config = config
    
    def autenticar(self):
        # Lógica de autenticación
        pass

class ServicioUsuario(ServicioBase):
    def __init__(self, config):
        super().__init__(config)
    
    def crear_usuario(self, datos):
        # Lógica específica
        pass
```

---

## 📚 Recursos Adicionales

- [Python Inheritance](https://docs.python.org/3/tutorial/classes.html#inheritance)
- [Python Multiple Inheritance](https://docs.python.org/3/tutorial/classes.html#multiple-inheritance)
- [Python super() function](https://docs.python.org/3/library/functions.html#super)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ La herencia permite reutilizar código de clases existentes
- ✅ La herencia simple crea relaciones "es-un" entre clases
- ✅ La herencia múltiple permite heredar de varias clases
- ✅ `super()` llama métodos de la clase padre
- ✅ La composición ("tiene-un") es alternativa a la herencia
- ✅ El MRO determina el orden de resolución de métodos

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre polimorfismo

---

## 🚀 Siguiente Clase

En la **Clase 6: Polimorfismo**, aprenderás:
- Concepto de polimorfismo en POO
- Polimorfismo de métodos
- Polimorfismo de objetos
- Interfaces y clases abstractas
- Duck typing en Python

---

**¡Excelente trabajo! Has dominado la herencia! 🎉🧬**
