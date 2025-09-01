# Clase 8: Metaprogramación

## Descripción

La metaprogramación es la capacidad de escribir código que manipula o genera otro código. En Python, esto se logra a través de introspection, modificación dinámica de clases, y generación de código. Esta clase te enseñará técnicas avanzadas para crear código más flexible y poderoso.

## Objetivos

- Comprender la introspection avanzada en Python
- Modificar clases y objetos dinámicamente
- Generar código automáticamente
- Usar frameworks de metaprogramación
- Aplicar metaprogramación en casos prácticos

## Contenido Teórico

### 1. Introspection Avanzada

Explorar y manipular objetos en tiempo de ejecución:

```python
import inspect
import types
from typing import get_type_hints

class InspectorAvanzado:
    @staticmethod
    def inspeccionar_clase(cls):
        """Inspeccionar una clase completamente"""
        print(f"=== Inspección de clase: {cls.__name__} ===")
        
        # Información básica
        print(f"Nombre: {cls.__name__}")
        print(f"Módulo: {cls.__module__}")
        print(f"Bases: {[base.__name__ for base in cls.__bases__]}")
        print(f"MRO: {[c.__name__ for c in cls.__mro__]}")
        
        # Atributos de clase
        print(f"\nAtributos de clase:")
        for nombre, valor in cls.__dict__.items():
            if not nombre.startswith('_'):
                print(f"  {nombre}: {valor}")
        
        # Métodos
        print(f"\nMétodos:")
        for nombre, metodo in inspect.getmembers(cls, inspect.isfunction):
            print(f"  {nombre}: {metodo}")
        
        # Anotaciones de tipo
        if hasattr(cls, '__annotations__'):
            print(f"\nAnotaciones de tipo:")
            for nombre, tipo in cls.__annotations__.items():
                print(f"  {nombre}: {tipo}")
    
    @staticmethod
    def inspeccionar_instancia(instancia):
        """Inspeccionar una instancia de clase"""
        print(f"=== Inspección de instancia: {type(instancia).__name__} ===")
        
        # Atributos de instancia
        print(f"Atributos de instancia:")
        for nombre, valor in instancia.__dict__.items():
            print(f"  {nombre}: {valor}")
        
        # Métodos disponibles
        print(f"\nMétodos disponibles:")
        for nombre, metodo in inspect.getmembers(instancia, inspect.ismethod):
            print(f"  {nombre}: {metodo}")
    
    @staticmethod
    def obtener_signatura(funcion):
        """Obtener información detallada de una función"""
        if inspect.isfunction(funcion) or inspect.ismethod(funcion):
            signatura = inspect.signature(funcion)
            print(f"=== Signatura de {funcion.__name__} ===")
            print(f"Parámetros:")
            
            for nombre, parametro in signatura.parameters.items():
                print(f"  {nombre}: {parametro.annotation} = {parametro.default}")
            
            print(f"Retorna: {signatura.return_annotation}")
            
            # Código fuente
            try:
                codigo = inspect.getsource(funcion)
                print(f"\nCódigo fuente:")
                print(codigo)
            except (OSError, TypeError):
                print("Código fuente no disponible")

# Ejemplo de uso
class ClaseEjemplo:
    """Clase de ejemplo para inspección"""
    
    atributo_clase = "valor_clase"
    
    def __init__(self, nombre: str, edad: int = 25):
        self.nombre = nombre
        self.edad = edad
    
    def saludar(self) -> str:
        return f"Hola, soy {self.nombre}"
    
    def _metodo_privado(self):
        pass

# Inspeccionar clase
inspector = InspectorAvanzado()
inspector.inspeccionar_clase(ClaseEjemplo)

# Inspeccionar instancia
instancia = ClaseEjemplo("Juan", 30)
inspector.inspeccionar_instancia(instancia)

# Inspeccionar método
inspector.obtener_signatura(ClaseEjemplo.saludar)
```

### 2. Modificación Dinámica de Clases

Cambiar la estructura de clases en tiempo de ejecución:

```python
class ModificadorClases:
    @staticmethod
    def agregar_metodo(cls, nombre, funcion):
        """Agregar un método a una clase dinámicamente"""
        setattr(cls, nombre, funcion)
        print(f"Método '{nombre}' agregado a {cls.__name__}")
    
    @staticmethod
    def agregar_propiedad(cls, nombre, getter=None, setter=None, deleter=None):
        """Agregar una propiedad a una clase dinámicamente"""
        if getter:
            prop = property(getter, setter, deleter)
            setattr(cls, nombre, prop)
            print(f"Propiedad '{nombre}' agregada a {cls.__name__}")
    
    @staticmethod
    def agregar_atributo(cls, nombre, valor):
        """Agregar un atributo de clase dinámicamente"""
        setattr(cls, nombre, valor)
        print(f"Atributo '{nombre}' agregado a {cls.__name__}")
    
    @staticmethod
    def reemplazar_metodo(cls, nombre, nueva_funcion):
        """Reemplazar un método existente"""
        if hasattr(cls, nombre):
            metodo_original = getattr(cls, nombre)
            setattr(cls, nombre, nueva_funcion)
            print(f"Método '{nombre}' reemplazado en {cls.__name__}")
            return metodo_original
        else:
            print(f"Método '{nombre}' no existe en {cls.__name__}")
            return None
    
    @staticmethod
    def crear_clase_dinamica(nombre, bases=(), atributos=None):
        """Crear una clase dinámicamente"""
        if atributos is None:
            atributos = {}
        
        nueva_clase = type(nombre, bases, atributos)
        print(f"Clase '{nombre}' creada dinámicamente")
        return nueva_clase

# Ejemplo de uso
class ClaseBase:
    def metodo_base(self):
        return "Método base"

# Crear modificador
modificador = ModificadorClases()

# Agregar método dinámicamente
def nuevo_metodo(self):
    return f"Nuevo método en {self.__class__.__name__}"

modificador.agregar_metodo(ClaseBase, "nuevo_metodo", nuevo_metodo)

# Agregar propiedad dinámicamente
def getter_propiedad(self):
    return f"Propiedad dinámica de {self.__class__.__name__}"

modificador.agregar_propiedad(ClaseBase, "propiedad_dinamica", getter_propiedad)

# Agregar atributo de clase
modificador.agregar_atributo(ClaseBase, "atributo_dinamico", "valor_dinamico")

# Crear instancia y probar
instancia = ClaseBase()
print(instancia.nuevo_metodo())
print(instancia.propiedad_dinamica)
print(ClaseBase.atributo_dinamico)

# Crear clase completamente dinámica
atributos_clase = {
    '__init__': lambda self, nombre: setattr(self, 'nombre', nombre),
    'saludar': lambda self: f"Hola, soy {self.nombre}",
    'atributo_clase': "Valor de atributo"
}

ClaseDinamica = modificador.crear_clase_dinamica("ClaseDinamica", (), atributos_clase)

# Usar la clase dinámica
obj_dinamico = ClaseDinamica("Objeto Dinámico")
print(obj_dinamico.saludar())
print(ClaseDinamica.atributo_clase)
```

### 3. Generación de Código

Crear código Python programáticamente:

```python
import ast
import astor

class GeneradorCodigo:
    @staticmethod
    def crear_funcion_simple(nombre, parametros, cuerpo):
        """Crear una función simple usando AST"""
        # Crear nodos AST
        args = [ast.arg(arg=param) for param in parametros]
        args_node = ast.arguments(args=args, defaults=[], kwonlyargs=[], kw_defaults=[])
        
        # Crear cuerpo de la función
        if isinstance(cuerpo, str):
            # Si es string, parsearlo
            cuerpo_ast = ast.parse(cuerpo).body
        else:
            # Si es lista de nodos AST
            cuerpo_ast = cuerpo
        
        # Crear función
        funcion = ast.FunctionDef(
            name=nombre,
            args=args_node,
            body=cuerpo_ast,
            decorator_list=[],
            returns=None
        )
        
        # Crear módulo
        modulo = ast.Module(body=[funcion])
        
        # Compilar y ejecutar
        codigo = compile(modulo, '<string>', 'exec')
        namespace = {}
        exec(codigo, namespace)
        
        return namespace[nombre]
    
    @staticmethod
    def crear_clase_ast(nombre, bases, metodos, atributos=None):
        """Crear una clase usando AST"""
        if atributos is None:
            atributos = {}
        
        # Crear atributos de clase
        atributos_clase = []
        for nombre_attr, valor in atributos.items():
            atributos_clase.append(ast.Assign(
                targets=[ast.Name(id=nombre_attr, ctx=ast.Store())],
                value=ast.Constant(value=valor)
            ))
        
        # Crear métodos
        metodos_ast = []
        for nombre_metodo, codigo_metodo in metodos.items():
            # Parsear código del método
            metodo_ast = ast.parse(codigo_metodo).body[0]
            metodo_ast.name = nombre_metodo
            metodos_ast.append(metodo_ast)
        
        # Crear clase
        clase = ast.ClassDef(
            name=nombre,
            bases=[ast.Name(id=base, ctx=ast.Load()) for base in bases],
            body=atributos_clase + metodos_ast,
            decorator_list=[]
        )
        
        # Crear módulo
        modulo = ast.Module(body=[clase])
        
        # Compilar y ejecutar
        codigo = compile(modulo, '<string>', 'exec')
        namespace = {}
        exec(codigo, namespace)
        
        return namespace[nombre]
    
    @staticmethod
    def generar_codigo_python(ast_node):
        """Generar código Python desde un nodo AST"""
        return astor.to_source(ast_node)

# Ejemplo de uso
generador = GeneradorCodigo()

# Crear función simple
def crear_funcion_suma():
    codigo_cuerpo = """
resultado = 0
for num in numeros:
    resultado += num
return resultado
"""
    
    funcion_suma = generador.crear_funcion_simple(
        "sumar_numeros",
        ["self", "numeros"],
        codigo_cuerpo
    )
    
    return funcion_suma

# Crear clase con AST
metodos_clase = {
    "__init__": """
def __init__(self, nombre):
    self.nombre = nombre
""",
    "saludar": """
def saludar(self):
    return f"Hola, soy {self.nombre}"
"""
}

atributos_clase = {
    "tipo": "Clase generada dinámicamente",
    "version": 1.0
}

ClaseGenerada = generador.crear_clase_ast(
    "ClaseGenerada",
    ["object"],
    metodos_clase,
    atributos_clase
)

# Usar la clase generada
obj_generado = ClaseGenerada("Objeto Generado")
print(obj_generado.saludar())
print(ClaseGenerada.tipo)
print(ClaseGenerada.version)
```

### 4. Frameworks de Metaprogramación

Usar herramientas especializadas para metaprogramación:

```python
from dataclasses import dataclass, field
from typing import List, Optional
import attr

# Usando dataclasses
@dataclass
class UsuarioDataclass:
    nombre: str
    email: str
    edad: int = 18
    activo: bool = True
    roles: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if self.edad < 0:
            raise ValueError("La edad no puede ser negativa")

# Usando attrs
@attr.s
class UsuarioAttrs:
    nombre = attr.ib()
    email = attr.ib()
    edad = attr.ib(default=18, validator=attr.validators.instance_of(int))
    activo = attr.ib(default=True)
    
    @edad.validator
    def validar_edad(self, attribute, value):
        if value < 0:
            raise ValueError("La edad no puede ser negativa")

# Crear clases dinámicamente con dataclasses
def crear_clase_dinamica_dataclass(nombre, campos):
    """Crear una dataclass dinámicamente"""
    atributos = {}
    
    for nombre_campo, tipo_campo in campos.items():
        if nombre_campo == 'id':
            atributos[nombre_campo] = field(init=False, default=None)
        else:
            atributos[nombre_campo] = tipo_campo
    
    # Crear clase
    nueva_clase = dataclass(type(nombre, (), atributos))
    return nueva_clase

# Crear clase dinámicamente
campos_producto = {
    'nombre': str,
    'precio': float,
    'stock': int,
    'id': int
}

Producto = crear_clase_dinamica_dataclass("Producto", campos_producto)

# Usar la clase generada
producto = Producto("Laptop", 999.99, 10)
print(f"Producto: {producto.nombre}, Precio: ${producto.precio}")

# Crear múltiples clases dinámicamente
def crear_entidades_dinamicas():
    """Crear un conjunto de entidades relacionadas"""
    entidades = {}
    
    # Entidad Usuario
    campos_usuario = {
        'username': str,
        'email': str,
        'password_hash': str,
        'id': int
    }
    entidades['Usuario'] = crear_clase_dinamica_dataclass("Usuario", campos_usuario)
    
    # Entidad Perfil
    campos_perfil = {
        'usuario_id': int,
        'nombre_completo': str,
        'bio': str,
        'id': int
    }
    entidades['Perfil'] = crear_clase_dinamica_dataclass("Perfil", campos_perfil)
    
    # Entidad Post
    campos_post = {
        'usuario_id': int,
        'titulo': str,
        'contenido': str,
        'fecha_creacion': str,
        'id': int
    }
    entidades['Post'] = crear_clase_dinamica_dataclass("Post", campos_post)
    
    return entidades

# Crear entidades
entidades = crear_entidades_dinamicas()

# Usar entidades
Usuario = entidades['Usuario']
Perfil = entidades['Perfil']
Post = entidades['Post']

usuario = Usuario("juan123", "juan@ejemplo.com", "hash123")
perfil = Perfil(1, "Juan Pérez", "Desarrollador Python")
post = Post(1, "Mi primer post", "Contenido del post", "2024-01-01")

print(f"Usuario: {usuario.username}")
print(f"Perfil: {perfil.nombre_completo}")
print(f"Post: {post.titulo}")
```

### 5. Metaprogramación para APIs

Crear APIs dinámicamente:

```python
class APIGenerator:
    def __init__(self):
        self.endpoints = {}
        self.middleware = []
    
    def endpoint(self, ruta, metodos=None):
        """Decorador para crear endpoints"""
        if metodos is None:
            metodos = ['GET']
        
        def decorador(funcion):
            self.endpoints[ruta] = {
                'funcion': funcion,
                'metodos': metodos,
                'ruta': ruta
            }
            return funcion
        return decorador
    
    def middleware(self, func):
        """Decorador para middleware"""
        self.middleware.append(func)
        return func
    
    def generar_router(self):
        """Generar router dinámicamente"""
        class Router:
            def __init__(self, endpoints, middleware):
                self.endpoints = endpoints
                self.middleware = middleware
            
            def procesar_request(self, ruta, metodo, datos=None):
                if ruta in self.endpoints:
                    endpoint = self.endpoints[ruta]
                    if metodo in endpoint['metodos']:
                        # Aplicar middleware
                        resultado = endpoint['funcion'](datos)
                        for mw in self.middleware:
                            resultado = mw(resultado)
                        return resultado
                    else:
                        return {"error": f"Método {metodo} no permitido para {ruta}"}
                else:
                    return {"error": f"Ruta {ruta} no encontrada"}
        
        return Router(self.endpoints, self.middleware)

# Uso del generador de API
api_gen = APIGenerator()

# Middleware de logging
@api_gen.middleware
def logging_middleware(resultado):
    print(f"Middleware: Procesando resultado")
    return resultado

# Middleware de autenticación
@api_gen.middleware
def auth_middleware(resultado):
    print(f"Middleware: Verificando autenticación")
    return resultado

# Endpoints
@api_gen.endpoint("/usuarios", ["GET", "POST"])
def manejar_usuarios(datos):
    if datos:
        return {"mensaje": "Usuario creado", "datos": datos}
    return {"mensaje": "Lista de usuarios", "usuarios": ["Juan", "Ana", "Pedro"]}

@api_gen.endpoint("/productos", ["GET"])
def manejar_productos(datos):
    return {"mensaje": "Lista de productos", "productos": ["Laptop", "Mouse", "Teclado"]}

@api_gen.endpoint("/pedidos", ["POST"])
def manejar_pedidos(datos):
    return {"mensaje": "Pedido procesado", "pedido": datos}

# Generar router
router = api_gen.generar_router()

# Probar endpoints
print("=== Probando API generada dinámicamente ===")

# GET /usuarios
resultado = router.procesar_request("/usuarios", "GET")
print(f"GET /usuarios: {resultado}")

# POST /usuarios
resultado = router.procesar_request("/usuarios", "POST", {"nombre": "Nuevo Usuario"})
print(f"POST /usuarios: {resultado}")

# GET /productos
resultado = router.procesar_request("/productos", "GET")
print(f"GET /productos: {resultado}")

# POST /pedidos
resultado = router.procesar_request("/pedidos", "POST", {"producto": "Laptop", "cantidad": 1})
print(f"POST /pedidos: {resultado}")

# Ruta no encontrada
resultado = router.procesar_request("/ruta_inexistente", "GET")
print(f"GET /ruta_inexistente: {resultado}")
```

## Ejercicios Prácticos

### Ejercicio 1: Generador de Modelos de Base de Datos

Implementa un generador que cree modelos de BD dinámicamente:

```python
class GeneradorModelosDB:
    def __init__(self):
        self.modelos = {}
    
    def crear_modelo(self, nombre, campos, relaciones=None):
        """Crear un modelo de base de datos dinámicamente"""
        if relaciones is None:
            relaciones = {}
        
        # Crear atributos de clase
        atributos_clase = {
            '__init__': self._crear_init(campos),
            'to_dict': self._crear_to_dict(campos),
            'from_dict': self._crear_from_dict(campos),
            'validar': self._crear_validar(campos),
            'campos': campos,
            'relaciones': relaciones
        }
        
        # Agregar métodos de relación
        for nombre_rel, tipo_rel in relaciones.items():
            if tipo_rel == 'has_many':
                atributos_clase[f'obtener_{nombre_rel}'] = self._crear_has_many(nombre_rel)
            elif tipo_rel == 'belongs_to':
                atributos_clase[f'obtener_{nombre_rel}'] = self._crear_belongs_to(nombre_rel)
        
        # Crear clase
        modelo = type(nombre, (), atributos_clase)
        self.modelos[nombre] = modelo
        
        return modelo
    
    def _crear_init(self, campos):
        """Crear método __init__ dinámicamente"""
        codigo = f"""
def __init__(self, **kwargs):
    for campo in {campos}:
        setattr(self, campo, kwargs.get(campo))
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['__init__']
    
    def _crear_to_dict(self, campos):
        """Crear método to_dict dinámicamente"""
        codigo = f"""
def to_dict(self):
    return {{campo: getattr(self, campo, None) for campo in {campos}}}
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['to_dict']
    
    def _crear_from_dict(self, campos):
        """Crear método from_dict dinámicamente"""
        codigo = f"""
@classmethod
def from_dict(cls, datos):
    return cls(**{{k: v for k, v in datos.items() if k in {campos}}})
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['from_dict']
    
    def _crear_validar(self, campos):
        """Crear método de validación dinámicamente"""
        codigo = f"""
def validar(self):
    errores = []
    for campo in {campos}:
        valor = getattr(self, campo, None)
        if valor is None:
            errores.append(f"Campo {{campo}} es requerido")
    return errores
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['validar']
    
    def _crear_has_many(self, nombre_rel):
        """Crear método para relación has_many"""
        codigo = f"""
def obtener_{nombre_rel}(self):
    # Simular consulta de BD
    return [f"{{nombre_rel}}_1", f"{{nombre_rel}}_2"]
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace[f'obtener_{nombre_rel}']
    
    def _crear_belongs_to(self, nombre_rel):
        """Crear método para relación belongs_to"""
        codigo = f"""
def obtener_{nombre_rel}(self):
    # Simular consulta de BD
    return f"{{nombre_rel}}_relacionado"
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace[f'obtener_{nombre_rel}']

# Uso del generador
generador_modelos = GeneradorModelosDB()

# Crear modelo Usuario
Usuario = generador_modelos.crear_modelo(
    "Usuario",
    ["id", "nombre", "email", "edad"],
    {"posts": "has_many", "perfil": "belongs_to"}
)

# Crear modelo Post
Post = generador_modelos.crear_modelo(
    "Post",
    ["id", "titulo", "contenido", "usuario_id"],
    {"usuario": "belongs_to", "comentarios": "has_many"}
)

# Usar los modelos generados
usuario = Usuario(nombre="Juan", email="juan@ejemplo.com", edad=30)
print(f"Usuario: {usuario.to_dict()}")

post = Post(titulo="Mi primer post", contenido="Contenido del post", usuario_id=1)
print(f"Post: {post.to_dict()}")

# Probar relaciones
print(f"Posts del usuario: {usuario.obtener_posts()}")
print(f"Usuario del post: {post.obtener_usuario()}")

# Probar validación
errores = usuario.validar()
print(f"Errores de validación: {errores}")

# Crear desde diccionario
usuario_dict = {"nombre": "Ana", "email": "ana@ejemplo.com", "edad": 25}
usuario_ana = Usuario.from_dict(usuario_dict)
print(f"Usuario desde dict: {usuario_ana.to_dict()}")
```

### Ejercicio 2: Generador de Validadores

Implementa un sistema que genere validadores automáticamente:

```python
class GeneradorValidadores:
    def __init__(self):
        self.validadores = {}
    
    def registrar_validador(self, nombre, funcion_validacion):
        """Registrar un validador personalizado"""
        self.validadores[nombre] = funcion_validacion
    
    def crear_clase_validada(self, nombre, esquema):
        """Crear una clase con validación automática"""
        atributos_clase = {
            '__init__': self._crear_init_validado(esquema),
            'validar': self._crear_metodo_validacion(esquema),
            'esquema': esquema
        }
        
        # Crear propiedades para cada campo
        for campo, reglas in esquema.items():
            atributos_clase[f'_{campo}'] = None
            atributos_clase[campo] = self._crear_propiedad_validada(campo, reglas)
        
        # Crear clase
        clase_validada = type(nombre, (), atributos_clase)
        return clase_validada
    
    def _crear_init_validado(self, esquema):
        """Crear __init__ con validación"""
        codigo = f"""
def __init__(self, **kwargs):
    for campo in {list(esquema.keys())}:
        if campo in kwargs:
            setattr(self, f'_{{campo}}', kwargs[campo])
        else:
            # Usar valor por defecto si existe
            reglas = {esquema}[campo]
            if 'default' in reglas:
                setattr(self, f'_{{campo}}', reglas['default'])
    
    # Validar después de la inicialización
    errores = self.validar()
    if errores:
        raise ValueError(f"Errores de validación: {{errores}}")
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['__init__']
    
    def _crear_propiedad_validada(self, campo, reglas):
        """Crear propiedad con validación"""
        codigo = f"""
@property
def {campo}(self):
    return self._{campo}

@{campo}.setter
def {campo}(self, valor):
    # Aplicar validadores
    errores = []
    reglas = {reglas}
    
    for validador_nombre, parametros in reglas.get('validadores', []).items():
        if validador_nombre in {self.validadores}:
            validador = {self.validadores}[validador_nombre]
            if not validador(valor, **parametros):
                errores.append(f"Validación {{validador_nombre}} falló para {{campo}}")
    
    if errores:
        raise ValueError(f"Errores de validación para {{campo}}: {{errores}}")
    
    self._{campo} = valor
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace[campo]
    
    def _crear_metodo_validacion(self, esquema):
        """Crear método de validación"""
        codigo = f"""
def validar(self):
    errores = []
    reglas = {esquema}
    
    for campo, reglas_campo in reglas.items():
        valor = getattr(self, f'_{{campo}}', None)
        
        # Validar requerido
        if reglas_campo.get('requerido', False) and valor is None:
            errores.append(f"Campo {{campo}} es requerido")
            continue
        
        if valor is not None:
            # Aplicar validadores
            for validador_nombre, parametros in reglas_campo.get('validadores', []).items():
                if validador_nombre in {self.validadores}:
                    validador = {self.validadores}[validador_nombre]
                    if not validador(valor, **parametros):
                        errores.append(f"Validación {{validador_nombre}} falló para {{campo}}")
    
    return errores
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['validar']

# Uso del generador de validadores
generador_validadores = GeneradorValidadores()

# Registrar validadores personalizados
def validar_longitud(valor, min_len=None, max_len=None):
    if min_len is not None and len(str(valor)) < min_len:
        return False
    if max_len is not None and len(str(valor)) > max_len:
        return False
    return True

def validar_rango(valor, min_val=None, max_val=None):
    if min_val is not None and valor < min_val:
        return False
    if max_val is not None and valor > max_val:
        return False
    return True

def validar_email(valor):
    return '@' in str(valor) and '.' in str(valor)

generador_validadores.registrar_validador('longitud', validar_longitud)
generador_validadores.registrar_validador('rango', validar_rango)
generador_validadores.registrar_validador('email', validar_email)

# Crear esquema de validación
esquema_usuario = {
    'nombre': {
        'requerido': True,
        'validadores': [
            ('longitud', {'min_len': 2, 'max_len': 50})
        ]
    },
    'email': {
        'requerido': True,
        'validadores': [
            ('email', {}),
            ('longitud', {'min_len': 5, 'max_len': 100})
        ]
    },
    'edad': {
        'requerido': False,
        'default': 18,
        'validadores': [
            ('rango', {'min_val': 0, 'max_val': 150})
        ]
    }
}

# Crear clase validada
UsuarioValidado = generador_validadores.crear_clase_validada("UsuarioValidado", esquema_usuario)

# Probar validación
try:
    # Usuario válido
    usuario1 = UsuarioValidado(nombre="Juan", email="juan@ejemplo.com", edad=25)
    print(f"Usuario válido creado: {usuario1.nombre}")
    
    # Usuario con edad por defecto
    usuario2 = UsuarioValidado(nombre="Ana", email="ana@ejemplo.com")
    print(f"Usuario con edad por defecto: {usuario2.edad}")
    
    # Usuario inválido (nombre muy corto)
    usuario3 = UsuarioValidado(nombre="A", email="a@ejemplo.com")
except ValueError as e:
    print(f"Error de validación: {e}")

# Probar validación de propiedades
try:
    usuario = UsuarioValidado(nombre="Pedro", email="pedro@ejemplo.com")
    usuario.edad = 200  # Edad inválida
except ValueError as e:
    print(f"Error al establecer edad: {e}")
```

## Proyecto Práctico: Sistema de Generación de CRUD

Crea un sistema que genere operaciones CRUD automáticamente:

```python
class GeneradorCRUD:
    def __init__(self):
        self.entidades = {}
    
    def crear_entidad(self, nombre, campos, relaciones=None):
        """Crear una entidad con operaciones CRUD completas"""
        if relaciones is None:
            relaciones = {}
        
        # Crear clase base
        atributos_clase = {
            '__init__': self._crear_init_crud(campos),
            'to_dict': self._crear_to_dict_crud(campos),
            'from_dict': self._crear_from_dict_crud(campos),
            'campos': campos,
            'relaciones': relaciones,
            'tabla': nombre.lower()
        }
        
        # Agregar métodos CRUD
        atributos_clase.update({
            'crear': self._crear_metodo_crear(),
            'obtener': self._crear_metodo_obtener(),
            'actualizar': self._crear_metodo_actualizar(),
            'eliminar': self._crear_metodo_eliminar(),
            'listar': self._crear_metodo_listar(),
            'buscar': self._crear_metodo_buscar()
        })
        
        # Crear clase
        entidad = type(nombre, (), atributos_clase)
        self.entidades[nombre] = entidad
        
        return entidad
    
    def _crear_init_crud(self, campos):
        """Crear __init__ para CRUD"""
        codigo = f"""
def __init__(self, **kwargs):
    for campo in {campos}:
        setattr(self, campo, kwargs.get(campo))
    self.id = kwargs.get('id')
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['__init__']
    
    def _crear_to_dict_crud(self, campos):
        """Crear to_dict para CRUD"""
        codigo = f"""
def to_dict(self):
    return {{campo: getattr(self, campo, None) for campo in {campos}}}
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['to_dict']
    
    def _crear_from_dict_crud(self, campos):
        """Crear from_dict para CRUD"""
        codigo = f"""
@classmethod
def from_dict(cls, datos):
    return cls(**{{k: v for k, v in datos.items() if k in {campos}}})
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['from_dict']
    
    def _crear_metodo_crear(self):
        """Crear método de creación"""
        codigo = """
@classmethod
def crear(cls, **datos):
    # Simular inserción en BD
    nueva_entidad = cls(**datos)
    nueva_entidad.id = len(cls._db) + 1 if hasattr(cls, '_db') else 1
    if not hasattr(cls, '_db'):
        cls._db = []
    cls._db.append(nueva_entidad)
    print(f"Entidad creada con ID: {{nueva_entidad.id}}")
    return nueva_entidad
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['crear']
    
    def _crear_metodo_obtener(self):
        """Crear método de obtención"""
        codigo = """
@classmethod
def obtener(cls, id):
    if hasattr(cls, '_db'):
        for entidad in cls._db:
            if entidad.id == id:
                return entidad
    return None
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['obtener']
    
    def _crear_metodo_actualizar(self):
        """Crear método de actualización"""
        codigo = """
def actualizar(self, **datos):
    if hasattr(self.__class__, '_db'):
        for campo, valor in datos.items():
            if hasattr(self, campo):
                setattr(self, campo, valor)
        print(f"Entidad {{self.id}} actualizada")
        return True
    return False
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['actualizar']
    
    def _crear_metodo_eliminar(self):
        """Crear método de eliminación"""
        codigo = """
def eliminar(self):
    if hasattr(self.__class__, '_db'):
        if self in self.__class__._db:
            self.__class__._db.remove(self)
            print(f"Entidad {{self.id}} eliminada")
            return True
    return False
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['eliminar']
    
    def _crear_metodo_listar(self):
        """Crear método de listado"""
        codigo = """
@classmethod
def listar(cls):
    if hasattr(cls, '_db'):
        return cls._db.copy()
    return []
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['listar']
    
    def _crear_metodo_buscar(self):
        """Crear método de búsqueda"""
        codigo = """
@classmethod
def buscar(cls, **criterios):
    if hasattr(cls, '_db'):
        resultados = []
        for entidad in cls._db:
            coincide = True
            for campo, valor in criterios.items():
                if hasattr(entidad, campo) and getattr(entidad, campo) != valor:
                    coincide = False
                    break
            if coincide:
                resultados.append(entidad)
        return resultados
    return []
"""
        namespace = {}
        exec(codigo, namespace)
        return namespace['buscar']

# Uso del generador CRUD
generador_crud = GeneradorCRUD()

# Crear entidad Usuario
Usuario = generador_crud.crear_entidad(
    "Usuario",
    ["nombre", "email", "edad", "activo"],
    {"posts": "has_many"}
)

# Crear entidad Post
Post = generador_crud.crear_entidad(
    "Post",
    ["titulo", "contenido", "usuario_id", "fecha_creacion"],
    {"usuario": "belongs_to"}
)

# Probar operaciones CRUD
print("=== Probando sistema CRUD generado dinámicamente ===")

# Crear usuarios
usuario1 = Usuario.crear(nombre="Juan Pérez", email="juan@ejemplo.com", edad=30, activo=True)
usuario2 = Usuario.crear(nombre="Ana García", email="ana@ejemplo.com", edad=25, activo=True)

# Crear posts
post1 = Post.crear(titulo="Mi primer post", contenido="Contenido del post", usuario_id=1, fecha_creacion="2024-01-01")
post2 = Post.crear(titulo="Segundo post", contenido="Más contenido", usuario_id=1, fecha_creacion="2024-01-02")

# Listar entidades
print(f"\nUsuarios: {len(Usuario.listar())}")
for usuario in Usuario.listar():
    print(f"  {usuario.to_dict()}")

print(f"\nPosts: {len(Post.listar())}")
for post in Post.listar():
    print(f"  {post.to_dict()}")

# Buscar entidades
usuarios_juan = Usuario.buscar(nombre="Juan Pérez")
print(f"\nUsuarios llamados Juan: {len(usuarios_juan)}")

posts_usuario1 = Post.buscar(usuario_id=1)
print(f"Posts del usuario 1: {len(posts_usuario1)}")

# Actualizar entidad
usuario1.actualizar(edad=31)
print(f"\nUsuario actualizado: {usuario1.to_dict()}")

# Obtener entidad por ID
usuario_obtenido = Usuario.obtener(1)
print(f"Usuario obtenido por ID: {usuario_obtenido.to_dict()}")

# Eliminar entidad
post1.eliminar()
print(f"\nPosts después de eliminar: {len(Post.listar())}")

# Crear desde diccionario
datos_usuario = {"nombre": "Pedro López", "email": "pedro@ejemplo.com", "edad": 35, "activo": False}
usuario3 = Usuario.from_dict(datos_usuario)
print(f"\nUsuario creado desde dict: {usuario3.to_dict()}")
```

## Resumen

En esta clase hemos explorado:

1. **Introspection avanzada** para explorar objetos en tiempo de ejecución
2. **Modificación dinámica de clases** para cambiar comportamiento
3. **Generación de código** usando AST y compilación dinámica
4. **Frameworks de metaprogramación** como dataclasses y attrs
5. **Aplicaciones prácticas** como generadores de modelos y CRUD

La metaprogramación es una herramienta poderosa que permite crear código más flexible y mantenible. En la siguiente clase exploraremos el Testing Avanzado.

## Navegación

- **Anterior**: [Clase 7: Optimización y Rendimiento](clase_7_optimizacion_rendimiento.md)
- **Siguiente**: [Clase 9: Testing Avanzado](clase_9_testing_avanzado.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
