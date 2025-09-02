# Ejercicios Prácticos - Clase 7: Reducción de Dimensionalidad

## 🎯 Objetivo
Aplicar las técnicas fundamentales de reducción de dimensionalidad a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: Análisis de Componentes Principales (PCA) (Nivel Básico)

### Objetivo
Implementar PCA para reducir la dimensionalidad y visualizar datos de alta dimensión.

### Tarea
Aplica PCA al dataset Iris para reducir de 4 a 2 dimensiones y visualiza los resultados.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Cargar dataset Iris
iris = load_iris()
X, y = iris.data, iris.target
feature_names = iris.feature_names
target_names = iris.target_names

def pca_basico(X, y, n_components=2):
    """
    Implementa PCA básico para reducción de dimensionalidad.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Aplicar PCA
    pca = PCA(n_components=n_components)
    X_pca = pca.fit_transform(X_scaled)
    
    # Métricas
    explained_variance_ratio = pca.explained_variance_ratio_
    cumulative_variance = np.cumsum(explained_variance_ratio)
    
    print(f"PCA con {n_components} componentes:")
    print(f"Varianza explicada por componente: {explained_variance_ratio}")
    print(f"Varianza acumulada: {cumulative_variance}")
    print(f"Varianza total explicada: {cumulative_variance[-1]:.4f}")
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Datos originales (2D)
    plt.subplot(1, 3, 1)
    scatter = plt.scatter(X[:, 0], X[:, 1], c=y, cmap='viridis', alpha=0.7)
    plt.xlabel(feature_names[0])
    plt.ylabel(feature_names[1])
    plt.title('Datos Originales (2D)')
    plt.colorbar(scatter)
    
    # Subplot 2: Datos después de PCA
    plt.subplot(1, 3, 2)
    scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=y, cmap='viridis', alpha=0.7)
    plt.xlabel(f'PC1 ({explained_variance_ratio[0]:.2%} varianza)')
    plt.ylabel(f'PC2 ({explained_variance_ratio[1]:.2%} varianza)')
    plt.title('Datos después de PCA')
    plt.colorbar(scatter)
    
    # Subplot 3: Varianza explicada
    plt.subplot(1, 3, 3)
    plt.bar(range(1, len(explained_variance_ratio) + 1), explained_variance_ratio)
    plt.xlabel('Componente Principal')
    plt.ylabel('Varianza Explicada')
    plt.title('Varianza Explicada por Componente')
    
    plt.tight_layout()
    plt.show()
    
    return pca, X_pca, explained_variance_ratio

# Ejecutar
pca, X_pca, explained_variance = pca_basico(X, y)
```

### Preguntas de Reflexión
- ¿Qué porcentaje de varianza se conserva con 2 componentes?
- ¿Cómo interpretas las componentes principales?
- ¿Qué ventajas tiene PCA para visualización?

---

## 🔍 Ejercicio 2: Selección del Número Óptimo de Componentes (Nivel Básico-Intermedio)

### Objetivo
Implementar métodos para encontrar el número óptimo de componentes principales.

### Tarea
Encuentra el número óptimo de componentes usando diferentes criterios.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_wine
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Cargar dataset Wine
wine = load_wine()
X, y = wine.data, wine.target
feature_names = wine.feature_names

def encontrar_componentes_optimos(X, max_components=None):
    """
    Encuentra el número óptimo de componentes principales.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    if max_components is None:
        max_components = min(X.shape[0], X.shape[1])
    
    # Probar diferentes números de componentes
    n_components_range = range(1, max_components + 1)
    explained_variance_ratios = []
    cumulative_variances = []
    
    for n_components in n_components_range:
        pca = PCA(n_components=n_components)
        pca.fit(X_scaled)
        explained_variance_ratios.append(pca.explained_variance_ratio_)
        cumulative_variances.append(np.cumsum(pca.explained_variance_ratio_)[-1])
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Varianza explicada por componente
    plt.subplot(1, 3, 1)
    plt.plot(n_components_range, [ratios[0] for ratios in explained_variance_ratios], 'bo-', label='PC1')
    plt.plot(n_components_range, [ratios[1] if len(ratios) > 1 else 0 for ratios in explained_variance_ratios], 'ro-', label='PC2')
    plt.plot(n_components_range, [ratios[2] if len(ratios) > 2 else 0 for ratios in explained_variance_ratios], 'go-', label='PC3')
    plt.xlabel('Número de Componentes')
    plt.ylabel('Varianza Explicada')
    plt.title('Varianza Explicada por Componente')
    plt.legend()
    plt.grid(True)
    
    # Subplot 2: Varianza acumulada
    plt.subplot(1, 3, 2)
    plt.plot(n_components_range, cumulative_variances, 'bo-')
    plt.axhline(y=0.95, color='r', linestyle='--', label='95% varianza')
    plt.axhline(y=0.99, color='g', linestyle='--', label='99% varianza')
    plt.xlabel('Número de Componentes')
    plt.ylabel('Varianza Acumulada')
    plt.title('Varianza Acumulada')
    plt.legend()
    plt.grid(True)
    
    # Subplot 3: Criterio del codo
    plt.subplot(1, 3, 3)
    plt.plot(n_components_range, cumulative_variances, 'bo-')
    plt.xlabel('Número de Componentes')
    plt.ylabel('Varianza Acumulada')
    plt.title('Criterio del Codo')
    plt.grid(True)
    
    plt.tight_layout()
    plt.show()
    
    # Encontrar número óptimo
    n_components_95 = next(i for i, var in enumerate(cumulative_variances, 1) if var >= 0.95)
    n_components_99 = next(i for i, var in enumerate(cumulative_variances, 1) if var >= 0.99)
    
    print(f"Número de componentes para 95% varianza: {n_components_95}")
    print(f"Número de componentes para 99% varianza: {n_components_99}")
    
    return n_components_95, n_components_99, cumulative_variances

# Ejecutar
n_comp_95, n_comp_99, cumulative_var = encontrar_componentes_optimos(X)
```

### Preguntas de Reflexión
- ¿Cuántos componentes necesitas para conservar el 95% de la varianza?
- ¿Cómo interpretas el criterio del codo?
- ¿Qué criterio usarías en un proyecto real?

---

## 📊 Ejercicio 3: Análisis de Factores Comunes (FA) (Nivel Intermedio)

### Objetivo
Implementar Análisis de Factores Comunes y comparar con PCA.

### Tarea
Aplica Análisis de Factores Comunes a datos de satisfacción del cliente.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.decomposition import FactorAnalysis
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Crear datos sintéticos de satisfacción del cliente
np.random.seed(42)
n_samples = 500

# Crear factores latentes
factor1 = np.random.normal(0, 1, n_samples)  # Calidad del producto
factor2 = np.random.normal(0, 1, n_samples)  # Atención al cliente

# Crear variables observadas
datos = {
    'calidad_producto': factor1 + np.random.normal(0, 0.5, n_samples),
    'precio_justo': 0.7 * factor1 + 0.3 * factor2 + np.random.normal(0, 0.5, n_samples),
    'diseno_atractivo': 0.8 * factor1 + np.random.normal(0, 0.5, n_samples),
    'atencion_cliente': factor2 + np.random.normal(0, 0.5, n_samples),
    'tiempo_respuesta': 0.6 * factor2 + np.random.normal(0, 0.5, n_samples),
    'amabilidad': 0.9 * factor2 + np.random.normal(0, 0.5, n_samples),
    'facilidad_compra': 0.5 * factor1 + 0.5 * factor2 + np.random.normal(0, 0.5, n_samples),
    'recomendacion': 0.7 * factor1 + 0.7 * factor2 + np.random.normal(0, 0.5, n_samples)
}

df = pd.DataFrame(datos)
X = df.values

def analisis_factores_comunes(X, n_components=2):
    """
    Implementa Análisis de Factores Comunes y compara con PCA.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Análisis de Factores Comunes
    fa = FactorAnalysis(n_components=n_components, random_state=42)
    X_fa = fa.fit_transform(X_scaled)
    
    # PCA para comparación
    pca = PCA(n_components=n_components)
    X_pca = pca.fit_transform(X_scaled)
    
    # Métricas
    fa_variance = fa.get_covariance()
    pca_variance = pca.explained_variance_ratio_
    
    print(f"Análisis de Factores Comunes con {n_components} factores:")
    print(f"Varianza explicada por factor: {pca_variance}")
    print(f"Varianza total explicada: {np.sum(pca_variance):.4f}")
    
    # Visualización
    plt.figure(figsize=(15, 10))
    
    # Subplot 1: Datos originales (2D)
    plt.subplot(2, 3, 1)
    scatter = plt.scatter(X[:, 0], X[:, 1], alpha=0.7)
    plt.xlabel('Calidad del Producto')
    plt.ylabel('Precio Justo')
    plt.title('Datos Originales (2D)')
    
    # Subplot 2: Factores Comunes
    plt.subplot(2, 3, 2)
    scatter = plt.scatter(X_fa[:, 0], X_fa[:, 1], alpha=0.7)
    plt.xlabel('Factor 1')
    plt.ylabel('Factor 2')
    plt.title('Factores Comunes')
    
    # Subplot 3: PCA
    plt.subplot(2, 3, 3)
    scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], alpha=0.7)
    plt.xlabel(f'PC1 ({pca_variance[0]:.2%})')
    plt.ylabel(f'PC2 ({pca_variance[1]:.2%})')
    plt.title('PCA')
    
    # Subplot 4: Cargas factoriales
    plt.subplot(2, 3, 4)
    loadings = fa.components_.T
    feature_names = df.columns
    plt.barh(feature_names, loadings[:, 0], alpha=0.7, label='Factor 1')
    plt.xlabel('Carga Factorial')
    plt.title('Cargas Factoriales - Factor 1')
    plt.legend()
    
    # Subplot 5: Cargas factoriales Factor 2
    plt.subplot(2, 3, 5)
    plt.barh(feature_names, loadings[:, 1], alpha=0.7, label='Factor 2')
    plt.xlabel('Carga Factorial')
    plt.title('Cargas Factoriales - Factor 2')
    plt.legend()
    
    # Subplot 6: Comparación de varianza
    plt.subplot(2, 3, 6)
    plt.bar(['Factor 1', 'Factor 2'], pca_variance, alpha=0.7)
    plt.ylabel('Varianza Explicada')
    plt.title('Varianza Explicada por Factor')
    
    plt.tight_layout()
    plt.show()
    
    return fa, X_fa, loadings

# Ejecutar
fa, X_fa, loadings = analisis_factores_comunes(X)
```

### Preguntas de Reflexión
- ¿Cómo interpretas las cargas factoriales?
- ¿Qué diferencias observas entre FA y PCA?
- ¿Cuándo usarías cada método?

---

## 🎯 Ejercicio 4: t-SNE para Visualización (Nivel Avanzado)

### Objetivo
Implementar t-SNE para visualización de datos de alta dimensión.

### Tarea
Aplica t-SNE al dataset de dígitos manuscritos para visualización.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.manifold import TSNE
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Cargar dataset de dígitos
digits = load_digits()
X, y = digits.data, digits.target

def tsne_visualizacion(X, y, n_components=2, perplexity=30):
    """
    Implementa t-SNE para visualización de datos de alta dimensión.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Aplicar t-SNE
    tsne = TSNE(n_components=n_components, perplexity=perplexity, random_state=42)
    X_tsne = tsne.fit_transform(X_scaled)
    
    # PCA para comparación
    pca = PCA(n_components=n_components)
    X_pca = pca.fit_transform(X_scaled)
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: PCA
    plt.subplot(1, 3, 1)
    scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=y, cmap='tab10', alpha=0.7)
    plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]:.2%})')
    plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]:.2%})')
    plt.title('PCA')
    plt.colorbar(scatter)
    
    # Subplot 2: t-SNE
    plt.subplot(1, 3, 2)
    scatter = plt.scatter(X_tsne[:, 0], X_tsne[:, 1], c=y, cmap='tab10', alpha=0.7)
    plt.xlabel('t-SNE 1')
    plt.ylabel('t-SNE 2')
    plt.title(f't-SNE (perplexity={perplexity})')
    plt.colorbar(scatter)
    
    # Subplot 3: Comparación de perplexity
    plt.subplot(1, 3, 3)
    perplexities = [5, 30, 50, 100]
    colors = ['red', 'blue', 'green', 'orange']
    
    for i, perp in enumerate(perplexities):
        tsne_temp = TSNE(n_components=2, perplexity=perp, random_state=42)
        X_temp = tsne_temp.fit_transform(X_scaled)
        plt.scatter(X_temp[:, 0], X_temp[:, 1], c=y, cmap='tab10', alpha=0.5, label=f'perplexity={perp}')
    
    plt.xlabel('t-SNE 1')
    plt.ylabel('t-SNE 2')
    plt.title('Efecto de Perplexity')
    plt.legend()
    
    plt.tight_layout()
    plt.show()
    
    return tsne, X_tsne

# Ejecutar
tsne, X_tsne = tsne_visualizacion(X, y)
```

### Preguntas de Reflexión
- ¿Cómo afecta el parámetro perplexity a los resultados?
- ¿Qué ventajas tiene t-SNE sobre PCA para visualización?
- ¿Cuándo usarías t-SNE vs PCA?

---

## 🚀 Ejercicio 5: Reducción de Dimensionalidad con Múltiples Técnicas (Nivel Senior)

### Objetivo
Comparar múltiples técnicas de reducción de dimensionalidad.

### Tarea
Compara PCA, FA, t-SNE y UMAP en un dataset real.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_wine
from sklearn.decomposition import PCA, FactorAnalysis
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler

# Cargar dataset Wine
wine = load_wine()
X, y = wine.data, wine.target
feature_names = wine.feature_names
target_names = wine.target_names

def comparar_tecnicas_reduccion(X, y):
    """
    Compara múltiples técnicas de reducción de dimensionalidad.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Técnicas a comparar
    tecnicas = {
        'PCA': PCA(n_components=2, random_state=42),
        'Factor Analysis': FactorAnalysis(n_components=2, random_state=42),
        't-SNE': TSNE(n_components=2, random_state=42)
    }
    
    resultados = {}
    
    for nombre, tecnica in tecnicas.items():
        # Aplicar técnica
        X_reduced = tecnica.fit_transform(X_scaled)
        
        # Métricas
        if hasattr(tecnica, 'explained_variance_ratio_'):
            variance_ratio = tecnica.explained_variance_ratio_
            total_variance = np.sum(variance_ratio)
        else:
            variance_ratio = None
            total_variance = None
        
        resultados[nombre] = {
            'X_reduced': X_reduced,
            'variance_ratio': variance_ratio,
            'total_variance': total_variance
        }
        
        print(f"{nombre}:")
        if total_variance is not None:
            print(f"  Varianza total explicada: {total_variance:.4f}")
        print()
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    for i, (nombre, resultado) in enumerate(resultados.items()):
        plt.subplot(1, 3, i+1)
        X_reduced = resultado['X_reduced']
        
        scatter = plt.scatter(X_reduced[:, 0], X_reduced[:, 1], c=y, cmap='viridis', alpha=0.7)
        plt.xlabel(f'{nombre} 1')
        plt.ylabel(f'{nombre} 2')
        plt.title(f'{nombre}')
        plt.colorbar(scatter)
    
    plt.tight_layout()
    plt.show()
    
    return resultados

# Ejecutar
resultados = comparar_tecnicas_reduccion(X, y)
```

### Preguntas de Reflexión
- ¿Qué técnica conserva mejor la estructura de los datos?
- ¿Cómo interpretas las diferencias entre las técnicas?
- ¿Qué factores consideras al elegir una técnica?

---

## 🌟 Ejercicio 6: Reducción de Dimensionalidad Avanzada (Nivel Senior)

### Objetivo
Implementar técnicas avanzadas de reducción de dimensionalidad.

### Tarea
Crea un sistema completo de reducción de dimensionalidad con evaluación.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification, make_regression
from sklearn.decomposition import PCA, FactorAnalysis, FastICA
from sklearn.manifold import TSNE, Isomap, LocallyLinearEmbedding
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

def reduccion_dimensionalidad_avanzada():
    """
    Implementa reducción de dimensionalidad avanzada con múltiples datasets.
    """
    # Crear diferentes tipos de datasets
    datasets = {
        'Clasificación': make_classification(n_samples=1000, n_features=20, n_informative=15, 
                                           n_redundant=5, n_classes=3, random_state=42),
        'Regresión': make_regression(n_samples=1000, n_features=20, n_informative=15, 
                                   noise=0.1, random_state=42)
    }
    
    tecnicas = {
        'PCA': PCA(n_components=2, random_state=42),
        'Factor Analysis': FactorAnalysis(n_components=2, random_state=42),
        'FastICA': FastICA(n_components=2, random_state=42),
        't-SNE': TSNE(n_components=2, random_state=42),
        'Isomap': Isomap(n_components=2, n_neighbors=10),
        'LLE': LocallyLinearEmbedding(n_components=2, n_neighbors=10, random_state=42)
    }
    
    resultados_completos = {}
    
    for dataset_name, (X, y) in datasets.items():
        print(f"\n{'='*50}")
        print(f"Dataset: {dataset_name}")
        print(f"{'='*50}")
        
        # Escalar características
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        resultados_dataset = {}
        
        for nombre, tecnica in tecnicas.items():
            try:
                # Aplicar técnica
                X_reduced = tecnica.fit_transform(X_scaled)
                
                # Métricas
                if hasattr(tecnica, 'explained_variance_ratio_'):
                    variance_ratio = tecnica.explained_variance_ratio_
                    total_variance = np.sum(variance_ratio)
                else:
                    variance_ratio = None
                    total_variance = None
                
                # Evaluación con clasificador (solo para dataset de clasificación)
                if dataset_name == 'Clasificación':
                    X_train, X_test, y_train, y_test = train_test_split(X_reduced, y, test_size=0.2, random_state=42)
                    clf = RandomForestClassifier(n_estimators=100, random_state=42)
                    clf.fit(X_train, y_train)
                    y_pred = clf.predict(X_test)
                    accuracy = accuracy_score(y_test, y_pred)
                else:
                    accuracy = None
                
                resultados_dataset[nombre] = {
                    'X_reduced': X_reduced,
                    'variance_ratio': variance_ratio,
                    'total_variance': total_variance,
                    'accuracy': accuracy
                }
                
                print(f"{nombre}:")
                if total_variance is not None:
                    print(f"  Varianza total explicada: {total_variance:.4f}")
                if accuracy is not None:
                    print(f"  Accuracy: {accuracy:.4f}")
                print()
                
            except Exception as e:
                print(f"{nombre}: Error - {str(e)}")
                resultados_dataset[nombre] = None
        
        resultados_completos[dataset_name] = resultados_dataset
    
    # Visualización completa
    plt.figure(figsize=(20, 10))
    
    for i, (dataset_name, (X, y)) in enumerate(datasets.items()):
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        for j, (nombre, resultado) in enumerate(resultados_completos[dataset_name].items()):
            if resultado is not None:
                plt.subplot(2, 6, i*6 + j + 1)
                X_reduced = resultado['X_reduced']
                
                scatter = plt.scatter(X_reduced[:, 0], X_reduced[:, 1], c=y, cmap='viridis', alpha=0.7)
                plt.xlabel(f'{nombre} 1')
                plt.ylabel(f'{nombre} 2')
                plt.title(f'{nombre}')
                plt.colorbar(scatter)
    
    plt.tight_layout()
    plt.show()
    
    # Resumen de resultados
    print(f"\n{'='*60}")
    print("RESUMEN DE RESULTADOS")
    print(f"{'='*60}")
    
    for dataset_name in datasets.keys():
        print(f"\n{dataset_name}:")
        for nombre, resultado in resultados_completos[dataset_name].items():
            if resultado is not None:
                if resultado['total_variance'] is not None:
                    print(f"  {nombre}: Varianza={resultado['total_variance']:.3f}")
                if resultado['accuracy'] is not None:
                    print(f"  {nombre}: Accuracy={resultado['accuracy']:.3f}")
    
    return resultados_completos

# Ejecutar
resultados_completos = reduccion_dimensionalidad_avanzada()
```

### Preguntas de Reflexión
- ¿Qué técnica funciona mejor para cada tipo de dataset?
- ¿Cómo interpretas las diferentes métricas de evaluación?
- ¿Qué factores consideras al elegir una técnica de reducción?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 7: Reducción de Dimensionalidad**. 

### 📋 Resumen de lo Aprendido:
- ✅ **PCA** para reducción de dimensionalidad y visualización
- ✅ **Selección del número óptimo** de componentes
- ✅ **Análisis de Factores Comunes** y comparación con PCA
- ✅ **t-SNE** para visualización de datos de alta dimensión
- ✅ **Comparación de técnicas** de reducción de dimensionalidad
- ✅ **Técnicas avanzadas** con evaluación completa

### 🚀 Próximos Pasos:
1. **Practica** con los ejercicios hasta dominarlos
2. **Experimenta** con diferentes datasets
3. **Aplica** estas técnicas a proyectos reales
4. **Continúa** con la siguiente clase del curso

### 💡 Consejos:
- Ejecuta cada ejercicio paso a paso
- Modifica los parámetros para ver cómo cambian los resultados
- Documenta tus observaciones y aprendizajes
- Comparte tus dudas en la comunidad

¡Sigue así! Estás construyendo una base sólida en reducción de dimensionalidad. 🎯
