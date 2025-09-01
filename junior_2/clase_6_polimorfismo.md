# 🎭 Clase 6: Polimorfismo

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 5: Herencia](clase_5_herencia.md)
- **➡️ Siguiente**: [Clase 7: Encapsulación](clase_7_encapsulacion.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Comprender el concepto de polimorfismo en POO
- Implementar polimorfismo de métodos
- Entender el polimorfismo de objetos
- Crear interfaces y clases abstractas
- Aplicar duck typing en Python
- Usar polimorfismo en sistemas reales

---

## 📖 Contenido Teórico

### 1. Concepto de Polimorfismo

El **polimorfismo** es la capacidad de objetos de diferentes clases de responder al mismo mensaje de manera diferente. Permite tratar objetos de diferentes tipos de manera uniforme.

#### **1.1 Polimorfismo Básico**

```python
class Animal:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def hacer_sonido(self):
        """Método que será sobrescrito por las clases hijas"""
        return f"{self.nombre} hace un sonido"

class Perro(Animal):
    def hacer_sonido(self):
        """Sobrescribe el método de la clase padre"""
        return f"{self.nombre} ladra: ¡Guau! ¡Guau!"

class Gato(Animal):
    def hacer_sonido(self):
        """Sobrescribe el método de la clase padre"""
        return f"{self.nombre} maúlla: ¡Miau! ¡Miau!"

class Vaca(Animal):
    def hacer_sonido(self):
        """Sobrescribe el método de la clase padre"""
        return f"{self.nombre} muge: ¡Muuu!"

class Pato(Animal):
    def hacer_sonido(self):
        """Sobrescribe el método de la clase padre"""
        return f"{self.nombre} grazna: ¡Cuac! ¡Cuac!"

# Crear diferentes tipos de animales
animales = [
    Perro("Buddy"),
    Gato("Whiskers"),
    Vaca("Bessie"),
    Pato("Donald")
]

print("=== POLIMORFISMO DE SONIDOS ===")
# Todos los animales responden al mismo mensaje
for animal in animales:
    print(animal.hacer_sonido())

# Función que usa polimorfismo
def hacer_concierto_animales(lista_animales):
    """Función que trata a todos los animales de manera uniforme"""
    print("🎵 CONCIERTO DE ANIMALES 🎵")
    for animal in lista_animales:
        print(f"  {animal.hacer_sonido()}")
    print("🎵 FIN DEL CONCIERTO 🎵")

print(f"\n")
hacer_concierto_animales(animales)

# Polimorfismo en funciones
def describir_animal(animal):
    """Función que acepta cualquier tipo de Animal"""
    return f"Animal: {animal.nombre} - Sonido: {animal.hacer_sonido()}"

print(f"\n=== DESCRIPCIONES ===")
for animal in animales:
    print(describir_animal(animal))
```

#### **1.2 Polimorfismo con Métodos Especiales**

```python
class Forma:
    def __init__(self, nombre):
        self.nombre = nombre
    
    def area(self):
        """Método que será sobrescrito"""
        pass
    
    def perimetro(self):
        """Método que será sobrescrito"""
        pass
    
    def __str__(self):
        return f"{self.nombre} - Área: {self.area():.2f}, Perímetro: {self.perimetro():.2f}"
    
    def __lt__(self, otro):
        """Comparar formas por área"""
        return self.area() < otro.area()
    
    def __eq__(self, otro):
        """Comparar formas por área"""
        return self.area() == otro.area()

class Rectangulo(Forma):
    def __init__(self, base, altura):
        super().__init__("Rectángulo")
        self.base = base
        self.altura = altura
    
    def area(self):
        return self.base * self.altura
    
    def perimetro(self):
        return 2 * (self.base + self.altura)

class Circulo(Forma):
    def __init__(self, radio):
        super().__init__("Círculo")
        self.radio = radio
    
    def area(self):
        import math
        return math.pi * self.radio ** 2
    
    def perimetro(self):
        import math
        return 2 * math.pi * self.radio

class Triangulo(Forma):
    def __init__(self, base, altura):
        super().__init__("Triángulo")
        self.base = base
        self.altura = altura
    
    def area(self):
        return 0.5 * self.base * self.altura
    
    def perimetro(self):
        # Aproximación simple para triángulo rectángulo
        import math
        hipotenusa = math.sqrt(self.base ** 2 + self.altura ** 2)
        return self.base + self.altura + hipotenusa

# Crear diferentes formas
formas = [
    Rectangulo(5, 3),
    Circulo(4),
    Triangulo(6, 4),
    Rectangulo(4, 4),
    Circulo(3)
]

print("=== FORMAS CREADAS ===")
for forma in formas:
    print(forma)

# Polimorfismo en operaciones
def calcular_total_areas(lista_formas):
    """Función que suma áreas de diferentes formas"""
    total = sum(forma.area() for forma in lista_formas)
    return f"Área total de todas las formas: {total:.2f}"

def encontrar_forma_mayor(lista_formas):
    """Función que encuentra la forma con mayor área"""
    if lista_formas:
        mayor = max(lista_formas)
        return f"Forma con mayor área: {mayor.nombre} ({mayor.area():.2f})"
    return "No hay formas para comparar"

def ordenar_formas_por_area(lista_formas):
    """Función que ordena formas por área"""
    ordenadas = sorted(lista_formas)
    resultado = "Formas ordenadas por área (menor a mayor):\n"
    for forma in ordenadas:
        resultado += f"  {forma.nombre}: {forma.area():.2f}\n"
    return resultado

print(f"\n=== OPERACIONES POLIMÓRFICAS ===")
print(calcular_total_areas(formas))
print(f"\n{encontrar_forma_mayor(formas)}")
print(f"\n{ordenar_formas_por_area(formas)}")

# Comparaciones polimórficas
print(f"\n=== COMPARACIONES ===")
rect1 = Rectangulo(5, 3)
rect2 = Rectangulo(4, 4)
circ = Circulo(3)

print(f"¿rect1 < rect2? {rect1 < rect2}")
print(f"¿rect1 == rect2? {rect1 == rect2}")
print(f"¿rect2 < circ? {rect2 < circ}")
```

### 2. Polimorfismo de Objetos

#### **2.1 Colecciones Polimórficas**

```python
class Empleado:
    def __init__(self, nombre, salario):
        self.nombre = nombre
        self.salario = salario
    
    def calcular_salario_mensual(self):
        return self.salario
    
    def __str__(self):
        return f"{self.nombre} - ${self.salario:.2f}/mes"

class EmpleadoTiempoCompleto(Empleado):
    def __init__(self, nombre, salario, departamento):
        super().__init__(nombre, salario)
        self.departamento = departamento
    
    def calcular_salario_mensual(self):
        return self.salario
    
    def __str__(self):
        return f"{self.nombre} ({self.departamento}) - ${self.salario:.2f}/mes"

class EmpleadoTiempoParcial(Empleado):
    def __init__(self, nombre, salario, horas_semana):
        super().__init__(nombre, salario)
        self.horas_semana = horas_semana
    
    def calcular_salario_mensual(self):
        # Salario proporcional a las horas trabajadas
        factor = self.horas_semana / 40
        return self.salario * factor
    
    def __str__(self):
        return f"{self.nombre} ({self.horas_semana}h/semana) - ${self.calcular_salario_mensual():.2f}/mes"

class Consultor(Empleado):
    def __init__(self, nombre, tarifa_hora, horas_proyecto):
        super().__init__(nombre, 0)  # Salario base 0
        self.tarifa_hora = tarifa_hora
        self.horas_proyecto = horas_proyecto
    
    def calcular_salario_mensual(self):
        # Salario basado en horas del proyecto
        return self.tarifa_hora * self.horas_proyecto
    
    def __str__(self):
        return f"{self.nombre} (Consultor) - ${self.calcular_salario_mensual():.2f}/mes"

# Crear diferentes tipos de empleados
empleados = [
    EmpleadoTiempoCompleto("Ana García", 50000, "Desarrollo"),
    EmpleadoTiempoCompleto("Carlos López", 60000, "Diseño"),
    EmpleadoTiempoParcial("María Rodríguez", 40000, 20),
    EmpleadoTiempoParcial("Juan Pérez", 35000, 25),
    Consultor("Laura Martínez", 75, 160),
    Consultor("Pedro Sánchez", 90, 120)
]

print("=== EMPLEADOS CREADOS ===")
for empleado in empleados:
    print(empleado)

# Funciones polimórficas
def calcular_nomina_total(lista_empleados):
    """Calcula la nómina total de todos los empleados"""
    total = sum(empleado.calcular_salario_mensual() for empleado in lista_empleados)
    return f"Nómina total mensual: ${total:,.2f}"

def encontrar_empleado_mayor_salario(lista_empleados):
    """Encuentra el empleado con mayor salario"""
    if lista_empleados:
        mayor = max(lista_empleados, key=lambda e: e.calcular_salario_mensual())
        return f"Empleado con mayor salario: {mayor.nombre} - ${mayor.calcular_salario_mensual():.2f}"
    return "No hay empleados"

def calcular_promedio_salarios(lista_empleados):
    """Calcula el salario promedio"""
    if lista_empleados:
        promedio = sum(e.calcular_salario_mensual() for e in lista_empleados) / len(lista_empleados)
        return f"Salario promedio mensual: ${promedio:,.2f}"
    return "No hay empleados"

def agrupar_por_tipo(lista_empleados):
    """Agrupa empleados por tipo"""
    grupos = {}
    for empleado in lista_empleados:
        tipo = empleado.__class__.__name__
        if tipo not in grupos:
            grupos[tipo] = []
        grupos[tipo].append(empleado)
    
    resultado = "Empleados agrupados por tipo:\n"
    for tipo, lista in grupos.items():
        resultado += f"\n{tipo}:\n"
        for emp in lista:
            resultado += f"  {emp}\n"
    return resultado

print(f"\n=== OPERACIONES POLIMÓRFICAS ===")
print(calcular_nomina_total(empleados))
print(f"\n{encontrar_empleado_mayor_salario(empleados)}")
print(f"\n{calcular_promedio_salarios(empleados)}")
print(f"\n{agrupar_por_tipo(empleados)}")
```

#### **2.2 Polimorfismo en Métodos de Clase**

```python
class Documento:
    def __init__(self, titulo, autor):
        self.titulo = titulo
        self.autor = autor
        self.fecha_creacion = "2024-01-01"
    
    def generar_resumen(self):
        """Método que será sobrescrito"""
        return f"Documento: {self.titulo} por {self.autor}"
    
    @classmethod
    def crear_desde_dict(cls, datos):
        """Método de clase que será sobrescrito"""
        return cls(datos['titulo'], datos['autor'])
    
    def __str__(self):
        return self.generar_resumen()

class Libro(Documento):
    def __init__(self, titulo, autor, isbn, paginas):
        super().__init__(titulo, autor)
        self.isbn = isbn
        self.paginas = paginas
    
    def generar_resumen(self):
        return f"Libro: {self.titulo} por {self.autor} (ISBN: {self.isbn}, {self.paginas} páginas)"
    
    @classmethod
    def crear_desde_dict(cls, datos):
        return cls(datos['titulo'], datos['autor'], datos['isbn'], datos['paginas'])
    
    def calcular_tiempo_lectura(self, paginas_por_hora=30):
        """Método específico de Libro"""
        horas = self.paginas / paginas_por_hora
        return f"Tiempo estimado de lectura: {horas:.1f} horas"

class Articulo(Documento):
    def __init__(self, titulo, autor, revista, volumen):
        super().__init__(titulo, autor)
        self.revista = revista
        self.volumen = volumen
    
    def generar_resumen(self):
        return f"Artículo: {self.titulo} por {self.autor} en {self.revista} Vol.{self.volumen}"
    
    @classmethod
    def crear_desde_dict(cls, datos):
        return cls(datos['titulo'], datos['autor'], datos['revista'], datos['volumen'])
    
    def citar(self):
        """Método específico de Articulo"""
        return f"{self.autor} ({self.fecha_creacion}). {self.titulo}. {self.revista}, {self.volumen}."

class Tesis(Documento):
    def __init__(self, titulo, autor, universidad, año):
        super().__init__(titulo, autor)
        self.universidad = universidad
        self.año = año
    
    def generar_resumen(self):
        return f"Tesis: {self.titulo} por {self.autor} en {self.universidad} ({self.año})"
    
    @classmethod
    def crear_desde_dict(cls, datos):
        return cls(datos['titulo'], datos['autor'], datos['universidad'], datos['año'])
    
    def formato_academico(self):
        """Método específico de Tesis"""
        return f"Tesis doctoral presentada en {self.universidad} en {self.año}"

# Crear documentos usando métodos de clase
datos_libro = {
    'titulo': 'Python para Principiantes',
    'autor': 'Ana García',
    'isbn': '978-1234567890',
    'paginas': 300
}

datos_articulo = {
    'titulo': 'Machine Learning en Python',
    'autor': 'Carlos López',
    'revista': 'Revista de Programación',
    'volumen': '15'
}

datos_tesis = {
    'titulo': 'Análisis de Algoritmos de Ordenamiento',
    'autor': 'María Rodríguez',
    'universidad': 'Universidad de Madrid',
    'año': '2024'
}

# Crear documentos usando métodos de clase (polimórfico)
documentos = [
    Libro.crear_desde_dict(datos_libro),
    Articulo.crear_desde_dict(datos_articulo),
    Tesis.crear_desde_dict(datos_tesis)
]

print("=== DOCUMENTOS CREADOS ===")
for doc in documentos:
    print(doc)

# Función polimórfica que procesa cualquier tipo de documento
def procesar_documento(documento):
    """Función que procesa cualquier tipo de documento"""
    print(f"\n=== PROCESANDO: {documento.__class__.__name__} ===")
    print(f"Resumen: {documento.generar_resumen()}")
    
    # Usar métodos específicos según el tipo
    if isinstance(documento, Libro):
        print(documento.calcular_tiempo_lectura())
    elif isinstance(documento, Articulo):
        print(f"Cita: {documento.citar()}")
    elif isinstance(documento, Tesis):
        print(documento.formato_academico())

print(f"\n=== PROCESAMIENTO POLIMÓRFICO ===")
for doc in documentos:
    procesar_documento(doc)
```

### 3. Interfaces y Clases Abstractas

#### **3.1 Clases Abstractas con `abc`**

```python
from abc import ABC, abstractmethod
import math

class FormaGeometrica(ABC):
    """Clase abstracta para formas geométricas"""
    
    def __init__(self, nombre):
        self.nombre = nombre
    
    @abstractmethod
    def area(self):
        """Método abstracto que debe ser implementado"""
        pass
    
    @abstractmethod
    def perimetro(self):
        """Método abstracto que debe ser implementado"""
        pass
    
    def info(self):
        """Método concreto que usa métodos abstractos"""
        return f"{self.nombre} - Área: {self.area():.2f}, Perímetro: {self.perimetro():.2f}"
    
    def es_mayor_que(self, otra_forma):
        """Método concreto que compara formas"""
        if isinstance(otra_forma, FormaGeometrica):
            return self.area() > otra_forma.area()
        return False

class RectanguloConcreto(FormaGeometrica):
    def __init__(self, base, altura):
        super().__init__("Rectángulo")
        self.base = base
        self.altura = altura
    
    def area(self):
        return self.base * self.altura
    
    def perimetro(self):
        return 2 * (self.base + self.altura)

class CirculoConcreto(FormaGeometrica):
    def __init__(self, radio):
        super().__init__("Círculo")
        self.radio = radio
    
    def area(self):
        return math.pi * self.radio ** 2
    
    def perimetro(self):
        return 2 * math.pi * self.radio

class TrianguloConcreto(FormaGeometrica):
    def __init__(self, base, altura):
        super().__init__("Triángulo")
        self.base = base
        self.altura = altura
    
    def area(self):
        return 0.5 * self.base * self.altura
    
    def perimetro(self):
        # Aproximación para triángulo rectángulo
        hipotenusa = math.sqrt(self.base ** 2 + self.altura ** 2)
        return self.base + self.altura + hipotenusa

# Crear formas concretas
formas_concretas = [
    RectanguloConcreto(5, 3),
    CirculoConcreto(4),
    TrianguloConcreto(6, 4)
]

print("=== FORMAS CONCRETAS ===")
for forma in formas_concretas:
    print(forma.info())

# Función polimórfica que trabaja con la clase abstracta
def analizar_formas(lista_formas):
    """Función que analiza cualquier lista de formas geométricas"""
    if not lista_formas:
        return "No hay formas para analizar"
    
    total_area = sum(f.area() for f in lista_formas)
    total_perimetro = sum(f.perimetro() for f in lista_formas)
    mayor = max(lista_formas, key=lambda f: f.area())
    menor = min(lista_formas, key=lambda f: f.area())
    
    resultado = f"ANÁLISIS DE FORMAS:\n"
    resultado += f"Total de formas: {len(lista_formas)}\n"
    resultado += f"Área total: {total_area:.2f}\n"
    resultado += f"Perímetro total: {total_perimetro:.2f}\n"
    resultado += f"Forma con mayor área: {mayor.nombre} ({mayor.area():.2f})\n"
    resultado += f"Forma con menor área: {menor.nombre} ({menor.area():.2f})"
    
    return resultado

print(f"\n{analizar_formas(formas_concretas)}")

# Intentar crear instancia de clase abstracta (fallará)
try:
    forma_abstracta = FormaGeometrica("Abstracta")
except TypeError as e:
    print(f"\nError al crear clase abstracta: {e}")
```

#### **3.2 Interfaces con Métodos Abstractos**

```python
from abc import ABC, abstractmethod

class Reproducible(ABC):
    """Interfaz para elementos que se pueden reproducir"""
    
    @abstractmethod
    def reproducir(self):
        """Método abstracto para reproducir"""
        pass
    
    @abstractmethod
    def pausar(self):
        """Método abstracto para pausar"""
        pass
    
    @abstractmethod
    def detener(self):
        """Método abstracto para detener"""
        pass
    
    @abstractmethod
    def obtener_duracion(self):
        """Método abstracto para obtener duración"""
        pass

class ArchivoAudio(Reproducible):
    """Implementa la interfaz Reproducible para archivos de audio"""
    
    def __init__(self, nombre, duracion_segundos, formato):
        self.nombre = nombre
        self.duracion_segundos = duracion_segundos
        self.formato = formato
        self.reproduciendo = False
        self.pausado = False
    
    def reproducir(self):
        if not self.reproduciendo:
            self.reproduciendo = True
            self.pausado = False
            return f"Reproduciendo audio: {self.nombre}"
        return f"El audio {self.nombre} ya está reproduciéndose"
    
    def pausar(self):
        if self.reproduciendo and not self.pausado:
            self.pausado = True
            return f"Audio pausado: {self.nombre}"
        return f"No se puede pausar {self.nombre}"
    
    def detener(self):
        if self.reproduciendo:
            self.reproduciendo = False
            self.pausado = False
            return f"Audio detenido: {self.nombre}"
        return f"El audio {self.nombre} no está reproduciéndose"
    
    def obtener_duracion(self):
        minutos = self.duracion_segundos // 60
        segundos = self.duracion_segundos % 60
        return f"{minutos}:{segundos:02d}"
    
    def info(self):
        estado = "Reproduciendo" if self.reproduciendo else "Detenido"
        if self.pausado:
            estado = "Pausado"
        return f"Audio: {self.nombre} ({self.formato}) - Duración: {self.obtener_duracion()} - Estado: {estado}"

class Video(Reproducible):
    """Implementa la interfaz Reproducible para videos"""
    
    def __init__(self, nombre, duracion_segundos, resolucion):
        self.nombre = nombre
        self.duracion_segundos = duracion_segundos
        self.resolucion = resolucion
        self.reproduciendo = False
        self.pausado = False
    
    def reproducir(self):
        if not self.reproduciendo:
            self.reproduciendo = True
            self.pausado = False
            return f"Reproduciendo video: {self.nombre} ({self.resolucion})"
        return f"El video {self.nombre} ya está reproduciéndose"
    
    def pausar(self):
        if self.reproduciendo and not self.pausado:
            self.pausado = True
            return f"Video pausado: {self.nombre}"
        return f"No se puede pausar {self.nombre}"
    
    def detener(self):
        if self.reproduciendo:
            self.reproduciendo = False
            self.pausado = False
            return f"Video detenido: {self.nombre}"
        return f"El video {self.nombre} no está reproduciéndose"
    
    def obtener_duracion(self):
        minutos = self.duracion_segundos // 60
        segundos = self.duracion_segundos % 60
        return f"{minutos}:{segundos:02d}"
    
    def info(self):
        estado = "Reproduciendo" if self.reproduciendo else "Detenido"
        if self.pausado:
            estado = "Pausado"
        return f"Video: {self.nombre} ({self.resolucion}) - Duración: {self.obtener_duracion()} - Estado: {estado}"

# Crear elementos reproducibles
elementos = [
    ArchivoAudio("Canción 1.mp3", 180, "MP3"),
    ArchivoAudio("Podcast.mp3", 3600, "MP3"),
    Video("Tutorial.mp4", 1200, "1080p"),
    Video("Película.mp4", 7200, "4K")
]

print("=== ELEMENTOS REPRODUCIBLES ===")
for elemento in elementos:
    print(elemento.info())

# Función polimórfica que trabaja con la interfaz
def control_reproductor(elemento):
    """Función que controla cualquier elemento reproducible"""
    print(f"\n=== CONTROLANDO: {elemento.__class__.__name__} ===")
    print(elemento.reproducir())
    print(elemento.pausar())
    print(elemento.reproducir())
    print(elemento.detener())

print(f"\n=== CONTROL REPRODUCTOR ===")
for elemento in elementos:
    control_reproductor(elemento)
    print(elemento.info())
```

### 4. Duck Typing

#### **4.1 Concepto de Duck Typing**

```python
class Reproductor:
    """Clase que puede reproducir cualquier objeto con métodos específicos"""
    
    def __init__(self, nombre):
        self.nombre = nombre
        self.elemento_actual = None
    
    def cargar_elemento(self, elemento):
        """Carga un elemento para reproducir (duck typing)"""
        # Verifica que el elemento tenga los métodos necesarios
        if hasattr(elemento, 'reproducir') and hasattr(elemento, 'detener'):
            self.elemento_actual = elemento
            return f"Elemento cargado en {self.nombre}: {elemento.nombre if hasattr(elemento, 'nombre') else 'Elemento'}"
        else:
            return f"El elemento no es compatible con {self.nombre}"
    
    def reproducir(self):
        """Reproduce el elemento cargado"""
        if self.elemento_actual:
            return self.elemento_actual.reproducir()
        return f"No hay elemento cargado en {self.nombre}"
    
    def detener(self):
        """Detiene la reproducción"""
        if self.elemento_actual:
            return self.elemento_actual.detener()
        return f"No hay elemento cargado en {self.nombre}"
    
    def info(self):
        if self.elemento_actual:
            return f"{self.nombre} - Elemento: {self.elemento_actual.nombre if hasattr(self.elemento_actual, 'nombre') else 'Elemento'}"
        return f"{self.nombre} - Sin elemento cargado"

# Clases que no heredan de una interfaz común pero tienen métodos compatibles
class Cancion:
    def __init__(self, titulo, artista, duracion):
        self.titulo = titulo
        self.artista = artista
        self.duracion = duracion
        self.reproduciendo = False
    
    def reproducir(self):
        if not self.reproduciendo:
            self.reproduciendo = True
            return f"🎵 Reproduciendo: {self.titulo} - {self.artista}"
        return f"La canción {self.titulo} ya está reproduciéndose"
    
    def detener(self):
        if self.reproduciendo:
            self.reproduciendo = False
            return f"⏹️ Detenida: {self.titulo}"
        return f"La canción {self.titulo} no está reproduciéndose"
    
    @property
    def nombre(self):
        return f"{self.titulo} - {self.artista}"

class Pelicula:
    def __init__(self, titulo, director, duracion):
        self.titulo = titulo
        self.director = director
        self.duracion = duracion
        self.reproduciendo = False
    
    def reproducir(self):
        if not self.reproduciendo:
            self.reproduciendo = True
            return f"🎬 Reproduciendo: {self.titulo} - Dirigida por {self.director}"
        return f"La película {self.titulo} ya está reproduciéndose"
    
    def detener(self):
        if self.reproduciendo:
            self.reproduciendo = False
            return f"⏹️ Detenida: {self.titulo}"
        return f"La película {self.titulo} no está reproduciéndose"
    
    @property
    def nombre(self):
        return f"{self.titulo} ({self.director})"

class DocumentoTexto:
    def __init__(self, titulo, contenido):
        self.titulo = titulo
        self.contenido = contenido
    
    # Esta clase NO tiene métodos reproducir/detener
    # No es compatible con el reproductor

# Crear elementos de diferentes tipos
cancion = Cancion("Bohemian Rhapsody", "Queen", "5:55")
pelicula = Pelicula("El Padrino", "Francis Ford Coppola", "2:55:00")
documento = DocumentoTexto("Manual de Python", "Contenido del manual...")

# Crear reproductor
reproductor = Reproductor("Mi Reproductor Universal")

print("=== DUCK TYPING EN ACCIÓN ===")

# Cargar canción (compatible)
print(reproductor.cargar_elemento(cancion))
print(reproductor.info())
print(reproductor.reproducir())
print(reproductor.detener())

# Cargar película (compatible)
print(f"\n{reproductor.cargar_elemento(pelicula)}")
print(reproductor.info())
print(reproductor.reproducir())
print(reproductor.detener())

# Intentar cargar documento (no compatible)
print(f"\n{reproductor.cargar_elemento(documento)}")
print(reproductor.info())

# Función que usa duck typing
def probar_compatibilidad(elemento):
    """Función que verifica si un elemento es compatible"""
    metodos_requeridos = ['reproducir', 'detener']
    metodos_faltantes = [metodo for metodo in metodos_requeridos if not hasattr(elemento, metodo)]
    
    if not metodos_faltantes:
        return f"✅ {elemento.nombre if hasattr(elemento, 'nombre') else 'Elemento'} es compatible"
    else:
        return f"❌ {elemento.nombre if hasattr(elemento, 'nombre') else 'Elemento'} no es compatible. Faltan: {', '.join(metodos_faltantes)}"

print(f"\n=== VERIFICACIÓN DE COMPATIBILIDAD ===")
print(probar_compatibilidad(cancion))
print(probar_compatibilidad(pelicula))
print(probar_compatibilidad(documento))
```

---

## 📝 Ejercicios Prácticos

### **Ejercicio 1: Sistema de Pagos Polimórfico**

Crea un sistema de pagos con diferentes métodos:

```python
from abc import ABC, abstractmethod

class MetodoPago(ABC):
    def __init__(self, nombre):
        # Constructor
        pass
    
    @abstractmethod
    def procesar_pago(self, monto):
        # Método abstracto
        pass
    
    @abstractmethod
    def verificar_disponibilidad(self):
        # Método abstracto
        pass

class TarjetaCredito(MetodoPago):
    def __init__(self, nombre, numero, cvv):
        # Implementar constructor
        pass
    
    def procesar_pago(self, monto):
        # Implementar pago con tarjeta
        pass
    
    def verificar_disponibilidad(self):
        # Verificar si la tarjeta está disponible
        pass

class PayPal(MetodoPago):
    def __init__(self, nombre, email):
        # Implementar constructor
        pass
    
    def procesar_pago(self, monto):
        # Implementar pago con PayPal
        pass
    
    def verificar_disponibilidad(self):
        # Verificar si la cuenta está disponible
        pass

class TransferenciaBancaria(MetodoPago):
    def __init__(self, nombre, cuenta_bancaria):
        # Implementar constructor
        pass
    
    def procesar_pago(self, monto):
        # Implementar transferencia
        pass
    
    def verificar_disponibilidad(self):
        # Verificar si la cuenta está disponible
        pass

# Función polimórfica
def procesar_compra(metodo_pago, monto):
    # Implementar lógica de compra
    pass

# Probar el sistema
tarjeta = TarjetaCredito("Ana García", "1234-5678-9012-3456", "123")
paypal = PayPal("Carlos López", "carlos@email.com")
transferencia = TransferenciaBancaria("María Rodríguez", "ES91 2100 0418 4502 0005 1332")

metodos = [tarjeta, paypal, transferencia]
for metodo in metodos:
    procesar_compra(metodo, 100.50)
```

### **Ejercicio 2: Sistema de Notificaciones Polimórfico**

Implementa un sistema de notificaciones:

```python
from abc import ABC, abstractmethod

class Notificacion(ABC):
    def __init__(self, destinatario, mensaje):
        # Constructor
        pass
    
    @abstractmethod
    def enviar(self):
        # Método abstracto
        pass
    
    @abstractmethod
    def verificar_estado(self):
        # Método abstracto
        pass

class Email(Notificacion):
    def __init__(self, destinatario, mensaje, asunto):
        # Implementar constructor
        pass
    
    def enviar(self):
        # Implementar envío por email
        pass
    
    def verificar_estado(self):
        # Verificar estado del email
        pass

class SMS(Notificacion):
    def __init__(self, destinatario, mensaje):
        # Implementar constructor
        pass
    
    def enviar(self):
        # Implementar envío por SMS
        pass
    
    def verificar_estado(self):
        # Verificar estado del SMS
        pass

class Push(Notificacion):
    def __init__(self, destinatario, mensaje, aplicacion):
        # Implementar constructor
        pass
    
    def enviar(self):
        # Implementar notificación push
        pass
    
    def verificar_estado(self):
        # Verificar estado de la notificación
        pass

# Función polimórfica
def enviar_notificaciones(lista_notificaciones):
    # Implementar envío masivo
    pass

# Probar el sistema
email = Email("usuario@email.com", "Bienvenido!", "Saludo")
sms = SMS("+34 123 456 789", "Tu código de verificación es: 123456")
push = Push("user123", "Nueva actualización disponible", "MiApp")

notificaciones = [email, sms, push]
enviar_notificaciones(notificaciones)
```

### **Ejercicio 3: Sistema de Formas con Duck Typing**

Crea un sistema de formas usando duck typing:

```python
class CalculadoraFormas:
    def __init__(self):
        self.formas = []
    
    def agregar_forma(self, forma):
        # Verificar que la forma tenga métodos necesarios
        if hasattr(forma, 'area') and hasattr(forma, 'perimetro'):
            self.formas.append(forma)
            return f"Forma agregada: {forma.nombre if hasattr(forma, 'nombre') else 'Forma'}"
        else:
            return f"La forma no es compatible (debe tener métodos 'area' y 'perimetro')"
    
    def calcular_areas_totales(self):
        # Calcular área total de todas las formas
        pass
    
    def encontrar_mayor(self):
        # Encontrar forma con mayor área
        pass

# Crear formas con diferentes implementaciones
class Cuadrado:
    def __init__(self, lado):
        self.lado = lado
        self.nombre = "Cuadrado"
    
    def area(self):
        return self.lado ** 2
    
    def perimetro(self):
        return 4 * self.lado

class Elipse:
    def __init__(self, radio_mayor, radio_menor):
        self.radio_mayor = radio_mayor
        self.radio_menor = radio_menor
        self.nombre = "Elipse"
    
    def area(self):
        import math
        return math.pi * self.radio_mayor * self.radio_menor
    
    def perimetro(self):
        # Aproximación del perímetro de elipse
        import math
        a, b = self.radio_mayor, self.radio_menor
        return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))

# Probar el sistema
calculadora = CalculadoraFormas()
cuadrado = Cuadrado(5)
elipse = Elipse(4, 3)

print(calculadora.agregar_forma(cuadrado))
print(calculadora.agregar_forma(elipse))
print(calculadora.calcular_areas_totales())
print(calculadora.encontrar_mayor())
```

---

## 🎯 Proyecto de la Clase

### **Sistema de Gestión de Medios con Polimorfismo**

Crea un sistema que implemente:

```python
from abc import ABC, abstractmethod

class Medio(ABC):
    def __init__(self, titulo, autor):
        # Clase abstracta base
        pass
    
    @abstractmethod
    def reproducir(self):
        # Método abstracto
        pass
    
    @abstractmethod
    def obtener_info(self):
        # Método abstracto
        pass

class Audio(Medio):
    def __init__(self, titulo, autor, duracion, formato):
        # Implementar constructor
        pass
    
    def reproducir(self):
        # Implementar reproducción de audio
        pass
    
    def obtener_info(self):
        # Implementar información de audio
        pass

class Video(Medio):
    def __init__(self, titulo, autor, duracion, resolucion):
        # Implementar constructor
        pass
    
    def reproducir(self):
        # Implementar reproducción de video
        pass
    
    def obtener_info(self):
        # Implementar información de video
        pass

class BibliotecaMedios:
    def __init__(self, nombre):
        # Constructor
        pass
    
    def agregar_medio(self, medio):
        # Agregar medio a la biblioteca
        pass
    
    def reproducir_todo(self):
        # Reproducir todos los medios
        pass
    
    def buscar_por_titulo(self, titulo):
        # Buscar medio por título
        pass

# Implementar y probar el sistema completo
```

---

## 🔍 Casos de Uso Real

### **1. Frameworks Web**
```python
class ModeloBase(ABC):
    @abstractmethod
    def guardar(self):
        pass
    
    @abstractmethod
    def eliminar(self):
        pass

class Usuario(ModeloBase):
    def guardar(self):
        # Lógica de guardado
        pass
    
    def eliminar(self):
        # Lógica de eliminación
        pass
```

### **2. APIs y Servicios**
```python
class ServicioBase(ABC):
    @abstractmethod
    def procesar(self, datos):
        pass

class ServicioUsuario(ServicioBase):
    def procesar(self, datos):
        # Procesar datos de usuario
        pass
```

---

## 📚 Recursos Adicionales

- [Python ABC (Abstract Base Classes)](https://docs.python.org/3/library/abc.html)
- [Python Polymorphism](https://docs.python.org/3/tutorial/classes.html#inheritance)
- [Duck Typing in Python](https://en.wikipedia.org/wiki/Duck_typing)

---

## 🔍 Resumen de la Clase

### **Conceptos Clave:**
- ✅ El polimorfismo permite tratar objetos diferentes de manera uniforme
- ✅ Los métodos abstractos definen interfaces que deben implementarse
- ✅ Duck typing verifica métodos en tiempo de ejecución
- ✅ Las clases abstractas no se pueden instanciar directamente
- ✅ El polimorfismo facilita la extensibilidad del código
- ✅ Python usa duck typing en lugar de interfaces explícitas

### **Próximos Pasos:**
- 🔄 Completar todos los ejercicios
- 🔄 Implementar el proyecto de la clase
- 🔄 Prepararse para la siguiente clase sobre encapsulación

---

## 🚀 Siguiente Clase

En la **Clase 7: Encapsulación**, aprenderás:
- Concepto de encapsulación en POO
- Atributos privados y protegidos
- Getters y setters
- Propiedades en Python
- Control de acceso a métodos

---

**¡Excelente trabajo! Has dominado el polimorfismo! 🎉🎭**
