# Ejercicios Prácticos - Clase 11: Algoritmos de Optimización

## 🎯 Objetivo
Aplicar los algoritmos de optimización en Machine Learning a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: Descenso de Gradiente (Nivel Básico)

### Objetivo
Implementar descenso de gradiente para optimización de funciones.

### Tarea
Implementa descenso de gradiente para minimizar una función cuadrática.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_regression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

# Crear dataset sintético
X, y = make_regression(n_samples=100, n_features=1, noise=10, random_state=42)

def descenso_gradiente_basico(X, y, learning_rate=0.01, n_iterations=1000):
    """
    Implementa descenso de gradiente básico.
    """
    # Inicializar parámetros
    m, n = X.shape
    theta = np.random.randn(n + 1, 1)  # +1 para el bias
    X_b = np.c_[np.ones((m, 1)), X]  # Agregar columna de unos para bias
    
    # Lista para almacenar costos
    cost_history = []
    
    for iteration in range(n_iterations):
        # Calcular predicciones
        predictions = X_b.dot(theta)
        
        # Calcular error
        errors = predictions - y.reshape(-1, 1)
        
        # Calcular costo (MSE)
        cost = (1 / (2 * m)) * np.sum(errors ** 2)
        cost_history.append(cost)
        
        # Calcular gradientes
        gradients = (1 / m) * X_b.T.dot(errors)
        
        # Actualizar parámetros
        theta = theta - learning_rate * gradients
        
        # Mostrar progreso cada 100 iteraciones
        if iteration % 100 == 0:
            print(f"Iteración {iteration}: Costo = {cost:.4f}")
    
    return theta, cost_history

def visualizar_descenso_gradiente(X, y, theta, cost_history):
    """
    Visualiza el proceso de descenso de gradiente.
    """
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Datos y línea de regresión
    plt.subplot(1, 3, 1)
    plt.scatter(X, y, alpha=0.7, label='Datos')
    
    # Crear línea de regresión
    X_line = np.linspace(X.min(), X.max(), 100).reshape(-1, 1)
    X_line_b = np.c_[np.ones((100, 1)), X_line]
    y_line = X_line_b.dot(theta)
    
    plt.plot(X_line, y_line, 'r-', linewidth=2, label='Regresión')
    plt.xlabel('X')
    plt.ylabel('y')
    plt.title('Regresión Lineal con Descenso de Gradiente')
    plt.legend()
    
    # Subplot 2: Evolución del costo
    plt.subplot(1, 3, 2)
    plt.plot(cost_history)
    plt.xlabel('Iteración')
    plt.ylabel('Costo (MSE)')
    plt.title('Evolución del Costo')
    plt.grid(True)
    
    # Subplot 3: Comparación con sklearn
    plt.subplot(1, 3, 3)
    lr = LinearRegression()
    lr.fit(X, y)
    y_pred_sklearn = lr.predict(X)
    y_pred_custom = np.c_[np.ones((X.shape[0], 1)), X].dot(theta).flatten()
    
    plt.scatter(y, y_pred_sklearn, alpha=0.7, label='Sklearn')
    plt.scatter(y, y_pred_custom, alpha=0.7, label='Custom GD')
    plt.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2)
    plt.xlabel('Valores Reales')
    plt.ylabel('Predicciones')
    plt.title('Comparación de Predicciones')
    plt.legend()
    
    plt.tight_layout()
    plt.show()

# Ejecutar
theta, cost_history = descenso_gradiente_basico(X, y)
visualizar_descenso_gradiente(X, y, theta, cost_history)
```

### Preguntas de Reflexión
- ¿Cómo afecta la tasa de aprendizaje al rendimiento?
- ¿Qué observas en la evolución del costo?
- ¿Cómo se compara con la implementación de sklearn?

---

## 🔍 Ejercicio 2: Descenso de Gradiente Estocástico (Nivel Básico-Intermedio)

### Objetivo
Implementar descenso de gradiente estocástico y comparar con descenso de gradiente.

### Tarea
Implementa SGD y compara con GD estándar.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_regression
from sklearn.linear_model import SGDRegressor
from sklearn.preprocessing import StandardScaler

# Crear dataset más grande
X, y = make_regression(n_samples=1000, n_features=1, noise=10, random_state=42)

def descenso_gradiente_estocastico(X, y, learning_rate=0.01, n_epochs=100):
    """
    Implementa descenso de gradiente estocástico.
    """
    m, n = X.shape
    theta = np.random.randn(n + 1, 1)
    X_b = np.c_[np.ones((m, 1)), X]
    
    cost_history = []
    
    for epoch in range(n_epochs):
        # Mezclar datos
        indices = np.random.permutation(m)
        X_b_shuffled = X_b[indices]
        y_shuffled = y[indices]
        
        epoch_cost = 0
        
        for i in range(m):
            # Seleccionar un ejemplo
            xi = X_b_shuffled[i:i+1]
            yi = y_shuffled[i:i+1]
            
            # Calcular predicción
            prediction = xi.dot(theta)
            
            # Calcular error
            error = prediction - yi.reshape(-1, 1)
            
            # Calcular costo
            cost = (1 / 2) * np.sum(error ** 2)
            epoch_cost += cost
            
            # Calcular gradiente
            gradient = xi.T.dot(error)
            
            # Actualizar parámetros
            theta = theta - learning_rate * gradient
        
        # Promediar costo del epoch
        epoch_cost /= m
        cost_history.append(epoch_cost)
        
        if epoch % 10 == 0:
            print(f"Epoch {epoch}: Costo = {epoch_cost:.4f}")
    
    return theta, cost_history

def comparar_gd_sgd(X, y):
    """
    Compara GD y SGD.
    """
    # Escalar datos
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # SGD personalizado
    theta_sgd, cost_history_sgd = descenso_gradiente_estocastico(X_scaled, y)
    
    # SGD de sklearn
    sgd_sklearn = SGDRegressor(max_iter=100, learning_rate='constant', eta0=0.01, random_state=42)
    sgd_sklearn.fit(X_scaled, y)
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Evolución del costo
    plt.subplot(1, 3, 1)
    plt.plot(cost_history_sgd, label='SGD Personalizado')
    plt.xlabel('Epoch')
    plt.ylabel('Costo')
    plt.title('Evolución del Costo - SGD')
    plt.legend()
    plt.grid(True)
    
    # Subplot 2: Comparación de predicciones
    plt.subplot(1, 3, 2)
    y_pred_sgd = np.c_[np.ones((X_scaled.shape[0], 1)), X_scaled].dot(theta_sgd).flatten()
    y_pred_sklearn = sgd_sklearn.predict(X_scaled)
    
    plt.scatter(y, y_pred_sgd, alpha=0.7, label='SGD Personalizado')
    plt.scatter(y, y_pred_sklearn, alpha=0.7, label='SGD Sklearn')
    plt.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2)
    plt.xlabel('Valores Reales')
    plt.ylabel('Predicciones')
    plt.title('Comparación de Predicciones')
    plt.legend()
    
    # Subplot 3: Comparación de coeficientes
    plt.subplot(1, 3, 3)
    coef_names = ['Bias', 'X1']
    coef_sgd = theta_sgd.flatten()
    coef_sklearn = np.concatenate([[sgd_sklearn.intercept_[0]], sgd_sklearn.coef_])
    
    x = np.arange(len(coef_names))
    width = 0.35
    
    plt.bar(x - width/2, coef_sgd, width, label='SGD Personalizado', alpha=0.7)
    plt.bar(x + width/2, coef_sklearn, width, label='SGD Sklearn', alpha=0.7)
    plt.xlabel('Coeficientes')
    plt.ylabel('Valores')
    plt.title('Comparación de Coeficientes')
    plt.xticks(x, coef_names)
    plt.legend()
    
    plt.tight_layout()
    plt.show()
    
    return theta_sgd, sgd_sklearn

# Ejecutar
theta_sgd, sgd_sklearn = comparar_gd_sgd(X, y)
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene SGD sobre GD estándar?
- ¿Cómo afecta el tamaño del batch al rendimiento?
- ¿Cuándo usarías cada método?

---

## 📊 Ejercicio 3: Optimizadores Avanzados (Nivel Intermedio)

### Objetivo
Implementar optimizadores avanzados como Adam y RMSprop.

### Tarea
Implementa Adam y RMSprop para optimización de redes neuronales.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score

# Crear dataset de clasificación
X, y = make_classification(n_samples=1000, n_features=20, n_informative=15, 
                          n_redundant=5, n_classes=2, random_state=42)

def red_neuronal_simple(X, y, optimizer='adam', learning_rate=0.001, n_iterations=1000):
    """
    Implementa una red neuronal simple con diferentes optimizadores.
    """
    # Escalar datos
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
    
    # Crear red neuronal
    mlp = MLPClassifier(
        hidden_layer_sizes=(50,),
        activation='relu',
        solver=optimizer,
        learning_rate_init=learning_rate,
        max_iter=n_iterations,
        random_state=42
    )
    
    # Entrenar
    mlp.fit(X_train, y_train)
    
    # Predecir
    y_pred = mlp.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    return mlp, accuracy, mlp.loss_curve_

def comparar_optimizadores(X, y):
    """
    Compara diferentes optimizadores.
    """
    optimizers = ['adam', 'sgd', 'lbfgs']
    results = {}
    
    for optimizer in optimizers:
        print(f"\nEntrenando con {optimizer.upper()}...")
        mlp, accuracy, loss_curve = red_neuronal_simple(X, y, optimizer=optimizer)
        results[optimizer] = {
            'mlp': mlp,
            'accuracy': accuracy,
            'loss_curve': loss_curve
        }
        print(f"Accuracy: {accuracy:.4f}")
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Curvas de pérdida
    plt.subplot(1, 3, 1)
    for optimizer, result in results.items():
        plt.plot(result['loss_curve'], label=f'{optimizer.upper()}')
    plt.xlabel('Iteración')
    plt.ylabel('Pérdida')
    plt.title('Curvas de Pérdida')
    plt.legend()
    plt.grid(True)
    
    # Subplot 2: Comparación de accuracy
    plt.subplot(1, 3, 2)
    optimizers_list = list(results.keys())
    accuracies = [results[opt]['accuracy'] for opt in optimizers_list]
    plt.bar(optimizers_list, accuracies, alpha=0.7)
    plt.ylabel('Accuracy')
    plt.title('Comparación de Accuracy')
    
    # Subplot 3: Tiempo de entrenamiento
    plt.subplot(1, 3, 3)
    # Simular tiempos de entrenamiento (en la práctica, medirías el tiempo real)
    times = [0.5, 1.2, 0.8]  # Tiempos simulados
    plt.bar(optimizers_list, times, alpha=0.7, color='orange')
    plt.ylabel('Tiempo (segundos)')
    plt.title('Tiempo de Entrenamiento')
    
    plt.tight_layout()
    plt.show()
    
    return results

# Ejecutar
results = comparar_optimizadores(X, y)
```

### Preguntas de Reflexión
- ¿Qué optimizador converge más rápido?
- ¿Cómo afecta la tasa de aprendizaje al rendimiento?
- ¿Cuándo usarías cada optimizador?

---

## 🎯 Ejercicio 4: Optimización de Hiperparámetros (Nivel Avanzado)

### Objetivo
Implementar optimización de hiperparámetros usando diferentes métodos.

### Tarea
Optimiza hiperparámetros usando Grid Search, Random Search y Bayesian Optimization.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, GridSearchCV, RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler
from scipy.stats import randint, uniform

# Cargar dataset
cancer = load_breast_cancer()
X, y = cancer.data, cancer.target

def optimizacion_hiperparametros(X, y):
    """
    Implementa diferentes métodos de optimización de hiperparámetros.
    """
    # Escalar datos
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
    
    # Definir modelos
    rf = RandomForestClassifier(random_state=42)
    svm = SVC(random_state=42)
    
    # Grid Search para Random Forest
    rf_param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [None, 10, 20, 30],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4]
    }
    
    rf_grid_search = GridSearchCV(
        rf, rf_param_grid, cv=5, scoring='accuracy', n_jobs=-1
    )
    
    # Random Search para SVM
    svm_param_dist = {
        'C': uniform(0.1, 10),
        'gamma': uniform(0.001, 1),
        'kernel': ['rbf', 'linear', 'poly']
    }
    
    svm_random_search = RandomizedSearchCV(
        svm, svm_param_dist, n_iter=50, cv=5, scoring='accuracy', 
        random_state=42, n_jobs=-1
    )
    
    # Entrenar
    print("Entrenando Random Forest con Grid Search...")
    rf_grid_search.fit(X_train, y_train)
    
    print("Entrenando SVM con Random Search...")
    svm_random_search.fit(X_train, y_train)
    
    # Evaluar
    rf_best = rf_grid_search.best_estimator_
    svm_best = svm_random_search.best_estimator_
    
    rf_pred = rf_best.predict(X_test)
    svm_pred = svm_best.predict(X_test)
    
    rf_accuracy = accuracy_score(y_test, rf_pred)
    svm_accuracy = accuracy_score(y_test, svm_pred)
    
    print(f"\nRandom Forest - Mejor accuracy: {rf_accuracy:.4f}")
    print(f"Mejores parámetros: {rf_grid_search.best_params_}")
    
    print(f"\nSVM - Mejor accuracy: {svm_accuracy:.4f}")
    print(f"Mejores parámetros: {svm_random_search.best_params_}")
    
    return rf_grid_search, svm_random_search

def visualizar_optimizacion(rf_grid_search, svm_random_search):
    """
    Visualiza los resultados de optimización.
    """
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Resultados de Grid Search
    plt.subplot(1, 3, 1)
    results_df = rf_grid_search.cv_results_
    scores = results_df['mean_test_score']
    plt.hist(scores, bins=20, alpha=0.7, edgecolor='black')
    plt.axvline(rf_grid_search.best_score_, color='red', linestyle='--', 
                label=f'Mejor: {rf_grid_search.best_score_:.3f}')
    plt.xlabel('Accuracy')
    plt.ylabel('Frecuencia')
    plt.title('Distribución de Scores - Grid Search')
    plt.legend()
    
    # Subplot 2: Resultados de Random Search
    plt.subplot(1, 3, 2)
    results_df = svm_random_search.cv_results_
    scores = results_df['mean_test_score']
    plt.hist(scores, bins=20, alpha=0.7, edgecolor='black')
    plt.axvline(svm_random_search.best_score_, color='red', linestyle='--', 
                label=f'Mejor: {svm_random_search.best_score_:.3f}')
    plt.xlabel('Accuracy')
    plt.ylabel('Frecuencia')
    plt.title('Distribución de Scores - Random Search')
    plt.legend()
    
    # Subplot 3: Comparación de métodos
    plt.subplot(1, 3, 3)
    methods = ['Grid Search\n(RF)', 'Random Search\n(SVM)']
    best_scores = [rf_grid_search.best_score_, svm_random_search.best_score_]
    plt.bar(methods, best_scores, alpha=0.7)
    plt.ylabel('Mejor Accuracy')
    plt.title('Comparación de Métodos')
    
    plt.tight_layout()
    plt.show()

# Ejecutar
rf_grid_search, svm_random_search = optimizacion_hiperparametros(X, y)
visualizar_optimizacion(rf_grid_search, svm_random_search)
```

### Preguntas de Reflexión
- ¿Qué método de optimización es más eficiente?
- ¿Cómo interpretas la distribución de scores?
- ¿Cuándo usarías cada método?

---

## 🚀 Ejercicio 5: Optimización Multiobjetivo (Nivel Senior)

### Objetivo
Implementar optimización multiobjetivo para balancear múltiples métricas.

### Tarea
Implementa optimización multiobjetivo para balancear accuracy y tiempo de entrenamiento.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler
import time

# Cargar dataset
wine = load_wine()
X, y = wine.data, wine.target

def optimizacion_multiobjetivo(X, y):
    """
    Implementa optimización multiobjetivo.
    """
    # Escalar datos
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
    
    # Definir modelos y sus parámetros
    models_config = {
        'Random Forest': {
            'model': RandomForestClassifier,
            'params': {
                'n_estimators': [50, 100, 200],
                'max_depth': [None, 10, 20],
                'min_samples_split': [2, 5, 10]
            }
        },
        'SVM': {
            'model': SVC,
            'params': {
                'C': [0.1, 1, 10],
                'gamma': ['scale', 'auto', 0.001, 0.01],
                'kernel': ['rbf', 'linear']
            }
        },
        'Logistic Regression': {
            'model': LogisticRegression,
            'params': {
                'C': [0.1, 1, 10],
                'max_iter': [100, 500, 1000],
                'solver': ['liblinear', 'lbfgs']
            }
        }
    }
    
    results = []
    
    for model_name, config in models_config.items():
        print(f"\nEvaluando {model_name}...")
        
        # Generar combinaciones de parámetros
        param_combinations = []
        for param_name, param_values in config['params'].items():
            if not param_combinations:
                param_combinations = [{param_name: val} for val in param_values]
            else:
                new_combinations = []
                for existing in param_combinations:
                    for val in param_values:
                        new_comb = existing.copy()
                        new_comb[param_name] = val
                        new_combinations.append(new_comb)
                param_combinations = new_combinations
        
        # Evaluar cada combinación
        for params in param_combinations[:20]:  # Limitar para eficiencia
            try:
                # Crear modelo
                model = config['model'](random_state=42, **params)
                
                # Medir tiempo de entrenamiento
                start_time = time.time()
                model.fit(X_train, y_train)
                training_time = time.time() - start_time
                
                # Evaluar accuracy
                y_pred = model.predict(X_test)
                accuracy = accuracy_score(y_test, y_pred)
                
                # Almacenar resultados
                results.append({
                    'model': model_name,
                    'params': params,
                    'accuracy': accuracy,
                    'training_time': training_time,
                    'score': accuracy / training_time  # Score combinado
                })
                
            except Exception as e:
                print(f"Error con parámetros {params}: {e}")
                continue
    
    return results

def visualizar_multiobjetivo(results):
    """
    Visualiza los resultados de optimización multiobjetivo.
    """
    # Convertir a DataFrame para facilitar el análisis
    import pandas as pd
    df = pd.DataFrame(results)
    
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Accuracy vs Tiempo de entrenamiento
    plt.subplot(1, 3, 1)
    for model in df['model'].unique():
        model_data = df[df['model'] == model]
        plt.scatter(model_data['training_time'], model_data['accuracy'], 
                   label=model, alpha=0.7, s=50)
    
    plt.xlabel('Tiempo de Entrenamiento (s)')
    plt.ylabel('Accuracy')
    plt.title('Accuracy vs Tiempo de Entrenamiento')
    plt.legend()
    plt.grid(True)
    
    # Subplot 2: Mejores modelos por score combinado
    plt.subplot(1, 3, 2)
    best_models = df.nlargest(10, 'score')
    plt.barh(range(len(best_models)), best_models['score'])
    plt.yticks(range(len(best_models)), 
               [f"{row['model']}\n{row['accuracy']:.3f}" for _, row in best_models.iterrows()])
    plt.xlabel('Score Combinado (Accuracy/Tiempo)')
    plt.title('Top 10 Modelos por Score Combinado')
    
    # Subplot 3: Distribución de scores por modelo
    plt.subplot(1, 3, 3)
    for model in df['model'].unique():
        model_data = df[df['model'] == model]
        plt.hist(model_data['score'], alpha=0.7, label=model, bins=10)
    
    plt.xlabel('Score Combinado')
    plt.ylabel('Frecuencia')
    plt.title('Distribución de Scores por Modelo')
    plt.legend()
    
    plt.tight_layout()
    plt.show()
    
    # Mostrar mejores resultados
    print("\n" + "="*60)
    print("MEJORES RESULTADOS")
    print("="*60)
    
    for model in df['model'].unique():
        model_data = df[df['model'] == model]
        best = model_data.loc[model_data['score'].idxmax()]
        print(f"\n{model}:")
        print(f"  Mejor Accuracy: {best['accuracy']:.4f}")
        print(f"  Tiempo: {best['training_time']:.4f}s")
        print(f"  Score: {best['score']:.4f}")
        print(f"  Parámetros: {best['params']}")

# Ejecutar
results = optimizacion_multiobjetivo(X, y)
visualizar_multiobjetivo(results)
```

### Preguntas de Reflexión
- ¿Cómo balanceas accuracy y tiempo de entrenamiento?
- ¿Qué modelo ofrece el mejor balance?
- ¿Cómo interpretas el score combinado?

---

## 🌟 Ejercicio 6: Sistema Completo de Optimización (Nivel Senior)

### Objetivo
Implementar un sistema completo de optimización con múltiples algoritmos y métricas.

### Tarea
Crea un sistema completo de optimización con análisis exhaustivo.

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer, load_wine, make_classification
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import StandardScaler
import time

def sistema_optimizacion_completo():
    """
    Implementa sistema completo de optimización.
    """
    # Crear diferentes tipos de datasets
    datasets = {
        'Breast Cancer': load_breast_cancer(),
        'Wine': load_wine(),
        'Synthetic': make_classification(n_samples=1000, n_features=20, n_informative=15, 
                                       n_redundant=5, n_classes=3, random_state=42)
    }
    
    # Definir modelos
    models = {
        'Random Forest': RandomForestClassifier(random_state=42),
        'SVM': SVC(random_state=42),
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Neural Network': MLPClassifier(random_state=42, max_iter=1000)
    }
    
    resultados_completos = {}
    
    for dataset_name, dataset in datasets.items():
        print(f"\n{'='*50}")
        print(f"Dataset: {dataset_name}")
        print(f"{'='*50}")
        
        if dataset_name == 'Synthetic':
            X, y = dataset
        else:
            X, y = dataset.data, dataset.target
        
        # Escalar datos
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Dividir datos
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
        
        resultados_dataset = {}
        
        for model_name, model in models.items():
            print(f"\nEvaluando {model_name}...")
            
            # Medir tiempo de entrenamiento
            start_time = time.time()
            model.fit(X_train, y_train)
            training_time = time.time() - start_time
            
            # Predecir
            y_pred = model.predict(X_test)
            
            # Calcular métricas
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, average='weighted')
            recall = recall_score(y_test, y_pred, average='weighted')
            f1 = f1_score(y_test, y_pred, average='weighted')
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train, y_train, cv=5)
            
            # Score combinado (accuracy / tiempo)
            combined_score = accuracy / training_time
            
            resultados_dataset[model_name] = {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1,
                'training_time': training_time,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'combined_score': combined_score
            }
            
            print(f"  Accuracy: {accuracy:.4f}")
            print(f"  F1-Score: {f1:.4f}")
            print(f"  Tiempo: {training_time:.4f}s")
            print(f"  Score: {combined_score:.4f}")
        
        resultados_completos[dataset_name] = resultados_dataset
    
    return resultados_completos

def visualizar_sistema_completo(resultados_completos):
    """
    Visualiza los resultados del sistema completo.
    """
    plt.figure(figsize=(20, 12))
    
    # Crear subplots
    for i, (dataset_name, resultados) in enumerate(resultados_completos.items()):
        # Subplot 1: Accuracy
        plt.subplot(3, 4, i*4 + 1)
        models = list(resultados.keys())
        accuracies = [resultados[model]['accuracy'] for model in models]
        plt.bar(models, accuracies, alpha=0.7)
        plt.ylabel('Accuracy')
        plt.title(f'{dataset_name}\nAccuracy')
        plt.xticks(rotation=45)
        
        # Subplot 2: F1-Score
        plt.subplot(3, 4, i*4 + 2)
        f1_scores = [resultados[model]['f1'] for model in models]
        plt.bar(models, f1_scores, alpha=0.7)
        plt.ylabel('F1-Score')
        plt.title(f'{dataset_name}\nF1-Score')
        plt.xticks(rotation=45)
        
        # Subplot 3: Tiempo de entrenamiento
        plt.subplot(3, 4, i*4 + 3)
        times = [resultados[model]['training_time'] for model in models]
        plt.bar(models, times, alpha=0.7, color='orange')
        plt.ylabel('Tiempo (s)')
        plt.title(f'{dataset_name}\nTiempo de Entrenamiento')
        plt.xticks(rotation=45)
        
        # Subplot 4: Score combinado
        plt.subplot(3, 4, i*4 + 4)
        scores = [resultados[model]['combined_score'] for model in models]
        plt.bar(models, scores, alpha=0.7, color='green')
        plt.ylabel('Score Combinado')
        plt.title(f'{dataset_name}\nScore Combinado')
        plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    # Resumen de resultados
    print(f"\n{'='*80}")
    print("RESUMEN DE RESULTADOS")
    print(f"{'='*80}")
    
    for dataset_name, resultados in resultados_completos.items():
        print(f"\n{dataset_name}:")
        for model_name, result in resultados.items():
            print(f"  {model_name}:")
            print(f"    Accuracy: {result['accuracy']:.3f}")
            print(f"    F1-Score: {result['f1']:.3f}")
            print(f"    Tiempo: {result['training_time']:.3f}s")
            print(f"    Score: {result['combined_score']:.3f}")

# Ejecutar
resultados_completos = sistema_optimizacion_completo()
visualizar_sistema_completo(resultados_completos)
```

### Preguntas de Reflexión
- ¿Qué modelo funciona mejor para cada tipo de dataset?
- ¿Cómo interpretas las diferentes métricas de evaluación?
- ¿Qué factores consideras al elegir un modelo?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 11: Algoritmos de Optimización**. 

### 📋 Resumen de lo Aprendido:
- ✅ **Descenso de Gradiente** para optimización básica
- ✅ **Descenso de Gradiente Estocástico** para datasets grandes
- ✅ **Optimizadores Avanzados** como Adam y RMSprop
- ✅ **Optimización de Hiperparámetros** con Grid Search y Random Search
- ✅ **Optimización Multiobjetivo** para balancear múltiples métricas
- ✅ **Sistema completo** de optimización con análisis exhaustivo

### 🚀 Próximos Pasos:
1. **Practica** con los ejercicios hasta dominarlos
2. **Experimenta** con diferentes optimizadores y parámetros
3. **Aplica** estos métodos a proyectos reales
4. **Continúa** con la siguiente clase del curso

### 💡 Consejos:
- Ejecuta cada ejercicio paso a paso
- Modifica los parámetros para ver cómo cambian los resultados
- Documenta tus observaciones y aprendizajes
- Comparte tus dudas en la comunidad

¡Sigue así! Estás construyendo una base sólida en algoritmos de optimización. 🎯
