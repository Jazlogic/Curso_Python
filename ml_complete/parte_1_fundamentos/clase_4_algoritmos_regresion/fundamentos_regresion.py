# Fundamentos de Regresión
# Clase 4: Algoritmos de Regresión
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa los fundamentos de la regresión desde cero,
incluyendo conceptos básicos, tipos de problemas y preparación de datos.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum
from abc import ABC, abstractmethod
import copy

class TipoRegresion(Enum):
    """Tipos de problemas de regresión"""
    LINEAL_SIMPLE = "lineal_simple"
    LINEAL_MULTIPLE = "lineal_multiple"
    POLINOMIAL = "polinomial"
    LOGISTICA = "logistica"
    RIDGE = "ridge"
    LASSO = "lasso"
    ELASTIC_NET = "elastic_net"

class SupuestoRegresion(Enum):
    """Supuestos básicos de la regresión lineal"""
    LINEALIDAD = "linealidad"
    INDEPENDENCIA = "independencia"
    HOMOCEDASTICIDAD = "homocedasticidad"
    NORMALIDAD = "normalidad"
    MULTICOLINEALIDAD = "multicolinealidad"

@dataclass
class ProblemaRegresion:
    """Estructura para describir un problema de regresión"""
    nombre: str
    tipo: TipoRegresion
    variables_independientes: List[str]
    variable_dependiente: str
    descripcion: str
    metrica_objetivo: str
    supuestos: List[SupuestoRegresion]

class ConceptosRegresion:
    """Clase que explica los conceptos fundamentales de regresión"""
    
    @staticmethod
    def explicar_regresion() -> str:
        """Explica qué es la regresión"""
        return """
        REGRESIÓN EN MACHINE LEARNING:
        
        La regresión es una técnica de Machine Learning que predice valores continuos
        basándose en la relación entre variables independientes (features) y una 
        variable dependiente (target).
        
        OBJETIVO: Encontrar la función f(x) que mejor prediga y:
        y = f(x₁, x₂, ..., xₙ) + ε
        
        Donde:
        - y: Variable dependiente (target)
        - x₁, x₂, ..., xₙ: Variables independientes (features)
        - f(x): Función de predicción
        - ε: Error o residuo
        """
    
    @staticmethod
    def explicar_tipos_regresion() -> Dict[str, str]:
        """Explica los diferentes tipos de regresión"""
        return {
            "LINEAL_SIMPLE": """
            REGRESIÓN LINEAL SIMPLE:
            - Una variable independiente (x) y una dependiente (y)
            - Ecuación: y = β₀ + β₁x + ε
            - Relación lineal directa entre variables
            - Ejemplo: Precio vs. Tamaño de vivienda
            """,
            
            "LINEAL_MULTIPLE": """
            REGRESIÓN LINEAL MÚLTIPLE:
            - Múltiples variables independientes
            - Ecuación: y = β₀ + β₁x₁ + β₂x₂ + ... + βₙxₙ + ε
            - Considera interacciones entre variables
            - Ejemplo: Precio vs. Tamaño + Habitaciones + Ubicación
            """,
            
            "POLINOMIAL": """
            REGRESIÓN POLINOMIAL:
            - Relaciones no lineales entre variables
            - Ecuación: y = β₀ + β₁x + β₂x² + β₃x³ + ... + ε
            - Captura patrones curvilíneos
            - Ejemplo: Ventas vs. Tiempo (tendencias estacionales)
            """,
            
            "LOGISTICA": """
            REGRESIÓN LOGÍSTICA:
            - Predice probabilidades (0-1)
            - Usa función sigmoidea: P(y=1) = 1/(1 + e^(-z))
            - Para clasificación binaria
            - Ejemplo: Probabilidad de compra vs. Características del cliente
            """,
            
            "REGULARIZADA": """
            REGRESIÓN REGULARIZADA:
            - Ridge (L2): Penaliza coeficientes grandes
            - Lasso (L1): Promueve coeficientes cero (selección de features)
            - Elastic Net: Combina L1 y L2
            - Previene overfitting
            """
        }
    
    @staticmethod
    def explicar_supuestos() -> Dict[str, str]:
        """Explica los supuestos de la regresión lineal"""
        return {
            "LINEALIDAD": """
            LINEALIDAD:
            - La relación entre variables independientes y dependiente es lineal
            - Los coeficientes β son constantes
            - Se puede verificar con gráficos de residuos vs. valores predichos
            """,
            
            "INDEPENDENCIA": """
            INDEPENDENCIA:
            - Los residuos son independientes entre sí
            - No hay autocorrelación en series temporales
            - Importante para inferencia estadística
            """,
            
            "HOMOCEDASTICIDAD": """
            HOMOCEDASTICIDAD:
            - La varianza de los residuos es constante
            - Los residuos no aumentan/disminuyen con los valores predichos
            - Se verifica con gráficos de residuos vs. valores predichos
            """,
            
            "NORMALIDAD": """
            NORMALIDAD:
            - Los residuos siguen una distribución normal
            - Importante para intervalos de confianza y pruebas de hipótesis
            - Se verifica con histogramas o gráficos Q-Q
            """,
            
            "MULTICOLINEALIDAD": """
            MULTICOLINEALIDAD:
            - Las variables independientes no están altamente correlacionadas
            - Puede causar inestabilidad en los coeficientes
            - Se detecta con factores de inflación de varianza (VIF)
            """
        }

class PreparadorDatosRegresion:
    """Clase para preparar datos para algoritmos de regresión"""
    
    def __init__(self):
        self.estadisticas_features = {}
        self.estadisticas_target = {}
    
    def analizar_datos(self, X: List[List[float]], y: List[float]) -> Dict[str, Any]:
        """Analiza las características de los datos de entrada"""
        if not X or not y:
            raise ValueError("Los datos X e y no pueden estar vacíos")
        
        n_samples = len(X)
        n_features = len(X[0]) if X else 0
        
        # Estadísticas del target
        self.estadisticas_target = {
            'media': sum(y) / len(y),
            'mediana': sorted(y)[len(y)//2],
            'min': min(y),
            'max': max(y),
            'rango': max(y) - min(y),
            'varianza': sum((yi - sum(y)/len(y))**2 for yi in y) / len(y),
            'desv_std': math.sqrt(sum((yi - sum(y)/len(y))**2 for yi in y) / len(y)
        }
        
        # Estadísticas de cada feature
        for j in range(n_features):
            feature_values = [X[i][j] for i in range(n_samples)]
            self.estadisticas_features[f'feature_{j}'] = {
                'media': sum(feature_values) / len(feature_values),
                'mediana': sorted(feature_values)[len(feature_values)//2],
                'min': min(feature_values),
                'max': max(feature_values),
                'rango': max(feature_values) - min(feature_values),
                'varianza': sum((xi - sum(feature_values)/len(feature_values))**2 for xi in feature_values) / len(feature_values),
                'desv_std': math.sqrt(sum((xi - sum(feature_values)/len(feature_values))**2 for xi in feature_values) / len(feature_values)
            }
        
        return {
            'n_samples': n_samples,
            'n_features': n_features,
            'estadisticas_target': self.estadisticas_target,
            'estadisticas_features': self.estadisticas_features
        }
    
    def normalizar_features(self, X: List[List[float]], metodo: str = 'zscore') -> List[List[float]]:
        """Normaliza las features usando diferentes métodos"""
        if not X:
            return X
        
        n_samples = len(X)
        n_features = len(X[0])
        X_normalizado = []
        
        for i in range(n_samples):
            fila_normalizada = []
            for j in range(n_features):
                if metodo == 'zscore':
                    # Normalización Z-score: (x - μ) / σ
                    media = self.estadisticas_features[f'feature_{j}']['media']
                    desv_std = self.estadisticas_features[f'feature_{j}']['desv_std']
                    if desv_std > 0:
                        valor_normalizado = (X[i][j] - media) / desv_std
                    else:
                        valor_normalizado = 0
                
                elif metodo == 'minmax':
                    # Normalización Min-Max: (x - min) / (max - min)
                    min_val = self.estadisticas_features[f'feature_{j}']['min']
                    max_val = self.estadisticas_features[f'feature_{j}']['max']
                    rango = max_val - min_val
                    if rango > 0:
                        valor_normalizado = (X[i][j] - min_val) / rango
                    else:
                        valor_normalizado = 0
                
                else:
                    valor_normalizado = X[i][j]
                
                fila_normalizada.append(valor_normalizado)
            X_normalizado.append(fila_normalizada)
        
        return X_normalizado
    
    def detectar_outliers(self, X: List[List[float]], y: List[float], 
                         metodo: str = 'iqr', umbral: float = 1.5) -> Dict[str, List[int]]:
        """Detecta outliers en features y target"""
        outliers = {'features': [], 'target': []}
        
        # Detectar outliers en target
        if metodo == 'iqr':
            y_sorted = sorted(y)
            q1 = y_sorted[len(y)//4]
            q3 = y_sorted[3*len(y)//4]
            iqr = q3 - q1
            lower_bound = q1 - umbral * iqr
            upper_bound = q3 + umbral * iqr
            
            for i, yi in enumerate(y):
                if yi < lower_bound or yi > upper_bound:
                    outliers['target'].append(i)
        
        # Detectar outliers en features
        for j in range(len(X[0])):
            feature_values = [X[i][j] for i in range(len(X))]
            feature_sorted = sorted(feature_values)
            q1 = feature_sorted[len(feature_sorted)//4]
            q3 = feature_sorted[3*len(feature_sorted)//4]
            iqr = q3 - q1
            lower_bound = q1 - umbral * iqr
            upper_bound = q3 + umbral * iqr
            
            for i, xi in enumerate(feature_values):
                if xi < lower_bound or xi > upper_bound:
                    outliers['features'].append((i, j))
        
        return outliers
    
    def dividir_train_test(self, X: List[List[float]], y: List[float], 
                          test_size: float = 0.2, random_state: Optional[int] = None) -> Tuple:
        """Divide los datos en conjuntos de entrenamiento y prueba"""
        if random_state is not None:
            random.seed(random_state)
        
        n_samples = len(X)
        n_test = int(n_samples * test_size)
        n_train = n_samples - n_test
        
        # Crear índices aleatorios
        indices = list(range(n_samples))
        random.shuffle(indices)
        
        # Dividir índices
        train_indices = indices[:n_train]
        test_indices = indices[n_train:]
        
        # Crear conjuntos
        X_train = [X[i] for i in train_indices]
        y_train = [y[i] for i in train_indices]
        X_test = [X[i] for i in test_indices]
        y_test = [y[i] for i in test_indices]
        
        return X_train, X_test, y_train, y_test

class ValidadorDatosRegresion:
    """Clase para validar la calidad de los datos para regresión"""
    
    @staticmethod
    def verificar_dimensiones(X: List[List[float]], y: List[float]) -> bool:
        """Verifica que las dimensiones de X e y sean compatibles"""
        if not X or not y:
            return False
        
        if len(X) != len(y):
            return False
        
        # Verificar que todas las filas tengan el mismo número de features
        n_features = len(X[0])
        for fila in X:
            if len(fila) != n_features:
                return False
        
        return True
    
    @staticmethod
    def verificar_tipos_datos(X: List[List[float]], y: List[float]) -> bool:
        """Verifica que todos los datos sean numéricos"""
        try:
            # Verificar X
            for fila in X:
                for valor in fila:
                    float(valor)
            
            # Verificar y
            for valor in y:
                float(valor)
            
            return True
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def verificar_valores_faltantes(X: List[List[float]], y: List[float]) -> bool:
        """Verifica si hay valores faltantes (None, NaN, etc.)"""
        # Verificar X
        for fila in X:
            for valor in fila:
                if valor is None or (isinstance(valor, float) and math.isnan(valor)):
                    return False
        
        # Verificar y
        for valor in y:
            if valor is None or (isinstance(valor, float) and math.isnan(valor)):
                return False
        
        return True

# Ejemplos de uso y demostración
if __name__ == "__main__":
    print("=== FUNDAMENTOS DE REGRESIÓN ===\n")
    
    # 1. Explicar conceptos básicos
    conceptos = ConceptosRegresion()
    print(conceptos.explicar_regresion())
    
    # 2. Explicar tipos de regresión
    tipos = conceptos.explicar_tipos_regresion()
    for tipo, explicacion in tipos.items():
        print(f"\n{tipo}:")
        print(explicacion)
    
    # 3. Explicar supuestos
    supuestos = conceptos.explicar_supuestos()
    for supuesto, explicacion in supuestos.items():
        print(f"\n{supuesto}:")
        print(explicacion)
    
    # 4. Ejemplo de preparación de datos
    print("\n=== EJEMPLO DE PREPARACIÓN DE DATOS ===")
    
    # Datos de ejemplo: precio de viviendas
    X_ejemplo = [
        [100, 2, 1],  # [tamaño_m2, habitaciones, baños]
        [150, 3, 2],
        [200, 4, 2],
        [120, 2, 1],
        [180, 3, 2]
    ]
    
    y_ejemplo = [150000, 250000, 350000, 180000, 300000]  # Precios
    
    # Preparar datos
    preparador = PreparadorDatosRegresion()
    analisis = preparador.analizar_datos(X_ejemplo, y_ejemplo)
    
    print(f"Número de muestras: {analisis['n_samples']}")
    print(f"Número de features: {analisis['n_features']}")
    print(f"Estadísticas del target (precio):")
    for key, value in analisis['estadisticas_target'].items():
        print(f"  {key}: {value:.2f}")
    
    # Normalizar features
    X_normalizado = preparador.normalizar_features(X_ejemplo, 'zscore')
    print(f"\nFeatures normalizadas (Z-score):")
    for i, fila in enumerate(X_normalizado):
        print(f"  Muestra {i+1}: {[f'{x:.3f}' for x in fila]}")
    
    # Detectar outliers
    outliers = preparador.detectar_outliers(X_ejemplo, y_ejemplo)
    print(f"\nOutliers detectados:")
    print(f"  En target: {outliers['target']}")
    print(f"  En features: {outliers['features']}")
    
    # Dividir en train/test
    X_train, X_test, y_train, y_test = preparador.dividir_train_test(
        X_ejemplo, y_ejemplo, test_size=0.4, random_state=42
    )
    
    print(f"\nDivisión Train/Test:")
    print(f"  Train: {len(X_train)} muestras")
    print(f"  Test: {len(X_test)} muestras")
    
    # Validar datos
    validador = ValidadorDatosRegresion()
    print(f"\nValidación de datos:")
    print(f"  Dimensiones compatibles: {validador.verificar_dimensiones(X_ejemplo, y_ejemplo)}")
    print(f"  Tipos de datos válidos: {validador.verificar_tipos_datos(X_ejemplo, y_ejemplo)}")
    print(f"  Sin valores faltantes: {validador.verificar_valores_faltantes(X_ejemplo, y_ejemplo)}")
    
    print("\n=== FINALIZADO ===")

