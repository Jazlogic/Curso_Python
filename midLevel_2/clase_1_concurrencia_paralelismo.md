# Clase 1: Concurrencia y Paralelismo

## Descripción

La concurrencia y el paralelismo son fundamentales para aplicaciones Python de alto rendimiento. Aprenderás a implementar aplicaciones concurrentes y paralelas usando threading, multiprocessing, asyncio y concurrent.futures.

## Objetivos

- Comprender diferencias entre concurrencia y paralelismo
- Implementar threading para tareas concurrentes
- Usar multiprocessing para paralelismo real
- Aplicar asyncio para programación asíncrona
- Manejar concurrent.futures para tareas complejas

## Contenido Teórico

### 1. Conceptos Fundamentales

```python
import time
import threading
import multiprocessing
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# Concurrencia vs Paralelismo
def ejemplo_concurrencia():
    """Ejemplo de concurrencia con threading"""
    def tarea(nombre, duracion):
        print(f"🚀 {nombre} iniciando...")
        time.sleep(duracion)
        print(f"✅ {nombre} completado")
    
    # Crear hilos concurrentes
    hilo1 = threading.Thread(target=tarea, args=("Tarea A", 2))
    hilo2 = threading.Thread(target=tarea, args=("Tarea B", 3))
    
    inicio = time.time()
    hilo1.start()
    hilo2.start()
    
    hilo1.join()
    hilo2.join()
    
    tiempo_total = time.time() - inicio
    print(f"⏱️ Tiempo total: {tiempo_total:.2f}s")

def ejemplo_paralelismo():
    """Ejemplo de paralelismo con multiprocessing"""
    def tarea_intensiva(n):
        resultado = sum(i**2 for i in range(n))
        return resultado
    
    # Crear procesos paralelos
    with ProcessPoolExecutor(max_workers=4) as executor:
        futures = [
            executor.submit(tarea_intensiva, 1000000)
            for _ in range(4)
        ]
        
        resultados = [future.result() for future in futures]
        print(f"📊 Resultados: {resultados[:3]}...")
```

### 2. Threading y Sincronización

```python
import threading
from threading import Lock, Semaphore, Event
import queue

class ContadorThreadSafe:
    """Contador thread-safe usando locks"""
    def __init__(self):
        self.valor = 0
        self.lock = Lock()
    
    def incrementar(self):
        with self.lock:
            valor_actual = self.valor
            time.sleep(0.001)  # Simular trabajo
            self.valor = valor_actual + 1
    
    def obtener_valor(self):
        with self.lock:
            return self.valor

def ejemplo_locks():
    """Ejemplo de uso de locks"""
    contador = ContadorThreadSafe()
    hilos = []
    
    # Crear múltiples hilos que incrementan
    for i in range(10):
        hilo = threading.Thread(target=contador.incrementar)
        hilos.append(hilo)
        hilo.start()
    
    # Esperar a que terminen
    for hilo in hilos:
        hilo.join()
    
    print(f"🔢 Valor final: {contador.obtener_valor()}")

class ProductorConsumidor:
    """Ejemplo de productor-consumidor con Queue"""
    def __init__(self, max_items=10):
        self.cola = queue.Queue(maxsize=max_items)
        self.evento_parar = Event()
    
    def productor(self, nombre):
        """Producir items"""
        for i in range(5):
            if self.evento_parar.is_set():
                break
            
            item = f"Item-{nombre}-{i}"
            self.cola.put(item)
            print(f"📦 {nombre} produjo: {item}")
            time.sleep(0.5)
    
    def consumidor(self, nombre):
        """Consumir items"""
        while not self.evento_parar.is_set():
            try:
                item = self.cola.get(timeout=1)
                print(f"🛒 {nombre} consumió: {item}")
                self.cola.task_done()
                time.sleep(0.3)
            except queue.Empty:
                continue
    
    def ejecutar(self):
        """Ejecutar productor-consumidor"""
        # Crear hilos
        hilos_productores = [
            threading.Thread(target=self.productor, args=(f"P{i}",))
            for i in range(2)
        ]
        
        hilos_consumidores = [
            threading.Thread(target=self.consumidor, args=(f"C{i}",))
            for i in range(3)
        ]
        
        # Iniciar hilos
        for hilo in hilos_productores + hilos_consumidores:
            hilo.start()
        
        # Esperar a que terminen los productores
        for hilo in hilos_productores:
            hilo.join()
        
        # Señalar parada
        self.evento_parar.set()
        
        # Esperar a que terminen los consumidores
        for hilo in hilos_consumidores:
            hilo.join()
        
        print("✅ Productor-consumidor completado")
```

### 3. Multiprocessing

```python
import multiprocessing
from multiprocessing import Process, Pool, Queue, Manager

def tarea_cpu_intensiva(n):
    """Tarea intensiva de CPU para multiprocessing"""
    resultado = 0
    for i in range(n):
        resultado += i ** 2
    return resultado

def ejemplo_multiprocessing_basico():
    """Ejemplo básico de multiprocessing"""
    procesos = []
    
    # Crear procesos
    for i in range(4):
        proceso = Process(target=tarea_cpu_intensiva, args=(1000000,))
        procesos.append(proceso)
        proceso.start()
    
    # Esperar a que terminen
    for proceso in procesos:
        proceso.join()
    
    print("✅ Procesos completados")

def ejemplo_pool():
    """Ejemplo usando ProcessPool"""
    with Pool(processes=4) as pool:
        # Mapear tarea a múltiples valores
        numeros = [100000, 200000, 300000, 400000]
        resultados = pool.map(tarea_cpu_intensiva, numeros)
        
        print(f"📊 Resultados: {resultados}")

class ProcesadorDatos:
    """Procesador de datos usando multiprocessing"""
    def __init__(self, num_workers=4):
        self.num_workers = num_workers
        self.manager = Manager()
        self.cola_entrada = self.manager.Queue()
        self.cola_salida = self.manager.Queue()
    
    def procesar_datos(self, datos):
        """Procesar datos en paralelo"""
        # Llenar cola de entrada
        for dato in datos:
            self.cola_entrada.put(dato)
        
        # Crear workers
        workers = []
        for i in range(self.num_workers):
            worker = Process(target=self._worker, args=(i,))
            workers.append(worker)
            worker.start()
        
        # Agregar señales de parada
        for _ in range(self.num_workers):
            self.cola_entrada.put(None)
        
        # Esperar a que terminen
        for worker in workers:
            worker.join()
        
        # Recolectar resultados
        resultados = []
        while not self.cola_salida.empty():
            resultados.append(self.cola_salida.get())
        
        return resultados
    
    def _worker(self, worker_id):
        """Worker individual"""
        while True:
            dato = self.cola_entrada.get()
            if dato is None:
                break
            
            # Procesar dato
            resultado = self._procesar_dato(dato)
            self.cola_salida.put(resultado)
    
    def _procesar_dato(self, dato):
        """Procesar un dato individual"""
        # Simular procesamiento
        time.sleep(0.1)
        return f"Procesado-{dato}"
```

### 4. AsyncIO

```python
import asyncio
import aiohttp
import aiofiles

async def tarea_asincrona(nombre, duracion):
    """Tarea asíncrona simple"""
    print(f"🚀 {nombre} iniciando...")
    await asyncio.sleep(duracion)
    print(f"✅ {nombre} completado")
    return f"Resultado de {nombre}"

async def ejemplo_asyncio_basico():
    """Ejemplo básico de asyncio"""
    # Crear múltiples tareas
    tareas = [
        tarea_asincrona("Tarea A", 2),
        tarea_asincrona("Tarea B", 1),
        tarea_asincrona("Tarea C", 3)
    ]
    
    # Ejecutar concurrentemente
    resultados = await asyncio.gather(*tareas)
    print(f"📊 Resultados: {resultados}")

async def descargar_url(session, url):
    """Descargar una URL de forma asíncrona"""
    try:
        async with session.get(url) as response:
            contenido = await response.text()
            return len(contenido)
    except Exception as e:
        return f"Error: {e}"

async def ejemplo_descargas_concurrentes():
    """Ejemplo de descargas concurrentes"""
    urls = [
        "https://httpbin.org/delay/1",
        "https://httpbin.org/delay/2",
        "https://httpbin.org/delay/1",
        "https://httpbin.org/delay/3"
    ]
    
    async with aiohttp.ClientSession() as session:
        tareas = [descargar_url(session, url) for url in urls]
        resultados = await asyncio.gather(*tareas)
        
        print(f"📥 Tamaños de descarga: {resultados}")

class ServidorAsincrono:
    """Servidor HTTP asíncrono simple"""
    def __init__(self, host='localhost', port=8080):
        self.host = host
        self.port = port
    
    async def handle_request(self, reader, writer):
        """Manejar request HTTP"""
        # Leer request
        data = await reader.read(1024)
        request = data.decode()
        
        # Parsear primera línea
        primera_linea = request.split('\n')[0]
        metodo, ruta, version = primera_linea.split(' ')
        
        # Generar response
        if ruta == '/':
            response = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<h1>Servidor Asíncrono</h1>"
        else:
            response = "HTTP/1.1 404 Not Found\r\nContent-Type: text/html\r\n\r\n<h1>404 - No encontrado</h1>"
        
        # Enviar response
        writer.write(response.encode())
        await writer.drain()
        writer.close()
        await writer.wait_closed()
    
    async def start(self):
        """Iniciar servidor"""
        server = await asyncio.start_server(
            self.handle_request, self.host, self.port
        )
        
        print(f"🌐 Servidor iniciado en http://{self.host}:{self.port}")
        
        async with server:
            await server.serve_forever()
```

### 5. Concurrent.futures

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
import time

def tarea_con_futuro(nombre, duracion):
    """Tarea que retorna un futuro"""
    time.sleep(duracion)
    return f"Completado: {nombre}"

def ejemplo_futures_basico():
    """Ejemplo básico de futures"""
    with ThreadPoolExecutor(max_workers=3) as executor:
        # Enviar tareas
        futures = [
            executor.submit(tarea_con_futuro, f"Tarea-{i}", i+1)
            for i in range(5)
        ]
        
        # Procesar resultados a medida que se completan
        for future in as_completed(futures):
            resultado = future.result()
            print(f"✅ {resultado}")

def ejemplo_futures_con_timeout():
    """Ejemplo de futures con timeout"""
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(tarea_con_futuro, f"Tarea-{i}", i+2)
            for i in range(3)
        ]
        
        # Esperar con timeout
        try:
            for future in as_completed(futures, timeout=3):
                resultado = future.result()
                print(f"✅ {resultado}")
        except TimeoutError:
            print("⏰ Timeout alcanzado")

class ProcesadorConcurrente:
    """Procesador usando concurrent.futures"""
    def __init__(self, max_workers=4):
        self.max_workers = max_workers
    
    def procesar_lista(self, items, procesar_func):
        """Procesar lista de items concurrentemente"""
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Enviar todas las tareas
            futures = [
                executor.submit(procesar_func, item)
                for item in items
            ]
            
            # Recolectar resultados
            resultados = []
            for future in as_completed(futures):
                try:
                    resultado = future.result()
                    resultados.append(resultado)
                except Exception as e:
                    print(f"❌ Error: {e}")
            
            return resultados
    
    def procesar_paralelo(self, items, procesar_func):
        """Procesar items en paralelo usando procesos"""
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            # Usar map para procesamiento paralelo
            resultados = list(executor.map(procesar_func, items))
            return resultados
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Descarga Concurrente

Implementa un sistema de descarga concurrente:

```python
import requests
import threading
from concurrent.futures import ThreadPoolExecutor
import time

class DescargadorConcurrente:
    def __init__(self, max_workers=5):
        self.max_workers = max_workers
        self.session = requests.Session()
    
    def descargar_archivo(self, url, nombre_archivo):
        """Descargar un archivo individual"""
        try:
            response = self.session.get(url, stream=True)
            response.raise_for_status()
            
            with open(nombre_archivo, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return f"✅ {nombre_archivo} descargado"
        except Exception as e:
            return f"❌ Error descargando {nombre_archivo}: {e}"
    
    def descargar_multiple(self, urls_archivos):
        """Descargar múltiples archivos concurrentemente"""
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [
                executor.submit(self.descargar_archivo, url, nombre)
                for url, nombre in urls_archivos
            ]
            
            resultados = []
            for future in futures:
                resultado = future.result()
                resultados.append(resultado)
                print(resultado)
            
            return resultados

# Uso del descargador
urls_archivos = [
    ("https://httpbin.org/bytes/1024", "archivo1.bin"),
    ("https://httpbin.org/bytes/2048", "archivo2.bin"),
    ("https://httpbin.org/bytes/512", "archivo3.bin"),
    ("https://httpbin.org/bytes/4096", "archivo4.bin"),
    ("https://httpbin.org/bytes/1024", "archivo5.bin")
]

descargador = DescargadorConcurrente(max_workers=3)
resultados = descargador.descargar_multiple(urls_archivos)
```

### Ejercicio 2: Procesamiento Paralelo de Datos

Implementa procesamiento paralelo de datos:

```python
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
import math

def procesar_chunk(chunk):
    """Procesar un chunk de datos"""
    # Simular procesamiento intensivo
    resultado = sum(math.sqrt(i) for i in chunk)
    return resultado

class ProcesadorDatosParalelo:
    def __init__(self, num_workers=None):
        self.num_workers = num_workers or multiprocessing.cpu_count()
    
    def procesar_datos(self, datos, chunk_size=1000):
        """Procesar datos en chunks paralelos"""
        # Dividir datos en chunks
        chunks = [
            datos[i:i + chunk_size]
            for i in range(0, len(datos), chunk_size)
        ]
        
        # Procesar chunks en paralelo
        with ProcessPoolExecutor(max_workers=self.num_workers) as executor:
            resultados = list(executor.map(procesar_chunk, chunks))
        
        return sum(resultados)

# Generar datos de prueba
datos_prueba = list(range(100000))

# Procesar datos
procesador = ProcesadorDatosParalelo()
resultado = procesador.procesar_datos(datos_prueba)
print(f"📊 Resultado del procesamiento: {resultado:.2f}")
```

### Ejercicio 3: Servidor Web Concurrente

Implementa un servidor web concurrente:

```python
import socket
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

class ManejadorConcurrente(BaseHTTPRequestHandler):
    def do_GET(self):
        """Manejar requests GET"""
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            
            html = """
            <html>
                <head><title>Servidor Concurrente</title></head>
                <body>
                    <h1>Servidor Python Concurrente</h1>
                    <p>Hora actual: {}</p>
                    <p>Thread ID: {}</p>
                </body>
            </html>
            """.format(
                time.strftime('%H:%M:%S'),
                threading.current_thread().ident
            )
            
            self.wfile.write(html.encode())
        
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            
            status = {
                'timestamp': time.time(),
                'thread_id': threading.current_thread().ident,
                'active_threads': threading.active_count()
            }
            
            self.wfile.write(json.dumps(status).encode())
        
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 - No encontrado')
    
    def log_message(self, format, *args):
        """Personalizar logging"""
        print(f"[{time.strftime('%H:%M:%S')}] {format % args}")

class ServidorConcurrente:
    def __init__(self, host='localhost', port=8000):
        self.host = host
        self.port = port
        self.server = None
    
    def iniciar(self):
        """Iniciar servidor concurrente"""
        try:
            self.server = HTTPServer((self.host, self.port), ManejadorConcurrente)
            print(f"🚀 Servidor iniciado en http://{self.host}:{self.port}")
            print(f"📊 Thread principal: {threading.current_thread().ident}")
            
            # Iniciar servidor en thread separado
            thread_servidor = threading.Thread(target=self.server.serve_forever)
            thread_servidor.daemon = True
            thread_servidor.start()
            
            # Mantener vivo el thread principal
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Deteniendo servidor...")
                self.server.shutdown()
                print("✅ Servidor detenido")
        
        except Exception as e:
            print(f"❌ Error: {e}")

# Ejecutar servidor
if __name__ == "__main__":
    servidor = ServidorConcurrente()
    servidor.iniciar()
```

## Proyecto Práctico: Servidor Web Concurrente

Crea un servidor web que maneje múltiples requests concurrentemente:

```python
import asyncio
import aiohttp
from aiohttp import web
import json
import time

class ServidorWebAsincrono:
    def __init__(self):
        self.app = web.Application()
        self.setup_routes()
    
    def setup_routes(self):
        """Configurar rutas del servidor"""
        self.app.router.add_get('/', self.pagina_principal)
        self.app.router.add_get('/api/usuarios', self.obtener_usuarios)
        self.app.router.add_post('/api/usuarios', self.crear_usuario)
        self.app.router.add_get('/api/usuarios/{id}', self.obtener_usuario)
    
    async def pagina_principal(self, request):
        """Página principal"""
        html = """
        <html>
            <head><title>Servidor Asíncrono</title></head>
            <body>
                <h1>Servidor Web Asíncrono</h1>
                <p>Hora: {}</p>
                <p>Thread: {}</p>
                <ul>
                    <li><a href="/api/usuarios">Ver usuarios</a></li>
                    <li><a href="/api/usuarios">Crear usuario (POST)</a></li>
                </ul>
            </body>
        </html>
        """.format(
            time.strftime('%H:%M:%S'),
            asyncio.current_task().get_name()
        )
        
        return web.Response(text=html, content_type='text/html')
    
    async def obtener_usuarios(self, request):
        """Obtener lista de usuarios"""
        # Simular delay de base de datos
        await asyncio.sleep(0.1)
        
        usuarios = [
            {'id': 1, 'nombre': 'Juan', 'email': 'juan@ejemplo.com'},
            {'id': 2, 'nombre': 'Ana', 'email': 'ana@ejemplo.com'},
            {'id': 3, 'nombre': 'Carlos', 'email': 'carlos@ejemplo.com'}
        ]
        
        return web.json_response(usuarios)
    
    async def crear_usuario(self, request):
        """Crear nuevo usuario"""
        try:
            data = await request.json()
            
            # Simular validación y guardado
            await asyncio.sleep(0.2)
            
            nuevo_usuario = {
                'id': 4,
                'nombre': data.get('nombre', ''),
                'email': data.get('email', '')
            }
            
            return web.json_response(nuevo_usuario, status=201)
        
        except Exception as e:
            return web.json_response(
                {'error': str(e)}, 
                status=400
            )
    
    async def obtener_usuario(self, request):
        """Obtener usuario por ID"""
        user_id = int(request.match_info['id'])
        
        # Simular búsqueda en base de datos
        await asyncio.sleep(0.1)
        
        if user_id == 1:
            usuario = {'id': 1, 'nombre': 'Juan', 'email': 'juan@ejemplo.com'}
            return web.json_response(usuario)
        else:
            return web.json_response(
                {'error': 'Usuario no encontrado'}, 
                status=404
            )
    
    async def iniciar(self, host='localhost', port=8080):
        """Iniciar servidor"""
        runner = web.AppRunner(self.app)
        await runner.setup()
        
        site = web.TCPSite(runner, host, port)
        await site.start()
        
        print(f"🚀 Servidor asíncrono iniciado en http://{host}:{port}")
        print("🔄 Presiona Ctrl+C para detener")
        
        try:
            await asyncio.Future()  # Mantener vivo
        except KeyboardInterrupt:
            print("\n🛑 Deteniendo servidor...")
            await runner.cleanup()
            print("✅ Servidor detenido")

# Ejecutar servidor
async def main():
    servidor = ServidorWebAsincrono()
    await servidor.iniciar()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen

En esta clase hemos explorado:

1. **Conceptos fundamentales** de concurrencia vs paralelismo
2. **Threading** para tareas concurrentes con sincronización
3. **Multiprocessing** para paralelismo real de CPU
4. **AsyncIO** para programación asíncrona eficiente
5. **Concurrent.futures** para manejo avanzado de tareas concurrentes

La concurrencia y paralelismo son esenciales para aplicaciones Python de alto rendimiento. En la siguiente clase exploraremos Networking y APIs.

## Navegación

- **Siguiente**: [Clase 2: Networking y APIs](clase_2_networking_apis.md)
- **Inicio del Módulo**: [README del Módulo 5](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
