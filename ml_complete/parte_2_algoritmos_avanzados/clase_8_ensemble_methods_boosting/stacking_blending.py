# Stacking y Blending Implementación
# Clase 8: Ensemble Methods y Boosting
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import random
import math
from fundamentos_ensemble import CombinadorModelos, EvaluadorDiversidad

@dataclass
class ModeloStacking:
    """Representa un modelo en el ensemble de Stacking"""
    nombre: str
    modelo: Any
    predicciones_train: List[float]
    predicciones_val: List[float]
    peso: float = 1.0

@dataclass
class ResultadoStacking:
    """Resultado del proceso de Stacking"""
    predicciones_finales: List[float]
    pesos_meta_learner: List[float]
    score_meta_learner: float
    diversidad_ensemble: float

class StackingEnsemble:
    """Implementación de Stacking (Stacked Generalization)"""
    
    def __init__(self, 
                 modelos_base: List[Tuple[str, Any]],
                 meta_learner: Any,
                 cv_folds: int = 5,
                 random_state: int = 42):
        """
        Args:
            modelos_base: Lista de tuplas (nombre, modelo)
            meta_learner: Modelo que combina las predicciones
            cv_folds: Número de folds para validación cruzada
            random_state: Semilla para reproducibilidad
        """
        self.modelos_base = modelos_base
        self.meta_learner = meta_learner
        self.cv_folds = cv_folds
        self.random_state = random_state
        
        self.modelos_entrenados = []
        self.meta_learner_entrenado = None
        self.historial_scores = []
        
        random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena el ensemble de Stacking"""
        if len(X) == 0:
            return
        
        n_muestras = len(X)
        
        # Genera índices para validación cruzada
        indices_cv = self._generar_indices_cv(n_muestras)
        
        # Matriz para almacenar predicciones de validación cruzada
        predicciones_cv = [[0.0] * n_muestras for _ in range(len(self.modelos_base))]
        
        print(f"Entrenando {len(self.modelos_base)} modelos base con {self.cv_folds}-fold CV...")
        
        # Entrena cada modelo base con validación cruzada
        for i, (nombre, modelo) in enumerate(self.modelos_base):
            print(f"Entrenando modelo base: {nombre}")
            
            # Predicciones de validación cruzada
            pred_cv = self._entrenar_con_cv(modelo, X, y, indices_cv)
            predicciones_cv[i] = pred_cv
            
            # Entrena el modelo con todos los datos
            modelo_completo = self._clonar_modelo(modelo)
            modelo_completo.ajustar(X, y)
            
            # Predicciones en datos de entrenamiento
            pred_train = self._predecir_modelo(modelo_completo, X)
            
            # Guarda el modelo entrenado
            modelo_stack = ModeloStacking(
                nombre=nombre,
                modelo=modelo_completo,
                predicciones_train=pred_train,
                predicciones_val=pred_cv
            )
            self.modelos_entrenados.append(modelo_stack)
        
        # Prepara datos para el meta-learner
        X_meta = self._preparar_datos_meta(predicciones_cv)
        
        print("Entrenando meta-learner...")
        
        # Entrena el meta-learner
        self.meta_learner_entrenado = self._clonar_modelo(self.meta_learner)
        self.meta_learner_entrenado.ajustar(X_meta, y)
        
        # Evalúa el meta-learner
        score_meta = self._evaluar_meta_learner(X_meta, y)
        self.historial_scores.append(score_meta)
        
        print(f"Meta-learner entrenado. Score: {score_meta:.4f}")
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice usando el ensemble de Stacking"""
        if not self.modelos_entrenados or not self.meta_learner_entrenado:
            return [0.0] * len(X)
        
        # Obtiene predicciones de todos los modelos base
        predicciones_base = []
        for modelo_stack in self.modelos_entrenados:
            pred = self._predecir_modelo(modelo_stack.modelo, X)
            predicciones_base.append(pred)
        
        # Prepara datos para el meta-learner
        X_meta = self._preparar_datos_meta(predicciones_base)
        
        # Predice con el meta-learner
        predicciones_finales = self._predecir_modelo(self.meta_learner_entrenado, X_meta)
        
        return predicciones_finales
    
    def predecir_proba(self, X: List[List[float]]) -> List[List[float]]:
        """Predice probabilidades (si el meta-learner las soporta)"""
        if not self.modelos_entrenados or not self.meta_learner_entrenado:
            return [[0.5, 0.5]] * len(X)
        
        # Obtiene predicciones de todos los modelos base
        predicciones_base = []
        for modelo_stack in self.modelos_entrenados:
            pred = self._predecir_modelo(modelo_stack.modelo, X)
            predicciones_base.append(pred)
        
        # Prepara datos para el meta-learner
        X_meta = self._preparar_datos_meta(predicciones_base)
        
        # Predice probabilidades con el meta-learner
        try:
            probabilidades = self._predecir_proba_modelo(self.meta_learner_entrenado, X_meta)
            return probabilidades
        except:
            # Si no soporta probabilidades, convierte predicciones
            predicciones = self._predecir_modelo(self.meta_learner_entrenado, X_meta)
            return self._convertir_a_probabilidades(predicciones)
    
    def _generar_indices_cv(self, n_muestras: int) -> List[Tuple[List[int], List[int]]]:
        """Genera índices para validación cruzada"""
        indices = list(range(n_muestras))
        random.shuffle(indices)
        
        fold_size = n_muestras // self.cv_folds
        indices_cv = []
        
        for i in range(self.cv_folds):
            start_idx = i * fold_size
            end_idx = start_idx + fold_size if i < self.cv_folds - 1 else n_muestras
            
            val_indices = indices[start_idx:end_idx]
            train_indices = indices[:start_idx] + indices[end_idx:]
            
            indices_cv.append((train_indices, val_indices))
        
        return indices_cv
    
    def _entrenar_con_cv(self, modelo: Any, X: List[List[float]], y: List, 
                         indices_cv: List[Tuple[List[int], List[int]]]) -> List[float]:
        """Entrena un modelo con validación cruzada"""
        n_muestras = len(X)
        predicciones_cv = [0.0] * n_muestras
        contador_predicciones = [0] * n_muestras
        
        for train_idx, val_idx in indices_cv:
            # Divide los datos
            X_train = [X[i] for i in train_idx]
            y_train = [y[i] for i in train_idx]
            X_val = [X[i] for i in val_idx]
            
            # Entrena el modelo
            modelo_cv = self._clonar_modelo(modelo)
            modelo_cv.ajustar(X_train, y_train)
            
            # Predice en validación
            pred_val = self._predecir_modelo(modelo_cv, X_val)
            
            # Almacena predicciones
            for i, pred in zip(val_idx, pred_val):
                predicciones_cv[i] += pred
                contador_predicciones[i] += 1
        
        # Promedia predicciones
        for i in range(n_muestras):
            if contador_predicciones[i] > 0:
                predicciones_cv[i] /= contador_predicciones[i]
        
        return predicciones_cv
    
    def _preparar_datos_meta(self, predicciones_base: List[List[float]]) -> List[List[float]]:
        """Prepara datos para el meta-learner"""
        n_muestras = len(predicciones_base[0])
        X_meta = []
        
        for i in range(n_muestras):
            muestra_meta = [pred[i] for pred in predicciones_base]
            X_meta.append(muestra_meta)
        
        return X_meta
    
    def _clonar_modelo(self, modelo: Any) -> Any:
        """Clona un modelo (implementación simple)"""
        # En una implementación real, usarías deepcopy o el método clone del modelo
        # Aquí asumimos que el modelo tiene un método copy o podemos crear una nueva instancia
        try:
            return modelo.copy()
        except:
            # Si no tiene método copy, intentamos crear una nueva instancia
            try:
                return type(modelo)()
            except:
                # Fallback: retornamos el mismo modelo (no es ideal)
                return modelo
    
    def _predecir_modelo(self, modelo: Any, X: List[List[float]]) -> List[float]:
        """Predice usando un modelo"""
        try:
            return modelo.predecir(X)
        except:
            # Fallback para diferentes interfaces
            try:
                return modelo.predict(X)
            except:
                return [0.0] * len(X)
    
    def _predecir_proba_modelo(self, modelo: Any, X: List[List[float]]) -> List[List[float]]:
        """Predice probabilidades usando un modelo"""
        try:
            return modelo.predecir_proba(X)
        except:
            try:
                return modelo.predict_proba(X)
            except:
                raise ValueError("El modelo no soporta predicción de probabilidades")
    
    def _evaluar_meta_learner(self, X_meta: List[List[float]], y: List) -> float:
        """Evalúa el meta-learner"""
        try:
            predicciones = self._predecir_modelo(self.meta_learner_entrenado, X_meta)
            return self._calcular_score(y, predicciones)
        except:
            return 0.0
    
    def _calcular_score(self, y_true: List, y_pred: List[float]) -> float:
        """Calcula el score del modelo"""
        if len(y_true) != len(y_pred):
            return 0.0
        
        # Calcula R² para regresión o accuracy para clasificación
        if isinstance(y_true[0], (int, float)) and isinstance(y_pred[0], (int, float)):
            # Regresión: R²
            return self._calcular_r2(y_true, y_pred)
        else:
            # Clasificación: Accuracy
            return self._calcular_accuracy(y_true, y_pred)
    
    def _calcular_r2(self, y_true: List[float], y_pred: List[float]) -> float:
        """Calcula R²"""
        if len(y_true) <= 1:
            return 0.0
        
        media_y = sum(y_true) / len(y_true)
        ss_tot = sum((y - media_y) ** 2 for y in y_true)
        ss_res = sum((y_true[i] - y_pred[i]) ** 2 for i in range(len(y_true)))
        
        if ss_tot == 0:
            return 0.0
        
        return 1 - (ss_res / ss_tot)
    
    def _calcular_accuracy(self, y_true: List, y_pred: List[float]) -> float:
        """Calcula accuracy para clasificación"""
        if len(y_true) != len(y_pred):
            return 0.0
        
        # Convierte predicciones a clases
        y_pred_clases = []
        for pred in y_pred:
            if pred > 0.5:
                y_pred_clases.append(1)
            else:
                y_pred_clases.append(0)
        
        # Calcula accuracy
        correctos = sum(1 for i in range(len(y_true)) if y_true[i] == y_pred_clases[i])
        return correctos / len(y_true)
    
    def _convertir_a_probabilidades(self, predicciones: List[float]) -> List[List[float]]:
        """Convierte predicciones a formato de probabilidades"""
        probabilidades = []
        for pred in predicciones:
            prob_positiva = max(0.0, min(1.0, pred))
            prob_negativa = 1.0 - prob_positiva
            probabilidades.append([prob_negativa, prob_positiva])
        return probabilidades
    
    def obtener_estadisticas(self) -> Dict[str, Any]:
        """Retorna estadísticas del ensemble"""
        return {
            'n_modelos_base': len(self.modelos_entrenados),
            'nombres_modelos': [m.nombre for m in self.modelos_entrenados],
            'score_meta_learner': self.historial_scores[-1] if self.historial_scores else 0.0,
            'cv_folds': self.cv_folds
        }

class BlendingEnsemble:
    """Implementación de Blending (Stacked Generalization con holdout)"""
    
    def __init__(self, 
                 modelos_base: List[Tuple[str, Any]],
                 meta_learner: Any,
                 holdout_ratio: float = 0.3,
                 random_state: int = 42):
        """
        Args:
            modelos_base: Lista de tuplas (nombre, modelo)
            meta_learner: Modelo que combina las predicciones
            holdout_ratio: Proporción de datos para holdout
            random_state: Semilla para reproducibilidad
        """
        self.modelos_base = modelos_base
        self.meta_learner = meta_learner
        self.holdout_ratio = holdout_ratio
        self.random_state = random_state
        
        self.modelos_entrenados = []
        self.meta_learner_entrenado = None
        self.indices_holdout = []
        self.indices_train = []
        
        random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena el ensemble de Blending"""
        if len(X) == 0:
            return
        
        n_muestras = len(X)
        
        # Divide datos en train y holdout
        self._dividir_datos_holdout(n_muestras)
        
        X_train = [X[i] for i in self.indices_train]
        y_train = [y[i] for i in self.indices_train]
        X_holdout = [X[i] for i in self.indices_holdout]
        y_holdout = [y[i] for i in self.indices_holdout]
        
        print(f"Entrenando {len(self.modelos_base)} modelos base...")
        print(f"Train: {len(X_train)} muestras, Holdout: {len(X_holdout)} muestras")
        
        # Entrena cada modelo base con datos de train
        predicciones_holdout = []
        
        for i, (nombre, modelo) in enumerate(self.modelos_base):
            print(f"Entrenando modelo base: {nombre}")
            
            # Entrena con datos de train
            modelo_completo = self._clonar_modelo(modelo)
            modelo_completo.ajustar(X_train, y_train)
            
            # Predice en datos de train y holdout
            pred_train = self._predecir_modelo(modelo_completo, X_train)
            pred_holdout = self._predecir_modelo(modelo_completo, X_holdout)
            
            # Guarda el modelo entrenado
            modelo_stack = ModeloStacking(
                nombre=nombre,
                modelo=modelo_completo,
                predicciones_train=pred_train,
                predicciones_val=pred_holdout
            )
            self.modelos_entrenados.append(modelo_stack)
            predicciones_holdout.append(pred_holdout)
        
        # Prepara datos para el meta-learner
        X_meta = self._preparar_datos_meta(predicciones_holdout)
        
        print("Entrenando meta-learner con datos de holdout...")
        
        # Entrena el meta-learner con datos de holdout
        self.meta_learner_entrenado = self._clonar_modelo(self.meta_learner)
        self.meta_learner_entrenado.ajustar(X_meta, y_holdout)
        
        # Evalúa el meta-learner
        score_meta = self._evaluar_meta_learner(X_meta, y_holdout)
        
        print(f"Meta-learner entrenado. Score en holdout: {score_meta:.4f}")
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice usando el ensemble de Blending"""
        if not self.modelos_entrenados or not self.meta_learner_entrenado:
            return [0.0] * len(X)
        
        # Obtiene predicciones de todos los modelos base
        predicciones_base = []
        for modelo_stack in self.modelos_entrenados:
            pred = self._predecir_modelo(modelo_stack.modelo, X)
            predicciones_base.append(pred)
        
        # Prepara datos para el meta-learner
        X_meta = self._preparar_datos_meta(predicciones_base)
        
        # Predice con el meta-learner
        predicciones_finales = self._predecir_modelo(self.meta_learner_entrenado, X_meta)
        
        return predicciones_finales
    
    def _dividir_datos_holdout(self, n_muestras: int) -> None:
        """Divide los datos en train y holdout"""
        indices = list(range(n_muestras))
        random.shuffle(indices)
        
        n_holdout = int(n_muestras * self.holdout_ratio)
        self.indices_holdout = indices[:n_holdout]
        self.indices_train = indices[n_holdout:]
    
    def _preparar_datos_meta(self, predicciones_base: List[List[float]]) -> List[List[float]]:
        """Prepara datos para el meta-learner"""
        n_muestras = len(predicciones_base[0])
        X_meta = []
        
        for i in range(n_muestras):
            muestra_meta = [pred[i] for pred in predicciones_base]
            X_meta.append(muestra_meta)
        
        return X_meta
    
    def _clonar_modelo(self, modelo: Any) -> Any:
        """Clona un modelo"""
        try:
            return modelo.copy()
        except:
            try:
                return type(modelo)()
            except:
                return modelo
    
    def _predecir_modelo(self, modelo: Any, X: List[List[float]]) -> List[float]:
        """Predice usando un modelo"""
        try:
            return modelo.predecir(X)
        except:
            try:
                return modelo.predict(X)
            except:
                return [0.0] * len(X)
    
    def _evaluar_meta_learner(self, X_meta: List[List[float]], y: List) -> float:
        """Evalúa el meta-learner"""
        try:
            predicciones = self._predecir_modelo(self.meta_learner_entrenado, X_meta)
            return self._calcular_score(y, predicciones)
        except:
            return 0.0
    
    def _calcular_score(self, y_true: List, y_pred: List[float]) -> float:
        """Calcula el score del modelo"""
        if len(y_true) != len(y_pred):
            return 0.0
        
        # Calcula R² para regresión o accuracy para clasificación
        if isinstance(y_true[0], (int, float)) and isinstance(y_pred[0], (int, float)):
            return self._calcular_r2(y_true, y_pred)
        else:
            return self._calcular_accuracy(y_true, y_pred)
    
    def _calcular_r2(self, y_true: List[float], y_pred: List[float]) -> float:
        """Calcula R²"""
        if len(y_true) <= 1:
            return 0.0
        
        media_y = sum(y_true) / len(y_true)
        ss_tot = sum((y - media_y) ** 2 for y in y_true)
        ss_res = sum((y_true[i] - y_pred[i]) ** 2 for i in range(len(y_true)))
        
        if ss_tot == 0:
            return 0.0
        
        return 1 - (ss_res / ss_tot)
    
    def _calcular_accuracy(self, y_true: List, y_pred: List[float]) -> float:
        """Calcula accuracy para clasificación"""
        if len(y_true) != len(y_pred):
            return 0.0
        
        # Convierte predicciones a clases
        y_pred_clases = []
        for pred in y_pred:
            if pred > 0.5:
                y_pred_clases.append(1)
            else:
                y_pred_clases.append(0)
        
        # Calcula accuracy
        correctos = sum(1 for i in range(len(y_true)) if y_true[i] == y_pred_clases[i])
        return correctos / len(y_true)
    
    def obtener_estadisticas(self) -> Dict[str, Any]:
        """Retorna estadísticas del ensemble"""
        return {
            'n_modelos_base': len(self.modelos_entrenados),
            'nombres_modelos': [m.nombre for m in self.modelos_entrenados],
            'holdout_ratio': self.holdout_ratio,
            'n_train': len(self.indices_train),
            'n_holdout': len(self.indices_holdout)
        }

# Modelos base simples para demostración
class RegresorSimple:
    """Regresor simple para demostración"""
    
    def __init__(self, tipo: str = "media"):
        self.tipo = tipo
        self.entrenado = False
        self.valor_medio = 0.0
        self.pendiente = 1.0
    
    def ajustar(self, X: List[List[float]], y: List[float]) -> None:
        """Entrena el modelo"""
        if len(y) == 0:
            return
        
        if self.tipo == "media":
            self.valor_medio = sum(y) / len(y)
        elif self.tipo == "lineal":
            if len(X[0]) > 0:
                # Regresión lineal simple
                x_vals = [x[0] for x in X]
                x_mean = sum(x_vals) / len(x_vals)
                y_mean = sum(y) / len(y)
                
                numerador = sum((x_vals[i] - x_mean) * (y[i] - y_mean) for i in range(len(y)))
                denominador = sum((x_vals[i] - x_mean) ** 2 for i in range(len(y)))
                
                if denominador != 0:
                    self.pendiente = numerador / denominador
                else:
                    self.pendiente = 0.0
                
                self.valor_medio = y_mean - self.pendiente * x_mean
        
        self.entrenado = True
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice valores"""
        if not self.entrenado:
            return [0.0] * len(X)
        
        predicciones = []
        for x in X:
            if self.tipo == "media":
                pred = self.valor_medio
            elif self.tipo == "lineal":
                pred = self.valor_medio + self.pendiente * x[0]
            else:
                pred = 0.0
            
            predicciones.append(pred)
        
        return predicciones

class ClasificadorSimple:
    """Clasificador simple para demostración"""
    
    def __init__(self, tipo: str = "mayoria"):
        self.tipo = tipo
        self.entrenado = False
        self.clase_mayoritaria = 0
        self.umbral = 0.5
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena el modelo"""
        if len(y) == 0:
            return
        
        if self.tipo == "mayoria":
            # Encuentra la clase mayoritaria
            conteo = {}
            for label in y:
                conteo[label] = conteo.get(label, 0) + 1
            
            self.clase_mayoritaria = max(conteo, key=conteo.get)
        
        elif self.tipo == "umbral":
            # Clasificador basado en umbral de la primera feature
            if len(X[0]) > 0:
                valores = [x[0] for x in X]
                self.umbral = sum(valores) / len(valores)
        
        self.entrenado = True
    
    def predecir(self, X: List[List[float]]) -> List[float]:
        """Predice valores"""
        if not self.entrenado:
            return [0.0] * len(X)
        
        predicciones = []
        for x in X:
            if self.tipo == "mayoria":
                pred = float(self.clase_mayoritaria)
            elif self.tipo == "umbral":
                pred = 1.0 if x[0] > self.umbral else 0.0
            else:
                pred = 0.0
            
            predicciones.append(pred)
        
        return predicciones

# Ejemplo de uso
if __name__ == "__main__":
    print("=== STACKING Y BLENDING IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo para regresión
    X_regresion = [
        [1], [2], [3], [4], [5], [6], [7], [8], [9], [10]
    ]
    y_regresion = [2.1, 4.2, 6.1, 8.3, 10.2, 12.1, 14.3, 16.2, 18.1, 20.0]
    
    print("1. PRUEBA DE STACKING PARA REGRESIÓN:")
    print("Datos de entrenamiento:")
    for i, (x, y) in enumerate(zip(X_regresion, y_regresion)):
        print(f"Muestra {i}: {x} -> Valor {y}")
    
    # Define modelos base
    modelos_base_reg = [
        ("Regresor Media", RegresorSimple("media")),
        ("Regresor Lineal", RegresorSimple("lineal")),
        ("Regresor Constante", RegresorSimple("media"))
    ]
    
    # Meta-learner
    meta_learner_reg = RegresorSimple("lineal")
    
    # Entrena Stacking
    stacking_reg = StackingEnsemble(
        modelos_base=modelos_base_reg,
        meta_learner=meta_learner_reg,
        cv_folds=3,
        random_state=42
    )
    stacking_reg.ajustar(X_regresion, y_regresion)
    
    # Predice
    predicciones_stacking = stacking_reg.predecir(X_regresion)
    print(f"\nPredicciones Stacking: {[f'{p:.2f}' for p in predicciones_stacking]}")
    
    # Estadísticas
    stats_stacking = stacking_reg.obtener_estadisticas()
    print(f"\nEstadísticas Stacking:")
    print(f"- Modelos base: {stats_stacking['nombres_modelos']}")
    print(f"- Score meta-learner: {stats_stacking['score_meta_learner']:.4f}")
    print(f"- CV folds: {stats_stacking['cv_folds']}")
    
    print("\n" + "="*60)
    
    # Datos de ejemplo para clasificación
    X_clasificacion = [
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
        [6, 7], [7, 8], [8, 9], [9, 10], [10, 11]
    ]
    y_clasificacion = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]
    
    print("\n2. PRUEBA DE BLENDING PARA CLASIFICACIÓN:")
    print("Datos de entrenamiento:")
    for i, (x, y) in enumerate(zip(X_clasificacion, y_clasificacion)):
        print(f"Muestra {i}: {x} -> Clase {y}")
    
    # Define modelos base
    modelos_base_clf = [
        ("Clasificador Mayoría", ClasificadorSimple("mayoria")),
        ("Clasificador Umbral", ClasificadorSimple("umbral")),
        ("Clasificador Constante", ClasificadorSimple("mayoria"))
    ]
    
    # Meta-learner
    meta_learner_clf = ClasificadorSimple("umbral")
    
    # Entrena Blending
    blending_clf = BlendingEnsemble(
        modelos_base=modelos_base_clf,
        meta_learner=meta_learner_clf,
        holdout_ratio=0.3,
        random_state=42
    )
    blending_clf.ajustar(X_clasificacion, y_clasificacion)
    
    # Predice
    predicciones_blending = blending_clf.predecir(X_clasificacion)
    print(f"\nPredicciones Blending: {[f'{p:.2f}' for p in predicciones_blending]}")
    
    # Estadísticas
    stats_blending = blending_clf.obtener_estadisticas()
    print(f"\nEstadísticas Blending:")
    print(f"- Modelos base: {stats_blending['nombres_modelos']}")
    print(f"- Holdout ratio: {stats_blending['holdout_ratio']}")
    print(f"- Train: {stats_blending['n_train']}, Holdout: {stats_blending['n_holdout']}")
    
    print("\n" + "="*60)
    
    # Comparación de métodos
    print("\n3. COMPARACIÓN DE MÉTODOS:")
    
    print("Stacking (Cross-Validation):")
    print("- Ventajas: Usa todos los datos, mejor estimación del rendimiento")
    print("- Desventajas: Más lento, requiere más recursos")
    print(f"- Score obtenido: {stats_stacking['score_meta_learner']:.4f}")
    
    print("\nBlending (Holdout):")
    print("- Ventajas: Más rápido, más simple")
    print("- Desventajas: Usa menos datos para entrenar modelos base")
    print(f"- División de datos: {stats_blending['n_train']} train, {stats_blending['n_holdout']} holdout")
    
    print("\n" + "="*60)
    
    # Análisis de diversidad
    print("\n4. ANÁLISIS DE DIVERSIDAD:")
    
    print("Modelos base en Stacking:")
    for i, nombre in enumerate(stats_stacking['nombres_modelos']):
        print(f"- {i+1}. {nombre}")
    
    print("\nModelos base en Blending:")
    for i, nombre in enumerate(stats_blending['nombres_modelos']):
        print(f"- {i+1}. {nombre}")
    
    print("\nLa diversidad de los modelos base es crucial para el éxito")
    print("de los métodos de ensemble. Diferentes algoritmos y")
    print("configuraciones pueden capturar diferentes patrones en los datos.")

