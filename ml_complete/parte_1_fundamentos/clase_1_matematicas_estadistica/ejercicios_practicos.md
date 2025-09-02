# 🧮 Ejercicios Prácticos - Matemáticas y Estadística para ML

## 📋 Objetivo
Este archivo contiene ejercicios prácticos para reforzar los conceptos matemáticos y estadísticos fundamentales necesarios para Machine Learning. Los ejercicios van de básico a avanzado.

---

## 🚀 Ejercicio 1: Álgebra Lineal Básica (Nivel Básico)

### Objetivo
Entender operaciones básicas con vectores y matrices usando Python.

### Problema
Implementa operaciones básicas de álgebra lineal: suma de vectores, multiplicación de matrices, y cálculo de determinantes.

### Implementación
```python
import numpy as np

# 1. Crear vectores
v1 = np.array([1, 2, 3])
v2 = np.array([4, 5, 6])

# 2. Suma de vectores
suma_vectores = v1 + v2
print(f"Suma de vectores: {suma_vectores}")

# 3. Producto punto (dot product)
producto_punto = np.dot(v1, v2)
print(f"Producto punto: {producto_punto}")

# 4. Crear matrices
A = np.array([[1, 2], [3, 4]])
B = np.array([[5, 6], [7, 8]])

# 5. Multiplicación de matrices
C = np.dot(A, B)
print(f"Multiplicación de matrices:\n{C}")

# 6. Determinante
det_A = np.linalg.det(A)
print(f"Determinante de A: {det_A}")

# 7. Inversa
inv_A = np.linalg.inv(A)
print(f"Inversa de A:\n{inv_A}")
```

### Tarea
1. Ejecuta el código paso a paso
2. Verifica que A × A⁻¹ = I (matriz identidad)
3. Calcula el determinante de B
4. ¿Qué pasa si intentas calcular la inversa de una matriz singular?

---

## 🔢 Ejercicio 2: Estadística Descriptiva (Nivel Básico)

### Objetivo
Calcular estadísticas descriptivas básicas de un dataset.

### Problema
Analiza un dataset sintético calculando media, mediana, desviación estándar, y percentiles.

### Implementación
```python
import numpy as np
import matplotlib.pyplot as plt

# Generar datos sintéticos
np.random.seed(42)
datos = np.random.normal(100, 15, 1000)  # Media=100, SD=15, 1000 muestras

# Estadísticas básicas
media = np.mean(datos)
mediana = np.median(datos)
desv_std = np.std(datos)
varianza = np.var(datos)

print(f"Media: {media:.2f}")
print(f"Mediana: {mediana:.2f}")
print(f"Desviación Estándar: {desv_std:.2f}")
print(f"Varianza: {varianza:.2f}")

# Percentiles
percentiles = [25, 50, 75, 90, 95, 99]
for p in percentiles:
    valor = np.percentile(datos, p)
    print(f"Percentil {p}: {valor:.2f}")

# Visualización
plt.figure(figsize=(12, 4))

plt.subplot(1, 3, 1)
plt.hist(datos, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
plt.axvline(media, color='red', linestyle='--', label=f'Media: {media:.2f}')
plt.axvline(mediana, color='green', linestyle='--', label=f'Mediana: {mediana:.2f}')
plt.xlabel('Valores')
plt.ylabel('Frecuencia')
plt.title('Histograma de Datos')
plt.legend()
plt.grid(True, alpha=0.3)

plt.subplot(1, 3, 2)
plt.boxplot(datos)
plt.ylabel('Valores')
plt.title('Box Plot')
plt.grid(True, alpha=0.3)

plt.subplot(1, 3, 3)
plt.scatter(range(len(datos)), sorted(datos), alpha=0.6)
plt.xlabel('Índice')
plt.ylabel('Valores Ordenados')
plt.title('Gráfico de Dispersión Ordenada')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()
```

### Tarea
1. Ejecuta el análisis completo
2. Interpreta los resultados de los percentiles
3. ¿Qué te dice el box plot sobre la distribución?
4. Modifica los parámetros de la distribución normal y observa los cambios

---

## 🧮 Ejercicio 3: Cálculo Diferencial (Nivel Intermedio)

### Objetivo
Entender derivadas y gradientes usando Python.

### Problema
Calcula derivadas de funciones simples y visualiza el concepto de gradiente.

### Implementación
```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.misc import derivative

# Función para derivar
def f(x):
    return x**2 + 2*x + 1

# Derivada analítica
def f_prime(x):
    return 2*x + 2

# Derivada numérica usando scipy
def derivada_numerica(x):
    return derivative(f, x, dx=0.001)

# Puntos para evaluar
x = np.linspace(-5, 5, 100)
y = f(x)
y_prime = f_prime(x)
y_prime_num = [derivada_numerica(xi) for xi in x]

# Visualización
plt.figure(figsize=(12, 4))

plt.subplot(1, 2, 1)
plt.plot(x, y, 'b-', label='f(x) = x² + 2x + 1', linewidth=2)
plt.plot(x, y_prime, 'r--', label='f\'(x) = 2x + 2', linewidth=2)
plt.xlabel('x')
plt.ylabel('y')
plt.title('Función y su Derivada')
plt.legend()
plt.grid(True, alpha=0.3)

plt.subplot(1, 2, 2)
plt.plot(x, y_prime, 'r-', label='Derivada Analítica', linewidth=2)
plt.plot(x, y_prime_num, 'g--', label='Derivada Numérica', linewidth=2)
plt.xlabel('x')
plt.ylabel('f\'(x)')
plt.title('Comparación de Derivadas')
plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Ejercicio: Encontrar el mínimo
# La derivada se hace cero en x = -1
minimo_x = -1
minimo_y = f(minimo_x)
print(f"El mínimo de f(x) está en x = {minimo_x}, f({minimo_x}) = {minimo_y}")

# Verificar con derivada
print(f"f'({minimo_x}) = {f_prime(minimo_x)}")
```

### Tarea
1. Ejecuta el código y observa las gráficas
2. ¿Por qué la derivada se hace cero en el mínimo?
3. Calcula la derivada de f(x) = x³ - 3x² + 2
4. Encuentra los puntos críticos de esta nueva función

---

## 📊 Ejercicio 4: Probabilidad y Distribuciones (Nivel Intermedio)

### Objetivo
Entender distribuciones de probabilidad comunes en ML.

### Problema
Simula y analiza diferentes distribuciones de probabilidad.

### Implementación
```python
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# Generar muestras de diferentes distribuciones
np.random.seed(42)
n_samples = 10000

# 1. Distribución Normal
normal_data = np.random.normal(0, 1, n_samples)

# 2. Distribución Uniforme
uniform_data = np.random.uniform(-3, 3, n_samples)

# 3. Distribución Exponencial
exponential_data = np.random.exponential(1, n_samples)

# 4. Distribución de Poisson
poisson_data = np.random.poisson(5, n_samples)

# Visualización
fig, axes = plt.subplots(2, 2, figsize=(15, 10))

# Normal
axes[0, 0].hist(normal_data, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
axes[0, 0].set_title('Distribución Normal (μ=0, σ=1)')
axes[0, 0].set_xlabel('Valores')
axes[0, 0].set_ylabel('Frecuencia')
axes[0, 0].grid(True, alpha=0.3)

# Uniforme
axes[0, 1].hist(uniform_data, bins=50, alpha=0.7, color='lightgreen', edgecolor='black')
axes[0, 1].set_title('Distribución Uniforme (-3, 3)')
axes[0, 1].set_xlabel('Valores')
axes[0, 1].set_ylabel('Frecuencia')
axes[0, 1].grid(True, alpha=0.3)

# Exponencial
axes[1, 0].hist(exponential_data, bins=50, alpha=0.7, color='salmon', edgecolor='black')
axes[1, 0].set_title('Distribución Exponencial (λ=1)')
axes[1, 0].set_xlabel('Valores')
axes[1, 0].set_ylabel('Frecuencia')
axes[1, 0].grid(True, alpha=0.3)

# Poisson
axes[1, 1].hist(poisson_data, bins=20, alpha=0.7, color='gold', edgecolor='black')
axes[1, 1].set_title('Distribución de Poisson (λ=5)')
axes[1, 1].set_xlabel('Valores')
axes[1, 1].set_ylabel('Frecuencia')
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Estadísticas de cada distribución
distribuciones = {
    'Normal': normal_data,
    'Uniforme': uniform_data,
    'Exponencial': exponential_data,
    'Poisson': poisson_data
}

print("=== ESTADÍSTICAS DE LAS DISTRIBUCIONES ===")
for nombre, datos in distribuciones.items():
    print(f"\n{nombre}:")
    print(f"  Media: {np.mean(datos):.3f}")
    print(f"  Mediana: {np.median(datos):.3f}")
    print(f"  Desv. Estándar: {np.std(datos):.3f}")
    print(f"  Asimetría: {stats.skew(datos):.3f}")
    print(f"  Curtosis: {stats.kurtosis(datos):.3f}")
```

### Tarea
1. Ejecuta el análisis completo
2. Interpreta las estadísticas de cada distribución
3. ¿Por qué la distribución normal tiene asimetría y curtosis cercanas a 0?
4. Modifica los parámetros de las distribuciones y observa los cambios

---

## 🔍 Ejercicio 5: Correlación y Covarianza (Nivel Intermedio)

### Objetivo
Entender relaciones entre variables usando correlación y covarianza.

### Problema
Analiza la correlación entre diferentes variables y visualiza las relaciones.

### Implementación
```python
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Generar datos correlacionados
np.random.seed(42)
n_samples = 1000

# Variable base
x = np.random.normal(0, 1, n_samples)

# Variables correlacionadas
y1 = 0.8 * x + np.random.normal(0, 0.5, n_samples)  # Correlación alta positiva
y2 = -0.6 * x + np.random.normal(0, 0.8, n_samples)  # Correlación media negativa
y3 = np.random.normal(0, 1, n_samples)  # Sin correlación

# Crear matriz de datos
datos = np.column_stack([x, y1, y2, y3])
nombres_variables = ['X', 'Y1 (Corr +)', 'Y2 (Corr -)', 'Y3 (Sin Corr)']

# Calcular matriz de correlación
matriz_corr = np.corrcoef(datos.T)

# Calcular matriz de covarianza
matriz_cov = np.cov(datos.T)

# Visualización
fig, axes = plt.subplots(2, 2, figsize=(15, 12))

# 1. Scatter plots
axes[0, 0].scatter(x, y1, alpha=0.6, color='blue')
axes[0, 0].set_xlabel('X')
axes[0, 0].set_ylabel('Y1')
axes[0, 0].set_title('Correlación Alta Positiva')
axes[0, 0].grid(True, alpha=0.3)

axes[0, 1].scatter(x, y2, alpha=0.6, color='red')
axes[0, 1].set_xlabel('X')
axes[0, 1].set_ylabel('Y2')
axes[0, 1].set_title('Correlación Media Negativa')
axes[0, 1].grid(True, alpha=0.3)

# 2. Matriz de correlación
im1 = axes[1, 0].imshow(matriz_corr, cmap='RdBu_r', vmin=-1, vmax=1)
axes[1, 0].set_xticks(range(len(nombres_variables)))
axes[1, 0].set_yticks(range(len(nombres_variables)))
axes[1, 0].set_xticklabels(nombres_variables, rotation=45)
axes[1, 0].set_yticklabels(nombres_variables)
axes[1, 0].set_title('Matriz de Correlación')
plt.colorbar(im1, ax=axes[1, 0])

# 3. Matriz de covarianza
im2 = axes[1, 1].imshow(matriz_cov, cmap='viridis')
axes[1, 1].set_xticks(range(len(nombres_variables)))
axes[1, 1].set_yticks(range(len(nombres_variables)))
axes[1, 1].set_xticklabels(nombres_variables, rotation=45)
axes[1, 1].set_yticklabels(nombres_variables)
axes[1, 1].set_title('Matriz de Covarianza')
plt.colorbar(im2, ax=axes[1, 1])

plt.tight_layout()
plt.show()

# Imprimir valores numéricos
print("=== MATRIZ DE CORRELACIÓN ===")
for i, var1 in enumerate(nombres_variables):
    for j, var2 in enumerate(nombres_variables):
        print(f"{var1} vs {var2}: {matriz_corr[i, j]:.3f}")

print("\n=== MATRIZ DE COVARIANZA ===")
for i, var1 in enumerate(nombres_variables):
    for j, var2 in enumerate(nombres_variables):
        print(f"{var1} vs {var2}: {matriz_cov[i, j]:.3f}")
```

### Tarea
1. Ejecuta el análisis completo
2. Interpreta las matrices de correlación y covarianza
3. ¿Por qué Y3 no tiene correlación con X?
4. ¿Cuál es la diferencia entre correlación y covarianza?

---

## 🎯 Ejercicio 6: Análisis Multivariado (Nivel Avanzado)

### Objetivo
Aplicar técnicas de análisis multivariado a un dataset sintético.

### Problema
Analiza un dataset con múltiples variables usando técnicas estadísticas avanzadas.

### Implementación
```python
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Generar dataset multivariado
np.random.seed(42)
n_samples = 500

# Variables base
x1 = np.random.normal(0, 1, n_samples)  # Variable independiente 1
x2 = np.random.normal(0, 1, n_samples)  # Variable independiente 2

# Variables dependientes
y1 = 2*x1 + 1.5*x2 + np.random.normal(0, 0.5, n_samples)
y2 = -x1 + 0.5*x2 + np.random.normal(0, 0.8, n_samples)
y3 = 0.3*x1 - 2*x2 + np.random.normal(0, 1.2, n_samples)

# Crear dataset completo
dataset = np.column_stack([x1, x2, y1, y2, y3])
nombres = ['X1', 'X2', 'Y1', 'Y2', 'Y3']

# 1. Análisis de correlación
corr_matrix = np.corrcoef(dataset.T)

# 2. Análisis de componentes principales
scaler = StandardScaler()
dataset_scaled = scaler.fit_transform(dataset)

pca = PCA()
pca_result = pca.fit_transform(dataset_scaled)

# 3. Visualización
fig, axes = plt.subplots(2, 3, figsize=(18, 12))

# Scatter plots de pares de variables
for i in range(5):
    for j in range(i+1, 5):
        row = (i * j) // 3
        col = (i * j) % 3
        if row < 2:
            axes[row, col].scatter(dataset[:, i], dataset[:, j], alpha=0.6)
            axes[row, col].set_xlabel(nombres[i])
            axes[row, col].set_ylabel(nombres[j])
            axes[row, col].set_title(f'{nombres[i]} vs {nombres[j]}')
            axes[row, col].grid(True, alpha=0.3)

# Matriz de correlación
im = axes[1, 0].imshow(corr_matrix, cmap='RdBu_r', vmin=-1, vmax=1)
axes[1, 0].set_xticks(range(len(nombres)))
axes[1, 0].set_yticks(range(len(nombres)))
axes[1, 0].set_xticklabels(nombres, rotation=45)
axes[1, 0].set_yticklabels(nombres)
axes[1, 0].set_title('Matriz de Correlación')
plt.colorbar(im, ax=axes[1, 0])

# Varianza explicada por PCA
axes[1, 1].bar(range(1, 6), pca.explained_variance_ratio_)
axes[1, 1].set_xlabel('Componente')
axes[1, 1].set_ylabel('Varianza Explicada')
axes[1, 1].set_title('Varianza Explicada por PCA')
axes[1, 1].grid(True, alpha=0.3)

# Primeras dos componentes principales
axes[1, 2].scatter(pca_result[:, 0], pca_result[:, 1], alpha=0.6, color='purple')
axes[1, 2].set_xlabel('Primera Componente Principal')
axes[1, 2].set_ylabel('Segunda Componente Principal')
axes[1, 2].set_title('Primeras Dos Componentes Principales')
axes[1, 2].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Imprimir resultados
print("=== ANÁLISIS MULTIVARIADO ===")
print(f"Varianza explicada por cada componente:")
for i, var in enumerate(pca.explained_variance_ratio_):
    print(f"  Componente {i+1}: {var:.3f} ({var*100:.1f}%)")

print(f"\nVarianza acumulada:")
var_acum = np.cumsum(pca.explained_variance_ratio_)
for i, var in enumerate(var_acum):
    print(f"  Hasta componente {i+1}: {var:.3f} ({var*100:.1f}%)")

print(f"\nCoeficientes de las componentes principales:")
for i in range(3):  # Solo las primeras 3
    print(f"  Componente {i+1}: {pca.components_[i]}")
```

### Tarea
1. Ejecuta el análisis completo
2. Interpreta la matriz de correlación
3. ¿Cuántas componentes principales necesitas para explicar el 90% de la varianza?
4. ¿Qué significan los coeficientes de las componentes principales?

---

## 🎓 Ejercicios de Reflexión

### Preguntas Conceptuales:

1. **¿Por qué es importante la normalización de datos en ML?**
   - Piensa en cómo afecta a diferentes algoritmos
   - ¿Qué pasa si no normalizas?

2. **¿Cuál es la diferencia entre correlación y causalidad?**
   - Da ejemplos de correlaciones espurias
   - ¿Cómo se puede establecer causalidad?

3. **¿Por qué PCA es útil en ML?**
   - ¿Qué problemas resuelve?
   - ¿Cuándo no deberías usarlo?

### Proyectos de Extensión:

1. **Análisis de un Dataset Real**
   - Usa el dataset Iris o Boston Housing
   - Aplica todas las técnicas aprendidas

2. **Simulación de Monte Carlo**
   - Implementa estimación de π usando Monte Carlo
   - Calcula integrales usando métodos estocásticos

3. **Análisis de Series Temporales**
   - Genera datos con tendencia y estacionalidad
   - Calcula autocorrelación y autocovarianza

---

## 🏆 Evaluación

### Criterios de Evaluación:

- **Comprensión Conceptual** (40%): ¿Entiendes por qué funcionan las técnicas?
- **Implementación Técnica** (30%): ¿Puedes implementar los cálculos?
- **Análisis Crítico** (20%): ¿Puedes interpretar los resultados?
- **Creatividad** (10%): ¿Puedes aplicar las técnicas a nuevos problemas?

### Niveles de Dominio:

- **🟢 Básico**: Completa los ejercicios 1-2
- **🟡 Intermedio**: Completa los ejercicios 1-4
- **🔴 Avanzado**: Completa todos los ejercicios
- **🟣 Senior**: Implementa mejoras y extensiones

---

## 💡 Consejos para el Éxito

1. **Empieza simple**: No te abrumes con complejidad innecesaria
2. **Experimenta**: Cambia parámetros y observa qué pasa
3. **Visualiza**: Usa gráficas para entender los conceptos
4. **Documenta**: Escribe lo que aprendes y tus observaciones
5. **Practica**: La implementación es la mejor manera de aprender

---

**¡Recuerda: Las matemáticas son el lenguaje del Machine Learning! 🧮**

*Cada concepto matemático que dominas te acerca más a la maestría en ML.*

