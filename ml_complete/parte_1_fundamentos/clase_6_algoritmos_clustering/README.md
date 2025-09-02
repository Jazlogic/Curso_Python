# Clase 6: Algoritmos de Clustering
## Parte 1: Fundamentos del Machine Learning

### 📚 Objetivos de la Clase

Esta clase se enfoca en los algoritmos de clustering (agrupamiento), que son fundamentales para el aprendizaje no supervisado. Los estudiantes aprenderán:

- **Conceptos fundamentales** del clustering y agrupamiento de datos
- **Algoritmos principales**: K-Means, DBSCAN, Hierarchical Clustering
- **Métricas de evaluación** para clustering (Silhouette, Davies-Bouldin, Calinski-Harabasz)
- **Selección del número óptimo de clusters** (Elbow Method, Gap Statistic)
- **Aplicaciones prácticas** en segmentación de clientes, análisis de imágenes, etc.

### 🎯 Contenido Detallado

#### **Fundamentos del Clustering**
- Definición y tipos de clustering
- Diferencias entre clustering y clasificación
- Aplicaciones en el mundo real
- Desafíos del clustering no supervisado

#### **Algoritmos de Clustering**
1. **K-Means Clustering**
   - Algoritmo iterativo de asignación y actualización
   - Inicialización de centroides (K-Means++, Random)
   - Convergencia y criterios de parada
   - Ventajas y limitaciones

2. **DBSCAN (Density-Based Spatial Clustering)**
   - Clustering basado en densidad
   - Conceptos de puntos core, border y noise
   - Parámetros eps y minPts
   - Manejo de clusters de forma irregular

3. **Clustering Jerárquico**
   - Aglomerativo vs Divisivo
   - Enlaces: Single, Complete, Average, Ward
   - Dendrogramas y interpretación
   - Criterios de corte

#### **Evaluación y Selección de Modelos**
- Métricas internas vs externas
- Silhouette Score
- Davies-Bouldin Index
- Calinski-Harabasz Index
- Métodos para seleccionar K óptimo

#### **Preprocesamiento para Clustering**
- Normalización y estandarización
- Manejo de features categóricas
- Reducción de dimensionalidad
- Detección de outliers

### 📁 Estructura de Archivos

```
clase_6_algoritmos_clustering/
├── README.md                           # Este archivo
├── fundamentos_clustering.py           # Conceptos básicos y tipos
├── kmeans_clustering.py               # Implementación de K-Means
├── dbscan_clustering.py               # Implementación de DBSCAN
├── clustering_jerarquico.py           # Clustering jerárquico
├── evaluacion_clustering.py           # Métricas y evaluación
├── seleccion_k_optimo.py              # Métodos para seleccionar K
├── preprocesamiento_clustering.py     # Preparación de datos
├── datasets/                          # Datasets de ejemplo
│   ├── datos_clustering.csv          # Dataset sintético para clustering
│   ├── datos_iris_clustering.csv     # Iris dataset para clustering
│   └── datos_circulos.csv            # Dataset con clusters no esféricos
└── ejercicios_practicos.py            # 15+ ejercicios prácticos
```

### 🧪 Ejercicios Prácticos (15+)

#### **Ejercicios Básicos (1-5)**
1. **Implementación de K-Means desde cero**
   - Crear algoritmo K-Means básico
   - Visualizar convergencia
   - Comparar con implementación de sklearn

2. **Análisis de diferentes inicializaciones**
   - Comparar K-Means++ vs Random
   - Analizar estabilidad de resultados
   - Medir tiempo de convergencia

3. **Clustering de datos sintéticos**
   - Generar datasets con diferentes formas
   - Aplicar K-Means y analizar resultados
   - Identificar limitaciones del algoritmo

#### **Ejercicios Intermedios (6-10)**
4. **DBSCAN para clusters de forma irregular**
   - Implementar DBSCAN desde cero
   - Comparar con K-Means en datos no esféricos
   - Ajustar parámetros eps y minPts

5. **Clustering jerárquico aglomerativo**
   - Implementar algoritmo jerárquico
   - Crear y analizar dendrogramas
   - Comparar diferentes tipos de enlace

6. **Evaluación de calidad de clustering**
   - Calcular métricas internas
   - Comparar diferentes algoritmos
   - Interpretar resultados

#### **Ejercicios Avanzados (11-15)**
7. **Selección automática del número de clusters**
   - Implementar Elbow Method
   - Implementar Gap Statistic
   - Comparar métodos de selección

8. **Clustering en datos de alta dimensionalidad**
   - Aplicar PCA antes del clustering
   - Analizar impacto de la reducción
   - Comparar resultados

9. **Clustering de segmentación de clientes**
   - Dataset real de comportamiento de clientes
   - Aplicar múltiples algoritmos
   - Interpretar resultados de negocio

10. **Clustering de imágenes**
    - Extraer features de imágenes
    - Aplicar clustering en espacio de features
    - Visualizar grupos de imágenes similares

### 🌍 Casos de Uso del Mundo Real

#### **E-commerce y Marketing**
- Segmentación de clientes por comportamiento
- Agrupamiento de productos similares
- Análisis de patrones de compra

#### **Análisis de Imágenes**
- Agrupamiento de imágenes por contenido
- Detección de objetos similares
- Compresión de imágenes

#### **Bioinformática**
- Agrupamiento de genes por expresión
- Clasificación de proteínas
- Análisis de secuencias

#### **Finanzas**
- Detección de fraude
- Segmentación de portafolios
- Análisis de riesgo

### 📊 Datasets Incluidos

#### **`datos_clustering.csv`**
- 300 muestras con 2 features
- 3 clusters bien definidos
- Ideal para algoritmos básicos

#### **`datos_iris_clustering.csv`**
- Dataset clásico de Iris
- 150 muestras, 4 features
- 3 especies de flores

#### **`datos_circulos.csv`**
- 200 muestras con clusters no esféricos
- Desafía algoritmos como K-Means
- Ideal para DBSCAN

### 🎓 Resultados Esperados

Al finalizar esta clase, los estudiantes serán capaces de:

- **Implementar desde cero** los algoritmos de clustering principales
- **Seleccionar el algoritmo apropiado** según la naturaleza de los datos
- **Evaluar la calidad** del clustering usando métricas apropiadas
- **Interpretar resultados** y extraer insights útiles
- **Aplicar clustering** en problemas reales de diferentes dominios

### 🔗 Navegación

- **← Anterior**: [Clase 5: Algoritmos de Clasificación](../clase_5_algoritmos_clasificacion/README.md)
- **↑ Parte 1**: [Fundamentos del Machine Learning](../README.md)
- **→ Siguiente**: [Clase 7: Reducción de Dimensionalidad](../clase_7_reduccion_dimensionalidad/README.md)

### 📚 Recursos Adicionales

- **Papers fundamentales**: "Some methods for classification and analysis of multivariate observations" (MacQueen, 1967)
- **Implementaciones de referencia**: scikit-learn, R cluster package
- **Visualizaciones interactivas**: Plotly, Bokeh para dendrogramas
- **Casos de estudio**: Segmentación de clientes de Amazon, clustering de genes en biología

---

*Esta clase proporciona una base sólida en algoritmos de clustering, esencial para el análisis exploratorio de datos y el descubrimiento de patrones ocultos en datasets no etiquetados.*

