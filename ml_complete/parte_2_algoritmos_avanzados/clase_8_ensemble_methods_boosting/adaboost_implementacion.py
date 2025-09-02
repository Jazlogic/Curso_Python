# AdaBoost (Adaptive Boosting) Implementación
# Clase 8: Ensemble Methods y Boosting
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
import math
import random
from fundamentos_ensemble import EvaluadorDiversidad

@dataclass
class EstimadorAdaBoost:
    """Representa un estimador en el ensemble de AdaBoost"""
    modelo: Any
    peso: float
    error: float
    alpha: float

class ClasificadorBaseAdaBoost:
    """Clasificador base débil para AdaBoost"""
    
    def __init__(self, max_depth: int = 1):
        self.max_depth = max_depth
        self.entrenado = False
        self.umbral = 0.0
        self.feature_idx = 0
        self.direccion = 1  # 1 para >, -1 para <=
    
    def ajustar(self, X: List[List[float]], y: List, pesos: List[float]) -> None:
        """Entrena el clasificador base con pesos"""
        if len(X) == 0:
            return
        
        n_features = len(X[0])
        mejor_error = float('inf')
        mejor_configuracion = None
        
        # Busca la mejor división simple
        for feature_idx in range(n_features):
            valores = [muestra[feature_idx] for muestra in X]
            valores_unicos = sorted(set(valores))
            
            for umbral in valores_unicos:
                # Prueba ambas direcciones
                for direccion in [-1, 1]:
                    error = self._calcular_error(X, y, pesos, feature_idx, umbral, direccion)
                    
                    if error < mejor_error:
                        mejor_error = error
                        mejor_configuracion = (feature_idx, umbral, direccion)
        
        if mejor_configuracion:
            self.feature_idx, self.umbral, self.direccion = mejor_configuracion
            self.entrenado = True
    
    def predecir(self, X: List[List[float]]) -> List[int]:
        """Predice las clases"""
        if not self.entrenado:
            return [0] * len(X)
        
        predicciones = []
        for muestra in X:
            valor = muestra[self.feature_idx]
            if self.direccion == 1:
                pred = 1 if valor > self.umbral else -1
            else:
                pred = 1 if valor <= self.umbral else -1
            predicciones.append(pred)
        
        return predicciones
    
    def _calcular_error(self, X: List[List[float]], y: List, pesos: List[float], 
                       feature_idx: int, umbral: float, direccion: int) -> float:
        """Calcula el error ponderado para una configuración"""
        error = 0.0
        
        for i, muestra in enumerate(X):
            valor = muestra[feature_idx]
            
            if direccion == 1:
                pred = 1 if valor > umbral else -1
            else:
                pred = 1 if valor <= umbral else -1
            
            if pred != y[i]:
                error += pesos[i]
        
        return error

class ClasificadorAdaBoost:
    """Implementación de AdaBoost (Adaptive Boosting)"""
    
    def __init__(self, 
                 n_estimadores: int = 50,
                 learning_rate: float = 1.0,
                 random_state: int = 42):
        """
        Args:
            n_estimadores: Número de estimadores en el ensemble
            learning_rate: Tasa de aprendizaje (shrinkage)
            random_state: Semilla para reproducibilidad
        """
        self.n_estimadores = n_estimadores
        self.learning_rate = learning_rate
        self.random_state = random_state
        self.estimadores = []
        self.alphas = []
        self.historial_errores = []
        self.historial_pesos = []
        
        random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena el ensemble de AdaBoost"""
        if len(X) == 0:
            return
        
        # Convierte labels a {-1, 1} si es necesario
        y_binario = self._convertir_labels_binarios(y)
        
        # Inicializa pesos uniformes
        n_muestras = len(X)
        pesos = [1.0 / n_muestras] * n_muestras
        
        self.historial_pesos.append(pesos.copy())
        
        for t in range(self.n_estimadores):
            # Crea y entrena el estimador base
            estimador = ClasificadorBaseAdaBoost(max_depth=1)
            estimador.ajustar(X, y_binario, pesos)
            
            # Predice con el estimador actual
            predicciones = estimador.predecir(X)
            
            # Calcula el error ponderado
            error = self._calcular_error_ponderado(y_binario, predicciones, pesos)
            
            # Si el error es muy alto, detén el entrenamiento
            if error >= 0.5:
                break
            
            # Calcula el peso del estimador (alpha)
            alpha = self.learning_rate * 0.5 * math.log((1 - error) / error)
            
            # Actualiza los pesos de las muestras
            pesos = self._actualizar_pesos(pesos, y_binario, predicciones, alpha)
            
            # Normaliza los pesos
            suma_pesos = sum(pesos)
            pesos = [p / suma_pesos for p in pesos]
            
            # Guarda el estimador y su peso
            self.estimadores.append(estimador)
            self.alphas.append(alpha)
            
            # Guarda el historial
            self.historial_errores.append(error)
            self.historial_pesos.append(pesos.copy())
            
            # Verifica convergencia
            if error < 1e-10:
                break
    
    def predecir(self, X: List[List[float]]) -> List[int]:
        """Predice usando el ensemble ponderado"""
        if not self.estimadores:
            return [0] * len(X)
        
        # Inicializa predicciones ponderadas
        n_muestras = len(X)
        predicciones_ponderadas = [0.0] * n_muestras
        
        # Combina predicciones de todos los estimadores
        for estimador, alpha in zip(self.estimadores, self.alphas):
            pred = estimador.predecir(X)
            
            for i in range(n_muestras):
                predicciones_ponderadas[i] += alpha * pred[i]
        
        # Convierte a predicciones finales
        predicciones_finales = []
        for pred_ponderada in predicciones_ponderadas:
            if pred_ponderada > 0:
                predicciones_finales.append(1)
            else:
                predicciones_finales.append(-1)
        
        return predicciones_finales
    
    def predecir_proba(self, X: List[List[float]]) -> List[List[float]]:
        """Predice probabilidades basadas en los scores ponderados"""
        if not self.estimadores:
            return [[0.5, 0.5]] * len(X)
        
        # Obtiene scores ponderados
        scores = self._obtener_scores(X)
        
        # Convierte scores a probabilidades usando sigmoid
        probabilidades = []
        for score in scores:
            prob_positiva = 1.0 / (1.0 + math.exp(-2 * score))
            prob_negativa = 1.0 - prob_positiva
            probabilidades.append([prob_negativa, prob_positiva])
        
        return probabilidades
    
    def _obtener_scores(self, X: List[List[float]]) -> List[float]:
        """Obtiene los scores ponderados sin convertir a clases"""
        if not self.estimadores:
            return [0.0] * len(X)
        
        n_muestras = len(X)
        scores = [0.0] * n_muestras
        
        for estimador, alpha in zip(self.estimadores, self.alphas):
            pred = estimador.predecir(X)
            
            for i in range(n_muestras):
                scores[i] += alpha * pred[i]
        
        return scores
    
    def _convertir_labels_binarios(self, y: List) -> List[int]:
        """Convierte labels a formato binario {-1, 1}"""
        if not y:
            return []
        
        # Encuentra las clases únicas
        clases_unicas = sorted(set(y))
        
        if len(clases_unicas) != 2:
            raise ValueError("AdaBoost requiere clasificación binaria")
        
        # Convierte a {-1, 1}
        y_binario = []
        for label in y:
            if label == clases_unicas[0]:
                y_binario.append(-1)
            else:
                y_binario.append(1)
        
        return y_binario
    
    def _calcular_error_ponderado(self, y_true: List[int], y_pred: List[int], 
                                 pesos: List[float]) -> float:
        """Calcula el error ponderado"""
        error = 0.0
        
        for i in range(len(y_true)):
            if y_true[i] != y_pred[i]:
                error += pesos[i]
        
        return error
    
    def _actualizar_pesos(self, pesos: List[float], y_true: List[int], 
                          y_pred: List[int], alpha: float) -> List[float]:
        """Actualiza los pesos de las muestras"""
        nuevos_pesos = []
        
        for i in range(len(pesos)):
            # Si la predicción es correcta, reduce el peso
            # Si es incorrecta, aumenta el peso
            if y_true[i] == y_pred[i]:
                nuevo_peso = pesos[i] * math.exp(-alpha)
            else:
                nuevo_peso = pesos[i] * math.exp(alpha)
            
            nuevos_pesos.append(nuevo_peso)
        
        return nuevos_pesos
    
    def obtener_importancia_features(self) -> Dict[int, float]:
        """Calcula la importancia de features basada en los alphas"""
        if not self.estimadores:
            return {}
        
        n_features = 0
        if self.estimadores:
            # Obtiene el número de features del primer estimador
            n_features = len(self.estimadores[0].__dict__.get('feature_idx', 0))
        
        importancias = {i: 0.0 for i in range(n_features)}
        
        for estimador, alpha in zip(self.estimadores, self.alphas):
            if hasattr(estimador, 'feature_idx'):
                feature_idx = estimador.feature_idx
                importancias[feature_idx] += abs(alpha)
        
        # Normaliza importancias
        total_importancia = sum(importancias.values())
        if total_importancia > 0:
            for feature in importancias:
                importancias[feature] /= total_importancia
        
        return importancias
    
    def obtener_estadisticas_entrenamiento(self) -> Dict[str, Any]:
        """Retorna estadísticas del entrenamiento"""
        return {
            'n_estimadores_entrenados': len(self.estimadores),
            'errores_por_iteracion': self.historial_errores.copy(),
            'alphas': self.alphas.copy(),
            'convergencia': len(self.historial_errores) < self.n_estimadores
        }

class AdaBoostRegresion:
    """Implementación de AdaBoost para regresión"""
    
    def __init__(self, 
                 n_estimadores: int = 50,
                 learning_rate: float = 1.0,
                 loss: str = 'linear',
                 random_state: int = 42):
        """
        Args:
            n_estimadores: Número de estimadores en el ensemble
            learning_rate: Tasa de aprendizaje
            loss: Función de pérdida ('linear', 'square', 'exponential')
            random_state: Semilla para reproducibilidad
        """
        self.n_estimadores = n_estimadores
        self.learning_rate = learning_rate
        self.loss = loss
        self.random_state = random_state
        self.estimadores = []
        self.alphas = []
        self.historial_errores = []
        
        random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List[float]) -> None:
        """Entrena el ensemble de AdaBoost para regresión"""
        if len(X) == 0:
            return
        
        n_muestras = len(X)
        pesos = [1.0 / n_muestras] * n_muestras
        
        for t in range(self.n_estimadores):
            # Crea y entrena el estimador base
            estimador = RegresorBaseAdaBoost()
            estimador.ajustar(X, y, pesos)
            
            # Predice con el estimador actual
            predicciones = estimador.predecir(X)
            
            # Calcula errores y pérdidas
            errores = [abs(y[i] - pred) for i, pred in enumerate(predicciones)]
            max_error = max(errores) if errores else 1.0
            
            # Calcula pérdidas normalizadas
            if self.loss == 'linear':
                perdidas = [e / max_error for e in errores]
            elif self.loss == 'square':
                perdidas = [(e / max_error) ** 2 for e in errores]
            elif self.loss == 'exponential':
                perdidas = [1 - math.exp(-e / max_error) for e in errores]
            else:
                perdidas = [e / max_error for e in errores]
            
            # Calcula el error promedio ponderado
            error_promedio = sum(p * l for p, l in zip(pesos, perdidas))
            
            # Si el error es muy alto, detén el entrenamiento
            if error_promedio >= 0.5:
                break
            
            # Calcula alpha
            beta = error_promedio / (1 - error_promedio)
            alpha = self.learning_rate * math.log(1 / beta)
            
            # Actualiza pesos
            pesos = [p * (beta ** (1 - l)) for p, l in zip(pesos, perdidas)]
            
            # Normaliza pesos
            suma_pesos = sum(pesos)
            pesos = [p / suma_pesos for p in pesos]
            
            # Guarda el estimador y su peso
            self.estimadores.append(estimador)
            self.alphas.append(alpha)
            self.historial_errores.append(error_promedio)
            
            # Verifica convergencia
            if error_promedio < 1e-10:
                break
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice usando el ensemble ponderado"""
        if not self.estimadores:
            return [0.0] * len(X)
        
        n_muestras = len(X)
        predicciones_ponderadas = [0.0] * n_muestras
        
        for estimador, alpha in zip(self.estimadores, self.alphas):
            pred = estimador.predecir(X)
            
            for i in range(n_muestras):
                predicciones_ponderadas[i] += alpha * pred[i]
        
        return predicciones_ponderadas

class RegresorBaseAdaBoost:
    """Regresor base simple para AdaBoost de regresión"""
    
    def __init__(self):
        self.entrenado = False
        self.umbral = 0.0
        self.feature_idx = 0
        self.valor_izquierda = 0.0
        self.valor_derecha = 0.0
    
    def ajustar(self, X: List[List[float]], y: List[float], pesos: List[float]) -> None:
        """Entrena el regresor base"""
        if len(X) == 0:
            return
        
        n_features = len(X[0])
        mejor_error = float('inf')
        mejor_configuracion = None
        
        # Busca la mejor división simple
        for feature_idx in range(n_features):
            valores = [muestra[feature_idx] for muestra in X]
            valores_unicos = sorted(set(valores))
            
            for umbral in valores_unicos[:-1]:  # Excluye el último valor
                # Divide los datos
                X_izq, y_izq, X_der, y_der = self._dividir_datos(X, y, feature_idx, umbral)
                
                if len(y_izq) == 0 or len(y_der) == 0:
                    continue
                
                # Calcula valores de predicción
                valor_izq = sum(y_izq) / len(y_izq) if y_izq else 0.0
                valor_der = sum(y_der) / len(y_der) if y_der else 0.0
                
                # Calcula error ponderado
                error = self._calcular_error_ponderado(X, y, pesos, feature_idx, umbral, valor_izq, valor_der)
                
                if error < mejor_error:
                    mejor_error = error
                    mejor_configuracion = (feature_idx, umbral, valor_izq, valor_der)
        
        if mejor_configuracion:
            self.feature_idx, self.umbral, self.valor_izquierda, self.valor_derecha = mejor_configuracion
            self.entrenado = True
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice valores continuos"""
        if not self.entrenado:
            return [0.0] * len(X)
        
        predicciones = []
        for muestra in X:
            valor = muestra[self.feature_idx]
            
            if valor <= self.umbral:
                predicciones.append(self.valor_izquierda)
            else:
                predicciones.append(self.valor_derecha)
        
        return predicciones
    
    def _dividir_datos(self, X: List[List[float]], y: List[float], 
                       feature_idx: int, umbral: float) -> Tuple:
        """Divide los datos según un umbral"""
        X_izquierda, y_izquierda = [], []
        X_derecha, y_derecha = [], []
        
        for i, muestra in enumerate(X):
            if muestra[feature_idx] <= umbral:
                X_izquierda.append(muestra)
                y_izquierda.append(y[i])
            else:
                X_derecha.append(muestra)
                y_derecha.append(y[i])
        
        return X_izquierda, y_izquierda, X_derecha, y_derecha
    
    def _calcular_error_ponderado(self, X: List[List[float]], y: List[float], 
                                 pesos: List[float], feature_idx: int, umbral: float,
                                 valor_izq: float, valor_der: float) -> float:
        """Calcula el error ponderado para una configuración"""
        error = 0.0
        
        for i, muestra in enumerate(X):
            valor = muestra[feature_idx]
            
            if valor <= umbral:
                pred = valor_izq
            else:
                pred = valor_der
            
            error += pesos[i] * abs(y[i] - pred)
        
        return error

# Ejemplo de uso
if __name__ == "__main__":
    print("=== ADABOOST IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo para clasificación
    X_clasificacion = [
        [1, 2], [2, 3], [3, 4], [4, 5],
        [5, 6], [6, 7], [7, 8], [8, 9]
    ]
    y_clasificacion = [0, 0, 0, 0, 1, 1, 1, 1]
    
    print("1. PRUEBA DE ADABOOST PARA CLASIFICACIÓN:")
    print("Datos de entrenamiento:")
    for i, (x, y) in enumerate(zip(X_clasificacion, y_clasificacion)):
        print(f"Muestra {i}: {x} -> Clase {y}")
    
    # Entrena AdaBoost
    adaboost_clf = ClasificadorAdaBoost(n_estimadores=10, random_state=42)
    adaboost_clf.ajustar(X_clasificacion, y_clasificacion)
    
    # Predice
    predicciones = adaboost_clf.predecir(X_clasificacion)
    print(f"\nPredicciones: {predicciones}")
    
    # Estadísticas del entrenamiento
    stats = adaboost_clf.obtener_estadisticas_entrenamiento()
    print(f"\nEstadísticas del entrenamiento:")
    print(f"- Estimadores entrenados: {stats['n_estimadores_entrenados']}")
    print(f"- Convergencia: {stats['convergencia']}")
    print(f"- Errores por iteración: {[f'{e:.4f}' for e in stats['errores_por_iteracion']]}")
    
    # Importancia de features
    importancias = adaboost_clf.obtener_importancia_features()
    print(f"\nImportancia de features: {importancias}")
    
    print("\n" + "="*60)
    
    # Datos de ejemplo para regresión
    X_regresion = [
        [1], [2], [3], [4], [5], [6], [7], [8]
    ]
    y_regresion = [2.1, 4.2, 6.1, 8.3, 10.2, 12.1, 14.3, 16.2]
    
    print("\n2. PRUEBA DE ADABOOST PARA REGRESIÓN:")
    print("Datos de entrenamiento:")
    for i, (x, y) in enumerate(zip(X_regresion, y_regresion)):
        print(f"Muestra {i}: {x} -> Valor {y}")
    
    # Entrena AdaBoost para regresión
    adaboost_reg = AdaBoostRegresion(n_estimadores=10, random_state=42)
    adaboost_reg.ajustar(X_regresion, y_regresion)
    
    # Predice
    predicciones_reg = adaboost_reg.predecir(X_regresion)
    print(f"\nPredicciones: {[f'{p:.2f}' for p in predicciones_reg]}")
    
    # Calcula error
    errores = [abs(y_true - y_pred) for y_true, y_pred in zip(y_regresion, predicciones_reg)]
    error_promedio = sum(errores) / len(errores)
    print(f"Error promedio: {error_promedio:.4f}")
    
    print("\n" + "="*60)
    
    # Comparación con clasificador base
    print("\n3. COMPARACIÓN CON CLASIFICADOR BASE:")
    
    # Clasificador base
    clasificador_base = ClasificadorBaseAdaBoost(max_depth=1)
    clasificador_base.ajustar(X_clasificacion, y_clasificacion, [1.0/len(X_clasificacion)]*len(X_clasificacion))
    pred_base = clasificador_base.predecir(X_clasificacion)
    
    # Convierte predicciones de AdaBoost a formato original
    pred_adaboost_original = []
    for pred in predicciones:
        pred_adaboost_original.append(1 if pred == 1 else 0)
    
    print(f"Clasificador Base: {pred_base}")
    print(f"AdaBoost:          {pred_adaboost_original}")
    
    # Calcula accuracy
    def calcular_accuracy(pred, y_true):
        return sum(1 for p, y in zip(pred, y_true) if p == y) / len(y_true)
    
    accuracy_base = calcular_accuracy(pred_base, y_clasificacion)
    accuracy_adaboost = calcular_accuracy(pred_adaboost_original, y_clasificacion)
    
    print(f"\nAccuracy Base:    {accuracy_base:.4f}")
    print(f"Accuracy AdaBoost: {accuracy_adaboost:.4f}")
    
    # Análisis de evolución de pesos
    print(f"\n4. ANÁLISIS DE EVOLUCIÓN DE PESOS:")
    print(f"Los pesos de las muestras evolucionan durante el entrenamiento:")
    for i, pesos in enumerate(adaboost_clf.historial_pesos[:3]):  # Solo primeras 3 iteraciones
        print(f"Iteración {i}: {[f'{p:.4f}' for p in pesos]}")
    
    print(f"\nLos alphas de los estimadores:")
    for i, alpha in enumerate(adaboost_clf.alphas):
        print(f"Estimador {i}: alpha = {alpha:.4f}")

