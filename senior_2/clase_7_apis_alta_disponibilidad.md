# Clase 7: APIs de Alta Disponibilidad

## Objetivos de la Clase
- Implementar circuit breakers y fallbacks
- Crear load balancing y health checks
- Implementar rate limiting y throttling
- Crear sistemas de retry y timeout
- Implementar graceful degradation

## 1. Circuit Breakers y Fallbacks

### Circuit Breaker Pattern
```python
# apis/circuit_breaker.py
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import asyncio
import time
import random
from enum import Enum
import functools

class CircuitState(Enum):
    CLOSED = "closed"      # Funcionando normalmente
    OPEN = "open"          # Fallando, no permitir llamadas
    HALF_OPEN = "half_open"  # Probando si se recuperó

@dataclass
class CircuitBreakerConfig:
    """Configuración del circuit breaker"""
    failure_threshold: int = 5        # Fallos antes de abrir
    recovery_timeout: int = 60        # Segundos antes de probar
    expected_exception: type = Exception  # Excepción que cuenta como fallo
    success_threshold: int = 2        # Éxitos para cerrar
    timeout: float = 30.0             # Timeout de operaciones

class CircuitBreaker:
    """Implementación del patrón Circuit Breaker"""
    
    def __init__(self, name: str, config: CircuitBreakerConfig):
        self.name = name
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.last_state_change = datetime.now(timezone.utc)
        
        # Métricas
        self.total_requests = 0
        self.total_failures = 0
        self.total_timeouts = 0
        
    def __call__(self, func: Callable) -> Callable:
        """Decorador para aplicar circuit breaker"""
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return self.call(func, *args, **kwargs)
        return wrapper
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Ejecutar función con circuit breaker"""
        if not self._can_execute():
            raise Exception(f"Circuit breaker '{self.name}' is {self.state.value}")
        
        self.total_requests += 1
        start_time = time.time()
        
        try:
            # Ejecutar función con timeout
            if asyncio.iscoroutinefunction(func):
                result = asyncio.run(self._async_call_with_timeout(func, *args, **kwargs))
            else:
                result = self._sync_call_with_timeout(func, *args, **kwargs)
            
            # Éxito
            self._on_success()
            return result
            
        except Exception as e:
            # Fallo
            self._on_failure(e)
            raise
    
    def _can_execute(self) -> bool:
        """Verificar si se puede ejecutar"""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            # Verificar si ha pasado el tiempo de recuperación
            if (datetime.now(timezone.utc) - self.last_failure_time).total_seconds() >= self.config.recovery_timeout:
                self._transition_to_half_open()
                return True
            return False
        
        if self.state == CircuitState.HALF_OPEN:
            return True
        
        return False
    
    def _sync_call_with_timeout(self, func: Callable, *args, **kwargs) -> Any:
        """Llamada síncrona con timeout"""
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError(f"Function {func.__name__} timed out")
        
        # Configurar timeout (solo en Unix)
        try:
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(int(self.config.timeout))
            
            result = func(*args, **kwargs)
            signal.alarm(0)  # Cancelar alarm
            return result
            
        except (OSError, AttributeError):
            # Windows o sistemas sin signal
            return func(*args, **kwargs)
    
    async def _async_call_with_timeout(self, func: Callable, *args, **kwargs) -> Any:
        """Llamada asíncrona con timeout"""
        try:
            return await asyncio.wait_for(func(*args, **kwargs), timeout=self.config.timeout)
        except asyncio.TimeoutError:
            raise TimeoutError(f"Function {func.__name__} timed out")
    
    def _on_success(self):
        """Manejar éxito"""
        self.success_count += 1
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            if self.success_count >= self.config.success_threshold:
                self._transition_to_closed()
    
    def _on_failure(self, exception: Exception):
        """Manejar fallo"""
        self.failure_count += 1
        self.total_failures += 1
        self.last_failure_time = datetime.now(timezone.utc)
        
        if isinstance(exception, TimeoutError):
            self.total_timeouts += 1
        
        if self.failure_count >= self.config.failure_threshold:
            self._transition_to_open()
    
    def _transition_to_open(self):
        """Transición a estado abierto"""
        self.state = CircuitState.OPEN
        self.last_state_change = datetime.now(timezone.utc)
        print(f"Circuit breaker '{self.name}' opened after {self.failure_count} failures")
    
    def _transition_to_half_open(self):
        """Transición a estado semi-abierto"""
        self.state = CircuitState.HALF_OPEN
        self.last_state_change = datetime.now(timezone.utc)
        self.success_count = 0
        print(f"Circuit breaker '{self.name}' half-opened for testing")
    
    def _transition_to_closed(self):
        """Transición a estado cerrado"""
        self.state = CircuitState.CLOSED
        self.last_state_change = datetime.now(timezone.utc)
        self.failure_count = 0
        self.success_count = 0
        print(f"Circuit breaker '{self.name}' closed - service recovered")
    
    def get_status(self) -> Dict[str, Any]:
        """Obtener estado del circuit breaker"""
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "total_requests": self.total_requests,
            "total_failures": self.total_failures,
            "total_timeouts": self.total_timeouts,
            "last_failure_time": self.last_failure_time.isoformat() if self.last_failure_time else None,
            "last_state_change": self.last_state_change.isoformat(),
            "uptime": (datetime.now(timezone.utc) - self.last_state_change).total_seconds()
        }
    
    def reset(self):
        """Resetear circuit breaker"""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.last_state_change = datetime.now(timezone.utc)
        print(f"Circuit breaker '{self.name}' reset")

class FallbackStrategy:
    """Estrategias de fallback"""
    
    @staticmethod
    def return_default(default_value: Any):
        """Retornar valor por defecto"""
        def fallback(*args, **kwargs):
            return default_value
        return fallback
    
    @staticmethod
    def return_cached(cache: Dict[str, Any], key: str):
        """Retornar valor cacheado"""
        def fallback(*args, **kwargs):
            return cache.get(key)
        return fallback
    
    @staticmethod
    def call_alternative(alternative_func: Callable):
        """Llamar función alternativa"""
        def fallback(*args, **kwargs):
            return alternative_func(*args, **kwargs)
        return fallback
    
    @staticmethod
    def exponential_backoff(max_retries: int = 3, base_delay: float = 1.0):
        """Retry con backoff exponencial"""
        def fallback(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    # Simular llamada
                    time.sleep(base_delay * (2 ** attempt))
                    return "success_after_retry"
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
            return None
        return fallback

# Ejemplo de uso
def demo_circuit_breaker():
    print("=" * 50)
    print("CIRCUIT BREAKER DEMONSTRATION")
    print("=" * 50)
    
    # Configurar circuit breaker
    config = CircuitBreakerConfig(
        failure_threshold=3,
        recovery_timeout=5,
        success_threshold=2,
        timeout=2.0
    )
    
    cb = CircuitBreaker("user-service", config)
    
    # Función que puede fallar
    def unreliable_service(success_rate: float = 0.3):
        if random.random() < success_rate:
            return "success"
        else:
            raise Exception("Service temporarily unavailable")
    
    # Aplicar circuit breaker
    protected_service = cb(unreliable_service)
    
    # Simular llamadas
    print("\n1. Testing circuit breaker...")
    for i in range(10):
        try:
            result = protected_service(0.2)  # 20% de éxito
            print(f"  Call {i+1}: {result}")
        except Exception as e:
            print(f"  Call {i+1}: {e}")
        
        time.sleep(0.5)
    
    # Mostrar estado
    print(f"\n2. Circuit Breaker Status:")
    status = cb.get_status()
    for key, value in status.items():
        print(f"  {key}: {value}")
    
    # Esperar recuperación
    print(f"\n3. Waiting for recovery...")
    time.sleep(6)
    
    # Probar recuperación
    print(f"\n4. Testing recovery...")
    for i in range(5):
        try:
            result = protected_service(0.8)  # 80% de éxito
            print(f"  Call {i+1}: {result}")
        except Exception as e:
            print(f"  Call {i+1}: {e}")
        
        time.sleep(0.5)
    
    print("\nCircuit breaker demonstration completed!")

if __name__ == "__main__":
    demo_circuit_breaker()
```

## 2. Load Balancing y Health Checks

### Load Balancer System
```python
# apis/load_balancer.py
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import asyncio
import time
import random
from enum import Enum
import statistics

class LoadBalancingStrategy(Enum):
    ROUND_ROBIN = "round_robin"
    LEAST_CONNECTIONS = "least_connections"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    IP_HASH = "ip_hash"
    LEAST_RESPONSE_TIME = "least_response_time"

@dataclass
class BackendServer:
    """Servidor backend"""
    id: str
    host: str
    port: int
    weight: int = 1
    max_connections: int = 100
    health_check_url: str = "/health"
    is_active: bool = True
    
    # Métricas
    current_connections: int = 0
    total_requests: int = 0
    total_responses: int = 0
    response_times: List[float] = []
    last_health_check: Optional[datetime] = None
    health_status: bool = True

class HealthChecker:
    """Verificador de salud de servidores"""
    
    def __init__(self, check_interval: int = 30):
        self.check_interval = check_interval
        self.last_check = datetime.now(timezone.utc)
    
    async def check_server_health(self, server: BackendServer) -> bool:
        """Verificar salud de un servidor"""
        try:
            # Simular health check
            await asyncio.sleep(random.uniform(0.1, 0.5))
            
            # Simular fallo ocasional
            if random.random() < 0.1:  # 10% de fallo
                server.health_status = False
                return False
            
            # Simular respuesta exitosa
            response_time = random.uniform(0.05, 0.2)
            server.response_times.append(response_time)
            
            # Mantener solo las últimas 100 mediciones
            if len(server.response_times) > 100:
                server.response_times = server.response_times[-100:]
            
            server.health_status = True
            server.last_health_check = datetime.now(timezone.utc)
            
            return True
            
        except Exception as e:
            server.health_status = False
            return False
    
    async def check_all_servers(self, servers: List[BackendServer]):
        """Verificar salud de todos los servidores"""
        tasks = [self.check_server_health(server) for server in servers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for server, result in zip(servers, results):
            if isinstance(result, Exception):
                server.health_status = False
                print(f"Health check failed for {server.id}: {result}")

class LoadBalancer:
    """Load balancer avanzado"""
    
    def __init__(self, strategy: LoadBalancingStrategy = LoadBalancingStrategy.ROUND_ROBIN):
        self.strategy = strategy
        self.servers: List[BackendServer] = []
        self.current_index = 0
        self.health_checker = HealthChecker()
        self.server_stats: Dict[str, Dict[str, Any]] = {}
        
        # Métricas del load balancer
        self.total_requests = 0
        self.total_responses = 0
        self.start_time = datetime.now(timezone.utc)
    
    def add_server(self, server: BackendServer):
        """Agregar servidor backend"""
        self.servers.append(server)
        self.server_stats[server.id] = {
            "added_at": datetime.now(timezone.utc),
            "requests_handled": 0,
            "errors": 0
        }
        print(f"Added backend server: {server.id} ({server.host}:{server.port})")
    
    def remove_server(self, server_id: str):
        """Remover servidor backend"""
        self.servers = [s for s in self.servers if s.id != server_id]
        if server_id in self.server_stats:
            del self.server_stats[server_id]
        print(f"Removed backend server: {server_id}")
    
    def get_next_server(self, client_ip: Optional[str] = None) -> Optional[BackendServer]:
        """Obtener siguiente servidor según estrategia"""
        active_servers = [s for s in self.servers if s.is_active and s.health_status]
        
        if not active_servers:
            return None
        
        if self.strategy == LoadBalancingStrategy.ROUND_ROBIN:
            return self._round_robin(active_servers)
        elif self.strategy == LoadBalancingStrategy.LEAST_CONNECTIONS:
            return self._least_connections(active_servers)
        elif self.strategy == LoadBalancingStrategy.WEIGHTED_ROUND_ROBIN:
            return self._weighted_round_robin(active_servers)
        elif self.strategy == LoadBalancingStrategy.IP_HASH:
            return self._ip_hash(active_servers, client_ip)
        elif self.strategy == LoadBalancingStrategy.LEAST_RESPONSE_TIME:
            return self._least_response_time(active_servers)
        else:
            return active_servers[0]
    
    def _round_robin(self, servers: List[BackendServer]) -> BackendServer:
        """Estrategia round robin"""
        server = servers[self.current_index % len(servers)]
        self.current_index = (self.current_index + 1) % len(servers)
        return server
    
    def _least_connections(self, servers: List[BackendServer]) -> BackendServer:
        """Estrategia de menor número de conexiones"""
        return min(servers, key=lambda s: s.current_connections)
    
    def _weighted_round_robin(self, servers: List[BackendServer]) -> BackendServer:
        """Estrategia round robin ponderado"""
        total_weight = sum(s.weight for s in servers)
        current_weight = self.current_index % total_weight
        
        for server in servers:
            if current_weight < server.weight:
                self.current_index = (self.current_index + 1) % total_weight
                return server
            current_weight -= server.weight
        
        return servers[0]
    
    def _ip_hash(self, servers: List[BackendServer], client_ip: Optional[str]) -> BackendServer:
        """Estrategia hash por IP"""
        if not client_ip:
            return servers[0]
        
        hash_value = hash(client_ip)
        return servers[hash_value % len(servers)]
    
    def _least_response_time(self, servers: List[BackendServer]) -> BackendServer:
        """Estrategia de menor tiempo de respuesta"""
        def avg_response_time(server: BackendServer) -> float:
            if not server.response_times:
                return float('inf')
            return statistics.mean(server.response_times)
        
        return min(servers, key=avg_response_time)
    
    async def route_request(self, client_ip: Optional[str] = None) -> Tuple[Optional[BackendServer], Dict[str, Any]]:
        """Enrutar request a servidor backend"""
        self.total_requests += 1
        
        # Obtener servidor
        server = self.get_next_server(client_ip)
        if not server:
            return None, {"error": "No available servers"}
        
        # Verificar capacidad
        if server.current_connections >= server.max_connections:
            return None, {"error": "Server at capacity"}
        
        # Incrementar conexiones
        server.current_connections += 1
        server.total_requests += 1
        
        # Actualizar estadísticas
        self.server_stats[server.id]["requests_handled"] += 1
        
        # Simular procesamiento
        await asyncio.sleep(random.uniform(0.1, 0.3))
        
        # Decrementar conexiones
        server.current_connections -= 1
        server.total_responses += 1
        self.total_responses += 1
        
        return server, {
            "server_id": server.id,
            "response_time": random.uniform(0.05, 0.2),
            "status": "success"
        }
    
    async def start_health_monitoring(self):
        """Iniciar monitoreo de salud"""
        print("Starting health monitoring...")
        while True:
            await self.health_checker.check_all_servers(self.servers)
            
            # Mostrar estado
            print(f"\nHealth Check Results ({datetime.now(timezone.utc).strftime('%H:%M:%S')}):")
            for server in self.servers:
                status = "✓" if server.health_status else "✗"
                connections = f"{server.current_connections}/{server.max_connections}"
                print(f"  {status} {server.id}: {connections} connections")
            
            await asyncio.sleep(self.health_checker.check_interval)
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del load balancer"""
        uptime = (datetime.now(timezone.utc) - self.start_time).total_seconds()
        
        return {
            "strategy": self.strategy.value,
            "total_servers": len(self.servers),
            "active_servers": len([s for s in self.servers if s.is_active and s.health_status]),
            "total_requests": self.total_requests,
            "total_responses": self.total_responses,
            "uptime_seconds": uptime,
            "requests_per_second": self.total_requests / uptime if uptime > 0 else 0,
            "server_details": [
                {
                    "id": server.id,
                    "host": server.host,
                    "port": server.port,
                    "health_status": server.health_status,
                    "current_connections": server.current_connections,
                    "total_requests": server.total_requests,
                    "avg_response_time": statistics.mean(server.response_times) if server.response_times else 0
                }
                for server in self.servers
            ]
        }

# Ejemplo de uso
async def demo_load_balancer():
    print("=" * 50)
    print("LOAD BALANCER DEMONSTRATION")
    print("=" * 50)
    
    # Crear load balancer
    lb = LoadBalancer(LoadBalancingStrategy.LEAST_CONNECTIONS)
    
    # Agregar servidores backend
    servers = [
        BackendServer("web-1", "192.168.1.10", 8080, weight=2),
        BackendServer("web-2", "192.168.1.11", 8080, weight=1),
        BackendServer("web-3", "192.168.1.12", 8080, weight=3)
    ]
    
    for server in servers:
        lb.add_server(server)
    
    # Iniciar monitoreo de salud en background
    health_task = asyncio.create_task(lb.start_health_monitoring())
    
    # Simular requests
    print("\n1. Simulating requests...")
    tasks = []
    
    for i in range(20):
        client_ip = f"192.168.1.{random.randint(100, 200)}"
        task = asyncio.create_task(lb.route_request(client_ip))
        tasks.append(task)
        
        # Pequeña pausa entre requests
        await asyncio.sleep(0.1)
    
    # Esperar que se completen los requests
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Mostrar resultados
    print(f"\n2. Request Results:")
    successful = 0
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            print(f"  Request {i+1}: Error - {result}")
        else:
            server, response = result
            if server:
                print(f"  Request {i+1}: {server.id} - {response['status']}")
                successful += 1
            else:
                print(f"  Request {i+1}: {response['error']}")
    
    # Mostrar estadísticas
    print(f"\n3. Load Balancer Statistics:")
    stats = lb.get_stats()
    for key, value in stats.items():
        if key != "server_details":
            print(f"  {key}: {value}")
    
    # Cancelar monitoreo de salud
    health_task.cancel()
    
    print("\nLoad balancer demonstration completed!")

if __name__ == "__main__":
    asyncio.run(demo_load_balancer())
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de Alta Disponibilidad Completo
```python
# ejercicio_high_availability_system.py
import asyncio
import time
import random
from typing import List, Dict, Any, Optional
import json

class HighAvailabilitySystem:
    def __init__(self):
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.load_balancer = LoadBalancer(LoadBalancingStrategy.LEAST_CONNECTIONS)
        self.rate_limiters: Dict[str, 'RateLimiter'] = {}
        self.retry_managers: Dict[str, 'RetryManager'] = {}
        
        # Configurar sistema
        self.setup_ha_system()
    
    def setup_ha_system(self):
        """Configurar sistema de alta disponibilidad"""
        print("Setting up high availability system...")
        
        # 1. Configurar circuit breakers para diferentes servicios
        services = ["user-service", "product-service", "order-service", "payment-service"]
        for service in services:
            config = CircuitBreakerConfig(
                failure_threshold=random.randint(3, 7),
                recovery_timeout=random.randint(30, 120),
                success_threshold=random.randint(2, 4),
                timeout=random.uniform(5.0, 15.0)
            )
            self.circuit_breakers[service] = CircuitBreaker(service, config)
        
        # 2. Configurar servidores backend
        backend_servers = [
            BackendServer("web-1", "192.168.1.10", 8080, weight=2, max_connections=50),
            BackendServer("web-2", "192.168.1.11", 8080, weight=1, max_connections=30),
            BackendServer("web-3", "192.168.1.12", 8080, weight=3, max_connections=80),
            BackendServer("web-4", "192.168.1.13", 8080, weight=2, max_connections=60)
        ]
        
        for server in backend_servers:
            self.load_balancer.add_server(server)
        
        # 3. Configurar rate limiters
        for service in services:
            self.rate_limiters[service] = RateLimiter(
                max_requests=random.randint(100, 500),
                time_window=random.randint(60, 300)
            )
        
        # 4. Configurar retry managers
        for service in services:
            self.retry_managers[service] = RetryManager(
                max_retries=random.randint(2, 5),
                base_delay=random.uniform(0.5, 2.0)
            )
        
        print("High availability system setup completed!")
    
    async def simulate_service_calls(self, num_calls: int = 100):
        """Simular llamadas a servicios"""
        print(f"\nSimulating {num_calls} service calls...")
        
        results = []
        start_time = time.time()
        
        for i in range(num_calls):
            # Seleccionar servicio aleatorio
            service = random.choice(list(self.circuit_breakers.keys()))
            
            # Seleccionar estrategia de fallback
            fallback_strategies = [
                FallbackStrategy.return_default("default_value"),
                FallbackStrategy.return_cached({"cache_key": "cached_value"}, "cache_key"),
                FallbackStrategy.exponential_backoff(max_retries=3, base_delay=1.0)
            ]
            
            fallback = random.choice(fallback_strategies)
            
            # Ejecutar llamada con circuit breaker
            try:
                # Verificar rate limiting
                if not self.rate_limiters[service].allow_request():
                    results.append({
                        "call_id": i + 1,
                        "service": service,
                        "status": "rate_limited",
                        "timestamp": time.time()
                    })
                    continue
                
                # Ejecutar con retry si es necesario
                result = await self._execute_with_retry(service, fallback)
                
                results.append({
                    "call_id": i + 1,
                    "service": service,
                    "status": "success",
                    "result": result,
                    "timestamp": time.time()
                })
                
            except Exception as e:
                results.append({
                    "call_id": i + 1,
                    "service": service,
                    "status": "error",
                    "error": str(e),
                    "timestamp": time.time()
                })
            
            # Pequeña pausa entre llamadas
            await asyncio.sleep(0.1)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Service calls completed in {duration:.2f}s")
        print(f"Rate: {num_calls/duration:.2f} calls/second")
        
        return results
    
    async def _execute_with_retry(self, service: str, fallback: Callable) -> Any:
        """Ejecutar servicio con retry"""
        retry_manager = self.retry_managers[service]
        circuit_breaker = self.circuit_breakers[service]
        
        # Función que puede fallar
        def unreliable_service():
            if random.random() < 0.3:  # 30% de éxito
                return f"success_from_{service}"
            else:
                raise Exception(f"{service} temporarily unavailable")
        
        # Aplicar circuit breaker
        protected_service = circuit_breaker(unreliable_service)
        
        # Ejecutar con retry
        for attempt in range(retry_manager.max_retries + 1):
            try:
                return protected_service()
            except Exception as e:
                if attempt == retry_manager.max_retries:
                    # Usar fallback
                    return fallback()
                else:
                    # Esperar antes de retry
                    delay = retry_manager.base_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
        
        return fallback()
    
    async def simulate_load_balancing(self, num_requests: int = 50):
        """Simular load balancing"""
        print(f"\nSimulating load balancing with {num_requests} requests...")
        
        load_balancing_results = []
        start_time = time.time()
        
        for i in range(num_requests):
            client_ip = f"192.168.1.{random.randint(100, 200)}"
            
            try:
                server, response = await self.load_balancer.route_request(client_ip)
                load_balancing_results.append({
                    "request_id": i + 1,
                    "client_ip": client_ip,
                    "server_id": server.id if server else None,
                    "response": response,
                    "timestamp": time.time()
                })
            except Exception as e:
                load_balancing_results.append({
                    "request_id": i + 1,
                    "client_ip": client_ip,
                    "server_id": None,
                    "response": {"error": str(e)},
                    "timestamp": time.time()
                })
            
            await asyncio.sleep(0.05)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Load balancing completed in {duration:.2f}s")
        print(f"Rate: {num_requests/duration:.2f} requests/second")
        
        return load_balancing_results
    
    def analyze_system_health(self, service_results: List[Dict[str, Any]], 
                             lb_results: List[Dict[str, Any]]):
        """Analizar salud del sistema"""
        print("\n" + "="*50)
        print("SYSTEM HEALTH ANALYSIS")
        print("="*50)
        
        # 1. Análisis de servicios
        print("\n1. Service Health Analysis:")
        service_stats = {}
        for result in service_results:
            service = result["service"]
            if service not in service_stats:
                service_stats[service] = {"total": 0, "success": 0, "error": 0, "rate_limited": 0}
            
            service_stats[service]["total"] += 1
            service_stats[service][result["status"]] += 1
        
        for service, stats in service_stats.items():
            success_rate = stats["success"] / stats["total"] * 100
            error_rate = stats["error"] / stats["total"] * 100
            rate_limit_rate = stats["rate_limited"] / stats["total"] * 100
            
            print(f"  {service}:")
            print(f"    Success Rate: {success_rate:.1f}%")
            print(f"    Error Rate: {error_rate:.1f}%")
            print(f"    Rate Limited: {rate_limit_rate:.1f}%")
        
        # 2. Análisis de circuit breakers
        print(f"\n2. Circuit Breaker Status:")
        for service, cb in self.circuit_breakers.items():
            status = cb.get_status()
            print(f"  {service}: {status['state']} (Failures: {status['failure_count']})")
        
        # 3. Análisis de load balancer
        print(f"\n3. Load Balancer Statistics:")
        lb_stats = self.load_balancer.get_stats()
        print(f"  Total Requests: {lb_stats['total_requests']}")
        print(f"  Active Servers: {lb_stats['active_servers']}")
        print(f"  Requests/Second: {lb_stats['requests_per_second']:.2f}")
        
        # 4. Análisis de rate limiting
        print(f"\n4. Rate Limiting Status:")
        for service, limiter in self.rate_limiters.items():
            print(f"  {service}: {limiter.current_requests}/{limiter.max_requests} requests")
        
        # 5. Análisis de retry managers
        print(f"\n5. Retry Manager Configuration:")
        for service, retry_manager in self.retry_managers.items():
            print(f"  {service}: Max {retry_manager.max_retries} retries, Base delay {retry_manager.base_delay:.1f}s")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("HIGH AVAILABILITY SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Simular llamadas a servicios
        service_results = await self.simulate_service_calls(150)
        
        # 2. Simular load balancing
        lb_results = await self.simulate_load_balancing(100)
        
        # 3. Analizar salud del sistema
        self.analyze_system_health(service_results, lb_results)
        
        # 4. Mostrar información del sistema
        print(f"\n6. System Information:")
        print(f"  Circuit Breakers: {len(self.circuit_breakers)}")
        print(f"  Backend Servers: {len(self.load_balancer.servers)}")
        print(f"  Rate Limiters: {len(self.rate_limiters)}")
        print(f"  Retry Managers: {len(self.retry_managers)}")
        print(f"  Load Balancing Strategy: {self.load_balancer.strategy.value}")
        
        print("\nHigh availability system demonstration completed!")

# Clases auxiliares necesarias
class RateLimiter:
    def __init__(self, max_requests: int, time_window: int):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = []
    
    def allow_request(self) -> bool:
        now = time.time()
        # Limpiar requests antiguos
        self.requests = [req for req in self.requests if now - req < self.time_window]
        
        if len(self.requests) < self.max_requests:
            self.requests.append(now)
            return True
        return False
    
    @property
    def current_requests(self) -> int:
        now = time.time()
        self.requests = [req for req in self.requests if now - req < self.time_window]
        return len(self.requests)

class RetryManager:
    def __init__(self, max_retries: int, base_delay: float):
        self.max_retries = max_retries
        self.base_delay = base_delay

async def main():
    system = HighAvailabilitySystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto APIs de Alta Disponibilidad:

### Conceptos Clave:
1. **Circuit Breakers**: Patrón para manejar fallos y recuperación
2. **Load Balancing**: Distribución de carga y health checks
3. **Fallback Strategies**: Estrategias de respaldo
4. **Health Monitoring**: Verificación continua de servicios
5. **Rate Limiting**: Control de velocidad de requests

### Habilidades Desarrolladas:
- Implementar circuit breakers robustos
- Configurar load balancing inteligente
- Gestionar fallbacks y recuperación
- Monitorear salud de servicios
- Implementar rate limiting

### Próximos Pasos:
En la siguiente clase exploraremos Sistemas de Backup y Recuperación.

---

**Navegación:**
- [← Clase 6: Logging y Auditoría Empresarial](clase_6_logging_auditoria_empresarial.md)
- [Clase 8: Sistemas de Backup y Recuperación →](clase_8_backup_recuperacion.md)
