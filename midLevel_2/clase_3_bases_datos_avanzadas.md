# Clase 3: Bases de Datos Avanzadas

## Descripción

Las bases de datos avanzadas son fundamentales para aplicaciones Python empresariales. Aprenderás a trabajar con SQLAlchemy ORM, MongoDB, Redis, PostgreSQL y control de versiones de esquemas.

## Objetivos

- Implementar ORM avanzado con SQLAlchemy
- Trabajar con bases de datos NoSQL (MongoDB)
- Usar Redis para cache y datos en memoria
- Configurar PostgreSQL avanzado
- Manejar migraciones de esquemas

## Contenido Teórico

### 1. SQLAlchemy ORM Avanzado

```python
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, backref
from sqlalchemy.sql import func
import datetime

Base = declarative_base()

class Usuario(Base):
    __tablename__ = 'usuarios'
    
    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    activo = Column(Boolean, default=True)
    creado_en = Column(DateTime, default=func.now())
    
    # Relaciones
    posts = relationship("Post", back_populates="autor")
    comentarios = relationship("Comentario", back_populates="usuario")

class Post(Base):
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True)
    titulo = Column(String(200), nullable=False)
    contenido = Column(Text)
    autor_id = Column(Integer, ForeignKey('usuarios.id'))
    publicado = Column(Boolean, default=False)
    creado_en = Column(DateTime, default=func.now())
    
    # Relaciones
    autor = relationship("Usuario", back_populates="posts")
    comentarios = relationship("Comentario", back_populates="post")

class Comentario(Base):
    __tablename__ = 'comentarios'
    
    id = Column(Integer, primary_key=True)
    contenido = Column(Text, nullable=False)
    usuario_id = Column(Integer, ForeignKey('usuarios.id'))
    post_id = Column(Integer, ForeignKey('posts.id'))
    creado_en = Column(DateTime, default=func.now())
    
    # Relaciones
    usuario = relationship("Usuario", back_populates="comentarios")
    post = relationship("Post", back_populates="comentarios")

# Configuración
engine = create_engine('sqlite:///blog.db')
Session = sessionmaker(bind=engine)

# Crear tablas
Base.metadata.create_all(engine)

# Operaciones CRUD
def crear_usuario(nombre, email):
    session = Session()
    try:
        usuario = Usuario(nombre=nombre, email=email)
        session.add(usuario)
        session.commit()
        return usuario
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def obtener_usuarios_con_posts():
    session = Session()
    try:
        usuarios = session.query(Usuario).options(
            joinedload(Usuario.posts)
        ).all()
        return usuarios
    finally:
        session.close()

def buscar_posts_por_autor(autor_id):
    session = Session()
    try:
        posts = session.query(Post).filter(
            Post.autor_id == autor_id,
            Post.publicado == True
        ).all()
        return posts
    finally:
        session.close()
```

### 2. MongoDB con PyMongo

```python
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
import datetime

class MongoDBManager:
    def __init__(self, connection_string="mongodb://localhost:27017/"):
        self.client = MongoClient(connection_string)
        self.db = self.client['blog_db']
    
    def crear_usuario(self, nombre, email, edad):
        try:
            usuario = {
                'nombre': nombre,
                'email': email,
                'edad': edad,
                'activo': True,
                'creado_en': datetime.datetime.utcnow()
            }
            
            resultado = self.db.usuarios.insert_one(usuario)
            usuario['_id'] = resultado.inserted_id
            return usuario
        
        except DuplicateKeyError:
            raise ValueError("Email ya existe")
    
    def buscar_usuarios(self, filtro=None):
        if filtro is None:
            filtro = {}
        
        usuarios = list(self.db.usuarios.find(filtro))
        return usuarios
    
    def actualizar_usuario(self, user_id, datos):
        resultado = self.db.usuarios.update_one(
            {'_id': user_id},
            {'$set': datos}
        )
        return resultado.modified_count > 0
    
    def eliminar_usuario(self, user_id):
        resultado = self.db.usuarios.delete_one({'_id': user_id})
        return resultado.deleted_count > 0
    
    def crear_indice(self, coleccion, campo):
        self.db[coleccion].create_index(campo, unique=True)
    
    def agregar_comentario(self, post_id, usuario_id, contenido):
        comentario = {
            'post_id': post_id,
            'usuario_id': usuario_id,
            'contenido': contenido,
            'creado_en': datetime.datetime.utcnow()
        }
        
        resultado = self.db.comentarios.insert_one(comentario)
        return resultado.inserted_id

# Uso
mongo_manager = MongoDBManager()
usuario = mongo_manager.crear_usuario("Juan", "juan@ejemplo.com", 25)
```

### 3. Redis para Cache

```python
import redis
import json
import pickle
from datetime import timedelta

class RedisCache:
    def __init__(self, host='localhost', port=6379, db=0):
        self.redis_client = redis.Redis(host=host, port=port, db=db)
    
    def set_cache(self, key, value, ttl=3600):
        """Guardar en cache con TTL"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            self.redis_client.setex(key, ttl, value)
            return True
        except Exception as e:
            print(f"Error guardando en cache: {e}")
            return False
    
    def get_cache(self, key):
        """Obtener de cache"""
        try:
            value = self.redis_client.get(key)
            if value:
                try:
                    return json.loads(value)
                except:
                    return value.decode()
            return None
        except Exception as e:
            print(f"Error obteniendo de cache: {e}")
            return None
    
    def delete_cache(self, key):
        """Eliminar de cache"""
        return self.redis_client.delete(key)
    
    def set_hash(self, key, data, ttl=3600):
        """Guardar hash en cache"""
        try:
            self.redis_client.hmset(key, data)
            if ttl:
                self.redis_client.expire(key, ttl)
            return True
        except Exception as e:
            print(f"Error guardando hash: {e}")
            return False
    
    def get_hash(self, key):
        """Obtener hash de cache"""
        try:
            return self.redis_client.hgetall(key)
        except Exception as e:
            print(f"Error obteniendo hash: {e}")
            return {}
    
    def increment_counter(self, key, amount=1):
        """Incrementar contador"""
        return self.redis_client.incr(key, amount)
    
    def set_expiring_key(self, key, value, ttl):
        """Clave con expiración automática"""
        return self.redis_client.setex(key, ttl, value)

# Uso
cache = RedisCache()
cache.set_cache("usuario:123", {"nombre": "Juan", "email": "juan@ejemplo.com"}, 1800)
usuario = cache.get_cache("usuario:123")
```

### 4. PostgreSQL Avanzado

```python
import psycopg2
from psycopg2.extras import RealDictCursor
import json

class PostgreSQLManager:
    def __init__(self, connection_string):
        self.connection_string = connection_string
    
    def get_connection(self):
        return psycopg2.connect(self.connection_string)
    
    def crear_tabla_usuarios(self):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id SERIAL PRIMARY KEY,
                        nombre VARCHAR(100) NOT NULL,
                        email VARCHAR(100) UNIQUE NOT NULL,
                        datos_json JSONB,
                        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Crear índices
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_usuarios_email ON usuarios(email)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_usuarios_datos_json ON usuarios USING GIN(datos_json)")
                
                conn.commit()
    
    def insertar_usuario(self, nombre, email, datos_adicionales=None):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO usuarios (nombre, email, datos_json)
                    VALUES (%s, %s, %s)
                    RETURNING id
                """, (nombre, email, json.dumps(datos_adicionales) if datos_adicionales else None))
                
                user_id = cursor.fetchone()[0]
                conn.commit()
                return user_id
    
    def buscar_usuarios_json(self, campo, valor):
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT * FROM usuarios 
                    WHERE datos_json->>%s = %s
                """, (campo, valor))
                
                return cursor.fetchall()
    
    def actualizar_datos_json(self, user_id, datos):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE usuarios 
                    SET datos_json = datos_json || %s
                    WHERE id = %s
                """, (json.dumps(datos), user_id))
                
                conn.commit()
                return cursor.rowcount > 0

# Uso
pg_manager = PostgreSQLManager("postgresql://user:pass@localhost/dbname")
pg_manager.crear_tabla_usuarios()
```

### 5. Sistema de Migraciones

```python
import sqlite3
import os
from datetime import datetime

class MigrationManager:
    def __init__(self, db_path, migrations_dir="migrations"):
        self.db_path = db_path
        self.migrations_dir = migrations_dir
        self.ensure_migrations_table()
    
    def ensure_migrations_table(self):
        """Crear tabla de migraciones si no existe"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS migrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version VARCHAR(50) UNIQUE NOT NULL,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
    
    def create_migration(self, name, up_sql, down_sql):
        """Crear nueva migración"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{name}.sql"
        
        os.makedirs(self.migrations_dir, exist_ok=True)
        
        with open(os.path.join(self.migrations_dir, filename), 'w') as f:
            f.write(f"-- Migration: {name}\n")
            f.write(f"-- Version: {timestamp}_{name}\n\n")
            f.write("-- UP\n")
            f.write(up_sql)
            f.write("\n\n-- DOWN\n")
            f.write(down_sql)
        
        return filename
    
    def get_applied_migrations(self):
        """Obtener migraciones aplicadas"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT version FROM migrations ORDER BY id")
            return [row[0] for row in cursor.fetchall()]
    
    def get_pending_migrations(self):
        """Obtener migraciones pendientes"""
        applied = set(self.get_applied_migrations())
        pending = []
        
        if os.path.exists(self.migrations_dir):
            for filename in sorted(os.listdir(self.migrations_dir)):
                if filename.endswith('.sql'):
                    version = filename[:-4]  # Remover .sql
                    if version not in applied:
                        pending.append(filename)
        
        return pending
    
    def apply_migration(self, filename):
        """Aplicar migración"""
        with open(os.path.join(self.migrations_dir, filename), 'r') as f:
            content = f.read()
        
        # Separar UP y DOWN
        parts = content.split('-- DOWN')
        up_sql = parts[0].split('-- UP')[1].strip()
        
        with sqlite3.connect(self.db_path) as conn:
            try:
                # Ejecutar SQL de migración
                conn.executescript(up_sql)
                
                # Registrar migración aplicada
                version = filename[:-4]
                conn.execute(
                    "INSERT INTO migrations (version) VALUES (?)",
                    (version,)
                )
                
                conn.commit()
                print(f"✅ Migración aplicada: {filename}")
                return True
            
            except Exception as e:
                conn.rollback()
                print(f"❌ Error aplicando migración {filename}: {e}")
                return False
    
    def migrate(self):
        """Aplicar todas las migraciones pendientes"""
        pending = self.get_pending_migrations()
        
        if not pending:
            print("✅ No hay migraciones pendientes")
            return
        
        print(f"🔄 Aplicando {len(pending)} migraciones...")
        
        for filename in pending:
            if not self.apply_migration(filename):
                print(f"❌ Falló la migración: {filename}")
                break
        
        print("✅ Migraciones completadas")

# Uso
migration_manager = MigrationManager("app.db")

# Crear migración
migration_manager.create_migration(
    "add_user_roles",
    """
    ALTER TABLE usuarios ADD COLUMN role VARCHAR(50) DEFAULT 'user';
    CREATE INDEX idx_usuarios_role ON usuarios(role);
    """,
    """
    DROP INDEX idx_usuarios_role;
    ALTER TABLE usuarios DROP COLUMN role;
    """
)

# Aplicar migraciones
migration_manager.migrate()
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Cache Distribuido

Implementa un sistema de cache distribuido:

```python
import redis
import json
import hashlib
from functools import wraps

class CacheDistribuido:
    def __init__(self, redis_hosts=['localhost:6379']):
        self.redis_clients = []
        for host in redis_hosts:
            host, port = host.split(':')
            self.redis_clients.append(redis.Redis(host=host, port=int(port)))
    
    def get_cache(self, key):
        """Obtener de cache distribuido"""
        for client in self.redis_clients:
            try:
                value = client.get(key)
                if value:
                    return json.loads(value)
            except:
                continue
        return None
    
    def set_cache(self, key, value, ttl=3600):
        """Guardar en todos los nodos de cache"""
        success = False
        for client in self.redis_clients:
            try:
                client.setex(key, ttl, json.dumps(value))
                success = True
            except:
                continue
        return success

def cache_function(ttl=300):
    """Decorador para cachear funciones"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generar clave de cache
            cache_key = f"{func.__name__}:{hashlib.md5(str(args).encode()).hexdigest()}"
            
            # Intentar obtener de cache
            cache = CacheDistribuido()
            cached_result = cache.get_cache(cache_key)
            
            if cached_result is not None:
                return cached_result
            
            # Ejecutar función y guardar en cache
            result = func(*args, **kwargs)
            cache.set_cache(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator

# Uso
@cache_function(ttl=600)
def obtener_usuario_por_id(user_id):
    # Simular consulta a base de datos
    import time
    time.sleep(1)
    return {"id": user_id, "nombre": f"Usuario {user_id}"}
```

### Ejercicio 2: ORM Personalizado

Implementa un ORM personalizado:

```python
class SimpleORM:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def create_table(self, table_name, columns):
        """Crear tabla dinámicamente"""
        with sqlite3.connect(self.db_path) as conn:
            columns_sql = ", ".join([f"{name} {type_}" for name, type_ in columns.items()])
            conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_sql})")
            conn.commit()
    
    def insert(self, table_name, data):
        """Insertar datos"""
        with sqlite3.connect(self.db_path) as conn:
            columns = ", ".join(data.keys())
            placeholders = ", ".join(["?" for _ in data])
            
            conn.execute(
                f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})",
                list(data.values())
            )
            conn.commit()
    
    def select(self, table_name, where=None, limit=None):
        """Seleccionar datos"""
        with sqlite3.connect(self.db_path) as conn:
            query = f"SELECT * FROM {table_name}"
            params = []
            
            if where:
                conditions = " AND ".join([f"{k} = ?" for k in where.keys()])
                query += f" WHERE {conditions}"
                params.extend(where.values())
            
            if limit:
                query += f" LIMIT {limit}"
            
            cursor = conn.execute(query, params)
            return cursor.fetchall()

# Uso
orm = SimpleORM("test.db")
orm.create_table("productos", {
    "id": "INTEGER PRIMARY KEY",
    "nombre": "TEXT",
    "precio": "REAL"
})

orm.insert("productos", {"nombre": "Laptop", "precio": 999.99})
productos = orm.select("productos", where={"precio": 999.99})
```

## Resumen

En esta clase hemos explorado:

1. **SQLAlchemy ORM** avanzado con relaciones y consultas complejas
2. **MongoDB** para bases de datos NoSQL con PyMongo
3. **Redis** para cache y datos en memoria
4. **PostgreSQL** avanzado con JSONB e índices
5. **Sistema de migraciones** para control de versiones de esquemas

Las bases de datos avanzadas son esenciales para aplicaciones Python empresariales. En la siguiente clase exploraremos Seguridad y Criptografía.

## Navegación

- **Anterior**: [Clase 2: Networking y APIs](clase_2_networking_apis.md)
- **Siguiente**: [Clase 4: Seguridad y Criptografía](clase_4_seguridad_criptografia.md)
- **Inicio del Módulo**: [README del Módulo 5](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
