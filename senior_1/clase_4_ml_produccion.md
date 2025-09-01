# Clase 4: Machine Learning en Producción

## Objetivos de la Clase
- Implementar MLOps y pipelines de ML
- Crear sistemas de model serving
- Implementar feature stores
- Diseñar A/B testing para ML
- Crear sistemas de monitoreo de modelos

## 1. MLOps y Pipelines

### ML Pipeline Implementation
```python
# ml_production/mlops/pipeline.py
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import pandas as pd
import joblib
import mlflow
import logging

class MLPipeline:
    def __init__(self, experiment_name: str = "ml_pipeline"):
        self.experiment_name = experiment_name
        self.pipeline = None
        mlflow.set_experiment(experiment_name)
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def create_pipeline(self):
        self.pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', RandomForestClassifier(n_estimators=100, random_state=42))
        ])
        return self.pipeline
    
    def train_model(self, X_train: pd.DataFrame, y_train: pd.Series):
        with mlflow.start_run():
            mlflow.log_param("n_estimators", 100)
            mlflow.log_param("random_state", 42)
            
            self.pipeline.fit(X_train, y_train)
            mlflow.sklearn.log_model(self.pipeline, "model")
            
            train_score = self.pipeline.score(X_train, y_train)
            mlflow.log_metric("train_accuracy", train_score)
            
            self.logger.info(f"Model trained with accuracy: {train_score:.4f}")
    
    def evaluate_model(self, X_test: pd.DataFrame, y_test: pd.Series):
        with mlflow.start_run():
            test_score = self.pipeline.score(X_test, y_test)
            mlflow.log_metric("test_accuracy", test_score)
            
            y_pred = self.pipeline.predict(X_test)
            from sklearn.metrics import confusion_matrix
            cm = confusion_matrix(y_test, y_pred)
            mlflow.log_artifact("confusion_matrix.txt", str(cm))
            
            self.logger.info(f"Model test accuracy: {test_score:.4f}")
            return test_score
    
    def save_model(self, model_path: str):
        joblib.dump(self.pipeline, model_path)
        self.logger.info(f"Model saved to {model_path}")
    
    def load_model(self, model_path: str):
        self.pipeline = joblib.load(model_path)
        self.logger.info(f"Model loaded from {model_path}")
    
    def predict(self, data: pd.DataFrame):
        if self.pipeline is None:
            raise ValueError("Model not loaded or trained")
        return self.pipeline.predict(data)
    
    def predict_proba(self, data: pd.DataFrame):
        if self.pipeline is None:
            raise ValueError("Model not loaded or trained")
        return self.pipeline.predict_proba(data)
```

## 2. Model Serving

### FastAPI Model Server
```python
# ml_production/model_serving/model_server.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import joblib
import numpy as np
import pandas as pd
import time
from datetime import datetime

app = FastAPI(title="ML Model Server")

class PredictionRequest(BaseModel):
    features: List[float]
    feature_names: Optional[List[str]] = None

class PredictionResponse(BaseModel):
    prediction: int
    probability: float
    model_version: str
    timestamp: str

class ModelServer:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.model_info = None
        self.load_model()
    
    def load_model(self):
        try:
            self.model = joblib.load(self.model_path)
            self.model_info = {
                "model_name": "RandomForest",
                "version": "1.0.0",
                "accuracy": 0.85,
                "last_updated": datetime.now().isoformat(),
                "features": ["feature1", "feature2", "feature3", "feature4"]
            }
        except Exception as e:
            raise
    
    def predict(self, features: List[float]) -> Dict[str, Any]:
        try:
            features_array = np.array(features).reshape(1, -1)
            prediction = self.model.predict(features_array)[0]
            probability = self.model.predict_proba(features_array)[0].max()
            
            return {
                "prediction": int(prediction),
                "probability": float(probability),
                "model_version": self.model_info["version"],
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

model_server = ModelServer("model.pkl")

@app.get("/")
async def root():
    return {"message": "ML Model Server", "status": "running"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": model_server.model is not None,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    start_time = time.time()
    
    try:
        result = model_server.predict(request.features)
        result["processing_time"] = time.time() - start_time
        return PredictionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/batch")
async def predict_batch(requests: List[PredictionRequest]):
    start_time = time.time()
    results = []
    
    for i, request in enumerate(requests):
        try:
            result = model_server.predict(request.features)
            result["request_id"] = i
            results.append(result)
        except Exception as e:
            results.append({"error": str(e), "request_id": i})
    
    processing_time = time.time() - start_time
    
    return {
        "results": results,
        "total_requests": len(requests),
        "processing_time": processing_time
    }
```

## 3. Feature Store

### Feature Store Implementation
```python
# ml_production/feature_store/feature_store.py
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import redis
import json
from datetime import datetime, timedelta
import logging

class FeatureStore:
    def __init__(self, redis_host: str = 'localhost', redis_port: int = 6379):
        self.redis_client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
        self.logger = logging.getLogger(__name__)
    
    def store_features(self, entity_id: str, features: Dict[str, Any], ttl: int = 3600):
        try:
            feature_key = f"features:{entity_id}"
            feature_data = {
                "features": features,
                "timestamp": datetime.now().isoformat(),
                "ttl": ttl
            }
            
            self.redis_client.setex(
                feature_key,
                ttl,
                json.dumps(feature_data)
            )
            
            self.logger.info(f"Features stored for entity {entity_id}")
            return True
        except Exception as e:
            self.logger.error(f"Error storing features: {e}")
            return False
    
    def get_features(self, entity_id: str) -> Optional[Dict[str, Any]]:
        try:
            feature_key = f"features:{entity_id}"
            feature_data = self.redis_client.get(feature_key)
            
            if feature_data:
                data = json.loads(feature_data)
                return data["features"]
            else:
                self.logger.warning(f"No features found for entity {entity_id}")
                return None
        except Exception as e:
            self.logger.error(f"Error retrieving features: {e}")
            return None
    
    def get_features_batch(self, entity_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        results = {}
        
        for entity_id in entity_ids:
            features = self.get_features(entity_id)
            if features:
                results[entity_id] = features
        
        return results
    
    def delete_features(self, entity_id: str) -> bool:
        try:
            feature_key = f"features:{entity_id}"
            result = self.redis_client.delete(feature_key)
            
            if result:
                self.logger.info(f"Features deleted for entity {entity_id}")
                return True
            else:
                self.logger.warning(f"No features found to delete for entity {entity_id}")
                return False
        except Exception as e:
            self.logger.error(f"Error deleting features: {e}")
            return False
    
    def feature_exists(self, entity_id: str) -> bool:
        feature_key = f"features:{entity_id}"
        return self.redis_client.exists(feature_key) > 0

class FeatureEngineering:
    def __init__(self, feature_store: FeatureStore):
        self.feature_store = feature_store
        self.logger = logging.getLogger(__name__)
    
    def create_user_features(self, user_id: str, user_data: Dict[str, Any]) -> Dict[str, Any]:
        features = {
            "age": user_data.get("age", 0),
            "income": user_data.get("income", 0),
            "purchase_count": user_data.get("purchase_count", 0),
            "avg_purchase_value": user_data.get("avg_purchase_value", 0),
            "days_since_last_purchase": user_data.get("days_since_last_purchase", 0),
            "total_spent": user_data.get("total_spent", 0),
            "is_premium": int(user_data.get("is_premium", False)),
            "location_encoded": hash(user_data.get("location", "")) % 1000
        }
        
        # Features derivadas
        features["purchase_frequency"] = features["purchase_count"] / max(features["days_since_last_purchase"], 1)
        features["income_per_purchase"] = features["income"] / max(features["purchase_count"], 1)
        
        return features
    
    def create_product_features(self, product_id: str, product_data: Dict[str, Any]) -> Dict[str, Any]:
        features = {
            "price": product_data.get("price", 0),
            "category_encoded": hash(product_data.get("category", "")) % 100,
            "brand_encoded": hash(product_data.get("brand", "")) % 500,
            "stock_level": product_data.get("stock_level", 0),
            "avg_rating": product_data.get("avg_rating", 0),
            "review_count": product_data.get("review_count", 0),
            "days_since_launch": product_data.get("days_since_launch", 0),
            "is_on_sale": int(product_data.get("is_on_sale", False))
        }
        
        # Features derivadas
        features["price_per_rating"] = features["price"] / max(features["avg_rating"], 1)
        features["stock_ratio"] = features["stock_level"] / max(features["review_count"], 1)
        
        return features
    
    def store_user_features(self, user_id: str, user_data: Dict[str, Any]):
        features = self.create_user_features(user_id, user_data)
        return self.feature_store.store_features(user_id, features)
    
    def store_product_features(self, product_id: str, product_data: Dict[str, Any]):
        features = self.create_product_features(product_id, product_data)
        return self.feature_store.store_features(product_id, features)
```

## 4. A/B Testing para ML

### A/B Testing Implementation
```python
# ml_production/ab_testing/ab_testing.py
import random
import numpy as np
from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass

@dataclass
class ABTestConfig:
    test_name: str
    variant_a: str
    variant_b: str
    traffic_split: float = 0.5
    start_date: datetime = None
    end_date: datetime = None
    metrics: List[str] = None

class ABTesting:
    def __init__(self):
        self.tests: Dict[str, ABTestConfig] = {}
        self.results: Dict[str, List[Dict[str, Any]]] = {}
        self.logger = logging.getLogger(__name__)
    
    def create_test(self, config: ABTestConfig):
        self.tests[config.test_name] = config
        self.results[config.test_name] = []
        
        self.logger.info(f"AB test '{config.test_name}' created")
        return config.test_name
    
    def assign_variant(self, test_name: str, user_id: str) -> str:
        if test_name not in self.tests:
            raise ValueError(f"Test '{test_name}' not found")
        
        hash_value = hash(user_id) % 100
        split_point = self.tests[test_name].traffic_split * 100
        
        if hash_value < split_point:
            return self.tests[test_name].variant_a
        else:
            return self.tests[test_name].variant_b
    
    def record_event(self, test_name: str, user_id: str, variant: str, 
                    event_type: str, value: float = 1.0):
        if test_name not in self.tests:
            raise ValueError(f"Test '{test_name}' not found")
        
        event = {
            "test_name": test_name,
            "user_id": user_id,
            "variant": variant,
            "event_type": event_type,
            "value": value,
            "timestamp": datetime.now().isoformat()
        }
        
        self.results[test_name].append(event)
        self.logger.debug(f"Event recorded for test '{test_name}': {event_type}")
    
    def get_test_results(self, test_name: str) -> Dict[str, Any]:
        if test_name not in self.tests:
            raise ValueError(f"Test '{test_name}' not found")
        
        results = self.results[test_name]
        
        if not results:
            return {"error": "No results available"}
        
        variant_results = {}
        for event in results:
            variant = event["variant"]
            if variant not in variant_results:
                variant_results[variant] = []
            variant_results[variant].append(event)
        
        metrics = {}
        for variant, events in variant_results.items():
            metrics[variant] = {
                "total_events": len(events),
                "unique_users": len(set(e["user_id"] for e in events)),
                "avg_value": np.mean([e["value"] for e in events]),
                "total_value": sum(e["value"] for e in events)
            }
        
        return {
            "test_name": test_name,
            "variants": metrics,
            "total_events": len(results),
            "start_date": self.tests[test_name].start_date,
            "end_date": self.tests[test_name].end_date
        }
    
    def calculate_statistical_significance(self, test_name: str, metric: str = "avg_value") -> Dict[str, Any]:
        results = self.get_test_results(test_name)
        
        if "error" in results:
            return {"error": "No results available"}
        
        variants = list(results["variants"].keys())
        if len(variants) != 2:
            return {"error": "Need exactly 2 variants for statistical test"}
        
        variant_a_data = []
        variant_b_data = []
        
        for event in self.results[test_name]:
            if event["variant"] == variants[0]:
                variant_a_data.append(event["value"])
            else:
                variant_b_data.append(event["value"])
        
        if not variant_a_data or not variant_b_data:
            return {"error": "Insufficient data for statistical test"}
        
        from scipy import stats
        t_stat, p_value = stats.ttest_ind(variant_a_data, variant_b_data)
        
        return {
            "test_name": test_name,
            "metric": metric,
            "t_statistic": t_stat,
            "p_value": p_value,
            "significant": p_value < 0.05,
            "variant_a_mean": np.mean(variant_a_data),
            "variant_b_mean": np.mean(variant_b_data),
            "variant_a_std": np.std(variant_a_data),
            "variant_b_std": np.std(variant_b_data)
        }

class ModelABTesting(ABTesting):
    def __init__(self):
        super().__init__()
        self.models: Dict[str, Any] = {}
    
    def register_model(self, model_name: str, model: Any, variant: str):
        key = f"{model_name}_{variant}"
        self.models[key] = model
        self.logger.info(f"Model registered: {key}")
    
    def get_model_prediction(self, test_name: str, user_id: str, features: List[float]) -> Dict[str, Any]:
        variant = self.assign_variant(test_name, user_id)
        model_key = f"{test_name}_{variant}"
        
        if model_key not in self.models:
            raise ValueError(f"Model not found for variant {variant}")
        
        model = self.models[model_key]
        
        prediction = model.predict([features])[0]
        probability = model.predict_proba([features])[0].max()
        
        self.record_event(test_name, user_id, variant, "prediction", probability)
        
        return {
            "prediction": prediction,
            "probability": probability,
            "variant": variant,
            "model_key": model_key
        }
    
    def compare_models(self, test_name: str) -> Dict[str, Any]:
        results = self.get_test_results(test_name)
        
        if "error" in results:
            return results
        
        performance_metrics = {}
        for variant, data in results["variants"].items():
            performance_metrics[variant] = {
                "accuracy": data["avg_value"],
                "total_predictions": data["total_events"],
                "unique_users": data["unique_users"]
            }
        
        significance = self.calculate_statistical_significance(test_name)
        
        return {
            "test_name": test_name,
            "performance_metrics": performance_metrics,
            "statistical_significance": significance,
            "recommendation": self._get_recommendation(performance_metrics, significance)
        }
    
    def _get_recommendation(self, performance_metrics: Dict, significance: Dict) -> str:
        if "error" in significance:
            return "Insufficient data for recommendation"
        
        if not significance["significant"]:
            return "No significant difference between variants"
        
        variants = list(performance_metrics.keys())
        if performance_metrics[variants[0]]["accuracy"] > performance_metrics[variants[1]]["accuracy"]:
            return f"Recommend variant {variants[0]}"
        else:
            return f"Recommend variant {variants[1]}"
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Pipeline de ML Completo
```python
# ejercicio_ml_pipeline.py
import pandas as pd
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import mlflow
import logging

class CompleteMLPipeline:
    def __init__(self):
        self.model = None
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        mlflow.set_experiment("complete_ml_pipeline")
    
    def generate_data(self, n_samples: int = 1000, n_features: int = 10):
        X, y = make_classification(
            n_samples=n_samples,
            n_features=n_features,
            n_informative=8,
            n_redundant=2,
            random_state=42
        )
        
        feature_names = [f"feature_{i}" for i in range(n_features)]
        df = pd.DataFrame(X, columns=feature_names)
        df['target'] = y
        
        self.logger.info(f"Generated dataset with {n_samples} samples and {n_features} features")
        return df
    
    def prepare_data(self, data: pd.DataFrame):
        X = data.drop('target', axis=1)
        y = data['target']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        self.logger.info(f"Data split: {X_train.shape[0]} train, {X_test.shape[0]} test")
        return X_train, X_test, y_train, y_test
    
    def train_model(self, X_train: pd.DataFrame, y_train: pd.Series):
        with mlflow.start_run():
            mlflow.log_param("n_estimators", 100)
            mlflow.log_param("max_depth", 10)
            mlflow.log_param("random_state", 42)
            
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            
            self.model.fit(X_train, y_train)
            mlflow.sklearn.log_model(self.model, "random_forest_model")
            
            train_score = self.model.score(X_train, y_train)
            mlflow.log_metric("train_accuracy", train_score)
            
            self.logger.info(f"Model trained with accuracy: {train_score:.4f}")
    
    def evaluate_model(self, X_test: pd.DataFrame, y_test: pd.Series):
        with mlflow.start_run():
            test_score = self.model.score(X_test, y_test)
            mlflow.log_metric("test_accuracy", test_score)
            
            y_pred = self.model.predict(X_test)
            report = classification_report(y_test, y_pred, output_dict=True)
            
            mlflow.log_metric("precision", report['weighted avg']['precision'])
            mlflow.log_metric("recall", report['weighted avg']['recall'])
            mlflow.log_metric("f1_score", report['weighted avg']['f1-score'])
            
            self.logger.info(f"Model test accuracy: {test_score:.4f}")
            self.logger.info(f"Precision: {report['weighted avg']['precision']:.4f}")
            self.logger.info(f"Recall: {report['weighted avg']['recall']:.4f}")
            
            return test_score, report
    
    def save_model(self, model_path: str):
        joblib.dump(self.model, model_path)
        self.logger.info(f"Model saved to {model_path}")
    
    def load_model(self, model_path: str):
        self.model = joblib.load(model_path)
        self.logger.info(f"Model loaded from {model_path}")
    
    def predict(self, data: pd.DataFrame):
        if self.model is None:
            raise ValueError("Model not loaded or trained")
        return self.model.predict(data)
    
    def predict_proba(self, data: pd.DataFrame):
        if self.model is None:
            raise ValueError("Model not loaded or trained")
        return self.model.predict_proba(data)

def main():
    pipeline = CompleteMLPipeline()
    
    data = pipeline.generate_data(n_samples=1000, n_features=10)
    X_train, X_test, y_train, y_test = pipeline.prepare_data(data)
    
    pipeline.train_model(X_train, y_train)
    test_score, report = pipeline.evaluate_model(X_test, y_test)
    
    pipeline.save_model("model.pkl")
    
    sample_data = X_test.head(5)
    predictions = pipeline.predict(sample_data)
    probabilities = pipeline.predict_proba(sample_data)
    
    print(f"\nSample predictions:")
    for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
        print(f"Sample {i+1}: Prediction={pred}, Probability={prob.max():.4f}")

if __name__ == "__main__":
    main()
```

### Ejercicio 2: A/B Testing para Modelos
```python
# ejercicio_ab_testing.py
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.datasets import make_classification
import random
import time
from datetime import datetime

class ModelABTestingDemo:
    def __init__(self):
        self.ab_testing = ModelABTesting()
        self.models = {}
        self.test_data = None
        self.setup_models()
    
    def setup_models(self):
        X, y = make_classification(n_samples=1000, n_features=10, random_state=42)
        
        rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
        lr_model = LogisticRegression(random_state=42)
        
        rf_model.fit(X, y)
        lr_model.fit(X, y)
        
        self.models["random_forest"] = rf_model
        self.models["logistic_regression"] = lr_model
        self.test_data = X
        
        print("Models trained and ready for A/B testing")
    
    def create_ab_test(self):
        config = ABTestConfig(
            test_name="model_comparison",
            variant_a="random_forest",
            variant_b="logistic_regression",
            traffic_split=0.5,
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=7),
            metrics=["accuracy", "prediction_time"]
        )
        
        test_name = self.ab_testing.create_test(config)
        
        self.ab_testing.register_model("model_comparison", self.models["random_forest"], "random_forest")
        self.ab_testing.register_model("model_comparison", self.models["logistic_regression"], "logistic_regression")
        
        print(f"AB test '{test_name}' created successfully")
        return test_name
    
    def simulate_user_interactions(self, n_users: int = 100):
        test_name = "model_comparison"
        
        for i in range(n_users):
            user_id = f"user_{i}"
            
            sample_idx = random.randint(0, len(self.test_data) - 1)
            features = self.test_data[sample_idx].tolist()
            
            start_time = time.time()
            result = self.ab_testing.get_model_prediction(test_name, user_id, features)
            prediction_time = time.time() - start_time
            
            self.ab_testing.record_event(
                test_name, user_id, result["variant"], 
                "prediction_time", prediction_time
            )
            
            if result["probability"] > 0.7:
                self.ab_testing.record_event(
                    test_name, user_id, result["variant"], 
                    "conversion", 1.0
                )
        
        print(f"Simulated {n_users} user interactions")
    
    def analyze_results(self):
        test_name = "model_comparison"
        
        results = self.ab_testing.get_test_results(test_name)
        print("\n=== AB Test Results ===")
        print(f"Test: {results['test_name']}")
        print(f"Total events: {results['total_events']}")
        
        for variant, data in results["variants"].items():
            print(f"\n{variant}:")
            print(f"  Total events: {data['total_events']}")
            print(f"  Unique users: {data['unique_users']}")
            print(f"  Avg value: {data['avg_value']:.4f}")
        
        comparison = self.ab_testing.compare_models(test_name)
        print(f"\n=== Model Comparison ===")
        
        for variant, metrics in comparison["performance_metrics"].items():
            print(f"\n{variant}:")
            print(f"  Accuracy: {metrics['accuracy']:.4f}")
            print(f"  Total predictions: {metrics['total_predictions']}")
            print(f"  Unique users: {metrics['unique_users']}")
        
        significance = comparison["statistical_significance"]
        print(f"\n=== Statistical Significance ===")
        print(f"P-value: {significance['p_value']:.4f}")
        print(f"Significant: {significance['significant']}")
        print(f"Recommendation: {comparison['recommendation']}")

def main():
    demo = ModelABTestingDemo()
    
    demo.create_ab_test()
    demo.simulate_user_interactions(n_users=200)
    demo.analyze_results()

if __name__ == "__main__":
    main()
```

## Resumen de la Clase

En esta clase hemos cubierto Machine Learning en Producción:

### Conceptos Clave:
1. **MLOps**: Pipelines de ML con MLflow
2. **Model Serving**: Servidores de modelos con FastAPI
3. **Feature Store**: Almacenamiento y gestión de features
4. **A/B Testing**: Testing de modelos en producción
5. **Monitoreo**: Seguimiento de rendimiento de modelos

### Habilidades Desarrolladas:
- Implementar pipelines de ML completos
- Crear servidores de modelos para producción
- Diseñar feature stores escalables
- Realizar A/B testing de modelos
- Monitorear rendimiento de modelos en producción

### Próximos Pasos:
En la siguiente clase exploraremos Procesamiento de Datos en Tiempo Real.

---

**Navegación:**
- [← Clase 3: APIs de Alto Rendimiento](clase_3_apis_alto_rendimiento.md)
- [Clase 5: Procesamiento de Datos en Tiempo Real →](clase_5_procesamiento_tiempo_real.md)
