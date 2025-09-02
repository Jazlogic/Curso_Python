# Ejercicios Prácticos - Clase 9: SVM Avanzadas

## 🎯 Objetivo
Aplicar las técnicas avanzadas de Support Vector Machines a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: SVM Lineal (Nivel Básico)

### Objetivo
Implementar SVM lineal para clasificación y entender los conceptos fundamentales.

### Tarea
Aplica SVM lineal al dataset Iris y visualiza el hiperplano de separación.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler

# Cargar dataset
iris = load_iris()
X, y = iris.data, iris.target
feature_names = iris.feature_names
target_names = iris.target_names

def svm_lineal_basico(X, y):
    """
    Implementa SVM lineal básico.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Escalar características
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Crear SVM lineal
    svm_linear = SVC(kernel='linear', random_state=42)
    
    # Entrenar modelo
    svm_linear.fit(X_train_scaled, y_train)
    
    # Predecir
    y_pred = svm_linear.predict(X_test_scaled)
    
    # Métricas
    accuracy = accuracy_score(y_test, y_pred)
    cv_scores = cross_val_score(svm_linear, X_train_scaled, y_train, cv=5)
    
    print(f"SVM Lineal:")
    print(f"  Accuracy: {accuracy:.4f}")
    print(f"  CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
    print()
    
    # Visualización (solo para 2 características)
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Datos originales
    plt.subplot(1, 3, 1)
    scatter = plt.scatter(X[:, 0], X[:, 1], c=y, cmap='viridis', alpha=0.7)
    plt.xlabel(feature_names[0])
    plt.ylabel(feature_names[1])
    plt.title('Datos Originales')
    plt.colorbar(scatter)
    
    # Subplot 2: Datos escalados
    plt.subplot(1, 3, 2)
    X_scaled = scaler.fit_transform(X)
    scatter = plt.scatter(X_scaled[:, 0], X_scaled[:, 1], c=y, cmap='viridis', alpha=0.7)
    plt.xlabel(f'{feature_names[0]} (escalado)')
    plt.ylabel(f'{feature_names[1]} (escalado)')
    plt.title('Datos Escalados')
    plt.colorbar(scatter)
    
    # Subplot 3: Matriz de confusión
    plt.subplot(1, 3, 3)
    cm = confusion_matrix(y_test, y_pred)
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title('Matriz de Confusión')
    plt.colorbar()
    tick_marks = np.arange(len(target_names))
    plt.xticks(tick_marks, target_names)
    plt.yticks(tick_marks, target_names)
    
    # Agregar valores a la matriz
    thresh = cm.max() / 2.
    for i, j in np.ndindex(cm.shape):
        plt.text(j, i, format(cm[i, j], 'd'),
                ha="center", va="center",
                color="white" if cm[i, j] > thresh else "black")
    
    plt.tight_layout()
    plt.show()
    
    return svm_linear, scaler

# Ejecutar
svm_linear, scaler = svm_lineal_basico(X, y)
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene escalar las características en SVM?
- ¿Cómo interpretas la matriz de confusión?
- ¿Qué información proporcionan los vectores de soporte?

---

## 🔍 Ejercicio 2: SVM con Kernel RBF (Nivel Básico-Intermedio)

### Objetivo
Implementar SVM con kernel RBF para clasificación no lineal.

### Tarea
Aplica SVM con kernel RBF a un dataset no lineal y compara con SVM lineal.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import make_circles, make_moons
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler

# Crear dataset no lineal
X, y = make_circles(n_samples=300, noise=0.1, factor=0.3, random_state=42)

def svm_kernel_rbf(X, y):
    """
    Implementa SVM con kernel RBF.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Escalar características
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Crear modelos SVM
    svm_linear = SVC(kernel='linear', random_state=42)
    svm_rbf = SVC(kernel='rbf', gamma='scale', random_state=42)
    svm_rbf_custom = SVC(kernel='rbf', gamma=1.0, random_state=42)
    
    models = {'SVM Lineal': svm_linear, 'SVM RBF (auto)': svm_rbf, 'SVM RBF (γ=1.0)': svm_rbf_custom}
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        model.fit(X_train_scaled, y_train)
        
        # Predecir
        y_pred = model.predict(X_test_scaled)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
        
        results[name] = {
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'y_pred': y_pred
        }
        
        print(f"{name}:")
        print(f"  Accuracy: {accuracy:.4f}")
        print(f"  CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        print()
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Datos originales
    plt.subplot(1, 3, 1)
    scatter = plt.scatter(X[:, 0], X[:, 1], c=y, cmap='viridis', alpha=0.7)
    plt.xlabel('X1')
    plt.ylabel('X2')
    plt.title('Datos Originales')
    plt.colorbar(scatter)
    
    # Subplot 2: Comparación de accuracy
    plt.subplot(1, 3, 2)
    names = list(results.keys())
    accuracies = [results[name]['accuracy'] for name in names]
    plt.bar(names, accuracies, alpha=0.7)
    plt.ylabel('Accuracy')
    plt.title('Comparación de Accuracy')
    plt.xticks(rotation=45)
    
    # Subplot 3: Comparación de CV scores
    plt.subplot(1, 3, 3)
    cv_means = [results[name]['cv_mean'] for name in names]
    cv_stds = [results[name]['cv_std'] for name in names]
    plt.bar(names, cv_means, yerr=cv_stds, alpha=0.7, capsize=5)
    plt.ylabel('CV Score')
    plt.title('Comparación de CV Scores')
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    return svm_rbf, results

# Ejecutar
svm_rbf, results = svm_kernel_rbf(X, y)
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene el kernel RBF sobre el lineal?
- ¿Cómo afecta el parámetro gamma al rendimiento?
- ¿Cuándo usarías cada tipo de kernel?

---

## 📊 Ejercicio 3: Optimización de Hiperparámetros (Nivel Intermedio)

### Objetivo
Implementar optimización de hiperparámetros para SVM.

### Tarea
Optimiza los hiperparámetros C y gamma usando Grid Search.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler

# Cargar dataset
cancer = load_breast_cancer()
X, y = cancer.data, cancer.target
feature_names = cancer.feature_names
target_names = cancer.target_names

def optimizacion_hiperparametros(X, y):
    """
    Optimiza hiperparámetros de SVM.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Escalar características
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Definir grid de parámetros
    param_grid = {
        'C': [0.1, 1, 10, 100],
        'gamma': ['scale', 'auto', 0.001, 0.01, 0.1, 1],
        'kernel': ['rbf', 'linear']
    }
    
    # Crear SVM
    svm = SVC(random_state=42)
    
    # Grid Search
    grid_search = GridSearchCV(
        svm, param_grid, cv=5, scoring='accuracy', n_jobs=-1
    )
    
    # Entrenar
    grid_search.fit(X_train_scaled, y_train)
    
    # Mejor modelo
    best_svm = grid_search.best_estimator_
    best_params = grid_search.best_params_
    best_score = grid_search.best_score_
    
    print(f"Mejores parámetros: {best_params}")
    print(f"Mejor CV score: {best_score:.4f}")
    print()
    
    # Evaluar en test
    y_pred = best_svm.predict(X_test_scaled)
    test_accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Accuracy en test: {test_accuracy:.4f}")
    print()
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Resultados de Grid Search
    plt.subplot(1, 3, 1)
    results_df = pd.DataFrame(grid_search.cv_results_)
    results_df = results_df[results_df['param_kernel'] == 'rbf']
    
    # Crear heatmap de C vs gamma
    pivot_table = results_df.pivot_table(
        values='mean_test_score', 
        index='param_gamma', 
        columns='param_C'
    )
    
    plt.imshow(pivot_table, cmap='viridis', aspect='auto')
    plt.colorbar()
    plt.xlabel('C')
    plt.ylabel('Gamma')
    plt.title('Grid Search Results (RBF)')
    plt.xticks(range(len(pivot_table.columns)), pivot_table.columns)
    plt.yticks(range(len(pivot_table.index)), pivot_table.index)
    
    # Subplot 2: Comparación de kernels
    plt.subplot(1, 3, 2)
    kernel_results = results_df.groupby('param_kernel')['mean_test_score'].mean()
    plt.bar(kernel_results.index, kernel_results.values, alpha=0.7)
    plt.ylabel('CV Score')
    plt.title('Comparación de Kernels')
    
    # Subplot 3: Importancia de características (solo para kernel lineal)
    plt.subplot(1, 3, 3)
    if best_params['kernel'] == 'linear':
        feature_importance = np.abs(best_svm.coef_[0])
        indices = np.argsort(feature_importance)[::-1][:10]  # Top 10
        plt.bar(range(len(indices)), feature_importance[indices])
        plt.xlabel('Características')
        plt.ylabel('Importancia')
        plt.title('Top 10 Características Importantes')
        plt.xticks(range(len(indices)), [feature_names[i] for i in indices], rotation=45)
    else:
        plt.text(0.5, 0.5, 'Kernel RBF\nNo hay coeficientes\nlineales', 
                ha='center', va='center', transform=plt.gca().transAxes)
        plt.title('Kernel RBF')
    
    plt.tight_layout()
    plt.show()
    
    return best_svm, grid_search

# Ejecutar
best_svm, grid_search = optimizacion_hiperparametros(X, y)
```

### Preguntas de Reflexión
- ¿Cómo interpretas los resultados del Grid Search?
- ¿Qué parámetros son más importantes para el rendimiento?
- ¿Cómo afecta la elección del kernel al rendimiento?

---

## 🎯 Ejercicio 4: SVM para Regresión (Nivel Avanzado)

### Objetivo
Implementar SVM para regresión y comparar con otros métodos.

### Tarea
Aplica SVM para regresión a un dataset real y compara con otros métodos.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_boston
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

# Cargar dataset
boston = load_boston()
X, y = boston.data, boston.target
feature_names = boston.feature_names

def svm_regresion(X, y):
    """
    Implementa SVM para regresión.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Escalar características
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Crear modelos
    lr = LinearRegression()
    svr_linear = SVR(kernel='linear', C=1.0)
    svr_rbf = SVR(kernel='rbf', C=1.0, gamma='scale')
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    
    models = {'Linear Regression': lr, 'SVR Linear': svr_linear, 'SVR RBF': svr_rbf, 'Random Forest': rf}
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        if name == 'Linear Regression':
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
        else:
            model.fit(X_train_scaled, y_train)
            y_pred = model.predict(X_test_scaled)
        
        # Métricas
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # CV scores
        if name == 'Linear Regression':
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='neg_mean_squared_error')
        else:
            cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='neg_mean_squared_error')
        
        results[name] = {
            'mse': mse,
            'r2': r2,
            'cv_mean': -cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'y_pred': y_pred
        }
        
        print(f"{name}:")
        print(f"  MSE: {mse:.4f}")
        print(f"  R²: {r2:.4f}")
        print(f"  CV MSE: {-cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        print()
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Comparación de MSE
    plt.subplot(1, 3, 1)
    names = list(results.keys())
    mses = [results[name]['mse'] for name in names]
    plt.bar(names, mses, alpha=0.7)
    plt.ylabel('MSE')
    plt.title('Comparación de MSE')
    plt.xticks(rotation=45)
    
    # Subplot 2: Comparación de R²
    plt.subplot(1, 3, 2)
    r2s = [results[name]['r2'] for name in names]
    plt.bar(names, r2s, alpha=0.7)
    plt.ylabel('R²')
    plt.title('Comparación de R²')
    plt.xticks(rotation=45)
    
    # Subplot 3: Predicciones vs Valores reales (SVR RBF)
    plt.subplot(1, 3, 3)
    plt.scatter(y_test, results['SVR RBF']['y_pred'], alpha=0.7)
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    plt.xlabel('Valores Reales')
    plt.ylabel('Predicciones')
    plt.title('Predicciones vs Valores Reales - SVR RBF')
    
    plt.tight_layout()
    plt.show()
    
    return svr_rbf, results

# Ejecutar
svr_rbf, results = svm_regresion(X, y)
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene SVM para regresión?
- ¿Cómo interpretas las métricas de regresión?
- ¿Cuándo usarías SVM para regresión?

---

## 🚀 Ejercicio 5: SVM Multiclase (Nivel Senior)

### Objetivo
Implementar SVM para clasificación multiclase usando diferentes estrategias.

### Tarea
Aplica SVM multiclase al dataset Wine y compara las estrategias.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.multiclass import OneVsRestClassifier, OneVsOneClassifier

# Cargar dataset
wine = load_wine()
X, y = wine.data, wine.target
feature_names = wine.feature_names
target_names = wine.target_names

def svm_multiclase(X, y):
    """
    Implementa SVM multiclase con diferentes estrategias.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Escalar características
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Crear modelos SVM
    svm_ovr = SVC(kernel='rbf', decision_function_shape='ovr', random_state=42)
    svm_ovo = SVC(kernel='rbf', decision_function_shape='ovo', random_state=42)
    svm_ovr_explicit = OneVsRestClassifier(SVC(kernel='rbf', random_state=42))
    svm_ovo_explicit = OneVsOneClassifier(SVC(kernel='rbf', random_state=42))
    
    models = {
        'SVM OVR': svm_ovr,
        'SVM OVO': svm_ovo,
        'SVM OVR (explicit)': svm_ovr_explicit,
        'SVM OVO (explicit)': svm_ovo_explicit
    }
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        model.fit(X_train_scaled, y_train)
        
        # Predecir
        y_pred = model.predict(X_test_scaled)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
        
        results[name] = {
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'y_pred': y_pred
        }
        
        print(f"{name}:")
        print(f"  Accuracy: {accuracy:.4f}")
        print(f"  CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        print()
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Comparación de accuracy
    plt.subplot(1, 3, 1)
    names = list(results.keys())
    accuracies = [results[name]['accuracy'] for name in names]
    plt.bar(names, accuracies, alpha=0.7)
    plt.ylabel('Accuracy')
    plt.title('Comparación de Accuracy')
    plt.xticks(rotation=45)
    
    # Subplot 2: Comparación de CV scores
    plt.subplot(1, 3, 2)
    cv_means = [results[name]['cv_mean'] for name in names]
    cv_stds = [results[name]['cv_std'] for name in names]
    plt.bar(names, cv_means, yerr=cv_stds, alpha=0.7, capsize=5)
    plt.ylabel('CV Score')
    plt.title('Comparación de CV Scores')
    plt.xticks(rotation=45)
    
    # Subplot 3: Matriz de confusión (mejor modelo)
    plt.subplot(1, 3, 3)
    best_model_name = max(results.keys(), key=lambda k: results[k]['accuracy'])
    cm = confusion_matrix(y_test, results[best_model_name]['y_pred'])
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title(f'Matriz de Confusión - {best_model_name}')
    plt.colorbar()
    tick_marks = np.arange(len(target_names))
    plt.xticks(tick_marks, target_names)
    plt.yticks(tick_marks, target_names)
    
    # Agregar valores a la matriz
    thresh = cm.max() / 2.
    for i, j in np.ndindex(cm.shape):
        plt.text(j, i, format(cm[i, j], 'd'),
                ha="center", va="center",
                color="white" if cm[i, j] > thresh else "black")
    
    plt.tight_layout()
    plt.show()
    
    return svm_ovr, results

# Ejecutar
svm_ovr, results = svm_multiclase(X, y)
```

### Preguntas de Reflexión
- ¿Qué diferencias observas entre OVR y OVO?
- ¿Cuándo usarías cada estrategia?
- ¿Cómo interpretas la matriz de confusión?

---

## 🌟 Ejercicio 6: SVM Avanzado con Análisis Completo (Nivel Senior)

### Objetivo
Implementar un sistema completo de SVM con análisis avanzado.

### Tarea
Crea un sistema completo de SVM con múltiples datasets y análisis exhaustivo.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer, load_wine, make_classification
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.svm import SVC, SVR
from sklearn.metrics import accuracy_score, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.multiclass import OneVsRestClassifier, OneVsOneClassifier

def svm_avanzado_completo():
    """
    Implementa sistema completo de SVM con análisis avanzado.
    """
    # Crear diferentes tipos de datasets
    datasets = {
        'Breast Cancer': load_breast_cancer(),
        'Wine': load_wine(),
        'Synthetic': make_classification(n_samples=1000, n_features=20, n_informative=15, 
                                       n_redundant=5, n_classes=3, random_state=42)
    }
    
    resultados_completos = {}
    
    for dataset_name, dataset in datasets.items():
        print(f"\n{'='*50}")
        print(f"Dataset: {dataset_name}")
        print(f"{'='*50}")
        
        if dataset_name == 'Synthetic':
            X, y = dataset
            feature_names = [f'Feature_{i}' for i in range(X.shape[1])]
            target_names = [f'Class_{i}' for i in range(len(np.unique(y)))]
        else:
            X, y = dataset.data, dataset.target
            feature_names = dataset.feature_names
            target_names = dataset.target_names
        
        # Dividir datos
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Escalar características
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Crear modelos SVM
        models = {
            'SVM Linear': SVC(kernel='linear', random_state=42),
            'SVM RBF': SVC(kernel='rbf', random_state=42),
            'SVM Polynomial': SVC(kernel='poly', random_state=42),
            'SVM OVR': SVC(kernel='rbf', decision_function_shape='ovr', random_state=42),
            'SVM OVO': SVC(kernel='rbf', decision_function_shape='ovo', random_state=42)
        }
        
        resultados_dataset = {}
        
        for name, model in models.items():
            # Entrenar modelo
            model.fit(X_train_scaled, y_train)
            
            # Predecir
            y_pred = model.predict(X_test_scaled)
            
            # Métricas
            accuracy = accuracy_score(y_test, y_pred)
            cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
            
            resultados_dataset[name] = {
                'accuracy': accuracy,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'y_pred': y_pred
            }
            
            print(f"{name}:")
            print(f"  Accuracy: {accuracy:.4f}")
            print(f"  CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
            print()
        
        resultados_completos[dataset_name] = resultados_dataset
    
    # Visualización completa
    plt.figure(figsize=(20, 10))
    
    for i, (dataset_name, dataset) in enumerate(datasets.items()):
        if dataset_name == 'Synthetic':
            X, y = dataset
        else:
            X, y = dataset.data, dataset.target
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        for j, (name, resultado) in enumerate(resultados_completos[dataset_name].items()):
            plt.subplot(3, 5, i*5 + j + 1)
            
            # Gráfico de accuracy
            plt.bar([name], [resultado['accuracy']], alpha=0.7)
            plt.ylabel('Accuracy')
            plt.title(f'{name}\nAccuracy: {resultado["accuracy"]:.3f}')
            plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    # Resumen de resultados
    print(f"\n{'='*60}")
    print("RESUMEN DE RESULTADOS")
    print(f"{'='*60}")
    
    for dataset_name in datasets.keys():
        print(f"\n{dataset_name}:")
        for name, resultado in resultados_completos[dataset_name].items():
            print(f"  {name}: Accuracy={resultado['accuracy']:.3f}")
    
    return resultados_completos

# Ejecutar
resultados_completos = svm_avanzado_completo()
```

### Preguntas de Reflexión
- ¿Qué método de SVM funciona mejor para cada tipo de dataset?
- ¿Cómo interpretas las diferentes métricas de evaluación?
- ¿Qué factores consideras al elegir un kernel?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 9: SVM Avanzadas**. 

### 📋 Resumen de lo Aprendido:
- ✅ **SVM Lineal** para clasificación básica
- ✅ **SVM con Kernel RBF** para clasificación no lineal
- ✅ **Optimización de hiperparámetros** con Grid Search
- ✅ **SVM para Regresión** y comparación con otros métodos
- ✅ **SVM Multiclase** con diferentes estrategias
- ✅ **Sistema completo** de SVM con análisis exhaustivo

### 🚀 Próximos Pasos:
1. **Practica** con los ejercicios hasta dominarlos
2. **Experimenta** con diferentes kernels y parámetros
3. **Aplica** SVM a proyectos reales
4. **Continúa** con la siguiente clase del curso

### 💡 Consejos:
- Ejecuta cada ejercicio paso a paso
- Modifica los parámetros para ver cómo cambian los resultados
- Documenta tus observaciones y aprendizajes
- Comparte tus dudas en la comunidad

¡Sigue así! Estás construyendo una base sólida en SVM avanzadas. 🎯
