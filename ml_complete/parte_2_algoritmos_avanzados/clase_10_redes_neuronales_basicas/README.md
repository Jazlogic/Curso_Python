# 🧠 Clase 10: Redes Neuronales Básicas - De Cero a Senior

## 📚 Objetivo del Módulo

Este módulo te llevará desde los conceptos más básicos de Machine Learning hasta técnicas avanzadas de redes neuronales, explicando cada concepto de manera clara y práctica.

---

## 🎯 Nivel 1: Conceptos Básicos de Machine Learning

### ¿Qué es Machine Learning?

**Machine Learning** es una rama de la inteligencia artificial que permite a las computadoras aprender y mejorar automáticamente a partir de la experiencia, sin ser programadas explícitamente.

#### Tipos de Machine Learning:

1. **Supervisado (Supervised Learning)**
   - El modelo aprende de ejemplos etiquetados
   - Ejemplo: Clasificar emails como spam/no spam

2. **No Supervisado (Unsupervised Learning)**
   - El modelo encuentra patrones en datos sin etiquetas
   - Ejemplo: Agrupar clientes por comportamiento

3. **Por Refuerzo (Reinforcement Learning)**
   - El modelo aprende por prueba y error
   - Ejemplo: Juegos como AlphaGo

### Conceptos Fundamentales:

- **Datos de Entrenamiento**: Ejemplos que usa el modelo para aprender
- **Características (Features)**: Propiedades de los datos (edad, altura, peso)
- **Etiquetas (Labels)**: Respuestas correctas que queremos predecir
- **Modelo**: La función matemática que aprende a hacer predicciones
- **Entrenamiento**: El proceso de ajustar el modelo a los datos

---

## 🧮 Nivel 2: Matemáticas Básicas para ML

### Álgebra Lineal (Fundamental)

#### Vectores
```python
# Un vector es una lista de números
vector = [1, 2, 3, 4, 5]
```

#### Matrices
```python
# Una matriz es una tabla de números
matriz = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
]
```

#### Operaciones Básicas
- **Suma de vectores**: `[1,2] + [3,4] = [4,6]`
- **Multiplicación**: `[1,2] * [3,4] = 1*3 + 2*4 = 11`

### Cálculo Diferencial

#### Derivadas
- **¿Qué es?**: La tasa de cambio de una función
- **¿Por qué es importante?**: Nos dice cómo ajustar el modelo para mejorar

#### Ejemplo Simple
```python
# Función: f(x) = x²
# Derivada: f'(x) = 2x
# En x = 3: f'(3) = 6
```

---

## 🧠 Nivel 3: Introducción a Redes Neuronales

### ¿Qué es una Neurona?

Una **neurona artificial** es la unidad básica de una red neuronal, inspirada en las neuronas biológicas del cerebro.

#### Componentes de una Neurona:

```
Entradas → [Pesos] → [Suma + Bias] → [Función de Activación] → Salida
```

#### Ejemplo Visual:
```
x₁=2  →  [w₁=0.5]  →  [2×0.5 + 1×0.3 + 0.2]  →  [ReLU]  →  y=1.3
x₂=1  →  [w₂=0.3]  →  [1.0 + 0.3 + 0.2 = 1.5]  →  [max(0,1.5)]  →  y=1.5
x₃=1  →  [w₃=0.2]  →  [Bias = 0.2]
```

### Funciones de Activación

#### 1. Función Lineal
```python
f(x) = x
# No cambia la entrada
```

#### 2. Función Sigmoid
```python
f(x) = 1 / (1 + e^(-x))
# Convierte cualquier número a un valor entre 0 y 1
# Útil para clasificación binaria
```

#### 3. Función ReLU (Rectified Linear Unit)
```python
f(x) = max(0, x)
# Si x > 0: devuelve x
# Si x ≤ 0: devuelve 0
# Muy popular en redes neuronales modernas
```

#### 4. Función Tanh (Tangente Hiperbólica)
```python
f(x) = (e^x - e^(-x)) / (e^x + e^(-x))
# Convierte cualquier número a un valor entre -1 y 1
```

---

## 🏗️ Nivel 4: Arquitectura de Redes Neuronales

### Capas de una Red Neuronal

#### 1. Capa de Entrada (Input Layer)
- Recibe los datos originales
- No tiene parámetros para aprender
- Ejemplo: Si tienes 3 características, tendrás 3 neuronas de entrada

#### 2. Capas Ocultas (Hidden Layers)
- Procesan la información
- Tienen pesos y bias que se aprenden
- Pueden tener cualquier número de neuronas

#### 3. Capa de Salida (Output Layer)
- Produce la predicción final
- El número de neuronas depende del problema:
  - **Clasificación binaria**: 1 neurona
  - **Clasificación multiclase**: N neuronas (una por clase)
  - **Regresión**: 1 neurona

### Ejemplo de Arquitectura

```
Entrada: [Edad, Ingreso, Historial_Crédito]
    ↓
Capa Oculta 1: [10 neuronas] → ReLU
    ↓
Capa Oculta 2: [5 neuronas] → ReLU
    ↓
Salida: [1 neurona] → Sigmoid → Probabilidad de aprobar crédito
```

---

## 🎓 Nivel 5: Entrenamiento de Redes Neuronales

### ¿Cómo Aprende una Red Neuronal?

#### 1. Forward Propagation (Propagación hacia Adelante)
```python
# Ejemplo simplificado
def forward_propagation(entradas, pesos, bias):
    # Calcula la salida de cada capa
    capa_oculta = activacion(entradas * pesos + bias)
    salida = activacion(capa_oculta * pesos_salida + bias_salida)
    return salida
```

#### 2. Función de Costo (Loss Function)
- **¿Qué es?**: Mide qué tan mal está funcionando el modelo
- **Ejemplos**:
  - **MSE (Mean Squared Error)**: Para regresión
  - **Cross-Entropy**: Para clasificación

#### 3. Backpropagation (Propagación hacia Atrás)
- **¿Qué es?**: Calcula cómo cambiar los pesos para mejorar
- **Proceso**:
  1. Calcula el error en la salida
  2. Propaga el error hacia atrás
  3. Ajusta los pesos usando derivadas

### Algoritmo de Descenso de Gradiente

#### Concepto Básico
```python
# Pseudocódigo simplificado
for epoca in range(epocas):
    # Forward pass
    prediccion = modelo(entradas)
    
    # Calcula el error
    error = funcion_costo(prediccion, valor_real)
    
    # Calcula gradientes (derivadas)
    gradientes = calcular_gradientes(error)
    
    # Actualiza pesos
    pesos = pesos - learning_rate * gradientes
```

#### Learning Rate (Tasa de Aprendizaje)
- **¿Qué es?**: Qué tan grandes son los pasos que da el algoritmo
- **Demasiado alto**: Puede "saltar" sobre la solución óptima
- **Demasiado bajo**: Puede tardar mucho en converger

---

## 🔧 Nivel 6: Técnicas Avanzadas

### Regularización

#### ¿Por qué es necesaria?
- **Overfitting**: El modelo memoriza los datos de entrenamiento
- **Underfitting**: El modelo es demasiado simple

#### Tipos de Regularización:

1. **L1 Regularization (Lasso)**
   - Añade penalización: `λ * |pesos|`
   - Hace algunos pesos exactamente cero
   - Útil para selección de características

2. **L2 Regularization (Ridge)**
   - Añade penalización: `λ * pesos²`
   - Reduce el tamaño de los pesos
   - Más suave que L1

3. **Dropout**
   - Durante el entrenamiento, "apaga" aleatoriamente algunas neuronas
   - Previene que las neuronas dependan demasiado entre sí
   - Como tener múltiples modelos en uno

### Early Stopping

#### ¿Qué es?
- Detiene el entrenamiento cuando el modelo deja de mejorar
- Previene overfitting
- Guarda el mejor modelo encontrado

#### Implementación:
```python
mejor_costo = float('inf')
epocas_sin_mejora = 0
paciencia = 10

for epoca in range(epocas_maximas):
    costo = entrenar_epoca()
    
    if costo < mejor_costo:
        mejor_costo = costo
        guardar_mejor_modelo()
        epocas_sin_mejora = 0
    else:
        epocas_sin_mejora += 1
        
    if epocas_sin_mejora >= paciencia:
        print("Early stopping!")
        break
```

---

## 🚀 Nivel 7: Optimización de Hiperparámetros

### ¿Qué son los Hiperparámetros?

Son configuraciones que se establecen ANTES del entrenamiento:
- Número de capas
- Número de neuronas por capa
- Learning rate
- Batch size
- Funciones de activación

### Técnicas de Optimización:

#### 1. Búsqueda en Cuadrícula (Grid Search)
```python
# Prueba todas las combinaciones
learning_rates = [0.001, 0.01, 0.1]
epocas = [100, 500, 1000]
arquitecturas = [[10], [20], [10, 5]]

for lr in learning_rates:
    for epoca in epocas:
        for arquitectura in arquitecturas:
            entrenar_modelo(lr, epoca, arquitectura)
```

#### 2. Búsqueda Aleatoria (Random Search)
```python
# Más eficiente que grid search
for _ in range(100):
    lr = random.uniform(0.001, 0.1)
    epocas = random.randint(100, 1000)
    entrenar_modelo(lr, epocas)
```

#### 3. Optimización Bayesiana
- Usa información de experimentos anteriores
- Más inteligente que búsqueda aleatoria
- Requiere librerías especializadas

---

## 📊 Nivel 8: Evaluación de Modelos

### Métricas de Clasificación

#### 1. Accuracy (Precisión)
```python
accuracy = (predicciones_correctas) / (total_predicciones)
# Ejemplo: 85 de 100 correctas = 85% accuracy
```

#### 2. Precision (Precisión)
```python
precision = (verdaderos_positivos) / (verdaderos_positivos + falsos_positivos)
# De las que predije como positivas, ¿cuántas eran realmente positivas?
```

#### 3. Recall (Sensibilidad)
```python
recall = (verdaderos_positivos) / (verdaderos_positivos + falsos_negativos)
# De las que eran realmente positivas, ¿cuántas predije correctamente?
```

#### 4. F1-Score
```python
f1 = 2 * (precision * recall) / (precision + recall)
# Media armónica entre precision y recall
```

### Métricas de Regresión

#### 1. MSE (Mean Squared Error)
```python
mse = sum((prediccion - valor_real)²) / n
# Penaliza más los errores grandes
```

#### 2. MAE (Mean Absolute Error)
```python
mae = sum(|prediccion - valor_real|) / n
# Penaliza todos los errores por igual
```

#### 3. R² (Coeficiente de Determinación)
```python
# Mide qué tan bien el modelo explica la varianza
# R² = 1: Perfecto
# R² = 0: No mejor que predecir la media
```

---

## 🎯 Nivel 9: Casos de Uso Prácticos

### 1. Clasificación de Texto (Sentiment Analysis)

#### Problema:
- Clasificar comentarios como positivos o negativos
- Entrada: Texto
- Salida: Probabilidad de ser positivo

#### Implementación:
```python
# 1. Preprocesamiento
texto = "Me encantó esta película"
palabras = texto.lower().split()  # ['me', 'encantó', 'esta', 'película']

# 2. Vectorización
vocabulario = {'me': 0, 'encantó': 1, 'esta': 2, 'película': 3}
vector = [1, 1, 1, 1]  # One-hot encoding

# 3. Red neuronal
entrada = vector
capa_oculta = activacion(entrada * pesos_oculta + bias_oculta)
salida = sigmoid(capa_oculta * pesos_salida + bias_salida)
# salida = 0.85 (85% probabilidad de ser positivo)
```

### 2. Predicción de Series Temporales

#### Problema:
- Predecir el precio de una acción mañana
- Entrada: Precios de los últimos N días
- Salida: Precio predicho

#### Implementación:
```python
# 1. Preparar datos
ventana_tiempo = 10
precios_pasados = [100, 101, 99, 102, 98, 103, 97, 104, 96, 105]
entrada = precios_pasados[-ventana_tiempo:]  # [96, 97, 98, 99, 100, 101, 102, 103, 104, 105]

# 2. Normalizar
entrada_normalizada = normalizar(entrada)

# 3. Predicción
precio_predicho = modelo(entrada_normalizada)
```

### 3. Reconocimiento de Imágenes

#### Problema:
- Clasificar imágenes en categorías
- Entrada: Píxeles de la imagen
- Salida: Probabilidad de cada clase

#### Implementación:
```python
# 1. Preprocesamiento
imagen = cargar_imagen("gato.jpg")
imagen_redimensionada = redimensionar(imagen, (64, 64))
pixeles = imagen_a_vector(imagen_redimensionada)

# 2. Normalización
pixeles_normalizados = pixeles / 255.0  # Valores entre 0 y 1

# 3. Predicción
probabilidades = modelo(pixeles_normalizados)
# [0.1, 0.8, 0.1] → 80% probabilidad de ser un gato
```

---

## 🔬 Nivel 10: Investigación y Avances

### Tendencias Actuales

#### 1. Transformers
- Arquitectura que revolucionó el procesamiento de lenguaje
- Usa "attention" en lugar de recurrencia
- Base de modelos como GPT y BERT

#### 2. AutoML
- Automatización del diseño de redes neuronales
- Neural Architecture Search (NAS)
- Optimización automática de hiperparámetros

#### 3. Few-Shot Learning
- Aprender con muy pocos ejemplos
- Meta-learning
- Transfer learning avanzado

### Áreas de Investigación

#### 1. Interpretabilidad
- ¿Por qué el modelo toma ciertas decisiones?
- SHAP, LIME, Grad-CAM
- Modelos explicables

#### 2. Robustez
- ¿Cómo hacer modelos más resistentes a ataques?
- Adversarial training
- Data augmentation

#### 3. Eficiencia
- Modelos más pequeños y rápidos
- Knowledge distillation
- Pruning y cuantización

---

## 📚 Recursos Adicionales

### Libros Recomendados:
1. **"Hands-On Machine Learning"** - Aurélien Géron
2. **"Deep Learning"** - Ian Goodfellow
3. **"Pattern Recognition and Machine Learning"** - Christopher Bishop

### Cursos Online:
1. **Coursera**: Machine Learning por Andrew Ng
2. **Fast.ai**: Practical Deep Learning
3. **MIT OpenCourseWare**: Introduction to Machine Learning

### Herramientas Prácticas:
1. **Python**: NumPy, Pandas, Scikit-learn
2. **Deep Learning**: TensorFlow, PyTorch
3. **Visualización**: Matplotlib, Seaborn, Plotly

---

## 🎉 Conclusión

Has completado un viaje completo desde los conceptos más básicos de Machine Learning hasta técnicas avanzadas de redes neuronales. Recuerda:

- **La práctica es fundamental**: Implementa cada concepto
- **La teoría es importante**: Entiende por qué funcionan las cosas
- **La experimentación es clave**: Prueba diferentes enfoques
- **La comunidad es valiosa**: Comparte y aprende de otros

### Próximos Pasos:
1. Implementa los ejemplos de código
2. Experimenta con diferentes arquitecturas
3. Participa en competencias (Kaggle)
4. Contribuye a proyectos open source
5. Mantente actualizado con la investigación

---

## 🤝 Contribuciones

¿Encontraste un error o tienes una sugerencia? ¡Contribuye al proyecto!

1. Haz fork del repositorio
2. Crea una rama para tu cambio
3. Haz commit de tus cambios
4. Abre un Pull Request

---

**¡Feliz aprendizaje de Machine Learning! 🚀**

*"El aprendizaje automático es como enseñar a una computadora a pensar por sí misma, un paso a la vez."*
