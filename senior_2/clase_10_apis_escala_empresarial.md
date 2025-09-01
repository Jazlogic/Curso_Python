# Clase 10: APIs de Escala Empresarial

## Objetivos de la Clase
- Implementar APIs de alta concurrencia
- Crear sistemas de rate limiting avanzado
- Implementar caching inteligente
- Crear monitoreo de rendimiento
- Implementar escalabilidad horizontal

## 1. APIs de Alta Concurrencia

### High Concurrency API System
```python
# apis/high_concurrency_api.py
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import asyncio
import time
import random
import json
from enum import Enum
import threading
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing

class APITier(Enum):
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"

@dataclass
class APIRequest:
    """Request de API"""
    id: str
    endpoint: str
    method: str
    tier: str
    user_id: str
    timestamp: datetime
    payload_size: int
    priority: int

class HighConcurrencyAPI:
    """API de alta concurrencia"""
    
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or min(32, (multiprocessing.cpu_count() + 4))
        self.thread_pool = ThreadPoolExecutor(max_workers=self.max_workers)
        self.process_pool = ProcessPoolExecutor(max_workers=self.max_workers // 2)
        
        # Métricas
        self.request_count = 0
        self.active_requests = 0
        self.response_times: List[float] = []
        self.error_count = 0
        
        # Configuración por tier
        self.tier_configs = {
            APITier.FREE: {"rate_limit": 100, "concurrent_limit": 5, "timeout": 30},
            APITier.BASIC: {"rate_limit": 1000, "concurrent_limit": 20, "timeout": 60},
            APITier.PREMIUM: {"rate_limit": 10000, "concurrent_limit": 100, "timeout": 120},
            APITier.ENTERPRISE: {"rate_limit": 100000, "concurrent_limit": 500, "timeout": 300}
        }
        
        # Locks y semáforos
        self.request_lock = threading.Lock()
        self.tier_semaphores = {
            tier: asyncio.Semaphore(config["concurrent_limit"])
            for tier, config in self.tier_configs.items()
        }
    
    async def handle_request(self, request: APIRequest) -> Dict[str, Any]:
        """Manejar request de API"""
        start_time = time.time()
        
        try:
            # Verificar límites del tier
            tier_config = self.tier_configs[APITier(request.tier)]
            
            # Usar semáforo para limitar concurrencia
            async with self.tier_semaphores[APITier(request.tier)]:
                # Incrementar contadores
                with self.request_lock:
                    self.request_count += 1
                    self.active_requests += 1
                
                # Procesar request
                result = await self._process_request(request)
                
                # Registrar tiempo de respuesta
                response_time = time.time() - start_time
                self.response_times.append(response_time)
                
                # Mantener solo las últimas 1000 mediciones
                if len(self.response_times) > 1000:
                    self.response_times = self.response_times[-1000:]
                
                return {
                    "success": True,
                    "data": result,
                    "response_time": response_time,
                    "tier": request.tier
                }
                
        except Exception as e:
            self.error_count += 1
            return {
                "success": False,
                "error": str(e),
                "response_time": time.time() - start_time
            }
        
        finally:
            # Decrementar contador de requests activos
            with self.request_lock:
                self.active_requests -= 1
    
    async def _process_request(self, request: APIRequest) -> Any:
        """Procesar request específico"""
        # Simular procesamiento basado en endpoint
        if request.endpoint == "/api/users":
            return await self._process_users_request(request)
        elif request.endpoint == "/api/orders":
            return await self._process_orders_request(request)
        elif request.endpoint == "/api/analytics":
            return await self._process_analytics_request(request)
        else:
            return {"message": "Endpoint not implemented"}
    
    async def _process_users_request(self, request: APIRequest) -> Dict[str, Any]:
        """Procesar request de usuarios"""
        # Simular procesamiento
        await asyncio.sleep(random.uniform(0.01, 0.1))
        
        return {
            "users": [
                {"id": f"user_{i}", "name": f"User {i}", "email": f"user{i}@example.com"}
                for i in range(random.randint(1, 10))
            ],
            "total": random.randint(10, 100)
        }
    
    async def _process_orders_request(self, request: APIRequest) -> Dict[str, Any]:
        """Procesar request de órdenes"""
        # Simular procesamiento más intensivo
        await asyncio.sleep(random.uniform(0.05, 0.2))
        
        return {
            "orders": [
                {"id": f"order_{i}", "amount": random.randint(10, 1000), "status": "completed"}
                for i in range(random.randint(1, 20))
            ],
            "total_amount": random.randint(1000, 10000)
        }
    
    async def _process_analytics_request(self, request: APIRequest) -> Dict[str, Any]:
        """Procesar request de analytics"""
        # Simular procesamiento intensivo
        await asyncio.sleep(random.uniform(0.1, 0.5))
        
        return {
            "metrics": {
                "total_users": random.randint(1000, 10000),
                "active_users": random.randint(100, 1000),
                "revenue": random.randint(10000, 100000)
            },
            "trends": [
                {"date": f"2024-{i:02d}-01", "value": random.randint(100, 1000)}
                for i in range(1, 13)
            ]
        }
    
    async def handle_batch_requests(self, requests: List[APIRequest]) -> List[Dict[str, Any]]:
        """Manejar múltiples requests en lote"""
        tasks = [self.handle_request(request) for request in requests]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Procesar resultados
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "success": False,
                    "error": str(result),
                    "request_id": requests[i].id
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Obtener métricas de rendimiento"""
        if not self.response_times:
            return {"error": "No response time data available"}
        
        return {
            "total_requests": self.request_count,
            "active_requests": self.active_requests,
            "error_rate": self.error_count / self.request_count if self.request_count > 0 else 0,
            "response_time_stats": {
                "min": min(self.response_times),
                "max": max(self.response_times),
                "avg": sum(self.response_times) / len(self.response_times),
                "p95": sorted(self.response_times)[int(len(self.response_times) * 0.95)],
                "p99": sorted(self.response_times)[int(len(self.response_times) * 0.99)]
            },
            "concurrent_limits": {
                tier.value: config["concurrent_limit"]
                for tier, config in self.tier_configs.items()
            }
        }

# Ejemplo de uso
async def demo_high_concurrency_api():
    print("=" * 50)
    print("HIGH CONCURRENCY API DEMONSTRATION")
    print("=" * 50)
    
    # Crear API de alta concurrencia
    api = HighConcurrencyAPI(max_workers=16)
    
    # Generar requests de prueba
    print("\n1. Generating test requests...")
    requests = []
    
    endpoints = ["/api/users", "/api/orders", "/api/analytics"]
    tiers = list(APITier)
    
    for i in range(50):
        request = APIRequest(
            id=f"req_{i+1}",
            endpoint=random.choice(endpoints),
            method="GET",
            tier=random.choice(tiers).value,
            user_id=f"user_{random.randint(1, 100)}",
            timestamp=datetime.now(timezone.utc),
            payload_size=random.randint(100, 1000),
            priority=random.randint(1, 5)
        )
        requests.append(request)
    
    # Procesar requests en lote
    print(f"\n2. Processing {len(requests)} requests...")
    start_time = time.time()
    
    results = await api.handle_batch_requests(requests)
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Analizar resultados
    successful = sum(1 for r in results if r.get("success", False))
    failed = len(results) - successful
    
    print(f"\n3. Results:")
    print(f"  Total Requests: {len(requests)}")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Processing Time: {duration:.2f}s")
    print(f"  Rate: {len(requests)/duration:.2f} requests/second")
    
    # Mostrar métricas de rendimiento
    print(f"\n4. Performance Metrics:")
    metrics = api.get_performance_metrics()
    for key, value in metrics.items():
        if key == "response_time_stats":
            print(f"  {key}:")
            for stat, stat_value in value.items():
                print(f"    {stat}: {stat_value:.4f}s")
        elif key == "concurrent_limits":
            print(f"  {key}:")
            for tier, limit in value.items():
                print(f"    {tier}: {limit}")
        else:
            print(f"  {key}: {value}")
    
    print("\nHigh concurrency API demonstration completed!")

if __name__ == "__main__":
    asyncio.run(demo_high_concurrency_api())
```

## 2. Rate Limiting Avanzado

### Advanced Rate Limiting System
```python
# apis/advanced_rate_limiting.py
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import asyncio
import time
import random
from enum import Enum
import threading
import heapq

class RateLimitStrategy(Enum):
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW = "sliding_window"
    TOKEN_BUCKET = "token_bucket"
    LEAKY_BUCKET = "leaky_bucket"

@dataclass
class RateLimitRule:
    """Regla de rate limiting"""
    tier: str
    requests_per_minute: int
    burst_limit: int
    strategy: RateLimitStrategy
    cost_per_request: float = 1.0

class AdvancedRateLimiter:
    """Rate limiter avanzado con múltiples estrategias"""
    
    def __init__(self):
        self.rules: Dict[str, RateLimitRule] = {}
        self.request_logs: Dict[str, List[Tuple[datetime, float]]] = {}
        self.token_buckets: Dict[str, Dict[str, Any]] = {}
        self.lock = threading.RLock()
        
        # Configurar reglas por defecto
        self._setup_default_rules()
    
    def _setup_default_rules(self):
        """Configurar reglas por defecto"""
        default_rules = [
            RateLimitRule("free", 100, 10, RateLimitStrategy.FIXED_WINDOW, 1.0),
            RateLimitRule("basic", 1000, 100, RateLimitStrategy.SLIDING_WINDOW, 1.0),
            RateLimitRule("premium", 10000, 1000, RateLimitStrategy.TOKEN_BUCKET, 0.5),
            RateLimitRule("enterprise", 100000, 10000, RateLimitStrategy.LEAKY_BUCKET, 0.1)
        ]
        
        for rule in default_rules:
            self.add_rule(rule)
    
    def add_rule(self, rule: RateLimitRule):
        """Agregar regla de rate limiting"""
        with self.lock:
            self.rules[rule.tier] = rule
            
            # Inicializar estructuras de datos
            if rule.tier not in self.request_logs:
                self.request_logs[rule.tier] = []
            
            if rule.strategy == RateLimitStrategy.TOKEN_BUCKET:
                self.token_buckets[rule.tier] = {
                    "tokens": rule.burst_limit,
                    "last_refill": time.time(),
                    "refill_rate": rule.requests_per_minute / 60.0
                }
    
    def is_allowed(self, tier: str, user_id: str, request_cost: float = 1.0) -> Tuple[bool, Dict[str, Any]]:
        """Verificar si el request está permitido"""
        if tier not in self.rules:
            return False, {"error": "Tier not found"}
        
        rule = self.rules[tier]
        
        with self.lock:
            if rule.strategy == RateLimitStrategy.FIXED_WINDOW:
                return self._check_fixed_window(tier, rule, request_cost)
            elif rule.strategy == RateLimitStrategy.SLIDING_WINDOW:
                return self._check_sliding_window(tier, rule, request_cost)
            elif rule.strategy == RateLimitStrategy.TOKEN_BUCKET:
                return self._check_token_bucket(tier, rule, request_cost)
            elif rule.strategy == RateLimitStrategy.LEAKY_BUCKET:
                return self._check_leaky_bucket(tier, rule, request_cost)
            else:
                return False, {"error": "Unknown strategy"}
    
    def _check_fixed_window(self, tier: str, rule: RateLimitRule, request_cost: float) -> Tuple[bool, Dict[str, Any]]:
        """Verificar rate limit con ventana fija"""
        now = datetime.now(timezone.utc)
        current_minute = now.replace(second=0, microsecond=0)
        
        # Limpiar logs antiguos
        self.request_logs[tier] = [
            (timestamp, cost) for timestamp, cost in self.request_logs[tier]
            if timestamp >= current_minute
        ]
        
        # Calcular costo total en la ventana actual
        total_cost = sum(cost for _, cost in self.request_logs[tier])
        
        if total_cost + request_cost <= rule.requests_per_minute:
            # Permitir request
            self.request_logs[tier].append((now, request_cost))
            return True, {
                "remaining": rule.requests_per_minute - (total_cost + request_cost),
                "reset_time": (current_minute + timedelta(minutes=1)).isoformat()
            }
        else:
            return False, {
                "error": "Rate limit exceeded",
                "reset_time": (current_minute + timedelta(minutes=1)).isoformat()
            }
    
    def _check_sliding_window(self, tier: str, rule: RateLimitRule, request_cost: float) -> Tuple[bool, Dict[str, Any]]:
        """Verificar rate limit con ventana deslizante"""
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(minutes=1)
        
        # Limpiar logs fuera de la ventana
        self.request_logs[tier] = [
            (timestamp, cost) for timestamp, cost in self.request_logs[tier]
            if timestamp >= window_start
        ]
        
        # Calcular costo total en la ventana deslizante
        total_cost = sum(cost for _, cost in self.request_logs[tier])
        
        if total_cost + request_cost <= rule.requests_per_minute:
            # Permitir request
            self.request_logs[tier].append((now, request_cost))
            return True, {
                "remaining": rule.requests_per_minute - (total_cost + request_cost),
                "window_start": window_start.isoformat()
            }
        else:
            return False, {
                "error": "Rate limit exceeded",
                "window_start": window_start.isoformat()
            }
    
    def _check_token_bucket(self, tier: str, rule: RateLimitRule, request_cost: float) -> Tuple[bool, Dict[str, Any]]:
        """Verificar rate limit con token bucket"""
        bucket = self.token_buckets[tier]
        now = time.time()
        
        # Refill tokens
        time_passed = now - bucket["last_refill"]
        tokens_to_add = time_passed * bucket["refill_rate"]
        bucket["tokens"] = min(rule.burst_limit, bucket["tokens"] + tokens_to_add)
        bucket["last_refill"] = now
        
        if bucket["tokens"] >= request_cost:
            # Consumir tokens
            bucket["tokens"] -= request_cost
            return True, {
                "remaining_tokens": bucket["tokens"],
                "refill_rate": bucket["refill_rate"]
            }
        else:
            return False, {
                "error": "Insufficient tokens",
                "available_tokens": bucket["tokens"],
                "required_tokens": request_cost
            }
    
    def _check_leaky_bucket(self, tier: str, rule: RateLimitRule, request_cost: float) -> Tuple[bool, Dict[str, Any]]:
        """Verificar rate limit con leaky bucket"""
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(minutes=1)
        
        # Limpiar logs antiguos
        self.request_logs[tier] = [
            (timestamp, cost) for timestamp, cost in self.request_logs[tier]
            if timestamp >= window_start
        ]
        
        # Calcular tasa de salida (leaky bucket)
        total_cost = sum(cost for _, cost in self.request_logs[tier])
        leak_rate = rule.requests_per_minute / 60.0  # tokens por segundo
        
        # Simular fuga de tokens
        time_passed = (now - window_start).total_seconds()
        leaked_tokens = time_passed * leak_rate
        available_capacity = rule.burst_limit - max(0, total_cost - leaked_tokens)
        
        if request_cost <= available_capacity:
            # Permitir request
            self.request_logs[tier].append((now, request_cost))
            return True, {
                "available_capacity": available_capacity - request_cost,
                "leak_rate": leak_rate
            }
        else:
            return False, {
                "error": "Bucket full",
                "available_capacity": available_capacity,
                "request_cost": request_cost
            }
    
    def record_request(self, tier: str, user_id: str, request_cost: float = 1.0):
        """Registrar request (para tracking)"""
        with self.lock:
            if tier not in self.request_logs:
                self.request_logs[tier] = []
            
            self.request_logs[tier].append((datetime.now(timezone.utc), request_cost))
    
    def get_rate_limit_status(self, tier: str) -> Dict[str, Any]:
        """Obtener estado del rate limiting para un tier"""
        if tier not in self.rules:
            return {"error": "Tier not found"}
        
        rule = self.rules[tier]
        now = datetime.now(timezone.utc)
        
        with self.lock:
            if rule.strategy == RateLimitStrategy.TOKEN_BUCKET:
                bucket = self.token_buckets[tier]
                return {
                    "tier": tier,
                    "strategy": rule.strategy.value,
                    "tokens_available": bucket["tokens"],
                    "max_tokens": rule.burst_limit,
                    "refill_rate": bucket["refill_rate"]
                }
            else:
                # Para otras estrategias, mostrar logs recientes
                recent_requests = [
                    (timestamp, cost) for timestamp, cost in self.request_logs.get(tier, [])
                    if timestamp >= now - timedelta(minutes=1)
                ]
                
                total_cost = sum(cost for _, cost in recent_requests)
                
                return {
                    "tier": tier,
                    "strategy": rule.strategy.value,
                    "requests_in_window": len(recent_requests),
                    "cost_in_window": total_cost,
                    "limit": rule.requests_per_minute,
                    "remaining": max(0, rule.requests_per_minute - total_cost)
                }

# Ejemplo de uso
def demo_advanced_rate_limiting():
    print("=" * 50)
    print("ADVANCED RATE LIMITING DEMONSTRATION")
    print("=" * 50)
    
    # Crear rate limiter avanzado
    rate_limiter = AdvancedRateLimiter()
    
    # Simular requests
    print("\n1. Testing rate limiting...")
    
    tiers = ["free", "basic", "premium", "enterprise"]
    results = {tier: {"allowed": 0, "denied": 0} for tier in tiers}
    
    for i in range(200):
        tier = random.choice(tiers)
        request_cost = random.uniform(0.5, 2.0)
        
        # Verificar rate limit
        allowed, info = rate_limiter.is_allowed(tier, f"user_{i}", request_cost)
        
        if allowed:
            results[tier]["allowed"] += 1
            rate_limiter.record_request(tier, f"user_{i}", request_cost)
        else:
            results[tier]["denied"] += 1
        
        # Pequeña pausa entre requests
        time.sleep(0.01)
    
    # Mostrar resultados
    print(f"\n2. Rate Limiting Results:")
    for tier in tiers:
        allowed = results[tier]["allowed"]
        denied = results[tier]["denied"]
        total = allowed + denied
        success_rate = allowed / total * 100 if total > 0 else 0
        
        print(f"  {tier}: {allowed}/{total} allowed ({success_rate:.1f}% success)")
    
    # Mostrar estado de rate limiting
    print(f"\n3. Rate Limit Status:")
    for tier in tiers:
        status = rate_limiter.get_rate_limit_status(tier)
        if "error" not in status:
            print(f"  {tier}:")
            for key, value in status.items():
                if key != "tier":
                    print(f"    {key}: {value}")
    
    print("\nAdvanced rate limiting demonstration completed!")

if __name__ == "__main__":
    demo_advanced_rate_limiting()
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de APIs de Escala Empresarial Completo
```python
# ejercicio_enterprise_scale_api_system.py
import asyncio
import time
import random
from typing import List, Dict, Any, Optional
import json

class EnterpriseScaleAPISystem:
    def __init__(self):
        self.high_concurrency_api = HighConcurrencyAPI(max_workers=32)
        self.rate_limiter = AdvancedRateLimiter()
        self.cache_system = {}  # Simulación de caché
        self.monitoring_data = {
            "requests_per_second": [],
            "response_times": [],
            "error_rates": [],
            "cache_hit_rates": []
        }
        
        # Configurar sistema
        self.setup_enterprise_system()
    
    def setup_enterprise_system(self):
        """Configurar sistema empresarial"""
        print("Setting up enterprise scale API system...")
        
        # Configurar caché
        self.cache_system = {
            "users": {},
            "orders": {},
            "analytics": {},
            "config": {}
        }
        
        print("Enterprise system setup completed!")
    
    async def simulate_enterprise_traffic(self, num_requests: int = 1000):
        """Simular tráfico empresarial"""
        print(f"\nSimulating enterprise traffic with {num_requests} requests...")
        
        start_time = time.time()
        results = []
        
        # Generar requests de diferentes tipos
        request_types = [
            {"endpoint": "/api/users", "cost": 1.0, "cache_key": "users"},
            {"endpoint": "/api/orders", "cost": 2.0, "cache_key": "orders"},
            {"endpoint": "/api/analytics", "cost": 5.0, "cache_key": "analytics"}
        ]
        
        # Crear requests
        requests = []
        for i in range(num_requests):
            request_type = random.choice(request_types)
            tier = random.choice(["free", "basic", "premium", "enterprise"])
            
            request = APIRequest(
                id=f"enterprise_req_{i+1}",
                endpoint=request_type["endpoint"],
                method="GET",
                tier=tier,
                user_id=f"enterprise_user_{random.randint(1, 1000)}",
                timestamp=datetime.now(timezone.utc),
                payload_size=random.randint(100, 5000),
                priority=random.randint(1, 10)
            )
            requests.append((request, request_type))
        
        # Procesar requests en lotes
        batch_size = 100
        for i in range(0, len(requests), batch_size):
            batch = requests[i:i+batch_size]
            
            # Verificar rate limiting para cada request
            allowed_requests = []
            for request, request_type in batch:
                allowed, info = self.rate_limiter.is_allowed(
                    request.tier, request.user_id, request_type["cost"]
                )
                
                if allowed:
                    allowed_requests.append((request, request_type))
                    self.rate_limiter.record_request(request.tier, request.user_id, request_type["cost"])
                else:
                    results.append({
                        "request_id": request.id,
                        "status": "rate_limited",
                        "tier": request.tier,
                        "endpoint": request.endpoint
                    })
            
            # Procesar requests permitidos
            if allowed_requests:
                # Verificar caché primero
                cached_results = []
                api_requests = []
                
                for request, request_type in allowed_requests:
                    cache_key = f"{request_type['cache_key']}_{request.user_id}"
                    
                    if cache_key in self.cache_system[request_type["cache_key"]]:
                        # Hit de caché
                        cached_results.append({
                            "request_id": request.id,
                            "status": "cached",
                            "data": self.cache_system[request_type["cache_key"]][cache_key],
                            "response_time": 0.001  # Muy rápido
                        })
                    else:
                        # Miss de caché, procesar con API
                        api_requests.append(request)
                
                # Procesar requests que no están en caché
                if api_requests:
                    api_results = await self.high_concurrency_api.handle_batch_requests(api_requests)
                    
                    # Agregar resultados de API
                    for i, result in enumerate(api_results):
                        if result.get("success", False):
                            # Guardar en caché
                            request = api_requests[i]
                            request_type = next(rt for _, rt in allowed_requests if rt["endpoint"] == request.endpoint)
                            cache_key = f"{request_type['cache_key']}_{request.user_id}"
                            
                            self.cache_system[request_type["cache_key"]][cache_key] = result["data"]
                            
                            results.append({
                                "request_id": request.id,
                                "status": "api_processed",
                                "data": result["data"],
                                "response_time": result.get("response_time", 0),
                                "tier": request.tier
                            })
                        else:
                            results.append({
                                "request_id": request.id,
                                "status": "api_error",
                                "error": result.get("error", "Unknown error"),
                                "tier": request.tier
                            })
                
                # Agregar resultados de caché
                results.extend(cached_results)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Enterprise traffic simulation completed in {duration:.2f}s")
        print(f"Rate: {num_requests/duration:.2f} requests/second")
        
        return results
    
    def analyze_enterprise_performance(self, results: List[Dict[str, Any]]):
        """Analizar rendimiento empresarial"""
        print("\n" + "="*50)
        print("ENTERPRISE PERFORMANCE ANALYSIS")
        print("="*50)
        
        if not results:
            print("No results to analyze")
            return
        
        # 1. Análisis por status
        print("\n1. Request Status Analysis:")
        status_counts = {}
        for result in results:
            status = result["status"]
            status_counts[status] = status_counts.get(status, 0) + 1
        
        for status, count in status_counts.items():
            percentage = count / len(results) * 100
            print(f"  {status}: {count} ({percentage:.1f}%)")
        
        # 2. Análisis por tier
        print(f"\n2. Performance by Tier:")
        tier_stats = {}
        for result in results:
            tier = result.get("tier", "unknown")
            if tier not in tier_stats:
                tier_stats[tier] = {"total": 0, "success": 0, "response_times": []}
            
            tier_stats[tier]["total"] += 1
            
            if result["status"] in ["cached", "api_processed"]:
                tier_stats[tier]["success"] += 1
            
            if "response_time" in result:
                tier_stats[tier]["response_times"].append(result["response_time"])
        
        for tier, stats in tier_stats.items():
            success_rate = stats["success"] / stats["total"] * 100
            avg_response_time = sum(stats["response_times"]) / len(stats["response_times"]) if stats["response_times"] else 0
            
            print(f"  {tier}:")
            print(f"    Success Rate: {success_rate:.1f}%")
            print(f"    Avg Response Time: {avg_response_time:.4f}s")
            print(f"    Total Requests: {stats['total']}")
        
        # 3. Análisis de caché
        print(f"\n3. Cache Performance:")
        total_cacheable = sum(1 for r in results if r["status"] in ["cached", "api_processed"])
        cache_hits = sum(1 for r in results if r["status"] == "cached")
        cache_hit_rate = cache_hits / total_cacheable * 100 if total_cacheable > 0 else 0
        
        print(f"  Cache Hit Rate: {cache_hit_rate:.1f}%")
        print(f"  Cache Hits: {cache_hits}")
        print(f"  Cache Misses: {total_cacheable - cache_hits}")
        
        # 4. Métricas de API
        print(f"\n4. API Performance Metrics:")
        api_metrics = self.high_concurrency_api.get_performance_metrics()
        for key, value in api_metrics.items():
            if key == "response_time_stats":
                print(f"  {key}:")
                for stat, stat_value in value.items():
                    print(f"    {stat}: {stat_value:.4f}s")
            elif key == "concurrent_limits":
                print(f"  {key}:")
                for tier, limit in value.items():
                    print(f"    {tier}: {limit}")
            else:
                print(f"  {key}: {value}")
        
        # 5. Estado de rate limiting
        print(f"\n5. Rate Limiting Status:")
        for tier in ["free", "basic", "premium", "enterprise"]:
            status = self.rate_limiter.get_rate_limit_status(tier)
            if "error" not in status:
                print(f"  {tier}: {status.get('remaining', 'N/A')} remaining")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("ENTERPRISE SCALE API SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Simular tráfico empresarial
        results = await self.simulate_enterprise_traffic(2000)
        
        # 2. Analizar rendimiento
        self.analyze_enterprise_performance(results)
        
        # 3. Mostrar información del sistema
        print(f"\n6. System Information:")
        print(f"  API Workers: {self.high_concurrency_api.max_workers}")
        print(f"  Cache Entries: {sum(len(cache) for cache in self.cache_system.values())}")
        print(f"  Rate Limit Rules: {len(self.rate_limiter.rules)}")
        print(f"  Total Results: {len(results)}")
        
        print("\nEnterprise scale API system demonstration completed!")

async def main():
    system = EnterpriseScaleAPISystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto APIs de Escala Empresarial:

### Conceptos Clave:
1. **Alta Concurrencia**: Thread pools, process pools, async/await
2. **Rate Limiting Avanzado**: Múltiples estrategias, ventanas deslizantes
3. **Caching Inteligente**: Cache hits, misses, estrategias de evicción
4. **Monitoreo de Rendimiento**: Métricas, latencia, throughput
5. **Escalabilidad Horizontal**: Load balancing, distribución de carga

### Habilidades Desarrolladas:
- Implementar APIs de alta concurrencia
- Crear sistemas de rate limiting avanzado
- Gestionar caching inteligente
- Monitorear rendimiento de APIs
- Implementar escalabilidad horizontal

### Próximos Pasos:
Has completado el Módulo 8: Senior 2 - Python para Sistemas de Escala Empresarial.

---

**Navegación:**
- [← Clase 9: Gestión de Configuraciones y Secretos](clase_9_configuraciones_secretos.md)
- [Módulo 9: Senior 3 →](../senior_3/README.md)
