# Clase 9: Machine Learning Básico

## Objetivos de la Clase
- Comprender fundamentos de Machine Learning
- Usar scikit-learn para modelos básicos
- Procesar datos con pandas y numpy
- Visualizar resultados con matplotlib
- Implementar modelos de clasificación y regresión

## 1. Fundamentos de Machine Learning

### Tipos de Aprendizaje
```python
# ml_fundamentals.py
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, mean_squared_error, classification_report

class MLFundamentals:
    def __init__(self):
        self.scaler = StandardScaler()
    
    def prepare_data(self, X, y, test_size=0.2, random_state=42):
        """Preparar datos para entrenamiento"""
        # Dividir en train y test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        # Escalar características
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled, y_train, y_test
    
    def evaluate_classification(self, y_true, y_pred):
        """Evaluar modelo de clasificación"""
        accuracy = accuracy_score(y_true, y_pred)
        report = classification_report(y_true, y_pred)
        
        return {
            'accuracy': accuracy,
            'report': report
        }
    
    def evaluate_regression(self, y_true, y_pred):
        """Evaluar modelo de regresión"""
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        
        return {
            'mse': mse,
            'rmse': rmse
        }

# Uso básico
ml_fundamentals = MLFundamentals()
```

## 2. Clasificación con Scikit-learn

### Modelos de Clasificación
```python
# classification_models.py
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
import numpy as np

class ClassificationModels:
    def __init__(self):
        self.models = {
            'logistic': LogisticRegression(random_state=42),
            'svm': SVC(random_state=42),
            'random_forest': RandomForestClassifier(random_state=42),
            'decision_tree': DecisionTreeClassifier(random_state=42),
            'knn': KNeighborsClassifier(n_neighbors=5)
        }
        self.trained_models = {}
    
    def train_model(self, model_name, X_train, y_train):
        """Entrenar modelo específico"""
        if model_name not in self.models:
            raise ValueError(f"Modelo {model_name} no disponible")
        
        model = self.models[model_name]
        model.fit(X_train, y_train)
        self.trained_models[model_name] = model
        
        return model
    
    def predict(self, model_name, X_test):
        """Realizar predicciones"""
        if model_name not in self.trained_models:
            raise ValueError(f"Modelo {model_name} no entrenado")
        
        return self.trained_models[model_name].predict(X_test)
    
    def predict_proba(self, model_name, X_test):
        """Obtener probabilidades de predicción"""
        if model_name not in self.trained_models:
            raise ValueError(f"Modelo {model_name} no entrenado")
        
        model = self.trained_models[model_name]
        if hasattr(model, 'predict_proba'):
            return model.predict_proba(X_test)
        else:
            return None
    
    def compare_models(self, X_train, X_test, y_train, y_test):
        """Comparar rendimiento de todos los modelos"""
        results = {}
        
        for model_name in self.models.keys():
            # Entrenar modelo
            self.train_model(model_name, X_train, y_train)
            
            # Realizar predicciones
            y_pred = self.predict(model_name, X_test)
            
            # Evaluar
            accuracy = accuracy_score(y_test, y_pred)
            results[model_name] = accuracy
        
        return results

# Ejemplo de uso
classification_models = ClassificationModels()

# Entrenar modelo específico
# model = classification_models.train_model('random_forest', X_train, y_train)

# Comparar todos los modelos
# results = classification_models.compare_models(X_train, X_test, y_train, y_test)
# for model_name, accuracy in results.items():
#     print(f"{model_name}: {accuracy:.4f}")
```

## 3. Regresión con Scikit-learn

### Modelos de Regresión
```python
# regression_models.py
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
import numpy as np

class RegressionModels:
    def __init__(self):
        self.models = {
            'linear': LinearRegression(),
            'ridge': Ridge(alpha=1.0),
            'lasso': Lasso(alpha=1.0),
            'random_forest': RandomForestRegressor(random_state=42),
            'svr': SVR(kernel='rbf'),
            'decision_tree': DecisionTreeRegressor(random_state=42)
        }
        self.trained_models = {}
    
    def train_model(self, model_name, X_train, y_train):
        """Entrenar modelo de regresión"""
        if model_name not in self.models:
            raise ValueError(f"Modelo {model_name} no disponible")
        
        model = self.models[model_name]
        model.fit(X_train, y_train)
        self.trained_models[model_name] = model
        
        return model
    
    def predict(self, model_name, X_test):
        """Realizar predicciones"""
        if model_name not in self.trained_models:
            raise ValueError(f"Modelo {model_name} no entrenado")
        
        return self.trained_models[model_name].predict(X_test)
    
    def get_coefficients(self, model_name):
        """Obtener coeficientes del modelo"""
        if model_name not in self.trained_models:
            raise ValueError(f"Modelo {model_name} no entrenado")
        
        model = self.trained_models[model_name]
        if hasattr(model, 'coef_'):
            return model.coef_
        elif hasattr(model, 'feature_importances_'):
            return model.feature_importances_
        else:
            return None
    
    def compare_models(self, X_train, X_test, y_train, y_test):
        """Comparar rendimiento de modelos de regresión"""
        results = {}
        
        for model_name in self.models.keys():
            # Entrenar modelo
            self.train_model(model_name, X_train, y_train)
            
            # Realizar predicciones
            y_pred = self.predict(model_name, X_test)
            
            # Evaluar
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)
            results[model_name] = {'mse': mse, 'rmse': rmse}
        
        return results

# Ejemplo de uso
regression_models = RegressionModels()

# Entrenar modelo específico
# model = regression_models.train_model('random_forest', X_train, y_train)

# Comparar todos los modelos
# results = regression_models.compare_models(X_train, X_test, y_train, y_test)
# for model_name, metrics in results.items():
#     print(f"{model_name}: MSE={metrics['mse']:.4f}, RMSE={metrics['rmse']:.4f}")
```

## 4. Procesamiento de Datos con Pandas

### Manipulación y Limpieza de Datos
```python
# data_processing.py
import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.compose import ColumnTransformer

class DataProcessor:
    def __init__(self):
        self.label_encoders = {}
        self.imputer = SimpleImputer(strategy='mean')
        self.column_transformer = None
    
    def load_data(self, file_path):
        """Cargar datos desde archivo"""
        try:
            if file_path.endswith('.csv'):
                return pd.read_csv(file_path)
            elif file_path.endswith('.xlsx'):
                return pd.read_excel(file_path)
            else:
                raise ValueError("Formato de archivo no soportado")
        except Exception as e:
            print(f"Error cargando datos: {e}")
            return None
    
    def explore_data(self, df):
        """Explorar datos básicos"""
        info = {
            'shape': df.shape,
            'columns': df.columns.tolist(),
            'dtypes': df.dtypes.to_dict(),
            'missing_values': df.isnull().sum().to_dict(),
            'numeric_columns': df.select_dtypes(include=[np.number]).columns.tolist(),
            'categorical_columns': df.select_dtypes(include=['object']).columns.tolist()
        }
        return info
    
    def handle_missing_values(self, df, strategy='mean'):
        """Manejar valores faltantes"""
        if strategy == 'mean':
            df_filled = df.fillna(df.mean())
        elif strategy == 'median':
            df_filled = df.fillna(df.median())
        elif strategy == 'mode':
            df_filled = df.fillna(df.mode().iloc[0])
        elif strategy == 'drop':
            df_filled = df.dropna()
        else:
            df_filled = df
        
        return df_filled
    
    def encode_categorical(self, df, columns):
        """Codificar variables categóricas"""
        df_encoded = df.copy()
        
        for column in columns:
            if column in df.columns:
                le = LabelEncoder()
                df_encoded[column] = le.fit_transform(df_encoded[column].astype(str))
                self.label_encoders[column] = le
        
        return df_encoded
    
    def normalize_features(self, df, columns):
        """Normalizar características numéricas"""
        df_normalized = df.copy()
        
        for column in columns:
            if column in df.columns:
                mean = df_normalized[column].mean()
                std = df_normalized[column].std()
                df_normalized[column] = (df_normalized[column] - mean) / std
        
        return df_normalized
    
    def create_features(self, df):
        """Crear características adicionales"""
        df_features = df.copy()
        
        # Ejemplo: crear características de fecha si existe
        date_columns = df.select_dtypes(include=['datetime64']).columns
        for col in date_columns:
            df_features[f'{col}_year'] = df_features[col].dt.year
            df_features[f'{col}_month'] = df_features[col].dt.month
            df_features[f'{col}_day'] = df_features[col].dt.day
        
        return df_features
    
    def prepare_ml_data(self, df, target_column, categorical_columns=None):
        """Preparar datos para Machine Learning"""
        # Separar características y objetivo
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Manejar valores faltantes
        X = self.handle_missing_values(X)
        
        # Codificar variables categóricas
        if categorical_columns:
            X = self.encode_categorical(X, categorical_columns)
        
        # Normalizar características numéricas
        numeric_columns = X.select_dtypes(include=[np.number]).columns
        X = self.normalize_features(X, numeric_columns)
        
        return X, y

# Ejemplo de uso
data_processor = DataProcessor()

# Cargar datos
# df = data_processor.load_data('data.csv')

# Explorar datos
# info = data_processor.explore_data(df)
# print(f"Shape: {info['shape']}")
# print(f"Missing values: {info['missing_values']}")

# Preparar datos para ML
# X, y = data_processor.prepare_ml_data(df, 'target_column', ['categorical_col1', 'categorical_col2'])
```

## 5. Visualización con Matplotlib y Seaborn

### Gráficos y Visualizaciones
```python
# data_visualization.py
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from sklearn.metrics import confusion_matrix, roc_curve, auc

class DataVisualizer:
    def __init__(self, style='seaborn'):
        plt.style.use(style)
        sns.set_palette("husl")
    
    def plot_correlation_matrix(self, df, figsize=(10, 8)):
        """Graficar matriz de correlación"""
        plt.figure(figsize=figsize)
        correlation_matrix = df.corr()
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
        plt.title('Matriz de Correlación')
        plt.tight_layout()
        plt.show()
    
    def plot_distribution(self, df, columns, figsize=(15, 5)):
        """Graficar distribuciones"""
        n_cols = len(columns)
        fig, axes = plt.subplots(1, n_cols, figsize=figsize)
        
        if n_cols == 1:
            axes = [axes]
        
        for i, column in enumerate(columns):
            if column in df.columns:
                sns.histplot(df[column], kde=True, ax=axes[i])
                axes[i].set_title(f'Distribución de {column}')
        
        plt.tight_layout()
        plt.show()
    
    def plot_scatter(self, df, x_col, y_col, hue_col=None, figsize=(10, 6)):
        """Graficar diagrama de dispersión"""
        plt.figure(figsize=figsize)
        sns.scatterplot(data=df, x=x_col, y=y_col, hue=hue_col)
        plt.title(f'{x_col} vs {y_col}')
        plt.tight_layout()
        plt.show()
    
    def plot_confusion_matrix(self, y_true, y_pred, figsize=(8, 6)):
        """Graficar matriz de confusión"""
        cm = confusion_matrix(y_true, y_pred)
        
        plt.figure(figsize=figsize)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title('Matriz de Confusión')
        plt.ylabel('Valor Real')
        plt.xlabel('Valor Predicho')
        plt.tight_layout()
        plt.show()
    
    def plot_roc_curve(self, y_true, y_pred_proba, figsize=(8, 6)):
        """Graficar curva ROC"""
        fpr, tpr, _ = roc_curve(y_true, y_pred_proba)
        roc_auc = auc(fpr, tpr)
        
        plt.figure(figsize=figsize)
        plt.plot(fpr, tpr, color='darkorange', lw=2, 
                label=f'ROC curve (AUC = {roc_auc:.2f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('Curva ROC')
        plt.legend(loc="lower right")
        plt.tight_layout()
        plt.show()
    
    def plot_feature_importance(self, feature_names, importance_scores, figsize=(10, 6)):
        """Graficar importancia de características"""
        # Crear DataFrame
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': importance_scores
        }).sort_values('importance', ascending=True)
        
        plt.figure(figsize=figsize)
        plt.barh(importance_df['feature'], importance_df['importance'])
        plt.xlabel('Importancia')
        plt.title('Importancia de Características')
        plt.tight_layout()
        plt.show()
    
    def plot_model_comparison(self, model_names, metrics, metric_name, figsize=(10, 6)):
        """Comparar modelos"""
        plt.figure(figsize=figsize)
        plt.bar(model_names, metrics)
        plt.xlabel('Modelos')
        plt.ylabel(metric_name)
        plt.title(f'Comparación de Modelos - {metric_name}')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
    
    def plot_learning_curve(self, train_sizes, train_scores, test_scores, figsize=(10, 6)):
        """Graficar curva de aprendizaje"""
        train_mean = np.mean(train_scores, axis=1)
        train_std = np.std(train_scores, axis=1)
        test_mean = np.mean(test_scores, axis=1)
        test_std = np.std(test_scores, axis=1)
        
        plt.figure(figsize=figsize)
        plt.plot(train_sizes, train_mean, 'o-', color='r', label='Training score')
        plt.fill_between(train_sizes, train_mean - train_std, train_mean + train_std, alpha=0.1, color='r')
        plt.plot(train_sizes, test_mean, 'o-', color='g', label='Cross-validation score')
        plt.fill_between(train_sizes, test_mean - test_std, test_mean + test_std, alpha=0.1, color='g')
        plt.xlabel('Training Examples')
        plt.ylabel('Score')
        plt.title('Learning Curve')
        plt.legend(loc='best')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

# Ejemplo de uso
visualizer = DataVisualizer()

# Graficar correlación
# visualizer.plot_correlation_matrix(df)

# Graficar distribuciones
# visualizer.plot_distribution(df, ['column1', 'column2', 'column3'])

# Graficar matriz de confusión
# visualizer.plot_confusion_matrix(y_test, y_pred)

# Graficar curva ROC
# visualizer.plot_roc_curve(y_test, y_pred_proba)
```

## 6. Proyecto Completo: Sistema de Predicción

### Aplicación Integrada
```python
# ml_prediction_system.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, classification_report, mean_squared_error
import joblib
import os

class MLPredictionSystem:
    def __init__(self, model_type='classification'):
        self.model_type = model_type
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.model_path = None
    
    def load_and_prepare_data(self, file_path, target_column, categorical_columns=None):
        """Cargar y preparar datos"""
        # Cargar datos
        df = pd.read_csv(file_path)
        
        # Procesar datos
        processor = DataProcessor()
        X, y = processor.prepare_ml_data(df, target_column, categorical_columns)
        
        # Guardar nombres de características
        self.feature_names = X.columns.tolist()
        
        return X, y
    
    def train_model(self, X, y, model_params=None):
        """Entrenar modelo"""
        # Dividir datos
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Escalar características
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scaler = scaler
        
        # Seleccionar modelo
        if self.model_type == 'classification':
            self.model = RandomForestClassifier(
                n_estimators=100, random_state=42, **model_params or {}
            )
        else:
            self.model = RandomForestRegressor(
                n_estimators=100, random_state=42, **model_params or {}
            )
        
        # Entrenar modelo
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluar modelo
        y_pred = self.model.predict(X_test_scaled)
        
        if self.model_type == 'classification':
            accuracy = accuracy_score(y_test, y_pred)
            report = classification_report(y_test, y_pred)
            return {
                'accuracy': accuracy,
                'report': report,
                'X_test': X_test_scaled,
                'y_test': y_test,
                'y_pred': y_pred
            }
        else:
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)
            return {
                'mse': mse,
                'rmse': rmse,
                'X_test': X_test_scaled,
                'y_test': y_test,
                'y_pred': y_pred
            }
    
    def cross_validate(self, X, y, cv=5):
        """Validación cruzada"""
        if self.model is None:
            raise ValueError("Modelo no entrenado")
        
        X_scaled = self.scaler.transform(X)
        scores = cross_val_score(self.model, X_scaled, y, cv=cv)
        
        return {
            'mean_score': scores.mean(),
            'std_score': scores.std(),
            'scores': scores
        }
    
    def predict(self, X):
        """Realizar predicciones"""
        if self.model is None:
            raise ValueError("Modelo no entrenado")
        
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)
    
    def predict_proba(self, X):
        """Obtener probabilidades (solo para clasificación)"""
        if self.model_type != 'classification':
            raise ValueError("Solo disponible para modelos de clasificación")
        
        if self.model is None:
            raise ValueError("Modelo no entrenado")
        
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)
    
    def get_feature_importance(self):
        """Obtener importancia de características"""
        if self.model is None:
            raise ValueError("Modelo no entrenado")
        
        if hasattr(self.model, 'feature_importances_'):
            importance = self.model.feature_importances_
            return dict(zip(self.feature_names, importance))
        else:
            return None
    
    def save_model(self, file_path):
        """Guardar modelo"""
        if self.model is None:
            raise ValueError("Modelo no entrenado")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'model_type': self.model_type
        }
        
        joblib.dump(model_data, file_path)
        self.model_path = file_path
        print(f"Modelo guardado en: {file_path}")
    
    def load_model(self, file_path):
        """Cargar modelo"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
        
        model_data = joblib.load(file_path)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.model_type = model_data['model_type']
        self.model_path = file_path
        
        print(f"Modelo cargado desde: {file_path}")

# Ejemplo de uso completo
def run_ml_example():
    """Ejemplo completo de sistema de ML"""
    
    # Crear sistema de clasificación
    ml_system = MLPredictionSystem(model_type='classification')
    
    # Simular datos de ejemplo
    np.random.seed(42)
    n_samples = 1000
    n_features = 10
    
    X = np.random.randn(n_samples, n_features)
    y = (X[:, 0] + X[:, 1] > 0).astype(int)  # Clasificación binaria
    
    # Convertir a DataFrame
    feature_names = [f'feature_{i}' for i in range(n_features)]
    df = pd.DataFrame(X, columns=feature_names)
    df['target'] = y
    
    # Guardar datos temporales
    df.to_csv('temp_data.csv', index=False)
    
    # Cargar y preparar datos
    X, y = ml_system.load_and_prepare_data('temp_data.csv', 'target')
    
    # Entrenar modelo
    results = ml_system.train_model(X, y)
    print(f"Accuracy: {results['accuracy']:.4f}")
    
    # Validación cruzada
    cv_results = ml_system.cross_validate(X, y)
    print(f"CV Mean Score: {cv_results['mean_score']:.4f} (+/- {cv_results['std_score']*2:.4f})")
    
    # Importancia de características
    importance = ml_system.get_feature_importance()
    print("Feature Importance:")
    for feature, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  {feature}: {imp:.4f}")
    
    # Guardar modelo
    ml_system.save_model('ml_model.pkl')
    
    # Cargar modelo
    new_system = MLPredictionSystem()
    new_system.load_model('ml_model.pkl')
    
    # Realizar predicciones
    new_data = np.random.randn(5, n_features)
    predictions = new_system.predict(new_data)
    print(f"Predictions: {predictions}")
    
    # Limpiar archivos temporales
    os.remove('temp_data.csv')
    os.remove('ml_model.pkl')

# Ejecutar ejemplo
# run_ml_example()
```

## Ejercicios Prácticos

### Ejercicio 1: Clasificación de Iris
```python
# iris_classification.py
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import matplotlib.pyplot as plt
import seaborn as sns

def iris_classification_exercise():
    """Ejercicio de clasificación con dataset Iris"""
    
    # Cargar datos
    iris = load_iris()
    X, y = iris.data, iris.target
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Entrenar modelo
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Predicciones
    y_pred = model.predict(X_test)
    
    # Evaluar
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=iris.target_names)
    
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(report)
    
    # Visualizar importancia de características
    feature_importance = model.feature_importances_
    feature_names = iris.feature_names
    
    plt.figure(figsize=(10, 6))
    plt.bar(feature_names, feature_importance)
    plt.title('Importancia de Características - Dataset Iris')
    plt.xlabel('Características')
    plt.ylabel('Importancia')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
    
    return model, accuracy

# Ejecutar ejercicio
# iris_model, iris_accuracy = iris_classification_exercise()
```

### Ejercicio 2: Regresión de Precios de Casas
```python
# house_price_regression.py
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
import numpy as np

def house_price_regression_exercise():
    """Ejercicio de regresión con precios de casas"""
    
    # Cargar datos
    housing = fetch_california_housing()
    X, y = housing.data, housing.target
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Entrenar modelo
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Predicciones
    y_pred = model.predict(X_test)
    
    # Evaluar
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)
    
    print(f"MSE: {mse:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R² Score: {r2:.4f}")
    
    # Visualizar predicciones vs valores reales
    plt.figure(figsize=(10, 6))
    plt.scatter(y_test, y_pred, alpha=0.5)
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    plt.xlabel('Valores Reales')
    plt.ylabel('Predicciones')
    plt.title('Predicciones vs Valores Reales - Precios de Casas')
    plt.tight_layout()
    plt.show()
    
    # Visualizar importancia de características
    feature_importance = model.feature_importances_
    feature_names = housing.feature_names
    
    plt.figure(figsize=(12, 6))
    plt.bar(feature_names, feature_importance)
    plt.title('Importancia de Características - Precios de Casas')
    plt.xlabel('Características')
    plt.ylabel('Importancia')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
    
    return model, rmse, r2

# Ejecutar ejercicio
# house_model, house_rmse, house_r2 = house_price_regression_exercise()
```

## Resumen de la Clase

En esta clase hemos cubierto los fundamentos de Machine Learning:

### Conceptos Clave:
1. **Fundamentos de ML**: Tipos de aprendizaje, preparación de datos
2. **Clasificación**: Modelos para problemas de clasificación
3. **Regresión**: Modelos para problemas de regresión
4. **Procesamiento de Datos**: Limpieza, transformación, codificación
5. **Visualización**: Gráficos y análisis exploratorio
6. **Sistema Completo**: Pipeline completo de ML

### Habilidades Desarrolladas:
- Usar scikit-learn para modelos básicos
- Procesar y limpiar datos con pandas
- Visualizar datos y resultados
- Entrenar y evaluar modelos de clasificación y regresión
- Implementar sistemas completos de ML
- Realizar validación cruzada y análisis de importancia

### Próximos Pasos:
En la siguiente clase exploraremos el Proyecto Integrador del Módulo 5.

---

**Navegación:**
- [← Clase 8.3: Microsoft Azure](clase_8_3_azure_cloud.md)
- [Clase 10: Proyecto Integrador →](clase_10_proyecto.md)
- [← Volver al README del Módulo 5](README.md)
