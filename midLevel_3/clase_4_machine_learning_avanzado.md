# Clase 4: Machine Learning Avanzado

## Objetivos de la Clase
- Implementar deep learning con TensorFlow/PyTorch
- Crear modelos de NLP avanzados
- Usar computer vision
- Implementar reinforcement learning
- Optimizar modelos en producción

## 1. Deep Learning con TensorFlow

### Redes Neuronales
```python
# deep_learning/tensorflow_models.py
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import numpy as np

class DeepLearningModel:
    def __init__(self):
        self.model = None
    
    def create_cnn_model(self, input_shape, num_classes):
        """Crear modelo CNN para clasificación de imágenes"""
        model = keras.Sequential([
            layers.Conv2D(32, 3, activation='relu', input_shape=input_shape),
            layers.MaxPooling2D(),
            layers.Conv2D(64, 3, activation='relu'),
            layers.MaxPooling2D(),
            layers.Conv2D(64, 3, activation='relu'),
            layers.Flatten(),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def create_lstm_model(self, sequence_length, num_features, num_classes):
        """Crear modelo LSTM para series temporales"""
        model = keras.Sequential([
            layers.LSTM(50, return_sequences=True, input_shape=(sequence_length, num_features)),
            layers.Dropout(0.2),
            layers.LSTM(50, return_sequences=False),
            layers.Dropout(0.2),
            layers.Dense(25, activation='relu'),
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def train_with_callbacks(self, X_train, y_train, X_val, y_val, epochs=50):
        """Entrenar modelo con callbacks"""
        callbacks = [
            keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True),
            keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=3),
            keras.callbacks.ModelCheckpoint('best_model.h5', save_best_only=True)
        ]
        
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            callbacks=callbacks,
            batch_size=32
        )
        
        return history
    
    def predict_with_uncertainty(self, X, num_samples=100):
        """Predicción con incertidumbre usando Monte Carlo Dropout"""
        predictions = []
        
        for _ in range(num_samples):
            pred = self.model.predict(X)
            predictions.append(pred)
        
        predictions = np.array(predictions)
        mean_pred = np.mean(predictions, axis=0)
        uncertainty = np.std(predictions, axis=0)
        
        return mean_pred, uncertainty

# Uso
dl_model = DeepLearningModel()

# Crear modelo CNN
cnn_model = dl_model.create_cnn_model((28, 28, 1), 10)

# Crear modelo LSTM
lstm_model = dl_model.create_lstm_model(100, 10, 3)
```

## 2. Natural Language Processing

### Modelos de NLP
```python
# nlp_advanced/nlp_models.py
import transformers
from transformers import AutoTokenizer, AutoModel, pipeline
import torch
import numpy as np

class NLPModel:
    def __init__(self):
        self.tokenizer = None
        self.model = None
    
    def load_bert_model(self, model_name="bert-base-uncased"):
        """Cargar modelo BERT"""
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        return self.model
    
    def get_embeddings(self, texts):
        """Obtener embeddings de textos"""
        embeddings = []
        
        for text in texts:
            inputs = self.tokenizer(
                text, 
                return_tensors="pt", 
                padding=True, 
                truncation=True, 
                max_length=512
            )
            
            with torch.no_grad():
                outputs = self.model(**inputs)
                # Usar el embedding del token [CLS]
                embedding = outputs.last_hidden_state[:, 0, :].numpy()
                embeddings.append(embedding[0])
        
        return np.array(embeddings)
    
    def sentiment_analysis(self, texts):
        """Análisis de sentimientos"""
        classifier = pipeline("sentiment-analysis")
        results = classifier(texts)
        return results
    
    def text_generation(self, prompt, max_length=100):
        """Generación de texto"""
        generator = pipeline("text-generation", model="gpt2")
        result = generator(prompt, max_length=max_length, num_return_sequences=1)
        return result[0]['generated_text']
    
    def question_answering(self, question, context):
        """Respuesta a preguntas"""
        qa_pipeline = pipeline("question-answering")
        result = qa_pipeline(question=question, context=context)
        return result

# Uso
nlp_model = NLPModel()
nlp_model.load_bert_model()

# Análisis de sentimientos
texts = ["I love this product!", "This is terrible."]
sentiments = nlp_model.sentiment_analysis(texts)

# Generación de texto
generated_text = nlp_model.text_generation("The future of AI is")
```

## 3. Computer Vision

### Procesamiento de Imágenes
```python
# computer_vision/cv_models.py
import cv2
import numpy as np
from tensorflow import keras
import tensorflow as tf

class ComputerVisionModel:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    def detect_faces(self, image_path):
        """Detección de rostros"""
        image = cv2.imread(image_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        faces = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=5, 
            minSize=(30, 30)
        )
        
        for (x, y, w, h) in faces:
            cv2.rectangle(image, (x, y), (x+w, y+h), (255, 0, 0), 2)
        
        return image, faces
    
    def object_detection(self, image_path, model_path):
        """Detección de objetos con YOLO"""
        # Cargar modelo YOLO
        net = cv2.dnn.readNet(model_path)
        
        image = cv2.imread(image_path)
        height, width = image.shape[:2]
        
        # Preparar imagen
        blob = cv2.dnn.blobFromImage(image, 1/255.0, (416, 416), swapRB=True, crop=False)
        net.setInput(blob)
        
        # Obtener detecciones
        layer_names = net.getLayerNames()
        output_layers = [layer_names[i[0] - 1] for i in net.getUnconnectedOutLayers()]
        outputs = net.forward(output_layers)
        
        return self.process_detections(outputs, image, width, height)
    
    def image_segmentation(self, image_path, model):
        """Segmentación de imágenes"""
        image = cv2.imread(image_path)
        image = cv2.resize(image, (256, 256))
        image = image / 255.0
        
        # Predicción
        prediction = model.predict(np.expand_dims(image, axis=0))
        mask = np.argmax(prediction[0], axis=-1)
        
        return mask
    
    def style_transfer(self, content_image, style_image):
        """Transferencia de estilo"""
        # Implementar transferencia de estilo con VGG19
        content_tensor = self.preprocess_image(content_image)
        style_tensor = self.preprocess_image(style_image)
        
        # Crear modelo de transferencia de estilo
        model = self.create_style_transfer_model()
        
        # Aplicar transferencia
        stylized_image = model(content_tensor, style_tensor)
        
        return self.deprocess_image(stylized_image)

# Uso
cv_model = ComputerVisionModel()

# Detección de rostros
image_with_faces, faces = cv_model.detect_faces("image.jpg")

# Detección de objetos
detections = cv_model.object_detection("image.jpg", "yolo.weights")
```

## 4. Reinforcement Learning

### Q-Learning y Deep Q-Network
```python
# reinforcement_learning/rl_models.py
import numpy as np
import tensorflow as tf
from collections import deque
import random

class QLearningAgent:
    def __init__(self, state_size, action_size, learning_rate=0.001, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.01):
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        self.memory = deque(maxlen=2000)
        self.model = self.build_model()
    
    def build_model(self):
        """Construir modelo DQN"""
        model = tf.keras.Sequential([
            tf.keras.layers.Dense(24, input_dim=self.state_size, activation='relu'),
            tf.keras.layers.Dense(24, activation='relu'),
            tf.keras.layers.Dense(self.action_size, activation='linear')
        ])
        model.compile(loss='mse', optimizer=tf.keras.optimizers.Adam(learning_rate=self.learning_rate))
        return model
    
    def remember(self, state, action, reward, next_state, done):
        """Guardar experiencia en memoria"""
        self.memory.append((state, action, reward, next_state, done))
    
    def act(self, state):
        """Seleccionar acción"""
        if np.random.rand() <= self.epsilon:
            return random.randrange(self.action_size)
        
        act_values = self.model.predict(state)
        return np.argmax(act_values[0])
    
    def replay(self, batch_size):
        """Entrenar con experiencias pasadas"""
        if len(self.memory) < batch_size:
            return
        
        minibatch = random.sample(self.memory, batch_size)
        
        for state, action, reward, next_state, done in minibatch:
            target = reward
            if not done:
                target = reward + 0.95 * np.amax(self.model.predict(next_state)[0])
            
            target_f = self.model.predict(state)
            target_f[0][action] = target
            
            self.model.fit(state, target_f, epochs=1, verbose=0)
        
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

class Environment:
    def __init__(self, size=10):
        self.size = size
        self.state = np.random.randint(0, size, 2)  # Posición del agente
        self.goal = np.random.randint(0, size, 2)   # Posición objetivo
    
    def reset(self):
        """Reiniciar ambiente"""
        self.state = np.random.randint(0, self.size, 2)
        self.goal = np.random.randint(0, self.size, 2)
        return self.get_state()
    
    def step(self, action):
        """Ejecutar acción"""
        # Acciones: 0=arriba, 1=derecha, 2=abajo, 3=izquierda
        if action == 0: self.state[1] = max(0, self.state[1] - 1)
        elif action == 1: self.state[0] = min(self.size-1, self.state[0] + 1)
        elif action == 2: self.state[1] = min(self.size-1, self.state[1] + 1)
        elif action == 3: self.state[0] = max(0, self.state[0] - 1)
        
        # Calcular recompensa
        distance = np.linalg.norm(self.state - self.goal)
        reward = -distance
        
        # Verificar si llegó al objetivo
        done = distance < 1
        
        return self.get_state(), reward, done
    
    def get_state(self):
        """Obtener estado actual"""
        return np.concatenate([self.state, self.goal])

# Uso
env = Environment()
agent = QLearningAgent(state_size=4, action_size=4)

# Entrenamiento
for episode in range(1000):
    state = env.reset()
    total_reward = 0
    
    for time in range(500):
        action = agent.act(state.reshape(1, -1))
        next_state, reward, done = env.step(action)
        agent.remember(state.reshape(1, -1), action, reward, next_state.reshape(1, -1), done)
        state = next_state
        total_reward += reward
        
        if done:
            break
    
    if len(agent.memory) > 32:
        agent.replay(32)
    
    if episode % 100 == 0:
        print(f"Episode: {episode}, Score: {total_reward}, Epsilon: {agent.epsilon:.2f}")
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Clasificación de Imágenes
```python
# ejercicio_image_classification.py
import tensorflow as tf
from tensorflow.keras.datasets import mnist
from tensorflow.keras.utils import to_categorical

# Cargar datos
(x_train, y_train), (x_test, y_test) = mnist.load_data()

# Preprocesar
x_train = x_train.reshape(-1, 28, 28, 1).astype('float32') / 255.0
x_test = x_test.reshape(-1, 28, 28, 1).astype('float32') / 255.0
y_train = to_categorical(y_train, 10)
y_test = to_categorical(y_test, 10)

# Crear modelo
model = tf.keras.Sequential([
    tf.keras.layers.Conv2D(32, 3, activation='relu', input_shape=(28, 28, 1)),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Conv2D(64, 3, activation='relu'),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dropout(0.5),
    tf.keras.layers.Dense(10, activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Entrenar
history = model.fit(x_train, y_train, epochs=5, validation_data=(x_test, y_test))

# Evaluar
test_loss, test_accuracy = model.evaluate(x_test, y_test)
print(f"Test accuracy: {test_accuracy:.4f}")
```

### Ejercicio 2: Análisis de Sentimientos
```python
# ejercicio_sentiment_analysis.py
from transformers import pipeline
import pandas as pd

# Crear pipeline de análisis de sentimientos
sentiment_analyzer = pipeline("sentiment-analysis")

# Datos de ejemplo
reviews = [
    "This product is amazing! I love it.",
    "Terrible quality, very disappointed.",
    "It's okay, nothing special.",
    "Excellent service and fast delivery!",
    "The worst purchase I've ever made."
]

# Analizar sentimientos
results = sentiment_analyzer(reviews)

# Crear DataFrame con resultados
df = pd.DataFrame({
    'review': reviews,
    'sentiment': [result['label'] for result in results],
    'score': [result['score'] for result in results]
})

print(df)

# Estadísticas
positive_reviews = len(df[df['sentiment'] == 'POSITIVE'])
negative_reviews = len(df[df['sentiment'] == 'NEGATIVE'])

print(f"\nPositive reviews: {positive_reviews}")
print(f"Negative reviews: {negative_reviews}")
print(f"Average positive score: {df[df['sentiment'] == 'POSITIVE']['score'].mean():.3f}")
```

## Resumen de la Clase

En esta clase hemos cubierto Machine Learning Avanzado:

### Conceptos Clave:
1. **Deep Learning**: CNNs, LSTMs, TensorFlow
2. **NLP**: BERT, análisis de sentimientos, generación de texto
3. **Computer Vision**: Detección de objetos, segmentación
4. **Reinforcement Learning**: Q-Learning, DQN
5. **Optimización**: Callbacks, incertidumbre, producción

### Habilidades Desarrolladas:
- Implementar modelos de deep learning
- Trabajar con NLP avanzado
- Usar computer vision
- Implementar reinforcement learning
- Optimizar modelos para producción

### Próximos Pasos:
En la siguiente clase exploraremos DevOps y CI/CD Avanzado.

---

**Navegación:**
- [← Clase 3: Bases de Datos Avanzadas](clase_3_bases_datos_avanzadas.md)
- [Clase 5: DevOps y CI/CD Avanzado →](clase_5_devops_cicd.md)
- [← Volver al README del Módulo 6](README.md)
