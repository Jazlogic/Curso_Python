# Ejercicios Prácticos - Clase 5: Algoritmos de Clasificación

## 🎯 Objetivo
Aplicar los algoritmos fundamentales de clasificación a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: Clasificación con Regresión Logística (Nivel Básico)

### Objetivo
Implementar regresión logística para problemas de clasificación binaria.

### Tarea
Crea un modelo de regresión logística para predecir si un cliente comprará un producto.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

# Crear datos sintéticos
np.random.seed(42)
n_samples = 1000

datos = {
    'edad': np.random.normal(35, 10, n_samples),
    'ingresos': np.random.normal(50000, 20000, n_samples),
    'tiempo_sitio': np.random.exponential(5, n_samples),
    'compras_previas': np.random.poisson(2, n_samples)
}

# Crear variable objetivo (probabilidad de compra)
prob_compra = (0.3 + 
               0.001 * datos['ingresos'] / 1000 + 
               0.05 * datos['tiempo_sitio'] + 
               0.1 * datos['compras_previas'] - 
               0.01 * datos['edad'])

datos['compro'] = (prob_compra > 0.5).astype(int)
df = pd.DataFrame(datos)

def regresion_logistica_basica(df):
    """
    Implementa regresión logística básica.
    """
    # Separar características y objetivo
    X = df[['edad', 'ingresos', 'tiempo_sitio', 'compras_previas']]
    y = df['compro']
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear y entrenar modelo
    modelo = LogisticRegression(random_state=42)
    modelo.fit(X_train, y_train)
    
    # Predicciones
    y_pred = modelo.predict(X_test)
    y_pred_proba = modelo.predict_proba(X_test)[:, 1]
    
    # Métricas
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Precisión: {accuracy:.4f}")
    print(f"\nReporte de Clasificación:")
    print(classification_report(y_test, y_pred))
    
    print(f"\nMatriz de Confusión:")
    print(confusion_matrix(y_test, y_pred))
    
    # Visualización
    plt.figure(figsize=(12, 4))
    
    # Subplot 1: Probabilidades
    plt.subplot(1, 2, 1)
    plt.hist(y_pred_proba[y_test == 0], alpha=0.7, label='No compró', bins=20)
    plt.hist(y_pred_proba[y_test == 1], alpha=0.7, label='Compró', bins=20)
    plt.xlabel('Probabilidad de Compra')
    plt.ylabel('Frecuencia')
    plt.legend()
    plt.title('Distribución de Probabilidades')
    
    # Subplot 2: Matriz de confusión
    plt.subplot(1, 2, 2)
    cm = confusion_matrix(y_test, y_pred)
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title('Matriz de Confusión')
    plt.colorbar()
    plt.ylabel('Verdadero')
    plt.xlabel('Predicho')
    
    plt.tight_layout()
    plt.show()
    
    return modelo

# Ejecutar
modelo = regresion_logistica_basica(df)
```

### Preguntas de Reflexión
- ¿Qué características son más importantes para predecir la compra?
- ¿Cómo interpretas la matriz de confusión?
- ¿Qué significa la precisión del modelo?

---

## 🔍 Ejercicio 2: Clasificación con K-Nearest Neighbors (Nivel Básico-Intermedio)

### Objetivo
Implementar KNN para clasificación y entender el efecto del parámetro k.

### Tarea
Crea un modelo KNN para clasificar flores del dataset Iris.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split, cross_val_score

# Cargar dataset Iris
iris = load_iris()
X, y = iris.data, iris.target
feature_names = iris.feature_names
target_names = iris.target_names

def knn_clasificacion(X, y, k_values=[1, 3, 5, 7, 9, 11]):
    """
    Implementa KNN con diferentes valores de k.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    resultados = {}
    
    for k in k_values:
        # Crear y entrenar modelo
        modelo = KNeighborsClassifier(n_neighbors=k)
        modelo.fit(X_train, y_train)
        
        # Predicciones
        y_pred = modelo.predict(X_test)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        cv_scores = cross_val_score(modelo, X_train, y_train, cv=5)
        
        resultados[k] = {
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std()
        }
        
        print(f"K={k}: Precisión={accuracy:.4f}, CV={cv_scores.mean():.4f}±{cv_scores.std():.4f}")
    
    # Encontrar mejor k
    mejor_k = max(resultados.keys(), key=lambda k: resultados[k]['cv_mean'])
    print(f"\nMejor K: {mejor_k}")
    
    # Visualización
    plt.figure(figsize=(12, 4))
    
    # Subplot 1: Precisión vs K
    plt.subplot(1, 2, 1)
    k_vals = list(resultados.keys())
    accuracies = [resultados[k]['accuracy'] for k in k_vals]
    cv_means = [resultados[k]['cv_mean'] for k in k_vals]
    cv_stds = [resultados[k]['cv_std'] for k in k_vals]
    
    plt.plot(k_vals, accuracies, 'o-', label='Test Accuracy')
    plt.plot(k_vals, cv_means, 's-', label='CV Mean')
    plt.fill_between(k_vals, 
                     np.array(cv_means) - np.array(cv_stds),
                     np.array(cv_means) + np.array(cv_stds),
                     alpha=0.3)
    plt.xlabel('Valor de K')
    plt.ylabel('Precisión')
    plt.legend()
    plt.title('Precisión vs Valor de K')
    
    # Subplot 2: Reporte de clasificación para mejor K
    plt.subplot(1, 2, 2)
    mejor_modelo = KNeighborsClassifier(n_neighbors=mejor_k)
    mejor_modelo.fit(X_train, y_train)
    y_pred_mejor = mejor_modelo.predict(X_test)
    
    # Crear matriz de confusión
    from sklearn.metrics import confusion_matrix
    cm = confusion_matrix(y_test, y_pred_mejor)
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title(f'Matriz de Confusión (K={mejor_k})')
    plt.colorbar()
    plt.ylabel('Verdadero')
    plt.xlabel('Predicho')
    
    plt.tight_layout()
    plt.show()
    
    return mejor_modelo, resultados

# Ejecutar
mejor_modelo, resultados = knn_clasificacion(X, y)
```

### Preguntas de Reflexión
- ¿Por qué cambia la precisión con diferentes valores de k?
- ¿Cuál es el efecto del overfitting en KNN?
- ¿Cómo interpretas la validación cruzada?

---

## 📊 Ejercicio 3: Clasificación con Árboles de Decisión (Nivel Intermedio)

### Objetivo
Implementar árboles de decisión y entender la importancia de las características.

### Tarea
Crea un árbol de decisión para clasificar clientes según su riesgo crediticio.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split, cross_val_score

# Crear datos sintéticos
np.random.seed(42)
n_samples = 1000

datos = {
    'edad': np.random.normal(35, 10, n_samples),
    'ingresos': np.random.normal(50000, 20000, n_samples),
    'deuda': np.random.normal(15000, 5000, n_samples),
    'historial_credito': np.random.choice(['excelente', 'bueno', 'regular', 'malo'], n_samples),
    'empleo_estable': np.random.choice([0, 1], n_samples, p=[0.3, 0.7])
}

# Crear variable objetivo (riesgo crediticio)
riesgo = np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
datos['riesgo_alto'] = riesgo
df = pd.DataFrame(datos)

# Codificar variable categórica
df = pd.get_dummies(df, columns=['historial_credito'])

def arbol_decision_clasificacion(df):
    """
    Implementa árbol de decisión para clasificación.
    """
    # Separar características y objetivo
    X = df.drop('riesgo_alto', axis=1)
    y = df['riesgo_alto']
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Crear y entrenar modelo
    modelo = DecisionTreeClassifier(random_state=42, max_depth=3)
    modelo.fit(X_train, y_train)
    
    # Predicciones
    y_pred = modelo.predict(X_test)
    
    # Métricas
    accuracy = accuracy_score(y_test, y_pred)
    cv_scores = cross_val_score(modelo, X_train, y_train, cv=5)
    
    print(f"Precisión: {accuracy:.4f}")
    print(f"CV Mean: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
    
    print(f"\nReporte de Clasificación:")
    print(classification_report(y_test, y_pred))
    
    # Importancia de características
    importancia = modelo.feature_importances_
    feature_names = X.columns
    
    print(f"\nImportancia de Características:")
    for feature, importance in zip(feature_names, importancia):
        print(f"{feature}: {importance:.4f}")
    
    # Visualización
    plt.figure(figsize=(15, 8))
    
    # Subplot 1: Árbol de decisión
    plt.subplot(1, 2, 1)
    plot_tree(modelo, feature_names=feature_names, class_names=['Bajo Riesgo', 'Alto Riesgo'], 
              filled=True, rounded=True, fontsize=10)
    plt.title('Árbol de Decisión')
    
    # Subplot 2: Importancia de características
    plt.subplot(1, 2, 2)
    plt.barh(feature_names, importancia)
    plt.xlabel('Importancia')
    plt.title('Importancia de Características')
    
    plt.tight_layout()
    plt.show()
    
    return modelo

# Ejecutar
modelo = arbol_decision_clasificacion(df)
```

### Preguntas de Reflexión
- ¿Qué características son más importantes para predecir el riesgo?
- ¿Cómo interpretas el árbol de decisión?
- ¿Qué ventajas y desventajas tienen los árboles de decisión?

---

## 🎯 Ejercicio 4: Clasificación con Random Forest (Nivel Avanzado)

### Objetivo
Implementar Random Forest y comparar con árboles individuales.

### Tarea
Crea un modelo Random Forest para clasificar emails como spam o no spam.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split, cross_val_score

# Crear datos sintéticos de emails
np.random.seed(42)
n_samples = 2000

datos = {
    'palabras_urgentes': np.random.poisson(2, n_samples),
    'palabras_dinero': np.random.poisson(1, n_samples),
    'palabras_gratis': np.random.poisson(1, n_samples),
    'longitud_email': np.random.normal(200, 100, n_samples),
    'mayusculas': np.random.normal(10, 5, n_samples),
    'simbolos': np.random.poisson(3, n_samples),
    'enlaces': np.random.poisson(2, n_samples)
}

# Crear variable objetivo (spam)
prob_spam = (0.1 + 
             0.2 * datos['palabras_urgentes'] + 
             0.3 * datos['palabras_dinero'] + 
             0.25 * datos['palabras_gratis'] + 
             0.001 * datos['longitud_email'] + 
             0.05 * datos['mayusculas'] + 
             0.15 * datos['simbolos'] + 
             0.2 * datos['enlaces'])

datos['es_spam'] = (prob_spam > 0.5).astype(int)
df = pd.DataFrame(datos)

def random_forest_clasificacion(df):
    """
    Implementa Random Forest y compara con árbol individual.
    """
    # Separar características y objetivo
    X = df.drop('es_spam', axis=1)
    y = df['es_spam']
    
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Modelos a comparar
    modelos = {
        'Árbol Individual': DecisionTreeClassifier(random_state=42),
        'Random Forest (10)': RandomForestClassifier(n_estimators=10, random_state=42),
        'Random Forest (50)': RandomForestClassifier(n_estimators=50, random_state=42),
        'Random Forest (100)': RandomForestClassifier(n_estimators=100, random_state=42)
    }
    
    resultados = {}
    
    for nombre, modelo in modelos.items():
        # Entrenar modelo
        modelo.fit(X_train, y_train)
        
        # Predicciones
        y_pred = modelo.predict(X_test)
        y_pred_proba = modelo.predict_proba(X_test)[:, 1]
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_pred_proba)
        cv_scores = cross_val_score(modelo, X_train, y_train, cv=5)
        
        resultados[nombre] = {
            'accuracy': accuracy,
            'auc': auc,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std()
        }
        
        print(f"{nombre}:")
        print(f"  Precisión: {accuracy:.4f}")
        print(f"  AUC: {auc:.4f}")
        print(f"  CV: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
        print()
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Comparación de precisión
    plt.subplot(1, 3, 1)
    nombres = list(resultados.keys())
    accuracies = [resultados[n]['accuracy'] for n in nombres]
    plt.bar(nombres, accuracies)
    plt.ylabel('Precisión')
    plt.title('Comparación de Precisión')
    plt.xticks(rotation=45)
    
    # Subplot 2: Comparación de AUC
    plt.subplot(1, 3, 2)
    aucs = [resultados[n]['auc'] for n in nombres]
    plt.bar(nombres, aucs)
    plt.ylabel('AUC')
    plt.title('Comparación de AUC')
    plt.xticks(rotation=45)
    
    # Subplot 3: Importancia de características (Random Forest)
    plt.subplot(1, 3, 3)
    rf_model = modelos['Random Forest (100)']
    importancia = rf_model.feature_importances_
    feature_names = X.columns
    
    plt.barh(feature_names, importancia)
    plt.xlabel('Importancia')
    plt.title('Importancia de Características (RF)')
    
    plt.tight_layout()
    plt.show()
    
    return modelos['Random Forest (100)'], resultados

# Ejecutar
mejor_modelo, resultados = random_forest_clasificacion(df)
```

### Preguntas de Reflexión
- ¿Por qué Random Forest supera al árbol individual?
- ¿Cómo afecta el número de estimadores al rendimiento?
- ¿Qué características son más importantes para detectar spam?

---

## 🚀 Ejercicio 5: Clasificación con SVM (Nivel Senior)

### Objetivo
Implementar SVM con diferentes kernels y optimizar hiperparámetros.

### Tarea
Crea un modelo SVM para clasificar imágenes de dígitos manuscritos.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler

# Cargar dataset de dígitos
digits = load_digits()
X, y = digits.data, digits.target

def svm_clasificacion(X, y):
    """
    Implementa SVM con diferentes kernels y optimización.
    """
    # Dividir datos
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Escalar características
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Modelos SVM con diferentes kernels
    kernels = ['linear', 'rbf', 'poly']
    resultados = {}
    
    for kernel in kernels:
        print(f"\nProbando kernel: {kernel}")
        
        # Crear modelo
        if kernel == 'linear':
            modelo = SVC(kernel=kernel, random_state=42)
        elif kernel == 'rbf':
            modelo = SVC(kernel=kernel, random_state=42)
        else:  # poly
            modelo = SVC(kernel=kernel, degree=3, random_state=42)
        
        # Entrenar modelo
        modelo.fit(X_train_scaled, y_train)
        
        # Predicciones
        y_pred = modelo.predict(X_test_scaled)
        
        # Métricas
        accuracy = accuracy_score(y_test, y_pred)
        resultados[kernel] = accuracy
        
        print(f"Precisión: {accuracy:.4f}")
    
    # Optimización de hiperparámetros para RBF
    print(f"\nOptimizando hiperparámetros para RBF...")
    param_grid = {
        'C': [0.1, 1, 10, 100],
        'gamma': ['scale', 'auto', 0.001, 0.01, 0.1, 1]
    }
    
    svm_rbf = SVC(kernel='rbf', random_state=42)
    grid_search = GridSearchCV(svm_rbf, param_grid, cv=3, scoring='accuracy', n_jobs=-1)
    grid_search.fit(X_train_scaled, y_train)
    
    print(f"Mejores parámetros: {grid_search.best_params_}")
    print(f"Mejor puntuación: {grid_search.best_score_:.4f}")
    
    # Evaluar modelo optimizado
    mejor_modelo = grid_search.best_estimator_
    y_pred_mejor = mejor_modelo.predict(X_test_scaled)
    accuracy_mejor = accuracy_score(y_test, y_pred_mejor)
    
    print(f"Precisión en test: {accuracy_mejor:.4f}")
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Comparación de kernels
    plt.subplot(1, 3, 1)
    plt.bar(kernels, [resultados[k] for k in kernels])
    plt.ylabel('Precisión')
    plt.title('Comparación de Kernels')
    
    # Subplot 2: Matriz de confusión
    plt.subplot(1, 3, 2)
    cm = confusion_matrix(y_test, y_pred_mejor)
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title('Matriz de Confusión (SVM RBF)')
    plt.colorbar()
    plt.ylabel('Verdadero')
    plt.xlabel('Predicho')
    
    # Subplot 3: Ejemplos de predicciones
    plt.subplot(1, 3, 3)
    # Mostrar algunos ejemplos
    indices = np.random.choice(len(X_test), 8, replace=False)
    for i, idx in enumerate(indices):
        plt.subplot(2, 4, i+1)
        plt.imshow(X_test[idx].reshape(8, 8), cmap='gray')
        plt.title(f'Pred: {y_pred_mejor[idx]}, Real: {y_test.iloc[idx]}')
        plt.axis('off')
    
    plt.tight_layout()
    plt.show()
    
    return mejor_modelo, resultados

# Ejecutar
mejor_modelo, resultados = svm_clasificacion(X, y)
```

### Preguntas de Reflexión
- ¿Qué kernel funciona mejor para este problema?
- ¿Cómo afectan los hiperparámetros C y gamma al rendimiento?
- ¿Por qué es importante escalar las características en SVM?

---

## 🌟 Ejercicio 6: Evaluación Avanzada de Clasificadores (Nivel Senior)

### Objetivo
Implementar evaluación completa de múltiples clasificadores con métricas avanzadas.

### Tarea
Evalúa múltiples clasificadores usando diferentes métricas y técnicas de validación.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                           f1_score, roc_auc_score, confusion_matrix)
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler

def evaluacion_avanzada_clasificadores(X, y):
    """
    Evalúa múltiples clasificadores con métricas avanzadas.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Definir clasificadores
    clasificadores = {
        'Logistic Regression': LogisticRegression(random_state=42),
        'K-Nearest Neighbors': KNeighborsClassifier(n_neighbors=5),
        'Decision Tree': DecisionTreeClassifier(random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'SVM': SVC(random_state=42),
        'Naive Bayes': GaussianNB()
    }
    
    # Métricas a evaluar
    metricas = ['accuracy', 'precision_macro', 'recall_macro', 'f1_macro', 'roc_auc_ovr']
    
    resultados = {}
    
    for nombre, clasificador in clasificadores.items():
        print(f"\nEvaluando {nombre}...")
        
        # Validación cruzada estratificada
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        
        resultados_clasificador = {}
        
        for metrica in metricas:
            scores = cross_val_score(clasificador, X_scaled, y, cv=cv, scoring=metrica)
            resultados_clasificador[metrica] = {
                'mean': scores.mean(),
                'std': scores.std()
            }
        
        resultados[nombre] = resultados_clasificador
        
        # Mostrar resultados
        for metrica in metricas:
            mean_score = resultados_clasificador[metrica]['mean']
            std_score = resultados_clasificador[metrica]['std']
            print(f"  {metrica}: {mean_score:.4f} ± {std_score:.4f}")
    
    # Crear DataFrame de resultados
    df_resultados = pd.DataFrame({
        nombre: {metrica: resultados[nombre][metrica]['mean'] 
                for metrica in metricas}
        for nombre in clasificadores.keys()
    }).T
    
    # Visualización
    plt.figure(figsize=(15, 10))
    
    # Subplot 1: Comparación de métricas
    plt.subplot(2, 3, 1)
    df_resultados['accuracy'].plot(kind='bar')
    plt.title('Accuracy')
    plt.ylabel('Score')
    plt.xticks(rotation=45)
    
    plt.subplot(2, 3, 2)
    df_resultados['precision_macro'].plot(kind='bar')
    plt.title('Precision (Macro)')
    plt.ylabel('Score')
    plt.xticks(rotation=45)
    
    plt.subplot(2, 3, 3)
    df_resultados['recall_macro'].plot(kind='bar')
    plt.title('Recall (Macro)')
    plt.ylabel('Score')
    plt.xticks(rotation=45)
    
    plt.subplot(2, 3, 4)
    df_resultados['f1_macro'].plot(kind='bar')
    plt.title('F1-Score (Macro)')
    plt.ylabel('Score')
    plt.xticks(rotation=45)
    
    plt.subplot(2, 3, 5)
    df_resultados['roc_auc_ovr'].plot(kind='bar')
    plt.title('ROC AUC (OvR)')
    plt.ylabel('Score')
    plt.xticks(rotation=45)
    
    # Subplot 6: Heatmap de métricas
    plt.subplot(2, 3, 6)
    plt.imshow(df_resultados.T, cmap='YlOrRd', aspect='auto')
    plt.colorbar()
    plt.title('Heatmap de Métricas')
    plt.xlabel('Clasificadores')
    plt.ylabel('Métricas')
    plt.xticks(range(len(df_resultados.index)), df_resultados.index, rotation=45)
    plt.yticks(range(len(df_resultados.columns)), df_resultados.columns)
    
    plt.tight_layout()
    plt.show()
    
    # Encontrar mejor clasificador por métrica
    print(f"\n🏆 Mejores Clasificadores por Métrica:")
    for metrica in metricas:
        mejor = df_resultados[metrica].idxmax()
        mejor_score = df_resultados[metrica].max()
        print(f"{metrica}: {mejor} ({mejor_score:.4f})")
    
    return df_resultados

# Crear datos de ejemplo
np.random.seed(42)
n_samples = 1000
n_features = 20

# Crear características
X = np.random.randn(n_samples, n_features)

# Crear variable objetivo (3 clases)
y = np.random.choice([0, 1, 2], n_samples, p=[0.4, 0.35, 0.25])

# Ejecutar evaluación
resultados = evaluacion_avanzada_clasificadores(X, y)
```

### Preguntas de Reflexión
- ¿Qué clasificador obtuvo mejor rendimiento general?
- ¿Cómo interpretas las diferentes métricas?
- ¿Qué factores consideras al elegir un clasificador?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 5: Algoritmos de Clasificación**. 

### 📋 Resumen de lo Aprendido:
- ✅ **Regresión logística** para clasificación binaria
- ✅ **K-Nearest Neighbors** y efecto del parámetro k
- ✅ **Árboles de decisión** e importancia de características
- ✅ **Random Forest** y comparación con árboles individuales
- ✅ **SVM** con diferentes kernels y optimización
- ✅ **Evaluación avanzada** de múltiples clasificadores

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

¡Sigue así! Estás construyendo una base sólida en algoritmos de clasificación. 🎯
