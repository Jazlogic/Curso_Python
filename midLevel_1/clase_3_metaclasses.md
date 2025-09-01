# Clase 3: Metaclasses

## Descripción

Las metaclasses son una de las características más avanzadas de Python que permiten controlar la creación de clases. Son esencialmente "clases de clases" que te dan control total sobre cómo se construyen las clases en tu programa.

## Objetivos

- Comprender los conceptos fundamentales de metaclasses
- Crear metaclasses personalizadas
- Implementar metaclasses para validación
- Usar metaclasses para crear APIs
- Entender cuándo y por qué usar metaclasses

## Contenido Teórico

### 1. Conceptos Fundamentales

En Python, todo es un objeto, incluyendo las clases. Las clases son instancias de `type`, que es la metaclass por defecto:

```python
# Forma tradicional de crear una clase
class MiClase:
    pass

# Forma equivalente usando type
MiClase = type('MiClase', (), {})

# Verificar que son iguales
print(type(MiClase))  # <class 'type'>
print(isinstance(MiClase, type))  # True
```

### 2. Creación de Metaclasses Personalizadas

Una metaclass personalizada hereda de `type`:

```python
class MiMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        print(f"Creando clase: {nombre}")
        print(f"Bases: {bases}")
        print(f"Namespace: {namespace}")
        
        # Modificar el namespace antes de crear la clase
        if 'metodo_requerido' not in namespace:
            raise TypeError(f"La clase {nombre} debe tener un método 'metodo_requerido'")
        
        # Agregar atributos automáticamente
        namespace['_creada_por_metaclass'] = True
        
        return super().__new__(cls, nombre, bases, namespace)
    
    def __init__(cls, nombre, bases, namespace):
        print(f"Inicializando clase: {nombre}")
        super().__init__(nombre, bases, namespace)
    
    def __call__(cls, *args, **kwargs):
        print(f"Instanciando clase: {cls.__name__}")
        return super().__call__(*args, **kwargs)

# Usar la metaclass personalizada
class MiClase(metaclass=MiMetaclass):
    def metodo_requerido(self):
        return "Método requerido implementado"
    
    def otro_metodo(self):
        return "Otro método"

# Crear instancia
obj = MiClase()
print(f"Atributo agregado: {obj._creada_por_metaclass}")
```

### 3. Metaclasses para Validación

Las metaclasses pueden validar la estructura de las clases:

```python
class ValidacionMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        # Validar que la clase tenga docstring
        if '__doc__' not in namespace or not namespace['__doc__']:
            raise TypeError(f"La clase {nombre} debe tener docstring")
        
        # Validar que todos los métodos públicos tengan docstring
        for nombre_attr, valor in namespace.items():
            if callable(valor) and not nombre_attr.startswith('_'):
                if not hasattr(valor, '__doc__') or not valor.__doc__:
                    raise TypeError(f"El método {nombre_attr} debe tener docstring")
        
        # Validar que no haya métodos duplicados
        metodos = [k for k, v in namespace.items() if callable(v)]
        if len(metodos) != len(set(metodos)):
            raise TypeError(f"La clase {nombre} tiene métodos duplicados")
        
        return super().__new__(cls, nombre, bases, namespace)

class ClaseValidada(metaclass=ValidacionMetaclass):
    """Esta clase cumple con todas las validaciones."""
    
    def metodo_publico(self):
        """Este método tiene docstring."""
        return "Método válido"
    
    def otro_metodo(self):
        """Este método también tiene docstring."""
        return "Otro método válido"

# Esta clase fallará en la validación
# class ClaseInvalida(metaclass=ValidacionMetaclass):
#     def metodo_sin_docstring(self):
#         return "Este método no tiene docstring"
```

### 4. Metaclasses para APIs

Las metaclasses pueden generar automáticamente APIs completas:

```python
class APIMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        # Generar métodos CRUD automáticamente
        if 'campos' in namespace:
            campos = namespace['campos']
            
            # Método create
            def create(self, **kwargs):
                for campo in campos:
                    if campo not in kwargs:
                        raise ValueError(f"Campo requerido: {campo}")
                return kwargs
            
            namespace['create'] = create
            
            # Método validate
            def validate(self, datos):
                errores = []
                for campo in campos:
                    if campo not in datos:
                        errores.append(f"Campo faltante: {campo}")
                return errores
            
            namespace['validate'] = validate
            
            # Método to_dict
            def to_dict(self):
                return {campo: getattr(self, campo, None) for campo in campos}
            
            namespace['to_dict'] = to_dict
        
        return super().__new__(cls, nombre, bases, namespace)

class Usuario(metaclass=APIMetaclass):
    campos = ['nombre', 'email', 'edad']
    
    def __init__(self, **kwargs):
        for campo in self.campos:
            setattr(self, campo, kwargs.get(campo))

# La clase Usuario ahora tiene automáticamente los métodos CRUD
usuario = Usuario(nombre="Juan", email="juan@ejemplo.com", edad=30)
print(usuario.create(nombre="Ana", email="ana@ejemplo.com", edad=25))
print(usuario.validate({"nombre": "Pedro"}))
print(usuario.to_dict())
```

### 5. Metaclasses para Registro Automático

Las metaclasses pueden registrar automáticamente las clases:

```python
class RegistroMetaclass(type):
    _registro = {}
    
    def __new__(cls, nombre, bases, namespace):
        # Registrar la clase
        if 'tipo' in namespace:
            tipo_clase = namespace['tipo']
            cls._registro[tipo_clase] = nombre
        
        return super().__new__(cls, nombre, bases, namespace)
    
    @classmethod
    def obtener_clase(cls, tipo):
        return cls._registro.get(tipo)
    
    @classmethod
    def listar_clases(cls):
        return list(cls._registro.keys())

class Animal(metaclass=RegistroMetaclass):
    tipo = "animal"
    pass

class Perro(Animal):
    tipo = "perro"
    pass

class Gato(Animal):
    tipo = "gato"
    pass

# Usar el registro
print(f"Clases registradas: {RegistroMetaclass.listar_clases()}")
print(f"Clase para tipo 'perro': {RegistroMetaclass.obtener_clase('perro')}")
```

## Ejercicios Prácticos

### Ejercicio 1: Metaclass para Singleton

Crea una metaclass que implemente el patrón Singleton:

```python
class SingletonMetaclass(type):
    _instancias = {}
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instancias:
            cls._instancias[cls] = super().__call__(*args, **kwargs)
        return cls._instancias[cls]

class Configuracion(metaclass=SingletonMetaclass):
    def __init__(self):
        self.valores = {}
    
    def establecer(self, clave, valor):
        self.valores[clave] = valor
    
    def obtener(self, clave):
        return self.valores.get(clave)

# Probar que solo se crea una instancia
config1 = Configuracion()
config2 = Configuracion()

print(f"¿Son la misma instancia? {config1 is config2}")  # True

config1.establecer("puerto", 8080)
print(f"Valor desde config2: {config2.obtener('puerto')}")  # 8080
```

### Ejercicio 2: Metaclass para Validación de Tipos

Implementa una metaclass que valide los tipos de los atributos de clase:

```python
class TiposMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        # Buscar definiciones de tipos
        tipos_definidos = {}
        for clave, valor in namespace.items():
            if clave.startswith('_') and clave.endswith('_tipo'):
                nombre_campo = clave[1:-5]  # Remover _tipo
                tipos_definidos[nombre_campo] = valor
        
        if tipos_definidos:
            # Crear método de validación
            def validar_tipos(self):
                errores = []
                for campo, tipo_esperado in tipos_definidos.items():
                    if hasattr(self, campo):
                        valor = getattr(self, campo)
                        if not isinstance(valor, tipo_esperado):
                            errores.append(f"Campo {campo} debe ser {tipo_esperado}, no {type(valor)}")
                return errores
            
            namespace['validar_tipos'] = validar_tipos
        
        return super().__new__(cls, nombre, bases, namespace)

class Persona(metaclass=TiposMetaclass):
    _nombre_tipo = str
    _edad_tipo = int
    _activo_tipo = bool
    
    def __init__(self, nombre, edad, activo):
        self.nombre = nombre
        self.edad = edad
        self.activo = activo

# Probar validación
persona1 = Persona("Juan", 30, True)
print(f"Errores: {persona1.validar_tipos()}")  # []

persona2 = Persona("Ana", "25", True)  # edad debería ser int
print(f"Errores: {persona2.validar_tipos()}")  # ['Campo edad debe ser <class 'int'>, no <class 'str'>']
```

### Ejercicio 3: Metaclass para Generación de Métodos

Crea una metaclass que genere métodos automáticamente basándose en atributos:

```python
class MetodosMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        # Buscar atributos que empiecen con 'generar_'
        metodos_generados = {}
        
        for clave, valor in namespace.items():
            if clave.startswith('generar_') and callable(valor):
                nombre_metodo = clave[9:]  # Remover 'generar_'
                metodos_generados[nombre_metodo] = valor
        
        # Generar métodos getter y setter para cada atributo
        for nombre_metodo, generador in metodos_generados.items():
            # Getter
            def crear_getter(nombre):
                def getter(self):
                    return getattr(self, f"_{nombre}", None)
                return getter
            
            # Setter
            def crear_setter(nombre):
                def setter(self, valor):
                    setattr(self, f"_{nombre}", valor)
                return setter
            
            # Agregar métodos a la clase
            namespace[f"get_{nombre_metodo}"] = crear_getter(nombre_metodo)
            namespace[f"set_{nombre_metodo}"] = crear_setter(nombre_metodo)
        
        return super().__new__(cls, nombre, bases, namespace)

class Producto(metaclass=MetodosMetaclass):
    def __init__(self):
        self._nombre = None
        self._precio = None
    
    def generar_nombre(self):
        return "Producto sin nombre"
    
    def generar_precio(self):
        return 0.0

# La clase Producto ahora tiene automáticamente get_nombre, set_nombre, get_precio, set_precio
producto = Producto()
producto.set_nombre("Laptop")
producto.set_precio(999.99)

print(f"Nombre: {producto.get_nombre()}")
print(f"Precio: {producto.get_precio()}")
```

## Proyecto Práctico: Sistema de Modelos con Metaclass

Crea un sistema de modelos que use metaclasses para generar automáticamente funcionalidades:

```python
class ModeloMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        # Extraer campos del modelo
        campos = []
        for clave, valor in namespace.items():
            if isinstance(valor, type) and clave.endswith('_tipo'):
                nombre_campo = clave[:-5]  # Remover _tipo
                campos.append((nombre_campo, valor))
        
        if campos:
            # Generar __init__
            def __init__(self, **kwargs):
                for nombre_campo, tipo_campo in campos:
                    valor = kwargs.get(nombre_campo)
                    if valor is not None and not isinstance(valor, tipo_campo):
                        raise TypeError(f"Campo {nombre_campo} debe ser {tipo_campo}")
                    setattr(self, nombre_campo, valor)
            
            namespace['__init__'] = __init__
            
            # Generar método de validación
            def validar(self):
                errores = []
                for nombre_campo, tipo_campo in campos:
                    valor = getattr(self, nombre_campo, None)
                    if valor is None:
                        errores.append(f"Campo {nombre_campo} es requerido")
                    elif not isinstance(valor, tipo_campo):
                        errores.append(f"Campo {nombre_campo} debe ser {tipo_campo}")
                return errores
            
            namespace['validar'] = validar
            
            # Generar método de serialización
            def to_dict(self):
                return {nombre_campo: getattr(self, nombre_campo) 
                       for nombre_campo, _ in campos}
            
            namespace['to_dict'] = to_dict
            
            # Generar método de creación desde diccionario
            @classmethod
            def from_dict(cls, datos):
                return cls(**datos)
            
            namespace['from_dict'] = from_dict
        
        return super().__new__(cls, nombre, bases, namespace)

class Usuario(metaclass=ModeloMetaclass):
    nombre_tipo = str
    email_tipo = str
    edad_tipo = int
    activo_tipo = bool

class Producto(metaclass=ModeloMetaclass):
    codigo_tipo = str
    nombre_tipo = str
    precio_tipo = float
    stock_tipo = int

# Usar los modelos generados automáticamente
usuario = Usuario(nombre="Juan", email="juan@ejemplo.com", edad=30, activo=True)
print(f"Usuario válido: {usuario.validar()}")
print(f"Usuario como dict: {usuario.to_dict()}")

producto = Producto.from_dict({
    "codigo": "PROD001",
    "nombre": "Laptop",
    "precio": 999.99,
    "stock": 10
})

print(f"Producto válido: {producto.validar()}")
print(f"Producto como dict: {producto.to_dict()}")
```

## Ejercicios Adicionales

### Ejercicio 4: Metaclass para Decoradores Automáticos

Crea una metaclass que aplique decoradores automáticamente a los métodos:

```python
class DecoradoresMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        # Buscar métodos que empiecen con 'validar_'
        for clave, valor in list(namespace.items()):
            if callable(valor) and clave.startswith('validar_'):
                # Crear decorador de validación
                def crear_decorador_validacion(metodo_validacion):
                    def decorador(metodo_original):
                        def wrapper(self, *args, **kwargs):
                            # Ejecutar validación antes del método
                            errores = metodo_validacion(self)
                            if errores:
                                raise ValueError(f"Validación falló: {errores}")
                            return metodo_original(self, *args, **kwargs)
                        return wrapper
                    return decorador
                
                # Aplicar decorador a métodos que empiecen con 'set_'
                for nombre_metodo, metodo in namespace.items():
                    if callable(metodo) and nombre_metodo.startswith('set_'):
                        namespace[nombre_metodo] = crear_decorador_validacion(valor)(metodo)
        
        return super().__new__(cls, nombre, bases, namespace)

class Cliente(metaclass=DecoradoresMetaclass):
    def __init__(self):
        self._email = None
        self._edad = None
    
    def validar_email(self):
        if self._email and '@' not in self._email:
            return ["Email debe contener @"]
        return []
    
    def validar_edad(self):
        if self._edad is not None and (self._edad < 0 or self._edad > 150):
            return ["Edad debe estar entre 0 y 150"]
        return []
    
    def set_email(self, email):
        self._email = email
    
    def set_edad(self, edad):
        self._edad = edad

# Probar validación automática
cliente = Cliente()
cliente.set_email("email_invalido")  # Debería fallar
cliente.set_edad(200)  # Debería fallar
```

### Ejercicio 5: Metaclass para API REST

Implementa una metaclass que genere automáticamente endpoints REST:

```python
class RESTMetaclass(type):
    def __new__(cls, nombre, bases, namespace):
        # Buscar atributo 'endpoints'
        if 'endpoints' in namespace:
            endpoints = namespace['endpoints']
            
            # Generar métodos para cada endpoint
            for endpoint in endpoints:
                nombre_metodo = f"get_{endpoint}"
                
                def crear_metodo_get(endpoint_nombre):
                    def metodo_get(self, id=None):
                        if id:
                            return f"GET {endpoint_nombre}/{id}"
                        return f"GET {endpoint_nombre}"
                    return metodo_get
                
                namespace[nombre_metodo] = crear_metodo_get(endpoint)
                
                # Método POST
                nombre_metodo_post = f"post_{endpoint}"
                def crear_metodo_post(endpoint_nombre):
                    def metodo_post(self, datos):
                        return f"POST {endpoint_nombre} con datos: {datos}"
                    return metodo_post
                
                namespace[nombre_metodo_post] = crear_metodo_post(endpoint)
        
        return super().__new__(cls, nombre, bases, namespace)

class APIController(metaclass=RESTMetaclass):
    endpoints = ['usuarios', 'productos', 'pedidos']

# La clase APIController ahora tiene automáticamente get_usuarios, post_usuarios, etc.
api = APIController()
print(api.get_usuarios())
print(api.get_usuarios(123))
print(api.post_usuarios({"nombre": "Juan"}))
```

## Resumen

En esta clase hemos explorado:

1. **Conceptos fundamentales** de metaclasses y su relación con `type`
2. **Creación de metaclasses personalizadas** heredando de `type`
3. **Metaclasses para validación** de estructura y tipos
4. **Metaclasses para APIs** y generación automática de métodos
5. **Casos de uso prácticos** como Singleton, validación de tipos, y generación de métodos

Las metaclasses son una herramienta poderosa pero compleja que debe usarse con cuidado. Son ideales para frameworks y bibliotecas donde necesitas control total sobre la creación de clases. En la siguiente clase exploraremos los Descriptores y Propiedades.

## Navegación

- **Anterior**: [Clase 2: Context Managers](clase_2_context_managers.md)
- **Siguiente**: [Clase 4: Descriptores y Propiedades](clase_4_descriptores_propiedades.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
