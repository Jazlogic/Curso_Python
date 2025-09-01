# ✨ Clase 10: Proyecto Integrador - Sistema de Gestión de Biblioteca

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 9: Decoradores Avanzados](clase_9_decoradores_avanzados.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos del Proyecto

- Integrar todos los conceptos de POO aprendidos
- Implementar herencia, polimorfismo y encapsulación
- Aplicar métodos especiales y decoradores
- Crear un sistema completo y funcional
- Practicar el diseño de software orientado a objetos

---

## 🏗️ Arquitectura del Sistema

### **Estructura de Clases**

```
Sistema de Biblioteca
├── Entidades
│   ├── Libro (clase base)
│   ├── Revista (hereda de Libro)
│   ├── DVD (hereda de Libro)
│   ├── Usuario
│   └── Prestamo
├── Gestores
│   ├── GestorLibros
│   ├── GestorUsuarios
│   └── GestorPrestamos
├── Utilidades
│   ├── Decoradores
│   └── Excepciones
└── Interfaz
    └── Biblioteca (clase principal)
```

---

## 📚 Implementación del Sistema

### **1. Clases Base y Entidades**

```python
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import List, Optional
import json

# Decoradores personalizados
def validar_estado(estados_validos):
    """Decorador que valida el estado de un objeto"""
    def decorador(funcion):
        def wrapper(self, *args, **kwargs):
            if hasattr(self, 'estado') and self.estado not in estados_validos:
                raise ValueError(f"Estado inválido. Debe ser uno de: {estados_validos}")
            return funcion(self, *args, **kwargs)
        return wrapper
    return decorador

def log_operacion(funcion):
    """Decorador que registra operaciones"""
    def wrapper(self, *args, **kwargs):
        resultado = funcion(self, *args, **kwargs)
        print(f"[LOG] {funcion.__name__} ejecutado en {self.__class__.__name__}")
        return resultado
    return wrapper

# Excepciones personalizadas
class ErrorBiblioteca(Exception):
    """Excepción base para errores de biblioteca"""
    pass

class LibroNoDisponibleError(ErrorBiblioteca):
    """Error cuando un libro no está disponible"""
    pass

class UsuarioBloqueadoError(ErrorBiblioteca):
    """Error cuando un usuario está bloqueado"""
    pass

# Clase base abstracta para materiales
class Material(ABC):
    def __init__(self, codigo: str, titulo: str, autor: str, año: int):
        self.codigo = codigo
        self.titulo = titulo
        self.autor = autor
        self.año = año
        self.estado = "disponible"
        self.fecha_adquisicion = datetime.now()
    
    @abstractmethod
    def obtener_tipo(self) -> str:
        """Retorna el tipo de material"""
        pass
    
    def __str__(self):
        return f"{self.obtener_tipo()}: {self.titulo} por {self.autor} ({self.año})"
    
    def __repr__(self):
        return f"{self.__class__.__name__}('{self.codigo}', '{self.titulo}', '{self.autor}', {self.año})"
    
    def __eq__(self, otro):
        if isinstance(otro, Material):
            return self.codigo == otro.codigo
        return False
    
    def __hash__(self):
        return hash(self.codigo)

# Clase Libro que hereda de Material
class Libro(Material):
    def __init__(self, codigo: str, titulo: str, autor: str, año: int, 
                 isbn: str, paginas: int, genero: str):
        super().__init__(codigo, titulo, autor, año)
        self.isbn = isbn
        self.paginas = paginas
        self.genero = genero
        self.prestamos = 0
    
    def obtener_tipo(self) -> str:
        return "Libro"
    
    @validar_estado(["disponible", "prestado", "mantenimiento"])
    @log_operacion
    def cambiar_estado(self, nuevo_estado: str):
        self.estado = nuevo_estado
    
    def __str__(self):
        return f"{super().__str__()} - ISBN: {self.isbn}, {self.paginas} páginas, Género: {self.genero}"

# Clase Revista que hereda de Material
class Revista(Material):
    def __init__(self, codigo: str, titulo: str, autor: str, año: int, 
                 numero: int, editorial: str):
        super().__init__(codigo, titulo, autor, año)
        self.numero = numero
        self.editorial = editorial
    
    def obtener_tipo(self) -> str:
        return "Revista"
    
    def __str__(self):
        return f"{super().__str__()} - Número: {self.numero}, Editorial: {self.editorial}"

# Clase DVD que hereda de Material
class DVD(Material):
    def __init__(self, codigo: str, titulo: str, autor: str, año: int, 
                 duracion: int, idioma: str):
        super().__init__(codigo, titulo, autor, año)
        self.duracion = duracion
        self.idioma = idioma
    
    def obtener_tipo(self) -> str:
        return "DVD"
    
    def __str__(self):
        return f"{super().__str__()} - Duración: {self.duracion} min, Idioma: {self.idioma}"

# Clase Usuario
class Usuario:
    def __init__(self, dni: str, nombre: str, email: str, tipo: str = "estudiante"):
        self.dni = dni
        self.nombre = nombre
        self.email = email
        self.tipo = tipo
        self.activo = True
        self.fecha_registro = datetime.now()
        self.prestamos_activos = []
        self.historial_prestamos = []
    
    def __str__(self):
        return f"Usuario: {self.nombre} ({self.dni}) - {self.tipo}"
    
    def __eq__(self, otro):
        if isinstance(otro, Usuario):
            return self.dni == otro.dni
        return False
    
    def __hash__(self):
        return hash(self.dni)
    
    @log_operacion
    def agregar_prestamo(self, prestamo):
        self.prestamos_activos.append(prestamo)
    
    @log_operacion
    def finalizar_prestamo(self, prestamo):
        if prestamo in self.prestamos_activos:
            self.prestamos_activos.remove(prestamo)
            self.historial_prestamos.append(prestamo)
    
    def obtener_limite_prestamos(self) -> int:
        limites = {
            "estudiante": 3,
            "profesor": 5,
            "investigador": 10
        }
        return limites.get(self.tipo, 3)
    
    def puede_prestar(self) -> bool:
        return (self.activo and 
                len(self.prestamos_activos) < self.obtener_limite_prestamos())

# Clase Prestamo
class Prestamo:
    def __init__(self, material: Material, usuario: Usuario, dias_prestamo: int = 15):
        self.material = material
        self.usuario = usuario
        self.fecha_prestamo = datetime.now()
        self.fecha_devolucion = self.fecha_prestamo + timedelta(days=dias_prestamo)
        self.devuelto = False
        self.multa = 0.0
    
    def __str__(self):
        estado = "Devuelto" if self.devuelto else "Activo"
        return f"Préstamo: {self.material.titulo} a {self.usuario.nombre} - {estado}"
    
    def calcular_multa(self) -> float:
        if self.devuelto:
            return 0.0
        
        if datetime.now() > self.fecha_devolucion:
            dias_atraso = (datetime.now() - self.fecha_devolucion).days
            self.multa = dias_atraso * 0.50  # 50 centavos por día
            return self.multa
        return 0.0
    
    @log_operacion
    def devolver(self):
        self.devuelto = True
        self.fecha_devolucion = datetime.now()
        self.material.cambiar_estado("disponible")
        self.usuario.finalizar_prestamo(self)
    
    def esta_vencido(self) -> bool:
        return datetime.now() > self.fecha_devolucion and not self.devuelto
```

### **2. Gestores del Sistema**

```python
# Gestor de Libros
class GestorLibros:
    def __init__(self):
        self.materiales = {}
        self.codigo_contador = 1000
    
    def __len__(self):
        return len(self.materiales)
    
    def __contains__(self, material):
        return material.codigo in self.materiales
    
    def __getitem__(self, codigo):
        return self.materiales.get(codigo)
    
    def __iter__(self):
        return iter(self.materiales.values())
    
    @log_operacion
    def agregar_material(self, material: Material) -> str:
        if material.codigo in self.materiales:
            raise ValueError(f"Material con código {material.codigo} ya existe")
        
        self.materiales[material.codigo] = material
        return f"Material {material.titulo} agregado exitosamente"
    
    @log_operacion
    def eliminar_material(self, codigo: str) -> str:
        if codigo not in self.materiales:
            raise ValueError(f"Material con código {codigo} no encontrado")
        
        material = self.materiales.pop(codigo)
        return f"Material {material.titulo} eliminado exitosamente"
    
    def buscar_por_titulo(self, titulo: str) -> List[Material]:
        return [m for m in self.materiales.values() 
                if titulo.lower() in m.titulo.lower()]
    
    def buscar_por_autor(self, autor: str) -> List[Material]:
        return [m for m in self.materiales.values() 
                if autor.lower() in m.autor.lower()]
    
    def buscar_por_genero(self, genero: str) -> List[Material]:
        return [m for m in self.materiales.values() 
                if isinstance(m, Libro) and genero.lower() in m.genero.lower()]
    
    def obtener_materiales_disponibles(self) -> List[Material]:
        return [m for m in self.materiales.values() if m.estado == "disponible"]
    
    def obtener_materiales_prestados(self) -> List[Material]:
        return [m for m in self.materiales.values() if m.estado == "prestado"]

# Gestor de Usuarios
class GestorUsuarios:
    def __init__(self):
        self.usuarios = {}
    
    def __len__(self):
        return len(self.usuarios)
    
    def __contains__(self, usuario):
        return usuario.dni in self.usuarios
    
    def __getitem__(self, dni):
        return self.usuarios.get(dni)
    
    def __iter__(self):
        return iter(self.usuarios.values())
    
    @log_operacion
    def registrar_usuario(self, usuario: Usuario) -> str:
        if usuario.dni in self.usuarios:
            raise ValueError(f"Usuario con DNI {usuario.dni} ya existe")
        
        self.usuarios[usuario.dni] = usuario
        return f"Usuario {usuario.nombre} registrado exitosamente"
    
    @log_operacion
    def eliminar_usuario(self, dni: str) -> str:
        if dni not in self.usuarios:
            raise ValueError(f"Usuario con DNI {dni} no encontrado")
        
        usuario = self.usuarios.pop(dni)
        return f"Usuario {usuario.nombre} eliminado exitosamente"
    
    def buscar_por_nombre(self, nombre: str) -> List[Usuario]:
        return [u for u in self.usuarios.values() 
                if nombre.lower() in u.nombre.lower()]
    
    def obtener_usuarios_activos(self) -> List[Usuario]:
        return [u for u in self.usuarios.values() if u.activo]
    
    def obtener_usuarios_con_multa(self) -> List[Usuario]:
        usuarios_con_multa = []
        for usuario in self.usuarios.values():
            for prestamo in usuario.prestamos_activos:
                if prestamo.calcular_multa() > 0:
                    usuarios_con_multa.append(usuario)
                    break
        return usuarios_con_multa

# Gestor de Préstamos
class GestorPrestamos:
    def __init__(self):
        self.prestamos = []
        self.prestamos_activos = {}
    
    def __len__(self):
        return len(self.prestamos)
    
    def __iter__(self):
        return iter(self.prestamos)
    
    @log_operacion
    def realizar_prestamo(self, material: Material, usuario: Usuario, 
                         dias_prestamo: int = 15) -> str:
        # Validaciones
        if not usuario.puede_prestar():
            raise UsuarioBloqueadoError(f"Usuario {usuario.nombre} no puede realizar préstamos")
        
        if material.estado != "disponible":
            raise LibroNoDisponibleError(f"Material {material.titulo} no está disponible")
        
        # Crear préstamo
        prestamo = Prestamo(material, usuario, dias_prestamo)
        self.prestamos.append(prestamo)
        self.prestamos_activos[material.codigo] = prestamo
        
        # Actualizar estado
        material.cambiar_estado("prestado")
        usuario.agregar_prestamo(prestamo)
        
        return f"Préstamo realizado: {material.titulo} a {usuario.nombre}"
    
    @log_operacion
    def devolver_material(self, codigo_material: str) -> str:
        if codigo_material not in self.prestamos_activos:
            raise ValueError(f"No hay préstamo activo para el material {codigo_material}")
        
        prestamo = self.prestamos_activos[codigo_material]
        prestamo.devolver()
        
        # Remover de préstamos activos
        del self.prestamos_activos[codigo_material]
        
        multa = prestamo.calcular_multa()
        if multa > 0:
            return f"Material devuelto. Multa aplicada: ${multa:.2f}"
        return "Material devuelto exitosamente"
    
    def obtener_prestamos_vencidos(self) -> List[Prestamo]:
        return [p for p in self.prestamos if p.esta_vencido()]
    
    def obtener_prestamos_usuario(self, usuario: Usuario) -> List[Prestamo]:
        return [p for p in self.prestamos if p.usuario == usuario]
    
    def calcular_ingresos_multa(self) -> float:
        return sum(p.multa for p in self.prestamos)
```

### **3. Clase Principal de la Biblioteca**

```python
# Clase principal que integra todo el sistema
class Biblioteca:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.gestor_libros = GestorLibros()
        self.gestor_usuarios = GestorUsuarios()
        self.gestor_prestamos = GestorPrestamos()
        self.fecha_creacion = datetime.now()
    
    def __str__(self):
        return f"Biblioteca '{self.nombre}' - {len(self.gestor_libros)} materiales, {len(self.gestor_usuarios)} usuarios"
    
    def __repr__(self):
        return f"Biblioteca('{self.nombre}')"
    
    # Métodos de gestión de materiales
    def agregar_libro(self, titulo: str, autor: str, año: int, isbn: str, 
                      paginas: int, genero: str) -> str:
        codigo = f"LIB{self.gestor_libros.codigo_contador}"
        self.gestor_libros.codigo_contador += 1
        
        libro = Libro(codigo, titulo, autor, año, isbn, paginas, genero)
        return self.gestor_libros.agregar_material(libro)
    
    def agregar_revista(self, titulo: str, autor: str, año: int, 
                        numero: int, editorial: str) -> str:
        codigo = f"REV{self.gestor_libros.codigo_contador}"
        self.gestor_libros.codigo_contador += 1
        
        revista = Revista(codigo, titulo, autor, año, numero, editorial)
        return self.gestor_libros.agregar_material(revista)
    
    def agregar_dvd(self, titulo: str, autor: str, año: int, 
                    duracion: int, idioma: str) -> str:
        codigo = f"DVD{self.gestor_libros.codigo_contador}"
        self.gestor_libros.codigo_contador += 1
        
        dvd = DVD(codigo, titulo, autor, año, duracion, idioma)
        return self.gestor_libros.agregar_material(dvd)
    
    # Métodos de gestión de usuarios
    def registrar_usuario(self, dni: str, nombre: str, email: str, tipo: str = "estudiante") -> str:
        usuario = Usuario(dni, nombre, email, tipo)
        return self.gestor_usuarios.registrar_usuario(usuario)
    
    # Métodos de préstamos
    def prestar_material(self, codigo_material: str, dni_usuario: str, 
                        dias_prestamo: int = 15) -> str:
        material = self.gestor_libros[codigo_material]
        if not material:
            raise ValueError(f"Material con código {codigo_material} no encontrado")
        
        usuario = self.gestor_usuarios[dni_usuario]
        if not usuario:
            raise ValueError(f"Usuario con DNI {dni_usuario} no encontrado")
        
        return self.gestor_prestamos.realizar_prestamo(material, usuario, dias_prestamo)
    
    def devolver_material(self, codigo_material: str) -> str:
        return self.gestor_prestamos.devolver_material(codigo_material)
    
    # Métodos de consulta
    def buscar_material(self, termino: str) -> List[Material]:
        """Búsqueda general en título y autor"""
        resultados = []
        resultados.extend(self.gestor_libros.buscar_por_titulo(termino))
        resultados.extend(self.gestor_libros.buscar_por_autor(termino))
        return list(set(resultados))  # Eliminar duplicados
    
    def obtener_estadisticas(self) -> dict:
        """Obtiene estadísticas generales de la biblioteca"""
        return {
            "total_materiales": len(self.gestor_libros),
            "materiales_disponibles": len(self.gestor_libros.obtener_materiales_disponibles()),
            "materiales_prestados": len(self.gestor_libros.obtener_materiales_prestados()),
            "total_usuarios": len(self.gestor_usuarios),
            "usuarios_activos": len(self.gestor_usuarios.obtener_usuarios_activos()),
            "total_prestamos": len(self.gestor_prestamos),
            "prestamos_activos": len(self.gestor_prestamos.prestamos_activos),
            "prestamos_vencidos": len(self.gestor_prestamos.obtener_prestamos_vencidos()),
            "ingresos_multa": self.gestor_prestamos.calcular_ingresos_multa()
        }
    
    def generar_reporte(self) -> str:
        """Genera un reporte completo de la biblioteca"""
        stats = self.obtener_estadisticas()
        
        reporte = f"""
=== REPORTE DE BIBLIOTECA '{self.nombre}' ===
Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

MATERIALES:
- Total: {stats['total_materiales']}
- Disponibles: {stats['materiales_disponibles']}
- Prestados: {stats['materiales_prestados']}

USUARIOS:
- Total: {stats['total_usuarios']}
- Activos: {stats['usuarios_activos']}

PRÉSTAMOS:
- Total: {stats['total_prestamos']}
- Activos: {stats['prestamos_activos']}
- Vencidos: {stats['prestamos_vencidos']}
- Ingresos por multas: ${stats['ingresos_multa']:.2f}

MATERIALES MÁS POPULARES:
"""
        
        # Contar préstamos por material
        contador_materiales = {}
        for prestamo in self.gestor_prestamos:
            codigo = prestamo.material.codigo
            contador_materiales[codigo] = contador_materiales.get(codigo, 0) + 1
        
        # Ordenar por popularidad
        materiales_populares = sorted(contador_materiales.items(), 
                                    key=lambda x: x[1], reverse=True)[:5]
        
        for codigo, count in materiales_populares:
            material = self.gestor_libros[codigo]
            reporte += f"- {material.titulo}: {count} préstamos\n"
        
        return reporte
```

---

## 🚀 Uso del Sistema

### **Ejemplo de Implementación**

```python
# Crear biblioteca
biblioteca = Biblioteca("Biblioteca Central")

# Agregar materiales
print(biblioteca.agregar_libro("Python para Principiantes", "John Smith", 2023, 
                              "978-1234567890", 350, "Programación"))
print(biblioteca.agregar_revista("Ciencia Hoy", "Editorial Científica", 2024, 
                                "Enero", "Ciencia Hoy S.A."))
print(biblioteca.agregar_dvd("Tutorial Python", "Python Institute", 2023, 
                           120, "Español"))

# Registrar usuarios
print(biblioteca.registrar_usuario("12345678", "Ana García", "ana@email.com", "estudiante"))
print(biblioteca.registrar_usuario("87654321", "Dr. López", "lopez@email.com", "profesor"))

# Realizar préstamos
print(biblioteca.prestar_material("LIB1000", "12345678", 10))
print(biblioteca.prestar_material("REV1001", "87654321", 20))

# Buscar materiales
resultados = biblioteca.buscar_material("Python")
print(f"\nMateriales encontrados con 'Python':")
for material in resultados:
    print(f"  - {material}")

# Generar reporte
print(biblioteca.generar_reporte())

# Devolver material
print(biblioteca.devolver_material("LIB1000"))
```

---

## 📝 Ejercicios de Implementación

### **Ejercicio 1: Extensión del Sistema**

Agrega las siguientes funcionalidades:

```python
# 1. Sistema de reservas
class Reserva:
    def __init__(self, material, usuario, fecha_reserva):
        pass

# 2. Sistema de categorías
class Categoria:
    def __init__(self, nombre, descripcion):
        pass

# 3. Sistema de notificaciones
class Notificador:
    def notificar_vencimiento(self, prestamo):
        pass
```

### **Ejercicio 2: Persistencia de Datos**

Implementa guardado y carga de datos:

```python
def guardar_biblioteca(self, archivo: str):
    """Guarda la biblioteca en un archivo JSON"""
    pass

def cargar_biblioteca(self, archivo: str):
    """Carga la biblioteca desde un archivo JSON"""
    pass
```

### **Ejercicio 3: Interfaz de Usuario**

Crea una interfaz simple de consola:

```python
def menu_principal(self):
    """Muestra el menú principal de la biblioteca"""
    pass

def ejecutar_biblioteca(self):
    """Ejecuta la interfaz principal"""
    pass
```

---

## 🎯 Evaluación del Proyecto

### **Criterios de Evaluación:**

1. **Implementación Completa (30%)**
   - Todas las clases implementadas correctamente
   - Herencia y polimorfismo funcionando
   - Métodos especiales implementados

2. **Funcionalidad (25%)**
   - Sistema de préstamos funcionando
   - Validaciones implementadas
   - Manejo de errores correcto

3. **Decoradores (20%)**
   - Decoradores personalizados implementados
   - Logging y validación funcionando
   - Decoradores con parámetros

4. **Código Limpio (15%)**
   - Código bien estructurado
   - Documentación clara
   - Nombres descriptivos

5. **Extras (10%)**
   - Funcionalidades adicionales
   - Interfaz de usuario
   - Persistencia de datos

---

## 🔍 Casos de Uso Real

### **1. Biblioteca Universitaria**
- Gestión de préstamos por tipo de usuario
- Sistema de multas automático
- Reportes de uso de materiales

### **2. Biblioteca Pública**
- Control de inventario
- Gestión de usuarios
- Estadísticas de préstamos

### **3. Biblioteca Digital**
- Materiales multimedia
- Sistema de reservas
- Notificaciones automáticas

---

## 📚 Recursos Adicionales

- [Python Object-Oriented Programming](https://docs.python.org/3/tutorial/classes.html)
- [Python Design Patterns](https://python-patterns.guide/)
- [Clean Code Principles](https://clean-code-developer.com/)

---

## 🔍 Resumen del Proyecto

### **Conceptos Aplicados:**
- ✅ Programación Orientada a Objetos
- ✅ Herencia y Polimorfismo
- ✅ Encapsulación y Abstracción
- ✅ Métodos Especiales
- ✅ Decoradores Personalizados
- ✅ Manejo de Excepciones
- ✅ Diseño de Software

### **Habilidades Desarrolladas:**
- 🔄 Diseño de arquitectura de software
- 🔄 Implementación de sistemas complejos
- 🔄 Integración de múltiples conceptos
- 🔄 Resolución de problemas del mundo real

---

## 🚀 Próximos Pasos

### **Después de Completar el Proyecto:**
1. 🔄 Implementar todas las funcionalidades
2. 🔄 Agregar funcionalidades extra
3. 🔄 Crear interfaz de usuario
4. 🔄 Implementar persistencia de datos
5. 🔄 Prepararse para el siguiente módulo

---

**¡Felicitaciones! Has completado exitosamente el Módulo 2: Programación Orientada a Objetos! 🎉✨**

**En el siguiente módulo aprenderás sobre estructuras de datos avanzadas, algoritmos y optimización de código.**
