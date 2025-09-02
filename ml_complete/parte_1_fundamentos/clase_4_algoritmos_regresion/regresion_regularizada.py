# Regresión Regularizada desde Cero
# Clase 4: Algoritmos de Regresión
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa la regresión regularizada desde cero, incluyendo:
- Regresión Ridge (L2)
- Regresión Lasso (L1)
- Elastic Net (L1 + L2)
- Selección de hiperparámetros
- Comparación de métodos
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
import copy

@dataclass
class ResultadoRegularizado:
    """Resultado de un modelo de regresión regularizada"""
    coeficientes: List[float]
    intercepto: float
    tipo_regularizacion: str
    lambda_valor: float
    r2: float
    mse: float
    mae: float
    rmse: float
    residuos: List[float]
    predicciones: List[float]
    coeficientes_no_cero: int
    suma_coeficientes: float

class RegresionRidge:
    """Implementación de regresión Ridge (L2) desde cero"""
    
    def __init__(self, lambda_valor: float = 1.0, learning_rate: float = 0.01, 
                 max_iter: int = 1000, tolerance: float = 1e-6, random_state: Optional[int] = None):
        """
        Inicializa el modelo de regresión Ridge
        
        Args:
            lambda_valor: Factor de regularización L2
            learning_rate: Tasa de aprendizaje
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            random_state: Semilla para reproducibilidad
        """
        self.lambda_valor = lambda_valor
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
            X: Matriz de features
            
        Returns:
            Lista de predicciones
        """
        predicciones = []
        
        for muestra in X:
            prediccion = self.intercepto
            for i, feature in enumerate(muestra):
                prediccion += self.coeficientes[i] * feature
            predicciones.append(prediccion)
        
        return predicciones
    
    def _calcular_costo(self, X: List[List[float]], y: List[float]) -> float:
        """
        Calcula el costo (MSE + regularización L2)
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            Valor del costo (MSE + λ * Σ(βᵢ²))
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        
        # MSE
        mse = sum((y[i] - predicciones[i])**2 for i in range(n)) / n
        
        # Regularización L2: λ * Σ(βᵢ²)
        reg_term = self.lambda_valor * sum(coef**2 for coef in self.coeficientes)
        
        return mse + reg_term
    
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
        
        # Gradientes de los coeficientes
        gradientes_coeficientes = []
        for j in range(n_features):
            # Gradiente básico: ∂J/∂βᵢ = (-2/n) * Σ(xᵢ * (y - ŷ))
            gradiente_basico = (-2/n) * sum(X[i][j] * (y[i] - predicciones[i]) for i in range(n))
            
            # Agregar término de regularización L2: ∂J/∂βᵢ += 2λ * βᵢ
            gradiente_basico += 2 * self.lambda_valor * self.coeficientes[j]
            
            gradientes_coeficientes.append(gradiente_basico)
        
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
        Entrena el modelo de regresión Ridge
        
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
            'lambda_valor': self.lambda_valor,
            'tipo': 'Ridge'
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
    
    def evaluar(self, X: List[List[float]], y: List[float]) -> ResultadoRegularizado:
        """
        Evalúa el modelo en un conjunto de datos
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            ResultadoRegularizado con métricas de evaluación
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
        
        # Estadísticas de coeficientes
        coeficientes_no_cero = sum(1 for coef in self.coeficientes if abs(coef) > 1e-10)
        suma_coeficientes = sum(abs(coef) for coef in self.coeficientes)
        
        return ResultadoRegularizado(
            coeficientes=self.coeficientes.copy(),
            intercepto=self.intercepto,
            tipo_regularizacion='Ridge (L2)',
            lambda_valor=self.lambda_valor,
            r2=r2,
            mse=mse,
            mae=mae,
            rmse=rmse,
            residuos=residuos,
            predicciones=predicciones,
            coeficientes_no_cero=coeficientes_no_cero,
            suma_coeficientes=suma_coeficientes
        )

class RegresionLasso:
    """Implementación de regresión Lasso (L1) desde cero"""
    
    def __init__(self, lambda_valor: float = 1.0, learning_rate: float = 0.01, 
                 max_iter: int = 1000, tolerance: float = 1e-6, random_state: Optional[int] = None):
        """
        Inicializa el modelo de regresión Lasso
        
        Args:
            lambda_valor: Factor de regularización L1
            learning_rate: Tasa de aprendizaje
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            random_state: Semilla para reproducibilidad
        """
        self.lambda_valor = lambda_valor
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
            X: Matriz de features
            
        Returns:
            Lista de predicciones
        """
        predicciones = []
        
        for muestra in X:
            prediccion = self.intercepto
            for i, feature in enumerate(muestra):
                prediccion += self.coeficientes[i] * feature
            predicciones.append(prediccion)
        
        return predicciones
    
    def _calcular_costo(self, X: List[List[float]], y: List[float]) -> float:
        """
        Calcula el costo (MSE + regularización L1)
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            Valor del costo (MSE + λ * Σ|βᵢ|)
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        
        # MSE
        mse = sum((y[i] - predicciones[i])**2 for i in range(n)) / n
        
        # Regularización L1: λ * Σ|βᵢ|
        reg_term = self.lambda_valor * sum(abs(coef) for coef in self.coeficientes)
        
        return mse + reg_term
    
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
        
        # Gradientes de los coeficientes
        gradientes_coeficientes = []
        for j in range(n_features):
            # Gradiente básico: ∂J/∂βᵢ = (-2/n) * Σ(xᵢ * (y - ŷ))
            gradiente_basico = (-2/n) * sum(X[i][j] * (y[i] - predicciones[i]) for i in range(n))
            
            # Agregar término de regularización L1: ∂J/∂βᵢ += λ * sign(βᵢ)
            if self.coeficientes[j] > 0:
                gradiente_basico += self.lambda_valor
            elif self.coeficientes[j] < 0:
                gradiente_basico -= self.lambda_valor
            # Si βᵢ = 0, el gradiente es indefinido, usamos 0
            
            gradientes_coeficientes.append(gradiente_basico)
        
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
        Entrena el modelo de regresión Lasso
        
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
            'lambda_valor': self.lambda_valor,
            'tipo': 'Lasso'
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
    
    def evaluar(self, X: List[List[float]], y: List[float]) -> ResultadoRegularizado:
        """
        Evalúa el modelo en un conjunto de datos
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            ResultadoRegularizado con métricas de evaluación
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
        
        # Estadísticas de coeficientes
        coeficientes_no_cero = sum(1 for coef in self.coeficientes if abs(coef) > 1e-10)
        suma_coeficientes = sum(abs(coef) for coef in self.coeficientes)
        
        return ResultadoRegularizado(
            coeficientes=self.coeficientes.copy(),
            intercepto=self.intercepto,
            tipo_regularizacion='Lasso (L1)',
            lambda_valor=self.lambda_valor,
            r2=r2,
            mse=mse,
            mae=mae,
            rmse=rmse,
            residuos=residuos,
            predicciones=predicciones,
            coeficientes_no_cero=coeficientes_no_cero,
            suma_coeficientes=suma_coeficientes
        )

class RegresionElasticNet:
    """Implementación de Elastic Net (L1 + L2) desde cero"""
    
    def __init__(self, lambda_valor: float = 1.0, alpha: float = 0.5, 
                 learning_rate: float = 0.01, max_iter: int = 1000, 
                 tolerance: float = 1e-6, random_state: Optional[int] = None):
        """
        Inicializa el modelo de Elastic Net
        
        Args:
            lambda_valor: Factor de regularización total
            alpha: Proporción de L1 vs L2 (0 = solo L2, 1 = solo L1)
            learning_rate: Tasa de aprendizaje
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            random_state: Semilla para reproducibilidad
        """
        self.lambda_valor = lambda_valor
        self.alpha = alpha  # α controla la mezcla L1/L2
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
            X: Matriz de features
            
        Returns:
            Lista de predicciones
        """
        predicciones = []
        
        for muestra in X:
            prediccion = self.intercepto
            for i, feature in enumerate(muestra):
                prediccion += self.coeficientes[i] * feature
            predicciones.append(prediccion)
        
        return predicciones
    
    def _calcular_costo(self, X: List[List[float]], y: List[float]) -> float:
        """
        Calcula el costo (MSE + regularización L1 + L2)
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            Valor del costo (MSE + λ * [α * Σ|βᵢ| + (1-α) * Σ(βᵢ²)])
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        
        # MSE
        mse = sum((y[i] - predicciones[i])**2 for i in range(n)) / n
        
        # Regularización Elastic Net
        l1_term = self.alpha * sum(abs(coef) for coef in self.coeficientes)
        l2_term = (1 - self.alpha) * sum(coef**2 for coef in self.coeficientes)
        reg_term = self.lambda_valor * (l1_term + l2_term)
        
        return mse + reg_term
    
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
        
        # Gradientes de los coeficientes
        gradientes_coeficientes = []
        for j in range(n_features):
            # Gradiente básico: ∂J/∂βᵢ = (-2/n) * Σ(xᵢ * (y - ŷ))
            gradiente_basico = (-2/n) * sum(X[i][j] * (y[i] - predicciones[i]) for i in range(n))
            
            # Agregar términos de regularización Elastic Net
            # L1: α * λ * sign(βᵢ)
            if self.coeficientes[j] > 0:
                gradiente_basico += self.alpha * self.lambda_valor
            elif self.coeficientes[j] < 0:
                gradiente_basico -= self.alpha * self.lambda_valor
            
            # L2: 2 * (1-α) * λ * βᵢ
            gradiente_basico += 2 * (1 - self.alpha) * self.lambda_valor * self.coeficientes[j]
            
            gradientes_coeficientes.append(gradiente_basico)
        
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
        Entrena el modelo de Elastic Net
        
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
            'lambda_valor': self.lambda_valor,
            'alpha': self.alpha,
            'tipo': 'Elastic Net'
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
    
    def evaluar(self, X: List[List[float]], y: List[float]) -> ResultadoRegularizado:
        """
        Evalúa el modelo en un conjunto de datos
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            ResultadoRegularizado con métricas de evaluación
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
        
        # Estadísticas de coeficientes
        coeficientes_no_cero = sum(1 for coef in self.coeficientes if abs(coef) > 1e-10)
        suma_coeficientes = sum(abs(coef) for coef in self.coeficientes)
        
        return ResultadoRegularizado(
            coeficientes=self.coeficientes.copy(),
            intercepto=self.intercepto,
            tipo_regularizacion=f'Elastic Net (α={self.alpha:.2f})',
            lambda_valor=self.lambda_valor,
            r2=r2,
            mse=mse,
            mae=mae,
            rmse=rmse,
            residuos=residuos,
            predicciones=predicciones,
            coeficientes_no_cero=coeficientes_no_cero,
            suma_coeficientes=suma_coeficientes
        )

class ComparadorRegularizacion:
    """Clase para comparar diferentes métodos de regularización"""
    
    def __init__(self):
        """Inicializa el comparador"""
        self.resultados = {}
    
    def comparar_metodos(self, X: List[List[float]], y: List[float], 
                         lambda_valores: List[float] = [0.1, 1.0, 10.0]) -> Dict[str, Any]:
        """
        Compara Ridge, Lasso y Elastic Net con diferentes valores de lambda
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            lambda_valores: Lista de valores de lambda a probar
            
        Returns:
            Diccionario con resultados de la comparación
        """
        print("Comparando métodos de regularización...")
        
        for lambda_val in lambda_valores:
            print(f"\nLambda = {lambda_val}")
            
            # Ridge
            ridge = RegresionRidge(lambda_valor=lambda_val, learning_rate=0.01, max_iter=1000)
            ridge.entrenar(X, y)
            resultado_ridge = ridge.evaluar(X, y)
            
            # Lasso
            lasso = RegresionLasso(lambda_valor=lambda_val, learning_rate=0.01, max_iter=1000)
            lasso.entrenar(X, y)
            resultado_lasso = lasso.evaluar(X, y)
            
            # Elastic Net (α = 0.5)
            elastic_net = RegresionElasticNet(lambda_valor=lambda_val, alpha=0.5, 
                                            learning_rate=0.01, max_iter=1000)
            elastic_net.entrenar(X, y)
            resultado_elastic = elastic_net.evaluar(X, y)
            
            # Guardar resultados
            self.resultados[lambda_val] = {
                'Ridge': resultado_ridge,
                'Lasso': resultado_lasso,
                'Elastic Net': resultado_elastic
            }
            
            # Mostrar métricas
            print(f"  Ridge: R²={resultado_ridge.r2:.4f}, Coef no-cero={resultado_ridge.coeficientes_no_cero}")
            print(f"  Lasso: R²={resultado_lasso.r2:.4f}, Coef no-cero={resultado_lasso.coeficientes_no_cero}")
            print(f"  Elastic Net: R²={resultado_elastic.r2:.4f}, Coef no-cero={resultado_elastic.coeficientes_no_cero}")
        
        return self.resultados
    
    def encontrar_mejor_lambda(self, X: List[List[float]], y: List[float], 
                              lambda_valores: List[float] = [0.01, 0.1, 0.5, 1.0, 5.0, 10.0]) -> Dict[str, Any]:
        """
        Encuentra el mejor valor de lambda para cada método
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            lambda_valores: Lista de valores de lambda a probar
            
        Returns:
            Diccionario con el mejor lambda para cada método
        """
        print("Buscando el mejor lambda para cada método...")
        
        mejores_resultados = {}
        
        for metodo in ['Ridge', 'Lasso', 'Elastic Net']:
            mejor_lambda = None
            mejor_r2 = -float('inf')
            
            for lambda_val in lambda_valores:
                if metodo == 'Ridge':
                    modelo = RegresionRidge(lambda_valor=lambda_val, learning_rate=0.01, max_iter=1000)
                elif metodo == 'Lasso':
                    modelo = RegresionLasso(lambda_valor=lambda_val, learning_rate=0.01, max_iter=1000)
                else:  # Elastic Net
                    modelo = RegresionElasticNet(lambda_valor=lambda_val, alpha=0.5, 
                                               learning_rate=0.01, max_iter=1000)
                
                modelo.entrenar(X, y)
                resultado = modelo.evaluar(X, y)
                
                if resultado.r2 > mejor_r2:
                    mejor_r2 = resultado.r2
                    mejor_lambda = lambda_val
            
            mejores_resultados[metodo] = {
                'lambda_optimo': mejor_lambda,
                'r2_optimo': mejor_r2
            }
            
            print(f"  {metodo}: Lambda óptimo = {mejor_lambda}, R² = {mejor_r2:.4f}")
        
        return mejores_resultados

# Ejemplos de uso y demostración
if __name__ == "__main__":
    print("=== REGRESIÓN REGULARIZADA DESDE CERO ===\n")
    
    # 1. REGRESIÓN RIDGE
    print("1. REGRESIÓN RIDGE (L2)")
    print("=" * 40)
    
    # Datos de ejemplo
    X_ejemplo = [
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
        [10, 11, 12],
        [13, 14, 15]
    ]
    y_ejemplo = [6, 15, 24, 33, 42]
    
    # Entrenar Ridge
    ridge = RegresionRidge(lambda_valor=0.1, learning_rate=0.01, max_iter=1000)
    resultado_ridge = ridge.entrenar(X_ejemplo, y_ejemplo)
    
    print(f"Entrenamiento Ridge:")
    print(f"  Iteraciones: {resultado_ridge['iteraciones']}")
    print(f"  Costo final: {resultado_ridge['costo_final']:.6f}")
    print(f"  Convergió: {resultado_ridge['convergio']}")
    
    # Evaluar Ridge
    eval_ridge = ridge.evaluar(X_ejemplo, y_ejemplo)
    print(f"\nEvaluación Ridge:")
    print(f"  R²: {eval_ridge.r2:.4f}")
    print(f"  MSE: {eval_ridge.mse:.4f}")
    print(f"  Coeficientes no-cero: {eval_ridge.coeficientes_no_cero}")
    
    # 2. REGRESIÓN LASSO
    print(f"\n\n2. REGRESIÓN LASSO (L1)")
    print("=" * 40)
    
    # Entrenar Lasso
    lasso = RegresionLasso(lambda_valor=0.5, learning_rate=0.01, max_iter=1000)
    resultado_lasso = lasso.entrenar(X_ejemplo, y_ejemplo)
    
    print(f"Entrenamiento Lasso:")
    print(f"  Iteraciones: {resultado_lasso['iteraciones']}")
    print(f"  Costo final: {resultado_lasso['costo_final']:.6f}")
    print(f"  Convergió: {resultado_lasso['convergio']}")
    
    # Evaluar Lasso
    eval_lasso = lasso.evaluar(X_ejemplo, y_ejemplo)
    print(f"\nEvaluación Lasso:")
    print(f"  R²: {eval_lasso.r2:.4f}")
    print(f"  MSE: {eval_lasso.mse:.4f}")
    print(f"  Coeficientes no-cero: {eval_lasso.coeficientes_no_cero}")
    
    # 3. ELASTIC NET
    print(f"\n\n3. ELASTIC NET (L1 + L2)")
    print("=" * 40)
    
    # Entrenar Elastic Net
    elastic = RegresionElasticNet(lambda_valor=0.3, alpha=0.5, learning_rate=0.01, max_iter=1000)
    resultado_elastic = elastic.entrenar(X_ejemplo, y_ejemplo)
    
    print(f"Entrenamiento Elastic Net:")
    print(f"  Iteraciones: {resultado_elastic['iteraciones']}")
    print(f"  Costo final: {resultado_elastic['costo_final']:.6f}")
    print(f"  Convergió: {resultado_elastic['convergio']}")
    
    # Evaluar Elastic Net
    eval_elastic = elastic.evaluar(X_ejemplo, y_ejemplo)
    print(f"\nEvaluación Elastic Net:")
    print(f"  R²: {eval_elastic.r2:.4f}")
    print(f"  MSE: {eval_elastic.mse:.4f}")
    print(f"  Coeficientes no-cero: {eval_elastic.coeficientes_no_cero}")
    
    # 4. COMPARACIÓN DE MÉTODOS
    print(f"\n\n4. COMPARACIÓN DE MÉTODOS")
    print("=" * 40)
    
    comparador = ComparadorRegularizacion()
    resultados_comparacion = comparador.comparar_metodos(X_ejemplo, y_ejemplo, [0.1, 1.0])
    
    # 5. BÚSQUEDA DEL MEJOR LAMBDA
    print(f"\n\n5. BÚSQUEDA DEL MEJOR LAMBDA")
    print("=" * 40)
    
    mejores_lambdas = comparador.encontrar_mejor_lambda(X_ejemplo, y_ejemplo)
    
    print("\n=== FINALIZADO ===")

