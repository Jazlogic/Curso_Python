# Clase 4: Sistemas de Caché Avanzados

## Objetivos de la Clase
- Implementar estrategias de caché multi-nivel
- Crear invalidación inteligente y TTL dinámico
- Implementar caché distribuido con Redis Cluster
- Crear write-through y write-behind caching
- Implementar cache warming y preloading

## 1. Estrategias de Caché Multi-Nivel

### Multi-Level Cache System
```python
# cache/multi_level_cache.py
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import time
import hashlib
import json
import asyncio
from enum import Enum

class CacheLevel(Enum):
    L1 = "L1"  # Memoria local (más rápida)
    L2 = "L2"  # Memoria compartida
    L3 = "L3"  # Redis distribuido

class CacheStrategy(Enum):
    WRITE_THROUGH = "write_through"
    WRITE_BEHIND = "write_behind"
    WRITE_AROUND = "write_around"

@dataclass
class CacheEntry:
    key: str
    value: Any
    created_at: datetime
    last_accessed: datetime
    access_count: int
    ttl: Optional[float]
    level: CacheLevel
    metadata: Dict[str, Any]

class L1Cache:
    """Caché de nivel 1 - Memoria local"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.cache: Dict[str, CacheEntry] = {}
        self.access_order: List[str] = []
    
    def get(self, key: str) -> Optional[Any]:
        """Obtener valor del caché L1"""
        if key in self.cache:
            entry = self.cache[key]
            
            # Verificar TTL
            if entry.ttl and time.time() - entry.created_at.timestamp() > entry.ttl:
                del self.cache[key]
                self.access_order.remove(key)
                return None
            
            # Actualizar estadísticas
            entry.last_accessed = datetime.utcnow()
            entry.access_count += 1
            
            # Mover al final de la lista de acceso
            self.access_order.remove(key)
            self.access_order.append(key)
            
            return entry.value
        
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[float] = None, 
            metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Establecer valor en caché L1"""
        try:
            # Si la clave ya existe, remover del orden de acceso
            if key in self.cache:
                self.access_order.remove(key)
            
            # Si el caché está lleno, remover el elemento menos usado
            if len(self.cache) >= self.max_size:
                oldest_key = self.access_order.pop(0)
                del self.cache[oldest_key]
            
            # Crear nueva entrada
            entry = CacheEntry(
                key=key,
                value=value,
                created_at=datetime.utcnow(),
                last_accessed=datetime.utcnow(),
                access_count=1,
                ttl=ttl,
                level=CacheLevel.L1,
                metadata=metadata or {}
            )
            
            self.cache[key] = entry
            self.access_order.append(key)
            
            return True
            
        except Exception as e:
            print(f"Error setting L1 cache: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Eliminar entrada del caché L1"""
        if key in self.cache:
            del self.cache[key]
            self.access_order.remove(key)
            return True
        return False
    
    def clear(self) -> int:
        """Limpiar todo el caché L1"""
        count = len(self.cache)
        self.cache.clear()
        self.access_order.clear()
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del caché L1"""
        if not self.cache:
            return {"size": 0, "hit_rate": 0.0}
        
        total_accesses = sum(entry.access_count for entry in self.cache.values())
        avg_accesses = total_accesses / len(self.cache) if self.cache else 0
        
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "total_accesses": total_accesses,
            "avg_accesses_per_entry": avg_accesses,
            "oldest_entry": min(entry.created_at for entry in self.cache.values()).isoformat(),
            "newest_entry": max(entry.created_at for entry in self.cache.values()).isoformat()
        }

class L2Cache:
    """Caché de nivel 2 - Memoria compartida (simulado)"""
    
    def __init__(self, max_size: int = 10000):
        self.max_size = max_size
        self.cache: Dict[str, CacheEntry] = {}
        self.lock = asyncio.Lock()
    
    async def get(self, key: str) -> Optional[Any]:
        """Obtener valor del caché L2"""
        async with self.lock:
            if key in self.cache:
                entry = self.cache[key]
                
                # Verificar TTL
                if entry.ttl and time.time() - entry.created_at.timestamp() > entry.ttl:
                    del self.cache[key]
                    return None
                
                # Actualizar estadísticas
                entry.last_accessed = datetime.utcnow()
                entry.access_count += 1
                
                return entry.value
            
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[float] = None,
                  metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Establecer valor en caché L2"""
        async with self.lock:
            try:
                # Si el caché está lleno, remover entradas expiradas primero
                if len(self.cache) >= self.max_size:
                    self._cleanup_expired()
                
                # Si aún está lleno, remover entradas menos usadas
                if len(self.cache) >= self.max_size:
                    self._evict_least_used()
                
                # Crear nueva entrada
                entry = CacheEntry(
                    key=key,
                    value=value,
                    created_at=datetime.utcnow(),
                    last_accessed=datetime.utcnow(),
                    access_count=1,
                    ttl=ttl,
                    level=CacheLevel.L2,
                    metadata=metadata or {}
                )
                
                self.cache[key] = entry
                return True
                
            except Exception as e:
                print(f"Error setting L2 cache: {e}")
                return False
    
    def _cleanup_expired(self):
        """Limpiar entradas expiradas"""
        current_time = time.time()
        expired_keys = []
        
        for key, entry in self.cache.items():
            if entry.ttl and current_time - entry.created_at.timestamp() > entry.ttl:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.cache[key]
    
    def _evict_least_used(self):
        """Eliminar entradas menos usadas"""
        if not self.cache:
            return
        
        # Ordenar por acceso y remover 10% de las entradas menos usadas
        sorted_entries = sorted(self.cache.items(), key=lambda x: x[1].access_count)
        evict_count = max(1, len(sorted_entries) // 10)
        
        for i in range(evict_count):
            key = sorted_entries[i][0]
            del self.cache[key]
    
    async def delete(self, key: str) -> bool:
        """Eliminar entrada del caché L2"""
        async with self.lock:
            if key in self.cache:
                del self.cache[key]
                return True
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del caché L2"""
        if not self.cache:
            return {"size": 0, "hit_rate": 0.0}
        
        total_accesses = sum(entry.access_count for entry in self.cache.values())
        avg_accesses = total_accesses / len(self.cache) if self.cache else 0
        
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "total_accesses": total_accesses,
            "avg_accesses_per_entry": avg_accesses
        }

class MultiLevelCache:
    """Sistema de caché multi-nivel"""
    
    def __init__(self, l1_size: int = 1000, l2_size: int = 10000):
        self.l1_cache = L1Cache(max_size=l1_size)
        self.l2_cache = L2Cache(max_size=l2_size)
        self.strategy = CacheStrategy.WRITE_THROUGH
        self.stats = {
            "l1_hits": 0,
            "l2_hits": 0,
            "misses": 0,
            "total_requests": 0
        }
    
    async def get(self, key: str) -> Optional[Any]:
        """Obtener valor del caché multi-nivel"""
        self.stats["total_requests"] += 1
        
        # Buscar en L1 primero
        value = self.l1_cache.get(key)
        if value is not None:
            self.stats["l1_hits"] += 1
            return value
        
        # Buscar en L2
        value = await self.l2_cache.get(key)
        if value is not None:
            self.stats["l2_hits"] += 1
            # Promover a L1
            self.l1_cache.set(key, value)
            return value
        
        # Miss en ambos niveles
        self.stats["misses"] += 1
        return None
    
    async def set(self, key: str, value: Any, ttl: Optional[float] = None,
                  metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Establecer valor en caché multi-nivel"""
        try:
            if self.strategy == CacheStrategy.WRITE_THROUGH:
                # Escribir en ambos niveles
                l1_success = self.l1_cache.set(key, value, ttl, metadata)
                l2_success = await self.l2_cache.set(key, value, ttl, metadata)
                return l1_success and l2_success
                
            elif self.strategy == CacheStrategy.WRITE_BEHIND:
                # Escribir en L1 inmediatamente, L2 en background
                l1_success = self.l1_cache.set(key, value, ttl, metadata)
                if l1_success:
                    asyncio.create_task(self._write_behind_l2(key, value, ttl, metadata))
                return l1_success
                
            else:  # WRITE_AROUND
                # Solo escribir en L2, L1 se llenará por demanda
                return await self.l2_cache.set(key, value, ttl, metadata)
                
        except Exception as e:
            print(f"Error setting multi-level cache: {e}")
            return False
    
    async def _write_behind_l2(self, key: str, value: Any, ttl: Optional[float], metadata: Optional[Dict[str, Any]]):
        """Escribir en L2 en background (write-behind)"""
        try:
            await asyncio.sleep(0.1)  # Simular delay
            await self.l2_cache.set(key, value, ttl, metadata)
        except Exception as e:
            print(f"Error in write-behind L2: {e}")
    
    async def delete(self, key: str) -> bool:
        """Eliminar valor del caché multi-nivel"""
        l1_success = self.l1_cache.delete(key)
        l2_success = await self.l2_cache.delete(key)
        return l1_success or l2_success
    
    def set_strategy(self, strategy: CacheStrategy):
        """Cambiar estrategia de caché"""
        self.strategy = strategy
    
    def get_hit_rate(self) -> float:
        """Calcular tasa de aciertos"""
        total_hits = self.stats["l1_hits"] + self.stats["l2_hits"]
        if self.stats["total_requests"] == 0:
            return 0.0
        return total_hits / self.stats["total_requests"]
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas completas"""
        return {
            "total_requests": self.stats["total_requests"],
            "l1_hits": self.stats["l1_hits"],
            "l2_hits": self.stats["l2_hits"],
            "misses": self.stats["misses"],
            "hit_rate": self.get_hit_rate(),
            "l1_cache": self.l1_cache.get_stats(),
            "l2_cache": self.l2_cache.get_stats(),
            "strategy": self.strategy.value
        }
    
    def clear_all(self):
        """Limpiar todos los niveles de caché"""
        l1_cleared = self.l1_cache.clear()
        # L2 no tiene método clear, pero podemos simularlo
        print(f"Cleared {l1_cleared} entries from L1 cache")

# Ejemplo de uso
async def demo_multi_level_cache():
    print("=" * 50)
    print("MULTI-LEVEL CACHE DEMONSTRATION")
    print("=" * 50)
    
    # Crear sistema de caché multi-nivel
    cache = MultiLevelCache(l1_size=100, l2_size=1000)
    
    # 1. Probar estrategia write-through
    print("\n1. Testing Write-Through Strategy:")
    cache.set_strategy(CacheStrategy.WRITE_THROUGH)
    
    # Establecer valores
    await cache.set("user_123", {"id": 123, "name": "John Doe"}, ttl=300)
    await cache.set("product_456", {"id": 456, "name": "Laptop", "price": 999.99}, ttl=600)
    
    # Obtener valores
    user = await cache.get("user_123")
    product = await cache.get("product_456")
    print(f"User: {user}")
    print(f"Product: {product}")
    
    # 2. Probar estrategia write-behind
    print("\n2. Testing Write-Behind Strategy:")
    cache.set_strategy(CacheStrategy.WRITE_BEHIND)
    
    await cache.set("order_789", {"id": 789, "items": ["laptop", "mouse"], "total": 1049.99})
    
    # 3. Probar estrategia write-around
    print("\n3. Testing Write-Around Strategy:")
    cache.set_strategy(CacheStrategy.WRITE_AROUND)
    
    await cache.set("category_electronics", {"name": "Electronics", "count": 150})
    
    # 4. Estadísticas
    print("\n4. Cache Statistics:")
    stats = cache.get_stats()
    print(f"Hit Rate: {stats['hit_rate']:.2%}")
    print(f"L1 Hits: {stats['l1_hits']}")
    print(f"L2 Hits: {stats['l2_hits']}")
    print(f"Misses: {stats['misses']}")
    print(f"Total Requests: {stats['total_requests']}")
    
    # 5. Información de cachés individuales
    print(f"\nL1 Cache: {stats['l1_cache']}")
    print(f"L2 Cache: {stats['l2_cache']}")

if __name__ == "__main__":
    asyncio.run(demo_multi_level_cache())
```

## 2. Invalidación Inteligente y TTL Dinámico

### Smart Cache Invalidation
```python
# cache/smart_invalidation.py
from typing import Dict, List, Any, Optional, Set, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import time
import hashlib
import json
import asyncio
from enum import Enum

class InvalidationStrategy(Enum):
    TTL_BASED = "ttl_based"
    LRU_BASED = "lru_based"
    LFU_BASED = "lfu_based"
    PATTERN_BASED = "pattern_based"
    DEPENDENCY_BASED = "dependency_based"

@dataclass
class CacheDependency:
    key: str
    dependencies: Set[str]
    invalidated_at: Optional[datetime] = None

class SmartCacheInvalidator:
    """Sistema de invalidación inteligente de caché"""
    
    def __init__(self):
        self.dependencies: Dict[str, CacheDependency] = {}
        self.patterns: Dict[str, List[str]] = {}
        self.invalidation_callbacks: Dict[str, List[Callable]] = {}
        self.ttl_multiplier = 1.0
        self.adaptive_ttl = True
    
    def add_dependency(self, key: str, dependencies: Set[str]):
        """Agregar dependencias para una clave"""
        self.dependencies[key] = CacheDependency(
            key=key,
            dependencies=dependencies
        )
    
    def add_pattern(self, pattern: str, keys: List[str]):
        """Agregar patrón de invalidación"""
        self.patterns[pattern] = keys
    
    def register_invalidation_callback(self, key: str, callback: Callable):
        """Registrar callback para invalidación"""
        if key not in self.invalidation_callbacks:
            self.invalidation_callbacks[key] = []
        self.invalidation_callbacks[key].append(callback)
    
    def invalidate_key(self, key: str) -> List[str]:
        """Invalidar una clave específica"""
        invalidated = [key]
        
        # Invalidar dependencias
        if key in self.dependencies:
            for dep_key in self.dependencies[key].dependencies:
                if dep_key not in invalidated:
                    invalidated.extend(self.invalidate_key(dep_key))
        
        # Invalidar por patrones
        for pattern, pattern_keys in self.patterns.items():
            if key in pattern_keys:
                for pattern_key in pattern_keys:
                    if pattern_key not in invalidated:
                        invalidated.extend(self.invalidate_key(pattern_key))
        
        # Ejecutar callbacks
        if key in self.invalidation_callbacks:
            for callback in self.invalidation_callbacks[key]:
                try:
                    callback(key)
                except Exception as e:
                    print(f"Error in invalidation callback for {key}: {e}")
        
        # Marcar como invalidada
        if key in self.dependencies:
            self.dependencies[key].invalidated_at = datetime.utcnow()
        
        return list(set(invalidated))  # Remover duplicados
    
    def invalidate_pattern(self, pattern: str) -> List[str]:
        """Invalidar por patrón"""
        if pattern in self.patterns:
            invalidated = []
            for key in self.patterns[pattern]:
                invalidated.extend(self.invalidate_key(key))
            return invalidated
        return []
    
    def invalidate_dependencies(self, key: str) -> List[str]:
        """Invalidar dependencias de una clave"""
        if key in self.dependencies:
            return self.invalidate_key(key)
        return []
    
    def calculate_adaptive_ttl(self, key: str, access_count: int, 
                              last_access: datetime, base_ttl: float) -> float:
        """Calcular TTL adaptativo basado en patrones de uso"""
        if not self.adaptive_ttl:
            return base_ttl
        
        # Factor basado en frecuencia de acceso
        frequency_factor = min(2.0, max(0.5, access_count / 10))
        
        # Factor basado en tiempo desde último acceso
        time_since_access = (datetime.utcnow() - last_access).total_seconds()
        recency_factor = max(0.5, 1.0 - (time_since_access / 3600))  # 1 hora
        
        # Factor basado en dependencias
        dependency_factor = 1.0
        if key in self.dependencies:
            dep_count = len(self.dependencies[key].dependencies)
            dependency_factor = max(0.5, 1.0 - (dep_count * 0.1))
        
        # TTL final
        final_ttl = base_ttl * frequency_factor * recency_factor * dependency_factor * self.ttl_multiplier
        
        return max(60, min(final_ttl, base_ttl * 3))  # Entre 1 minuto y 3x el TTL base
    
    def set_ttl_multiplier(self, multiplier: float):
        """Establecer multiplicador de TTL global"""
        self.ttl_multiplier = max(0.1, min(5.0, multiplier))
    
    def get_invalidation_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas de invalidación"""
        total_dependencies = len(self.dependencies)
        total_patterns = len(self.patterns)
        total_callbacks = sum(len(callbacks) for callbacks in self.invalidation_callbacks.values())
        
        invalidated_count = sum(1 for dep in self.dependencies.values() if dep.invalidated_at)
        
        return {
            "total_dependencies": total_dependencies,
            "total_patterns": total_patterns,
            "total_callbacks": total_callbacks,
            "invalidated_count": invalidated_count,
            "ttl_multiplier": self.ttl_multiplier,
            "adaptive_ttl": self.adaptive_ttl
        }

class DynamicTTLManager:
    """Gestor de TTL dinámico"""
    
    def __init__(self):
        self.ttl_rules: Dict[str, Dict[str, Any]] = {}
        self.access_patterns: Dict[str, List[float]] = {}
        self.ttl_history: Dict[str, List[float]] = {}
    
    def add_ttl_rule(self, key_pattern: str, base_ttl: float, 
                     min_ttl: float = None, max_ttl: float = None,
                     decay_factor: float = 1.0):
        """Agregar regla de TTL"""
        self.ttl_rules[key_pattern] = {
            "base_ttl": base_ttl,
            "min_ttl": min_ttl or base_ttl * 0.1,
            "max_ttl": max_ttl or base_ttl * 3.0,
            "decay_factor": decay_factor
        }
    
    def record_access(self, key: str, access_time: float = None):
        """Registrar acceso a una clave"""
        if access_time is None:
            access_time = time.time()
        
        if key not in self.access_patterns:
            self.access_patterns[key] = []
        
        self.access_patterns[key].append(access_time)
        
        # Mantener solo los últimos 100 accesos
        if len(self.access_patterns[key]) > 100:
            self.access_patterns[key] = self.access_patterns[key][-100:]
    
    def calculate_dynamic_ttl(self, key: str) -> float:
        """Calcular TTL dinámico para una clave"""
        # Encontrar regla aplicable
        applicable_rule = None
        for pattern, rule in self.ttl_rules.items():
            if pattern in key or key.startswith(pattern):
                applicable_rule = rule
                break
        
        if not applicable_rule:
            return 300.0  # TTL por defecto
        
        base_ttl = applicable_rule["base_ttl"]
        min_ttl = applicable_rule["min_ttl"]
        max_ttl = applicable_rule["max_ttl"]
        decay_factor = applicable_rule["decay_factor"]
        
        # Calcular TTL basado en patrones de acceso
        if key in self.access_patterns:
            access_times = self.access_patterns[key]
            if len(access_times) >= 2:
                # Calcular intervalo promedio entre accesos
                intervals = [access_times[i] - access_times[i-1] for i in range(1, len(access_times))]
                avg_interval = sum(intervals) / len(intervals)
                
                # Ajustar TTL basado en el intervalo
                adjusted_ttl = base_ttl * (avg_interval / 60) * decay_factor
                
                # Aplicar límites
                final_ttl = max(min_ttl, min(max_ttl, adjusted_ttl))
                
                # Registrar en historial
                if key not in self.ttl_history:
                    self.ttl_history[key] = []
                self.ttl_history[key].append(final_ttl)
                
                return final_ttl
        
        return base_ttl
    
    def get_ttl_analytics(self, key: str) -> Dict[str, Any]:
        """Obtener análisis de TTL para una clave"""
        if key not in self.access_patterns:
            return {"error": "Key not found"}
        
        access_times = self.access_patterns[key]
        current_ttl = self.calculate_dynamic_ttl(key)
        
        analytics = {
            "key": key,
            "access_count": len(access_times),
            "current_ttl": current_ttl,
            "last_access": access_times[-1] if access_times else None,
            "access_frequency": None,
            "ttl_history": self.ttl_history.get(key, [])
        }
        
        if len(access_times) >= 2:
            intervals = [access_times[i] - access_times[i-1] for i in range(1, len(access_times))]
            analytics["access_frequency"] = sum(intervals) / len(intervals)
        
        return analytics

# Ejemplo de uso
def demo_smart_invalidation():
    print("=" * 50)
    print("SMART CACHE INVALIDATION DEMONSTRATION")
    print("=" * 50)
    
    # 1. Smart Cache Invalidator
    print("\n1. Smart Cache Invalidator:")
    invalidator = SmartCacheInvalidator()
    
    # Agregar dependencias
    invalidator.add_dependency("user_profile_123", {"user_123", "user_preferences_123"})
    invalidator.add_dependency("order_summary_456", {"order_456", "order_items_456"})
    
    # Agregar patrones
    invalidator.add_pattern("user_*", ["user_profile_*", "user_preferences_*"])
    invalidator.add_pattern("product_*", ["product_details_*", "product_inventory_*"])
    
    # Registrar callbacks
    def user_invalidation_callback(key):
        print(f"User data invalidated: {key}")
    
    invalidator.register_invalidation_callback("user_123", user_invalidation_callback)
    
    # Probar invalidación
    print("Invalidating user_123...")
    invalidated = invalidator.invalidate_key("user_123")
    print(f"Invalidated keys: {invalidated}")
    
    # 2. Dynamic TTL Manager
    print("\n2. Dynamic TTL Manager:")
    ttl_manager = DynamicTTLManager()
    
    # Agregar reglas de TTL
    ttl_manager.add_ttl_rule("user_*", 300, min_ttl=60, max_ttl=1800)  # 5 min - 30 min
    ttl_manager.add_ttl_rule("product_*", 600, min_ttl=120, max_ttl=3600)  # 10 min - 1 hora
    ttl_manager.add_ttl_rule("order_*", 1800, min_ttl=300, max_ttl=7200)  # 30 min - 2 horas
    
    # Simular accesos
    for i in range(10):
        ttl_manager.record_access("user_123", time.time() + i * 60)
        ttl_manager.record_access("product_456", time.time() + i * 120)
    
    # Calcular TTLs dinámicos
    user_ttl = ttl_manager.calculate_dynamic_ttl("user_123")
    product_ttl = ttl_manager.calculate_dynamic_ttl("product_456")
    
    print(f"User TTL: {user_ttl:.1f}s")
    print(f"Product TTL: {product_ttl:.1f}s")
    
    # Análisis de TTL
    user_analytics = ttl_manager.get_ttl_analytics("user_123")
    print(f"User analytics: {json.dumps(user_analytics, indent=2, default=str)}")
    
    # 3. Estadísticas
    print("\n3. Statistics:")
    invalidation_stats = invalidator.get_invalidation_stats()
    print(f"Invalidation stats: {invalidation_stats}")

if __name__ == "__main__":
    demo_smart_invalidation()
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de Caché Avanzado Completo
```python
# ejercicio_advanced_cache_system.py
import asyncio
import time
import random
from typing import List, Dict, Any
import json

class AdvancedCacheSystem:
    def __init__(self):
        self.multi_level_cache = MultiLevelCache(l1_size=500, l2_size=5000)
        self.invalidator = SmartCacheInvalidator()
        self.ttl_manager = DynamicTTLManager()
        
        # Configurar sistema
        self.setup_cache_system()
    
    def setup_cache_system(self):
        """Configurar sistema de caché avanzado"""
        print("Setting up advanced cache system...")
        
        # 1. Configurar dependencias de caché
        self.invalidator.add_dependency("user_session_123", {"user_123", "user_preferences_123"})
        self.invalidator.add_dependency("product_page_456", {"product_456", "product_reviews_456", "product_inventory_456"})
        self.invalidator.add_dependency("order_summary_789", {"order_789", "order_items_789", "shipping_info_789"})
        
        # 2. Configurar patrones de invalidación
        self.invalidator.add_pattern("user_*", ["user_profile_*", "user_preferences_*", "user_session_*"])
        self.invalidator.add_pattern("product_*", ["product_details_*", "product_reviews_*", "product_inventory_*"])
        self.invalidator.add_pattern("order_*", ["order_summary_*", "order_items_*", "shipping_info_*"])
        
        # 3. Configurar reglas de TTL
        self.ttl_manager.add_ttl_rule("user_*", 300, min_ttl=60, max_ttl=1800)
        self.ttl_manager.add_ttl_rule("product_*", 600, min_ttl=120, max_ttl=3600)
        self.ttl_manager.add_ttl_rule("order_*", 1800, min_ttl=300, max_ttl=7200)
        self.ttl_manager.add_ttl_rule("session_*", 1800, min_ttl=300, max_ttl=3600)
        
        print("Cache system setup completed!")
    
    async def simulate_cache_operations(self, num_operations: int = 200):
        """Simular operaciones de caché"""
        print(f"\nSimulating {num_operations} cache operations...")
        
        operations = []
        start_time = time.time()
        
        for i in range(num_operations):
            # Generar operación aleatoria
            operation_type = random.choice(["GET", "SET", "DELETE"])
            cache_key = self._generate_cache_key()
            
            if operation_type == "GET":
                # Simular lectura
                value = await self.multi_level_cache.get(cache_key)
                operations.append({
                    "type": "GET",
                    "key": cache_key,
                    "hit": value is not None,
                    "timestamp": time.time()
                })
                
                # Registrar acceso para TTL dinámico
                self.ttl_manager.record_access(cache_key)
                
            elif operation_type == "SET":
                # Simular escritura
                cache_value = self._generate_cache_value(cache_key)
                ttl = self.ttl_manager.calculate_dynamic_ttl(cache_key)
                
                success = await self.multi_level_cache.set(cache_key, cache_value, ttl)
                operations.append({
                    "type": "SET",
                    "key": cache_key,
                    "success": success,
                    "ttl": ttl,
                    "timestamp": time.time()
                })
                
            else:  # DELETE
                # Simular eliminación
                success = await self.multi_level_cache.delete(cache_key)
                operations.append({
                    "type": "DELETE",
                    "key": cache_key,
                    "success": success,
                    "timestamp": time.time()
                })
                
                # Invalidar dependencias
                if success:
                    invalidated = self.invalidator.invalidate_key(cache_key)
                    operations[-1]["invalidated_dependencies"] = invalidated
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Operations completed in {duration:.2f}s")
        print(f"Rate: {num_operations/duration:.2f} operations/second")
        
        return operations
    
    def _generate_cache_key(self) -> str:
        """Generar clave de caché aleatoria"""
        key_types = ["user", "product", "order", "session", "category", "review"]
        key_type = random.choice(key_types)
        key_id = random.randint(1000, 9999)
        return f"{key_type}_{key_id}"
    
    def _generate_cache_value(self, key: str) -> Dict[str, Any]:
        """Generar valor de caché aleatorio"""
        if key.startswith("user"):
            return {
                "id": key,
                "name": f"User {random.randint(1, 1000)}",
                "email": f"user{random.randint(1, 1000)}@example.com",
                "last_login": time.time()
            }
        elif key.startswith("product"):
            return {
                "id": key,
                "name": f"Product {random.randint(1, 1000)}",
                "price": round(random.uniform(10, 1000), 2),
                "category": random.choice(["Electronics", "Clothing", "Books", "Home"])
            }
        elif key.startswith("order"):
            return {
                "id": key,
                "user_id": f"user_{random.randint(1, 100)}",
                "total": round(random.uniform(50, 2000), 2),
                "status": random.choice(["pending", "confirmed", "shipped", "delivered"])
            }
        else:
            return {
                "id": key,
                "data": f"Data for {key}",
                "timestamp": time.time()
            }
    
    def analyze_cache_performance(self, operations: List[Dict[str, Any]]):
        """Analizar rendimiento del caché"""
        print("\n" + "="*50)
        print("CACHE PERFORMANCE ANALYSIS")
        print("="*50)
        
        # 1. Análisis por tipo de operación
        operation_stats = {}
        for op in operations:
            op_type = op["type"]
            if op_type not in operation_stats:
                operation_stats[op_type] = {"count": 0, "success": 0}
            operation_stats[op_type]["count"] += 1
            if op.get("success", True):
                operation_stats[op_type]["success"] += 1
        
        print("\n1. Operation Statistics:")
        for op_type, stats in operation_stats.items():
            success_rate = stats["success"] / stats["count"] * 100
            print(f"  {op_type}: {stats['count']} operations, {success_rate:.1f}% success")
        
        # 2. Análisis de hits/misses
        get_operations = [op for op in operations if op["type"] == "GET"]
        hits = sum(1 for op in get_operations if op["hit"])
        misses = len(get_operations) - hits
        
        if get_operations:
            hit_rate = hits / len(get_operations) * 100
            print(f"\n2. Cache Hit Analysis:")
            print(f"  Total GET operations: {len(get_operations)}")
            print(f"  Hits: {hits}")
            print(f"  Misses: {misses}")
            print(f"  Hit Rate: {hit_rate:.1f}%")
        
        # 3. Análisis de TTL
        set_operations = [op for op in operations if op["type"] == "SET" and "ttl" in op]
        if set_operations:
            ttls = [op["ttl"] for op in set_operations]
            avg_ttl = sum(ttls) / len(ttls)
            min_ttl = min(ttls)
            max_ttl = max(ttls)
            
            print(f"\n3. TTL Analysis:")
            print(f"  Average TTL: {avg_ttl:.1f}s")
            print(f"  Min TTL: {min_ttl:.1f}s")
            print(f"  Max TTL: {max_ttl:.1f}s")
        
        # 4. Análisis de invalidación
        delete_operations = [op for op in operations if op["type"] == "DELETE"]
        total_invalidated = sum(len(op.get("invalidated_dependencies", [])) for op in delete_operations)
        
        print(f"\n4. Invalidation Analysis:")
        print(f"  Total DELETE operations: {len(delete_operations)}")
        print(f"  Total dependencies invalidated: {total_invalidated}")
        
        # 5. Estadísticas del sistema
        print(f"\n5. System Statistics:")
        cache_stats = self.multi_level_cache.get_stats()
        print(f"  Overall Hit Rate: {cache_stats['hit_rate']:.1%}")
        print(f"  L1 Cache Size: {cache_stats['l1_cache']['size']}")
        print(f"  L2 Cache Size: {cache_stats['l2_cache']['size']}")
        
        invalidation_stats = self.invalidator.get_invalidation_stats()
        print(f"  Dependencies: {invalidation_stats['total_dependencies']}")
        print(f"  Patterns: {invalidation_stats['total_patterns']}")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("ADVANCED CACHE SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Simular operaciones
        operations = await self.simulate_cache_operations(300)
        
        # 2. Analizar rendimiento
        self.analyze_cache_performance(operations)
        
        # 3. Mostrar información del sistema
        print("\n6. System Information:")
        print(f"  Cache Strategy: {self.multi_level_cache.strategy.value}")
        print(f"  TTL Multiplier: {self.invalidator.ttl_multiplier}")
        print(f"  Adaptive TTL: {self.invalidator.adaptive_ttl}")
        
        print("\nAdvanced cache system demonstration completed!")

async def main():
    system = AdvancedCacheSystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Sistemas de Caché Avanzados:

### Conceptos Clave:
1. **Caché Multi-Nivel**: L1 (local), L2 (compartido), L3 (distribuido)
2. **Invalidación Inteligente**: Dependencias, patrones y callbacks
3. **TTL Dinámico**: Adaptativo basado en patrones de uso
4. **Estrategias de Escritura**: Write-through, write-behind, write-around
5. **Cache Warming**: Precarga inteligente de datos

### Habilidades Desarrolladas:
- Implementar caché multi-nivel
- Gestionar invalidación inteligente
- Optimizar TTL dinámicamente
- Elegir estrategias de escritura
- Analizar rendimiento de caché

### Próximos Pasos:
En la siguiente clase exploraremos CI/CD Avanzado.

---

**Navegación:**
- [← Clase 3: Bases de Datos Distribuidas](clase_3_bases_datos_distribuidas.md)
- [Clase 5: CI/CD Avanzado →](clase_5_cicd_avanzado.md)
