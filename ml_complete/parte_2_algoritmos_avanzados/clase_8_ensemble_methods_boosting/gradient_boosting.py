# Gradient Boosting Machines (GBM) Implementación
# Clase 8: Ensemble Methods y Boosting
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import random
from fundamentos_ensemble import EvaluadorDiversidad

@dataclass
class EstimadorGBM:
    """Representa un estimador en el ensemble de Gradient Boosting"""
    modelo: Any
    peso: float
    error: float
    gradientes: List[float]

class FuncionPerdida:
    """Funciones de pérdida para Gradient Boosting"""
    
    @staticmethod
    def mse(y_true: List[float], y_pred: List[float]) -> Tuple[float, List[float]]:
        """Mean Squared Error y sus gradientes"""
        if len(y_true) != len(y_pred):
            raise ValueError("y_true y y_pred deben tener la misma longitud")
        
        # Calcula MSE
        error = sum((y_true[i] - y_pred[i]) ** 2 for i in range(len(y_true))) / len(y_true)
        
        # Calcula gradientes (derivada de MSE respecto a y_pred)
        gradientes = [-2 * (y_true[i] - y_pred[i]) for i in range(len(y_true))]
        
        return error, gradientes
    
    @staticmethod
    def mae(y_true: List[float], y_pred: List[float]) -> Tuple[float, List[float]]:
        """Mean Absolute Error y sus gradientes"""
        if len(y_true) != len(y_pred):
            raise ValueError("y_true y y_pred deben tener la misma longitud")
        
        # Calcula MAE
        error = sum(abs(y_true[i] - y_pred[i]) for i in range(len(y_true))) / len(y_true)
        
        # Calcula gradientes (derivada de MAE respecto a y_pred)
        gradientes = []
        for i in range(len(y_true)):
            if y_true[i] > y_pred[i]:
                gradientes.append(-1)
            elif y_true[i] < y_pred[i]:
                gradientes.append(1)
            else:
                gradientes.append(0)
        
        return error, gradientes
    
    @staticmethod
    def huber(y_true: List[float], y_pred: List[float], delta: float = 1.0) -> Tuple[float, List[float]]:
        """Huber Loss y sus gradientes"""
        if len(y_true) != len(y_pred):
            raise ValueError("y_true y y_pred deben tener la misma longitud")
        
        error_total = 0.0
        gradientes = []
        
        for i in range(len(y_true)):
            residual = y_true[i] - y_pred[i]
            abs_residual = abs(residual)
            
            if abs_residual <= delta:
                # Región cuadrática
                error_total += 0.5 * residual ** 2
                gradientes.append(-residual)
            else:
                # Región lineal
                error_total += delta * abs_residual - 0.5 * delta ** 2
                if residual > 0:
                    gradientes.append(-delta)
                else:
                    gradientes.append(delta)
        
        error = error_total / len(y_true)
        return error, gradientes
    
    @staticmethod
    def log_loss(y_true: List[int], y_pred: List[float]) -> Tuple[float, List[float]]:
        """Log Loss para clasificación binaria y sus gradientes"""
        if len(y_true) != len(y_pred):
            raise ValueError("y_true y y_pred deben tener la misma longitud")
        
        error_total = 0.0
        gradientes = []
        
        for i in range(len(y_true)):
            # Convierte y_true a {0, 1} si es necesario
            y_i = 1 if y_true[i] > 0 else 0
            
            # Asegura que y_pred esté en (0, 1)
            p_i = max(min(y_pred[i], 1 - 1e-15), 1e-15)
            
            # Log loss
            if y_i == 1:
                error_total += -math.log(p_i)
            else:
                error_total += -math.log(1 - p_i)
            
            # Gradiente
            gradientes.append(p_i - y_i)
        
        error = error_total / len(y_true)
        return error, gradientes

class RegresorBaseGBM:
    """Regresor base simple para Gradient Boosting"""
    
    def __init__(self, max_depth: int = 3):
        self.max_depth = max_depth
        self.entrenado = False
        self.arbol = None
    
    def ajustar(self, X: List[List[float]], gradientes: List[float]) -> None:
        """Entrena el regresor base para predecir gradientes"""
        if len(X) == 0:
            return
        
        # Crea un árbol de regresión simple
        self.arbol = ArbolRegresionSimple(max_depth=self.max_depth)
        self.arbol.ajustar(X, gradientes)
        self.entrenado = True
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice valores"""
        if not self.entrenado or not self.arbol:
            return [0.0] * len(X)
        
        return self.arbol.predecir(X)

class ArbolRegresionSimple:
    """Árbol de regresión simple para GBM"""
    
    def __init__(self, max_depth: int = 3):
        self.max_depth = max_depth
        self.raiz = None
    
    def ajustar(self, X: List[List[float]], y: List[float]) -> None:
        """Entrena el árbol"""
        if not X:
            return
        
        self.raiz = self._construir_nodo(X, y, depth=0)
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice valores"""
        if not self.raiz:
            return [0.0] * len(X)
        
        predicciones = []
        for muestra in X:
            pred = self._predecir_muestra(muestra, self.raiz)
            predicciones.append(pred)
        
        return predicciones
    
    def _construir_nodo(self, X: List[List[float]], y: List[float], depth: int) -> Dict:
        """Construye un nodo del árbol recursivamente"""
        if depth >= self.max_depth or len(X) <= 1:
            return self._crear_nodo_hoja(y)
        
        # Encuentra la mejor división
        mejor_division = self._encontrar_mejor_division(X, y)
        
        if mejor_division is None:
            return self._crear_nodo_hoja(y)
        
        # Divide los datos
        feature_idx = mejor_division['feature_idx']
        umbral = mejor_division['umbral']
        
        X_izq, y_izq, X_der, y_der = self._dividir_datos(X, y, feature_idx, umbral)
        
        # Construye nodos hijos
        nodo_izq = self._construir_nodo(X_izq, y_izq, depth + 1)
        nodo_der = self._construir_nodo(X_der, y_der, depth + 1)
        
        return {
            'tipo': 'division',
            'feature_idx': feature_idx,
            'umbral': umbral,
            'izquierda': nodo_izq,
            'derecha': nodo_der
        }
    
    def _encontrar_mejor_division(self, X: List[List[float]], y: List[float]) -> Optional[Dict]:
        """Encuentra la mejor división posible"""
        mejor_division = None
        mejor_reduccion = -1
        
        n_features = len(X[0]) if X else 0
        
        for feature_idx in range(n_features):
            valores = [muestra[feature_idx] for muestra in X]
            valores_unicos = sorted(set(valores))
            
            for umbral in valores_unicos[:-1]:
                # Divide los datos
                X_izq, y_izq, X_der, y_der = self._dividir_datos(X, y, feature_idx, umbral)
                
                if len(y_izq) == 0 or len(y_der) == 0:
                    continue
                
                # Calcula reducción de varianza
                varianza_inicial = self._calcular_varianza(y)
                varianza_izq = self._calcular_varianza(y_izq)
                varianza_der = self._calcular_varianza(y_der)
                
                n_total = len(y)
                n_izq = len(y_izq)
                n_der = len(y_der)
                
                reduccion = varianza_inicial - (n_izq/n_total * varianza_izq + n_der/n_total * varianza_der)
                
                if reduccion > mejor_reduccion:
                    mejor_reduccion = reduccion
                    mejor_division = {
                        'feature_idx': feature_idx,
                        'umbral': umbral,
                        'reduccion': reduccion
                    }
        
        return mejor_division
    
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
    
    def _calcular_varianza(self, y: List[float]) -> float:
        """Calcula la varianza de una lista de valores"""
        if len(y) <= 1:
            return 0.0
        
        media = sum(y) / len(y)
        varianza = sum((valor - media) ** 2 for valor in y) / len(y)
        return varianza
    
    def _crear_nodo_hoja(self, y: List[float]) -> Dict:
        """Crea un nodo hoja"""
        valor_medio = sum(y) / len(y) if y else 0.0
        return {
            'tipo': 'hoja',
            'valor': valor_medio,
            'n_muestras': len(y)
        }
    
    def _predecir_muestra(self, muestra: List[float], nodo: Dict) -> float:
        """Predice una muestra recorriendo el árbol"""
        if nodo['tipo'] == 'hoja':
            return nodo['valor']
        
        feature_idx = nodo['feature_idx']
        umbral = nodo['umbral']
        
        if muestra[feature_idx] <= umbral:
            return self._predecir_muestra(muestra, nodo['izquierda'])
        else:
            return self._predecir_muestra(muestra, nodo['derecha'])

class ClasificadorBaseGBM:
    """Clasificador base simple para Gradient Boosting de clasificación"""
    
    def __init__(self, max_depth: int = 3):
        self.max_depth = max_depth
        self.entrenado = False
        self.arbol = None
    
    def ajustar(self, X: List[List[float]], gradientes: List[float]) -> None:
        """Entrena el clasificador base para predecir gradientes"""
        if len(X) == 0:
            return
        
        # Crea un árbol de regresión para predecir gradientes
        self.arbol = ArbolRegresionSimple(max_depth=self.max_depth)
        self.arbol.ajustar(X, gradientes)
        self.entrenado = True
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice valores (gradientes)"""
        if not self.entrenado or not self.arbol:
            return [0.0] * len(X)
        
        return self.arbol.predecir(X)

class GradientBoostingRegresion:
    """Implementación de Gradient Boosting para regresión"""
    
    def __init__(self, 
                 n_estimadores: int = 100,
                 learning_rate: float = 0.1,
                 max_depth: int = 3,
                 subsample: float = 1.0,
                 random_state: int = 42):
        """
        Args:
            n_estimadores: Número de estimadores en el ensemble
            learning_rate: Tasa de aprendizaje (shrinkage)
            max_depth: Profundidad máxima de cada árbol
            subsample: Proporción de muestras para cada estimador
            random_state: Semilla para reproducibilidad
        """
        self.n_estimadores = n_estimadores
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.subsample = subsample
        self.random_state = random_state
        
        self.estimadores = []
        self.historial_errores = []
        self.funcion_perdida = FuncionPerdida.mse
        
        random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List[float]) -> None:
        """Entrena el ensemble de Gradient Boosting"""
        if len(X) == 0:
            return
        
        n_muestras = len(X)
        
        # Inicializa predicciones con la media de y
        predicciones = [sum(y) / n_muestras] * n_muestras
        
        for t in range(self.n_estimadores):
            # Calcula gradientes
            error, gradientes = self.funcion_perdida(y, predicciones)
            
            # Guarda el error
            self.historial_errores.append(error)
            
            # Crea y entrena el estimador base
            estimador = RegresorBaseGBM(max_depth=self.max_depth)
            
            # Submuestreo si es necesario
            if self.subsample < 1.0:
                indices = random.sample(range(n_muestras), int(n_muestras * self.subsample))
                X_sub = [X[i] for i in indices]
                gradientes_sub = [gradientes[i] for i in indices]
                estimador.ajustar(X_sub, gradientes_sub)
            else:
                estimador.ajustar(X, gradientes)
            
            # Predice con el estimador actual
            pred_estimador = estimador.predecir(X)
            
            # Actualiza predicciones
            for i in range(n_muestras):
                predicciones[i] += self.learning_rate * pred_estimador[i]
            
            # Guarda el estimador
            self.estimadores.append(estimador)
            
            # Verifica convergencia
            if error < 1e-10:
                break
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice usando el ensemble"""
        if not self.estimadores:
            return [0.0] * len(X)
        
        n_muestras = len(X)
        predicciones = [0.0] * n_muestras
        
        # Aplica todos los estimadores
        for estimador in self.estimadores:
            pred = estimador.predecir(X)
            for i in range(n_muestras):
                predicciones[i] += self.learning_rate * pred[i]
        
        return predicciones
    
    def obtener_estadisticas_entrenamiento(self) -> Dict[str, Any]:
        """Retorna estadísticas del entrenamiento"""
        return {
            'n_estimadores_entrenados': len(self.estimadores),
            'errores_por_iteracion': self.historial_errores.copy(),
            'convergencia': len(self.historial_errores) < self.n_estimadores
        }

class GradientBoostingClasificacion:
    """Implementación de Gradient Boosting para clasificación binaria"""
    
    def __init__(self, 
                 n_estimadores: int = 100,
                 learning_rate: float = 0.1,
                 max_depth: int = 3,
                 subsample: float = 1.0,
                 random_state: int = 42):
        """
        Args:
            n_estimadores: Número de estimadores en el ensemble
            learning_rate: Tasa de aprendizaje (shrinkage)
            max_depth: Profundidad máxima de cada árbol
            subsample: Proporción de muestras para cada estimador
            random_state: Semilla para reproducibilidad
        """
        self.n_estimadores = n_estimadores
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.subsample = subsample
        self.random_state = random_state
        
        self.estimadores = []
        self.historial_errores = []
        self.funcion_perdida = FuncionPerdida.log_loss
        
        random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena el ensemble de Gradient Boosting para clasificación"""
        if len(X) == 0:
            return
        
        # Convierte labels a {0, 1} si es necesario
        y_binario = self._convertir_labels_binarios(y)
        
        n_muestras = len(X)
        
        # Inicializa predicciones con log-odds de la clase mayoritaria
        n_clase_1 = sum(y_binario)
        p_clase_1 = n_clase_1 / n_muestras
        log_odds = math.log(p_clase_1 / (1 - p_clase_1)) if p_clase_1 > 0 and p_clase_1 < 1 else 0.0
        
        predicciones = [log_odds] * n_muestras
        
        for t in range(self.n_estimadores):
            # Convierte log-odds a probabilidades
            probabilidades = [1.0 / (1.0 + math.exp(-pred)) for pred in predicciones]
            
            # Calcula gradientes
            error, gradientes = self.funcion_perdida(y_binario, probabilidades)
            
            # Guarda el error
            self.historial_errores.append(error)
            
            # Crea y entrena el estimador base
            estimador = ClasificadorBaseGBM(max_depth=self.max_depth)
            
            # Submuestreo si es necesario
            if self.subsample < 1.0:
                indices = random.sample(range(n_muestras), int(n_muestras * self.subsample))
                X_sub = [X[i] for i in indices]
                gradientes_sub = [gradientes[i] for i in indices]
                estimador.ajustar(X_sub, gradientes_sub)
            else:
                estimador.ajustar(X, gradientes)
            
            # Predice con el estimador actual
            pred_estimador = estimador.predecir(X)
            
            # Actualiza predicciones
            for i in range(n_muestras):
                predicciones[i] += self.learning_rate * pred_estimador[i]
            
            # Guarda el estimador
            self.estimadores.append(estimador)
            
            # Verifica convergencia
            if error < 1e-10:
                break
    
    def predecir(self, X: List[List[float]]) -> List[int]:
        """Predice las clases"""
        if not self.estimadores:
            return [0] * len(X)
        
        # Obtiene log-odds
        log_odds = self._obtener_log_odds(X)
        
        # Convierte a clases
        predicciones = []
        for lo in log_odds:
            if lo > 0:
                predicciones.append(1)
            else:
                predicciones.append(0)
        
        return predicciones
    
    def predecir_proba(self, X: List[List[float]]) -> List[List[float]]:
        """Predice probabilidades"""
        if not self.estimadores:
            return [[0.5, 0.5]] * len(X)
        
        # Obtiene log-odds
        log_odds = self._obtener_log_odds(X)
        
        # Convierte a probabilidades
        probabilidades = []
        for lo in log_odds:
            prob_positiva = 1.0 / (1.0 + math.exp(-lo))
            prob_negativa = 1.0 - prob_positiva
            probabilidades.append([prob_negativa, prob_positiva])
        
        return probabilidades
    
    def _obtener_log_odds(self, X: List[List[float]]) -> List[float]:
        """Obtiene los log-odds para las muestras"""
        if not self.estimadores:
            return [0.0] * len(X)
        
        n_muestras = len(X)
        log_odds = [0.0] * n_muestras
        
        # Aplica todos los estimadores
        for estimador in self.estimadores:
            pred = estimador.predecir(X)
            for i in range(n_muestras):
                log_odds[i] += self.learning_rate * pred[i]
        
        return log_odds
    
    def _convertir_labels_binarios(self, y: List) -> List[int]:
        """Convierte labels a formato binario {0, 1}"""
        if not y:
            return []
        
        # Encuentra las clases únicas
        clases_unicas = sorted(set(y))
        
        if len(clases_unicas) != 2:
            raise ValueError("Gradient Boosting de clasificación requiere clasificación binaria")
        
        # Convierte a {0, 1}
        y_binario = []
        for label in y:
            if label == clases_unicas[0]:
                y_binario.append(0)
            else:
                y_binario.append(1)
        
        return y_binario
    
    def obtener_estadisticas_entrenamiento(self) -> Dict[str, Any]:
        """Retorna estadísticas del entrenamiento"""
        return {
            'n_estimadores_entrenados': len(self.estimadores),
            'errores_por_iteracion': self.historial_errores.copy(),
            'convergencia': len(self.historial_errores) < self.n_estimadores
        }

# Ejemplo de uso
if __name__ == "__main__":
    print("=== GRADIENT BOOSTING IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo para regresión
    X_regresion = [
        [1], [2], [3], [4], [5], [6], [7], [8]
    ]
    y_regresion = [2.1, 4.2, 6.1, 8.3, 10.2, 12.1, 14.3, 16.2]
    
    print("1. PRUEBA DE GRADIENT BOOSTING PARA REGRESIÓN:")
    print("Datos de entrenamiento:")
    for i, (x, y) in enumerate(zip(X_regresion, y_regresion)):
        print(f"Muestra {i}: {x} -> Valor {y}")
    
    # Entrena Gradient Boosting para regresión
    gbm_reg = GradientBoostingRegresion(
        n_estimadores=20, 
        learning_rate=0.1, 
        max_depth=3, 
        random_state=42
    )
    gbm_reg.ajustar(X_regresion, y_regresion)
    
    # Predice
    predicciones_reg = gbm_reg.predecir(X_regresion)
    print(f"\nPredicciones: {[f'{p:.2f}' for p in predicciones_reg]}")
    
    # Calcula error
    errores = [abs(y_true - y_pred) for y_true, y_pred in zip(y_regresion, predicciones_reg)]
    error_promedio = sum(errores) / len(errores)
    print(f"Error promedio: {error_promedio:.4f}")
    
    # Estadísticas del entrenamiento
    stats_reg = gbm_reg.obtener_estadisticas_entrenamiento()
    print(f"\nEstadísticas del entrenamiento:")
    print(f"- Estimadores entrenados: {stats_reg['n_estimadores_entrenados']}")
    print(f"- Convergencia: {stats_reg['convergencia']}")
    print(f"- Errores por iteración: {[f'{e:.4f}' for e in stats_reg['errores_por_iteracion'][:5]]}...")
    
    print("\n" + "="*60)
    
    # Datos de ejemplo para clasificación
    X_clasificacion = [
        [1, 2], [2, 3], [3, 4], [4, 5],
        [5, 6], [6, 7], [7, 8], [8, 9]
    ]
    y_clasificacion = [0, 0, 0, 0, 1, 1, 1, 1]
    
    print("\n2. PRUEBA DE GRADIENT BOOSTING PARA CLASIFICACIÓN:")
    print("Datos de entrenamiento:")
    for i, (x, y) in enumerate(zip(X_clasificacion, y_clasificacion)):
        print(f"Muestra {i}: {x} -> Clase {y}")
    
    # Entrena Gradient Boosting para clasificación
    gbm_clf = GradientBoostingClasificacion(
        n_estimadores=20, 
        learning_rate=0.1, 
        max_depth=3, 
        random_state=42
    )
    gbm_clf.ajustar(X_clasificacion, y_clasificacion)
    
    # Predice
    predicciones_clf = gbm_clf.predecir(X_clasificacion)
    print(f"\nPredicciones: {predicciones_clf}")
    
    # Probabilidades
    probabilidades = gbm_clf.predecir_proba(X_clasificacion)
    print(f"\nProbabilidades:")
    for i, prob in enumerate(probabilidades):
        print(f"Muestra {i}: P(Clase 0) = {prob[0]:.3f}, P(Clase 1) = {prob[1]:.3f}")
    
    # Estadísticas del entrenamiento
    stats_clf = gbm_clf.obtener_estadisticas_entrenamiento()
    print(f"\nEstadísticas del entrenamiento:")
    print(f"- Estimadores entrenados: {stats_clf['n_estimadores_entrenados']}")
    print(f"- Convergencia: {stats_clf['convergencia']}")
    print(f"- Errores por iteración: {[f'{e:.4f}' for e in stats_clf['errores_por_iteracion'][:5]]}...")
    
    print("\n" + "="*60)
    
    # Comparación de funciones de pérdida
    print("\n3. COMPARACIÓN DE FUNCIONES DE PÉRDIDA:")
    
    # Datos de ejemplo
    y_true = [1, 2, 3, 4, 5]
    y_pred = [1.1, 1.9, 3.1, 3.9, 5.1]
    
    # MSE
    error_mse, grad_mse = FuncionPerdida.mse(y_true, y_pred)
    print(f"MSE: {error_mse:.4f}")
    print(f"Gradientes MSE: {[f'{g:.2f}' for g in grad_mse]}")
    
    # MAE
    error_mae, grad_mae = FuncionPerdida.mae(y_true, y_pred)
    print(f"\nMAE: {error_mae:.4f}")
    print(f"Gradientes MAE: {[f'{g:.2f}' for g in grad_mae]}")
    
    # Huber
    error_huber, grad_huber = FuncionPerdida.huber(y_true, y_pred, delta=1.0)
    print(f"\nHuber (δ=1.0): {error_huber:.4f}")
    print(f"Gradientes Huber: {[f'{g:.2f}' for g in grad_huber]}")
    
    print("\n" + "="*60)
    
    # Análisis de convergencia
    print("\n4. ANÁLISIS DE CONVERGENCIA:")
    
    print("Regresión:")
    if len(stats_reg['errores_por_iteracion']) > 1:
        ultimo_error = stats_reg['errores_por_iteracion'][-1]
        penultimo_error = stats_reg['errores_por_iteracion'][-2]
        mejora = penultimo_error - ultimo_error
        print(f"- Último error: {ultimo_error:.6f}")
        print(f"- Mejora: {mejora:.6f}")
        if mejora < 1e-6:
            print("- El modelo ha convergido")
        else:
            print("- El modelo aún está mejorando")
    
    print("\nClasificación:")
    if len(stats_clf['errores_por_iteracion']) > 1:
        ultimo_error = stats_clf['errores_por_iteracion'][-1]
        penultimo_error = stats_clf['errores_por_iteracion'][-2]
        mejora = penultimo_error - ultimo_error
        print(f"- Último error: {ultimo_error:.6f}")
        print(f"- Mejora: {mejora:.6f}")
        if mejora < 1e-6:
            print("- El modelo ha convergido")
        else:
            print("- El modelo aún está mejorando")

