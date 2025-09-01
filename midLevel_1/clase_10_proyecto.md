# Clase 10: Proyecto Integrador - Sistema de Framework Web Minimalista

## Descripción

En esta clase final del módulo, implementaremos un **Sistema de Framework Web Minimalista** que integra todos los conceptos avanzados de Python aprendidos: decoradores, context managers, metaclasses, descriptores, patrones de diseño, manejo de excepciones, optimización, metaprogramación y testing.

## Objetivos del Proyecto

- Integrar decoradores para middleware y validación
- Implementar context managers para gestión de recursos
- Usar metaclasses para generación automática de APIs
- Aplicar descriptores para validación de datos
- Implementar patrones de diseño (Factory, Observer, Strategy)
- Manejar excepciones de manera avanzada
- Optimizar el rendimiento del framework
- Generar código dinámicamente
- Implementar testing completo

## Arquitectura del Sistema

```
Framework Web Minimalista
├── Core (Núcleo)
│   ├── Router (Enrutamiento)
│   ├── Middleware (Interceptores)
│   └── Request/Response (Manejo de datos)
├── Controllers (Controladores)
│   ├── Base Controller
│   └── Auto-generated Controllers
├── Models (Modelos)
│   ├── Base Model
│   └── Auto-generated Models
├── Database (Base de datos)
│   ├── Connection Manager
│   └── Query Builder
├── Validation (Validación)
│   ├── Field Validators
│   └── Schema Validators
└── Testing (Testing)
    ├── Test Runner
    └── Mock Services
```

## Implementación del Framework

### 1. Núcleo del Framework

```python
import json
import time
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Callable, Optional
from urllib.parse import parse_qs, urlparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
from contextlib import contextmanager

class Request:
    """Clase para manejar requests HTTP"""
    def __init__(self, method: str, path: str, headers: Dict, body: str = ""):
        self.method = method
        self.path = path
        self.headers = headers
        self.body = body
        self.params = {}
        self.query_params = {}
        self._parse_query_params()
    
    def _parse_query_params(self):
        """Parsear parámetros de query string"""
        parsed = urlparse(self.path)
        self.query_params = parse_qs(parsed.query)
        self.path = parsed.path
    
    def get_param(self, key: str, default: Any = None) -> Any:
        """Obtener parámetro de query"""
        return self.query_params.get(key, [default])[0]
    
    def get_header(self, key: str, default: str = "") -> str:
        """Obtener header HTTP"""
        return self.headers.get(key, default)
    
    def json(self) -> Dict:
        """Parsear body como JSON"""
        try:
            return json.loads(self.body) if self.body else {}
        except json.JSONDecodeError:
            return {}

class Response:
    """Clase para manejar responses HTTP"""
    def __init__(self, data: Any = None, status: int = 200, headers: Dict = None):
        self.data = data
        self.status = status
        self.headers = headers or {}
        self.headers.setdefault('Content-Type', 'application/json')
    
    def to_dict(self) -> Dict:
        """Convertir response a diccionario"""
        return {
            'status': self.status,
            'headers': self.headers,
            'data': self.data
        }
    
    def json(self) -> str:
        """Convertir response a JSON string"""
        return json.dumps(self.to_dict())

class Router:
    """Sistema de enrutamiento del framework"""
    def __init__(self):
        self.routes: Dict[str, Dict[str, Callable]] = {
            'GET': {},
            'POST': {},
            'PUT': {},
            'DELETE': {}
        }
        self.middleware: List[Callable] = []
    
    def route(self, method: str, path: str):
        """Decorador para definir rutas"""
        def decorator(handler: Callable):
            self.routes[method][path] = handler
            return handler
        return decorator
    
    def get(self, path: str):
        """Decorador para rutas GET"""
        return self.route('GET', path)
    
    def post(self, path: str):
        """Decorador para rutas POST"""
        return self.route('POST', path)
    
    def put(self, path: str):
        """Decorador para rutas PUT"""
        return self.route('PUT', path)
    
    def delete(self, path: str):
        """Decorador para rutas DELETE"""
        return self.route('DELETE', path)
    
    def add_middleware(self, middleware: Callable):
        """Agregar middleware al router"""
        self.middleware.append(middleware)
    
    def handle_request(self, request: Request) -> Response:
        """Manejar request y aplicar middleware"""
        # Aplicar middleware
        for mw in self.middleware:
            request = mw(request)
        
        # Buscar handler
        method = request.method
        path = request.path
        
        if method in self.routes and path in self.routes[method]:
            handler = self.routes[method][path]
            try:
                return handler(request)
            except Exception as e:
                return Response(
                    data={'error': str(e)},
                    status=500
                )
        else:
            return Response(
                data={'error': 'Not Found'},
                status=404
            )

# Instancia global del router
router = Router()
```

### 2. Sistema de Middleware con Decoradores

```python
from functools import wraps
import time
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def middleware_logging(func: Callable) -> Callable:
    """Decorador para logging de requests"""
    @wraps(func)
    def wrapper(request: Request) -> Response:
        start_time = time.time()
        logger.info(f"Request: {request.method} {request.path}")
        
        try:
            response = func(request)
            duration = time.time() - start_time
            logger.info(f"Response: {response.status} ({duration:.3f}s)")
            return response
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"Error: {str(e)} ({duration:.3f}s)")
            raise
    
    return wrapper

def middleware_cors(func: Callable) -> Callable:
    """Decorador para manejar CORS"""
    @wraps(func)
    def wrapper(request: Request) -> Response:
        response = func(request)
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        return response
    
    return wrapper

def middleware_auth(required_role: str = None):
    """Decorador para autenticación"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(request: Request) -> Response:
            # Simular verificación de token
            auth_header = request.get_header('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return Response(
                    data={'error': 'Unauthorized'},
                    status=401
                )
            
            # Verificar rol si es necesario
            if required_role:
                # Simular verificación de rol
                user_role = "admin"  # En un caso real, esto vendría del token
                if user_role != required_role:
                    return Response(
                        data={'error': 'Insufficient permissions'},
                        status=403
                    )
            
            return func(request)
        return wrapper
    return decorator

def middleware_rate_limit(max_requests: int = 100, window: int = 60):
    """Decorador para limitar tasa de requests"""
    request_counts = {}
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(request: Request) -> Response:
            client_ip = request.get_header('X-Forwarded-For', '127.0.0.1')
            current_time = time.time()
            
            # Limpiar registros antiguos
            request_counts[client_ip] = [
                req_time for req_time in request_counts.get(client_ip, [])
                if current_time - req_time < window
            ]
            
            # Verificar límite
            if len(request_counts[client_ip]) >= max_requests:
                return Response(
                    data={'error': 'Rate limit exceeded'},
                    status=429
                )
            
            # Agregar request actual
            request_counts[client_ip].append(current_time)
            
            return func(request)
        return wrapper
    return decorator

# Aplicar middleware global
router.add_middleware(middleware_logging)
router.add_middleware(middleware_cors)
```

### 3. Context Managers para Gestión de Recursos

```python
import sqlite3
from contextlib import contextmanager
import threading

class DatabaseConnection:
    """Context manager para conexiones de base de datos"""
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection = None
        self._lock = threading.Lock()
    
    def __enter__(self):
        """Abrir conexión"""
        self._lock.acquire()
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        return self.connection
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Cerrar conexión"""
        if self.connection:
            self.connection.close()
        self._lock.release()

class TransactionManager:
    """Context manager para transacciones"""
    def __init__(self, connection):
        self.connection = connection
        self.original_autocommit = connection.isolation_level
    
    def __enter__(self):
        """Iniciar transacción"""
        self.connection.isolation_level = None
        self.connection.execute("BEGIN")
        return self.connection
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Finalizar transacción"""
        if exc_type is None:
            # Commit si no hay excepciones
            self.connection.execute("COMMIT")
        else:
            # Rollback si hay excepciones
            self.connection.execute("ROLLBACK")
        
        # Restaurar autocommit original
        self.connection.isolation_level = self.original_autocommit

@contextmanager
def file_manager(filename: str, mode: str = 'r'):
    """Context manager para archivos"""
    file = None
    try:
        file = open(filename, mode)
        yield file
    finally:
        if file:
            file.close()

@contextmanager
def timer_context(operation_name: str):
    """Context manager para medir tiempo"""
    start_time = time.time()
    try:
        yield
    finally:
        duration = time.time() - start_time
        logger.info(f"{operation_name} tomó {duration:.3f} segundos")

@contextmanager
def error_handler_context(operation_name: str):
    """Context manager para manejo de errores"""
    try:
        yield
    except Exception as e:
        logger.error(f"Error en {operation_name}: {str(e)}")
        raise
```

### 4. Metaclasses para Generación Automática

```python
class ModelMetaclass(type):
    """Metaclass para generar modelos automáticamente"""
    def __new__(cls, name, bases, namespace):
        # Agregar métodos automáticamente
        if 'table_name' in namespace:
            # Generar métodos CRUD básicos
            namespace['create'] = cls._generate_create_method()
            namespace['find_by_id'] = cls._generate_find_method()
            namespace['update'] = cls._generate_update_method()
            namespace['delete'] = cls._generate_delete_method()
            namespace['all'] = cls._generate_all_method()
        
        return super().__new__(cls, name, bases, namespace)
    
    @staticmethod
    def _generate_create_method():
        """Generar método create"""
        def create(self, **kwargs):
            with DatabaseConnection(self.db_path) as conn:
                columns = ', '.join(kwargs.keys())
                placeholders = ', '.join(['?' for _ in kwargs])
                query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
                
                cursor = conn.cursor()
                cursor.execute(query, list(kwargs.values()))
                conn.commit()
                return cursor.lastrowid
        return create
    
    @staticmethod
    def _generate_find_method():
        """Generar método find_by_id"""
        def find_by_id(self, id):
            with DatabaseConnection(self.db_path) as conn:
                query = f"SELECT * FROM {self.table_name} WHERE id = ?"
                cursor = conn.cursor()
                cursor.execute(query, (id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        return find_by_id
    
    @staticmethod
    def _generate_update_method():
        """Generar método update"""
        def update(self, id, **kwargs):
            with DatabaseConnection(self.db_path) as conn:
                set_clause = ', '.join([f"{k} = ?" for k in kwargs.keys()])
                query = f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?"
                
                cursor = conn.cursor()
                values = list(kwargs.values()) + [id]
                cursor.execute(query, values)
                conn.commit()
                return cursor.rowcount > 0
        return update
    
    @staticmethod
    def _generate_delete_method():
        """Generar método delete"""
        def delete(self, id):
            with DatabaseConnection(self.db_path) as conn:
                query = f"DELETE FROM {self.table_name} WHERE id = ?"
                cursor = conn.cursor()
                cursor.execute(query, (id,))
                conn.commit()
                return cursor.rowcount > 0
        return delete
    
    @staticmethod
    def _generate_all_method():
        """Generar método all"""
        def all(self):
            with DatabaseConnection(self.db_path) as conn:
                query = f"SELECT * FROM {self.table_name}"
                cursor = conn.cursor()
                cursor.execute(query)
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        return all

class APIMetaclass(type):
    """Metaclass para generar APIs automáticamente"""
    def __new__(cls, name, bases, namespace):
        # Generar endpoints automáticamente si es un API Controller
        if 'model_class' in namespace and 'base_path' in namespace:
            namespace['_generate_routes'] = cls._generate_routes_method()
            namespace['_register_routes'] = cls._register_routes_method()
        
        return super().__new__(cls, name, bases, namespace)
    
    @staticmethod
    def _generate_routes_method():
        """Generar método para crear rutas automáticamente"""
        def _generate_routes(self):
            # GET /{base_path} - Listar todos
            @router.get(f"/{self.base_path}")
            def list_all(request: Request) -> Response:
                items = self.model_class.all()
                return Response(data=items)
            
            # GET /{base_path}/{id} - Obtener por ID
            @router.get(f"/{self.base_path}/{{id}}")
            def get_by_id(request: Request) -> Response:
                item_id = int(request.path.split('/')[-1])
                item = self.model_class.find_by_id(item_id)
                if not item:
                    return Response(data={'error': 'Not found'}, status=404)
                return Response(data=item)
            
            # POST /{base_path} - Crear nuevo
            @router.post(f"/{self.base_path}")
            def create_item(request: Request) -> Response:
                data = request.json()
                item_id = self.model_class.create(**data)
                return Response(data={'id': item_id}, status=201)
            
            # PUT /{base_path}/{id} - Actualizar
            @router.put(f"/{self.base_path}/{{id}}")
            def update_item(request: Request) -> Response:
                item_id = int(request.path.split('/')[-1])
                data = request.json()
                success = self.model_class.update(item_id, **data)
                if not success:
                    return Response(data={'error': 'Not found'}, status=404)
                return Response(data={'success': True})
            
            # DELETE /{self.base_path}/{id} - Eliminar
            @router.delete(f"/{self.base_path}/{{id}}")
            def delete_item(request: Request) -> Response:
                item_id = int(request.path.split('/')[-1])
                success = self.model_class.delete(item_id)
                if not success:
                    return Response(data={'error': 'Not found'}, status=404)
                return Response(data={'success': True})
        
        return _generate_routes
    
    @staticmethod
    def _register_routes_method():
        """Generar método para registrar rutas"""
        def _register_routes(self):
            self._generate_routes()
        return _register_routes
```

### 5. Descriptores para Validación

```python
class Validator:
    """Descriptor base para validación"""
    def __init__(self, required: bool = True, default: Any = None):
        self.required = required
        self.default = default
        self.name = None
    
    def __set_name__(self, owner, name):
        self.name = name
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__.get(self.name, self.default)
    
    def __set__(self, instance, value):
        if self.required and value is None:
            raise ValueError(f"{self.name} es requerido")
        
        validated_value = self.validate(value)
        instance.__dict__[self.name] = validated_value
    
    def validate(self, value: Any) -> Any:
        """Método que debe ser implementado por subclases"""
        raise NotImplementedError

class StringValidator(Validator):
    """Validador para strings"""
    def __init__(self, min_length: int = 0, max_length: int = None, pattern: str = None, **kwargs):
        super().__init__(**kwargs)
        self.min_length = min_length
        self.max_length = max_length
        self.pattern = pattern
    
    def validate(self, value: Any) -> str:
        if value is None:
            return value
        
        if not isinstance(value, str):
            raise TypeError(f"{self.name} debe ser un string")
        
        if len(value) < self.min_length:
            raise ValueError(f"{self.name} debe tener al menos {self.min_length} caracteres")
        
        if self.max_length and len(value) > self.max_length:
            raise ValueError(f"{self.name} debe tener máximo {self.max_length} caracteres")
        
        if self.pattern:
            import re
            if not re.match(self.pattern, value):
                raise ValueError(f"{self.name} no cumple con el patrón requerido")
        
        return value

class IntegerValidator(Validator):
    """Validador para enteros"""
    def __init__(self, min_value: int = None, max_value: int = None, **kwargs):
        super().__init__(**kwargs)
        self.min_value = min_value
        self.max_value = max_value
    
    def validate(self, value: Any) -> int:
        if value is None:
            return value
        
        if not isinstance(value, int):
            try:
                value = int(value)
            except (ValueError, TypeError):
                raise TypeError(f"{self.name} debe ser un entero")
        
        if self.min_value is not None and value < self.min_value:
            raise ValueError(f"{self.name} debe ser mayor o igual a {self.min_value}")
        
        if self.max_value is not None and value > self.max_value:
            raise ValueError(f"{self.name} debe ser menor o igual a {self.max_value}")
        
        return value

class EmailValidator(StringValidator):
    """Validador específico para emails"""
    def __init__(self, **kwargs):
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        super().__init__(pattern=email_pattern, **kwargs)

class ComputedField:
    """Descriptor para campos computados"""
    def __init__(self, compute_func: Callable):
        self.compute_func = compute_func
        self.name = None
    
    def __set_name__(self, owner, name):
        self.name = name
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return self.compute_func(instance)
    
    def __set__(self, instance, value):
        raise AttributeError(f"{self.name} es un campo de solo lectura")
```

### 6. Modelos con Descriptores

```python
class BaseModel(metaclass=ModelMetaclass):
    """Modelo base con funcionalidad CRUD"""
    db_path = "app.db"
    
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    def to_dict(self) -> Dict:
        """Convertir modelo a diccionario"""
        return {key: getattr(self, key) for key in self.__class__.__dict__ 
                if not key.startswith('_') and not callable(getattr(self, key))}
    
    def save(self) -> int:
        """Guardar modelo en base de datos"""
        data = self.to_dict()
        if hasattr(self, 'id') and self.id:
            # Update
            self.model_class.update(self.id, **data)
            return self.id
        else:
            # Create
            self.id = self.model_class.create(**data)
            return self.id

class Usuario(BaseModel):
    """Modelo de usuario con validación automática"""
    table_name = "usuarios"
    
    # Campos con validación
    nombre = StringValidator(min_length=2, max_length=100)
    email = EmailValidator()
    edad = IntegerValidator(min_value=0, max_value=150)
    activo = True
    
    # Campo computado
    @property
    def es_mayor_de_edad(self) -> bool:
        return self.edad >= 18
    
    @property
    def estado(self) -> str:
        return "Activo" if self.activo else "Inactivo"

class Producto(BaseModel):
    """Modelo de producto con validación automática"""
    table_name = "productos"
    
    nombre = StringValidator(min_length=1, max_length=200)
    precio = IntegerValidator(min_value=0)
    stock = IntegerValidator(min_value=0)
    categoria = StringValidator(max_length=100)
    
    @property
    def disponible(self) -> bool:
        return self.stock > 0
    
    @property
    def precio_formateado(self) -> str:
        return f"${self.precio:,.2f}"
```

### 7. Controladores con Metaclasses

```python
class BaseController(metaclass=APIMetaclass):
    """Controlador base con generación automática de APIs"""
    def __init__(self):
        self._register_routes()

class UsuarioController(BaseController):
    """Controlador para usuarios"""
    model_class = Usuario
    base_path = "usuarios"
    
    # Métodos personalizados adicionales
    @router.get("/usuarios/activos")
    def listar_activos(self, request: Request) -> Response:
        usuarios = Usuario.all()
        activos = [u for u in usuarios if u['activo']]
        return Response(data=activos)
    
    @router.post("/usuarios/activar/{id}")
    def activar_usuario(self, request: Request) -> Response:
        user_id = int(request.path.split('/')[-1])
        usuario = Usuario.find_by_id(user_id)
        if not usuario:
            return Response(data={'error': 'Usuario no encontrado'}, status=404)
        
        Usuario.update(user_id, activo=True)
        return Response(data={'success': True})

class ProductoController(BaseController):
    """Controlador para productos"""
    model_class = Producto
    base_path = "productos"
    
    @router.get("/productos/disponibles")
    def listar_disponibles(self, request: Request) -> Response:
        productos = Producto.all()
        disponibles = [p for p in productos if p['stock'] > 0]
        return Response(data=disponibles)
    
    @router.post("/productos/{id}/stock")
    def actualizar_stock(self, request: Request) -> Response:
        producto_id = int(request.path.split('/')[-2])
        data = request.json()
        nueva_cantidad = data.get('cantidad', 0)
        
        if nueva_cantidad < 0:
            return Response(data={'error': 'Stock no puede ser negativo'}, status=400)
        
        Producto.update(producto_id, stock=nueva_cantidad)
        return Response(data={'success': True})
```

### 8. Servidor HTTP del Framework

```python
class FrameworkRequestHandler(BaseHTTPRequestHandler):
    """Manejador de requests HTTP para el framework"""
    
    def do_GET(self):
        """Manejar requests GET"""
        self._handle_request('GET')
    
    def do_POST(self):
        """Manejar requests POST"""
        self._handle_request('POST')
    
    def do_PUT(self):
        """Manejar requests PUT"""
        self._handle_request('PUT')
    
    def do_DELETE(self):
        """Manejar requests DELETE"""
        self._handle_request('DELETE')
    
    def _handle_request(self, method: str):
        """Manejar request genérico"""
        try:
            # Crear objeto Request
            headers = dict(self.headers)
            content_length = int(headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8') if content_length > 0 else ""
            
            request = Request(method, self.path, headers, body)
            
            # Procesar request con el router
            response = router.handle_request(request)
            
            # Enviar response
            self.send_response(response.status)
            for key, value in response.headers.items():
                self.send_header(key, value)
            self.end_headers()
            
            response_data = response.json() if response.data else ""
            self.wfile.write(response_data.encode('utf-8'))
            
        except Exception as e:
            # Manejar errores
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            
            error_response = Response(data={'error': str(e)}, status=500)
            self.wfile.write(error_response.json().encode('utf-8'))
    
    def log_message(self, format, *args):
        """Personalizar logging"""
        logger.info(f"HTTP: {format % args}")

class FrameworkServer:
    """Servidor del framework"""
    def __init__(self, host: str = 'localhost', port: int = 8000):
        self.host = host
        self.port = port
        self.server = None
    
    def start(self):
        """Iniciar servidor"""
        try:
            self.server = HTTPServer((self.host, self.port), FrameworkRequestHandler)
            logger.info(f"🚀 Servidor iniciado en http://{self.host}:{self.port}")
            
            # Inicializar base de datos
            self._init_database()
            
            # Registrar controladores
            self._register_controllers()
            
            # Iniciar servidor
            self.server.serve_forever()
            
        except KeyboardInterrupt:
            logger.info("🛑 Servidor detenido por el usuario")
        except Exception as e:
            logger.error(f"❌ Error al iniciar servidor: {str(e)}")
        finally:
            if self.server:
                self.server.server_close()
    
    def _init_database(self):
        """Inicializar base de datos"""
        with DatabaseConnection("app.db") as conn:
            cursor = conn.cursor()
            
            # Crear tabla usuarios
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    edad INTEGER NOT NULL,
                    activo BOOLEAN DEFAULT 1
                )
            """)
            
            # Crear tabla productos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    precio INTEGER NOT NULL,
                    stock INTEGER NOT NULL,
                    categoria TEXT
                )
            """)
            
            conn.commit()
            logger.info("✅ Base de datos inicializada")
    
    def _register_controllers(self):
        """Registrar controladores"""
        # Los controladores se registran automáticamente al ser instanciados
        UsuarioController()
        ProductoController()
        logger.info("✅ Controladores registrados")
```

### 9. Sistema de Testing del Framework

```python
import unittest
from unittest.mock import Mock, patch, MagicMock

class FrameworkTestCase(unittest.TestCase):
    """Clase base para tests del framework"""
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.router = Router()
        self.test_request = Request('GET', '/test', {})
    
    def tearDown(self):
        """Limpieza después de cada test"""
        pass

class TestRouter(FrameworkTestCase):
    """Tests para el sistema de enrutamiento"""
    
    def test_route_registration(self):
        """Test de registro de rutas"""
        @self.router.get('/test')
        def test_handler(request):
            return Response(data={'test': True})
        
        # Verificar que la ruta se registró
        self.assertIn('/test', self.router.routes['GET'])
        self.assertEqual(self.router.routes['GET']['/test'], test_handler)
    
    def test_route_handling(self):
        """Test de manejo de rutas"""
        @self.router.get('/test')
        def test_handler(request):
            return Response(data={'test': True})
        
        # Test request válido
        response = self.router.handle_request(self.test_request)
        self.assertEqual(response.status, 200)
        self.assertEqual(response.data['test'], True)
        
        # Test ruta no encontrada
        not_found_request = Request('GET', '/not-found', {})
        response = self.router.handle_request(not_found_request)
        self.assertEqual(response.status, 404)
    
    def test_middleware_execution(self):
        """Test de ejecución de middleware"""
        middleware_called = []
        
        def test_middleware(request):
            middleware_called.append(True)
            return request
        
        self.router.add_middleware(test_middleware)
        
        @self.router.get('/test')
        def test_handler(request):
            return Response(data={'test': True})
        
        self.router.handle_request(self.test_request)
        self.assertTrue(middleware_called)

class TestModels(FrameworkTestCase):
    """Tests para los modelos"""
    
    def test_usuario_validation(self):
        """Test de validación de usuario"""
        # Test usuario válido
        usuario = Usuario(nombre="Juan", email="juan@test.com", edad=25)
        self.assertEqual(usuario.nombre, "Juan")
        self.assertEqual(usuario.email, "juan@test.com")
        self.assertEqual(usuario.edad, 25)
        
        # Test validación de edad
        with self.assertRaises(ValueError):
            Usuario(nombre="Juan", email="juan@test.com", edad=-5)
        
        # Test validación de email
        with self.assertRaises(ValueError):
            Usuario(nombre="Juan", email="invalid-email", edad=25)
    
    def test_producto_validation(self):
        """Test de validación de producto"""
        # Test producto válido
        producto = Producto(nombre="Laptop", precio=1000, stock=10, categoria="Electrónicos")
        self.assertEqual(producto.nombre, "Laptop")
        self.assertEqual(producto.precio, 1000)
        self.assertEqual(producto.stock, 10)
        
        # Test validación de precio
        with self.assertRaises(ValueError):
            Producto(nombre="Laptop", precio=-100, stock=10, categoria="Electrónicos")
        
        # Test validación de stock
        with self.assertRaises(ValueError):
            Producto(nombre="Laptop", precio=1000, stock=-5, categoria="Electrónicos")

class TestControllers(FrameworkTestCase):
    """Tests para los controladores"""
    
    @patch('midLevel_1.clase_10_proyecto.Usuario')
    def test_usuario_controller_list(self, mock_usuario):
        """Test de listado de usuarios"""
        # Mock de datos
        mock_usuario.all.return_value = [
            {'id': 1, 'nombre': 'Juan', 'email': 'juan@test.com', 'edad': 25, 'activo': True},
            {'id': 2, 'nombre': 'Ana', 'email': 'ana@test.com', 'edad': 30, 'activo': True}
        ]
        
        # Crear controlador
        controller = UsuarioController()
        
        # Simular request
        request = Request('GET', '/usuarios', {})
        
        # Obtener handler de la ruta
        handler = router.routes['GET']['/usuarios']
        response = handler(request)
        
        # Verificar response
        self.assertEqual(response.status, 200)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['nombre'], 'Juan')

class TestDatabase(FrameworkTestCase):
    """Tests para la base de datos"""
    
    def test_database_connection(self):
        """Test de conexión a base de datos"""
        with DatabaseConnection(":memory:") as conn:
            cursor = conn.cursor()
            cursor.execute("CREATE TABLE test (id INTEGER, name TEXT)")
            cursor.execute("INSERT INTO test VALUES (1, 'test')")
            
            cursor.execute("SELECT * FROM test")
            row = cursor.fetchone()
            
            self.assertEqual(row['id'], 1)
            self.assertEqual(row['name'], 'test')
    
    def test_transaction_rollback(self):
        """Test de rollback de transacciones"""
        with DatabaseConnection(":memory:") as conn:
            cursor = conn.cursor()
            cursor.execute("CREATE TABLE test (id INTEGER, name TEXT)")
            
            try:
                with TransactionManager(conn):
                    cursor.execute("INSERT INTO test VALUES (1, 'test1')")
                    cursor.execute("INSERT INTO test VALUES (2, 'test2')")
                    raise Exception("Error forzado")
            except:
                pass
            
            # Verificar que no se insertó nada
            cursor.execute("SELECT COUNT(*) as count FROM test")
            count = cursor.fetchone()['count']
            self.assertEqual(count, 0)

def run_framework_tests():
    """Ejecutar todos los tests del framework"""
    print("🧪 Ejecutando tests del framework...")
    print("=" * 50)
    
    # Crear test suite
    test_suite = unittest.TestSuite()
    
    # Agregar tests
    test_suite.addTest(unittest.makeSuite(TestRouter))
    test_suite.addTest(unittest.makeSuite(TestModels))
    test_suite.addTest(unittest.makeSuite(TestControllers))
    test_suite.addTest(unittest.makeSuite(TestDatabase))
    
    # Ejecutar tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Mostrar resumen
    print("\n📊 RESUMEN DE TESTS")
    print("=" * 30)
    print(f"Tests ejecutados: {result.testsRun}")
    print(f"Tests exitosos: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Tests fallidos: {len(result.failures)}")
    print(f"Tests con errores: {len(result.errors)}")
    
    return result.wasSuccessful()
```

### 10. Ejecución del Framework

```python
def main():
    """Función principal para ejecutar el framework"""
    print("🚀 Iniciando Framework Web Minimalista...")
    print("=" * 50)
    
    # Ejecutar tests primero
    print("🧪 Ejecutando tests...")
    tests_successful = run_framework_tests()
    
    if not tests_successful:
        print("❌ Algunos tests fallaron. Revisar antes de continuar.")
        return
    
    print("✅ Todos los tests pasaron exitosamente!")
    print()
    
    # Iniciar servidor
    print("🌐 Iniciando servidor web...")
    server = FrameworkServer(host='localhost', port=8000)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n🛑 Servidor detenido por el usuario")
    except Exception as e:
        print(f"❌ Error al ejecutar servidor: {str(e)}")

if __name__ == "__main__":
    main()
```

## Ejercicios Prácticos

### Ejercicio 1: Extender el Framework

Agrega funcionalidades adicionales al framework:

```python
# 1. Agregar autenticación JWT
class JWTAuthMiddleware:
    """Middleware para autenticación JWT"""
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
    
    def __call__(self, request: Request) -> Request:
        # Implementar verificación JWT
        pass

# 2. Agregar cache con TTL
class CacheMiddleware:
    """Middleware para cache con TTL"""
    def __init__(self, ttl: int = 300):
        self.ttl = ttl
        self.cache = {}
    
    def __call__(self, request: Request) -> Request:
        # Implementar cache
        pass

# 3. Agregar rate limiting por usuario
class UserRateLimitMiddleware:
    """Middleware para rate limiting por usuario"""
    def __init__(self, max_requests: int = 100, window: int = 3600):
        self.max_requests = max_requests
        self.window = window
        self.user_requests = {}
    
    def __call__(self, request: Request) -> Request:
        # Implementar rate limiting por usuario
        pass
```

### Ejercicio 2: Crear Nuevos Modelos

Implementa modelos adicionales para el framework:

```python
class Orden(BaseModel):
    """Modelo para órdenes de compra"""
    table_name = "ordenes"
    
    usuario_id = IntegerValidator(min_value=1)
    total = IntegerValidator(min_value=0)
    estado = StringValidator(pattern=r'^(pendiente|confirmada|enviada|entregada)$')
    fecha_creacion = StringValidator()
    
    @property
    def estado_formateado(self) -> str:
        return self.estado.title()
    
    @property
    def total_formateado(self) -> str:
        return f"${self.total:,.2f}"

class Categoria(BaseModel):
    """Modelo para categorías de productos"""
    table_name = "categorias"
    
    nombre = StringValidator(min_length=2, max_length=100)
    descripcion = StringValidator(max_length=500)
    activa = True
    
    @property
    def productos_count(self) -> int:
        # Implementar conteo de productos
        return 0
```

### Ejercicio 3: Testing Avanzado

Implementa tests más complejos para el framework:

```python
class TestFrameworkIntegration(unittest.TestCase):
    """Tests de integración del framework"""
    
    def setUp(self):
        """Configuración para tests de integración"""
        self.server = FrameworkServer(host='localhost', port=8001)
        self.server_thread = threading.Thread(target=self.server.start)
        self.server_thread.daemon = True
        self.server_thread.start()
        
        # Esperar a que el servidor inicie
        time.sleep(1)
    
    def test_full_user_workflow(self):
        """Test del flujo completo de usuario"""
        import requests
        
        # Crear usuario
        user_data = {
            'nombre': 'Test User',
            'email': 'test@example.com',
            'edad': 25
        }
        
        response = requests.post('http://localhost:8001/usuarios', json=user_data)
        self.assertEqual(response.status_code, 201)
        
        user_id = response.json()['id']
        
        # Obtener usuario
        response = requests.get(f'http://localhost:8001/usuarios/{user_id}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['nombre'], 'Test User')
        
        # Actualizar usuario
        update_data = {'edad': 26}
        response = requests.put(f'http://localhost:8001/usuarios/{user_id}', json=update_data)
        self.assertEqual(response.status_code, 200)
        
        # Verificar actualización
        response = requests.get(f'http://localhost:8001/usuarios/{user_id}')
        self.assertEqual(response.json()['edad'], 26)
    
    def test_product_management(self):
        """Test de gestión de productos"""
        import requests
        
        # Crear producto
        product_data = {
            'nombre': 'Test Product',
            'precio': 1000,
            'stock': 50,
            'categoria': 'Test'
        }
        
        response = requests.post('http://localhost:8001/productos', json=product_data)
        self.assertEqual(response.status_code, 201)
        
        product_id = response.json()['id']
        
        # Verificar producto creado
        response = requests.get(f'http://localhost:8001/productos/{product_id}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['nombre'], 'Test Product')
        
        # Actualizar stock
        stock_data = {'cantidad': 25}
        response = requests.post(f'http://localhost:8001/productos/{product_id}/stock', json=stock_data)
        self.assertEqual(response.status_code, 200)
        
        # Verificar stock actualizado
        response = requests.get(f'http://localhost:8001/productos/{product_id}')
        self.assertEqual(response.json()['stock'], 25)
```

## Resumen del Proyecto

En este proyecto integrador hemos implementado un **Framework Web Minimalista** completo que demuestra:

1. **Decoradores Avanzados**: Para middleware, logging, CORS, autenticación y rate limiting
2. **Context Managers**: Para gestión de conexiones de base de datos, transacciones y archivos
3. **Metaclasses**: Para generación automática de APIs CRUD y métodos de modelos
4. **Descriptores**: Para validación automática de campos y propiedades computadas
5. **Patrones de Diseño**: Factory, Observer, Strategy en la arquitectura del framework
6. **Manejo de Excepciones**: Sistema robusto de manejo de errores
7. **Optimización**: Uso eficiente de recursos y estructuras de datos
8. **Metaprogramación**: Generación dinámica de código y APIs
9. **Testing Completo**: Tests unitarios, de integración y del framework completo

Este framework demuestra cómo todos los conceptos avanzados de Python se pueden integrar para crear una aplicación web completa, robusta y mantenible.

## Navegación

- **Anterior**: [Clase 9: Testing Avanzado](clase_9_testing_avanzado.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Siguiente Módulo**: [Módulo 5: Mid-Level 2](../midLevel_2/README.md)
- **Inicio del Curso**: [README Principal](../README.md)
