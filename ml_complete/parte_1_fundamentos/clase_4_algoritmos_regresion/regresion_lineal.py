# Regresión Lineal desde Cero
# Clase 4: Algoritmos de Regresión
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa la regresión lineal desde cero, incluyendo:
- Regresión lineal simple
- Regresión lineal múltiple
- Gradiente descendente
- Ecuación normal
- Predicciones y evaluación
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
import copy

@dataclass
class ResultadoRegresion:
    """Resultado de un modelo de regresión"""
    coeficientes: List[float]
    intercepto: float
    r2: float
    mse: float
    mae: float
    rmse: float
    residuos: List[float]
    predicciones: List[float]

class RegresionLinealSimple:
    """Implementación de regresión lineal simple desde cero"""
    
    def __init__(self, learning_rate: float = 0.01, max_iter: int = 1000, 
                 tolerance: float = 1e-6, random_state: Optional[int] = None):
        """
        Inicializa el modelo de regresión lineal simple
        
        Args:
            learning_rate: Tasa de aprendizaje para gradiente descendente
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            random_state: Semilla para reproducibilidad
        """
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tolerance = tolerance
        self.random_state = random_state
        
        # Parámetros del modelo
        self.intercepto = 0.0  # β₀
        self.pendiente = 0.0   # β₁
        
        # Historial de entrenamiento
        self.historial_costo = []
        self.historial_parametros = []
        
        if random_state is not None:
            random.seed(random_state)
    
    def _inicializar_parametros(self):
        """Inicializa los parámetros del modelo"""
        self.intercepto = random.uniform(-1, 1)
        self.pendiente = random.uniform(-1, 1)
    
    def _calcular_prediccion(self, X: List[float]) -> List[float]:
        """
        Calcula las predicciones: ŷ = β₀ + β₁x
        
        Args:
            X: Lista de valores de la variable independiente
            
        Returns:
            Lista de predicciones
        """
        return [self.intercepto + self.pendiente * x for x in X]
    
    def _calcular_costo(self, X: List[float], y: List[float]) -> float:
        """
        Calcula el costo (MSE): J(β₀, β₁) = (1/n) * Σ(y - ŷ)²
        
        Args:
            X: Variables independientes
            y: Variables dependientes (valores reales)
            
        Returns:
            Valor del costo (MSE)
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        
        # Calcular suma de errores cuadrados
        suma_errores = sum((y[i] - predicciones[i])**2 for i in range(n))
        
        # Retornar MSE
        return suma_errores / n
    
    def _calcular_gradientes(self, X: List[float], y: List[float]) -> Tuple[float, float]:
        """
        Calcula los gradientes del costo respecto a los parámetros
        
        Args:
            X: Variables independientes
            y: Variables dependientes
            
        Returns:
            Tupla con gradientes (∂J/∂β₀, ∂J/∂β₁)
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        
        # Gradiente del intercepto: ∂J/∂β₀ = (-2/n) * Σ(y - ŷ)
        gradiente_intercepto = (-2/n) * sum(y[i] - predicciones[i] for i in range(n))
        
        # Gradiente de la pendiente: ∂J/∂β₁ = (-2/n) * Σ(x * (y - ŷ))
        gradiente_pendiente = (-2/n) * sum(X[i] * (y[i] - predicciones[i]) for i in range(n))
        
        return gradiente_intercepto, gradiente_pendiente
    
    def _actualizar_parametros(self, grad_intercepto: float, grad_pendiente: float):
        """
        Actualiza los parámetros usando gradiente descendente
        
        Args:
            grad_intercepto: Gradiente del intercepto
            grad_pendiente: Gradiente de la pendiente
        """
        # Actualizar intercepto: β₀ = β₀ - α * ∂J/∂β₀
        self.intercepto -= self.learning_rate * grad_intercepto
        
        # Actualizar pendiente: β₁ = β₁ - α * ∂J/∂β₁
        self.pendiente -= self.learning_rate * grad_pendiente
    
    def entrenar_gradiente_descendente(self, X: List[float], y: List[float]) -> Dict[str, Any]:
        """
        Entrena el modelo usando gradiente descendente
        
        Args:
            X: Variables independientes
            y: Variables dependientes
            
        Returns:
            Diccionario con información del entrenamiento
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        # Inicializar parámetros
        self._inicializar_parametros()
        
        # Entrenamiento
        for iteracion in range(self.max_iter):
            # Calcular costo actual
            costo_actual = self._calcular_costo(X, y)
            self.historial_costo.append(costo_actual)
            
            # Guardar parámetros actuales
            self.historial_parametros.append({
                'intercepto': self.intercepto,
                'pendiente': self.pendiente
            })
            
            # Calcular gradientes
            grad_intercepto, grad_pendiente = self._calcular_gradientes(X, y)
            
            # Actualizar parámetros
            self._actualizar_parametros(grad_intercepto, grad_pendiente)
            
            # Verificar convergencia
            if iteracion > 0:
                cambio_costo = abs(self.historial_costo[-1] - self.historial_costo[-2])
                if cambio_costo < self.tolerance:
                    break
        
        return {
            'iteraciones': len(self.historial_costo),
            'costo_final': self.historial_costo[-1],
            'convergio': len(self.historial_costo) < self.max_iter,
            'parametros_finales': {
                'intercepto': self.intercepto,
                'pendiente': self.pendiente
            }
        }
    
    def entrenar_ecuacion_normal(self, X: List[float], y: List[float]) -> Dict[str, Any]:
        """
        Entrena el modelo usando la ecuación normal (solución exacta)
        
        Args:
            X: Variables independientes
            y: Variables dependientes
            
        Returns:
            Diccionario con información del entrenamiento
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        n = len(X)
        
        # Calcular medias
        media_x = sum(X) / n
        media_y = sum(y) / n
        
        # Calcular pendiente: β₁ = Σ((x - x̄)(y - ȳ)) / Σ((x - x̄)²)
        numerador = sum((X[i] - media_x) * (y[i] - media_y) for i in range(n))
        denominador = sum((X[i] - media_x)**2 for i in range(n))
        
        if denominador == 0:
            raise ValueError("Denominador es cero, no se puede calcular la pendiente")
        
        self.pendiente = numerador / denominador
        
        # Calcular intercepto: β₀ = ȳ - β₁x̄
        self.intercepto = media_y - self.pendiente * media_x
        
        return {
            'metodo': 'ecuacion_normal',
            'parametros': {
                'intercepto': self.intercepto,
                'pendiente': self.pendiente
            }
        }
    
    def predecir(self, X: Union[float, List[float]]) -> Union[float, List[float]:
        """
        Realiza predicciones usando el modelo entrenado
        
        Args:
            X: Valor o lista de valores para predecir
            
        Returns:
            Predicción o lista de predicciones
        """
        if isinstance(X, (int, float)):
            return self.intercepto + self.pendiente * X
        else:
            return [self.intercepto + self.pendiente * x for x in X]
    
    def evaluar(self, X: List[float], y: List[float]) -> ResultadoRegresion:
        """
        Evalúa el modelo en un conjunto de datos
        
        Args:
            X: Variables independientes
            y: Variables dependientes (valores reales)
            
        Returns:
            ResultadoRegresion con métricas de evaluación
        """
        predicciones = self.predecir(X)
        residuos = [y[i] - predicciones[i] for i in range(len(y))]
        
        # Calcular métricas
        n = len(y)
        
        # MSE (Mean Squared Error)
        mse = sum(residuos[i]**2 for i in range(n)) / n
        
        # MAE (Mean Absolute Error)
        mae = sum(abs(residuos[i]) for i in range(n)) / n
        
        # RMSE (Root Mean Squared Error)
        rmse = math.sqrt(mse)
        
        # R² (Coeficiente de determinación)
        media_y = sum(y) / n
        ss_tot = sum((y[i] - media_y)**2 for i in range(n))  # Suma total de cuadrados
        ss_res = sum(residuos[i]**2 for i in range(n))        # Suma de residuos cuadrados
        
        if ss_tot == 0:
            r2 = 1.0  # Si no hay variación en y, R² = 1
        else:
            r2 = 1 - (ss_res / ss_tot)
        
        return ResultadoRegresion(
            coeficientes=[self.pendiente],
            intercepto=self.intercepto,
            r2=r2,
            mse=mse,
            mae=mae,
            rmse=rmse,
            residuos=residuos,
            predicciones=predicciones
        )

class RegresionLinealMultiple:
    """Implementación de regresión lineal múltiple desde cero"""
    
    def __init__(self, learning_rate: float = 0.01, max_iter: int = 1000,
                 tolerance: float = 1e-6, random_state: Optional[int] = None):
        """
        Inicializa el modelo de regresión lineal múltiple
        
        Args:
            learning_rate: Tasa de aprendizaje
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            random_state: Semilla para reproducibilidad
        """
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tolerance = tolerance
        self.random_state = random_state
        
        # Parámetros del modelo
        self.intercepto = 0.0
        self.coeficientes = []
        
        # Historial de entrenamiento
        self.historial_costo = []
        
        if random_state is not None:
            random.seed(random_state)
    
    def _inicializar_parametros(self, n_features: int):
        """Inicializa los parámetros del modelo"""
        self.intercepto = random.uniform(-1, 1)
        self.coeficientes = [random.uniform(-1, 1) for _ in range(n_features)]
    
    def _calcular_prediccion(self, X: List[List[float]]) -> List[float]:
        """
        Calcula las predicciones: ŷ = β₀ + β₁x₁ + β₂x₂ + ... + βₙxₙ
        
        Args:
            X: Matriz de features (cada fila es una muestra)
            
        Returns:
            Lista de predicciones
        """
        predicciones = []
        for muestra in X:
            # Calcular ŷ = β₀ + Σ(βᵢ * xᵢ)
            prediccion = self.intercepto
            for i, feature in enumerate(muestra):
                prediccion += self.coeficientes[i] * feature
            predicciones.append(prediccion)
        
        return predicciones
    
    def _calcular_costo(self, X: List[List[float]], y: List[float]) -> float:
        """
        Calcula el costo (MSE)
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            Valor del costo (MSE)
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        
        suma_errores = sum((y[i] - predicciones[i])**2 for i in range(n))
        return suma_errores / n
    
    def _calcular_gradientes(self, X: List[List[float]], y: List[float]) -> Tuple[float, List[float]]:
        """
        Calcula los gradientes del costo respecto a todos los parámetros
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            Tupla con gradientes (∂J/∂β₀, [∂J/∂β₁, ∂J/∂β₂, ...])
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        n_features = len(X[0])
        
        # Gradiente del intercepto: ∂J/∂β₀ = (-2/n) * Σ(y - ŷ)
        gradiente_intercepto = (-2/n) * sum(y[i] - predicciones[i] for i in range(n))
        
        # Gradientes de los coeficientes: ∂J/∂βᵢ = (-2/n) * Σ(xᵢ * (y - ŷ))
        gradientes_coeficientes = []
        for j in range(n_features):
            gradiente = (-2/n) * sum(X[i][j] * (y[i] - predicciones[i]) for i in range(n))
            gradientes_coeficientes.append(gradiente)
        
        return gradiente_intercepto, gradientes_coeficientes
    
    def _actualizar_parametros(self, grad_intercepto: float, grad_coeficientes: List[float]):
        """
        Actualiza todos los parámetros usando gradiente descendente
        
        Args:
            grad_intercepto: Gradiente del intercepto
            grad_coeficientes: Lista de gradientes de los coeficientes
        """
        # Actualizar intercepto
        self.intercepto -= self.learning_rate * grad_intercepto
        
        # Actualizar coeficientes
        for i, gradiente in enumerate(grad_coeficientes):
            self.coeficientes[i] -= self.learning_rate * gradiente
    
    def entrenar(self, X: List[List[float]], y: List[float]) -> Dict[str, Any]:
        """
        Entrena el modelo usando gradiente descendente
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            Diccionario con información del entrenamiento
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        if not X:
            raise ValueError("X no puede estar vacío")
        
        n_features = len(X[0])
        
        # Verificar que todas las filas tengan el mismo número de features
        for fila in X:
            if len(fila) != n_features:
                raise ValueError("Todas las filas de X deben tener la misma longitud")
        
        # Inicializar parámetros
        self._inicializar_parametros(n_features)
        
        # Entrenamiento
        for iteracion in range(self.max_iter):
            # Calcular costo actual
            costo_actual = self._calcular_costo(X, y)
            self.historial_costo.append(costo_actual)
            
            # Calcular gradientes
            grad_intercepto, grad_coeficientes = self._calcular_gradientes(X, y)
            
            # Actualizar parámetros
            self._actualizar_parametros(grad_intercepto, grad_coeficientes)
            
            # Verificar convergencia
            if iteracion > 0:
                cambio_costo = abs(self.historial_costo[-1] - self.historial_costo[-2])
                if cambio_costo < self.tolerance:
                    break
        
        return {
            'iteraciones': len(self.historial_costo),
            'costo_final': self.historial_costo[-1],
            'convergio': len(self.historial_costo) < self.max_iter,
            'parametros_finales': {
                'intercepto': self.intercepto,
                'coeficientes': self.coeficientes.copy()
            }
        }
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[float, List[float]]:
        """
        Realiza predicciones usando el modelo entrenado
        
        Args:
            X: Una muestra o matriz de muestras
            
        Returns:
            Predicción o lista de predicciones
        """
        # Si es una sola muestra
        if not isinstance(X[0], list):
            X = [X]
        
        return self._calcular_prediccion(X)
    
    def evaluar(self, X: List[List[float]], y: List[float]) -> ResultadoRegresion:
        """
        Evalúa el modelo en un conjunto de datos
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            ResultadoRegresion con métricas de evaluación
        """
        predicciones = self.predecir(X)
        residuos = [y[i] - predicciones[i] for i in range(len(y))]
        
        # Calcular métricas
        n = len(y)
        
        # MSE
        mse = sum(residuos[i]**2 for i in range(n)) / n
        
        # MAE
        mae = sum(abs(residuos[i]) for i in range(n)) / n
        
        # RMSE
        rmse = math.sqrt(mse)
        
        # R²
        media_y = sum(y) / n
        ss_tot = sum((y[i] - media_y)**2 for i in range(n))
        ss_res = sum(residuos[i]**2 for i in range(n))
        
        if ss_tot == 0:
            r2 = 1.0
        else:
            r2 = 1 - (ss_res / ss_tot)
        
        return ResultadoRegresion(
            coeficientes=self.coeficientes.copy(),
            intercepto=self.intercepto,
            r2=r2,
            mse=mse,
            mae=mae,
            rmse=rmse,
            residuos=residuos,
            predicciones=predicciones
        )

# Ejemplos de uso y demostración
if __name__ == "__main__":
    print("=== REGRESIÓN LINEAL DESDE CERO ===\n")
    
    # 1. REGRESIÓN LINEAL SIMPLE
    print("1. REGRESIÓN LINEAL SIMPLE")
    print("=" * 40)
    
    # Datos de ejemplo: precio vs. tamaño de vivienda
    X_simple = [80, 120, 160, 200, 240, 280, 320, 360, 400, 440]  # m²
    y_simple = [120000, 180000, 240000, 300000, 360000, 420000, 480000, 540000, 600000, 660000]  # €
    
    # Crear y entrenar modelo
    modelo_simple = RegresionLinealSimple(learning_rate=0.0001, max_iter=1000)
    
    print("Entrenando con gradiente descendente...")
    resultado_entrenamiento = modelo_simple.entrenar_gradiente_descendente(X_simple, y_simple)
    
    print(f"Parámetros finales:")
    print(f"  Intercepto (β₀): {modelo_simple.intercepto:.2f}")
    print(f"  Pendiente (β₁): {modelo_simple.pendiente:.2f}")
    print(f"  Iteraciones: {resultado_entrenamiento['iteraciones']}")
    print(f"  Costo final: {resultado_entrenamiento['costo_final']:.2f}")
    
    # Evaluar modelo
    resultado_evaluacion = modelo_simple.evaluar(X_simple, y_simple)
    print(f"\nMétricas de evaluación:")
    print(f"  R²: {resultado_evaluacion.r2:.4f}")
    print(f"  MSE: {resultado_evaluacion.mse:.2f}")
    print(f"  MAE: {resultado_evaluacion.mae:.2f}")
    print(f"  RMSE: {resultado_evaluacion.rmse:.2f}")
    
    # Predicciones
    print(f"\nPredicciones:")
    for i, x in enumerate(X_simple):
        pred = modelo_simple.predecir(x)
        print(f"  Tamaño: {x} m² → Precio predicho: {pred:.0f} € (Real: {y_simple[i]} €)")
    
    # 2. REGRESIÓN LINEAL MÚLTIPLE
    print(f"\n\n2. REGRESIÓN LINEAL MÚLTIPLE")
    print("=" * 40)
    
    # Datos de ejemplo: precio vs. [tamaño, habitaciones, baños]
    X_multiple = [
        [100, 2, 1],  # [m², habitaciones, baños]
        [150, 3, 2],
        [200, 4, 2],
        [120, 2, 1],
        [180, 3, 2],
        [250, 4, 3],
        [140, 3, 2],
        [220, 4, 2],
        [160, 3, 2],
        [280, 5, 3]
    ]
    
    y_multiple = [150000, 250000, 350000, 180000, 300000, 450000, 220000, 380000, 270000, 520000]
    
    # Crear y entrenar modelo
    modelo_multiple = RegresionLinealMultiple(learning_rate=0.0001, max_iter=2000)
    
    print("Entrenando modelo múltiple...")
    resultado_multiple = modelo_multiple.entrenar(X_multiple, y_multiple)
    
    print(f"Parámetros finales:")
    print(f"  Intercepto (β₀): {modelo_multiple.intercepto:.2f}")
    for i, coef in enumerate(modelo_multiple.coeficientes):
        print(f"  Coeficiente {i+1} (β{i+1}): {coef:.2f}")
    
    # Evaluar modelo múltiple
    resultado_eval_multiple = modelo_multiple.evaluar(X_multiple, y_multiple)
    print(f"\nMétricas de evaluación:")
    print(f"  R²: {resultado_eval_multiple.r2:.4f}")
    print(f"  MSE: {resultado_eval_multiple.mse:.2f}")
    print(f"  MAE: {resultado_eval_multiple.mae:.2f}")
    print(f"  RMSE: {resultado_eval_multiple.rmse:.2f}")
    
    # Predicciones múltiples
    print(f"\nPredicciones múltiples:")
    for i, x in enumerate(X_multiple):
        pred = modelo_multiple.predecir(x)
        print(f"  Features: {x} → Precio predicho: {pred:.0f} € (Real: {y_multiple[i]} €)")
    
    # 3. COMPARACIÓN CON ECUACIÓN NORMAL
    print(f"\n\n3. COMPARACIÓN: GRADIENTE DESCENDENTE vs ECUACIÓN NORMAL")
    print("=" * 60)
    
    # Entrenar con ecuación normal
    modelo_ecuacion = RegresionLinealSimple()
    resultado_ecuacion = modelo_ecuacion.entrenar_ecuacion_normal(X_simple, y_simple)
    
    print(f"Ecuación Normal:")
    print(f"  Intercepto: {modelo_ecuacion.intercepto:.2f}")
    print(f"  Pendiente: {modelo_ecuacion.pendiente:.2f}")
    
    # Comparar predicciones
    print(f"\nComparación de predicciones (Gradiente vs Ecuación):")
    for i, x in enumerate(X_simple):
        pred_grad = modelo_simple.predecir(x)
        pred_ecu = modelo_ecuacion.predecir(x)
        print(f"  x={x}: Gradiente={pred_grad:.0f}, Ecuación={pred_ecu:.0f}, Real={y_simple[i]}")
    
    print("\n=== FINALIZADO ===")

