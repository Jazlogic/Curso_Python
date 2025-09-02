# Regresión Polinomial desde Cero
# Clase 4: Algoritmos de Regresión
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa la regresión polinomial desde cero, incluyendo:
- Transformaciones polinomiales
- Selección de grado óptimo
- Prevención de overfitting
- Regularización polinomial
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
import copy

@dataclass
class ResultadoPolinomial:
    """Resultado de un modelo de regresión polinomial"""
    coeficientes: List[float]
    intercepto: float
    grado: int
    r2: float
    mse: float
    mae: float
    rmse: float
    residuos: List[float]
    predicciones: List[float]
    features_transformadas: List[List[float]]

class TransformadorPolinomial:
    """Clase para transformar features a términos polinomiales"""
    
    def __init__(self, grado_maximo: int = 5):
        """
        Inicializa el transformador polinomial
        
        Args:
            grado_maximo: Grado máximo de los términos polinomiales
        """
        self.grado_maximo = grado_maximo
        self.features_originales = []
        self.features_transformadas = []
    
    def transformar_features(self, X: List[float], grado: int) -> List[List[float]]:
        """
        Transforma una feature a términos polinomiales hasta el grado especificado
        
        Args:
            X: Lista de valores de la feature
            grado: Grado máximo de los términos polinomiales
            
        Returns:
            Matriz con features transformadas [1, x, x², x³, ..., x^grado]
        """
        if grado < 1:
            raise ValueError("El grado debe ser al menos 1")
        
        X_transformado = []
        
        for x in X:
            fila_transformada = []
            for g in range(grado + 1):
                if g == 0:
                    fila_transformada.append(1.0)  # Término constante
                else:
                    fila_transformada.append(x ** g)
            X_transformado.append(fila_transformada)
        
        return X_transformado
    
    def transformar_features_multiple(self, X: List[List[float]], 
                                    grados: List[int]) -> List[List[float]]:
        """
        Transforma múltiples features a términos polinomiales
        
        Args:
            X: Matriz de features originales
            grados: Lista de grados para cada feature
            
        Returns:
            Matriz con todas las features transformadas
        """
        if len(X[0]) != len(grados):
            raise ValueError("El número de features debe coincidir con el número de grados")
        
        X_transformado = []
        
        for muestra in X:
            fila_transformada = [1.0]  # Término constante
            
            for j, feature in enumerate(muestra):
                grado = grados[j]
                for g in range(1, grado + 1):
                    fila_transformada.append(feature ** g)
            
            X_transformado.append(fila_transformada)
        
        return X_transformado

class RegresionPolinomial:
    """Implementación de regresión polinomial desde cero"""
    
    def __init__(self, grado: int = 2, learning_rate: float = 0.01, 
                 max_iter: int = 1000, tolerance: float = 1e-6, 
                 regularizacion: float = 0.0, random_state: Optional[int] = None):
        """
        Inicializa el modelo de regresión polinomial
        
        Args:
            grado: Grado del polinomio
            learning_rate: Tasa de aprendizaje
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            regularizacion: Factor de regularización L2
            random_state: Semilla para reproducibilidad
        """
        self.grado = grado
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tolerance = tolerance
        self.regularizacion = regularizacion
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
        Calcula las predicciones: ŷ = β₀ + β₁x + β₂x² + ... + βₙxⁿ
        
        Args:
            X: Matriz de features transformadas (incluye términos polinomiales)
            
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
        Calcula el costo (MSE) con regularización L2
        
        Args:
            X: Matriz de features transformadas
            y: Variables dependientes
            
        Returns:
            Valor del costo (MSE + regularización)
        """
        predicciones = self._calcular_prediccion(X)
        n = len(y)
        
        # MSE
        mse = sum((y[i] - predicciones[i])**2 for i in range(n)) / n
        
        # Regularización L2: λ * Σ(βᵢ²)
        if self.regularizacion > 0:
            reg_term = self.regularizacion * sum(coef**2 for coef in self.coeficientes)
            return mse + reg_term
        
        return mse
    
    def _calcular_gradientes(self, X: List[List[float]], y: List[float]) -> Tuple[float, List[float]]:
        """
        Calcula los gradientes del costo respecto a todos los parámetros
        
        Args:
            X: Matriz de features transformadas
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
            
            # Agregar término de regularización: ∂J/∂βᵢ += 2λ * βᵢ
            if self.regularizacion > 0:
                gradiente_basico += 2 * self.regularizacion * self.coeficientes[j]
            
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
    
    def entrenar(self, X: List[float], y: List[float]) -> Dict[str, Any]:
        """
        Entrena el modelo de regresión polinomial
        
        Args:
            X: Lista de valores de la feature independiente
            y: Variables dependientes
            
        Returns:
            Diccionario con información del entrenamiento
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        # Transformar features a términos polinomiales
        transformador = TransformadorPolinomial()
        X_transformado = transformador.transformar_features(X, self.grado)
        
        # Inicializar parámetros
        n_features_transformadas = len(X_transformado[0])
        self._inicializar_parametros(n_features_transformadas)
        
        # Entrenamiento
        for iteracion in range(self.max_iter):
            # Calcular costo actual
            costo_actual = self._calcular_costo(X_transformado, y)
            self.historial_costo.append(costo_actual)
            
            # Calcular gradientes
            grad_intercepto, grad_coeficientes = self._calcular_gradientes(X_transformado, y)
            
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
            'grado': self.grado,
            'n_features_transformadas': n_features_transformadas
        }
    
    def predecir(self, X: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Realiza predicciones usando el modelo entrenado
        
        Args:
            X: Valor o lista de valores para predecir
            
        Returns:
            Predicción o lista de predicciones
        """
        if isinstance(X, (int, float)):
            X = [X]
        
        # Transformar features
        transformador = TransformadorPolinomial()
        X_transformado = transformador.transformar_features(X, self.grado)
        
        # Calcular predicciones
        predicciones = self._calcular_prediccion(X_transformado)
        
        if len(predicciones) == 1:
            return predicciones[0]
        return predicciones
    
    def evaluar(self, X: List[float], y: List[float]) -> ResultadoPolinomial:
        """
        Evalúa el modelo en un conjunto de datos
        
        Args:
            X: Variables independientes
            y: Variables dependientes
            
        Returns:
            ResultadoPolinomial con métricas de evaluación
        """
        # Transformar features
        transformador = TransformadorPolinomial()
        X_transformado = transformador.transformar_features(X, self.grado)
        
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
        
        return ResultadoPolinomial(
            coeficientes=self.coeficientes.copy(),
            intercepto=self.intercepto,
            grado=self.grado,
            r2=r2,
            mse=mse,
            mae=mae,
            rmse=rmse,
            residuos=residuos,
            predicciones=predicciones,
            features_transformadas=X_transformado
        )

class SelectorGradoOptimo:
    """Clase para seleccionar el grado óptimo del polinomio"""
    
    def __init__(self, grado_maximo: int = 10, cv_folds: int = 5):
        """
        Inicializa el selector de grado óptimo
        
        Args:
            grado_maximo: Grado máximo a probar
            cv_folds: Número de folds para validación cruzada
        """
        self.grado_maximo = grado_maximo
        self.cv_folds = cv_folds
        self.resultados = {}
    
    def dividir_cv(self, X: List[float], y: List[float]) -> List[Tuple]:
        """
        Divide los datos en folds para validación cruzada
        
        Args:
            X: Variables independientes
            y: Variables dependientes
            
        Returns:
            Lista de tuplas (X_train, y_train, X_val, y_val) para cada fold
        """
        n_samples = len(X)
        fold_size = n_samples // self.cv_folds
        
        folds = []
        
        for i in range(self.cv_folds):
            start_idx = i * fold_size
            end_idx = start_idx + fold_size if i < self.cv_folds - 1 else n_samples
            
            # Índices de validación
            val_indices = list(range(start_idx, end_idx))
            
            # Índices de entrenamiento
            train_indices = [j for j in range(n_samples) if j not in val_indices]
            
            # Crear folds
            X_train = [X[j] for j in train_indices]
            y_train = [y[j] for j in train_indices]
            X_val = [X[j] for j in val_indices]
            y_val = [y[j] for j in val_indices]
            
            folds.append((X_train, y_train, X_val, y_val))
        
        return folds
    
    def evaluar_grado(self, X: List[float], y: List[float], grado: int) -> float:
        """
        Evalúa un grado específico usando validación cruzada
        
        Args:
            X: Variables independientes
            y: Variables dependientes
            grado: Grado del polinomio a evaluar
            
        Returns:
            Error promedio de validación cruzada
        """
        folds = self.dividir_cv(X, y)
        errores_cv = []
        
        for X_train, y_train, X_val, y_val in folds:
            # Entrenar modelo
            modelo = RegresionPolinomial(grado=grado, learning_rate=0.01, max_iter=1000)
            modelo.entrenar(X_train, y_train)
            
            # Evaluar en validación
            resultado = modelo.evaluar(X_val, y_val)
            errores_cv.append(resultado.mse)
        
        return sum(errores_cv) / len(errores_cv)
    
    def seleccionar_grado(self, X: List[float], y: List[float]) -> Dict[str, Any]:
        """
        Selecciona el grado óptimo del polinomio
        
        Args:
            X: Variables independientes
            y: Variables dependientes
            
        Returns:
            Diccionario con el grado óptimo y resultados de todos los grados
        """
        print(f"Evaluando grados del 1 al {self.grado_maximo}...")
        
        for grado in range(1, self.grado_maximo + 1):
            error_cv = self.evaluar_grado(X, y, grado)
            self.resultados[grado] = error_cv
            print(f"  Grado {grado}: Error CV = {error_cv:.6f}")
        
        # Seleccionar grado con menor error
        grado_optimo = min(self.resultados.keys(), key=lambda k: self.resultados[k])
        
        return {
            'grado_optimo': grado_optimo,
            'error_optimo': self.resultados[grado_optimo],
            'resultados_todos': self.resultados.copy()
        }

# Ejemplos de uso y demostración
if __name__ == "__main__":
    print("=== REGRESIÓN POLINOMIAL DESDE CERO ===\n")
    
    # 1. REGRESIÓN POLINOMIAL SIMPLE
    print("1. REGRESIÓN POLINOMIAL SIMPLE")
    print("=" * 40)
    
    # Datos de ejemplo con relación cuadrática
    X_ejemplo = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y_ejemplo = [2, 5, 10, 17, 26, 37, 50, 65, 82, 101]  # y = x² + 1
    
    # Entrenar modelo polinomial de grado 2
    modelo_polinomial = RegresionPolinomial(grado=2, learning_rate=0.01, max_iter=2000)
    
    print("Entrenando modelo polinomial de grado 2...")
    resultado_entrenamiento = modelo_polinomial.entrenar(X_ejemplo, y_ejemplo)
    
    print(f"Parámetros finales:")
    print(f"  Intercepto (β₀): {modelo_polinomial.intercepto:.4f}")
    for i, coef in enumerate(modelo_polinomial.coeficientes):
        if i == 0:
            print(f"  Coeficiente {i+1} (β{i+1}): {coef:.4f}")
        else:
            print(f"  Coeficiente {i+1} (β{i+1}): {coef:.4f}")
    
    # Evaluar modelo
    resultado_evaluacion = modelo_polinomial.evaluar(X_ejemplo, y_ejemplo)
    print(f"\nMétricas de evaluación:")
    print(f"  R²: {resultado_evaluacion.r2:.4f}")
    print(f"  MSE: {resultado_evaluacion.mse:.4f}")
    print(f"  MAE: {resultado_evaluacion.mae:.4f}")
    print(f"  RMSE: {resultado_evaluacion.rmse:.4f}")
    
    # Predicciones
    print(f"\nPredicciones:")
    for i, x in enumerate(X_ejemplo):
        pred = modelo_polinomial.predecir(x)
        print(f"  x={x}: Predicho={pred:.2f}, Real={y_ejemplo[i]}")
    
    # 2. SELECCIÓN DE GRADO ÓPTIMO
    print(f"\n\n2. SELECCIÓN DE GRADO ÓPTIMO")
    print("=" * 40)
    
    # Generar datos con ruido para probar diferentes grados
    X_ruido = list(range(-5, 6))
    y_ruido = [x**3 + 2*x**2 - 3*x + 1 + random.uniform(-2, 2) for x in X_ruido]
    
    # Seleccionar grado óptimo
    selector = SelectorGradoOptimo(grado_maximo=6)
    resultado_seleccion = selector.seleccionar_grado(X_ruido, y_ruido)
    
    print(f"\nResultado de la selección:")
    print(f"  Grado óptimo: {resultado_seleccion['grado_optimo']}")
    print(f"  Error óptimo: {resultado_seleccion['error_optimo']:.6f}")
    
    # 3. COMPARACIÓN DE GRADOS
    print(f"\n\n3. COMPARACIÓN DE DIFERENTES GRADOS")
    print("=" * 40)
    
    grados_a_probar = [1, 2, 3, 4, 5]
    resultados_comparacion = {}
    
    for grado in grados_a_probar:
        modelo = RegresionPolinomial(grado=grado, learning_rate=0.01, max_iter=1500)
        modelo.entrenar(X_ruido, y_ruido)
        resultado = modelo.evaluar(X_ruido, y_ruido)
        resultados_comparacion[grado] = {
            'r2': resultado.r2,
            'mse': resultado.mse,
            'mae': resultado.mae
        }
    
    print(f"Comparación de métricas por grado:")
    for grado in grados_a_probar:
        res = resultados_comparacion[grado]
        print(f"  Grado {grado}: R²={res['r2']:.4f}, MSE={res['mse']:.4f}, MAE={res['mae']:.4f}")
    
    # 4. REGRESIÓN POLINOMIAL CON REGULARIZACIÓN
    print(f"\n\n4. REGRESIÓN POLINOMIAL CON REGULARIZACIÓN")
    print("=" * 40)
    
    # Entrenar modelo con regularización
    modelo_regularizado = RegresionPolinomial(
        grado=4, 
        learning_rate=0.01, 
        max_iter=2000,
        regularizacion=0.1  # Regularización L2
    )
    
    print("Entrenando modelo con regularización...")
    modelo_regularizado.entrenar(X_ruido, y_ruido)
    
    resultado_reg = modelo_regularizado.evaluar(X_ruido, y_ruido)
    print(f"Métricas con regularización:")
    print(f"  R²: {resultado_reg.r2:.4f}")
    print(f"  MSE: {resultado_reg.mse:.4f}")
    print(f"  MAE: {resultado_reg.mae:.4f}")
    
    print("\n=== FINALIZADO ===")

