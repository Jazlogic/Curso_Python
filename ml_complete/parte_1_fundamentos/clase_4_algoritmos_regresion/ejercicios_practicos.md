# Ejercicios Prácticos - Clase 4: Algoritmos de Regresión

## 🎯 Objetivo
Aplicar los algoritmos fundamentales de regresión a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: Regresión Lineal Simple (Nivel Básico)

### Objetivo
Implementar regresión lineal simple y entender los conceptos básicos.

### Tarea
Crea un modelo de regresión lineal para predecir precios de casas basándose en su tamaño.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

# Crear datos sintéticos
np.random.seed(42)
tamaño = np.random.normal(100, 30, 100)
precio = 2000 * tamaño + np.random.normal(0, 50000, 100)

df = pd.DataFrame({'tamaño': tamaño, 'precio': precio})

def regresion_lineal_simple(df):
    """
    Implementa regresión lineal simple.
    """
    X = df[['tamaño']]
    y = df['precio']
    
    # Crear y entrenar modelo
    modelo = LinearRegression()
    modelo.fit(X, y)
    
    # Predicciones
    y_pred = modelo.predict(X)
    
    # Métricas
    mse = mean_squared_error(y, y_pred)
    r2 = r2_score(y, y_pred)
    
    print(f"Coeficiente: {modelo.coef_[0]:.2f}")
    print(f"Intercepto: {modelo.intercept_:.2f}")
    print(f"MSE: {mse:.2f}")
    print(f"R²: {r2:.4f}")
    
    # Visualización
    plt.figure(figsize=(10, 6))
    plt.scatter(X, y, alpha=0.6, label='Datos reales')
    plt.plot(X, y_pred, color='red', linewidth=2, label='Predicción')
    plt.xlabel('Tamaño (m²)')
    plt.ylabel('Precio ($)')
    plt.legend()
    plt.title('Regresión Lineal Simple')
    plt.show()
    
    return modelo

# Ejecutar
modelo = regresion_lineal_simple(df)
```

### Preguntas de Reflexión
- ¿Qué significa el coeficiente de la regresión?
- ¿Cómo interpretas el valor de R²?
- ¿Qué limitaciones tiene este modelo?

---

## 🔍 Ejercicio 2: Regresión Lineal Múltiple (Nivel Básico-Intermedio)

### Objetivo
Implementar regresión lineal múltiple con varias variables predictoras.

### Tarea
Crea un modelo que prediga precios usando múltiples características.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# Crear datos sintéticos
np.random.seed(42)
n_samples = 200

datos = {
    'tamaño': np.random.normal(100, 30, n_samples),
    'habitaciones': np.random.poisson(3, n_samples),
    'baños': np.random.poisson(2, n_samples),
    'antiguedad': np.random.uniform(0, 50, n_samples)
}

# Precio basado en múltiples factores
precio = (2000 * datos['tamaño'] + 
          50000 * datos['habitaciones'] + 
          30000 * datos['baños'] - 
          1000 * datos['antiguedad'] + 
          np.random.normal(0, 50000, n_samples))

datos['precio'] = precio
df = pd.DataFrame(datos)

def regresion_lineal_multiple(df):
    """
    Implementa regresión lineal múltiple.
    """
    # Separar características y objetivo
    X = df[['tamaño', 'habitaciones', 'baños', 'antiguedad']]
    y = df['precio']
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear y entrenar modelo
    modelo = LinearRegression()
    modelo.fit(X_train, y_train)
    
    # Predicciones
    y_pred_train = modelo.predict(X_train)
    y_pred_test = modelo.predict(X_test)
    
    # Métricas
    mse_train = mean_squared_error(y_train, y_pred_train)
    mse_test = mean_squared_error(y_test, y_pred_test)
    r2_train = r2_score(y_train, y_pred_train)
    r2_test = r2_score(y_test, y_pred_test)
    
    print("Métricas de Entrenamiento:")
    print(f"MSE: {mse_train:.2f}")
    print(f"R²: {r2_train:.4f}")
    
    print("\nMétricas de Prueba:")
    print(f"MSE: {mse_test:.2f}")
    print(f"R²: {r2_test:.4f}")
    
    print("\nCoeficientes:")
    for feature, coef in zip(X.columns, modelo.coef_):
        print(f"{feature}: {coef:.2f}")
    
    return modelo, X_test, y_test, y_pred_test

# Ejecutar
modelo, X_test, y_test, y_pred = regresion_lineal_multiple(df)
```

### Preguntas de Reflexión
- ¿Qué variable tiene mayor impacto en el precio?
- ¿Cómo interpretas los coeficientes negativos?
- ¿Hay evidencia de overfitting?

---

## 📊 Ejercicio 3: Regresión Polinomial (Nivel Intermedio)

### Objetivo
Implementar regresión polinomial para capturar relaciones no lineales.

### Tarea
Crea un modelo polinomial para datos con relación no lineal.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# Crear datos con relación no lineal
np.random.seed(42)
X = np.linspace(0, 10, 100)
y = 2 * X**2 - 3 * X + 1 + np.random.normal(0, 2, 100)

df = pd.DataFrame({'X': X, 'y': y})

def regresion_polinomial(df, grado=2):
    """
    Implementa regresión polinomial.
    """
    X = df[['X']]
    y = df['y']
    
    # Crear características polinomiales
    poly_features = PolynomialFeatures(degree=grado)
    X_poly = poly_features.fit_transform(X)
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X_poly, y, test_size=0.2, random_state=42)
    
    # Crear y entrenar modelo
    modelo = LinearRegression()
    modelo.fit(X_train, y_train)
    
    # Predicciones
    y_pred_train = modelo.predict(X_train)
    y_pred_test = modelo.predict(X_test)
    
    # Métricas
    mse_train = mean_squared_error(y_train, y_pred_train)
    mse_test = mean_squared_error(y_test, y_pred_test)
    r2_train = r2_score(y_train, y_pred_train)
    r2_test = r2_score(y_test, y_pred_test)
    
    print(f"Regresión Polinomial (Grado {grado}):")
    print(f"Entrenamiento - MSE: {mse_train:.2f}, R²: {r2_train:.4f}")
    print(f"Prueba - MSE: {mse_test:.2f}, R²: {r2_test:.4f}")
    
    # Visualización
    plt.figure(figsize=(12, 5))
    
    # Subplot 1: Datos y modelo
    plt.subplot(1, 2, 1)
    plt.scatter(X, y, alpha=0.6, label='Datos reales')
    
    # Crear línea suave para visualización
    X_plot = np.linspace(0, 10, 100).reshape(-1, 1)
    X_plot_poly = poly_features.transform(X_plot)
    y_plot = modelo.predict(X_plot_poly)
    plt.plot(X_plot, y_plot, color='red', linewidth=2, label=f'Modelo (Grado {grado})')
    
    plt.xlabel('X')
    plt.ylabel('y')
    plt.legend()
    plt.title(f'Regresión Polinomial (Grado {grado})')
    
    # Subplot 2: Residuales
    plt.subplot(1, 2, 2)
    residuales = y_test - y_pred_test
    plt.scatter(y_pred_test, residuales, alpha=0.6)
    plt.axhline(y=0, color='red', linestyle='--')
    plt.xlabel('Predicciones')
    plt.ylabel('Residuales')
    plt.title('Gráfico de Residuales')
    
    plt.tight_layout()
    plt.show()
    
    return modelo, poly_features

# Ejecutar con diferentes grados
for grado in [1, 2, 3, 4]:
    print(f"\n{'='*50}")
    modelo, poly_features = regresion_polinomial(df, grado)
```

### Preguntas de Reflexión
- ¿Qué grado polinomial funciona mejor?
- ¿Cuándo observas overfitting?
- ¿Cómo interpretas el gráfico de residuales?

---

## 🎯 Ejercicio 4: Regresión Ridge y Lasso (Nivel Avanzado)

### Objetivo
Implementar regresión regularizada para evitar overfitting.

### Tarea
Compara regresión lineal, Ridge y Lasso en un dataset con muchas características.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, r2_score

# Crear datos con muchas características
np.random.seed(42)
n_samples, n_features = 100, 20

# Crear características correlacionadas
X = np.random.randn(n_samples, n_features)
# Hacer algunas características más importantes
X[:, :5] *= 2
# Agregar ruido
X += np.random.randn(n_samples, n_features) * 0.1

# Crear objetivo
y = np.dot(X[:, :5], np.array([2, -1, 3, -2, 1])) + np.random.randn(n_samples) * 0.5

# Dividir datos
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Escalar características
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

def comparar_regresiones(X_train, X_test, y_train, y_test):
    """
    Compara diferentes tipos de regresión.
    """
    modelos = {
        'Lineal': LinearRegression(),
        'Ridge': Ridge(alpha=1.0),
        'Lasso': Lasso(alpha=0.1)
    }
    
    resultados = {}
    
    for nombre, modelo in modelos.items():
        # Entrenar modelo
        modelo.fit(X_train, y_train)
        
        # Predicciones
        y_pred_train = modelo.predict(X_train)
        y_pred_test = modelo.predict(X_test)
        
        # Métricas
        mse_train = mean_squared_error(y_train, y_pred_train)
        mse_test = mean_squared_error(y_test, y_pred_test)
        r2_train = r2_score(y_train, y_pred_train)
        r2_test = r2_score(y_test, y_pred_test)
        
        # Validación cruzada
        cv_scores = cross_val_score(modelo, X_train, y_train, cv=5, scoring='r2')
        
        resultados[nombre] = {
            'mse_train': mse_train,
            'mse_test': mse_test,
            'r2_train': r2_train,
            'r2_test': r2_test,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'coeficientes': modelo.coef_ if hasattr(modelo, 'coef_') else None
        }
        
        print(f"\n{nombre}:")
        print(f"  Entrenamiento - MSE: {mse_train:.4f}, R²: {r2_train:.4f}")
        print(f"  Prueba - MSE: {mse_test:.4f}, R²: {r2_test:.4f}")
        print(f"  CV R²: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
    
    # Visualización de coeficientes
    plt.figure(figsize=(15, 5))
    
    for i, (nombre, resultado) in enumerate(resultados.items()):
        if resultado['coeficientes'] is not None:
            plt.subplot(1, 3, i+1)
            plt.bar(range(len(resultado['coeficientes'])), resultado['coeficientes'])
            plt.title(f'Coeficientes - {nombre}')
            plt.xlabel('Característica')
            plt.ylabel('Coeficiente')
    
    plt.tight_layout()
    plt.show()
    
    return resultados

# Ejecutar comparación
resultados = comparar_regresiones(X_train_scaled, X_test_scaled, y_train, y_test)
```

### Preguntas de Reflexión
- ¿Qué modelo tiene mejor rendimiento?
- ¿Cómo afecta la regularización a los coeficientes?
- ¿Cuándo usarías Ridge vs Lasso?

---

## 🚀 Ejercicio 5: Pipeline de Regresión (Nivel Senior)

### Objetivo
Implementar un pipeline completo de regresión con preprocesamiento.

### Tarea
Crea un sistema completo que procese datos y entrene modelos de regresión.

```python
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class PipelineRegresion:
    """
    Pipeline completo de regresión.
    """
    
    def __init__(self):
        self.pipeline = None
        self.best_model = None
        self.best_score = 0
    
    def crear_pipeline_base(self, modelo='linear'):
        """
        Crea un pipeline base con preprocesamiento.
        """
        modelos = {
            'linear': LinearRegression(),
            'ridge': Ridge(),
            'lasso': Lasso()
        }
        
        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('poly', PolynomialFeatures()),
            ('model', modelos[modelo])
        ])
        
        return pipeline
    
    def optimizar_pipeline(self, X, y):
        """
        Optimiza el pipeline usando Grid Search.
        """
        # Definir espacio de búsqueda
        param_grid = {
            'poly__degree': [1, 2, 3],
            'poly__include_bias': [True, False],
            'model__alpha': [0.1, 1.0, 10.0] if 'ridge' in str(type(self.pipeline.named_steps['model'])) else [None]
        }
        
        # Grid Search
        grid_search = GridSearchCV(
            self.pipeline, param_grid, cv=5, scoring='r2', n_jobs=-1
        )
        grid_search.fit(X, y)
        
        self.best_model = grid_search.best_estimator_
        self.best_score = grid_search.best_score_
        
        print(f"Mejor puntuación: {self.best_score:.4f}")
        print(f"Mejores parámetros: {grid_search.best_params_}")
        
        return self.best_model
    
    def evaluar_modelo(self, X, y):
        """
        Evalúa el modelo optimizado.
        """
        if self.best_model is None:
            raise ValueError("El modelo debe ser optimizado primero")
        
        # Predicciones
        y_pred = self.best_model.predict(X)
        
        # Métricas
        mse = mean_squared_error(y, y_pred)
        r2 = r2_score(y, y_pred)
        
        print(f"MSE: {mse:.4f}")
        print(f"R²: {r2:.4f}")
        
        return y_pred

# Crear datos de ejemplo
np.random.seed(42)
n_samples = 500

datos = {
    'tamaño': np.random.normal(100, 30, n_samples),
    'habitaciones': np.random.poisson(3, n_samples),
    'baños': np.random.poisson(2, n_samples),
    'antiguedad': np.random.uniform(0, 50, n_samples),
    'ubicacion': np.random.choice(['centro', 'suburbio', 'rural'], n_samples)
}

# Precio basado en múltiples factores
precio = (2000 * datos['tamaño'] + 
          50000 * datos['habitaciones'] + 
          30000 * datos['baños'] - 
          1000 * datos['antiguedad'] + 
          np.random.normal(0, 50000, n_samples))

datos['precio'] = precio
df = pd.DataFrame(datos)

# Codificar variable categórica
df = pd.get_dummies(df, columns=['ubicacion'])

# Separar características y objetivo
X = df.drop('precio', axis=1)
y = df['precio']

# Dividir datos
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Crear y optimizar pipeline
pipeline = PipelineRegresion()
pipeline.pipeline = pipeline.crear_pipeline_base('ridge')
best_model = pipeline.optimizar_pipeline(X_train, y_train)

# Evaluar en datos de prueba
print("\nEvaluación en datos de prueba:")
y_pred = pipeline.evaluar_modelo(X_test, y_test)
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene usar un pipeline?
- ¿Cómo afecta la regularización al rendimiento?
- ¿Qué pasos adicionales podrías agregar?

---

## 🌟 Ejercicio 6: Evaluación Avanzada de Modelos (Nivel Senior)

### Objetivo
Implementar técnicas avanzadas de evaluación y comparación de modelos.

### Tarea
Evalúa múltiples modelos usando diferentes métricas y técnicas de validación.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score, learning_curve
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

def evaluacion_avanzada_modelos(X, y):
    """
    Evalúa múltiples modelos de regresión.
    """
    # Definir modelos
    modelos = {
        'Linear Regression': LinearRegression(),
        'Ridge': Ridge(alpha=1.0),
        'Lasso': Lasso(alpha=0.1),
        'ElasticNet': ElasticNet(alpha=0.1, l1_ratio=0.5),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
        'SVR': SVR(kernel='rbf', C=1.0, gamma='scale')
    }
    
    # Escalar datos
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    resultados = {}
    
    for nombre, modelo in modelos.items():
        print(f"\nEvaluando {nombre}...")
        
        # Validación cruzada
        cv_scores = cross_val_score(modelo, X_scaled, y, cv=5, scoring='r2')
        
        # Métricas adicionales
        cv_mse = cross_val_score(modelo, X_scaled, y, cv=5, scoring='neg_mean_squared_error')
        cv_mae = cross_val_score(modelo, X_scaled, y, cv=5, scoring='neg_mean_absolute_error')
        
        resultados[nombre] = {
            'r2_mean': cv_scores.mean(),
            'r2_std': cv_scores.std(),
            'mse_mean': -cv_mse.mean(),
            'mse_std': cv_mse.std(),
            'mae_mean': -cv_mae.mean(),
            'mae_std': cv_mae.std()
        }
        
        print(f"  R²: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        print(f"  MSE: {-cv_mse.mean():.4f} (+/- {cv_mse.std() * 2:.4f})")
        print(f"  MAE: {-cv_mae.mean():.4f} (+/- {cv_mae.std() * 2:.4f})")
    
    # Crear DataFrame de resultados
    df_resultados = pd.DataFrame(resultados).T
    
    # Visualización
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # R²
    axes[0, 0].bar(df_resultados.index, df_resultados['r2_mean'], yerr=df_resultados['r2_std'])
    axes[0, 0].set_title('R² Score')
    axes[0, 0].set_ylabel('R²')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # MSE
    axes[0, 1].bar(df_resultados.index, df_resultados['mse_mean'], yerr=df_resultados['mse_std'])
    axes[0, 1].set_title('Mean Squared Error')
    axes[0, 1].set_ylabel('MSE')
    axes[0, 1].tick_params(axis='x', rotation=45)
    
    # MAE
    axes[1, 0].bar(df_resultados.index, df_resultados['mae_mean'], yerr=df_resultados['mae_std'])
    axes[1, 0].set_title('Mean Absolute Error')
    axes[1, 0].set_ylabel('MAE')
    axes[1, 0].tick_params(axis='x', rotation=45)
    
    # Comparación de métricas
    axes[1, 1].plot(df_resultados.index, df_resultados['r2_mean'], 'o-', label='R²')
    axes[1, 1].plot(df_resultados.index, df_resultados['mse_mean']/df_resultados['mse_mean'].max(), 's-', label='MSE (normalizado)')
    axes[1, 1].set_title('Comparación de Métricas')
    axes[1, 1].set_ylabel('Valor Normalizado')
    axes[1, 1].tick_params(axis='x', rotation=45)
    axes[1, 1].legend()
    
    plt.tight_layout()
    plt.show()
    
    # Encontrar mejor modelo
    mejor_modelo = df_resultados['r2_mean'].idxmax()
    print(f"\n🏆 Mejor modelo: {mejor_modelo}")
    print(f"R²: {df_resultados.loc[mejor_modelo, 'r2_mean']:.4f}")
    
    return df_resultados, mejor_modelo

# Crear datos de ejemplo
np.random.seed(42)
n_samples = 1000

datos = {
    'tamaño': np.random.normal(100, 30, n_samples),
    'habitaciones': np.random.poisson(3, n_samples),
    'baños': np.random.poisson(2, n_samples),
    'antiguedad': np.random.uniform(0, 50, n_samples),
    'calidad': np.random.choice(['baja', 'media', 'alta'], n_samples)
}

# Precio basado en múltiples factores
precio = (2000 * datos['tamaño'] + 
          50000 * datos['habitaciones'] + 
          30000 * datos['baños'] - 
          1000 * datos['antiguedad'] + 
          np.random.normal(0, 50000, n_samples))

datos['precio'] = precio
df = pd.DataFrame(datos)

# Codificar variable categórica
df = pd.get_dummies(df, columns=['calidad'])

# Separar características y objetivo
X = df.drop('precio', axis=1)
y = df['precio']

# Ejecutar evaluación
resultados, mejor_modelo = evaluacion_avanzada_modelos(X, y)
```

### Preguntas de Reflexión
- ¿Qué modelo obtuvo mejor rendimiento?
- ¿Cómo interpretas las diferentes métricas?
- ¿Qué factores consideras al elegir un modelo?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 4: Algoritmos de Regresión**. 

### 📋 Resumen de lo Aprendido:
- ✅ **Regresión lineal simple** y múltiple
- ✅ **Regresión polinomial** para relaciones no lineales
- ✅ **Regresión regularizada** (Ridge, Lasso)
- ✅ **Pipelines completos** de regresión
- ✅ **Evaluación avanzada** de modelos
- ✅ **Comparación de algoritmos** de regresión

### 🚀 Próximos Pasos:
1. **Practica** con los ejercicios hasta dominarlos
2. **Experimenta** con diferentes datasets
3. **Aplica** estos algoritmos a proyectos reales
4. **Continúa** con la siguiente clase del curso

### 💡 Consejos:
- Ejecuta cada ejercicio paso a paso
- Modifica los parámetros para ver cómo cambian los resultados
- Documenta tus observaciones y aprendizajes
- Comparte tus dudas en la comunidad

¡Sigue así! Estás construyendo una base sólida en algoritmos de regresión. 🎯
