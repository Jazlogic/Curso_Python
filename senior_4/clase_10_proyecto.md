# Clase 10: Proyecto Integrador - Plataforma de Trading de Ultra-Alta Frecuencia

## Descripción
Proyecto integrador que combina todos los conceptos aprendidos en el módulo para crear una plataforma de trading de ultra-alta frecuencia capaz de procesar millones de operaciones por segundo, manejar billones de eventos, y operar con latencia sub-milisegunda.

## Objetivos del Proyecto

### 1. Arquitectura de Ultra-Alta Escala
- Sistema distribuido para billones de usuarios
- Procesamiento de exabytes de datos en tiempo real
- Auto-escalabilidad y auto-adaptación
- Latencia sub-milisegunda para operaciones críticas

### 2. Microservicios de Nueva Generación
- Service mesh avanzado con Istio/Linkerd
- Comunicación ultra-baja latencia (gRPC++, Protocol Buffers v3)
- Auto-discovery y auto-healing automático
- Circuit breakers y bulkheads avanzados

### 3. Sistema de Eventos de Ultra-Alta Escala
- Event streaming para millones de eventos por segundo
- Event sourcing masivo con compresión automática
- CQRS optimizado para consultas masivas
- Saga patterns avanzados con compensación automática

### 4. Bases de Datos de Nueva Generación
- Bases de datos distribuidas ultra-escalables
- Time-series databases para datos financieros
- Graph databases para análisis de relaciones
- Vector databases para ML/AI en tiempo real

### 5. Machine Learning de Ultra-Alta Escala
- MLOps para modelos de billones de parámetros
- Entrenamiento distribuido en miles de GPUs
- Inferencia en tiempo real para millones de usuarios
- Auto-scaling de modelos basado en demanda

## Implementación del Proyecto

### Sistema de Trading de Ultra-Alta Frecuencia

```python
import asyncio
import time
import uuid
import json
import logging
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import numpy as np
import threading
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing
from collections import defaultdict, deque
import heapq
from enum import Enum
import hashlib
import random
import websockets
import aiohttp
import aioredis
import motor.motor_asyncio

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"

class OrderSide(Enum):
    BUY = "buy"
    SELL = "sell"

class OrderStatus(Enum):
    PENDING = "pending"
    PARTIAL = "partial"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

@dataclass
class MarketData:
    symbol: str
    bid: float
    ask: float
    last_price: float
    volume: int
    timestamp: datetime
    exchange: str

@dataclass
class Order:
    order_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int
    price: Optional[float]
    timestamp: datetime
    status: OrderStatus
    filled_quantity: int = 0
    average_price: float = 0.0

@dataclass
class Trade:
    trade_id: str
    order_id: str
    symbol: str
    side: OrderSide
    quantity: int
    price: float
    timestamp: datetime
    exchange: str

class UltraHighFrequencyTradingPlatform:
    def __init__(self):
        self.market_data_streams: Dict[str, asyncio.Task] = {}
        self.order_books: Dict[str, Dict] = defaultdict(lambda: {"bids": [], "asks": []})
        self.orders: Dict[str, Order] = {}
        self.trades: Dict[str, Trade] = {}
        self.risk_management = RiskManagementSystem()
        self.execution_engine = ExecutionEngine()
        self.market_data_processor = MarketDataProcessor()
        self.order_matching_engine = OrderMatchingEngine()
        
        # Métricas de performance
        self.orders_per_second = 0
        self.trades_per_second = 0
        self.latency_ms = 0.0
        self.total_volume = 0.0
        
        # Iniciar métricas en tiempo real
        asyncio.create_task(self.track_performance_metrics())
    
    async def track_performance_metrics(self):
        """Rastrea métricas de performance en tiempo real"""
        while True:
            try:
                # Calcular métricas
                current_time = time.time()
                if hasattr(self, '_last_metrics_time'):
                    time_diff = current_time - self._last_metrics_time
                    if time_diff > 0:
                        self.orders_per_second = len(self.orders) / time_diff
                        self.trades_per_second = len(self.trades) / time_diff
                
                self._last_metrics_time = current_time
                
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"Error tracking performance: {e}")
                await asyncio.sleep(5)
    
    async def start_market_data_stream(self, symbol: str, exchange: str):
        """Inicia stream de datos de mercado para un símbolo"""
        try:
            if symbol in self.market_data_streams:
                return
            
            # Crear stream de datos de mercado
            stream_task = asyncio.create_task(
                self.market_data_processor.process_market_data(symbol, exchange)
            )
            self.market_data_streams[symbol] = stream_task
            
            logger.info(f"Market data stream started for {symbol} on {exchange}")
            
        except Exception as e:
            logger.error(f"Error starting market data stream: {e}")
    
    async def place_order(self, order: Order) -> Dict[str, Any]:
        """Coloca una orden en el sistema"""
        try:
            start_time = time.time()
            
            # Validar orden
            validation_result = await self.risk_management.validate_order(order)
            if not validation_result["valid"]:
                order.status = OrderStatus.REJECTED
                return {"status": "rejected", "reason": validation_result["reason"]}
            
            # Procesar orden
            order.timestamp = datetime.now()
            order.status = OrderStatus.PENDING
            self.orders[order.order_id] = order
            
            # Enviar a engine de matching
            await self.order_matching_engine.process_order(order)
            
            # Calcular latencia
            latency = (time.time() - start_time) * 1000
            self.latency_ms = latency
            
            logger.info(f"Order placed: {order.order_id} - Latency: {latency:.3f}ms")
            
            return {
                "status": "accepted",
                "order_id": order.order_id,
                "latency_ms": latency
            }
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return {"status": "error", "error": str(e)}
    
    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """Cancela una orden"""
        try:
            if order_id not in self.orders:
                return {"status": "error", "reason": "Order not found"}
            
            order = self.orders[order_id]
            if order.status in [OrderStatus.FILLED, OrderStatus.CANCELLED]:
                return {"status": "error", "reason": "Order cannot be cancelled"}
            
            order.status = OrderStatus.CANCELLED
            
            # Remover de engine de matching
            await self.order_matching_engine.cancel_order(order_id)
            
            logger.info(f"Order cancelled: {order_id}")
            
            return {"status": "cancelled", "order_id": order_id}
            
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_order_book(self, symbol: str) -> Dict[str, Any]:
        """Obtiene el order book para un símbolo"""
        if symbol not in self.order_books:
            return {"bids": [], "asks": []}
        
        return self.order_books[symbol]
    
    def get_order_status(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene el estado de una orden"""
        if order_id not in self.orders:
            return None
        
        order = self.orders[order_id]
        return {
            "order_id": order.order_id,
            "symbol": order.symbol,
            "side": order.side.value,
            "order_type": order.order_type.value,
            "quantity": order.quantity,
            "price": order.price,
            "status": order.status.value,
            "filled_quantity": order.filled_quantity,
            "average_price": order.average_price,
            "timestamp": order.timestamp.isoformat()
        }
    
    def get_trading_statistics(self) -> Dict[str, Any]:
        """Obtiene estadísticas de trading"""
        total_orders = len(self.orders)
        pending_orders = len([o for o in self.orders.values() if o.status == OrderStatus.PENDING])
        filled_orders = len([o for o in self.orders.values() if o.status == OrderStatus.FILLED])
        total_trades = len(self.trades)
        
        return {
            "total_orders": total_orders,
            "pending_orders": pending_orders,
            "filled_orders": filled_orders,
            "total_trades": total_trades,
            "orders_per_second": self.orders_per_second,
            "trades_per_second": self.trades_per_second,
            "average_latency_ms": self.latency_ms,
            "total_volume": self.total_volume,
            "active_symbols": len(self.market_data_streams)
        }

class RiskManagementSystem:
    def __init__(self):
        self.position_limits: Dict[str, int] = {}
        self.order_limits: Dict[str, int] = {}
        self.risk_rules: List[Callable] = []
        
        # Configurar reglas de riesgo
        self.setup_risk_rules()
    
    def setup_risk_rules(self):
        """Configura reglas de riesgo por defecto"""
        self.risk_rules.append(self.check_position_limits)
        self.risk_rules.append(self.check_order_size_limits)
        self.risk_rules.append(self.check_price_limits)
        self.risk_rules.append(self.check_frequency_limits)
    
    async def validate_order(self, order: Order) -> Dict[str, Any]:
        """Valida una orden contra las reglas de riesgo"""
        try:
            for rule in self.risk_rules:
                validation_result = await rule(order)
                if not validation_result["valid"]:
                    return validation_result
            
            return {"valid": True}
            
        except Exception as e:
            logger.error(f"Error validating order: {e}")
            return {"valid": False, "reason": f"Validation error: {e}"}
    
    async def check_position_limits(self, order: Order) -> Dict[str, Any]:
        """Verifica límites de posición"""
        # Simular verificación de límites de posición
        symbol = order.symbol
        current_position = self.position_limits.get(symbol, 0)
        
        if order.side == OrderSide.BUY:
            new_position = current_position + order.quantity
        else:
            new_position = current_position - order.quantity
        
        # Límite de posición: 100,000 unidades
        if abs(new_position) > 100000:
            return {
                "valid": False,
                "reason": f"Position limit exceeded: {new_position}"
            }
        
        return {"valid": True}
    
    async def check_order_size_limits(self, order: Order) -> Dict[str, Any]:
        """Verifica límites de tamaño de orden"""
        # Límite de tamaño de orden: 10,000 unidades
        if order.quantity > 10000:
            return {
                "valid": False,
                "reason": f"Order size limit exceeded: {order.quantity}"
            }
        
        return {"valid": True}
    
    async def check_price_limits(self, order: Order) -> Dict[str, Any]:
        """Verifica límites de precio"""
        if order.price and order.price <= 0:
            return {
                "valid": False,
                "reason": "Invalid price: must be positive"
            }
        
        return {"valid": True}
    
    async def check_frequency_limits(self, order: Order) -> Dict[str, Any]:
        """Verifica límites de frecuencia"""
        # Simular verificación de frecuencia
        # En implementación real se verificaría contra límites de rate
        return {"valid": True}

class ExecutionEngine:
    def __init__(self):
        self.execution_queue: asyncio.Queue = asyncio.Queue()
        self.execution_workers: List[asyncio.Task] = []
        self.execution_stats: Dict[str, Any] = {}
        
        # Iniciar workers de ejecución
        self.start_execution_workers()
    
    def start_execution_workers(self):
        """Inicia workers de ejecución"""
        for i in range(10):  # 10 workers de ejecución
            worker = asyncio.create_task(self.execution_worker(f"worker_{i}"))
            self.execution_workers.append(worker)
    
    async def execution_worker(self, worker_id: str):
        """Worker de ejecución de órdenes"""
        while True:
            try:
                # Obtener orden de la cola
                order = await self.execution_queue.get()
                
                # Simular ejecución
                await self.execute_order(order)
                
                # Marcar como completada
                self.execution_queue.task_done()
                
            except Exception as e:
                logger.error(f"Error in execution worker {worker_id}: {e}")
                await asyncio.sleep(0.001)
    
    async def execute_order(self, order: Order):
        """Ejecuta una orden"""
        try:
            # Simular ejecución con latencia ultra-baja
            await asyncio.sleep(0.0001)  # 0.1ms de latencia
            
            # Marcar orden como ejecutada
            order.status = OrderStatus.FILLED
            order.filled_quantity = order.quantity
            order.average_price = order.price or 100.0  # Precio simulado
            
            logger.info(f"Order executed: {order.order_id}")
            
        except Exception as e:
            logger.error(f"Error executing order: {e}")
    
    async def submit_for_execution(self, order: Order):
        """Envía orden para ejecución"""
        await self.execution_queue.put(order)
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de ejecución"""
        return {
            "queue_size": self.execution_queue.qsize(),
            "active_workers": len(self.execution_workers),
            "execution_stats": self.execution_stats
        }

class MarketDataProcessor:
    def __init__(self):
        self.market_data_cache: Dict[str, MarketData] = {}
        self.data_processors: Dict[str, asyncio.Task] = {}
        self.processing_stats: Dict[str, Any] = {}
    
    async def process_market_data(self, symbol: str, exchange: str):
        """Procesa datos de mercado para un símbolo"""
        try:
            while True:
                # Simular recepción de datos de mercado
                market_data = await self.generate_market_data(symbol, exchange)
                
                # Actualizar cache
                self.market_data_cache[symbol] = market_data
                
                # Procesar datos
                await self.process_tick_data(market_data)
                
                # Simular frecuencia de actualización (1000 ticks por segundo)
                await asyncio.sleep(0.001)
                
        except Exception as e:
            logger.error(f"Error processing market data for {symbol}: {e}")
    
    async def generate_market_data(self, symbol: str, exchange: str) -> MarketData:
        """Genera datos de mercado simulados"""
        # Simular precios con volatilidad
        base_price = 100.0
        volatility = 0.01
        
        # Generar precios aleatorios
        price_change = np.random.normal(0, volatility)
        current_price = base_price * (1 + price_change)
        
        # Generar bid/ask
        spread = current_price * 0.001  # 0.1% spread
        bid = current_price - spread / 2
        ask = current_price + spread / 2
        
        # Generar volumen
        volume = random.randint(100, 10000)
        
        return MarketData(
            symbol=symbol,
            bid=bid,
            ask=ask,
            last_price=current_price,
            volume=volume,
            timestamp=datetime.now(),
            exchange=exchange
        )
    
    async def process_tick_data(self, market_data: MarketData):
        """Procesa tick de datos de mercado"""
        try:
            # Simular procesamiento de tick
            # En implementación real se harían análisis técnicos, alertas, etc.
            await asyncio.sleep(0.0001)  # 0.1ms de procesamiento
            
        except Exception as e:
            logger.error(f"Error processing tick data: {e}")
    
    def get_market_data(self, symbol: str) -> Optional[MarketData]:
        """Obtiene datos de mercado para un símbolo"""
        return self.market_data_cache.get(symbol)
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de procesamiento"""
        return {
            "active_symbols": len(self.data_processors),
            "cache_size": len(self.market_data_cache),
            "processing_stats": self.processing_stats
        }

class OrderMatchingEngine:
    def __init__(self):
        self.order_books: Dict[str, Dict] = defaultdict(lambda: {"bids": [], "asks": []})
        self.matching_engine: asyncio.Task = None
        
        # Iniciar engine de matching
        self.start_matching_engine()
    
    def start_matching_engine(self):
        """Inicia el engine de matching"""
        self.matching_engine = asyncio.create_task(self.run_matching_engine())
    
    async def run_matching_engine(self):
        """Ejecuta el engine de matching continuamente"""
        while True:
            try:
                # Procesar matching para todos los símbolos
                for symbol in self.order_books:
                    await self.process_matching(symbol)
                
                # Simular frecuencia de matching (10,000 veces por segundo)
                await asyncio.sleep(0.0001)
                
            except Exception as e:
                logger.error(f"Error in matching engine: {e}")
                await asyncio.sleep(0.001)
    
    async def process_order(self, order: Order):
        """Procesa una nueva orden"""
        try:
            symbol = order.symbol
            
            # Agregar orden al order book
            if order.side == OrderSide.BUY:
                self.order_books[symbol]["bids"].append(order)
                # Ordenar por precio (mayor a menor)
                self.order_books[symbol]["bids"].sort(key=lambda x: x.price or 0, reverse=True)
            else:
                self.order_books[symbol]["asks"].append(order)
                # Ordenar por precio (menor a mayor)
                self.order_books[symbol]["asks"].sort(key=lambda x: x.price or 0)
            
            logger.info(f"Order added to book: {order.order_id}")
            
        except Exception as e:
            logger.error(f"Error processing order: {e}")
    
    async def cancel_order(self, order_id: str):
        """Cancela una orden del order book"""
        try:
            # Buscar y remover orden de todos los order books
            for symbol in self.order_books:
                for side in ["bids", "asks"]:
                    self.order_books[symbol][side] = [
                        order for order in self.order_books[symbol][side]
                        if order.order_id != order_id
                    ]
            
            logger.info(f"Order cancelled from book: {order_id}")
            
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
    
    async def process_matching(self, symbol: str):
        """Procesa matching para un símbolo"""
        try:
            bids = self.order_books[symbol]["bids"]
            asks = self.order_books[symbol]["asks"]
            
            # Matching simple: precio bid >= precio ask
            while bids and asks and (bids[0].price or 0) >= (asks[0].price or 0):
                bid_order = bids[0]
                ask_order = asks[0]
                
                # Calcular cantidad a ejecutar
                execution_quantity = min(bid_order.quantity, ask_order.quantity)
                execution_price = (bid_order.price + ask_order.price) / 2
                
                # Ejecutar trade
                await self.execute_trade(bid_order, ask_order, execution_quantity, execution_price)
                
                # Actualizar órdenes
                if bid_order.quantity == execution_quantity:
                    bids.pop(0)
                else:
                    bid_order.quantity -= execution_quantity
                
                if ask_order.quantity == execution_quantity:
                    asks.pop(0)
                else:
                    ask_order.quantity -= execution_quantity
                
        except Exception as e:
            logger.error(f"Error in matching for {symbol}: {e}")
    
    async def execute_trade(self, bid_order: Order, ask_order: Order, quantity: int, price: float):
        """Ejecuta un trade"""
        try:
            # Crear trade
            trade = Trade(
                trade_id=str(uuid.uuid4()),
                order_id=bid_order.order_id,
                symbol=bid_order.symbol,
                side=bid_order.side,
                quantity=quantity,
                price=price,
                timestamp=datetime.now(),
                exchange="internal"
            )
            
            # Simular ejecución
            await asyncio.sleep(0.0001)  # 0.1ms de latencia
            
            logger.info(f"Trade executed: {trade.trade_id} - {quantity} @ {price}")
            
        except Exception as e:
            logger.error(f"Error executing trade: {e}")
    
    def get_order_book(self, symbol: str) -> Dict[str, Any]:
        """Obtiene el order book para un símbolo"""
        if symbol not in self.order_books:
            return {"bids": [], "asks": []}
        
        return {
            "bids": [
                {
                    "price": order.price,
                    "quantity": order.quantity,
                    "order_id": order.order_id
                }
                for order in self.order_books[symbol]["bids"][:10]  # Top 10 bids
            ],
            "asks": [
                {
                    "price": order.price,
                    "quantity": order.quantity,
                    "order_id": order.order_id
                }
                for order in self.order_books[symbol]["asks"][:10]  # Top 10 asks
            ]
        }

# Ejercicio 1: Plataforma de Trading Básica
async def ejercicio_plataforma_trading_basica():
    """Implementa plataforma de trading básica"""
    platform = UltraHighFrequencyTradingPlatform()
    
    # Iniciar streams de datos de mercado
    symbols = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]
    for symbol in symbols:
        await platform.start_market_data_stream(symbol, "NASDAQ")
    
    # Crear órdenes de prueba
    orders = [
        Order(
            order_id=str(uuid.uuid4()),
            symbol="AAPL",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=150.0,
            timestamp=datetime.now(),
            status=OrderStatus.PENDING
        ),
        Order(
            order_id=str(uuid.uuid4()),
            symbol="GOOGL",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=2800.0,
            timestamp=datetime.now(),
            status=OrderStatus.PENDING
        )
    ]
    
    # Colocar órdenes
    for order in orders:
        result = await platform.place_order(order)
        print(f"Order placement result: {result}")
    
    # Esperar procesamiento
    await asyncio.sleep(2)
    
    # Verificar estado de órdenes
    for order in orders:
        status = platform.get_order_status(order.order_id)
        print(f"Order status: {status}")
    
    # Obtener estadísticas
    stats = platform.get_trading_statistics()
    print(f"Trading statistics: {stats}")
    
    return platform

# Ejercicio 2: Sistema de Risk Management
async def ejercicio_risk_management():
    """Implementa sistema de risk management"""
    risk_system = RiskManagementSystem()
    
    # Crear órdenes de prueba con diferentes escenarios
    test_orders = [
        Order(
            order_id=str(uuid.uuid4()),
            symbol="AAPL",
            side=OrderSide.BUY,
            order_type=OrderType.MARKET,
            quantity=150000,  # Excede límite de posición
            price=None,
            timestamp=datetime.now(),
            status=OrderStatus.PENDING
        ),
        Order(
            order_id=str(uuid.uuid4()),
            symbol="GOOGL",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=15000,  # Excede límite de tamaño
            price=2800.0,
            timestamp=datetime.now(),
            status=OrderStatus.PENDING
        ),
        Order(
            order_id=str(uuid.uuid4()),
            symbol="MSFT",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=1000,
            price=-100.0,  # Precio inválido
            timestamp=datetime.now(),
            status=OrderStatus.PENDING
        )
    ]
    
    # Validar órdenes
    for order in test_orders:
        validation_result = await risk_system.validate_order(order)
        print(f"Order {order.order_id} validation: {validation_result}")
    
    return risk_system

# Ejercicio 3: Engine de Ejecución
async def ejercicio_engine_ejecucion():
    """Implementa engine de ejecución"""
    execution_engine = ExecutionEngine()
    
    # Crear órdenes de prueba
    test_orders = [
        Order(
            order_id=str(uuid.uuid4()),
            symbol="AAPL",
            side=OrderSide.BUY,
            order_type=OrderType.MARKET,
            quantity=100,
            price=None,
            timestamp=datetime.now(),
            status=OrderStatus.PENDING
        ) for _ in range(100)
    ]
    
    # Enviar órdenes para ejecución
    for order in test_orders:
        await execution_engine.submit_for_execution(order)
    
    # Esperar ejecución
    await asyncio.sleep(1)
    
    # Obtener estadísticas
    stats = execution_engine.get_execution_stats()
    print(f"Execution stats: {stats}")
    
    return execution_engine

# Ejercicio 4: Sistema Completo de Trading
async def ejercicio_sistema_completo_trading():
    """Implementa sistema completo de trading"""
    platform = UltraHighFrequencyTradingPlatform()
    
    # Iniciar múltiples símbolos
    symbols = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN", "NVDA", "META", "NFLX"]
    for symbol in symbols:
        await platform.start_market_data_stream(symbol, "NASDAQ")
    
    # Generar órdenes masivas
    orders = []
    for i in range(1000):
        order = Order(
            order_id=str(uuid.uuid4()),
            symbol=random.choice(symbols),
            side=random.choice([OrderSide.BUY, OrderSide.SELL]),
            order_type=random.choice([OrderType.LIMIT, OrderType.MARKET]),
            quantity=random.randint(1, 1000),
            price=random.uniform(100, 3000) if random.random() > 0.5 else None,
            timestamp=datetime.now(),
            status=OrderStatus.PENDING
        )
        orders.append(order)
    
    # Colocar órdenes en paralelo
    start_time = time.time()
    
    placement_tasks = [platform.place_order(order) for order in orders]
    placement_results = await asyncio.gather(*placement_tasks, return_exceptions=True)
    
    placement_time = time.time() - start_time
    
    # Analizar resultados
    successful_placements = len([r for r in placement_results if r.get("status") == "accepted"])
    failed_placements = len(placement_results) - successful_placements
    
    print(f"=== Resultados del Sistema Completo ===")
    print(f"Órdenes colocadas: {successful_placements}")
    print(f"Órdenes fallidas: {failed_placements}")
    print(f"Tiempo total de colocación: {placement_time:.3f} segundos")
    print(f"Órdenes por segundo: {successful_placements / placement_time:.0f}")
    
    # Obtener estadísticas finales
    final_stats = platform.get_trading_statistics()
    print(f"Estadísticas finales: {final_stats}")
    
    return platform

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Plataforma de Trading Básica ===")
    basic_platform = asyncio.run(ejercicio_plataforma_trading_basica())
    
    print("\n=== Ejercicio 2: Sistema de Risk Management ===")
    risk_system = asyncio.run(ejercicio_risk_management())
    
    print("\n=== Ejercicio 3: Engine de Ejecución ===")
    execution_engine = asyncio.run(ejercicio_engine_ejecucion())
    
    print("\n=== Ejercicio 4: Sistema Completo de Trading ===")
    complete_system = asyncio.run(ejercicio_sistema_completo_trading())
    
    print("\n=== Plataforma de Trading de Ultra-Alta Frecuencia Completada ===")
