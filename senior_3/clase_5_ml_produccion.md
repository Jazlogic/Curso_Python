# Clase 5: Machine Learning en Producción

## Descripción de la Clase

En esta clase exploraremos el despliegue y mantenimiento de modelos de Machine Learning en entornos de producción críticos, incluyendo MLOps avanzado, model serving, feature stores, experiment tracking y monitoreo de modelos en producción.

## Objetivos de Aprendizaje

- Implementar MLOps avanzado para producción
- Crear sistemas de model serving robustos
- Implementar feature stores y experiment tracking
- Monitorear modelos en producción

## Contenido Teórico

### 1. MLOps Avanzado

#### Pipeline de MLOps
- **Data Pipeline**: Ingesta, limpieza y validación de datos
- **Training Pipeline**: Entrenamiento automatizado y versionado
- **Deployment Pipeline**: Despliegue continuo de modelos
- **Monitoring Pipeline**: Monitoreo de rendimiento y drift

#### Versionado y Reproducibilidad
- **Model Versioning**: Control de versiones de modelos
- **Data Versioning**: Control de versiones de datos
- **Experiment Tracking**: Seguimiento de experimentos
- **Reproducibility**: Garantizar reproducibilidad

### 2. Model Serving

#### Arquitecturas de Serving
- **REST API**: APIs REST para inferencia
- **gRPC**: Comunicación de alto rendimiento
- **Batch Serving**: Procesamiento por lotes
- **Real-time Serving**: Inferencia en tiempo real

#### Optimizaciones
- **Model Optimization**: Cuantización y pruning
- **Caching**: Cache de predicciones
- **Load Balancing**: Distribución de carga
- **Auto-scaling**: Escalado automático

### 3. Feature Stores

#### Componentes
- **Feature Registry**: Registro de features
- **Feature Serving**: Servicio de features
- **Feature Monitoring**: Monitoreo de features
- **Feature Lineage**: Linaje de features

#### Tipos de Features
- **Online Features**: Features en tiempo real
- **Offline Features**: Features por lotes
- **Derived Features**: Features derivadas
- **Embedding Features**: Features de embeddings

## Implementación Práctica

### Patrón 1: Pipeline de MLOps Avanzado

```python
import mlflow
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import time
from typing import Dict, Any, List, Optional

class MLOpsPipeline:
    """Pipeline completo de MLOps para producción"""
    
    def __init__(self):
        self.experiment_name = "production_ml_pipeline"
        self.model_registry = {}
        self.feature_store = {}
        self.monitoring_data = []
        
    def setup_mlflow(self):
        """Configura MLflow para experiment tracking"""
        mlflow.set_experiment(self.experiment_name)
        
    def run_data_pipeline(self, raw_data: pd.DataFrame) -> pd.DataFrame:
        """Pipeline de datos: limpieza y preparación"""
        with mlflow.start_run(nested=True):
            mlflow.log_param("data_shape", raw_data.shape)
            
            # Limpieza de datos
            cleaned_data = raw_data.dropna()
            cleaned_data = cleaned_data.drop_duplicates()
            
            # Feature engineering
            cleaned_data['feature_1'] = cleaned_data['feature_1'].fillna(0)
            cleaned_data['feature_2'] = cleaned_data['feature_2'].fillna(0)
            
            mlflow.log_param("cleaned_data_shape", cleaned_data.shape)
            mlflow.log_metric("data_quality_score", 0.95)
            
            return cleaned_data
            
    def run_training_pipeline(self, data: pd.DataFrame, target_col: str) -> Dict[str, Any]:
        """Pipeline de entrenamiento: entrenamiento y evaluación"""
        with mlflow.start_run(nested=True):
            # Preparar datos
            X = data.drop(columns=[target_col])
            y = data[target_col]
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
            
            # Entrenar modelo
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)
            
            # Evaluar modelo
            y_pred = model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Logging de métricas
            mlflow.log_param("model_type", "RandomForest")
            mlflow.log_param("n_estimators", 100)
            mlflow.log_metric("accuracy", accuracy)
            mlflow.log_metric("training_samples", len(X_train))
            mlflow.log_metric("test_samples", len(X_test))
            
            # Guardar modelo
            model_path = f"models/model_{int(time.time())}.pkl"
            joblib.dump(model, model_path)
            mlflow.log_artifact(model_path)
            
            return {
                'model': model,
                'accuracy': accuracy,
                'model_path': model_path,
                'feature_importance': dict(zip(X.columns, model.feature_importances_))
            }
            
    def run_deployment_pipeline(self, model_info: Dict[str, Any]) -> str:
        """Pipeline de despliegue: despliegue del modelo"""
        with mlflow.start_run(nested=True):
            model_id = f"model_{int(time.time())}"
            
            # Registrar modelo
            self.model_registry[model_id] = {
                'model_path': model_info['model_path'],
                'accuracy': model_info['accuracy'],
                'deployment_time': time.time(),
                'status': 'deployed',
                'version': '1.0.0'
            }
            
            # Logging de despliegue
            mlflow.log_param("model_id", model_id)
            mlflow.log_param("deployment_status", "success")
            mlflow.log_metric("deployment_time", time.time())
            
            print(f"Model {model_id} deployed successfully")
            return model_id
            
    def run_monitoring_pipeline(self, model_id: str, new_data: pd.DataFrame) -> Dict[str, Any]:
        """Pipeline de monitoreo: monitoreo de rendimiento"""
        with mlflow.start_run(nested=True):
            # Cargar modelo
            model_info = self.model_registry[model_id]
            model = joblib.load(model_info['model_path'])
            
            # Hacer predicciones
            predictions = model.predict(new_data)
            
            # Calcular métricas de monitoreo
            monitoring_metrics = {
                'model_id': model_id,
                'timestamp': time.time(),
                'predictions_count': len(predictions),
                'prediction_distribution': np.bincount(predictions).tolist(),
                'data_drift_score': self.calculate_drift_score(new_data),
                'model_performance': self.assess_model_performance(model, new_data)
            }
            
            # Almacenar métricas
            self.monitoring_data.append(monitoring_metrics)
            
            # Logging de monitoreo
            mlflow.log_metrics(monitoring_metrics)
            
            return monitoring_metrics
            
    def calculate_drift_score(self, data: pd.DataFrame) -> float:
        """Calcula score de drift de datos"""
        # Implementación simplificada
        return np.random.random()
        
    def assess_model_performance(self, model, data: pd.DataFrame) -> Dict[str, float]:
        """Evalúa rendimiento del modelo"""
        # Implementación simplificada
        return {
            'confidence_score': np.random.random(),
            'reliability_score': np.random.random()
        }
        
    def get_model_performance_history(self, model_id: str) -> List[Dict[str, Any]]:
        """Obtiene historial de rendimiento de un modelo"""
        return [m for m in self.monitoring_data if m['model_id'] == model_id]
```

### Patrón 2: Model Serving Avanzado

```python
from fastapi import FastAPI, HTTPException
import uvicorn
import asyncio
import numpy as np
from typing import List, Dict, Any
import time

class ModelServer:
    """Servidor de modelos avanzado para producción"""
    
    def __init__(self):
        self.app = FastAPI(title="Advanced Model Server")
        self.models = {}
        self.model_cache = {}
        self.request_queue = []
        self.setup_routes()
        
    def setup_routes(self):
        """Configura las rutas de la API"""
        
        @self.app.post("/predict/{model_id}")
        async def predict(model_id: str, data: Dict[str, Any]):
            """Endpoint de predicción"""
            if model_id not in self.models:
                raise HTTPException(status_code=404, detail="Model not found")
                
            try:
                # Verificar cache
                cache_key = f"{model_id}_{hash(str(data))}"
                if cache_key in self.model_cache:
                    return {
                        "prediction": self.model_cache[cache_key],
                        "cached": True,
                        "timestamp": time.time()
                    }
                
                # Hacer predicción
                prediction = await self.make_prediction(model_id, data)
                
                # Cachear resultado
                self.model_cache[cache_key] = prediction
                
                return {
                    "prediction": prediction,
                    "cached": False,
                    "timestamp": time.time()
                }
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
                
        @self.app.post("/batch_predict/{model_id}")
        async def batch_predict(model_id: str, data_list: List[Dict[str, Any]]):
            """Endpoint de predicción por lotes"""
            if model_id not in self.models:
                raise HTTPException(status_code=404, detail="Model not found")
                
            try:
                predictions = []
                for data in data_list:
                    pred = await self.make_prediction(model_id, data)
                    predictions.append(pred)
                    
                return {
                    "predictions": predictions,
                    "batch_size": len(data_list),
                    "timestamp": time.time()
                }
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
                
        @self.app.get("/models")
        async def list_models():
            """Lista modelos disponibles"""
            return {
                "models": list(self.models.keys()),
                "total_models": len(self.models)
            }
            
        @self.app.get("/model/{model_id}/status")
        async def model_status(model_id: str):
            """Estado de un modelo específico"""
            if model_id not in self.models:
                raise HTTPException(status_code=404, detail="Model not found")
                
            model_info = self.models[model_id]
            return {
                "model_id": model_id,
                "status": model_info['status'],
                "version": model_info['version'],
                "deployment_time": model_info['deployment_time'],
                "total_predictions": model_info.get('total_predictions', 0)
            }
            
    def register_model(self, model_id: str, model_path: str, version: str = "1.0.0"):
        """Registra un nuevo modelo"""
        self.models[model_id] = {
            'id': model_id,
            'path': model_path,
            'version': version,
            'status': 'active',
            'deployment_time': time.time(),
            'total_predictions': 0
        }
        print(f"Model {model_id} registered successfully")
        
    async def make_prediction(self, model_id: str, data: Dict[str, Any]) -> Any:
        """Hace una predicción usando el modelo especificado"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model_info = self.models[model_id]
        
        # Simular predicción (en producción se cargaría el modelo real)
        prediction = self.simulate_prediction(data)
        
        # Actualizar estadísticas
        model_info['total_predictions'] += 1
        
        return prediction
        
    def simulate_prediction(self, data: Dict[str, Any]) -> Any:
        """Simula una predicción (reemplazar con modelo real)"""
        # Simulación simple
        features = list(data.values())
        if isinstance(features[0], (int, float)):
            return np.random.choice([0, 1], p=[0.3, 0.7])
        else:
            return "prediction_result"
            
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas de rendimiento del servidor"""
        total_requests = sum(m.get('total_predictions', 0) for m in self.models.values())
        cache_hits = len(self.model_cache)
        
        return {
            "total_models": len(self.models),
            "total_requests": total_requests,
            "cache_hits": cache_hits,
            "cache_size": len(self.model_cache)
        }
        
    def run(self, host: str = "0.0.0.0", port: int = 8000):
        """Ejecuta el servidor de modelos"""
        uvicorn.run(self.app, host=host, port=port)
```

### Patrón 3: Feature Store Avanzado

```python
class FeatureStore:
    """Feature store avanzado para ML en producción"""
    
    def __init__(self):
        self.features = {}
        self.feature_registry = {}
        self.feature_serving = {}
        self.feature_lineage = {}
        
    def register_feature(self, feature_name: str, feature_config: Dict[str, Any]):
        """Registra una nueva feature"""
        feature_id = f"feature_{feature_name}_{int(time.time())}"
        
        self.feature_registry[feature_id] = {
            'id': feature_id,
            'name': feature_name,
            'config': feature_config,
            'status': 'active',
            'created_at': time.time(),
            'version': '1.0.0'
        }
        
        # Inicializar almacenamiento de features
        self.features[feature_name] = {
            'online': {},
            'offline': {},
            'derived': {},
            'embeddings': {}
        }
        
        print(f"Feature {feature_name} registered successfully")
        
    def store_online_feature(self, feature_name: str, entity_id: str, 
                           feature_value: Any, timestamp: float = None):
        """Almacena feature online (tiempo real)"""
        if feature_name not in self.features:
            raise ValueError(f"Feature {feature_name} not registered")
            
        if timestamp is None:
            timestamp = time.time()
            
        self.features[feature_name]['online'][entity_id] = {
            'value': feature_value,
            'timestamp': timestamp,
            'type': 'online'
        }
        
        # Actualizar linaje
        self.update_feature_lineage(feature_name, entity_id, 'online', timestamp)
        
    def store_offline_feature(self, feature_name: str, entity_id: str, 
                            feature_value: Any, batch_id: str):
        """Almacena feature offline (por lotes)"""
        if feature_name not in self.features:
            raise ValueError(f"Feature {feature_name} not registered")
            
        self.features[feature_name]['offline'][entity_id] = {
            'value': feature_value,
            'batch_id': batch_id,
            'timestamp': time.time(),
            'type': 'offline'
        }
        
        # Actualizar linaje
        self.update_feature_lineage(feature_name, entity_id, 'offline', batch_id)
        
    def create_derived_feature(self, feature_name: str, base_features: List[str], 
                              transformation_func):
        """Crea feature derivada"""
        if feature_name not in self.features:
            raise ValueError(f"Feature {feature_name} not registered")
            
        # Aplicar transformación a features base
        for entity_id in self.get_common_entities(base_features):
            base_values = []
            for base_feature in base_features:
                value = self.get_feature_value(base_feature, entity_id)
                if value is not None:
                    base_values.append(value)
                    
            if len(base_values) == len(base_features):
                derived_value = transformation_func(base_values)
                self.features[feature_name]['derived'][entity_id] = {
                    'value': derived_value,
                    'base_features': base_features,
                    'timestamp': time.time(),
                    'type': 'derived'
                }
                
    def get_feature_value(self, feature_name: str, entity_id: str, 
                         feature_type: str = 'auto') -> Optional[Any]:
        """Obtiene valor de una feature"""
        if feature_name not in self.features:
            return None
            
        if feature_type == 'auto':
            # Intentar online primero, luego offline
            if entity_id in self.features[feature_name]['online']:
                return self.features[feature_name]['online'][entity_id]['value']
            elif entity_id in self.features[feature_name]['offline']:
                return self.features[feature_name]['offline'][entity_id]['value']
            elif entity_id in self.features[feature_name]['derived']:
                return self.features[feature_name]['derived'][entity_id]['value']
        else:
            if entity_id in self.features[feature_name][feature_type]:
                return self.features[feature_name][feature_type][entity_id]['value']
                
        return None
        
    def get_feature_vector(self, entity_id: str, feature_names: List[str]) -> Dict[str, Any]:
        """Obtiene vector de features para una entidad"""
        feature_vector = {}
        
        for feature_name in feature_names:
            value = self.get_feature_value(feature_name, entity_id)
            if value is not None:
                feature_vector[feature_name] = value
                
        return feature_vector
        
    def get_common_entities(self, feature_names: List[str]) -> List[str]:
        """Obtiene entidades que tienen todas las features especificadas"""
        if not feature_names:
            return []
            
        # Obtener entidades de la primera feature
        first_feature = feature_names[0]
        if first_feature not in self.features:
            return []
            
        common_entities = set()
        
        # Intersectar entidades de todas las features
        for feature_name in feature_names:
            if feature_name in self.features:
                feature_entities = set()
                for feature_type in ['online', 'offline', 'derived']:
                    feature_entities.update(self.features[feature_name][feature_type].keys())
                    
                if not common_entities:
                    common_entities = feature_entities
                else:
                    common_entities = common_entities.intersection(feature_entities)
                    
        return list(common_entities)
        
    def update_feature_lineage(self, feature_name: str, entity_id: str, 
                              feature_type: str, source: Any):
        """Actualiza linaje de features"""
        if feature_name not in self.feature_lineage:
            self.feature_lineage[feature_name] = {}
            
        self.feature_lineage[feature_name][entity_id] = {
            'feature_type': feature_type,
            'source': source,
            'updated_at': time.time()
        }
        
    def get_feature_lineage(self, feature_name: str, entity_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene linaje de una feature específica"""
        if feature_name in self.feature_lineage:
            return self.feature_lineage[feature_name].get(entity_id)
        return None
        
    def get_feature_stats(self, feature_name: str) -> Dict[str, Any]:
        """Obtiene estadísticas de una feature"""
        if feature_name not in self.features:
            return {}
            
        stats = {}
        for feature_type in ['online', 'offline', 'derived', 'embeddings']:
            feature_data = self.features[feature_name][feature_type]
            stats[feature_type] = {
                'count': len(feature_data),
                'entities': list(feature_data.keys())
            }
            
        return stats
```

### Patrón 4: Sistema Integrado de ML en Producción

```python
class ProductionMLSystem:
    """Sistema completo de ML en producción"""
    
    def __init__(self):
        self.mlops_pipeline = MLOpsPipeline()
        self.model_server = ModelServer()
        self.feature_store = FeatureStore()
        self.setup_system()
        
    def setup_system(self):
        """Configura el sistema completo"""
        # Configurar MLflow
        self.mlops_pipeline.setup_mlflow()
        
        # Configurar feature store
        self.setup_feature_store()
        
        print("Production ML System initialized successfully")
        
    def setup_feature_store(self):
        """Configura el feature store con features básicas"""
        # Registrar features básicas
        basic_features = ['user_age', 'user_income', 'user_location', 'transaction_amount']
        
        for feature in basic_features:
            self.feature_store.register_feature(feature, {
                'type': 'numeric',
                'description': f'Basic {feature}',
                'update_frequency': 'real_time'
            })
            
    def run_complete_ml_pipeline(self, raw_data: pd.DataFrame) -> str:
        """Ejecuta el pipeline completo de ML"""
        print("Starting complete ML pipeline...")
        
        # 1. Pipeline de datos
        print("Running data pipeline...")
        cleaned_data = self.mlops_pipeline.run_data_pipeline(raw_data)
        
        # 2. Pipeline de entrenamiento
        print("Running training pipeline...")
        training_result = self.mlops_pipeline.run_training_pipeline(cleaned_data, 'target')
        
        # 3. Pipeline de despliegue
        print("Running deployment pipeline...")
        model_id = self.mlops_pipeline.run_deployment_pipeline(training_result)
        
        # 4. Registrar modelo en el servidor
        self.model_server.register_model(model_id, training_result['model_path'])
        
        print(f"Complete ML pipeline finished. Model {model_id} deployed.")
        return model_id
        
    def serve_model_predictions(self, model_id: str, feature_data: Dict[str, Any]) -> Any:
        """Sirve predicciones del modelo"""
        # Obtener features del feature store
        entity_id = feature_data.get('entity_id', 'default')
        feature_names = list(feature_data.keys())
        
        # Construir vector de features
        feature_vector = self.feature_store.get_feature_vector(entity_id, feature_names)
        
        # Hacer predicción
        prediction = self.model_server.make_prediction(model_id, feature_vector)
        
        return prediction
        
    def monitor_model_performance(self, model_id: str, new_data: pd.DataFrame) -> Dict[str, Any]:
        """Monitorea rendimiento del modelo"""
        monitoring_result = self.mlops_pipeline.run_monitoring_pipeline(model_id, new_data)
        
        # Almacenar features de monitoreo
        for _, row in new_data.iterrows():
            entity_id = str(row.get('id', 'unknown'))
            for col in new_data.columns:
                if col != 'id':
                    self.feature_store.store_online_feature(col, entity_id, row[col])
                    
        return monitoring_result
        
    def get_system_status(self) -> Dict[str, Any]:
        """Obtiene estado del sistema completo"""
        return {
            'mlops_pipeline': {
                'experiment_name': self.mlops_pipeline.experiment_name,
                'registered_models': len(self.mlops_pipeline.model_registry)
            },
            'model_server': {
                'registered_models': len(self.model_server.models),
                'performance_metrics': self.model_server.get_performance_metrics()
            },
            'feature_store': {
                'registered_features': len(self.feature_store.feature_registry),
                'feature_types': list(self.feature_store.features.keys())
            }
        }
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de A/B Testing para Modelos

```python
# ejercicio_ab_testing.py
"""
Ejercicio: Implementar un sistema de A/B testing para modelos con:
- Routing inteligente de tráfico
- Métricas de rendimiento comparativo
- Detección automática de mejoras
- Rollback automático
"""

class ABTestingSystem:
    """Sistema de A/B testing para modelos ML"""
    
    def __init__(self):
        self.experiments = {}
        self.traffic_routing = {}
        self.performance_metrics = {}
        
    def create_experiment(self, experiment_name: str, model_a: str, model_b: str, 
                         traffic_split: float = 0.5):
        """Crea un experimento de A/B testing"""
        experiment_id = f"exp_{experiment_name}_{int(time.time())}"
        
        self.experiments[experiment_id] = {
            'id': experiment_id,
            'name': experiment_name,
            'model_a': model_a,
            'model_b': model_b,
            'traffic_split': traffic_split,
            'status': 'active',
            'created_at': time.time(),
            'metrics': {'model_a': [], 'model_b': []}
        }
        
        print(f"Experiment {experiment_name} created successfully")
        return experiment_id
        
    def route_traffic(self, experiment_id: str, request_id: str) -> str:
        """Rutea tráfico entre modelos A y B"""
        if experiment_id not in self.experiments:
            raise ValueError(f"Experiment {experiment_id} not found")
            
        experiment = self.experiments[experiment_id]
        
        # Decidir qué modelo usar basado en el split de tráfico
        if hash(request_id) % 100 < experiment['traffic_split'] * 100:
            return experiment['model_a']
        else:
            return experiment['model_b']
            
    def record_metric(self, experiment_id: str, model_id: str, metric: str, value: float):
        """Registra métrica de rendimiento"""
        if experiment_id not in self.experiments:
            return
            
        experiment = self.experiments[experiment_id]
        
        # Determinar si es modelo A o B
        model_type = None
        if model_id == experiment['model_a']:
            model_type = 'model_a'
        elif model_id == experiment['model_b']:
            model_type = 'model_b'
            
        if model_type:
            experiment['metrics'][model_type].append({
                'metric': metric,
                'value': value,
                'timestamp': time.time()
            })
            
    def analyze_experiment(self, experiment_id: str) -> Dict[str, Any]:
        """Analiza resultados del experimento"""
        if experiment_id not in self.experiments:
            return {}
            
        experiment = self.experiments[experiment_id]
        
        # Calcular métricas agregadas
        analysis = {}
        for model_type in ['model_a', 'model_b']:
            metrics = experiment['metrics'][model_type]
            if metrics:
                values = [m['value'] for m in metrics]
                analysis[model_type] = {
                    'count': len(values),
                    'mean': np.mean(values),
                    'std': np.std(values),
                    'min': np.min(values),
                    'max': np.max(values)
                }
                
        return analysis
```

### Ejercicio 2: Sistema de Monitoreo de Drift

```python
# ejercicio_drift_monitoring.py
"""
Ejercicio: Implementar un sistema de monitoreo de drift con:
- Detección de data drift
- Detección de concept drift
- Alertas automáticas
- Estrategias de mitigación
"""

class DriftMonitoringSystem:
    """Sistema de monitoreo de drift para ML"""
    
    def __init__(self):
        self.drift_detectors = {}
        self.alert_system = {}
        self.mitigation_strategies = {}
        
    def add_drift_detector(self, detector_name: str, detector_type: str):
        """Añade un detector de drift"""
        detector_id = f"detector_{detector_name}_{int(time.time())}"
        
        self.drift_detectors[detector_id] = {
            'id': detector_id,
            'name': detector_name,
            'type': detector_type,
            'status': 'active',
            'drift_alerts': []
        }
        
        print(f"Drift detector {detector_name} added successfully")
        
    def detect_data_drift(self, reference_data: pd.DataFrame, 
                         current_data: pd.DataFrame) -> Dict[str, Any]:
        """Detecta drift en los datos"""
        drift_metrics = {}
        
        # Comparar distribuciones de features
        for column in reference_data.columns:
            if column in current_data.columns:
                ref_dist = reference_data[column].value_counts(normalize=True)
                curr_dist = current_data[column].value_counts(normalize=True)
                
                # Calcular distancia entre distribuciones (simplificado)
                drift_score = self.calculate_distribution_drift(ref_dist, curr_dist)
                drift_metrics[column] = drift_score
                
        return drift_metrics
        
    def detect_concept_drift(self, model_predictions: List[float], 
                           actual_labels: List[float]) -> float:
        """Detecta concept drift en el modelo"""
        if len(model_predictions) != len(actual_labels):
            return 0.0
            
        # Calcular accuracy en ventanas de tiempo
        window_size = min(100, len(model_predictions))
        recent_accuracy = self.calculate_accuracy(
            model_predictions[-window_size:], 
            actual_labels[-window_size:]
        )
        
        # Comparar con accuracy histórico (simplificado)
        historical_accuracy = 0.85  # Valor de ejemplo
        
        drift_score = abs(recent_accuracy - historical_accuracy)
        return drift_score
        
    def calculate_distribution_drift(self, ref_dist: pd.Series, 
                                   curr_dist: pd.Series) -> float:
        """Calcula drift entre distribuciones"""
        # Implementación simplificada
        common_keys = set(ref_dist.index) & set(curr_dist.index)
        
        if not common_keys:
            return 1.0
            
        drift_score = 0.0
        for key in common_keys:
            ref_val = ref_dist.get(key, 0)
            curr_val = curr_dist.get(key, 0)
            drift_score += abs(ref_val - curr_val)
            
        return drift_score / len(common_keys)
        
    def calculate_accuracy(self, predictions: List[float], 
                          labels: List[float]) -> float:
        """Calcula accuracy de predicciones"""
        if not predictions or not labels:
            return 0.0
            
        correct = sum(1 for p, l in zip(predictions, labels) if p == l)
        return correct / len(predictions)
        
    def trigger_drift_alert(self, detector_id: str, drift_type: str, 
                           drift_score: float, threshold: float = 0.1):
        """Dispara alerta de drift"""
        if drift_score > threshold:
            alert = {
                'detector_id': detector_id,
                'drift_type': drift_type,
                'drift_score': drift_score,
                'threshold': threshold,
                'timestamp': time.time(),
                'severity': 'high' if drift_score > 0.5 else 'medium'
            }
            
            if detector_id in self.drift_detectors:
                self.drift_detectors[detector_id]['drift_alerts'].append(alert)
                
            print(f"DRIFT ALERT: {drift_type} detected with score {drift_score}")
            
            # Ejecutar estrategia de mitigación
            self.execute_mitigation_strategy(drift_type, drift_score)
            
    def execute_mitigation_strategy(self, drift_type: str, drift_score: float):
        """Ejecuta estrategia de mitigación"""
        if drift_type == 'data_drift':
            if drift_score > 0.5:
                print("Executing data drift mitigation: Retraining model")
            else:
                print("Executing data drift mitigation: Feature monitoring")
                
        elif drift_type == 'concept_drift':
            if drift_score > 0.3:
                print("Executing concept drift mitigation: Model retraining")
            else:
                print("Executing concept drift mitigation: Adaptive learning")
```

## Resumen de la Clase

En esta clase hemos explorado:

1. **MLOps Avanzado**: Pipelines completos para ML en producción
2. **Model Serving**: Servidores de modelos robustos y escalables
3. **Feature Stores**: Almacenamiento y servicio de features
4. **Monitoreo**: Detección de drift y A/B testing

## Navegación

- **Anterior**: [Clase 4: Bases de Datos Distribuidas](clase_4_bases_datos_distribuidas.md)
- **Siguiente**: [Clase 6: Sistemas de Monitoreo y Observabilidad](clase_6_monitoreo_observabilidad.md)
- **Inicio**: [README Principal](../../README.md)

## Próximos Pasos

En la siguiente clase exploraremos sistemas de monitoreo y observabilidad, incluyendo distributed tracing avanzado, métricas personalizadas y alertas, centralized logging y análisis, y APM y performance monitoring.
