# Ejercicios Prácticos - Clase 2: Introducción a Machine Learning

## 🎯 Objetivo
Aplicar los conceptos fundamentales de Machine Learning a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: Tu Primera Predicción (Nivel Básico)

### Objetivo
Crear tu primera función de predicción simple y entender el concepto básico de aprendizaje.

### Tarea
Implementa una función que prediga el precio de una casa basándose en su tamaño (área en metros cuadrados).

```python
import numpy as np
import matplotlib.pyplot as plt

# Datos de ejemplo: (área_m2, precio_miles_dolares)
datos_casas = [
    (50, 100),   # 50m² = $100,000
    (80, 150),   # 80m² = $150,000
    (120, 200),  # 120m² = $200,000
    (150, 250),  # 150m² = $250,000
    (200, 300)   # 200m² = $300,000
]

def predecir_precio_simple(area_m2):
    """
    Predice el precio de una casa basándose en su área.
    Usa una regla simple: $1,000 por metro cuadrado.
    """
    precio_predicho = area_m2 * 1000
    return precio_predicho

# Tu código aquí:
# 1. Calcula el precio predicho para una casa de 100m²
# 2. Calcula el precio predicho para una casa de 180m²
# 3. Compara con los datos reales y calcula el error

# Respuestas esperadas:
# Casa de 100m²: $100,000
# Casa de 180m²: $180,000
```

### Preguntas de Reflexión
- ¿Qué tipo de aprendizaje es este? ¿Supervisado o no supervisado?
- ¿Cuáles son las características (features) y las etiquetas (labels)?
- ¿Qué limitaciones tiene este modelo simple?

---

## 🔍 Ejercicio 2: Clasificación Básica (Nivel Básico-Intermedio)

### Objetivo
Implementar un clasificador simple y entender la diferencia entre clasificación y regresión.

### Tarea
Crea un clasificador que determine si una persona puede obtener un préstamo basándose en su edad e ingresos.

```python
import numpy as np

def clasificar_prestamo(edad, ingresos_mensuales):
    """
    Clasifica si una persona puede obtener un préstamo.
    Reglas simples:
    - Debe ser mayor de 18 años
    - Debe tener ingresos superiores a $2,000 mensuales
    """
    if edad >= 18 and ingresos_mensuales >= 2000:
        return "APROBADO"
    else:
        return "RECHAZADO"

# Datos de prueba
personas = [
    (25, 3000),  # Joven con buenos ingresos
    (17, 2500),  # Menor de edad
    (30, 1500),  # Adulto con ingresos bajos
    (45, 5000),  # Adulto con ingresos altos
    (22, 1800)   # Joven con ingresos bajos
]

# Tu código aquí:
# 1. Clasifica cada persona
# 2. Calcula el porcentaje de aprobaciones
# 3. Identifica qué regla es más restrictiva

# Respuestas esperadas:
# 25 años, $3000: APROBADO
# 17 años, $2500: RECHAZADO
# 30 años, $1500: RECHAZADO
# 45 años, $5000: APROBADO
# 22 años, $1800: RECHAZADO
# Porcentaje de aprobación: 40%
```

### Preguntas de Reflexión
- ¿Qué tipo de aprendizaje es este?
- ¿Cuáles son las características de entrada?
- ¿Cuál es la salida del modelo?
- ¿Cómo podrías mejorar este clasificador?

---

## 📊 Ejercicio 3: Análisis de Overfitting (Nivel Intermedio)

### Objetivo
Visualizar y entender el concepto de overfitting a través de un ejemplo práctico.

### Tarea
Crea un modelo que se ajuste demasiado a los datos de entrenamiento y observa cómo se comporta con datos nuevos.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_squared_error

# Generar datos sintéticos
np.random.seed(42)
X = np.linspace(0, 10, 20)
y_real = 2 * X + 1 + np.random.normal(0, 0.5, 20)

# Dividir en entrenamiento y prueba
X_train, X_test = X[:15], X[15:]
y_train, y_test = y_real[:15], y_real[15:]

def crear_modelo_complejo(X_train, y_train, grado=15):
    """
    Crea un modelo polinomial que puede sufrir overfitting.
    """
    poly = PolynomialFeatures(degree=grado)
    X_poly = poly.fit_transform(X_train.reshape(-1, 1))
    
    model = LinearRegression()
    model.fit(X_poly, y_train)
    return model, poly

# Tu código aquí:
# 1. Crea un modelo polinomial de grado 15
# 2. Calcula el error en datos de entrenamiento
# 3. Calcula el error en datos de prueba
# 4. Compara los errores y explica el overfitting

# Visualización
plt.figure(figsize=(12, 5))

# Subplot 1: Datos de entrenamiento
plt.subplot(1, 2, 1)
plt.scatter(X_train, y_train, color='blue', label='Datos de entrenamiento')
plt.title('Modelo en datos de entrenamiento')
plt.xlabel('X')
plt.ylabel('y')
plt.legend()

# Subplot 2: Datos de prueba
plt.subplot(1, 2, 2)
plt.scatter(X_test, y_test, color='red', label='Datos de prueba')
plt.title('Modelo en datos de prueba')
plt.xlabel('X')
plt.ylabel('y')
plt.legend()

plt.tight_layout()
plt.show()
```

### Preguntas de Reflexión
- ¿Qué observas en la diferencia de errores entre entrenamiento y prueba?
- ¿Por qué el modelo funciona bien en entrenamiento pero mal en prueba?
- ¿Cómo podrías solucionar este problema?

---

## 🎯 Ejercicio 4: Bias-Variance Tradeoff (Nivel Avanzado)

### Objetivo
Implementar diferentes modelos para entender el tradeoff entre sesgo y varianza.

### Tarea
Compara modelos de diferentes complejidades y analiza su comportamiento.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split

# Generar datos con ruido
np.random.seed(42)
X = np.linspace(0, 10, 100)
y_true = 3 * np.sin(X) + 2
y_noisy = y_true + np.random.normal(0, 0.5, 100)

# Dividir datos
X_train, X_test, y_train, y_test = train_test_split(
    X.reshape(-1, 1), y_noisy, test_size=0.3, random_state=42
)

def evaluar_modelo(model, X_train, y_train, X_test, y_test, nombre):
    """
    Evalúa un modelo y calcula métricas de sesgo y varianza.
    """
    # Entrenar modelo
    model.fit(X_train, y_train)
    
    # Predicciones
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    # Métricas
    mse_train = mean_squared_error(y_train, y_pred_train)
    mse_test = mean_squared_error(y_test, y_pred_test)
    
    print(f"{nombre}:")
    print(f"  MSE Entrenamiento: {mse_train:.4f}")
    print(f"  MSE Prueba: {mse_test:.4f}")
    print(f"  Diferencia: {abs(mse_test - mse_train):.4f}")
    print()
    
    return model, y_pred_train, y_pred_test

# Tu código aquí:
# 1. Crea y evalúa un modelo de regresión lineal
# 2. Crea y evalúa un modelo Ridge con regularización
# 3. Crea y evalúa un Random Forest
# 4. Analiza cuál modelo tiene mejor balance sesgo-varianza

# Modelos a evaluar
modelos = [
    (LinearRegression(), "Regresión Lineal"),
    (Ridge(alpha=1.0), "Ridge (Regularización)"),
    (RandomForestRegressor(n_estimators=100, random_state=42), "Random Forest")
]

# Evaluar cada modelo
resultados = []
for modelo, nombre in modelos:
    resultado = evaluar_modelo(modelo, X_train, y_train, X_test, y_test, nombre)
    resultados.append((nombre, resultado))
```

### Preguntas de Reflexión
- ¿Qué modelo tiene menor sesgo? ¿Cuál tiene menor varianza?
- ¿Cómo afecta la regularización al tradeoff sesgo-varianza?
- ¿Qué modelo elegirías para este problema y por qué?

---

## 🚀 Ejercicio 5: Pipeline de Machine Learning (Nivel Senior)

### Objetivo
Implementar un pipeline completo de Machine Learning con preprocesamiento, entrenamiento y evaluación.

### Tarea
Crea un sistema completo que procese datos, entrene un modelo y evalúe su rendimiento.

```python
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

class PipelineML:
    """
    Pipeline completo de Machine Learning.
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False
    
    def preprocesar_datos(self, X, y=None, is_training=True):
        """
        Preprocesa los datos de entrada.
        """
        if is_training:
            # Escalar características numéricas
            X_scaled = self.scaler.fit_transform(X)
            
            # Codificar etiquetas si existen
            if y is not None:
                y_encoded = self.label_encoder.fit_transform(y)
                return X_scaled, y_encoded
            return X_scaled
        else:
            # Aplicar transformaciones aprendidas
            X_scaled = self.scaler.transform(X)
            return X_scaled
    
    def entrenar(self, X, y):
        """
        Entrena el modelo.
        """
        X_procesado, y_procesado = self.preprocesar_datos(X, y, is_training=True)
        self.model.fit(X_procesado, y_procesado)
        self.is_trained = True
        print("Modelo entrenado exitosamente!")
    
    def predecir(self, X):
        """
        Realiza predicciones.
        """
        if not self.is_trained:
            raise ValueError("El modelo debe ser entrenado primero!")
        
        X_procesado = self.preprocesar_datos(X, is_training=False)
        predicciones = self.model.predict(X_procesado)
        return predicciones
    
    def evaluar(self, X, y):
        """
        Evalúa el rendimiento del modelo.
        """
        if not self.is_trained:
            raise ValueError("El modelo debe ser entrenado primero!")
        
        predicciones = self.predecir(X)
        
        # Métricas de evaluación
        print("Reporte de Clasificación:")
        print(classification_report(y, predicciones))
        
        # Matriz de confusión
        cm = confusion_matrix(y, predicciones)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title('Matriz de Confusión')
        plt.ylabel('Valor Real')
        plt.xlabel('Valor Predicho')
        plt.show()
        
        return predicciones

# Generar datos sintéticos para clasificación
np.random.seed(42)
n_muestras = 1000

# Características: edad, ingresos, historial_credito
edad = np.random.normal(35, 10, n_muestras)
ingresos = np.random.normal(50000, 20000, n_muestras)
historial_credito = np.random.normal(700, 100, n_muestras)

# Crear DataFrame
datos = pd.DataFrame({
    'edad': edad,
    'ingresos': ingresos,
    'historial_credito': historial_credito
})

# Crear etiquetas (aprobación de préstamo)
# Regla: aprobado si ingresos > 45000 y historial > 650
etiquetas = ((datos['ingresos'] > 45000) & (datos['historial_credito'] > 650)).astype(int)

# Tu código aquí:
# 1. Crea una instancia del pipeline
# 2. Divide los datos en entrenamiento y prueba
# 3. Entrena el modelo
# 4. Evalúa el rendimiento
# 5. Realiza predicciones en nuevos datos

# Crear pipeline
pipeline = PipelineML()

# Dividir datos
X_train, X_test, y_train, y_test = train_test_split(
    datos, etiquetas, test_size=0.2, random_state=42
)

# Entrenar modelo
pipeline.entrenar(X_train, y_train)

# Evaluar rendimiento
predicciones = pipeline.evaluar(X_test, y_test)

# Predicciones en nuevos datos
nuevos_datos = pd.DataFrame({
    'edad': [25, 45, 30],
    'ingresos': [60000, 35000, 55000],
    'historial_credito': [750, 600, 720]
})

print("\nPredicciones en nuevos datos:")
for i, (_, fila) in enumerate(nuevos_datos.iterrows()):
    pred = pipeline.predecir(fila.values.reshape(1, -1))[0]
    estado = "APROBADO" if pred == 1 else "RECHAZADO"
    print(f"Persona {i+1}: {estado}")
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene usar un pipeline estructurado?
- ¿Cómo podrías mejorar este pipeline?
- ¿Qué métricas son más importantes para este problema?

---

## 🌟 Ejercicio 6: Optimización de Hiperparámetros (Nivel Senior)

### Objetivo
Implementar técnicas avanzadas de optimización de hiperparámetros.

### Tarea
Optimiza los hiperparámetros de un modelo usando Grid Search y Random Search.

```python
import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split, GridSearchCV, RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
import time

# Generar dataset sintético
X, y = make_classification(
    n_samples=1000,
    n_features=20,
    n_informative=15,
    n_redundant=5,
    n_classes=2,
    random_state=42
)

# Dividir datos
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

def optimizar_grid_search():
    """
    Optimiza hiperparámetros usando Grid Search.
    """
    print("🔍 Optimizando con Grid Search...")
    
    # Definir espacio de búsqueda
    param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [10, 20, None],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4]
    }
    
    # Crear modelo base
    rf = RandomForestClassifier(random_state=42)
    
    # Grid Search
    inicio = time.time()
    grid_search = GridSearchCV(
        rf, param_grid, cv=5, scoring='accuracy', n_jobs=-1
    )
    grid_search.fit(X_train, y_train)
    tiempo_grid = time.time() - inicio
    
    # Resultados
    print(f"⏱️  Tiempo Grid Search: {tiempo_grid:.2f} segundos")
    print(f"🎯 Mejor puntuación: {grid_search.best_score_:.4f}")
    print(f"🔧 Mejores parámetros: {grid_search.best_params_}")
    
    # Evaluar en datos de prueba
    y_pred = grid_search.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"📊 Accuracy en prueba: {accuracy:.4f}")
    
    return grid_search

def optimizar_random_search():
    """
    Optimiza hiperparámetros usando Random Search.
    """
    print("\n🎲 Optimizando con Random Search...")
    
    # Definir espacio de búsqueda
    param_dist = {
        'n_estimators': [50, 100, 150, 200, 250, 300],
        'max_depth': [5, 10, 15, 20, 25, None],
        'min_samples_split': [2, 3, 4, 5, 6, 7, 8, 9, 10],
        'min_samples_leaf': [1, 2, 3, 4, 5],
        'max_features': ['sqrt', 'log2', None]
    }
    
    # Crear modelo base
    rf = RandomForestClassifier(random_state=42)
    
    # Random Search
    inicio = time.time()
    random_search = RandomizedSearchCV(
        rf, param_dist, n_iter=50, cv=5, scoring='accuracy', 
        n_jobs=-1, random_state=42
    )
    random_search.fit(X_train, y_train)
    tiempo_random = time.time() - inicio
    
    # Resultados
    print(f"⏱️  Tiempo Random Search: {tiempo_random:.2f} segundos")
    print(f"🎯 Mejor puntuación: {random_search.best_score_:.4f}")
    print(f"🔧 Mejores parámetros: {random_search.best_params_}")
    
    # Evaluar en datos de prueba
    y_pred = random_search.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"📊 Accuracy en prueba: {accuracy:.4f}")
    
    return random_search

def comparar_metodos():
    """
    Compara Grid Search vs Random Search.
    """
    print("🚀 COMPARACIÓN DE MÉTODOS DE OPTIMIZACIÓN")
    print("=" * 50)
    
    # Grid Search
    grid_result = optimizar_grid_search()
    
    # Random Search
    random_result = optimizar_random_search()
    
    # Comparación
    print("\n📈 COMPARACIÓN FINAL:")
    print("-" * 30)
    
    if grid_result.best_score_ > random_result.best_score_:
        print("🏆 Grid Search obtuvo mejor puntuación")
    elif random_result.best_score_ > grid_result.best_score_:
        print("🏆 Random Search obtuvo mejor puntuación")
    else:
        print("🤝 Ambos métodos obtuvieron la misma puntuación")
    
    # Comparar tiempo
    tiempo_grid = grid_result.cv_results_['mean_fit_time'].sum()
    tiempo_random = random_result.cv_results_['mean_fit_time'].sum()
    
    print(f"⏱️  Tiempo total Grid Search: {tiempo_grid:.2f} segundos")
    print(f"⏱️  Tiempo total Random Search: {tiempo_random:.2f} segundos")
    
    if tiempo_random < tiempo_grid:
        print("⚡ Random Search fue más rápido")
    else:
        print("⚡ Grid Search fue más rápido")

# Tu código aquí:
# 1. Ejecuta la comparación de métodos
# 2. Analiza los resultados
# 3. Identifica cuál método es mejor para este problema

# Ejecutar comparación
comparar_metodos()
```

### Preguntas de Reflexión
- ¿Cuál método encontró mejores hiperparámetros?
- ¿Cuál fue más rápido?
- ¿Cuándo preferirías usar Grid Search vs Random Search?
- ¿Cómo podrías mejorar aún más la optimización?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 2: Introducción a Machine Learning**. 

### 📋 Resumen de lo Aprendido:
- ✅ **Conceptos fundamentales** de ML (supervisado, no supervisado)
- ✅ **Tipos de problemas** (clasificación, regresión)
- ✅ **Overfitting y underfitting** con ejemplos prácticos
- ✅ **Bias-variance tradeoff** y su impacto
- ✅ **Pipelines completos** de Machine Learning
- ✅ **Optimización de hiperparámetros** avanzada

### 🚀 Próximos Pasos:
1. **Practica** con los ejercicios hasta dominarlos
2. **Experimenta** modificando parámetros y datos
3. **Aplica** estos conceptos a problemas reales
4. **Continúa** con la siguiente clase del curso

### 💡 Consejos:
- Ejecuta cada ejercicio paso a paso
- Modifica los parámetros para ver cómo cambian los resultados
- Documenta tus observaciones y aprendizajes
- Comparte tus dudas en la comunidad

¡Sigue así! Estás construyendo una base sólida en Machine Learning. 🎯
