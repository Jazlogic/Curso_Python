# 🎯 Ejercicios Prácticos - Redes Neuronales Básicas

## 📋 Objetivo
Este archivo contiene ejercicios prácticos para reforzar los conceptos aprendidos en el README principal. Los ejercicios van de básico a avanzado.

---

## 🚀 Ejercicio 1: Tu Primera Neurona (Nivel Básico)

### Objetivo
Entender cómo funciona una neurona artificial paso a paso.

### Problema
Implementa una neurona que calcule: `y = ReLU(w₁x₁ + w₂x₂ + b)`

### Datos de Entrada
```python
# Valores de ejemplo
x1 = 2.0
x2 = 1.5
w1 = 0.5
w2 = 0.3
b = 0.2
```

### Pasos a Seguir
1. Calcula la suma ponderada: `z = w₁x₁ + w₂x₂ + b`
2. Aplica la función ReLU: `y = max(0, z)`
3. Verifica tu resultado

### Solución Esperada
```python
# Tu código aquí
z = w1 * x1 + w2 * x2 + b
y = max(0, z)
print(f"Entrada: x1={x1}, x2={x2}")
print(f"Pesos: w1={w1}, w2={w2}")
print(f"Bias: {b}")
print(f"Suma ponderada: {z}")
print(f"Salida ReLU: {y}")
```

### Resultado Esperado
```
Entrada: x1=2.0, x2=1.5
Pesos: w1=0.5, w2=0.3
Bias: 0.2
Suma ponderada: 1.35
Salida ReLU: 1.35
```

---

## 🔢 Ejercicio 2: Implementa una Capa de Neuronas (Nivel Intermedio)

### Objetivo
Entender cómo funcionan múltiples neuronas en una capa.

### Problema
Crea una capa con 3 neuronas que procese 2 entradas.

### Arquitectura
```
Entradas: [x1, x2]
    ↓
Capa: [Neurona1, Neurona2, Neurona3]
    ↓
Salidas: [y1, y2, y3]
```

### Implementación
```python
import numpy as np

# Datos de entrada
X = np.array([1.0, 2.0])

# Pesos de la capa (3 neuronas, 2 entradas cada una)
W = np.array([
    [0.1, 0.2],  # Pesos de la neurona 1
    [0.3, 0.4],  # Pesos de la neurona 2
    [0.5, 0.6]   # Pesos de la neurona 3
])

# Bias de cada neurona
b = np.array([0.1, 0.2, 0.3])

# Función de activación ReLU
def relu(x):
    return np.maximum(0, x)

# Implementa la capa
def forward_layer(X, W, b):
    # Calcula la suma ponderada
    z = np.dot(W, X) + b
    # Aplica la función de activación
    y = relu(z)
    return y

# Ejecuta
salidas = forward_layer(X, W, b)
print(f"Entradas: {X}")
print(f"Salidas: {salidas}")
```

### Tarea
1. Ejecuta el código
2. Modifica los pesos y bias
3. Observa cómo cambian las salidas
4. ¿Qué pasa si cambias la función de activación?

---

## 🧮 Ejercicio 3: Función de Costo y Gradientes (Nivel Intermedio)

### Objetivo
Entender cómo se calcula el error y cómo se actualizan los pesos.

### Problema
Implementa el cálculo de MSE (Mean Squared Error) y su gradiente.

### Implementación
```python
import numpy as np

# Datos de ejemplo
y_pred = np.array([0.8, 0.6, 0.9])  # Predicciones del modelo
y_true = np.array([1.0, 0.5, 1.0])  # Valores reales

def mse_loss(y_pred, y_true):
    """Calcula el error cuadrático medio"""
    return np.mean((y_pred - y_true) ** 2)

def mse_gradient(y_pred, y_true):
    """Calcula el gradiente de MSE"""
    return 2 * (y_pred - y_true) / len(y_pred)

# Calcula el error
error = mse_loss(y_pred, y_true)
print(f"Error MSE: {error:.4f}")

# Calcula el gradiente
gradiente = mse_gradient(y_pred, y_true)
print(f"Gradiente: {gradiente}")

# Simula una actualización de pesos
learning_rate = 0.1
pesos_actuales = np.array([0.5, 0.3, 0.7])
pesos_nuevos = pesos_actuales - learning_rate * gradiente

print(f"Pesos originales: {pesos_actuales}")
print(f"Pesos actualizados: {pesos_nuevos}")
```

### Tarea
1. Ejecuta el código
2. Cambia el learning rate
3. ¿Qué pasa si el learning rate es muy alto o muy bajo?
4. Implementa otras funciones de costo (MAE, Cross-Entropy)

---

## 🏗️ Ejercicio 4: Red Neuronal Completa (Nivel Avanzado)

### Objetivo
Implementar una red neuronal completa con forward y backward propagation.

### Arquitectura
```
Entrada: [x1, x2]
    ↓
Capa Oculta: [h1, h2] → ReLU
    ↓
Salida: [y] → Sigmoid
```

### Implementación
```python
import numpy as np

class RedNeuronalSimple:
    def __init__(self):
        # Inicializa pesos aleatoriamente
        np.random.seed(42)  # Para reproducibilidad
        
        # Pesos de la capa oculta
        self.W1 = np.random.randn(2, 2) * 0.1
        self.b1 = np.zeros(2)
        
        # Pesos de la capa de salida
        self.W2 = np.random.randn(2, 1) * 0.1
        self.b2 = np.zeros(1)
    
    def sigmoid(self, x):
        """Función de activación sigmoid"""
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def sigmoid_derivative(self, x):
        """Derivada de sigmoid"""
        return x * (1 - x)
    
    def relu(self, x):
        """Función de activación ReLU"""
        return np.maximum(0, x)
    
    def relu_derivative(self, x):
        """Derivada de ReLU"""
        return np.where(x > 0, 1, 0)
    
    def forward(self, X):
        """Forward propagation"""
        # Capa oculta
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = self.relu(self.z1)
        
        # Capa de salida
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = self.sigmoid(self.z2)
        
        return self.a2
    
    def backward(self, X, y, learning_rate=0.1):
        """Backward propagation"""
        m = X.shape[0]
        
        # Gradientes de la capa de salida
        dz2 = self.a2 - y
        dW2 = np.dot(self.a1.T, dz2) / m
        db2 = np.sum(dz2) / m
        
        # Gradientes de la capa oculta
        dz1 = np.dot(dz2, self.W2.T) * self.relu_derivative(self.z1)
        dW1 = np.dot(X.T, dz1) / m
        db1 = np.sum(dz1) / m
        
        # Actualiza pesos
        self.W2 -= learning_rate * dW2
        self.b2 -= learning_rate * db2
        self.W1 -= learning_rate * dW1
        self.b1 -= learning_rate * db1

# Datos de entrenamiento (XOR simplificado)
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([[0], [1], [1], [0]])

# Crea y entrena la red
red = RedNeuronalSimple()

print("=== ENTRENAMIENTO ===")
for epoca in range(1000):
    # Forward pass
    prediccion = red.forward(X)
    
    # Calcula el error
    error = np.mean((prediccion - y) ** 2)
    
    # Backward pass
    red.backward(X, y, learning_rate=0.1)
    
    if epoca % 100 == 0:
        print(f"Época {epoca}: Error = {error:.6f}")

print("\n=== PREDICCIONES ===")
predicciones = red.forward(X)
for i in range(len(X)):
    print(f"Entrada: {X[i]} → Predicción: {predicciones[i][0]:.4f} (Real: {y[i][0]})")
```

### Tarea
1. Ejecuta el código completo
2. Modifica la arquitectura (más capas, más neuronas)
3. Cambia las funciones de activación
4. Experimenta con diferentes learning rates
5. ¿Qué pasa si cambias la inicialización de pesos?

---

## 🔍 Ejercicio 5: Análisis de Overfitting (Nivel Avanzado)

### Objetivo
Entender y prevenir el overfitting usando técnicas de regularización.

### Problema
Crea un modelo que sufra overfitting y luego aplícale regularización.

### Implementación
```python
import numpy as np
import matplotlib.pyplot as plt

# Genera datos sintéticos
np.random.seed(42)
X = np.linspace(0, 10, 100)
y_true = 2 * X + 1 + np.random.normal(0, 0.5, 100)

# Divide en entrenamiento y validación
X_train = X[:70]
y_train = y_true[:70]
X_val = X[70:]
y_val = y_true[70:]

# Modelo complejo (propenso a overfitting)
class ModeloComplejo:
    def __init__(self, grado):
        self.grado = grado
        self.coeficientes = None
    
    def fit(self, X, y):
        # Ajusta un polinomio de grado alto
        self.coeficientes = np.polyfit(X, y, self.grado)
    
    def predict(self, X):
        return np.polyval(self.coeficientes, X)

# Entrena modelos de diferentes complejidades
grados = [1, 3, 10, 20]
errores_train = []
errores_val = []

for grado in grados:
    modelo = ModeloComplejo(grado)
    modelo.fit(X_train, y_train)
    
    # Predicciones
    y_pred_train = modelo.predict(X_train)
    y_pred_val = modelo.predict(X_val)
    
    # Calcula errores
    error_train = np.mean((y_pred_train - y_train) ** 2)
    error_val = np.mean((y_pred_val - y_val) ** 2)
    
    errores_train.append(error_train)
    errores_val.append(error_val)
    
    print(f"Grado {grado}: Train={error_train:.4f}, Val={error_val:.4f}")

# Visualiza
plt.figure(figsize=(12, 4))

plt.subplot(1, 2, 1)
plt.plot(grados, errores_train, 'o-', label='Entrenamiento')
plt.plot(grados, errores_val, 's-', label='Validación')
plt.xlabel('Grado del Polinomio')
plt.ylabel('Error MSE')
plt.title('Curva de Overfitting')
plt.legend()
plt.grid(True)

plt.subplot(1, 2, 2)
# Muestra el modelo más complejo
modelo_complejo = ModeloComplejo(20)
modelo_complejo.fit(X_train, y_train)
y_pred = modelo_complejo.predict(X)

plt.scatter(X_train, y_train, alpha=0.6, label='Entrenamiento')
plt.scatter(X_val, y_val, alpha=0.6, label='Validación')
plt.plot(X, y_pred, 'r-', label='Predicción (Grado 20)')
plt.xlabel('X')
plt.ylabel('Y')
plt.title('Modelo Overfitteado')
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()
```

### Tarea
1. Ejecuta el código y observa las gráficas
2. ¿En qué punto comienza el overfitting?
3. Implementa regularización L2
4. Compara los resultados con y sin regularización

---

## 🎯 Ejercicio 6: Optimización de Hiperparámetros (Nivel Senior)

### Objetivo
Implementar búsqueda en cuadrícula para encontrar los mejores hiperparámetros.

### Problema
Optimiza los hiperparámetros de una red neuronal para clasificación.

### Implementación
```python
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Genera datos de clasificación
X, y = make_classification(n_samples=1000, n_features=20, n_classes=2, random_state=42)

# Divide los datos
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Escala los datos
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

class RedNeuronalClasificacion:
    def __init__(self, n_entradas, n_ocultas, learning_rate=0.01):
        self.n_entradas = n_entradas
        self.n_ocultas = n_ocultas
        self.learning_rate = learning_rate
        
        # Inicializa pesos
        np.random.seed(42)
        self.W1 = np.random.randn(n_entradas, n_ocultas) * 0.1
        self.b1 = np.zeros(n_ocultas)
        self.W2 = np.random.randn(n_ocultas, 1) * 0.1
        self.b2 = np.zeros(1)
    
    def sigmoid(self, x):
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def forward(self, X):
        # Capa oculta
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = np.tanh(self.z1)
        
        # Capa de salida
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = self.sigmoid(self.z2)
        
        return self.a2
    
    def train(self, X, y, epocas=100):
        for epoca in range(epocas):
            # Forward pass
            prediccion = self.forward(X)
            
            # Backward pass (simplificado)
            error = prediccion - y.reshape(-1, 1)
            
            # Gradientes (simplificados)
            dW2 = np.dot(self.a1.T, error)
            db2 = np.sum(error)
            
            # Actualiza pesos
            self.W2 -= self.learning_rate * dW2
            self.b2 -= self.learning_rate * db2
    
    def predict(self, X):
        prediccion = self.forward(X)
        return (prediccion > 0.5).astype(int)
    
    def accuracy(self, X, y):
        predicciones = self.predict(X)
        return np.mean(predicciones.flatten() == y)

# Búsqueda en cuadrícula
learning_rates = [0.001, 0.01, 0.1]
n_ocultas_list = [5, 10, 20]
epocas_list = [50, 100, 200]

mejor_accuracy = 0
mejores_parametros = None
resultados = []

print("=== BÚSQUEDA EN CUADRÍCULA ===")
for lr in learning_rates:
    for n_ocultas in n_ocultas_list:
        for epocas in epocas_list:
            # Crea y entrena el modelo
            modelo = RedNeuronalClasificacion(
                n_entradas=X_train_scaled.shape[1],
                n_ocultas=n_ocultas,
                learning_rate=lr
            )
            
            modelo.train(X_train_scaled, y_train, epocas=epocas)
            
            # Evalúa
            accuracy = modelo.accuracy(X_test_scaled, y_test)
            
            resultado = {
                'lr': lr,
                'n_ocultas': n_ocultas,
                'epocas': epocas,
                'accuracy': accuracy
            }
            resultados.append(resultado)
            
            print(f"LR={lr}, Oculta={n_ocultas}, Épocas={epocas} → Accuracy={accuracy:.4f}")
            
            # Actualiza mejor resultado
            if accuracy > mejor_accuracy:
                mejor_accuracy = accuracy
                mejores_parametros = (lr, n_ocultas, epocas)

print(f"\n=== MEJORES PARÁMETROS ===")
print(f"Learning Rate: {mejores_parametros[0]}")
print(f"Neuronas Ocultas: {mejores_parametros[1]}")
print(f"Épocas: {mejores_parametros[2]}")
print(f"Mejor Accuracy: {mejor_accuracy:.4f}")

# Visualiza resultados
import matplotlib.pyplot as plt

# Agrupa por learning rate
lrs = list(set([r['lr'] for r in resultados]))
accuracies_por_lr = []

for lr in lrs:
    accuracies = [r['accuracy'] for r in resultados if r['lr'] == lr]
    accuracies_por_lr.append(np.mean(accuracies))

plt.figure(figsize=(10, 4))

plt.subplot(1, 2, 1)
plt.bar([str(lr) for lr in lrs], accuracies_por_lr)
plt.xlabel('Learning Rate')
plt.ylabel('Accuracy Promedio')
plt.title('Accuracy por Learning Rate')
plt.grid(True)

plt.subplot(1, 2, 2)
# Mejores 10 combinaciones
resultados_ordenados = sorted(resultados, key=lambda x: x['accuracy'], reverse=True)[:10]
combinaciones = [f"{r['lr']}-{r['n_ocultas']}-{r['epocas']}" for r in resultados_ordenados]
accuracies = [r['accuracy'] for r in resultados_ordenados]

plt.barh(range(len(combinaciones)), accuracies)
plt.yticks(range(len(combinaciones)), combinaciones)
plt.xlabel('Accuracy')
plt.title('Top 10 Combinaciones')
plt.grid(True)

plt.tight_layout()
plt.show()
```

### Tarea
1. Ejecuta la búsqueda en cuadrícula completa
2. Analiza qué parámetros funcionan mejor
3. Implementa búsqueda aleatoria
4. Compara el tiempo de ejecución de ambas estrategias

---

## 🎓 Ejercicios de Reflexión

### Preguntas Conceptuales:

1. **¿Por qué necesitamos funciones de activación no lineales?**
   - Piensa en qué pasaría si todas las funciones fueran lineales
   - ¿Podría una red con solo funciones lineales aprender patrones complejos?

2. **¿Cuál es la diferencia entre overfitting y underfitting?**
   - Dibuja ejemplos visuales de cada uno
   - ¿Cómo detectarías cada uno en la práctica?

3. **¿Por qué es importante el learning rate?**
   - ¿Qué pasa si es muy alto o muy bajo?
   - ¿Cómo elegirías un buen learning rate inicial?

4. **¿Cuándo usarías regularización L1 vs L2?**
   - Piensa en casos de uso específicos
   - ¿Qué ventajas tiene cada una?

### Proyectos de Extensión:

1. **Implementa una red neuronal para MNIST**
   - Usa el dataset de dígitos escritos a mano
   - Experimenta con diferentes arquitecturas

2. **Crea un clasificador de texto**
   - Implementa word embeddings simples
   - Clasifica comentarios como positivos/negativos

3. **Predice precios de casas**
   - Usa el dataset de Boston Housing
   - Implementa regularización y early stopping

---

## 🏆 Evaluación

### Criterios de Evaluación:

- **Comprensión Conceptual** (40%): ¿Entiendes por qué funcionan las cosas?
- **Implementación Técnica** (30%): ¿Puedes escribir el código?
- **Análisis Crítico** (20%): ¿Puedes analizar resultados?
- **Creatividad** (10%): ¿Puedes adaptar y mejorar las soluciones?

### Niveles de Dominio:

- **🟢 Básico**: Completa los ejercicios 1-2
- **🟡 Intermedio**: Completa los ejercicios 1-4
- **🔴 Avanzado**: Completa todos los ejercicios
- **🟣 Senior**: Implementa mejoras y extensiones

---

## 💡 Consejos para el Éxito

1. **Empieza simple**: No te abrumes con complejidad innecesaria
2. **Experimenta**: Cambia parámetros y observa qué pasa
3. **Visualiza**: Usa gráficas para entender el comportamiento
4. **Documenta**: Escribe lo que aprendes y tus observaciones
5. **Colabora**: Discute con otros estudiantes
6. **Practica**: La implementación es la mejor manera de aprender

---

**¡Recuerda: El Machine Learning es un viaje, no un destino! 🚀**

*Cada error es una oportunidad de aprendizaje, cada experimento te acerca más a la maestría.*

