# Ejercicios Prácticos - Clase 6: Algoritmos de Clustering

## 🎯 Objetivo
Aplicar los algoritmos fundamentales de clustering a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: K-Means Clustering (Nivel Básico)

### Objetivo
Implementar K-Means para agrupar datos y entender el concepto de centroides.

### Tarea
Crea un modelo K-Means para agrupar clientes según sus características de compra.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# Crear datos sintéticos
np.random.seed(42)
n_samples = 300

datos = {
    'edad': np.random.normal(35, 10, n_samples),
    'ingresos': np.random.normal(50000, 20000, n_samples),
    'gastos_mensuales': np.random.normal(3000, 1000, n_samples),
    'frecuencia_compra': np.random.exponential(2, n_samples)
}

df = pd.DataFrame(datos)

def kmeans_clustering_basico(df, k=3):
    """
    Implementa K-Means clustering básico.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df)
    
    # Crear y entrenar modelo
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)
    
    # Métricas
    silhouette = silhouette_score(X_scaled, clusters)
    inertia = kmeans.inertia_
    
    print(f"K-Means con {k} clusters:")
    print(f"Silhouette Score: {silhouette:.4f}")
    print(f"Inertia: {inertia:.2f}")
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Edad vs Ingresos
    plt.subplot(1, 3, 1)
    scatter = plt.scatter(df['edad'], df['ingresos'], c=clusters, cmap='viridis', alpha=0.7)
    plt.scatter(kmeans.cluster_centers_[:, 0], kmeans.cluster_centers_[:, 1], 
                c='red', marker='x', s=200, linewidths=3)
    plt.xlabel('Edad')
    plt.ylabel('Ingresos')
    plt.title('Clusters: Edad vs Ingresos')
    plt.colorbar(scatter)
    
    # Subplot 2: Ingresos vs Gastos
    plt.subplot(1, 3, 2)
    scatter = plt.scatter(df['ingresos'], df['gastos_mensuales'], c=clusters, cmap='viridis', alpha=0.7)
    plt.scatter(kmeans.cluster_centers_[:, 1], kmeans.cluster_centers_[:, 2], 
                c='red', marker='x', s=200, linewidths=3)
    plt.xlabel('Ingresos')
    plt.ylabel('Gastos Mensuales')
    plt.title('Clusters: Ingresos vs Gastos')
    plt.colorbar(scatter)
    
    # Subplot 3: Distribución de clusters
    plt.subplot(1, 3, 3)
    plt.hist(clusters, bins=k, alpha=0.7, edgecolor='black')
    plt.xlabel('Cluster')
    plt.ylabel('Frecuencia')
    plt.title('Distribución de Clusters')
    
    plt.tight_layout()
    plt.show()
    
    return kmeans, clusters

# Ejecutar
kmeans, clusters = kmeans_clustering_basico(df)
```

### Preguntas de Reflexión
- ¿Qué características definen cada cluster?
- ¿Cómo interpretas el silhouette score?
- ¿Qué significa la inertia del modelo?

---

## 🔍 Ejercicio 2: Selección del Número Óptimo de Clusters (Nivel Básico-Intermedio)

### Objetivo
Implementar métodos para encontrar el número óptimo de clusters.

### Tarea
Encuentra el número óptimo de clusters usando el método del codo y silhouette score.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

def encontrar_k_optimo(df, max_k=10):
    """
    Encuentra el número óptimo de clusters.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df)
    
    # Probar diferentes valores de k
    k_range = range(2, max_k + 1)
    inertias = []
    silhouette_scores = []
    
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(X_scaled)
        
        inertias.append(kmeans.inertia_)
        silhouette_scores.append(silhouette_score(X_scaled, clusters))
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Método del codo
    plt.subplot(1, 3, 1)
    plt.plot(k_range, inertias, 'bo-')
    plt.xlabel('Número de Clusters (k)')
    plt.ylabel('Inertia')
    plt.title('Método del Codo')
    plt.grid(True)
    
    # Subplot 2: Silhouette Score
    plt.subplot(1, 3, 2)
    plt.plot(k_range, silhouette_scores, 'ro-')
    plt.xlabel('Número de Clusters (k)')
    plt.ylabel('Silhouette Score')
    plt.title('Silhouette Score')
    plt.grid(True)
    
    # Subplot 3: Comparación
    plt.subplot(1, 3, 3)
    plt.plot(k_range, inertias, 'bo-', label='Inertia')
    plt.plot(k_range, silhouette_scores, 'ro-', label='Silhouette')
    plt.xlabel('Número de Clusters (k)')
    plt.ylabel('Score')
    plt.title('Comparación de Métricas')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.show()
    
    # Encontrar k óptimo
    k_optimo_silhouette = k_range[np.argmax(silhouette_scores)]
    
    print(f"K óptimo según Silhouette Score: {k_optimo_silhouette}")
    print(f"Mejor Silhouette Score: {max(silhouette_scores):.4f}")
    
    return k_optimo_silhouette, inertias, silhouette_scores

# Ejecutar
k_optimo, inertias, silhouette_scores = encontrar_k_optimo(df)
```

### Preguntas de Reflexión
- ¿Por qué el método del codo es subjetivo?
- ¿Qué ventajas tiene el silhouette score?
- ¿Cómo interpretas los resultados?

---

## 📊 Ejercicio 3: Clustering Jerárquico (Nivel Intermedio)

### Objetivo
Implementar clustering jerárquico y entender los dendrogramas.

### Tarea
Crea un modelo de clustering jerárquico para agrupar productos según sus características.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.metrics import silhouette_score

# Crear datos sintéticos de productos
np.random.seed(42)
n_samples = 200

datos = {
    'precio': np.random.normal(100, 30, n_samples),
    'calidad': np.random.normal(7, 2, n_samples),
    'popularidad': np.random.exponential(5, n_samples),
    'durabilidad': np.random.normal(8, 1.5, n_samples)
}

df = pd.DataFrame(datos)

def clustering_jerarquico(df, n_clusters=4):
    """
    Implementa clustering jerárquico.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df)
    
    # Clustering jerárquico
    clustering = AgglomerativeClustering(n_clusters=n_clusters)
    clusters = clustering.fit_predict(X_scaled)
    
    # Métricas
    silhouette = silhouette_score(X_scaled, clusters)
    
    print(f"Clustering Jerárquico con {n_clusters} clusters:")
    print(f"Silhouette Score: {silhouette:.4f}")
    
    # Crear dendrograma
    linkage_matrix = linkage(X_scaled, method='ward')
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Dendrograma
    plt.subplot(1, 3, 1)
    dendrogram(linkage_matrix, truncate_mode='level', p=5)
    plt.title('Dendrograma')
    plt.xlabel('Índice del Punto')
    plt.ylabel('Distancia')
    
    # Subplot 2: Precio vs Calidad
    plt.subplot(1, 3, 2)
    scatter = plt.scatter(df['precio'], df['calidad'], c=clusters, cmap='viridis', alpha=0.7)
    plt.xlabel('Precio')
    plt.ylabel('Calidad')
    plt.title('Clusters: Precio vs Calidad')
    plt.colorbar(scatter)
    
    # Subplot 3: Popularidad vs Durabilidad
    plt.subplot(1, 3, 3)
    scatter = plt.scatter(df['popularidad'], df['durabilidad'], c=clusters, cmap='viridis', alpha=0.7)
    plt.xlabel('Popularidad')
    plt.ylabel('Durabilidad')
    plt.title('Clusters: Popularidad vs Durabilidad')
    plt.colorbar(scatter)
    
    plt.tight_layout()
    plt.show()
    
    return clustering, clusters, linkage_matrix

# Ejecutar
clustering, clusters, linkage_matrix = clustering_jerarquico(df)
```

### Preguntas de Reflexión
- ¿Cómo interpretas el dendrograma?
- ¿Qué ventajas tiene el clustering jerárquico?
- ¿Cuándo usarías clustering jerárquico vs K-Means?

---

## 🎯 Ejercicio 4: DBSCAN Clustering (Nivel Avanzado)

### Objetivo
Implementar DBSCAN para detectar clusters de forma irregular y outliers.

### Tarea
Crea un modelo DBSCAN para detectar patrones en datos de tráfico.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# Crear datos sintéticos de tráfico
np.random.seed(42)
n_samples = 500

# Crear clusters de forma irregular
cluster1 = np.random.multivariate_normal([0, 0], [[1, 0.5], [0.5, 1]], 100)
cluster2 = np.random.multivariate_normal([5, 5], [[0.8, -0.3], [-0.3, 0.8]], 150)
cluster3 = np.random.multivariate_normal([-3, 4], [[0.5, 0], [0, 0.5]], 80)

# Agregar outliers
outliers = np.random.uniform(-6, 8, (20, 2))

# Combinar datos
X = np.vstack([cluster1, cluster2, cluster3, outliers])
df = pd.DataFrame(X, columns=['x', 'y'])

def dbscan_clustering(df, eps=0.5, min_samples=5):
    """
    Implementa DBSCAN clustering.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df)
    
    # Clustering DBSCAN
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    clusters = dbscan.fit_predict(X_scaled)
    
    # Métricas
    n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
    n_noise = list(clusters).count(-1)
    silhouette = silhouette_score(X_scaled, clusters) if n_clusters > 1 else -1
    
    print(f"DBSCAN con eps={eps}, min_samples={min_samples}:")
    print(f"Número de clusters: {n_clusters}")
    print(f"Número de outliers: {n_noise}")
    print(f"Silhouette Score: {silhouette:.4f}")
    
    # Visualización
    plt.figure(figsize=(15, 5))
    
    # Subplot 1: Clusters originales
    plt.subplot(1, 3, 1)
    plt.scatter(df['x'], df['y'], alpha=0.7)
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.title('Datos Originales')
    
    # Subplot 2: Clusters DBSCAN
    plt.subplot(1, 3, 2)
    unique_labels = set(clusters)
    colors = plt.cm.Spectral(np.linspace(0, 1, len(unique_labels)))
    
    for k, col in zip(unique_labels, colors):
        if k == -1:
            col = 'black'  # Outliers en negro
            marker = 'x'
            label = 'Outliers'
        else:
            marker = 'o'
            label = f'Cluster {k}'
        
        class_member_mask = (clusters == k)
        xy = X_scaled[class_member_mask]
        plt.scatter(xy[:, 0], xy[:, 1], c=[col], marker=marker, 
                   alpha=0.7, label=label)
    
    plt.xlabel('X (escalado)')
    plt.ylabel('Y (escalado)')
    plt.title('Clusters DBSCAN')
    plt.legend()
    
    # Subplot 3: Comparación de parámetros
    plt.subplot(1, 3, 3)
    eps_values = [0.3, 0.5, 0.7, 1.0]
    n_clusters_list = []
    
    for eps_val in eps_values:
        dbscan_test = DBSCAN(eps=eps_val, min_samples=min_samples)
        clusters_test = dbscan_test.fit_predict(X_scaled)
        n_clusters_test = len(set(clusters_test)) - (1 if -1 in clusters_test else 0)
        n_clusters_list.append(n_clusters_test)
    
    plt.plot(eps_values, n_clusters_list, 'bo-')
    plt.xlabel('Eps')
    plt.ylabel('Número de Clusters')
    plt.title('Efecto del Parámetro Eps')
    plt.grid(True)
    
    plt.tight_layout()
    plt.show()
    
    return dbscan, clusters

# Ejecutar
dbscan, clusters = dbscan_clustering(df)
```

### Preguntas de Reflexión
- ¿Cómo afecta el parámetro eps al número de clusters?
- ¿Qué ventajas tiene DBSCAN sobre K-Means?
- ¿Cómo interpretas los outliers detectados?

---

## 🚀 Ejercicio 5: Clustering con Múltiples Algoritmos (Nivel Senior)

### Objetivo
Comparar múltiples algoritmos de clustering y evaluar su rendimiento.

### Tarea
Compara K-Means, Clustering Jerárquico y DBSCAN en un dataset real.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.datasets import make_blobs

# Crear dataset sintético
X, y_true = make_blobs(n_samples=300, centers=4, cluster_std=1.5, random_state=42)
df = pd.DataFrame(X, columns=['feature_1', 'feature_2'])

def comparar_algoritmos_clustering(df, y_true):
    """
    Compara múltiples algoritmos de clustering.
    """
    # Escalar características
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df)
    
    # Algoritmos a comparar
    algoritmos = {
        'K-Means': KMeans(n_clusters=4, random_state=42, n_init=10),
        'Clustering Jerárquico': AgglomerativeClustering(n_clusters=4),
        'DBSCAN': DBSCAN(eps=0.5, min_samples=5)
    }
    
    resultados = {}
    
    for nombre, algoritmo in algoritmos.items():
        # Entrenar modelo
        clusters = algoritmo.fit_predict(X_scaled)
        
        # Métricas
        silhouette = silhouette_score(X_scaled, clusters) if len(set(clusters)) > 1 else -1
        ari = adjusted_rand_score(y_true, clusters)
        n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
        
        resultados[nombre] = {
            'clusters': clusters,
            'silhouette': silhouette,
            'ari': ari,
            'n_clusters': n_clusters
        }
        
        print(f"{nombre}:")
        print(f"  Número de clusters: {n_clusters}")
        print(f"  Silhouette Score: {silhouette:.4f}")
        print(f"  Adjusted Rand Index: {ari:.4f}")
        print()
    
    # Visualización
    plt.figure(figsize=(15, 10))
    
    # Subplot 1: Datos originales
    plt.subplot(2, 3, 1)
    plt.scatter(df['feature_1'], df['feature_2'], c=y_true, cmap='viridis', alpha=0.7)
    plt.xlabel('Feature 1')
    plt.ylabel('Feature 2')
    plt.title('Datos Originales')
    
    # Subplot 2-4: Resultados de cada algoritmo
    for i, (nombre, resultado) in enumerate(resultados.items()):
        plt.subplot(2, 3, i+2)
        clusters = resultado['clusters']
        
        if nombre == 'DBSCAN':
            unique_labels = set(clusters)
            colors = plt.cm.Spectral(np.linspace(0, 1, len(unique_labels)))
            
            for k, col in zip(unique_labels, colors):
                if k == -1:
                    col = 'black'
                    marker = 'x'
                else:
                    marker = 'o'
                
                class_member_mask = (clusters == k)
                xy = X_scaled[class_member_mask]
                plt.scatter(xy[:, 0], xy[:, 1], c=[col], marker=marker, alpha=0.7)
        else:
            plt.scatter(X_scaled[:, 0], X_scaled[:, 1], c=clusters, cmap='viridis', alpha=0.7)
        
        plt.xlabel('Feature 1 (escalado)')
        plt.ylabel('Feature 2 (escalado)')
        plt.title(f'{nombre}\nSilhouette: {resultado["silhouette"]:.3f}')
    
    # Subplot 5: Comparación de métricas
    plt.subplot(2, 3, 5)
    nombres = list(resultados.keys())
    silhouette_scores = [resultados[n]['silhouette'] for n in nombres]
    ari_scores = [resultados[n]['ari'] for n in nombres]
    
    x = np.arange(len(nombres))
    width = 0.35
    
    plt.bar(x - width/2, silhouette_scores, width, label='Silhouette Score')
    plt.bar(x + width/2, ari_scores, width, label='Adjusted Rand Index')
    
    plt.xlabel('Algoritmo')
    plt.ylabel('Score')
    plt.title('Comparación de Métricas')
    plt.xticks(x, nombres, rotation=45)
    plt.legend()
    
    # Subplot 6: Número de clusters
    plt.subplot(2, 3, 6)
    n_clusters_list = [resultados[n]['n_clusters'] for n in nombres]
    plt.bar(nombres, n_clusters_list)
    plt.xlabel('Algoritmo')
    plt.ylabel('Número de Clusters')
    plt.title('Número de Clusters Detectados')
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    return resultados

# Ejecutar
resultados = comparar_algoritmos_clustering(df, y_true)
```

### Preguntas de Reflexión
- ¿Qué algoritmo obtuvo mejor rendimiento?
- ¿Cómo interpretas las diferentes métricas?
- ¿Qué factores consideras al elegir un algoritmo?

---

## 🌟 Ejercicio 6: Clustering Avanzado y Evaluación (Nivel Senior)

### Objetivo
Implementar técnicas avanzadas de clustering y evaluación.

### Tarea
Crea un sistema completo de clustering con evaluación avanzada.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (silhouette_score, adjusted_rand_score, 
                           calinski_harabasz_score, davies_bouldin_score)
from sklearn.datasets import make_blobs, make_circles, make_moons

def clustering_avanzado():
    """
    Implementa clustering avanzado con múltiples datasets.
    """
    # Crear diferentes tipos de datasets
    datasets = {
        'Blobs': make_blobs(n_samples=300, centers=4, cluster_std=1.5, random_state=42),
        'Circles': make_circles(n_samples=300, noise=0.1, factor=0.3, random_state=42),
        'Moons': make_moons(n_samples=300, noise=0.1, random_state=42)
    }
    
    algoritmos = {
        'K-Means': KMeans(n_clusters=4, random_state=42, n_init=10),
        'Clustering Jerárquico': AgglomerativeClustering(n_clusters=4),
        'DBSCAN': DBSCAN(eps=0.3, min_samples=5)
    }
    
    resultados_completos = {}
    
    for dataset_name, (X, y_true) in datasets.items():
        print(f"\n{'='*50}")
        print(f"Dataset: {dataset_name}")
        print(f"{'='*50}")
        
        df = pd.DataFrame(X, columns=['feature_1', 'feature_2'])
        
        # Escalar características
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(df)
        
        resultados_dataset = {}
        
        for nombre, algoritmo in algoritmos.items():
            # Entrenar modelo
            clusters = algoritmo.fit_predict(X_scaled)
            
            # Métricas
            silhouette = silhouette_score(X_scaled, clusters) if len(set(clusters)) > 1 else -1
            ari = adjusted_rand_score(y_true, clusters)
            calinski = calinski_harabasz_score(X_scaled, clusters) if len(set(clusters)) > 1 else 0
            davies_bouldin = davies_bouldin_score(X_scaled, clusters) if len(set(clusters)) > 1 else float('inf')
            n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
            
            resultados_dataset[nombre] = {
                'clusters': clusters,
                'silhouette': silhouette,
                'ari': ari,
                'calinski': calinski,
                'davies_bouldin': davies_bouldin,
                'n_clusters': n_clusters
            }
            
            print(f"{nombre}:")
            print(f"  Número de clusters: {n_clusters}")
            print(f"  Silhouette Score: {silhouette:.4f}")
            print(f"  Adjusted Rand Index: {ari:.4f}")
            print(f"  Calinski-Harabasz Score: {calinski:.4f}")
            print(f"  Davies-Bouldin Score: {davies_bouldin:.4f}")
            print()
        
        resultados_completos[dataset_name] = resultados_dataset
    
    # Visualización completa
    plt.figure(figsize=(20, 15))
    
    for i, (dataset_name, (X, y_true)) in enumerate(datasets.items()):
        df = pd.DataFrame(X, columns=['feature_1', 'feature_2'])
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(df)
        
        # Subplot 1: Datos originales
        plt.subplot(3, 4, i*4 + 1)
        plt.scatter(df['feature_1'], df['feature_2'], c=y_true, cmap='viridis', alpha=0.7)
        plt.xlabel('Feature 1')
        plt.ylabel('Feature 2')
        plt.title(f'{dataset_name} - Original')
        
        # Subplot 2-4: Resultados de cada algoritmo
        for j, (nombre, resultado) in enumerate(resultados_completos[dataset_name].items()):
            plt.subplot(3, 4, i*4 + j + 2)
            clusters = resultado['clusters']
            
            if nombre == 'DBSCAN':
                unique_labels = set(clusters)
                colors = plt.cm.Spectral(np.linspace(0, 1, len(unique_labels)))
                
                for k, col in zip(unique_labels, colors):
                    if k == -1:
                        col = 'black'
                        marker = 'x'
                    else:
                        marker = 'o'
                    
                    class_member_mask = (clusters == k)
                    xy = X_scaled[class_member_mask]
                    plt.scatter(xy[:, 0], xy[:, 1], c=[col], marker=marker, alpha=0.7)
            else:
                plt.scatter(X_scaled[:, 0], X_scaled[:, 1], c=clusters, cmap='viridis', alpha=0.7)
            
            plt.xlabel('Feature 1 (escalado)')
            plt.ylabel('Feature 2 (escalado)')
            plt.title(f'{nombre}\nSilhouette: {resultado["silhouette"]:.3f}')
    
    plt.tight_layout()
    plt.show()
    
    # Resumen de resultados
    print(f"\n{'='*60}")
    print("RESUMEN DE RESULTADOS")
    print(f"{'='*60}")
    
    for dataset_name in datasets.keys():
        print(f"\n{dataset_name}:")
        for nombre, resultado in resultados_completos[dataset_name].items():
            print(f"  {nombre}: Silhouette={resultado['silhouette']:.3f}, ARI={resultado['ari']:.3f}")
    
    return resultados_completos

# Ejecutar
resultados_completos = clustering_avanzado()
```

### Preguntas de Reflexión
- ¿Qué algoritmo funciona mejor para cada tipo de dataset?
- ¿Cómo interpretas las diferentes métricas de evaluación?
- ¿Qué factores consideras al elegir un algoritmo de clustering?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 6: Algoritmos de Clustering**. 

### 📋 Resumen de lo Aprendido:
- ✅ **K-Means clustering** y selección del número óptimo de clusters
- ✅ **Clustering jerárquico** y interpretación de dendrogramas
- ✅ **DBSCAN** para clusters de forma irregular y detección de outliers
- ✅ **Comparación de algoritmos** de clustering
- ✅ **Evaluación avanzada** con múltiples métricas
- ✅ **Aplicación en diferentes tipos de datasets**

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

¡Sigue así! Estás construyendo una base sólida en algoritmos de clustering. 🎯
