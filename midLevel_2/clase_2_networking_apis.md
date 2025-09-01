# Clase 2: Networking y APIs

## Descripción

El networking y las APIs son fundamentales para aplicaciones Python modernas. Aprenderás a crear servicios web robustos, APIs RESTful, GraphQL, WebSockets y manejar comunicación de bajo nivel con sockets.

## Objetivos

- Implementar comunicación de bajo nivel con sockets
- Crear servidores y clientes HTTP/HTTPS
- Diseñar APIs RESTful robustas
- Implementar GraphQL con Python
- Manejar WebSockets para comunicación en tiempo real

## Contenido Teórico

### 1. Sockets de Bajo Nivel

```python
import socket
import threading
import json
import time

class ServidorSocket:
    """Servidor TCP básico usando sockets"""
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.socket = None
        self.clientes = []
    
    def iniciar(self):
        """Iniciar servidor socket"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            
            print(f"🌐 Servidor socket iniciado en {self.host}:{self.port}")
            
            while True:
                cliente, direccion = self.socket.accept()
                print(f"🔌 Cliente conectado desde {direccion}")
                
                # Manejar cliente en thread separado
                thread_cliente = threading.Thread(
                    target=self.manejar_cliente,
                    args=(cliente, direccion)
                )
                thread_cliente.start()
                self.clientes.append(cliente)
        
        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            if self.socket:
                self.socket.close()
    
    def manejar_cliente(self, cliente, direccion):
        """Manejar comunicación con cliente"""
        try:
            while True:
                # Recibir datos
                datos = cliente.recv(1024)
                if not datos:
                    break
                
                # Parsear comando
                comando = datos.decode().strip()
                print(f"📨 Cliente {direccion}: {comando}")
                
                # Procesar comando
                respuesta = self.procesar_comando(comando)
                
                # Enviar respuesta
                cliente.send(respuesta.encode())
        
        except Exception as e:
            print(f"❌ Error con cliente {direccion}: {e}")
        finally:
            cliente.close()
            self.clientes.remove(cliente)
            print(f"🔌 Cliente {direccion} desconectado")
    
    def procesar_comando(self, comando):
        """Procesar comando del cliente"""
        if comando == "HORA":
            return time.strftime("%H:%M:%S")
        elif comando == "FECHA":
            return time.strftime("%Y-%m-%d")
        elif comando.startswith("CALC "):
            try:
                expresion = comando[5:]
                resultado = eval(expresion)
                return str(resultado)
            except:
                return "Error en cálculo"
        else:
            return f"Comando no reconocido: {comando}"

class ClienteSocket:
    """Cliente TCP básico usando sockets"""
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.socket = None
    
    def conectar(self):
        """Conectar al servidor"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            print(f"✅ Conectado a {self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"❌ Error de conexión: {e}")
            return False
    
    def enviar_comando(self, comando):
        """Enviar comando al servidor"""
        if not self.socket:
            return None
        
        try:
            self.socket.send(comando.encode())
            respuesta = self.socket.recv(1024).decode()
            return respuesta
        except Exception as e:
            print(f"❌ Error de comunicación: {e}")
            return None
    
    def cerrar(self):
        """Cerrar conexión"""
        if self.socket:
            self.socket.close()
            print("🔌 Conexión cerrada")
```

### 2. HTTP/HTTPS Cliente y Servidor

```python
import http.server
import socketserver
import urllib.request
import urllib.parse
import json
from http import HTTPStatus

class ManejadorHTTP(http.server.BaseHTTPRequestHandler):
    """Manejador HTTP personalizado"""
    
    def do_GET(self):
        """Manejar requests GET"""
        if self.path == '/':
            self.enviar_html("""
                <html>
                    <head><title>Servidor HTTP Python</title></head>
                    <body>
                        <h1>Servidor HTTP Personalizado</h1>
                        <p>Rutas disponibles:</p>
                        <ul>
                            <li><a href="/api/status">/api/status</a></li>
                            <li><a href="/api/usuarios">/api/usuarios</a></li>
                            <li><a href="/formulario">/formulario</a></li>
                        </ul>
                    </body>
                </html>
            """)
        
        elif self.path == '/api/status':
            self.enviar_json({
                'status': 'ok',
                'timestamp': time.time(),
                'servidor': 'Python HTTP Server'
            })
        
        elif self.path == '/api/usuarios':
            usuarios = [
                {'id': 1, 'nombre': 'Juan', 'email': 'juan@ejemplo.com'},
                {'id': 2, 'nombre': 'Ana', 'email': 'ana@ejemplo.com'}
            ]
            self.enviar_json(usuarios)
        
        elif self.path == '/formulario':
            self.enviar_html("""
                <html>
                    <head><title>Formulario</title></head>
                    <body>
                        <h1>Formulario de Usuario</h1>
                        <form method="POST" action="/crear-usuario">
                            <p>Nombre: <input type="text" name="nombre"></p>
                            <p>Email: <input type="email" name="email"></p>
                            <p><input type="submit" value="Crear Usuario"></p>
                        </form>
                    </body>
                </html>
            """)
        
        else:
            self.enviar_error(404, "Página no encontrada")
    
    def do_POST(self):
        """Manejar requests POST"""
        if self.path == '/crear-usuario':
            # Leer datos del formulario
            contenido_length = int(self.headers['Content-Length'])
            datos_post = self.rfile.read(contenido_length).decode()
            
            # Parsear datos
            datos_parseados = urllib.parse.parse_qs(datos_post)
            nombre = datos_parseados.get('nombre', [''])[0]
            email = datos_parseados.get('email', [''])[0]
            
            # Validar datos
            if nombre and email:
                respuesta = {
                    'status': 'success',
                    'mensaje': f'Usuario {nombre} creado exitosamente',
                    'usuario': {'nombre': nombre, 'email': email}
                }
                self.enviar_json(respuesta, 201)
            else:
                self.enviar_error(400, "Datos incompletos")
        
        else:
            self.enviar_error(404, "Endpoint no encontrado")
    
    def enviar_html(self, html, status=200):
        """Enviar respuesta HTML"""
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def enviar_json(self, datos, status=200):
        """Enviar respuesta JSON"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(datos, indent=2).encode())
    
    def enviar_error(self, status, mensaje):
        """Enviar error HTTP"""
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        
        html_error = f"""
            <html>
                <head><title>Error {status}</title></head>
                <body>
                    <h1>Error {status}</h1>
                    <p>{mensaje}</p>
                    <p><a href="/">Volver al inicio</a></p>
                </body>
            </html>
        """
        self.wfile.write(html_error.encode('utf-8'))
    
    def log_message(self, format, *args):
        """Personalizar logging"""
        print(f"[{time.strftime('%H:%M:%S')}] {format % args}")

class ClienteHTTP:
    """Cliente HTTP personalizado"""
    
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url
    
    def get(self, ruta='/'):
        """Realizar request GET"""
        try:
            url = urllib.parse.urljoin(self.base_url, ruta)
            with urllib.request.urlopen(url) as response:
                contenido = response.read().decode()
                return {
                    'status': response.status,
                    'headers': dict(response.headers),
                    'contenido': contenido
                }
        except Exception as e:
            return {'error': str(e)}
    
    def post(self, ruta, datos):
        """Realizar request POST"""
        try:
            url = urllib.parse.urljoin(self.base_url, ruta)
            datos_encoded = urllib.parse.urlencode(datos).encode()
            
            request = urllib.request.Request(url, data=datos_encoded)
            request.add_header('Content-Type', 'application/x-www-form-urlencoded')
            
            with urllib.request.urlopen(request) as response:
                contenido = response.read().decode()
                return {
                    'status': response.status,
                    'headers': dict(response.headers),
                    'contenido': contenido
                }
        except Exception as e:
            return {'error': str(e)}
```

### 3. APIs RESTful

```python
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import hashlib
import jwt
import datetime

app = Flask(__name__)
CORS(app)  # Habilitar CORS

# Configuración
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'
app.config['DATABASE'] = 'usuarios.db'

def get_db():
    """Obtener conexión a base de datos"""
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    return db

def init_db():
    """Inicializar base de datos"""
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()

# Middleware de autenticación
def require_auth(f):
    """Decorador para requerir autenticación"""
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token or not token.startswith('Bearer '):
            return jsonify({'error': 'Token requerido'}), 401
        
        try:
            token = token.split(' ')[1]
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            request.user_id = payload['user_id']
            return f(*args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Token inválido'}), 401
    
    decorated.__name__ = f.__name__
    return decorated

# Rutas de la API
@app.route('/api/usuarios', methods=['GET'])
@require_auth
def obtener_usuarios():
    """Obtener lista de usuarios"""
    try:
        with get_db() as db:
            cursor = db.execute('SELECT id, nombre, email, creado_en FROM usuarios')
            usuarios = [dict(row) for row in cursor.fetchall()]
            return jsonify(usuarios)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/usuarios', methods=['POST'])
def crear_usuario():
    """Crear nuevo usuario"""
    try:
        datos = request.get_json()
        nombre = datos.get('nombre')
        email = datos.get('email')
        password = datos.get('password')
        
        if not all([nombre, email, password]):
            return jsonify({'error': 'Todos los campos son requeridos'}), 400
        
        # Hash de la contraseña
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        with get_db() as db:
            cursor = db.execute(
                'INSERT INTO usuarios (nombre, email, password_hash) VALUES (?, ?, ?)',
                (nombre, email, password_hash)
            )
            db.commit()
            
            nuevo_usuario = {
                'id': cursor.lastrowid,
                'nombre': nombre,
                'email': email
            }
            
            return jsonify(nuevo_usuario), 201
    
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email ya existe'}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Autenticación de usuario"""
    try:
        datos = request.get_json()
        email = datos.get('email')
        password = datos.get('password')
        
        if not all([email, password]):
            return jsonify({'error': 'Email y password requeridos'}), 400
        
        # Hash de la contraseña
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        with get_db() as db:
            cursor = db.execute(
                'SELECT id, nombre, email FROM usuarios WHERE email = ? AND password_hash = ?',
                (email, password_hash)
            )
            usuario = cursor.fetchone()
            
            if usuario:
                # Generar JWT
                payload = {
                    'user_id': usuario['id'],
                    'email': usuario['email'],
                    'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
                }
                
                token = jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')
                
                return jsonify({
                    'token': token,
                    'usuario': dict(usuario)
                })
            else:
                return jsonify({'error': 'Credenciales inválidas'}), 401
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/usuarios/<int:user_id>', methods=['GET'])
@require_auth
def obtener_usuario(user_id):
    """Obtener usuario por ID"""
    try:
        with get_db() as db:
            cursor = db.execute(
                'SELECT id, nombre, email, creado_en FROM usuarios WHERE id = ?',
                (user_id,)
            )
            usuario = cursor.fetchone()
            
            if usuario:
                return jsonify(dict(usuario))
            else:
                return jsonify({'error': 'Usuario no encontrado'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/usuarios/<int:user_id>', methods=['PUT'])
@require_auth
def actualizar_usuario(user_id):
    """Actualizar usuario"""
    try:
        datos = request.get_json()
        nombre = datos.get('nombre')
        email = datos.get('email')
        
        if not all([nombre, email]):
            return jsonify({'error': 'Nombre y email requeridos'}), 400
        
        with get_db() as db:
            cursor = db.execute(
                'UPDATE usuarios SET nombre = ?, email = ? WHERE id = ?',
                (nombre, email, user_id)
            )
            db.commit()
            
            if cursor.rowcount > 0:
                return jsonify({'mensaje': 'Usuario actualizado'})
            else:
                return jsonify({'error': 'Usuario no encontrado'}), 404
    
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email ya existe'}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/usuarios/<int:user_id>', methods=['DELETE'])
@require_auth
def eliminar_usuario(user_id):
    """Eliminar usuario"""
    try:
        with get_db() as db:
            cursor = db.execute('DELETE FROM usuarios WHERE id = ?', (user_id,))
            db.commit()
            
            if cursor.rowcount > 0:
                return jsonify({'mensaje': 'Usuario eliminado'})
            else:
                return jsonify({'error': 'Usuario no encontrado'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Inicializar base de datos
init_db()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

### 4. GraphQL

```python
import graphene
from graphene_sqlalchemy import SQLAlchemyObjectType, SQLAlchemyConnectionField
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

# Configuración de SQLAlchemy
Base = declarative_base()
engine = create_engine('sqlite:///graphql.db')
Session = sessionmaker(bind=engine)

# Modelo de Usuario
class Usuario(Base):
    __tablename__ = 'usuarios'
    
    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    creado_en = Column(DateTime, default=datetime.datetime.utcnow)

# Crear tablas
Base.metadata.create_all(engine)

# Tipos GraphQL
class UsuarioType(SQLAlchemyObjectType):
    class Meta:
        model = Usuario

class UsuarioConnection(graphene.Connection):
    class Meta:
        node = UsuarioType

# Queries
class Query(graphene.ObjectType):
    usuario = graphene.Field(UsuarioType, id=graphene.Int(required=True))
    usuarios = graphene.List(UsuarioType)
    buscar_usuarios = graphene.List(UsuarioType, nombre=graphene.String())
    
    def resolve_usuario(self, info, id):
        session = Session()
        return session.query(Usuario).filter(Usuario.id == id).first()
    
    def resolve_usuarios(self, info):
        session = Session()
        return session.query(Usuario).all()
    
    def resolve_buscar_usuarios(self, info, nombre):
        session = Session()
        return session.query(Usuario).filter(
            Usuario.nombre.contains(nombre)
        ).all()

# Inputs para Mutations
class UsuarioInput(graphene.InputObjectType):
    nombre = graphene.String(required=True)
    email = graphene.String(required=True)

class UsuarioUpdateInput(graphene.InputObjectType):
    nombre = graphene.String()
    email = graphene.String()

# Mutations
class CrearUsuario(graphene.Mutation):
    class Arguments:
        input = UsuarioInput(required=True)
    
    usuario = graphene.Field(UsuarioType)
    success = graphene.Boolean()
    error = graphene.String()
    
    def mutate(self, info, input):
        try:
            session = Session()
            usuario = Usuario(
                nombre=input.nombre,
                email=input.email
            )
            session.add(usuario)
            session.commit()
            
            return CrearUsuario(
                usuario=usuario,
                success=True,
                error=None
            )
        except Exception as e:
            return CrearUsuario(
                usuario=None,
                success=False,
                error=str(e)
            )

class ActualizarUsuario(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        input = UsuarioUpdateInput(required=True)
    
    usuario = graphene.Field(UsuarioType)
    success = graphene.Boolean()
    error = graphene.String()
    
    def mutate(self, info, id, input):
        try:
            session = Session()
            usuario = session.query(Usuario).filter(Usuario.id == id).first()
            
            if not usuario:
                return ActualizarUsuario(
                    usuario=None,
                    success=False,
                    error="Usuario no encontrado"
                )
            
            if input.nombre:
                usuario.nombre = input.nombre
            if input.email:
                usuario.email = input.email
            
            session.commit()
            
            return ActualizarUsuario(
                usuario=usuario,
                success=True,
                error=None
            )
        except Exception as e:
            return ActualizarUsuario(
                usuario=None,
                success=False,
                error=str(e)
            )

class EliminarUsuario(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
    
    success = graphene.Boolean()
    error = graphene.String()
    
    def mutate(self, info, id):
        try:
            session = Session()
            usuario = session.query(Usuario).filter(Usuario.id == id).first()
            
            if not usuario:
                return EliminarUsuario(
                    success=False,
                    error="Usuario no encontrado"
                )
            
            session.delete(usuario)
            session.commit()
            
            return EliminarUsuario(
                success=True,
                error=None
            )
        except Exception as e:
            return EliminarUsuario(
                success=False,
                error=str(e)
            )

class Mutation(graphene.ObjectType):
    crear_usuario = CrearUsuario.Field()
    actualizar_usuario = ActualizarUsuario.Field()
    eliminar_usuario = EliminarUsuario.Field()

# Schema GraphQL
schema = graphene.Schema(query=Query, mutation=Mutation)

# Ejemplo de uso
def ejemplo_graphql():
    """Ejemplo de uso de GraphQL"""
    # Query para obtener usuarios
    query = """
    query {
        usuarios {
            id
            nombre
            email
            creadoEn
        }
    }
    """
    
    resultado = schema.execute(query)
    print("Usuarios:", resultado.data)
    
    # Mutation para crear usuario
    mutation = """
    mutation {
        crearUsuario(input: {nombre: "Nuevo Usuario", email: "nuevo@ejemplo.com"}) {
            usuario {
                id
                nombre
                email
            }
            success
            error
        }
    }
    """
    
    resultado = schema.execute(mutation)
    print("Crear usuario:", resultado.data)
```

### 5. WebSockets

```python
import asyncio
import websockets
import json
import time

class ServidorWebSocket:
    """Servidor WebSocket para chat en tiempo real"""
    
    def __init__(self):
        self.clientes = set()
        self.mensajes = []
    
    async def registrar_cliente(self, websocket, path):
        """Registrar nuevo cliente"""
        self.clientes.add(websocket)
        print(f"🔌 Cliente conectado. Total: {len(self.clientes)}")
        
        # Enviar mensajes anteriores
        if self.mensajes:
            await websocket.send(json.dumps({
                'tipo': 'historial',
                'mensajes': self.mensajes[-10:]  # Últimos 10 mensajes
            }))
        
        try:
            async for mensaje in websocket:
                await self.procesar_mensaje(websocket, mensaje)
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            self.clientes.remove(websocket)
            print(f"🔌 Cliente desconectado. Total: {len(self.clientes)}")
    
    async def procesar_mensaje(self, websocket, mensaje):
        """Procesar mensaje recibido"""
        try:
            datos = json.loads(mensaje)
            tipo = datos.get('tipo')
            
            if tipo == 'mensaje':
                await self.broadcast_mensaje(datos)
            elif tipo == 'ping':
                await websocket.send(json.dumps({'tipo': 'pong'}))
            else:
                await websocket.send(json.dumps({
                    'tipo': 'error',
                    'mensaje': 'Tipo de mensaje no reconocido'
                }))
        
        except json.JSONDecodeError:
            await websocket.send(json.dumps({
                'tipo': 'error',
                'mensaje': 'JSON inválido'
            }))
    
    async def broadcast_mensaje(self, datos):
        """Enviar mensaje a todos los clientes"""
        mensaje_completo = {
            'tipo': 'mensaje',
            'usuario': datos.get('usuario', 'Anónimo'),
            'contenido': datos.get('contenido', ''),
            'timestamp': time.time()
        }
        
        # Guardar mensaje
        self.mensajes.append(mensaje_completo)
        
        # Limitar historial
        if len(self.mensajes) > 100:
            self.mensajes = self.mensajes[-100:]
        
        # Enviar a todos los clientes
        if self.clientes:
            mensaje_json = json.dumps(mensaje_completo)
            await asyncio.gather(
                *[cliente.send(mensaje_json) for cliente in self.clientes],
                return_exceptions=True
            )
    
    async def iniciar(self, host='localhost', port=8765):
        """Iniciar servidor WebSocket"""
        print(f"🚀 Servidor WebSocket iniciando en ws://{host}:{port}")
        
        async with websockets.serve(self.registrar_cliente, host, port):
            await asyncio.Future()  # Mantener vivo

class ClienteWebSocket:
    """Cliente WebSocket para conectar al servidor"""
    
    def __init__(self, uri='ws://localhost:8765'):
        self.uri = uri
        self.websocket = None
    
    async def conectar(self):
        """Conectar al servidor WebSocket"""
        try:
            self.websocket = await websockets.connect(self.uri)
            print(f"✅ Conectado a {self.uri}")
            return True
        except Exception as e:
            print(f"❌ Error de conexión: {e}")
            return False
    
    async def enviar_mensaje(self, usuario, contenido):
        """Enviar mensaje al servidor"""
        if not self.websocket:
            return False
        
        try:
            mensaje = {
                'tipo': 'mensaje',
                'usuario': usuario,
                'contenido': contenido
            }
            await self.websocket.send(json.dumps(mensaje))
            return True
        except Exception as e:
            print(f"❌ Error enviando mensaje: {e}")
            return False
    
    async def escuchar_mensajes(self):
        """Escuchar mensajes del servidor"""
        if not self.websocket:
            return
        
        try:
            async for mensaje in self.websocket:
                datos = json.loads(mensaje)
                print(f"📨 {datos}")
        except Exception as e:
            print(f"❌ Error escuchando mensajes: {e}")
    
    async def cerrar(self):
        """Cerrar conexión"""
        if self.websocket:
            await self.websocket.close()
            print("🔌 Conexión cerrada")

# Ejemplo de uso
async def ejemplo_websocket():
    """Ejemplo de uso de WebSockets"""
    # Iniciar servidor en background
    servidor = ServidorWebSocket()
    task_servidor = asyncio.create_task(
        servidor.iniciar(host='localhost', port=8765)
    )
    
    # Esperar un poco para que el servidor inicie
    await asyncio.sleep(1)
    
    # Crear cliente
    cliente = ClienteWebSocket()
    if await cliente.conectar():
        # Enviar mensaje
        await cliente.enviar_mensaje("Usuario1", "¡Hola a todos!")
        
        # Escuchar mensajes por un tiempo
        task_escucha = asyncio.create_task(cliente.escuchar_mensajes())
        await asyncio.sleep(5)
        
        # Cerrar cliente
        await cliente.cerrar()
    
    # Detener servidor
    task_servidor.cancel()
    try:
        await task_servidor
    except asyncio.CancelledError:
        pass

# Ejecutar ejemplo
if __name__ == "__main__":
    asyncio.run(ejemplo_websocket())
```

## Ejercicios Prácticos

### Ejercicio 1: Cliente HTTP Personalizado

Implementa un cliente HTTP con funcionalidades avanzadas:

```python
import urllib.request
import urllib.parse
import json
import time
from urllib.error import HTTPError, URLError

class ClienteHTTPAvanzado:
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
        self.session = {}
        self.timeout = 30
    
    def get(self, ruta='/', headers=None):
        """Request GET con headers personalizados"""
        try:
            url = urllib.parse.urljoin(self.base_url, ruta)
            request = urllib.request.Request(url)
            
            # Agregar headers
            if headers:
                for key, value in headers.items():
                    request.add_header(key, value)
            
            # Agregar cookies de sesión
            if self.session:
                cookies = '; '.join([f'{k}={v}' for k, v in self.session.items()])
                request.add_header('Cookie', cookies)
            
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                contenido = response.read().decode()
                return {
                    'status': response.status,
                    'headers': dict(response.headers),
                    'contenido': contenido
                }
        
        except HTTPError as e:
            return {'error': f'HTTP Error {e.code}: {e.reason}'}
        except URLError as e:
            return {'error': f'URL Error: {e.reason}'}
        except Exception as e:
            return {'error': str(e)}
    
    def post(self, ruta, datos, headers=None):
        """Request POST con datos JSON"""
        try:
            url = urllib.parse.urljoin(self.base_url, ruta)
            
            # Convertir datos a JSON
            datos_json = json.dumps(datos).encode()
            
            request = urllib.request.Request(url, data=datos_json)
            request.add_header('Content-Type', 'application/json')
            
            # Agregar headers personalizados
            if headers:
                for key, value in headers.items():
                    request.add_header(key, value)
            
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                contenido = response.read().decode()
                return {
                    'status': response.status,
                    'headers': dict(response.headers),
                    'contenido': contenido
                }
        
        except Exception as e:
            return {'error': str(e)}
    
    def login(self, email, password):
        """Autenticación y obtención de token"""
        datos = {'email': email, 'password': password}
        respuesta = self.post('/api/auth/login', datos)
        
        if respuesta.get('status') == 200:
            try:
                datos_respuesta = json.loads(respuesta['contenido'])
                token = datos_respuesta.get('token')
                if token:
                    self.session['Authorization'] = f'Bearer {token}'
                    return True
            except:
                pass
        
        return False
    
    def logout(self):
        """Cerrar sesión"""
        self.session.clear()
        return True

# Uso del cliente
cliente = ClienteHTTPAvanzado('http://localhost:5000')

# Login
if cliente.login('usuario@ejemplo.com', 'password123'):
    print("✅ Login exitoso")
    
    # Obtener usuarios con autenticación
    respuesta = cliente.get('/api/usuarios', {
        'Authorization': cliente.session.get('Authorization')
    })
    print("Usuarios:", respuesta)
    
    # Crear nuevo usuario
    nuevo_usuario = {
        'nombre': 'Nuevo Usuario',
        'email': 'nuevo@ejemplo.com',
        'password': 'password123'
    }
    respuesta = cliente.post('/api/usuarios', nuevo_usuario)
    print("Crear usuario:", respuesta)
    
    # Logout
    cliente.logout()
else:
    print("❌ Login fallido")
```

### Ejercicio 2: API REST Completa

Implementa una API REST completa para gestión de productos:

```python
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configuración
app.config['DATABASE'] = 'productos.db'

def get_db():
    """Obtener conexión a base de datos"""
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    return db

def init_db():
    """Inicializar base de datos"""
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                precio REAL NOT NULL,
                stock INTEGER DEFAULT 0,
                categoria TEXT,
                activo BOOLEAN DEFAULT 1,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        db.execute("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT UNIQUE NOT NULL,
                descripcion TEXT,
                activa BOOLEAN DEFAULT 1
            )
        """)
        
        # Insertar categorías por defecto
        categorias_default = [
            ('Electrónicos', 'Productos electrónicos y tecnología'),
            ('Ropa', 'Vestimenta y accesorios'),
            ('Hogar', 'Artículos para el hogar'),
            ('Deportes', 'Equipamiento deportivo')
        ]
        
        for nombre, descripcion in categorias_default:
            try:
                db.execute(
                    'INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)',
                    (nombre, descripcion)
                )
            except sqlite3.IntegrityError:
                pass  # Categoría ya existe
        
        db.commit()

# Rutas de la API
@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    """Obtener lista de productos con filtros"""
    try:
        # Parámetros de query
        pagina = int(request.args.get('pagina', 1))
        por_pagina = int(request.args.get('por_pagina', 10))
        categoria = request.args.get('categoria')
        busqueda = request.args.get('busqueda')
        ordenar_por = request.args.get('ordenar_por', 'nombre')
        orden = request.args.get('orden', 'ASC')
        
        with get_db() as db:
            # Construir query base
            query = 'SELECT * FROM productos WHERE activo = 1'
            params = []
            
            # Filtros
            if categoria:
                query += ' AND categoria = ?'
                params.append(categoria)
            
            if busqueda:
                query += ' AND (nombre LIKE ? OR descripcion LIKE ?)'
                busqueda_like = f'%{busqueda}%'
                params.extend([busqueda_like, busqueda_like])
            
            # Ordenamiento
            query += f' ORDER BY {ordenar_por} {orden}'
            
            # Paginación
            offset = (pagina - 1) * por_pagina
            query += ' LIMIT ? OFFSET ?'
            params.extend([por_pagina, offset])
            
            # Ejecutar query
            cursor = db.execute(query, params)
            productos = [dict(row) for row in cursor.fetchall()]
            
            # Contar total
            count_query = 'SELECT COUNT(*) as total FROM productos WHERE activo = 1'
            if categoria:
                count_query += ' AND categoria = ?'
            if busqueda:
                count_query += ' AND (nombre LIKE ? OR descripcion LIKE ?)'
            
            count_cursor = db.execute(count_query, params[:-2] if len(params) > 2 else params)
            total = count_cursor.fetchone()['total']
            
            return jsonify({
                'productos': productos,
                'paginacion': {
                    'pagina': pagina,
                    'por_pagina': por_pagina,
                    'total': total,
                    'paginas': (total + por_pagina - 1) // por_pagina
                }
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/productos/<int:producto_id>', methods=['GET'])
def obtener_producto(producto_id):
    """Obtener producto por ID"""
    try:
        with get_db() as db:
            cursor = db.execute(
                'SELECT * FROM productos WHERE id = ? AND activo = 1',
                (producto_id,)
            )
            producto = cursor.fetchone()
            
            if producto:
                return jsonify(dict(producto))
            else:
                return jsonify({'error': 'Producto no encontrado'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/productos', methods=['POST'])
def crear_producto():
    """Crear nuevo producto"""
    try:
        datos = request.get_json()
        
        # Validar campos requeridos
        campos_requeridos = ['nombre', 'precio']
        for campo in campos_requeridos:
            if campo not in datos or not datos[campo]:
                return jsonify({'error': f'Campo {campo} es requerido'}), 400
        
        with get_db() as db:
            cursor = db.execute("""
                INSERT INTO productos (nombre, descripcion, precio, stock, categoria)
                VALUES (?, ?, ?, ?, ?)
            """, (
                datos['nombre'],
                datos.get('descripcion', ''),
                float(datos['precio']),
                int(datos.get('stock', 0)),
                datos.get('categoria', '')
            ))
            db.commit()
            
            nuevo_producto = {
                'id': cursor.lastrowid,
                'nombre': datos['nombre'],
                'descripcion': datos.get('descripcion', ''),
                'precio': float(datos['precio']),
                'stock': int(datos.get('stock', 0)),
                'categoria': datos.get('categoria', ''),
                'activo': True,
                'creado_en': datetime.now().isoformat()
            }
            
            return jsonify(nuevo_producto), 201
    
    except ValueError:
        return jsonify({'error': 'Datos inválidos'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/productos/<int:producto_id>', methods=['PUT'])
def actualizar_producto(producto_id):
    """Actualizar producto existente"""
    try:
        datos = request.get_json()
        
        with get_db() as db:
            # Verificar que el producto existe
            cursor = db.execute(
                'SELECT * FROM productos WHERE id = ? AND activo = 1',
                (producto_id,)
            )
            if not cursor.fetchone():
                return jsonify({'error': 'Producto no encontrado'}), 404
            
            # Construir query de actualización
            campos_actualizables = ['nombre', 'descripcion', 'precio', 'stock', 'categoria']
            campos_a_actualizar = []
            valores = []
            
            for campo in campos_actualizables:
                if campo in datos:
                    campos_a_actualizar.append(f'{campo} = ?')
                    valores.append(datos[campo])
            
            if not campos_a_actualizar:
                return jsonify({'error': 'No hay campos para actualizar'}), 400
            
            # Agregar timestamp de actualización
            campos_a_actualizar.append('actualizado_en = ?')
            valores.append(datetime.now().isoformat())
            valores.append(producto_id)
            
            query = f"UPDATE productos SET {', '.join(campos_a_actualizar)} WHERE id = ?"
            db.execute(query, valores)
            db.commit()
            
            return jsonify({'mensaje': 'Producto actualizado exitosamente'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/productos/<int:producto_id>', methods=['DELETE'])
def eliminar_producto(producto_id):
    """Eliminar producto (soft delete)"""
    try:
        with get_db() as db:
            cursor = db.execute(
                'UPDATE productos SET activo = 0, actualizado_en = ? WHERE id = ?',
                (datetime.now().isoformat(), producto_id)
            )
            db.commit()
            
            if cursor.rowcount > 0:
                return jsonify({'mensaje': 'Producto eliminado exitosamente'})
            else:
                return jsonify({'error': 'Producto no encontrado'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/categorias', methods=['GET'])
def obtener_categorias():
    """Obtener lista de categorías"""
    try:
        with get_db() as db:
            cursor = db.execute('SELECT * FROM categorias WHERE activa = 1')
            categorias = [dict(row) for row in cursor.fetchall()]
            return jsonify(categorias)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Inicializar base de datos
init_db()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
```

## Resumen

En esta clase hemos explorado:

1. **Sockets de bajo nivel** para comunicación TCP/UDP
2. **HTTP/HTTPS** con servidores y clientes personalizados
3. **APIs RESTful** completas con autenticación y validación
4. **GraphQL** para consultas flexibles y eficientes
5. **WebSockets** para comunicación en tiempo real

El networking y las APIs son fundamentales para aplicaciones Python modernas. En la siguiente clase exploraremos Bases de Datos Avanzadas.

## Navegación

- **Anterior**: [Clase 1: Concurrencia y Paralelismo](clase_1_concurrencia_paralelismo.md)
- **Siguiente**: [Clase 3: Bases de Datos Avanzadas](clase_3_bases_datos_avanzadas.md)
- **Inicio del Módulo**: [README del Módulo 5](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
