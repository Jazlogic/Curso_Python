# Clase 5: Algoritmos de Clasificación
## Parte 1: Fundamentos del Machine Learning

### 🎯 **Objetivos de la Clase**

Esta clase te introducirá a los algoritmos fundamentales de clasificación en Machine Learning, implementando cada uno desde cero para comprender su funcionamiento interno. Aprenderás:

- **K-Nearest Neighbors (KNN)**: Clasificación basada en similitud
- **Support Vector Machines (SVM)**: Clasificación con márgenes óptimos
- **Árboles de Decisión**: Clasificación mediante reglas jerárquicas
- **Random Forest**: Ensemble de árboles para mayor robustez
- **Naive Bayes**: Clasificación probabilística bayesiana
- **Evaluación de clasificadores**: Métricas y técnicas de validación

### 📚 **Contenido Detallado**

#### **5.1 Fundamentos de Clasificación**
- Tipos de problemas de clasificación (binaria, multiclase)
- Conceptos de overfitting y underfitting en clasificación
- Preparación de datos para clasificación
- Balanceo de clases y técnicas de muestreo

#### **5.2 K-Nearest Neighbors (KNN)**
- Algoritmo de vecinos más cercanos
- Cálculo de distancias (Euclidiana, Manhattan, Minkowski)
- Selección del parámetro K óptimo
- Ventajas y desventajas del método

#### **5.3 Support Vector Machines (SVM)**
- Concepto de margen máximo
- Clasificación lineal y no lineal
- Kernel trick (RBF, Polinomial, Sigmoid)
- Optimización de hiperparámetros

#### **5.4 Árboles de Decisión**
- Construcción de árboles de decisión
- Criterios de división (Gini, Entropía, Error)
- Poda de árboles para evitar overfitting
- Visualización e interpretación

#### **5.5 Random Forest**
- Concepto de ensemble learning
- Bootstrap sampling y feature bagging
- Agregación de predicciones
- Estimación de importancia de features

#### **5.6 Naive Bayes**
- Teorema de Bayes aplicado a clasificación
- Independencia condicional de features
- Variantes: Gaussian, Multinomial, Bernoulli
- Aplicaciones en procesamiento de texto

#### **5.7 Evaluación de Clasificadores**
- Matriz de confusión y métricas derivadas
- Curvas ROC y AUC
- Validación cruzada para clasificación
- Comparación de algoritmos

### 📁 **Estructura de Archivos**

```
clase_5_algoritmos_clasificacion/
├── README.md                           # Este archivo
├── fundamentos_clasificacion.py        # Conceptos básicos y preparación
├── knn_clasificador.py                 # Implementación de KNN
├── svm_clasificador.py                 # Implementación de SVM
├── arbol_decision.py                   # Implementación de árboles
├── random_forest.py                    # Implementación de Random Forest
├── naive_bayes.py                      # Implementación de Naive Bayes
├── evaluacion_clasificacion.py         # Métricas y validación
├── ejercicios_practicos.py             # 15+ ejercicios prácticos
└── datasets/                           # Datasets de ejemplo
    ├── datos_iris.csv                  # Dataset clásico de clasificación
    ├── datos_cancer.csv                # Dataset médico binario
    └── datos_digitos.csv               # Dataset de reconocimiento
```

### 🧪 **Ejercicios Prácticos (15+)**

#### **Ejercicios Básicos (1-5)**
1. **Clasificación con KNN**: Predicción de especies de flores
2. **SVM Lineal**: Separación de clases en 2D
3. **Árbol de Decisión**: Clasificación de préstamos bancarios
4. **Random Forest**: Predicción de calidad de vino
5. **Naive Bayes**: Clasificación de spam vs. no spam

#### **Ejercicios Intermedios (6-10)**
6. **Comparación de Algoritmos**: Benchmark en dataset real
7. **Optimización de Hiperparámetros**: Grid search y validación cruzada
8. **Feature Engineering**: Creación de features para clasificación
9. **Ensemble Methods**: Combinación de múltiples clasificadores
10. **Análisis de Errores**: Interpretación de predicciones incorrectas

#### **Ejercicios Avanzados (11-15)**
11. **Clasificación Multiclase**: Extensión de algoritmos binarios
12. **Clasificación Desbalanceada**: Técnicas de muestreo
13. **Selección de Features**: Métodos específicos para clasificación
14. **Interpretabilidad**: Explicación de decisiones del modelo
15. **Proyecto Completo**: Sistema de clasificación end-to-end

### 🌍 **Casos de Uso Reales**

#### **Medicina y Salud**
- Diagnóstico de enfermedades basado en síntomas
- Clasificación de imágenes médicas
- Predicción de riesgo cardiovascular

#### **Finanzas y Banca**
- Evaluación de riesgo crediticio
- Detección de fraude en transacciones
- Clasificación de clientes por segmento

#### **Marketing y E-commerce**
- Clasificación de clientes por comportamiento
- Predicción de abandono de carrito
- Segmentación de audiencias

#### **Procesamiento de Texto**
- Clasificación de sentimientos
- Detección de spam
- Categorización de documentos

### 📊 **Datasets Incluidos**

#### **Datos de Iris (datos_iris.csv)**
- 150 muestras de 3 especies de iris
- 4 features: longitud y ancho de sépalos y pétalos
- Clasificación multiclase clásica

#### **Datos de Cáncer (datos_cancer.csv)**
- 569 muestras de tumores benignos y malignos
- 30 features numéricas
- Clasificación binaria médica

#### **Datos de Dígitos (datos_digitos.csv)**
- 1797 muestras de dígitos escritos a mano
- 64 features (8x8 píxeles)
- Clasificación multiclase de reconocimiento

### 🎓 **Resultados Esperados**

Al finalizar esta clase serás capaz de:

✅ **Implementar desde cero** todos los algoritmos de clasificación fundamentales
✅ **Comprender las matemáticas** detrás de cada algoritmo
✅ **Seleccionar el algoritmo apropiado** para diferentes tipos de problemas
✅ **Evaluar y comparar** el rendimiento de clasificadores
✅ **Aplicar técnicas de optimización** y validación cruzada
✅ **Resolver problemas reales** de clasificación en diversos dominios

### 🔗 **Navegación**

- **← Anterior**: [Clase 4: Algoritmos de Regresión](../clase_4_algoritmos_regresion/README.md)
- **↑ Parte**: [Parte 1: Fundamentos del Machine Learning](../README.md)
- **↓ Siguiente**: [Clase 6: Algoritmos de Clustering](../clase_6_algoritmos_clustering/README.md)

### 🚀 **Próximos Pasos**

Después de completar esta clase, continuarás con:
- **Clase 6**: Algoritmos de Clustering (K-Means, DBSCAN, Hierarchical)
- **Clase 7**: Reducción de Dimensionalidad (PCA, t-SNE, UMAP)
- **Parte 2**: Algoritmos Avanzados de Machine Learning

---

**¡Comienza tu viaje en el mundo de la clasificación supervisada!** 🎯

