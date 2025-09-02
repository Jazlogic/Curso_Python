# Clase 7: Reducción de Dimensionalidad
## Parte 1: Fundamentos del Machine Learning

### 📋 **Descripción de la Clase**

Esta clase aborda las técnicas fundamentales de reducción de dimensionalidad, esenciales para manejar datos de alta dimensionalidad y mejorar el rendimiento de los algoritmos de Machine Learning.

### 🎯 **Objetivos de Aprendizaje**

Al finalizar esta clase, serás capaz de:

1. **Entender la Maldición de la Dimensionalidad** y sus implicaciones
2. **Implementar PCA (Principal Component Analysis)** desde cero
3. **Aplicar técnicas de selección de features** (Filter, Wrapper, Embedded)
4. **Utilizar t-SNE y UMAP** para visualización de datos
5. **Evaluar la calidad** de la reducción de dimensionalidad
6. **Aplicar técnicas avanzadas** como Factor Analysis y ICA
7. **Integrar reducción de dimensionalidad** en pipelines de ML

### 📚 **Contenido Detallado**

#### **7.1 Fundamentos de Reducción de Dimensionalidad**
- La Maldición de la Dimensionalidad
- Tipos de reducción: Feature Selection vs Feature Extraction
- Métricas de evaluación de calidad
- Aplicaciones prácticas

#### **7.2 Análisis de Componentes Principales (PCA)**
- Fundamentos matemáticos del PCA
- Implementación desde cero
- Selección del número de componentes
- Interpretación de componentes principales
- PCA incremental y kernel PCA

#### **7.3 Selección de Features**
- Métodos Filter (correlación, chi-cuadrado, información mutua)
- Métodos Wrapper (forward/backward selection)
- Métodos Embedded (Lasso, Ridge, Elastic Net)
- Evaluación de métodos de selección

#### **7.4 Técnicas de Visualización**
- t-SNE (t-Distributed Stochastic Neighbor Embedding)
- UMAP (Uniform Manifold Approximation and Projection)
- MDS (Multidimensional Scaling)
- Comparación de técnicas de visualización

#### **7.5 Técnicas Avanzadas**
- Factor Analysis
- Independent Component Analysis (ICA)
- Non-negative Matrix Factorization (NMF)
- Autoencoders básicos

#### **7.6 Evaluación y Validación**
- Métricas de preservación de estructura
- Validación cruzada para reducción de dimensionalidad
- Comparación de técnicas
- Casos de uso reales

### 📁 **Estructura de Archivos**

```
clase_7_reduccion_dimensionalidad/
├── README.md                           # Este archivo
├── fundamentos_reduccion.py            # Conceptos básicos y maldición de dimensionalidad
├── pca_implementacion.py               # Implementación completa de PCA
├── seleccion_features.py               # Métodos de selección de features
├── tecnicas_visualizacion.py           # t-SNE, UMAP, MDS
├── tecnicas_avanzadas.py               # Factor Analysis, ICA, NMF
├── evaluacion_validacion.py            # Métricas y validación
├── ejercicios_practicos.py             # 15+ ejercicios prácticos
└── datasets/
    ├── datos_alta_dimensionalidad.csv  # Dataset sintético de alta dimensionalidad
    ├── datos_imagenes.csv              # Datos simulados de imágenes
    └── datos_texto.csv                 # Datos simulados de texto
```

### 🛠️ **Ejercicios Prácticos (15+)**

#### **Ejercicios Básicos (1-5)**
1. **Análisis de la Maldición de la Dimensionalidad**
   - Generar datos de diferentes dimensionalidades
   - Medir el impacto en distancias y rendimiento
   - Visualizar el efecto de la dimensionalidad

2. **Implementación de PCA desde Cero**
   - Calcular matriz de covarianza
   - Encontrar eigenvalores y eigenvectores
   - Proyectar datos a componentes principales
   - Reconstruir datos originales

3. **Selección de Features con Métodos Filter**
   - Correlación de Pearson
   - Chi-cuadrado para variables categóricas
   - Información mutua
   - Comparar resultados de diferentes métodos

4. **Visualización con t-SNE**
   - Aplicar t-SNE a datos de alta dimensionalidad
   - Comparar con PCA
   - Ajustar parámetros (perplexity, learning rate)
   - Interpretar resultados

5. **Evaluación de Calidad de Reducción**
   - Calcular métricas de preservación de estructura
   - Comparar diferentes técnicas
   - Validar con datos sintéticos

#### **Ejercicios Intermedios (6-10)**
6. **PCA Incremental para Datos Grandes**
   - Implementar PCA incremental
   - Comparar con PCA estándar
   - Aplicar a datasets grandes

7. **Selección de Features con Métodos Wrapper**
   - Forward Selection
   - Backward Elimination
   - Recursive Feature Elimination (RFE)
   - Comparar rendimiento y tiempo

8. **Kernel PCA**
   - Implementar Kernel PCA
   - Probar diferentes kernels (RBF, Polynomial)
   - Comparar con PCA lineal

9. **Factor Analysis**
   - Implementar Factor Analysis
   - Interpretar factores latentes
   - Comparar con PCA

10. **Independent Component Analysis (ICA)**
    - Implementar ICA básico
    - Aplicar a separación de señales
    - Comparar con PCA

#### **Ejercicios Avanzados (11-15)**
11. **Pipeline Completo de Reducción**
    - Combinar selección de features + PCA
    - Optimizar hiperparámetros
    - Evaluar impacto en clasificación

12. **Reducción para Datos de Imágenes**
    - Simular datos de imágenes
    - Aplicar PCA y t-SNE
    - Reconstruir imágenes

13. **Reducción para Datos de Texto**
    - Simular datos de texto (TF-IDF)
    - Aplicar NMF
    - Interpretar tópicos

14. **Comparación Completa de Técnicas**
    - PCA, t-SNE, UMAP, MDS
    - Evaluar preservación de estructura
    - Comparar tiempos de ejecución
    - Recomendaciones de uso

15. **Caso de Uso Real: Análisis de Datos Genómicos**
    - Simular datos genómicos
    - Aplicar múltiples técnicas de reducción
    - Interpretar resultados biológicamente
    - Generar reporte completo

### 🌍 **Casos de Uso del Mundo Real**

1. **Análisis de Imágenes Médicas**
   - Reducción de características de imágenes
   - Detección de patrones anómalos
   - Visualización de resultados

2. **Procesamiento de Texto**
   - Reducción de dimensionalidad en TF-IDF
   - Análisis de tópicos
   - Clasificación de documentos

3. **Análisis Genómico**
   - Reducción de datos de expresión génica
   - Identificación de patrones biológicos
   - Clasificación de muestras

4. **Análisis Financiero**
   - Reducción de indicadores financieros
   - Detección de anomalías
   - Optimización de portafolios

5. **Análisis de Sensores**
   - Reducción de datos de IoT
   - Detección de fallos
   - Mantenimiento predictivo

### 📊 **Datasets Incluidos**

1. **`datos_alta_dimensionalidad.csv`**
   - 1000 muestras, 50 features
   - Patrones ocultos en alta dimensionalidad
   - Ideal para demostrar la maldición de la dimensionalidad

2. **`datos_imagenes.csv`**
   - 500 muestras, 100 features (simulando píxeles)
   - Patrones de imágenes sintéticas
   - Para ejercicios de reconstrucción

3. **`datos_texto.csv`**
   - 300 documentos, 200 features (simulando TF-IDF)
   - Datos de texto sintéticos
   - Para análisis de tópicos

### 🎓 **Resultados Esperados**

Al completar esta clase, tendrás:

- ✅ **Comprensión profunda** de la reducción de dimensionalidad
- ✅ **Implementación práctica** de PCA y técnicas relacionadas
- ✅ **Habilidad para seleccionar** la técnica apropiada para cada problema
- ✅ **Experiencia en evaluación** de calidad de reducción
- ✅ **Conocimiento de aplicaciones** reales en diferentes dominios
- ✅ **Capacidad para integrar** reducción de dimensionalidad en pipelines de ML

### 🔗 **Navegación**

- **← Anterior:** [Clase 6: Algoritmos de Clustering](../clase_6_algoritmos_clustering/README.md)
- **→ Siguiente:** [Parte 2: Algoritmos Avanzados](../../parte_2_algoritmos_avanzados/README.md)
- **↑ Principal:** [Parte 1: Fundamentos del Machine Learning](../README.md)
- **🏠 Inicio:** [Módulo Extra: Machine Learning Completo](../../README.md)

### 📝 **Notas Importantes**

- Todos los algoritmos están implementados **desde cero** para maximizar el aprendizaje
- Los ejercicios están diseñados para ser **progresivos** en complejidad
- Se incluyen **casos de uso reales** para conectar teoría con práctica
- El código está **completamente documentado** con explicaciones paso a paso
- Se proporcionan **métricas de evaluación** para cada técnica implementada

---

**¡Comencemos con la reducción de dimensionalidad!** 🚀

