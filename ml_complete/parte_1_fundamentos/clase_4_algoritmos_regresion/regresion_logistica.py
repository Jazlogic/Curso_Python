# Regresión Logística desde Cero
# Clase 4: Algoritmos de Regresión
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa la regresión logística desde cero, incluyendo:
- Función sigmoidea
- Estimación de máxima verosimilitud
- Clasificación binaria
- Métricas de evaluación para clasificación
- Regularización
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
import copy

@dataclass
class ResultadoLogistico:
    """Resultado de un modelo de regresión logística"""
    coeficientes: List[float]
    intercepto: float
    probabilidades: List[float]
    predicciones: List[int]
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    matriz_confusion: Dict[str, int]
    log_loss: float
    auc_score: float

class RegresionLogistica:
    """Implementación de regresión logística desde cero"""
    
    def __init__(self, learning_rate: float = 0.01, max_iter: int = 1000, 
                 tolerance: float = 1e-6, regularizacion: float = 0.0, 
                 random_state: Optional[int] = None):
        """
        Inicializa el modelo de regresión logística
        
        Args:
            learning_rate: Tasa de aprendizaje
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            regularizacion: Factor de regularización L2
            random_state: Semilla para reproducibilidad
        """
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
        self.historial_accuracy = []
        
        if random_state is not None:
            random.seed(random_state)
    
    def _inicializar_parametros(self, n_features: int):
        """Inicializa los parámetros del modelo"""
        self.intercepto = random.uniform(-1, 1)
        self.coeficientes = [random.uniform(-1, 1) for _ in range(n_features)]
    
    def _sigmoid(self, z: float) -> float:
        """
        Calcula la función sigmoidea: σ(z) = 1 / (1 + e^(-z))
        
        Args:
            z: Valor de entrada
            
        Returns:
            Valor de la función sigmoidea entre 0 y 1
        """
        # Evitar overflow para valores muy grandes o pequeños
        if z > 500:
            return 1.0
        elif z < -500:
            return 0.0
        else:
            return 1.0 / (1.0 + math.exp(-z))
    
    def _calcular_probabilidades(self, X: List[List[float]]) -> List[float]:
        """
        Calcula las probabilidades P(y=1|x) usando la función sigmoidea
        
        Args:
            X: Matriz de features
            
        Returns:
            Lista de probabilidades
        """
        probabilidades = []
        
        for muestra in X:
            # Calcular z = β₀ + β₁x₁ + β₂x₂ + ... + βₙxₙ
            z = self.intercepto
            for i, feature in enumerate(muestra):
                z += self.coeficientes[i] * feature
            
            # Aplicar función sigmoidea
            prob = self._sigmoid(z)
            probabilidades.append(prob)
        
        return probabilidades
    
    def _calcular_predicciones(self, probabilidades: List[float], threshold: float = 0.5) -> List[int]:
        """
        Convierte probabilidades en predicciones binarias
        
        Args:
            probabilidades: Lista de probabilidades
            threshold: Umbral para clasificación (por defecto 0.5)
            
        Returns:
            Lista de predicciones binarias (0 o 1)
        """
        return [1 if prob >= threshold else 0 for prob in probabilidades]
    
    def _calcular_costo(self, X: List[List[float]], y: List[int]) -> float:
        """
        Calcula el costo (log loss) con regularización L2
        
        Args:
            X: Matriz de features
            y: Variables dependientes (0 o 1)
            
        Returns:
            Valor del costo (log loss + regularización)
        """
        probabilidades = self._calcular_probabilidades(X)
        n = len(y)
        
        # Log loss: -(1/n) * Σ[y * log(ŷ) + (1-y) * log(1-ŷ)]
        log_loss = 0.0
        for i in range(n):
            prob = probabilidades[i]
            # Evitar log(0) agregando un pequeño epsilon
            epsilon = 1e-15
            prob = max(epsilon, min(1 - epsilon, prob))
            
            if y[i] == 1:
                log_loss += math.log(prob)
            else:
                log_loss += math.log(1 - prob)
        
        log_loss = -log_loss / n
        
        # Regularización L2: λ * Σ(βᵢ²)
        if self.regularizacion > 0:
            reg_term = self.regularizacion * sum(coef**2 for coef in self.coeficientes)
            return log_loss + reg_term
        
        return log_loss
    
    def _calcular_gradientes(self, X: List[List[float]], y: List[int]) -> Tuple[float, List[float]]:
        """
        Calcula los gradientes del costo respecto a todos los parámetros
        
        Args:
            X: Matriz de features
            y: Variables dependientes (0 o 1)
            
        Returns:
            Tupla con gradientes (∂J/∂β₀, [∂J/∂β₁, ∂J/∂β₂, ...])
        """
        probabilidades = self._calcular_probabilidades(X)
        n = len(y)
        n_features = len(X[0])
        
        # Gradiente del intercepto: ∂J/∂β₀ = (1/n) * Σ(ŷ - y)
        gradiente_intercepto = sum(probabilidades[i] - y[i] for i in range(n)) / n
        
        # Gradientes de los coeficientes
        gradientes_coeficientes = []
        for j in range(n_features):
            # Gradiente básico: ∂J/∂βᵢ = (1/n) * Σ(xᵢ * (ŷ - y))
            gradiente_basico = sum(X[i][j] * (probabilidades[i] - y[i]) for i in range(n)) / n
            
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
    
    def _calcular_accuracy(self, X: List[List[float]], y: List[int]) -> float:
        """
        Calcula la precisión del modelo
        
        Args:
            X: Matriz de features
            y: Variables dependientes reales
            
        Returns:
            Precisión (accuracy) del modelo
        """
        predicciones = self.predecir(X)
        correctas = sum(1 for i in range(len(y)) if predicciones[i] == y[i])
        return correctas / len(y)
    
    def entrenar(self, X: List[List[float]], y: List[int]) -> Dict[str, Any]:
        """
        Entrena el modelo de regresión logística
        
        Args:
            X: Matriz de features
            y: Variables dependientes (0 o 1)
            
        Returns:
            Diccionario con información del entrenamiento
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        if not X:
            raise ValueError("X no puede estar vacío")
        
        # Verificar que y contenga solo 0s y 1s
        if not all(valor in [0, 1] for valor in y):
            raise ValueError("y debe contener solo valores 0 o 1")
        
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
            
            # Calcular accuracy actual
            accuracy_actual = self._calcular_accuracy(X, y)
            self.historial_accuracy.append(accuracy_actual)
            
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
            'accuracy_final': self.historial_accuracy[-1],
            'convergio': len(self.historial_costo) < self.max_iter,
            'regularizacion': self.regularizacion
        }
    
    def predecir(self, X: Union[List[float], List[List[float]]], threshold: float = 0.5) -> Union[int, List[int]]:
        """
        Realiza predicciones usando el modelo entrenado
        
        Args:
            X: Una muestra o matriz de muestras
            threshold: Umbral para clasificación
            
        Returns:
            Predicción o lista de predicciones (0 o 1)
        """
        # Si es una sola muestra
        if not isinstance(X[0], list):
            X = [X]
        
        probabilidades = self._calcular_probabilidades(X)
        predicciones = self._calcular_predicciones(probabilidades, threshold)
        
        if len(predicciones) == 1:
            return predicciones[0]
        return predicciones
    
    def predecir_proba(self, X: Union[List[float], List[List[float]]]) -> Union[float, List[float]]:
        """
        Obtiene las probabilidades de predicción
        
        Args:
            X: Una muestra o matriz de muestras
            
        Returns:
            Probabilidad o lista de probabilidades
        """
        # Si es una sola muestra
        if not isinstance(X[0], list):
            X = [X]
        
        probabilidades = self._calcular_probabilidades(X)
        
        if len(probabilidades) == 1:
            return probabilidades[0]
        return probabilidades
    
    def _calcular_matriz_confusion(self, y_real: List[int], y_pred: List[int]) -> Dict[str, int]:
        """
        Calcula la matriz de confusión
        
        Args:
            y_real: Valores reales
            y_pred: Valores predichos
            
        Returns:
            Diccionario con TP, TN, FP, FN
        """
        tp = tn = fp = fn = 0
        
        for real, pred in zip(y_real, y_pred):
            if real == 1 and pred == 1:
                tp += 1
            elif real == 0 and pred == 0:
                tn += 1
            elif real == 0 and pred == 1:
                fp += 1
            else:  # real == 1 and pred == 0
                fn += 1
        
        return {
            'TP': tp,  # True Positive
            'TN': tn,  # True Negative
            'FP': fp,  # False Positive
            'FN': fn   # False Negative
        }
    
    def _calcular_metricas_clasificacion(self, y_real: List[int], y_pred: List[int]) -> Dict[str, float]:
        """
        Calcula métricas de clasificación
        
        Args:
            y_real: Valores reales
            y_pred: Valores predichos
            
        Returns:
            Diccionario con métricas
        """
        matriz = self._calcular_matriz_confusion(y_real, y_pred)
        tp, tn, fp, fn = matriz['TP'], matriz['TN'], matriz['FP'], matriz['FN']
        
        # Accuracy
        accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0.0
        
        # Precision
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        
        # Recall (Sensitivity)
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        
        # F1-Score
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        # Specificity
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'specificity': specificity
        }
    
    def _calcular_auc_score(self, y_real: List[int], probabilidades: List[float]) -> float:
        """
        Calcula el AUC score usando el método de los trapecios
        
        Args:
            y_real: Valores reales
            probabilidades: Probabilidades predichas
            
        Returns:
            AUC score
        """
        # Crear pares (probabilidad, clase_real) y ordenar por probabilidad
        pares = list(zip(probabilidades, y_real))
        pares.sort(key=lambda x: x[0], reverse=True)
        
        # Calcular TPR y FPR para diferentes thresholds
        n_pos = sum(y_real)
        n_neg = len(y_real) - n_pos
        
        if n_pos == 0 or n_neg == 0:
            return 0.5  # No hay variabilidad en las clases
        
        tpr = [0.0]  # True Positive Rate
        fpr = [0.0]  # False Positive Rate
        
        tp = fp = 0
        
        for prob, clase in pares:
            if clase == 1:
                tp += 1
            else:
                fp += 1
            
            tpr.append(tp / n_pos)
            fpr.append(fp / n_neg)
        
        # Calcular AUC usando el método de los trapecios
        auc = 0.0
        for i in range(1, len(tpr)):
            auc += (fpr[i] - fpr[i-1]) * (tpr[i] + tpr[i-1]) / 2
        
        return auc
    
    def evaluar(self, X: List[List[float]], y: List[int]) -> ResultadoLogistico:
        """
        Evalúa el modelo en un conjunto de datos
        
        Args:
            X: Matriz de features
            y: Variables dependientes (0 o 1)
            
        Returns:
            ResultadoLogistico con métricas de evaluación
        """
        probabilidades = self.predecir_proba(X)
        predicciones = self.predecir(X)
        
        # Calcular métricas básicas
        metricas = self._calcular_metricas_clasificacion(y, predicciones)
        matriz_confusion = self._calcular_matriz_confusion(y, predicciones)
        
        # Calcular log loss
        log_loss = self._calcular_costo(X, y)
        
        # Calcular AUC score
        auc_score = self._calcular_auc_score(y, probabilidades)
        
        return ResultadoLogistico(
            coeficientes=self.coeficientes.copy(),
            intercepto=self.intercepto,
            probabilidades=probabilidades,
            predicciones=predicciones,
            accuracy=metricas['accuracy'],
            precision=metricas['precision'],
            recall=metricas['recall'],
            f1_score=metricas['f1_score'],
            matriz_confusion=matriz_confusion,
            log_loss=log_loss,
            auc_score=auc_score
        )
    
    def obtener_odds_ratios(self) -> List[float]:
        """
        Calcula los odds ratios para cada feature
        
        Returns:
            Lista de odds ratios
        """
        return [math.exp(coef) for coef in self.coeficientes]
    
    def obtener_importancia_features(self) -> List[float]:
        """
        Calcula la importancia de cada feature basada en el valor absoluto de los coeficientes
        
        Returns:
            Lista de importancias normalizadas
        """
        importancias = [abs(coef) for coef in self.coeficientes]
        total = sum(importancias)
        
        if total == 0:
            return [0.0] * len(importancias)
        
        return [imp / total for imp in importancias]

class EvaluadorLogistico:
    """Clase para evaluar y comparar modelos de regresión logística"""
    
    def __init__(self):
        """Inicializa el evaluador"""
        self.resultados = {}
    
    def evaluar_thresholds(self, modelo: RegresionLogistica, X: List[List[float]], 
                           y: List[int], thresholds: List[float] = None) -> Dict[str, Any]:
        """
        Evalúa el modelo con diferentes thresholds
        
        Args:
            modelo: Modelo de regresión logística entrenado
            X: Matriz de features
            y: Variables dependientes
            thresholds: Lista de thresholds a probar
            
        Returns:
            Diccionario con resultados para cada threshold
        """
        if thresholds is None:
            thresholds = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
        
        resultados_thresholds = {}
        
        for threshold in thresholds:
            predicciones = modelo.predecir(X, threshold)
            metricas = modelo._calcular_metricas_clasificacion(y, predicciones)
            
            resultados_thresholds[threshold] = {
                'accuracy': metricas['accuracy'],
                'precision': metricas['precision'],
                'recall': metricas['recall'],
                'f1_score': metricas['f1_score']
            }
        
        return resultados_thresholds
    
    def encontrar_threshold_optimo(self, modelo: RegresionLogistica, X: List[List[float]], 
                                  y: List[int], metricas_objetivo: List[str] = None) -> Dict[str, Any]:
        """
        Encuentra el threshold óptimo basado en múltiples métricas
        
        Args:
            modelo: Modelo de regresión logística entrenado
            X: Matriz de features
            y: Variables dependientes
            metricas_objetivo: Lista de métricas a optimizar
            
        Returns:
            Diccionario con el threshold óptimo y métricas
        """
        if metricas_objetivo is None:
            metricas_objetivo = ['f1_score', 'accuracy']
        
        thresholds = [i/100 for i in range(10, 91, 5)]  # 0.1 a 0.9 en pasos de 0.05
        resultados = self.evaluar_thresholds(modelo, X, y, thresholds)
        
        # Calcular score combinado para cada threshold
        scores_thresholds = {}
        for threshold, metricas in resultados.items():
            score = 0
            for metrica in metricas_objetivo:
                if metrica in metricas:
                    score += metricas[metrica]
            scores_thresholds[threshold] = score
        
        # Encontrar threshold con mejor score
        threshold_optimo = max(scores_thresholds.keys(), key=lambda k: scores_thresholds[k])
        
        return {
            'threshold_optimo': threshold_optimo,
            'metricas_optimas': resultados[threshold_optimo],
            'todos_resultados': resultados
        }

# Ejemplos de uso y demostración
if __name__ == "__main__":
    print("=== REGRESIÓN LOGÍSTICA DESDE CERO ===\n")
    
    # 1. DATOS DE EJEMPLO - CLASIFICACIÓN BINARIA
    print("1. DATOS DE EJEMPLO - CLASIFICACIÓN BINARIA")
    print("=" * 50)
    
    # Generar datos sintéticos para clasificación binaria
    # Simulamos datos de aprobación de préstamos
    np.random = random  # Simular numpy.random
    
    # Features: edad, ingresos, score_credito, historial_credito
    X_ejemplo = [
        [25, 45000, 720, 2],  # Joven, ingresos medios, buen score, historial regular
        [32, 65000, 680, 1],  # Adulto, ingresos altos, score medio, buen historial
        [28, 38000, 580, 3],  # Joven, ingresos bajos, score bajo, mal historial
        [35, 82000, 750, 1],  # Adulto, ingresos altos, buen score, buen historial
        [22, 28000, 520, 4],  # Muy joven, ingresos bajos, score bajo, mal historial
        [29, 55000, 690, 2],  # Joven, ingresos medios, score medio, historial regular
        [41, 95000, 780, 1],  # Adulto mayor, ingresos altos, excelente score, buen historial
        [26, 42000, 610, 2],  # Joven, ingresos medios, score bajo, historial regular
        [33, 72000, 730, 1],  # Adulto, ingresos altos, buen score, buen historial
        [27, 48000, 640, 2]   # Joven, ingresos medios, score medio, historial regular
    ]
    
    # Target: 1 = préstamo aprobado, 0 = préstamo rechazado
    y_ejemplo = [1, 1, 0, 1, 0, 1, 1, 0, 1, 1]
    
    print(f"Features: {len(X_ejemplo)} muestras, {len(X_ejemplo[0])} features")
    print(f"Target: {sum(y_ejemplo)} aprobados, {len(y_ejemplo) - sum(y_ejemplo)} rechazados")
    
    # 2. ENTRENAMIENTO DEL MODELO
    print(f"\n\n2. ENTRENAMIENTO DEL MODELO")
    print("=" * 50)
    
    # Crear y entrenar modelo
    modelo_logistico = RegresionLogistica(
        learning_rate=0.1, 
        max_iter=1000, 
        tolerance=1e-6,
        regularizacion=0.01  # Regularización L2
    )
    
    print("Entrenando modelo de regresión logística...")
    resultado_entrenamiento = modelo_logistico.entrenar(X_ejemplo, y_ejemplo)
    
    print(f"Entrenamiento completado:")
    print(f"  Iteraciones: {resultado_entrenamiento['iteraciones']}")
    print(f"  Costo final: {resultado_entrenamiento['costo_final']:.6f}")
    print(f"  Accuracy final: {resultado_entrenamiento['accuracy_final']:.4f}")
    print(f"  Convergió: {resultado_entrenamiento['convergio']}")
    
    # 3. EVALUACIÓN DEL MODELO
    print(f"\n\n3. EVALUACIÓN DEL MODELO")
    print("=" * 50)
    
    resultado_evaluacion = modelo_logistico.evaluar(X_ejemplo, y_ejemplo)
    
    print(f"Métricas de clasificación:")
    print(f"  Accuracy: {resultado_evaluacion.accuracy:.4f}")
    print(f"  Precision: {resultado_evaluacion.precision:.4f}")
    print(f"  Recall: {resultado_evaluacion.recall:.4f}")
    print(f"  F1-Score: {resultado_evaluacion.f1_score:.4f}")
    print(f"  Log Loss: {resultado_evaluacion.log_loss:.4f}")
    print(f"  AUC Score: {resultado_evaluacion.auc_score:.4f}")
    
    print(f"\nMatriz de confusión:")
    matriz = resultado_evaluacion.matriz_confusion
    print(f"  TP: {matriz['TP']}, TN: {matriz['TN']}")
    print(f"  FP: {matriz['FP']}, FN: {matriz['FN']}")
    
    # 4. ANÁLISIS DE COEFICIENTES
    print(f"\n\n4. ANÁLISIS DE COEFICIENTES")
    print("=" * 50)
    
    print(f"Intercepto (β₀): {modelo_logistico.intercepto:.4f}")
    for i, coef in enumerate(modelo_logistico.coeficientes):
        print(f"  Coeficiente {i+1} (β{i+1}): {coef:.4f}")
    
    # Odds ratios
    odds_ratios = modelo_logistico.obtener_odds_ratios()
    print(f"\nOdds Ratios:")
    for i, odds in enumerate(odds_ratios):
        print(f"  Feature {i+1}: {odds:.4f}")
    
    # Importancia de features
    importancias = modelo_logistico.obtener_importancia_features()
    print(f"\nImportancia de Features:")
    for i, importancia in enumerate(importancias):
        print(f"  Feature {i+1}: {importancia:.4f}")
    
    # 5. EVALUACIÓN DE THRESHOLDS
    print(f"\n\n5. EVALUACIÓN DE THRESHOLDS")
    print("=" * 50)
    
    evaluador = EvaluadorLogistico()
    resultado_thresholds = evaluador.evaluar_thresholds(modelo_logistico, X_ejemplo, y_ejemplo)
    
    print(f"Resultados por threshold:")
    for threshold, metricas in resultado_thresholds.items():
        print(f"  Threshold {threshold:.1f}: "
              f"Accuracy={metricas['accuracy']:.3f}, "
              f"F1={metricas['f1_score']:.3f}")
    
    # Encontrar threshold óptimo
    threshold_optimo = evaluador.encontrar_threshold_optimo(modelo_logistico, X_ejemplo, y_ejemplo)
    print(f"\nThreshold óptimo: {threshold_optimo['threshold_optimo']:.2f}")
    print(f"Métricas óptimas: {threshold_optimo['metricas_optimas']}")
    
    # 6. PREDICCIONES
    print(f"\n\n6. PREDICCIONES")
    print("=" * 50)
    
    # Predicciones con threshold por defecto (0.5)
    predicciones_default = modelo_logistico.predecir(X_ejemplo)
    
    # Predicciones con threshold óptimo
    predicciones_optimas = modelo_logistico.predecir(
        X_ejemplo, 
        threshold_optimo['threshold_optimo']
    )
    
    print(f"Comparación de predicciones:")
    print(f"  Threshold 0.5: {predicciones_default}")
    print(f"  Threshold óptimo: {predicciones_optimas}")
    print(f"  Valores reales: {y_ejemplo}")
    
    # 7. PROBABILIDADES
    print(f"\n\n7. PROBABILIDADES")
    print("=" * 50)
    
    probabilidades = modelo_logistico.predecir_proba(X_ejemplo)
    
    print(f"Probabilidades de aprobación:")
    for i, (prob, real, pred) in enumerate(zip(probabilidades, y_ejemplo, predicciones_optimas)):
        print(f"  Muestra {i+1}: Prob={prob:.3f}, Real={real}, Pred={pred}")
    
    print("\n=== FINALIZADO ===")

