# Ejercicios Prácticos - Clase 8: Ensemble Methods y Boosting

## 🎯 Objetivo
Aplicar los métodos de ensemble y boosting a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: Voting Classifier (Nivel Básico)

### Objetivo
Implementar un Voting Classifier para combinar múltiples modelos y mejorar el rendimiento.

### Tarea
Crea un Voting Classifier que combine Logistic Regression, Random Forest y SVM.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Cargar dataset
cancer = load_breast_cancer()
X, y = cancer.data, cancer.target
feature_names = cancer.feature_names
target_names = cancer.target_names

def voting_classifier_basico(X, y):
    """
    Implementa Voting Classifier básico.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear modelos individuales
    lr = LogisticRegression(random_state=42, max_iter=1000)
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    svm = SVC(probability=True, random_state=42)
    
    # Crear Voting Classifier
    voting_clf = VotingClassifier(
        estimators=[('lr', lr), ('rf', rf), ('svm', svm)],
        voting='soft'  # Usar probabilidades
    )
    
    # Entrenar modelos
    models = {'Logistic Regression': lr, 'Random Forest': rf, 'SVM': svm, 'Voting': voting_clf}
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        model.fit(X_train, y_train)
        
        # Predecir
        y_pred = model.predict(X_test)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_train, y_train, cv=5)
        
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
    
    # Subplot 3: Matriz de confusión del Voting Classifier
    plt.subplot(1, 3, 3)
    cm = confusion_matrix(y_test, results['Voting']['y_pred'])
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title('Matriz de Confusión - Voting Classifier')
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
    
    return voting_clf, results

# Ejecutar
voting_clf, results = voting_classifier_basico(X, y)
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene el Voting Classifier sobre los modelos individuales?
- ¿Cómo interpretas la mejora en el rendimiento?
- ¿Qué diferencias observas entre voting 'hard' y 'soft'?

---

## 🔍 Ejercicio 2: Bagging y Random Forest (Nivel Básico-Intermedio)

### Objetivo
Implementar Bagging y Random Forest para entender la reducción de varianza.

### Tarea
Compara Bagging, Random Forest y un árbol de decisión individual.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import BaggingClassifier, RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report

# Cargar dataset
wine = load_wine()
X, y = wine.data, wine.target
feature_names = wine.feature_names
target_names = wine.target_names

def bagging_random_forest(X, y):
    """
    Implementa Bagging y Random Forest.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear modelos
    dt = DecisionTreeClassifier(random_state=42)
    bagging = BaggingClassifier(
        base_estimator=DecisionTreeClassifier(random_state=42),
        n_estimators=100,
        random_state=42
    )
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    
    models = {'Decision Tree': dt, 'Bagging': bagging, 'Random Forest': rf}
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        model.fit(X_train, y_train)
        
        # Predecir
        y_pred = model.predict(X_test)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_train, y_train, cv=5)
        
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
    
    # Subplot 3: Importancia de características (Random Forest)
    plt.subplot(1, 3, 3)
    feature_importance = rf.feature_importances_
    indices = np.argsort(feature_importance)[::-1]
    plt.bar(range(len(feature_importance)), feature_importance[indices])
    plt.xlabel('Características')
    plt.ylabel('Importancia')
    plt.title('Importancia de Características - Random Forest')
    plt.xticks(range(len(feature_importance)), [feature_names[i] for i in indices], rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    return rf, results

# Ejecutar
rf, results = bagging_random_forest(X, y)
```

### Preguntas de Reflexión
- ¿Cómo mejora Bagging el rendimiento del árbol individual?
- ¿Qué ventajas tiene Random Forest sobre Bagging?
- ¿Cómo interpretas la importancia de las características?

---

## 📊 Ejercicio 3: AdaBoost (Nivel Intermedio)

### Objetivo
Implementar AdaBoost para entender el concepto de boosting.

### Tarea
Aplica AdaBoost a un dataset de clasificación y compara con otros métodos.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import AdaBoostClassifier, RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report

# Crear dataset sintético
X, y = make_classification(n_samples=1000, n_features=20, n_informative=15, 
                          n_redundant=5, n_classes=2, random_state=42)

def adaboost_implementacion(X, y):
    """
    Implementa AdaBoost y compara con otros métodos.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear modelos
    dt = DecisionTreeClassifier(max_depth=1, random_state=42)  # Stump
    adaboost = AdaBoostClassifier(
        base_estimator=DecisionTreeClassifier(max_depth=1, random_state=42),
        n_estimators=100,
        learning_rate=1.0,
        random_state=42
    )
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    
    models = {'Decision Stump': dt, 'AdaBoost': adaboost, 'Random Forest': rf}
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        model.fit(X_train, y_train)
        
        # Predecir
        y_pred = model.predict(X_test)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_train, y_train, cv=5)
        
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
    
    # Subplot 3: Importancia de características (AdaBoost)
    plt.subplot(1, 3, 3)
    feature_importance = adaboost.feature_importances_
    indices = np.argsort(feature_importance)[::-1]
    plt.bar(range(len(feature_importance)), feature_importance[indices])
    plt.xlabel('Características')
    plt.ylabel('Importancia')
    plt.title('Importancia de Características - AdaBoost')
    plt.xticks(range(len(feature_importance)), [f'Feature {i}' for i in indices], rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    return adaboost, results

# Ejecutar
adaboost, results = adaboost_implementacion(X, y)
```

### Preguntas de Reflexión
- ¿Cómo funciona el algoritmo de AdaBoost?
- ¿Qué ventajas tiene AdaBoost sobre Random Forest?
- ¿Cómo interpretas la importancia de las características?

---

## 🎯 Ejercicio 4: Gradient Boosting (Nivel Avanzado)

### Objetivo
Implementar Gradient Boosting para entender el boosting avanzado.

### Tarea
Aplica Gradient Boosting a un dataset de regresión y compara con otros métodos.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import make_regression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

# Crear dataset sintético
X, y = make_regression(n_samples=1000, n_features=20, n_informative=15, 
                      noise=0.1, random_state=42)

def gradient_boosting_implementacion(X, y):
    """
    Implementa Gradient Boosting y compara con otros métodos.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear modelos
    lr = LinearRegression()
    gb = GradientBoostingRegressor(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=3,
        random_state=42
    )
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    
    models = {'Linear Regression': lr, 'Gradient Boosting': gb, 'Random Forest': rf}
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        model.fit(X_train, y_train)
        
        # Predecir
        y_pred = model.predict(X_test)
        
        # Métricas
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='neg_mean_squared_error')
        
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
    
    # Subplot 3: Predicciones vs Valores reales (Gradient Boosting)
    plt.subplot(1, 3, 3)
    plt.scatter(y_test, results['Gradient Boosting']['y_pred'], alpha=0.7)
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    plt.xlabel('Valores Reales')
    plt.ylabel('Predicciones')
    plt.title('Predicciones vs Valores Reales - Gradient Boosting')
    
    plt.tight_layout()
    plt.show()
    
    return gb, results

# Ejecutar
gb, results = gradient_boosting_implementacion(X, y)
```

### Preguntas de Reflexión
- ¿Cómo funciona el algoritmo de Gradient Boosting?
- ¿Qué ventajas tiene Gradient Boosting sobre Random Forest?
- ¿Cómo interpretas las métricas de regresión?

---

## 🚀 Ejercicio 5: XGBoost (Nivel Senior)

### Objetivo
Implementar XGBoost para entender el boosting extremo.

### Tarea
Aplica XGBoost a un dataset real y compara con otros métodos de ensemble.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report
import xgboost as xgb

# Cargar dataset
cancer = load_breast_cancer()
X, y = cancer.data, cancer.target
feature_names = cancer.feature_names
target_names = cancer.target_names

def xgboost_implementacion(X, y):
    """
    Implementa XGBoost y compara con otros métodos.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear modelos
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    gb = GradientBoostingClassifier(n_estimators=100, random_state=42)
    xgb_clf = xgb.XGBClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=3,
        random_state=42
    )
    
    models = {'Random Forest': rf, 'Gradient Boosting': gb, 'XGBoost': xgb_clf}
    results = {}
    
    for name, model in models.items():
        # Entrenar modelo
        model.fit(X_train, y_train)
        
        # Predecir
        y_pred = model.predict(X_test)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(model, X_train, y_train, cv=5)
        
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
    
    # Subplot 3: Importancia de características (XGBoost)
    plt.subplot(1, 3, 3)
    feature_importance = xgb_clf.feature_importances_
    indices = np.argsort(feature_importance)[::-1]
    plt.bar(range(len(feature_importance)), feature_importance[indices])
    plt.xlabel('Características')
    plt.ylabel('Importancia')
    plt.title('Importancia de Características - XGBoost')
    plt.xticks(range(len(feature_importance)), [feature_names[i] for i in indices], rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    return xgb_clf, results

# Ejecutar
xgb_clf, results = xgboost_implementacion(X, y)
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene XGBoost sobre otros métodos de boosting?
- ¿Cómo interpretas la importancia de las características?
- ¿Cuándo usarías XGBoost en un proyecto real?

---

## 🌟 Ejercicio 6: Ensemble Methods Avanzados (Nivel Senior)

### Objetivo
Implementar un sistema completo de ensemble methods con evaluación avanzada.

### Tarea
Crea un sistema completo de ensemble methods con múltiples datasets.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification, make_regression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import (VotingClassifier, BaggingClassifier, RandomForestClassifier,
                            AdaBoostClassifier, GradientBoostingClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, mean_squared_error, r2_score
import xgboost as xgb

def ensemble_methods_avanzados():
    """
    Implementa ensemble methods avanzados con múltiples datasets.
    """
    # Crear diferentes tipos de datasets
    datasets = {
        'Clasificación': make_classification(n_samples=1000, n_features=20, n_informative=15, 
                                           n_redundant=5, n_classes=3, random_state=42),
        'Regresión': make_regression(n_samples=1000, n_features=20, n_informative=15, 
                                   noise=0.1, random_state=42)
    }
    
    resultados_completos = {}
    
    for dataset_name, (X, y) in datasets.items():
        print(f"\n{'='*50}")
        print(f"Dataset: {dataset_name}")
        print(f"{'='*50}")
        
        # Dividir datos
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        if dataset_name == 'Clasificación':
            # Modelos de clasificación
            models = {
                'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
                'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
                'AdaBoost': AdaBoostClassifier(n_estimators=100, random_state=42),
                'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
                'XGBoost': xgb.XGBClassifier(n_estimators=100, random_state=42),
                'Voting': VotingClassifier([
                    ('lr', LogisticRegression(random_state=42, max_iter=1000)),
                    ('rf', RandomForestClassifier(n_estimators=100, random_state=42)),
                    ('svm', SVC(probability=True, random_state=42))
                ], voting='soft')
            }
        else:
            # Modelos de regresión
            models = {
                'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
                'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
                'XGBoost': xgb.XGBRegressor(n_estimators=100, random_state=42)
            }
        
        resultados_dataset = {}
        
        for name, model in models.items():
            # Entrenar modelo
            model.fit(X_train, y_train)
            
            # Predecir
            y_pred = model.predict(X_test)
            
            # Métricas
            if dataset_name == 'Clasificación':
                accuracy = accuracy_score(y_test, y_pred)
                cv_scores = cross_val_score(model, X_train, y_train, cv=5)
                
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
            else:
                mse = mean_squared_error(y_test, y_pred)
                r2 = r2_score(y_test, y_pred)
                cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='neg_mean_squared_error')
                
                resultados_dataset[name] = {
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
        
        resultados_completos[dataset_name] = resultados_dataset
    
    # Visualización completa
    plt.figure(figsize=(20, 10))
    
    for i, (dataset_name, (X, y)) in enumerate(datasets.items()):
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        for j, (name, resultado) in enumerate(resultados_completos[dataset_name].items()):
            plt.subplot(2, 6, i*6 + j + 1)
            
            if dataset_name == 'Clasificación':
                # Gráfico de accuracy
                plt.bar([name], [resultado['accuracy']], alpha=0.7)
                plt.ylabel('Accuracy')
                plt.title(f'{name}\nAccuracy: {resultado["accuracy"]:.3f}')
            else:
                # Gráfico de R²
                plt.bar([name], [resultado['r2']], alpha=0.7)
                plt.ylabel('R²')
                plt.title(f'{name}\nR²: {resultado["r2"]:.3f}')
            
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
            if dataset_name == 'Clasificación':
                print(f"  {name}: Accuracy={resultado['accuracy']:.3f}")
            else:
                print(f"  {name}: R²={resultado['r2']:.3f}")
    
    return resultados_completos

# Ejecutar
resultados_completos = ensemble_methods_avanzados()
```

### Preguntas de Reflexión
- ¿Qué método de ensemble funciona mejor para cada tipo de dataset?
- ¿Cómo interpretas las diferentes métricas de evaluación?
- ¿Qué factores consideras al elegir un método de ensemble?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 8: Ensemble Methods y Boosting**. 

### 📋 Resumen de lo Aprendido:
- ✅ **Voting Classifier** para combinar múltiples modelos
- ✅ **Bagging y Random Forest** para reducir varianza
- ✅ **AdaBoost** para entender el concepto de boosting
- ✅ **Gradient Boosting** para boosting avanzado
- ✅ **XGBoost** para boosting extremo
- ✅ **Sistema completo** de ensemble methods

### 🚀 Próximos Pasos:
1. **Practica** con los ejercicios hasta dominarlos
2. **Experimenta** con diferentes datasets
3. **Aplica** estos métodos a proyectos reales
4. **Continúa** con la siguiente clase del curso

### 💡 Consejos:
- Ejecuta cada ejercicio paso a paso
- Modifica los parámetros para ver cómo cambian los resultados
- Documenta tus observaciones y aprendizajes
- Comparte tus dudas en la comunidad

¡Sigue así! Estás construyendo una base sólida en ensemble methods y boosting. 🎯
