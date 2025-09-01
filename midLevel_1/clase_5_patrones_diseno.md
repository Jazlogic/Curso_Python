# Clase 5: Patrones de Diseño

## Descripción

Los patrones de diseño son soluciones reutilizables para problemas comunes en el desarrollo de software. En esta clase aprenderás a implementar patrones fundamentales en Python, incluyendo patrones creacionales, estructurales y de comportamiento.

## Objetivos

- Comprender los patrones de diseño fundamentales
- Implementar patrones creacionales (Singleton, Factory)
- Implementar patrones de comportamiento (Observer, Strategy, Command)
- Aplicar patrones en casos prácticos
- Entender cuándo usar cada patrón

## Contenido Teórico

### 1. Patrón Singleton

Garantiza que una clase tenga solo una instancia:

```python
class Singleton:
    _instancia = None
    
    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia

class Configuracion(Singleton):
    def __init__(self):
        if not hasattr(self, 'inicializado'):
            self.valores = {}
            self.inicializado = True
    
    def establecer(self, clave, valor):
        self.valores[clave] = valor
    
    def obtener(self, clave):
        return self.valores.get(clave)

# Verificar que solo hay una instancia
config1 = Configuracion()
config2 = Configuracion()
print(f"¿Misma instancia? {config1 is config2}")  # True
```

### 2. Patrón Factory

Crea objetos sin especificar su clase exacta:

```python
from abc import ABC, abstractmethod

class Animal(ABC):
    @abstractmethod
    def hacer_sonido(self):
        pass

class Perro(Animal):
    def hacer_sonido(self):
        return "Guau!"

class Gato(Animal):
    def hacer_sonido(self):
        return "Miau!"

class FabricaAnimales:
    @staticmethod
    def crear_animal(tipo):
        animales = {
            'perro': Perro,
            'gato': Gato
        }
        clase = animales.get(tipo)
        if clase:
            return clase()
        raise ValueError(f"Tipo de animal no soportado: {tipo}")

# Uso
animal = FabricaAnimales.crear_animal('perro')
print(animal.hacer_sonido())
```

### 3. Patrón Observer

Define una dependencia uno-a-muchos entre objetos:

```python
class Sujeto:
    def __init__(self):
        self._observadores = []
        self._estado = None
    
    def agregar_observador(self, observador):
        self._observadores.append(observador)
    
    def notificar(self):
        for observador in self._observadores:
            observador.actualizar(self._estado)
    
    @property
    def estado(self):
        return self._estado
    
    @estado.setter
    def estado(self, valor):
        self._estado = valor
        self.notificar()

class Observador:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def actualizar(self, estado):
        print(f"Observador {self.nombre} notificado: {estado}")

# Uso
sujeto = Sujeto()
obs1 = Observador("A")
obs2 = Observador("B")

sujeto.agregar_observador(obs1)
sujeto.agregar_observador(obs2)

sujeto.estado = "Nuevo estado"
```

### 4. Patrón Strategy

Define una familia de algoritmos intercambiables:

```python
class EstrategiaPago(ABC):
    @abstractmethod
    def pagar(self, monto):
        pass

class PagoTarjeta(EstrategiaPago):
    def pagar(self, monto):
        return f"Pagando ${monto} con tarjeta"

class PagoEfectivo(EstrategiaPago):
    def pagar(self, monto):
        return f"Pagando ${monto} en efectivo"

class PagoTransferencia(EstrategiaPago):
    def pagar(self, monto):
        return f"Pagando ${monto} por transferencia"

class ContextoPago:
    def __init__(self, estrategia):
        self.estrategia = estrategia
    
    def ejecutar_pago(self, monto):
        return self.estrategia.pagar(monto)
    
    def cambiar_estrategia(self, nueva_estrategia):
        self.estrategia = nueva_estrategia

# Uso
contexto = ContextoPago(PagoTarjeta())
print(contexto.ejecutar_pago(100))

contexto.cambiar_estrategia(PagoEfectivo())
print(contexto.ejecutar_pago(100))
```

### 5. Patrón Command

Encapsula una solicitud como un objeto:

```python
class Comando(ABC):
    @abstractmethod
    def ejecutar(self):
        pass

class ComandoEncender(Comando):
    def __init__(self, dispositivo):
        self.dispositivo = dispositivo
    
    def ejecutar(self):
        return self.dispositivo.encender()

class ComandoApagar(Comando):
    def __init__(self, dispositivo):
        self.dispositivo = dispositivo
    
    def ejecutar(self):
        return self.dispositivo.apagar()

class Luz:
    def __init__(self, nombre):
        self.nombre = nombre
        self.encendida = False
    
    def encender(self):
        self.encendida = True
        return f"Luz {self.nombre} encendida"
    
    def apagar(self):
        self.encendida = False
        return f"Luz {self.nombre} apagada"

class ControlRemoto:
    def __init__(self):
        self.comandos = {}
    
    def configurar_comando(self, boton, comando):
        self.comandos[boton] = comando
    
    def presionar_boton(self, boton):
        if boton in self.comandos:
            return self.comandos[boton].ejecutar()
        return "Botón no configurado"

# Uso
luz = Luz("Sala")
control = ControlRemoto()

control.configurar_comando("1", ComandoEncender(luz))
control.configurar_comando("2", ComandoApagar(luz))

print(control.presionar_boton("1"))
print(control.presionar_boton("2"))
```

### 6. Patrón Template Method

Define el esqueleto de un algoritmo:

```python
class ProcesadorDocumento(ABC):
    def procesar(self):
        self.abrir_documento()
        self.leer_contenido()
        self.procesar_contenido()
        self.cerrar_documento()
    
    @abstractmethod
    def abrir_documento(self):
        pass
    
    @abstractmethod
    def leer_contenido(self):
        pass
    
    @abstractmethod
    def procesar_contenido(self):
        pass
    
    @abstractmethod
    def cerrar_documento(self):
        pass

class ProcesadorPDF(ProcesadorDocumento):
    def abrir_documento(self):
        print("Abriendo documento PDF")
    
    def leer_contenido(self):
        print("Leyendo contenido PDF")
    
    def procesar_contenido(self):
        print("Procesando contenido PDF")
    
    def cerrar_documento(self):
        print("Cerrando documento PDF")

# Uso
procesador = ProcesadorPDF()
procesador.procesar()
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Notificaciones con Observer

Implementa un sistema de notificaciones usando el patrón Observer:

```python
class SistemaNotificaciones:
    def __init__(self):
        self._usuarios = {}
        self._eventos = {}
    
    def suscribir_usuario(self, usuario, tipo_evento):
        if tipo_evento not in self._eventos:
            self._eventos[tipo_evento] = []
        self._eventos[tipo_evento].append(usuario)
    
    def publicar_evento(self, tipo_evento, mensaje):
        if tipo_evento in self._eventos:
            for usuario in self._eventos[tipo_evento]:
                usuario.recibir_notificacion(tipo_evento, mensaje)

class Usuario:
    def __init__(self, nombre):
        self.nombre = nombre
        self.notificaciones = []
    
    def recibir_notificacion(self, tipo_evento, mensaje):
        notificacion = f"[{tipo_evento}] {mensaje}"
        self.notificaciones.append(notificacion)
        print(f"Usuario {self.nombre}: {notificacion}")

# Uso
sistema = SistemaNotificaciones()
usuario1 = Usuario("Juan")
usuario2 = Usuario("Ana")

sistema.suscribir_usuario(usuario1, "email")
sistema.suscribir_usuario(usuario2, "email")
sistema.suscribir_usuario(usuario1, "sms")

sistema.publicar_evento("email", "Nuevo mensaje recibido")
sistema.publicar_evento("sms", "Recordatorio importante")
```

### Ejercicio 2: Sistema de Cálculos con Strategy

Crea un sistema de cálculos que use diferentes estrategias:

```python
class EstrategiaCalculo(ABC):
    @abstractmethod
    def calcular(self, a, b):
        pass

class Suma(EstrategiaCalculo):
    def calcular(self, a, b):
        return a + b

class Resta(EstrategiaCalculo):
    def calcular(self, a, b):
        return a - b

class Multiplicacion(EstrategiaCalculo):
    def calcular(self, a, b):
        return a * b

class Division(EstrategiaCalculo):
    def calcular(self, a, b):
        if b == 0:
            raise ValueError("División por cero")
        return a / b

class Calculadora:
    def __init__(self):
        self.estrategias = {
            '+': Suma(),
            '-': Resta(),
            '*': Multiplicacion(),
            '/': Division()
        }
    
    def calcular(self, operacion, a, b):
        if operacion in self.estrategias:
            return self.estrategias[operacion].calcular(a, b)
        raise ValueError(f"Operación no soportada: {operacion}")

# Uso
calc = Calculadora()
print(calc.calcular('+', 10, 5))
print(calc.calcular('*', 4, 3))
```

### Ejercicio 3: Sistema de Comandos para Editor de Texto

Implementa un editor de texto simple con comandos deshacer/rehacer:

```python
class ComandoEditor(ABC):
    def __init__(self, editor):
        self.editor = editor
    
    @abstractmethod
    def ejecutar(self):
        pass
    
    @abstractmethod
    def deshacer(self):
        pass

class ComandoInsertar(ComandoEditor):
    def __init__(self, editor, texto, posicion):
        super().__init__(editor)
        self.texto = texto
        self.posicion = posicion
        self.texto_anterior = None
    
    def ejecutar(self):
        self.texto_anterior = self.editor.texto
        self.editor.insertar_texto(self.texto, self.posicion)
    
    def deshacer(self):
        self.editor.texto = self.texto_anterior

class EditorTexto:
    def __init__(self):
        self.texto = ""
        self.comandos = []
        self.indice_actual = -1
    
    def insertar_texto(self, texto, posicion):
        self.texto = self.texto[:posicion] + texto + self.texto[posicion:]
    
    def ejecutar_comando(self, comando):
        # Eliminar comandos futuros si estamos en medio de la historia
        self.comandos = self.comandos[:self.indice_actual + 1]
        
        comando.ejecutar()
        self.comandos.append(comando)
        self.indice_actual += 1
    
    def deshacer(self):
        if self.indice_actual >= 0:
            self.comandos[self.indice_actual].deshacer()
            self.indice_actual -= 1
    
    def rehacer(self):
        if self.indice_actual + 1 < len(self.comandos):
            self.indice_actual += 1
            self.comandos[self.indice_actual].ejecutar()

# Uso
editor = EditorTexto()

# Insertar texto
comando1 = ComandoInsertar(editor, "Hola ", 0)
comando2 = ComandoInsertar(editor, "mundo", 5)

editor.ejecutar_comando(comando1)
editor.ejecutar_comando(comando2)
print(f"Texto: '{editor.texto}'")

# Deshacer
editor.deshacer()
print(f"Después de deshacer: '{editor.texto}'")

# Rehacer
editor.rehacer()
print(f"Después de rehacer: '{editor.texto}'")
```

## Proyecto Práctico: Sistema de Gestión de Pedidos

Crea un sistema que integre múltiples patrones:

```python
class Pedido:
    def __init__(self, id, cliente, productos):
        self.id = id
        self.cliente = cliente
        self.productos = productos
        self.estado = "pendiente"
        self.observadores = []
    
    def agregar_observador(self, observador):
        self.observadores.append(observador)
    
    def cambiar_estado(self, nuevo_estado):
        estado_anterior = self.estado
        self.estado = nuevo_estado
        self.notificar_observadores(estado_anterior, nuevo_estado)
    
    def notificar_observadores(self, estado_anterior, nuevo_estado):
        for observador in self.observadores:
            observador.actualizar(self, estado_anterior, nuevo_estado)

class ObservadorPedido:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def actualizar(self, pedido, estado_anterior, nuevo_estado):
        print(f"{self.nombre}: Pedido {pedido.id} cambió de {estado_anterior} a {nuevo_estado}")

class EstrategiaEnvio(ABC):
    @abstractmethod
    def calcular_costo(self, pedido):
        pass
    
    @abstractmethod
    def estimar_tiempo(self, pedido):
        pass

class EnvioEstandar(EstrategiaEnvio):
    def calcular_costo(self, pedido):
        return 5.0
    
    def estimar_tiempo(self, pedido):
        return "3-5 días hábiles"

class EnvioExpress(EstrategiaEnvio):
    def calcular_costo(self, pedido):
        return 15.0
    
    def estimar_tiempo(self, pedido):
        return "1-2 días hábiles"

class GestorPedidos:
    def __init__(self):
        self.pedidos = {}
        self.estrategia_envio = EnvioEstandar()
    
    def crear_pedido(self, id, cliente, productos):
        pedido = Pedido(id, cliente, productos)
        
        # Agregar observadores
        observador_cliente = ObservadorPedido("Cliente")
        observador_almacen = ObservadorPedido("Almacén")
        
        pedido.agregar_observador(observador_cliente)
        pedido.agregar_observador(observador_almacen)
        
        self.pedidos[id] = pedido
        return pedido
    
    def cambiar_estrategia_envio(self, nueva_estrategia):
        self.estrategia_envio = nueva_estrategia
    
    def procesar_pedido(self, id_pedido):
        if id_pedido in self.pedidos:
            pedido = self.pedidos[id_pedido]
            
            costo_envio = self.estrategia_envio.calcular_costo(pedido)
            tiempo_envio = self.estrategia_envio.estimar_tiempo(pedido)
            
            print(f"Procesando pedido {id_pedido}")
            print(f"Costo de envío: ${costo_envio}")
            print(f"Tiempo estimado: {tiempo_envio}")
            
            pedido.cambiar_estado("procesando")
            return True
        return False

# Uso del sistema
gestor = GestorPedidos()

# Crear pedido
pedido = gestor.crear_pedido(1, "Juan Pérez", ["Laptop", "Mouse"])
print(f"Pedido creado: {pedido.id}")

# Procesar con envío estándar
gestor.procesar_pedido(1)

# Cambiar a envío express
gestor.cambiar_estrategia_envio(EnvioExpress())
gestor.procesar_pedido(1)

# Cambiar estado del pedido
pedido.cambiar_estado("enviado")
pedido.cambiar_estado("entregado")
```

## Resumen

En esta clase hemos explorado:

1. **Patrón Singleton** para garantizar una única instancia
2. **Patrón Factory** para crear objetos sin especificar su clase
3. **Patrón Observer** para notificaciones automáticas
4. **Patrón Strategy** para algoritmos intercambiables
5. **Patrón Command** para encapsular solicitudes
6. **Patrón Template Method** para definir algoritmos

Los patrones de diseño proporcionan soluciones probadas para problemas comunes. En la siguiente clase exploraremos el Manejo Avanzado de Excepciones.

## Navegación

- **Anterior**: [Clase 4: Descriptores y Propiedades](clase_4_descriptores_propiedades.md)
- **Siguiente**: [Clase 6: Manejo Avanzado de Excepciones](clase_6_excepciones_avanzadas.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
