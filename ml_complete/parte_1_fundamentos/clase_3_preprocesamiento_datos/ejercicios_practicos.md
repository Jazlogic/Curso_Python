# Ejercicios Prácticos - Clase 3: Preprocesamiento de Datos

## 🎯 Objetivo
Aplicar las técnicas fundamentales de preprocesamiento de datos a través de ejercicios prácticos progresivos, desde nivel básico hasta senior.

---

## 📚 Ejercicio 1: Limpieza Básica de Datos (Nivel Básico)

### Objetivo
Implementar técnicas básicas de limpieza de datos y entender la importancia del preprocesamiento.

### Tarea
Limpia un dataset con datos faltantes, duplicados y valores inconsistentes.

```python
import pandas as pd
import numpy as np

# Crear dataset con problemas comunes
datos_problematicos = {
    'nombre': ['Juan', 'María', 'Pedro', 'Ana', 'Juan', 'María', 'Luis', 'Ana'],
    'edad': [25, 30, None, 28, 25, 30, 35, 28],
    'salario': [50000, 60000, 55000, 65000, 50000, 60000, 70000, 65000],
    'departamento': ['IT', 'HR', 'IT', 'Finance', 'IT', 'HR', 'IT', 'Finance'],
    'fecha_ingreso': ['2020-01-15', '2019-03-20', '2021-06-10', '2020-11-05', 
                     '2020-01-15', '2019-03-20', '2021-08-15', '2020-11-05']
}

df = pd.DataFrame(datos_problematicos)

def limpiar_datos_basico(df):
    """
    Limpia datos básicos: elimina duplicados, maneja valores faltantes.
    """
    print("🔍 Datos originales:")
    print(df)
    print(f"\n📊 Información del dataset:")
    print(f"Filas: {len(df)}")
    print(f"Columnas: {len(df.columns)}")
    print(f"Valores faltantes: {df.isnull().sum().sum()}")
    print(f"Duplicados: {df.duplicated().sum()}")
    
    # 1. Eliminar duplicados
    df_limpio = df.drop_duplicates()
    print(f"\n✅ Después de eliminar duplicados: {len(df_limpio)} filas")
    
    # 2. Manejar valores faltantes
    df_limpio = df_limpio.fillna(df_limpio['edad'].mean())
    print(f"✅ Después de llenar valores faltantes: {df_limpio.isnull().sum().sum()} valores faltantes")
    
    # 3. Convertir tipos de datos
    df_limpio['fecha_ingreso'] = pd.to_datetime(df_limpio['fecha_ingreso'])
    df_limpio['edad'] = df_limpio['edad'].astype(int)
    
    print(f"\n🎯 Datos limpios:")
    print(df_limpio)
    print(f"\n📊 Información final:")
    print(df_limpio.info())
    
    return df_limpio

# Tu código aquí:
# 1. Ejecuta la función de limpieza
# 2. Analiza los cambios realizados
# 3. Identifica qué otros problemas podrías encontrar

# Ejecutar limpieza
df_limpio = limpiar_datos_basico(df)
```

### Preguntas de Reflexión
- ¿Qué tipos de problemas de datos identificaste?
- ¿Por qué es importante eliminar duplicados?
- ¿Qué estrategias usaste para manejar valores faltantes?

---

## 🔍 Ejercicio 2: Codificación de Variables Categóricas (Nivel Básico-Intermedio)

### Objetivo
Implementar diferentes técnicas de codificación para variables categóricas.

### Tarea
Codifica variables categóricas usando Label Encoding, One-Hot Encoding y Target Encoding.

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.model_selection import train_test_split

# Crear dataset con variables categóricas
datos_categoricos = {
    'ciudad': ['Madrid', 'Barcelona', 'Valencia', 'Madrid', 'Barcelona', 'Sevilla'],
    'tipo_vivienda': ['Casa', 'Apartamento', 'Casa', 'Apartamento', 'Casa', 'Apartamento'],
    'zona': ['Centro', 'Norte', 'Sur', 'Centro', 'Norte', 'Sur'],
    'precio': [300000, 250000, 200000, 350000, 280000, 180000]
}

df = pd.DataFrame(datos_categoricos)

def codificar_variables_categoricas(df):
    """
    Demuestra diferentes técnicas de codificación.
    """
    print("🔍 Dataset original:")
    print(df)
    
    # 1. Label Encoding
    print("\n🏷️ Label Encoding:")
    le = LabelEncoder()
    df_label = df.copy()
    
    for col in ['ciudad', 'tipo_vivienda', 'zona']:
        df_label[f'{col}_label'] = le.fit_transform(df[col])
        print(f"{col}: {dict(zip(le.classes_, le.transform(le.classes_)))}")
    
    print("\nDataset con Label Encoding:")
    print(df_label[['ciudad', 'ciudad_label', 'tipo_vivienda', 'tipo_vivienda_label']])
    
    # 2. One-Hot Encoding
    print("\n🔥 One-Hot Encoding:")
    df_onehot = pd.get_dummies(df, columns=['ciudad', 'tipo_vivienda', 'zona'])
    print("Dataset con One-Hot Encoding:")
    print(df_onehot)
    
    # 3. Target Encoding (promedio por categoría)
    print("\n🎯 Target Encoding:")
    df_target = df.copy()
    
    for col in ['ciudad', 'tipo_vivienda', 'zona']:
        target_mean = df.groupby(col)['precio'].mean()
        df_target[f'{col}_target'] = df[col].map(target_mean)
        print(f"{col} - Promedio por categoría:")
        print(target_mean)
    
    print("\nDataset con Target Encoding:")
    print(df_target[['ciudad', 'ciudad_target', 'tipo_vivienda', 'tipo_vivienda_target']])
    
    return df_label, df_onehot, df_target

# Tu código aquí:
# 1. Ejecuta la función de codificación
# 2. Compara las diferentes técnicas
# 3. Identifica cuándo usar cada una

# Ejecutar codificación
df_label, df_onehot, df_target = codificar_variables_categoricas(df)
```

### Preguntas de Reflexión
- ¿Cuáles son las ventajas y desventajas de cada técnica?
- ¿Cuándo usarías Label Encoding vs One-Hot Encoding?
- ¿Qué problemas puede causar Target Encoding?

---

## 📊 Ejercicio 3: Escalado y Normalización (Nivel Intermedio)

### Objetivo
Implementar diferentes técnicas de escalado y normalización de datos.

### Tarea
Aplica StandardScaler, MinMaxScaler y RobustScaler a un dataset con diferentes escalas.

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
import matplotlib.pyplot as plt

# Crear dataset con diferentes escalas
np.random.seed(42)
datos_escalas = {
    'edad': np.random.normal(35, 10, 100),
    'ingresos': np.random.normal(50000, 20000, 100),
    'puntuacion_credito': np.random.normal(700, 100, 100),
    'deuda_total': np.random.normal(15000, 5000, 100)
}

df = pd.DataFrame(datos_escalas)

def escalar_datos(df):
    """
    Aplica diferentes técnicas de escalado.
    """
    print("🔍 Datos originales:")
    print(df.describe())
    
    # 1. StandardScaler (media=0, desviación=1)
    print("\n📏 StandardScaler:")
    scaler_std = StandardScaler()
    df_std = pd.DataFrame(
        scaler_std.fit_transform(df),
        columns=df.columns
    )
    print("Después de StandardScaler:")
    print(df_std.describe())
    
    # 2. MinMaxScaler (0-1)
    print("\n📐 MinMaxScaler:")
    scaler_minmax = MinMaxScaler()
    df_minmax = pd.DataFrame(
        scaler_minmax.fit_transform(df),
        columns=df.columns
    )
    print("Después de MinMaxScaler:")
    print(df_minmax.describe())
    
    # 3. RobustScaler (mediana=0, IQR=1)
    print("\n🛡️ RobustScaler:")
    scaler_robust = RobustScaler()
    df_robust = pd.DataFrame(
        scaler_robust.fit_transform(df),
        columns=df.columns
    )
    print("Después de RobustScaler:")
    print(df_robust.describe())
    
    # Visualización
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Datos originales
    axes[0, 0].boxplot([df[col] for col in df.columns])
    axes[0, 0].set_title('Datos Originales')
    axes[0, 0].set_xticklabels(df.columns, rotation=45)
    
    # StandardScaler
    axes[0, 1].boxplot([df_std[col] for col in df_std.columns])
    axes[0, 1].set_title('StandardScaler')
    axes[0, 1].set_xticklabels(df_std.columns, rotation=45)
    
    # MinMaxScaler
    axes[1, 0].boxplot([df_minmax[col] for col in df_minmax.columns])
    axes[1, 0].set_title('MinMaxScaler')
    axes[1, 0].set_xticklabels(df_minmax.columns, rotation=45)
    
    # RobustScaler
    axes[1, 1].boxplot([df_robust[col] for col in df_robust.columns])
    axes[1, 1].set_title('RobustScaler')
    axes[1, 1].set_xticklabels(df_robust.columns, rotation=45)
    
    plt.tight_layout()
    plt.show()
    
    return df_std, df_minmax, df_robust

# Tu código aquí:
# 1. Ejecuta la función de escalado
# 2. Observa las diferencias en las distribuciones
# 3. Identifica cuándo usar cada técnica

# Ejecutar escalado
df_std, df_minmax, df_robust = escalar_datos(df)
```

### Preguntas de Reflexión
- ¿Qué observas en las distribuciones después del escalado?
- ¿Cuándo usarías StandardScaler vs MinMaxScaler?
- ¿Por qué RobustScaler es útil para datos con outliers?

---

## 🎯 Ejercicio 4: Manejo de Outliers (Nivel Avanzado)

### Objetivo
Implementar técnicas avanzadas para detectar y manejar outliers.

### Tarea
Detecta outliers usando diferentes métodos y aplica estrategias de manejo.

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from scipy import stats

# Crear dataset con outliers
np.random.seed(42)
datos_normales = np.random.normal(100, 15, 100)
outliers = np.random.normal(200, 10, 5)
datos_con_outliers = np.concatenate([datos_normales, outliers])

df = pd.DataFrame({'valor': datos_con_outliers})

def detectar_y_manejar_outliers(df):
    """
    Detecta outliers usando diferentes métodos y aplica estrategias.
    """
    print("🔍 Dataset con outliers:")
    print(f"Media: {df['valor'].mean():.2f}")
    print(f"Mediana: {df['valor'].median():.2f}")
    print(f"Desviación estándar: {df['valor'].std():.2f}")
    
    # 1. Detección por IQR
    print("\n📊 Detección por IQR:")
    Q1 = df['valor'].quantile(0.25)
    Q3 = df['valor'].quantile(0.75)
    IQR = Q3 - Q1
    limite_inferior = Q1 - 1.5 * IQR
    limite_superior = Q3 + 1.5 * IQR
    
    outliers_iqr = df[(df['valor'] < limite_inferior) | (df['valor'] > limite_superior)]
    print(f"Límites: [{limite_inferior:.2f}, {limite_superior:.2f}]")
    print(f"Outliers detectados: {len(outliers_iqr)}")
    
    # 2. Detección por Z-Score
    print("\n📈 Detección por Z-Score:")
    z_scores = np.abs(stats.zscore(df['valor']))
    outliers_zscore = df[z_scores > 3]
    print(f"Outliers detectados (|Z| > 3): {len(outliers_zscore)}")
    
    # 3. Isolation Forest
    print("\n🌲 Isolation Forest:")
    iso_forest = IsolationForest(contamination=0.1, random_state=42)
    outliers_iso = iso_forest.fit_predict(df[['valor']])
    outliers_iso_mask = outliers_iso == -1
    outliers_iso_count = np.sum(outliers_iso_mask)
    print(f"Outliers detectados: {outliers_iso_count}")
    
    # Visualización
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Datos originales
    axes[0, 0].hist(df['valor'], bins=20, alpha=0.7)
    axes[0, 0].set_title('Datos Originales')
    axes[0, 0].axvline(df['valor'].mean(), color='red', linestyle='--', label='Media')
    axes[0, 0].axvline(df['valor'].median(), color='green', linestyle='--', label='Mediana')
    axes[0, 0].legend()
    
    # Outliers IQR
    axes[0, 1].hist(df['valor'], bins=20, alpha=0.7)
    axes[0, 1].scatter(outliers_iqr['valor'], [0]*len(outliers_iqr), color='red', s=100, label='Outliers IQR')
    axes[0, 1].set_title('Outliers por IQR')
    axes[0, 1].legend()
    
    # Outliers Z-Score
    axes[1, 0].hist(df['valor'], bins=20, alpha=0.7)
    axes[1, 0].scatter(outliers_zscore['valor'], [0]*len(outliers_zscore), color='orange', s=100, label='Outliers Z-Score')
    axes[1, 0].set_title('Outliers por Z-Score')
    axes[1, 0].legend()
    
    # Outliers Isolation Forest
    axes[1, 1].hist(df['valor'], bins=20, alpha=0.7)
    axes[1, 1].scatter(df[outliers_iso_mask]['valor'], [0]*outliers_iso_count, color='purple', s=100, label='Outliers Isolation Forest')
    axes[1, 1].set_title('Outliers por Isolation Forest')
    axes[1, 1].legend()
    
    plt.tight_layout()
    plt.show()
    
    # Estrategias de manejo
    print("\n🛠️ Estrategias de manejo:")
    
    # 1. Eliminar outliers
    df_sin_outliers = df[~outliers_iso_mask]
    print(f"1. Eliminar outliers: {len(df_sin_outliers)} filas restantes")
    
    # 2. Winsorizar (reemplazar con percentiles)
    df_winsorized = df.copy()
    df_winsorized['valor'] = np.clip(df['valor'], 
                                   df['valor'].quantile(0.05), 
                                   df['valor'].quantile(0.95))
    print(f"2. Winsorizar: valores entre percentiles 5% y 95%")
    
    # 3. Transformación logarítmica
    df_log = df.copy()
    df_log['valor'] = np.log1p(df['valor'])
    print(f"3. Transformación logarítmica aplicada")
    
    return df_sin_outliers, df_winsorized, df_log

# Tu código aquí:
# 1. Ejecuta la función de detección de outliers
# 2. Compara los diferentes métodos
# 3. Analiza las estrategias de manejo

# Ejecutar detección y manejo
df_sin_outliers, df_winsorized, df_log = detectar_y_manejar_outliers(df)
```

### Preguntas de Reflexión
- ¿Qué método detectó más outliers?
- ¿Cuándo eliminarías outliers vs transformarlos?
- ¿Qué impacto tienen los outliers en los modelos de ML?

---

## 🚀 Ejercicio 5: Pipeline de Preprocesamiento (Nivel Senior)

### Objetivo
Implementar un pipeline completo de preprocesamiento de datos.

### Tarea
Crea un sistema completo que procese datos desde la carga hasta el entrenamiento.

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings('ignore')

class PipelinePreprocesamiento:
    """
    Pipeline completo de preprocesamiento de datos.
    """
    
    def __init__(self):
        self.numeric_features = []
        self.categorical_features = []
        self.preprocessor = None
        self.is_fitted = False
    
    def identificar_tipos_columnas(self, df):
        """
        Identifica automáticamente tipos de columnas.
        """
        self.numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_features = df.select_dtypes(include=['object']).columns.tolist()
        
        print(f"📊 Columnas numéricas: {self.numeric_features}")
        print(f"🏷️ Columnas categóricas: {self.categorical_features}")
    
    def crear_preprocessor(self):
        """
        Crea el preprocessor con transformaciones específicas.
        """
        # Transformaciones para columnas numéricas
        numeric_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='median')),
            ('scaler', StandardScaler())
        ])
        
        # Transformaciones para columnas categóricas
        categorical_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
            ('onehot', OneHotEncoder(handle_unknown='ignore'))
        ])
        
        # Combinar transformaciones
        self.preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_transformer, self.numeric_features),
                ('cat', categorical_transformer, self.categorical_features)
            ]
        )
        
        print("✅ Preprocessor creado exitosamente")
    
    def fit_transform(self, X, y=None):
        """
        Ajusta y transforma los datos.
        """
        if not self.is_fitted:
            self.identificar_tipos_columnas(X)
            self.crear_preprocessor()
        
        X_transformed = self.preprocessor.fit_transform(X)
        self.is_fitted = True
        
        print(f"🔄 Datos transformados: {X_transformed.shape}")
        return X_transformed
    
    def transform(self, X):
        """
        Transforma datos nuevos usando el preprocessor ajustado.
        """
        if not self.is_fitted:
            raise ValueError("El preprocessor debe ser ajustado primero")
        
        X_transformed = self.preprocessor.transform(X)
        print(f"🔄 Datos nuevos transformados: {X_transformed.shape}")
        return X_transformed
    
    def obtener_nombres_columnas(self):
        """
        Obtiene los nombres de las columnas después de la transformación.
        """
        if not self.is_fitted:
            raise ValueError("El preprocessor debe ser ajustado primero")
        
        # Nombres de columnas numéricas
        numeric_names = self.numeric_features.copy()
        
        # Nombres de columnas categóricas (después de OneHot)
        categorical_names = []
        for col in self.categorical_features:
            # Obtener categorías únicas
            categories = self.preprocessor.named_transformers_['cat'].named_steps['onehot'].categories_
            col_idx = self.categorical_features.index(col)
            for cat in categories[col_idx]:
                categorical_names.append(f"{col}_{cat}")
        
        all_names = numeric_names + categorical_names
        print(f"📝 Nombres de columnas finales: {len(all_names)}")
        return all_names

# Crear dataset de ejemplo
np.random.seed(42)
n_samples = 1000

datos_ejemplo = {
    'edad': np.random.normal(35, 10, n_samples),
    'ingresos': np.random.normal(50000, 20000, n_samples),
    'ciudad': np.random.choice(['Madrid', 'Barcelona', 'Valencia', 'Sevilla'], n_samples),
    'tipo_vivienda': np.random.choice(['Casa', 'Apartamento', 'Estudio'], n_samples),
    'puntuacion_credito': np.random.normal(700, 100, n_samples)
}

# Agregar algunos valores faltantes
datos_ejemplo['edad'][np.random.choice(n_samples, 50, replace=False)] = np.nan
datos_ejemplo['ingresos'][np.random.choice(n_samples, 30, replace=False)] = np.nan

df = pd.DataFrame(datos_ejemplo)

# Tu código aquí:
# 1. Crea una instancia del pipeline
# 2. Divide los datos en entrenamiento y prueba
# 3. Ajusta y transforma los datos de entrenamiento
# 4. Transforma los datos de prueba
# 5. Analiza los resultados

# Crear pipeline
pipeline = PipelinePreprocesamiento()

# Dividir datos
X_train, X_test = train_test_split(df, test_size=0.2, random_state=42)

print("🔍 Datos de entrenamiento:")
print(X_train.head())
print(f"\n📊 Información del dataset:")
print(X_train.info())

# Ajustar y transformar datos de entrenamiento
print("\n🚀 Procesando datos de entrenamiento...")
X_train_transformed = pipeline.fit_transform(X_train)

# Transformar datos de prueba
print("\n🔄 Procesando datos de prueba...")
X_test_transformed = pipeline.transform(X_test)

# Obtener nombres de columnas
column_names = pipeline.obtener_nombres_columnas()

# Crear DataFrames con nombres de columnas
X_train_df = pd.DataFrame(X_train_transformed, columns=column_names)
X_test_df = pd.DataFrame(X_test_transformed, columns=column_names)

print(f"\n✅ Pipeline completado exitosamente!")
print(f"📊 Datos de entrenamiento transformados: {X_train_df.shape}")
print(f"📊 Datos de prueba transformados: {X_test_df.shape}")

# Mostrar estadísticas
print(f"\n📈 Estadísticas de datos transformados:")
print(X_train_df.describe())
```

### Preguntas de Reflexión
- ¿Qué ventajas tiene usar un pipeline estructurado?
- ¿Cómo maneja automáticamente los diferentes tipos de datos?
- ¿Qué pasos adicionales podrías agregar al pipeline?

---

## 🌟 Ejercicio 6: Optimización de Pipeline (Nivel Senior)

### Objetivo
Implementar técnicas avanzadas de optimización y validación del pipeline.

### Tarea
Optimiza el pipeline usando validación cruzada y búsqueda de hiperparámetros.

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import time

class PipelineOptimizado:
    """
    Pipeline optimizado con validación cruzada y búsqueda de hiperparámetros.
    """
    
    def __init__(self):
        self.best_pipeline = None
        self.best_score = 0
        self.best_params = None
    
    def crear_pipeline_base(self, scaler='standard', imputer='median'):
        """
        Crea un pipeline base con parámetros configurables.
        """
        # Escaladores disponibles
        scalers = {
            'standard': StandardScaler(),
            'minmax': MinMaxScaler(),
            'robust': RobustScaler()
        }
        
        # Estrategias de imputación
        imputers = {
            'median': SimpleImputer(strategy='median'),
            'mean': SimpleImputer(strategy='mean'),
            'most_frequent': SimpleImputer(strategy='most_frequent')
        }
        
        # Pipeline para columnas numéricas
        numeric_transformer = Pipeline(steps=[
            ('imputer', imputers[imputer]),
            ('scaler', scalers[scaler])
        ])
        
        # Pipeline para columnas categóricas
        categorical_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
            ('onehot', OneHotEncoder(handle_unknown='ignore'))
        ])
        
        # Combinar transformaciones
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_transformer, ['edad', 'ingresos', 'puntuacion_credito']),
                ('cat', categorical_transformer, ['ciudad', 'tipo_vivienda'])
            ]
        )
        
        # Pipeline completo con modelo
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('classifier', RandomForestClassifier(random_state=42))
        ])
        
        return pipeline
    
    def optimizar_pipeline(self, X, y):
        """
        Optimiza el pipeline usando Grid Search.
        """
        print("🔍 Optimizando pipeline...")
        
        # Definir espacio de búsqueda
        param_grid = {
            'preprocessor__num__scaler': [StandardScaler(), MinMaxScaler(), RobustScaler()],
            'preprocessor__num__imputer__strategy': ['median', 'mean', 'most_frequent'],
            'classifier__n_estimators': [50, 100, 200],
            'classifier__max_depth': [10, 20, None],
            'classifier__min_samples_split': [2, 5, 10]
        }
        
        # Crear pipeline base
        pipeline = self.crear_pipeline_base()
        
        # Grid Search
        inicio = time.time()
        grid_search = GridSearchCV(
            pipeline, param_grid, cv=5, scoring='accuracy', n_jobs=-1
        )
        grid_search.fit(X, y)
        tiempo = time.time() - inicio
        
        # Resultados
        self.best_pipeline = grid_search.best_estimator_
        self.best_score = grid_search.best_score_
        self.best_params = grid_search.best_params_
        
        print(f"⏱️ Tiempo de optimización: {tiempo:.2f} segundos")
        print(f"🎯 Mejor puntuación: {self.best_score:.4f}")
        print(f"🔧 Mejores parámetros: {self.best_params}")
        
        return self.best_pipeline
    
    def evaluar_pipeline(self, X, y):
        """
        Evalúa el pipeline usando validación cruzada.
        """
        if self.best_pipeline is None:
            raise ValueError("El pipeline debe ser optimizado primero")
        
        print("📊 Evaluando pipeline...")
        
        # Validación cruzada
        cv_scores = cross_val_score(self.best_pipeline, X, y, cv=5, scoring='accuracy')
        
        print(f"📈 Puntuaciones de validación cruzada: {cv_scores}")
        print(f"📊 Puntuación media: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        return cv_scores
    
    def comparar_pipelines(self, X, y):
        """
        Compara diferentes configuraciones de pipeline.
        """
        print("🔄 Comparando diferentes pipelines...")
        
        configuraciones = [
            {'scaler': 'standard', 'imputer': 'median'},
            {'scaler': 'minmax', 'imputer': 'mean'},
            {'scaler': 'robust', 'imputer': 'median'}
        ]
        
        resultados = []
        
        for config in configuraciones:
            print(f"\n🔧 Probando configuración: {config}")
            
            pipeline = self.crear_pipeline_base(**config)
            scores = cross_val_score(pipeline, X, y, cv=5, scoring='accuracy')
            
            resultado = {
                'configuracion': config,
                'puntuacion_media': scores.mean(),
                'puntuacion_std': scores.std()
            }
            resultados.append(resultado)
            
            print(f"📊 Puntuación: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
        
        # Encontrar mejor configuración
        mejor_resultado = max(resultados, key=lambda x: x['puntuacion_media'])
        print(f"\n🏆 Mejor configuración: {mejor_resultado['configuracion']}")
        print(f"🎯 Mejor puntuación: {mejor_resultado['puntuacion_media']:.4f}")
        
        return resultados

# Crear dataset de ejemplo
np.random.seed(42)
n_samples = 1000

datos_ejemplo = {
    'edad': np.random.normal(35, 10, n_samples),
    'ingresos': np.random.normal(50000, 20000, n_samples),
    'ciudad': np.random.choice(['Madrid', 'Barcelona', 'Valencia', 'Sevilla'], n_samples),
    'tipo_vivienda': np.random.choice(['Casa', 'Apartamento', 'Estudio'], n_samples),
    'puntuacion_credito': np.random.normal(700, 100, n_samples)
}

# Crear variable objetivo (aprobación de préstamo)
df = pd.DataFrame(datos_ejemplo)
df['aprobado'] = ((df['ingresos'] > 45000) & (df['puntuacion_credito'] > 650)).astype(int)

# Agregar algunos valores faltantes
df['edad'][np.random.choice(n_samples, 50, replace=False)] = np.nan
df['ingresos'][np.random.choice(n_samples, 30, replace=False)] = np.nan

# Separar características y objetivo
X = df.drop('aprobado', axis=1)
y = df['aprobado']

# Tu código aquí:
# 1. Crea una instancia del pipeline optimizado
# 2. Optimiza el pipeline
# 3. Evalúa el rendimiento
# 4. Compara diferentes configuraciones

# Crear pipeline optimizado
pipeline_opt = PipelineOptimizado()

# Optimizar pipeline
best_pipeline = pipeline_opt.optimizar_pipeline(X, y)

# Evaluar pipeline
cv_scores = pipeline_opt.evaluar_pipeline(X, y)

# Comparar configuraciones
resultados = pipeline_opt.comparar_pipelines(X, y)
```

### Preguntas de Reflexión
- ¿Qué configuración obtuvo mejor rendimiento?
- ¿Cómo afecta la elección del escalador al rendimiento?
- ¿Qué estrategias de imputación funcionaron mejor?

---

## 🎉 ¡Felicidades!

Has completado todos los ejercicios de **Clase 3: Preprocesamiento de Datos**. 

### 📋 Resumen de lo Aprendido:
- ✅ **Limpieza básica** de datos (duplicados, valores faltantes)
- ✅ **Codificación** de variables categóricas
- ✅ **Escalado y normalización** de datos
- ✅ **Detección y manejo** de outliers
- ✅ **Pipelines completos** de preprocesamiento
- ✅ **Optimización** de pipelines con validación cruzada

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

¡Sigue así! Estás construyendo una base sólida en preprocesamiento de datos. 🎯
