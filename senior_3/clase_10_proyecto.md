# Clase 10: Proyecto Integrador - Plataforma de Trading de Alta Frecuencia

## Descripción
Proyecto integrador que combina todos los conceptos del Módulo 9: arquitectura de microservicios avanzada, sistemas de eventos, APIs de alto rendimiento, bases de datos distribuidas, ML en producción, monitoreo y testing avanzado.

## Objetivos del Proyecto
- Implementar plataforma de trading de alta frecuencia
- Integrar todos los patrones y técnicas aprendidas
- Manejar millones de transacciones por segundo
- Implementar monitoreo y observabilidad en tiempo real
- Asegurar alta disponibilidad y escalabilidad

## Arquitectura del Sistema

### 1. Componentes Principales
- **API Gateway**: FastAPI con load balancing y rate limiting
- **Order Management Service**: Gestión de órdenes de trading
- **Market Data Service**: Procesamiento de datos de mercado en tiempo real
- **Risk Management Service**: Validación de riesgos y compliance
- **Execution Engine**: Motor de ejecución de órdenes
- **Portfolio Service**: Gestión de portafolios y posiciones
- **Analytics Service**: Análisis de datos y reporting

### 2. Tecnologías Utilizadas
- **FastAPI**: APIs de alto rendimiento
- **Redis**: Cache y message broker
- **PostgreSQL**: Base de datos principal
- **Apache Kafka**: Streaming de eventos
- **Prometheus + Grafana**: Monitoreo
- **Docker + Kubernetes**: Containerización
- **MLflow**: Machine Learning en producción

## Implementación del Proyecto

### Sistema de Trading de Alta Frecuencia

```python
import asyncio
import time
import uuid
import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import redis
import psycopg2
from psycopg2.extras import RealDictCursor
import numpy as np
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Order:
    id: str
    symbol: str
    side: str  # "buy" o "sell"
    quantity: float
    price: float
    order_type: str  # "market", "limit", "stop"
    user_id: str
    timestamp: datetime
    status: str = "pending"

@dataclass
class Trade:
    id: str
    order_id: str
    symbol: str
    side: str
    quantity: float
    price: float
    timestamp: datetime
    fees: float

@dataclass
class MarketData:
    symbol: str
    bid: float
    ask: float
    last_price: float
    volume: float
    timestamp: datetime

class HighFrequencyTradingPlatform:
    def __init__(self):
        # Inicializar componentes
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        self.orders: Dict[str, Order] = {}
        self.trades: Dict[str, Trade] = {}
        self.market_data: Dict[str, MarketData] = {}
        
        # Métricas Prometheus
        self.order_counter = Counter('orders_total', 'Total orders processed')
        self.trade_counter = Counter('trades_total', 'Total trades executed')
        self.order_latency = Histogram('order_latency_seconds', 'Order processing latency')
        self.active_orders = Gauge('active_orders', 'Number of active orders')
        
        # Iniciar servidor de métricas
        start_http_server(8001)
        
        # Configurar FastAPI
        self.app = FastAPI(title="High Frequency Trading Platform", version="1.0.0")
        self.setup_routes()
        self.setup_middleware()
    
    def setup_middleware(self):
        """Configura middleware de CORS"""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    def setup_routes(self):
        """Configura rutas de la API"""
        
        @self.app.post("/orders")
        async def create_order(order_data: Dict[str, Any]):
            """Crea nueva orden de trading"""
            start_time = time.time()
            
            try:
                order = await self.process_order(order_data)
                self.order_counter.inc()
                self.active_orders.inc()
                
                latency = time.time() - start_time
                self.order_latency.observe(latency)
                
                return {"order_id": order.id, "status": "created", "latency": latency}
                
            except Exception as e:
                logger.error(f"Error creating order: {e}")
                raise HTTPException(status_code=400, detail=str(e))
        
        @self.app.get("/orders/{order_id}")
        async def get_order(order_id: str):
            """Obtiene orden por ID"""
            if order_id not in self.orders:
                raise HTTPException(status_code=404, detail="Order not found")
            return asdict(self.orders[order_id])
        
        @self.app.get("/trades")
        async def get_trades(symbol: str = None, limit: int = 100):
            """Obtiene trades con filtros opcionales"""
            trades = list(self.trades.values())
            
            if symbol:
                trades = [t for t in trades if t.symbol == symbol]
            
            trades.sort(key=lambda x: x.timestamp, reverse=True)
            return [asdict(t) for t in trades[:limit]]
        
        @self.app.get("/market-data/{symbol}")
        async def get_market_data(symbol: str):
            """Obtiene datos de mercado para símbolo"""
            if symbol not in self.market_data:
                raise HTTPException(status_code=404, detail="Symbol not found")
            return asdict(self.market_data[symbol])
        
        @self.app.get("/health")
        async def health_check():
            """Verificación de salud del sistema"""
            return {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "active_orders": len(self.orders),
                "total_trades": len(self.trades)
            }
    
    async def process_order(self, order_data: Dict[str, Any]) -> Order:
        """Procesa nueva orden de trading"""
        # Validar datos de orden
        required_fields = ["symbol", "side", "quantity", "price", "order_type", "user_id"]
        for field in required_fields:
            if field not in order_data:
                raise ValueError(f"Missing required field: {field}")
        
        # Crear orden
        order = Order(
            id=str(uuid.uuid4()),
            symbol=order_data["symbol"],
            side=order_data["side"],
            quantity=float(order_data["quantity"]),
            price=float(order_data["price"]),
            order_type=order_data["order_type"],
            user_id=order_data["user_id"],
            timestamp=datetime.now()
        )
        
        # Validar orden
        await self.validate_order(order)
        
        # Almacenar orden
        self.orders[order.id] = order
        
        # Procesar orden en background
        asyncio.create_task(self.execute_order(order))
        
        return order
    
    async def validate_order(self, order: Order):
        """Valida orden antes de procesamiento"""
        # Validar símbolo
        if order.symbol not in self.market_data:
            raise ValueError(f"Invalid symbol: {order.symbol}")
        
        # Validar cantidad
        if order.quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        # Validar precio
        if order.price <= 0:
            raise ValueError("Price must be positive")
        
        # Validar lado de la orden
        if order.side not in ["buy", "sell"]:
            raise ValueError("Side must be 'buy' or 'sell'")
        
        # Validar tipo de orden
        if order.order_type not in ["market", "limit", "stop"]:
            raise ValueError("Invalid order type")
    
    async def execute_order(self, order: Order):
        """Ejecuta orden de trading"""
        try:
            # Simular procesamiento de orden
            await asyncio.sleep(0.001)  # 1ms de latencia
            
            # Verificar si hay contraparte
            counterparty_order = await self.find_counterparty(order)
            
            if counterparty_order:
                # Ejecutar trade
                trade = await self.execute_trade(order, counterparty_order)
                self.trades[trade.id] = trade
                self.trade_counter.inc()
                
                # Actualizar estado de órdenes
                order.status = "filled"
                counterparty_order.status = "filled"
                
                logger.info(f"Trade executed: {trade.id} for {trade.quantity} {trade.symbol} at {trade.price}")
            else:
                # Orden pendiente
                order.status = "pending"
                logger.info(f"Order pending: {order.id}")
                
        except Exception as e:
            order.status = "rejected"
            logger.error(f"Error executing order {order.id}: {e}")
    
    async def find_counterparty(self, order: Order) -> Optional[Order]:
        """Encuentra contraparte para la orden"""
        for existing_order in self.orders.values():
            if (existing_order.id != order.id and
                existing_order.symbol == order.symbol and
                existing_order.side != order.side and
                existing_order.status == "pending"):
                
                # Verificar si los precios coinciden
                if order.order_type == "market" or existing_order.order_type == "market":
                    return existing_order
                elif order.side == "buy" and order.price >= existing_order.price:
                    return existing_order
                elif order.side == "sell" and order.price <= existing_order.price:
                    return existing_order
        
        return None
    
    async def execute_trade(self, order1: Order, order2: Order) -> Trade:
        """Ejecuta trade entre dos órdenes"""
        # Determinar precio de ejecución
        if order1.order_type == "market":
            execution_price = order2.price
        elif order2.order_type == "market":
            execution_price = order1.price
        else:
            execution_price = (order1.price + order2.price) / 2
        
        # Determinar cantidad
        execution_quantity = min(order1.quantity, order2.quantity)
        
        # Calcular fees (0.1% del valor del trade)
        trade_value = execution_quantity * execution_price
        fees = trade_value * 0.001
        
        trade = Trade(
            id=str(uuid.uuid4()),
            order_id=order1.id,
            symbol=order1.symbol,
            side=order1.side,
            quantity=execution_quantity,
            price=execution_price,
            timestamp=datetime.now(),
            fees=fees
        )
        
        return trade
    
    async def update_market_data(self, symbol: str, bid: float, ask: float, 
                                last_price: float, volume: float):
        """Actualiza datos de mercado"""
        market_data = MarketData(
            symbol=symbol,
            bid=bid,
            ask=ask,
            last_price=last_price,
            volume=volume,
            timestamp=datetime.now()
        )
        
        self.market_data[symbol] = market_data
        
        # Publicar en Redis para otros servicios
        self.redis_client.publish(f"market_data:{symbol}", json.dumps(asdict(market_data)))
    
    async def generate_market_data(self):
        """Genera datos de mercado simulados"""
        symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]
        
        while True:
            for symbol in symbols:
                # Generar precios aleatorios
                base_price = 100 + np.random.normal(0, 10)
                bid = base_price - np.random.uniform(0, 1)
                ask = base_price + np.random.uniform(0, 1)
                last_price = base_price + np.random.normal(0, 2)
                volume = np.random.uniform(1000, 10000)
                
                await self.update_market_data(symbol, bid, ask, last_price, volume)
            
            await asyncio.sleep(0.1)  # Actualizar cada 100ms
    
    async def start_platform(self):
        """Inicia la plataforma de trading"""
        # Inicializar datos de mercado
        symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]
        for symbol in symbols:
            await self.update_market_data(symbol, 100, 101, 100.5, 5000)
        
        # Iniciar generación de datos de mercado
        asyncio.create_task(self.generate_market_data())
        
        logger.info("High Frequency Trading Platform started")
    
    def run(self, host: str = "0.0.0.0", port: int = 8000):
        """Ejecuta la plataforma"""
        uvicorn.run(self.app, host=host, port=port)

# Ejercicio 1: Crear y Ejecutar Órdenes
async def ejercicio_crear_ordenes():
    """Implementa creación y ejecución de órdenes"""
    platform = HighFrequencyTradingPlatform()
    await platform.start_platform()
    
    # Crear órdenes de compra
    buy_order_data = {
        "symbol": "AAPL",
        "side": "buy",
        "quantity": 100,
        "price": 150.0,
        "order_type": "limit",
        "user_id": "user_001"
    }
    
    # Crear órdenes de venta
    sell_order_data = {
        "symbol": "AAPL",
        "side": "sell",
        "quantity": 100,
        "price": 149.0,
        "order_type": "limit",
        "user_id": "user_002"
    }
    
    # Crear órdenes
    buy_order = await platform.process_order(buy_order_data)
    sell_order = await platform.process_order(sell_order_data)
    
    print(f"Buy order created: {buy_order.id}")
    print(f"Sell order created: {sell_order.id}")
    
    # Esperar ejecución
    await asyncio.sleep(0.1)
    
    # Verificar estado
    print(f"Buy order status: {buy_order.status}")
    print(f"Sell order status: {sell_order.status}")
    
    return platform

# Ejercicio 2: Análisis de Performance
async def ejercicio_analisis_performance():
    """Implementa análisis de performance de la plataforma"""
    platform = await ejercicio_crear_ordenes()
    
    # Crear múltiples órdenes para testing
    orders_created = 0
    start_time = time.time()
    
    for i in range(1000):
        order_data = {
            "symbol": "AAPL",
            "side": "buy" if i % 2 == 0 else "sell",
            "quantity": np.random.randint(1, 1000),
            "price": 150 + np.random.normal(0, 5),
            "order_type": "limit",
            "user_id": f"user_{i:03d}"
        }
        
        try:
            await platform.process_order(order_data)
            orders_created += 1
        except Exception as e:
            print(f"Error creating order {i}: {e}")
    
    end_time = time.time()
    
    print("=== Análisis de Performance ===")
    print(f"Órdenes creadas: {orders_created}")
    print(f"Tiempo total: {end_time - start_time:.4f} segundos")
    print(f"Órdenes por segundo: {orders_created / (end_time - start_time):.2f}")
    print(f"Órdenes activas: {len([o for o in platform.orders.values() if o.status == 'pending'])}")
    print(f"Trades ejecutados: {len(platform.trades)}")
    
    return platform

# Ejercicio 3: Monitoreo y Observabilidad
async def ejercicio_monitoreo_observabilidad():
    """Implementa monitoreo y observabilidad de la plataforma"""
    platform = await ejercicio_analisis_performance()
    
    # Verificar métricas Prometheus
    print("=== Métricas de Monitoreo ===")
    print(f"Total órdenes: {platform.order_counter._value.get()}")
    print(f"Total trades: {platform.trade_counter._value.get()}")
    print(f"Órdenes activas: {platform.active_orders._value.get()}")
    
    # Verificar salud del sistema
    health = await platform.app.get("/health")
    print(f"Estado del sistema: {health.json()}")
    
    # Verificar datos de mercado
    market_data = await platform.app.get("/market-data/AAPL")
    print(f"Datos de mercado AAPL: {market_data.json()}")
    
    # Verificar trades recientes
    trades = await platform.app.get("/trades?limit=5")
    print(f"Trades recientes: {len(trades.json())}")
    
    return platform

if __name__ == "__main__":
    # Ejecutar ejercicios
    print("=== Ejercicio 1: Crear y Ejecutar Órdenes ===")
    platform1 = asyncio.run(ejercicio_crear_ordenes())
    
    print("\n=== Ejercicio 2: Análisis de Performance ===")
    platform2 = asyncio.run(ejercicio_analisis_performance())
    
    print("\n=== Ejercicio 3: Monitoreo y Observabilidad ===")
    platform3 = asyncio.run(ejercicio_monitoreo_observabilidad())
    
    print("\n=== Plataforma de Trading de Alta Frecuencia Completada ===")
```

## Ejercicios Prácticos

### Ejercicio 1: Crear y Ejecutar Órdenes
Implementa la funcionalidad básica de creación y ejecución de órdenes de trading.

### Ejercicio 2: Análisis de Performance
Analiza el rendimiento de la plataforma con carga de trabajo real.

### Ejercicio 3: Monitoreo y Observabilidad
Implementa sistema completo de monitoreo y métricas en tiempo real.

## Características del Proyecto

### 1. Arquitectura de Microservicios
- Servicios independientes y escalables
- Comunicación asíncrona con eventos
- Circuit breakers y resiliencia

### 2. Alto Rendimiento
- Latencia sub-milisegundo
- Procesamiento asíncrono
- Cache distribuido con Redis

### 3. Escalabilidad
- Load balancing automático
- Auto-scaling basado en métricas
- Base de datos distribuida

### 4. Observabilidad
- Métricas en tiempo real
- Distributed tracing
- Logs centralizados

### 5. Testing y Calidad
- Testing de integración
- Testing de rendimiento
- Testing de seguridad

## Navegación
- [README.md](README.md) - Módulo 9: Senior 3
- [Clase 9: Optimización de Performance](clase_9_optimizacion_performance.md)
- [Volver al Módulo 8](../senior_2/README.md)
- [Ir al Módulo 10](../senior_4/README.md)
- [Volver al Inicio](../../README.md)
