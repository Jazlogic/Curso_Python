# Evaluación Avanzada para SVM
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import random
import time

@dataclass
class ConfiguracionEvaluacionAvanzada:
    """Configuración para evaluación avanzada de SVM"""
    metricas_evaluacion: List[str] = None    # Lista de métricas a calcular
    cv_folds: int = 5                        # Folds para validación cruzada
    n_bootstrap: int = 100                   # Número de muestras bootstrap
    umbral_decision: float = 0.5             # Umbral para clasificación binaria
    intervalos_confianza: List[float] = None # Niveles de confianza para intervalos
    random_state: int = 42                   # Semilla aleatoria

@dataclass
class ResultadoEvaluacionAvanzada:
    """Resultado de la evaluación avanzada"""
    metricas_basicas: Dict[str, float]
    metricas_avanzadas: Dict[str, Any]
    validacion_cruzada: Dict[str, Any]
    bootstrap: Dict[str, Any]
    curvas_roc: Dict[str, Any]
    curvas_precision_recall: Dict[str, Any]
    analisis_errores: Dict[str, Any]
    tiempo_evaluacion: float

class EvaluadorAvanzadoSVM:
    """Evaluador avanzado para SVM con múltiples métricas y técnicas"""
    
    def __init__(self, config: ConfiguracionEvaluacionAvanzada):
        self.config = config
        self.metricas_evaluacion = config.metricas_evaluacion or ['accuracy', 'precision', 'recall', 'f1']
        self.cv_folds = config.cv_folds
        self.n_bootstrap = config.n_bootstrap
        self.umbral_decision = config.umbral_decision
        self.intervalos_confianza = config.intervalos_confianza or [0.90, 0.95, 0.99]
        self.random_state = config.random_state
        random.seed(self.random_state)
        
    def evaluar_completo(self, X: List[List[float]], y: List[int], 
                         modelo_svm: Any) -> ResultadoEvaluacionAvanzada:
        """Realiza evaluación completa del modelo SVM"""
        tiempo_inicio = time.time()
        
        print(f"Realizando evaluación avanzada completa...")
        print(f"  Métricas: {self.metricas_evaluacion}")
        print(f"  CV Folds: {self.cv_folds}")
        print(f"  Bootstrap: {self.n_bootstrap}")
        
        # Predicciones del modelo
        predicciones = modelo_svm.predecir(X)
        probabilidades = self._obtener_probabilidades(modelo_svm, X)
        
        # 1. Métricas básicas
        metricas_basicas = self._calcular_metricas_basicas(y, predicciones)
        
        # 2. Métricas avanzadas
        metricas_avanzadas = self._calcular_metricas_avanzadas(y, predicciones, probabilidades)
        
        # 3. Validación cruzada
        validacion_cruzada = self._validacion_cruzada(X, y, modelo_svm)
        
        # 4. Bootstrap
        bootstrap = self._analisis_bootstrap(X, y, modelo_svm)
        
        # 5. Curvas ROC
        curvas_roc = self._calcular_curvas_roc(y, probabilidades)
        
        # 6. Curvas Precision-Recall
        curvas_precision_recall = self._calcular_curvas_precision_recall(y, probabilidades)
        
        # 7. Análisis de errores
        analisis_errores = self._analizar_errores(X, y, predicciones, modelo_svm)
        
        tiempo_evaluacion = time.time() - tiempo_inicio
        
        resultado = ResultadoEvaluacionAvanzada(
            metricas_basicas=metricas_basicas,
            metricas_avanzadas=metricas_avanzadas,
            validacion_cruzada=validacion_cruzada,
            bootstrap=bootstrap,
            curvas_roc=curvas_roc,
            curvas_precision_recall=curvas_precision_recall,
            analisis_errores=analisis_errores,
            tiempo_evaluacion=tiempo_evaluacion
        )
        
        return resultado
    
    def _obtener_probabilidades(self, modelo_svm: Any, X: List[List[float]]) -> List[float]:
        """Obtiene probabilidades del modelo SVM"""
        try:
            # Intenta obtener probabilidades directamente
            if hasattr(modelo_svm, 'predecir_proba'):
                probas = modelo_svm.predecir_proba(X)
                # Para clasificación binaria, toma la probabilidad de la clase positiva
                if isinstance(probas[0], list):
                    return [proba[1] if len(proba) > 1 else proba[0] for proba in probas]
                else:
                    return probas
            else:
                # Convierte scores de decisión a probabilidades
                scores = []
                for x in X:
                    if hasattr(modelo_svm, 'predecir_score'):
                        score = modelo_svm.predecir_score(x)
                        scores.append(score)
                    else:
                        scores.append(0.0)
                
                # Convierte scores a probabilidades usando sigmoid
                probabilidades = []
                for score in scores:
                    prob = 1 / (1 + math.exp(-score))
                    probabilidades.append(prob)
                
                return probabilidades
                
        except Exception as e:
            print(f"Error obteniendo probabilidades: {e}")
            # Retorna probabilidades por defecto
            return [0.5] * len(X)
    
    def _calcular_metricas_basicas(self, y_verdadero: List[int], y_prediccion: List[int]) -> Dict[str, float]:
        """Calcula métricas básicas de clasificación"""
        if len(y_verdadero) != len(y_prediccion):
            raise ValueError("Los vectores deben tener la misma longitud")
        
        # Matriz de confusión
        tp = fp = tn = fn = 0
        
        for i in range(len(y_verdadero)):
            if y_verdadero[i] == 1 and y_prediccion[i] == 1:
                tp += 1
            elif y_verdadero[i] == 1 and y_prediccion[i] == -1:
                fn += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == 1:
                fp += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == -1:
                tn += 1
        
        # Cálculo de métricas
        accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0.0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1_score = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        
        # Métricas adicionales
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        balanced_accuracy = (recall + specificity) / 2
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'specificity': specificity,
            'balanced_accuracy': balanced_accuracy,
            'tp': tp,
            'fp': fp,
            'tn': tn,
            'fn': fn
        }
    
    def _calcular_metricas_avanzadas(self, y_verdadero: List[int], y_prediccion: List[int], 
                                    probabilidades: List[float]) -> Dict[str, Any]:
        """Calcula métricas avanzadas de clasificación"""
        metricas = {}
        
        # AUC (Area Under Curve) - aproximación usando trapezoides
        try:
            auc = self._calcular_auc(y_verdadero, probabilidades)
            metricas['auc'] = auc
        except:
            metricas['auc'] = 0.0
        
        # Cohen's Kappa
        try:
            kappa = self._calcular_cohen_kappa(y_verdadero, y_prediccion)
            metricas['cohen_kappa'] = kappa
        except:
            metricas['cohen_kappa'] = 0.0
        
        # Matthews Correlation Coefficient
        try:
            mcc = self._calcular_mcc(y_verdadero, y_prediccion)
            metricas['mcc'] = mcc
        except:
            metricas['mcc'] = 0.0
        
        # Hamming Loss
        try:
            hamming_loss = self._calcular_hamming_loss(y_verdadero, y_prediccion)
            metricas['hamming_loss'] = hamming_loss
        except:
            metricas['hamming_loss'] = 0.0
        
        # Jaccard Score
        try:
            jaccard = self._calcular_jaccard_score(y_verdadero, y_prediccion)
            metricas['jaccard_score'] = jaccard
        except:
            metricas['jaccard_score'] = 0.0
        
        return metricas
    
    def _calcular_auc(self, y_verdadero: List[int], probabilidades: List[float]) -> float:
        """Calcula AUC usando el método de los trapezoides"""
        # Ordena por probabilidades
        pares = list(zip(probabilidades, y_verdadero))
        pares.sort(key=lambda x: x[0], reverse=True)
        
        # Calcula TPR y FPR
        n_positivos = sum(1 for y in y_verdadero if y == 1)
        n_negativos = len(y_verdadero) - n_positivos
        
        if n_positivos == 0 or n_negativos == 0:
            return 0.5
        
        tpr = [0.0]  # True Positive Rate
        fpr = [0.0]  # False Positive Rate
        
        tp = fp = 0
        
        for prob, y in pares:
            if y == 1:
                tp += 1
            else:
                fp += 1
            
            tpr.append(tp / n_positivos)
            fpr.append(fp / n_negativos)
        
        # Calcula AUC usando trapezoides
        auc = 0.0
        for i in range(1, len(tpr)):
            auc += (fpr[i] - fpr[i-1]) * (tpr[i] + tpr[i-1]) / 2
        
        return auc
    
    def _calcular_cohen_kappa(self, y_verdadero: List[int], y_prediccion: List[int]) -> float:
        """Calcula Cohen's Kappa"""
        # Matriz de confusión
        tp = fp = tn = fn = 0
        
        for i in range(len(y_verdadero)):
            if y_verdadero[i] == 1 and y_prediccion[i] == 1:
                tp += 1
            elif y_verdadero[i] == 1 and y_prediccion[i] == -1:
                fn += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == 1:
                fp += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == -1:
                tn += 1
        
        # Cálculo de Kappa
        po = (tp + tn) / (tp + tn + fp + fn)  # Accuracy observada
        pe = ((tp + fp) * (tp + fn) + (tn + fp) * (tn + fn)) / ((tp + tn + fp + fn) ** 2)  # Accuracy esperada
        
        if pe == 1:
            return 1.0
        
        kappa = (po - pe) / (1 - pe)
        return kappa
    
    def _calcular_mcc(self, y_verdadero: List[int], y_prediccion: List[int]) -> float:
        """Calcula Matthews Correlation Coefficient"""
        # Matriz de confusión
        tp = fp = tn = fn = 0
        
        for i in range(len(y_verdadero)):
            if y_verdadero[i] == 1 and y_prediccion[i] == 1:
                tp += 1
            elif y_verdadero[i] == 1 and y_prediccion[i] == -1:
                fn += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == 1:
                fp += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == -1:
                tn += 1
        
        # Cálculo de MCC
        numerador = tp * tn - fp * fn
        denominador = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        
        if denominador == 0:
            return 0.0
        
        mcc = numerador / denominador
        return mcc
    
    def _calcular_hamming_loss(self, y_verdadero: List[int], y_prediccion: List[int]) -> float:
        """Calcula Hamming Loss"""
        if len(y_verdadero) != len(y_prediccion):
            return 1.0
        
        errores = sum(1 for i in range(len(y_verdadero)) if y_verdadero[i] != y_prediccion[i])
        return errores / len(y_verdadero)
    
    def _calcular_jaccard_score(self, y_verdadero: List[int], y_prediccion: List[int]) -> float:
        """Calcula Jaccard Score"""
        # Matriz de confusión
        tp = fp = tn = fn = 0
        
        for i in range(len(y_verdadero)):
            if y_verdadero[i] == 1 and y_prediccion[i] == 1:
                tp += 1
            elif y_verdadero[i] == 1 and y_prediccion[i] == -1:
                fn += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == 1:
                fp += 1
            elif y_verdadero[i] == -1 and y_prediccion[i] == -1:
                tn += 1
        
        # Jaccard = TP / (TP + FP + FN)
        if (tp + fp + fn) == 0:
            return 1.0
        
        jaccard = tp / (tp + fp + fn)
        return jaccard
    
    def _validacion_cruzada(self, X: List[List[float]], y: List[int], 
                           modelo_svm: Any) -> Dict[str, Any]:
        """Realiza validación cruzada"""
        print(f"  Realizando validación cruzada ({self.cv_folds} folds)...")
        
        n_muestras = len(X)
        fold_size = n_muestras // self.cv_folds
        
        scores_cv = []
        metricas_cv = []
        
        for fold in range(self.cv_folds):
            # Divide datos en train/validation
            inicio_val = fold * fold_size
            fin_val = inicio_val + fold_size if fold < self.cv_folds - 1 else n_muestras
            
            X_val = X[inicio_val:fin_val]
            y_val = y[inicio_val:fin_val]
            
            X_train = X[:inicio_val] + X[fin_val:]
            y_train = y[:inicio_val] + y[fin_val:]
            
            try:
                # Clona el modelo para este fold
                modelo_fold = self._clonar_modelo(modelo_svm)
                
                # Entrena
                modelo_fold.entrenar(X_train, y_train)
                
                # Predice
                predicciones = modelo_fold.predecir(X_val)
                
                # Calcula métricas
                metricas = self._calcular_metricas_basicas(y_val, predicciones)
                metricas_cv.append(metricas)
                
                # Score principal (accuracy)
                scores_cv.append(metricas['accuracy'])
                
            except Exception as e:
                print(f"    Error en fold {fold + 1}: {e}")
                scores_cv.append(0.0)
                metricas_cv.append({})
        
        # Estadísticas de validación cruzada
        scores_validos = [s for s in scores_cv if s > 0]
        
        estadisticas_cv = {
            'scores_por_fold': scores_cv,
            'metricas_por_fold': metricas_cv,
            'score_promedio': sum(scores_validos) / len(scores_validos) if scores_validos else 0.0,
            'score_std': math.sqrt(sum((s - sum(scores_validos)/len(scores_validos))**2 for s in scores_validos) / len(scores_validos) if scores_validos else 0.0,
            'score_min': min(scores_validos) if scores_validos else 0.0,
            'score_max': max(scores_validos) if scores_validos else 0.0
        }
        
        return estadisticas_cv
    
    def _clonar_modelo(self, modelo_original: Any) -> Any:
        """Clona un modelo SVM para validación cruzada"""
        try:
            # Intenta clonar usando el constructor
            if hasattr(modelo_original, '__class__'):
                clase_modelo = modelo_original.__class__
                if hasattr(modelo_original, '__init__'):
                    # Crea nueva instancia con parámetros por defecto
                    return clase_modelo()
            
            # Si no se puede clonar, retorna el original
            return modelo_original
            
        except Exception as e:
            print(f"Error clonando modelo: {e}")
            return modelo_original
    
    def _analisis_bootstrap(self, X: List[List[float]], y: List[int], 
                           modelo_svm: Any) -> Dict[str, Any]:
        """Realiza análisis bootstrap"""
        print(f"  Realizando análisis bootstrap ({self.n_bootstrap} muestras)...")
        
        n_muestras = len(X)
        scores_bootstrap = []
        
        for i in range(self.n_bootstrap):
            # Muestra bootstrap
            indices = [random.randint(0, n_muestras - 1) for _ in range(n_muestras)]
            X_bootstrap = [X[idx] for idx in indices]
            y_bootstrap = [y[idx] for idx in indices]
            
            try:
                # Clona y entrena modelo
                modelo_bootstrap = self._clonar_modelo(modelo_svm)
                modelo_bootstrap.entrenar(X_bootstrap, y_bootstrap)
                
                # Predice en datos originales
                predicciones = modelo_bootstrap.predecir(X)
                
                # Calcula accuracy
                accuracy = sum(1 for j in range(len(y)) if predicciones[j] == y[j]) / len(y)
                scores_bootstrap.append(accuracy)
                
            except Exception as e:
                print(f"    Error en bootstrap {i + 1}: {e}")
                scores_bootstrap.append(0.0)
        
        # Estadísticas bootstrap
        scores_validos = [s for s in scores_bootstrap if s > 0]
        
        # Intervalos de confianza
        intervalos = {}
        for confianza in self.intervalos_confianza:
            alpha = 1 - confianza
            percentil_inferior = (alpha / 2) * 100
            percentil_superior = (1 - alpha / 2) * 100
            
            if scores_validos:
                scores_validos.sort()
                n_scores = len(scores_validos)
                
                idx_inferior = int(percentil_inferior * n_scores / 100)
                idx_superior = int(percentil_superior * n_scores / 100)
                
                intervalo_inferior = scores_validos[idx_inferior]
                intervalo_superior = scores_validos[idx_superior]
                
                intervalos[f'confianza_{int(confianza*100)}'] = {
                    'inferior': intervalo_inferior,
                    'superior': intervalo_superior
                }
        
        estadisticas_bootstrap = {
            'scores_bootstrap': scores_bootstrap,
            'score_promedio': sum(scores_validos) / len(scores_validos) if scores_validos else 0.0,
            'score_std': math.sqrt(sum((s - sum(scores_validos)/len(scores_validos))**2 for s in scores_validos) / len(scores_validos) if scores_validos else 0.0,
            'score_min': min(scores_validos) if scores_validos else 0.0,
            'score_max': max(scores_validos) if scores_validos else 0.0,
            'intervalos_confianza': intervalos
        }
        
        return estadisticas_bootstrap
    
    def _calcular_curvas_roc(self, y_verdadero: List[int], probabilidades: List[float]) -> Dict[str, Any]:
        """Calcula curvas ROC"""
        print(f"  Calculando curvas ROC...")
        
        # Umbrales para la curva ROC
        umbrales = [i/100 for i in range(0, 101, 5)]  # 0.0, 0.05, 0.1, ..., 1.0
        
        tpr_list = []  # True Positive Rate
        fpr_list = []  # False Positive Rate
        
        for umbral in umbrales:
            # Predicciones con el umbral
            predicciones = [1 if prob >= umbral else -1 for prob in probabilidades]
            
            # Calcula TPR y FPR
            tp = fp = tn = fn = 0
            
            for i in range(len(y_verdadero)):
                if y_verdadero[i] == 1 and predicciones[i] == 1:
                    tp += 1
                elif y_verdadero[i] == 1 and predicciones[i] == -1:
                    fn += 1
                elif y_verdadero[i] == -1 and predicciones[i] == 1:
                    fp += 1
                elif y_verdadero[i] == -1 and predicciones[i] == -1:
                    tn += 1
            
            # Calcula TPR y FPR
            tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
            
            tpr_list.append(tpr)
            fpr_list.append(fpr)
        
        # Calcula AUC
        auc = self._calcular_auc(y_verdadero, probabilidades)
        
        return {
            'umbrales': umbrales,
            'tpr': tpr_list,
            'fpr': fpr_list,
            'auc': auc
        }
    
    def _calcular_curvas_precision_recall(self, y_verdadero: List[int], 
                                         probabilidades: List[float]) -> Dict[str, Any]:
        """Calcula curvas Precision-Recall"""
        print(f"  Calculando curvas Precision-Recall...")
        
        # Umbrales para la curva
        umbrales = [i/100 for i in range(0, 101, 5)]
        
        precision_list = []
        recall_list = []
        
        for umbral in umbrales:
            # Predicciones con el umbral
            predicciones = [1 if prob >= umbral else -1 for prob in probabilidades]
            
            # Calcula precision y recall
            tp = fp = fn = 0
            
            for i in range(len(y_verdadero)):
                if y_verdadero[i] == 1 and predicciones[i] == 1:
                    tp += 1
                elif y_verdadero[i] == 1 and predicciones[i] == -1:
                    fn += 1
                elif y_verdadero[i] == -1 and predicciones[i] == 1:
                    fp += 1
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 1.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            
            precision_list.append(precision)
            recall_list.append(recall)
        
        # Calcula Average Precision (AP)
        ap = self._calcular_average_precision(y_verdadero, probabilidades)
        
        return {
            'umbrales': umbrales,
            'precision': precision_list,
            'recall': recall_list,
            'average_precision': ap
        }
    
    def _calcular_average_precision(self, y_verdadero: List[int], 
                                   probabilidades: List[float]) -> float:
        """Calcula Average Precision"""
        # Ordena por probabilidades
        pares = list(zip(probabilidades, y_verdadero))
        pares.sort(key=lambda x: x[0], reverse=True)
        
        # Calcula precision y recall en cada punto
        tp = fp = 0
        precision_recall = []
        
        for prob, y in pares:
            if y == 1:
                tp += 1
            else:
                fp += 1
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            recall = tp / sum(1 for y_true in y_verdadero if y_true == 1) if sum(1 for y_true in y_verdadero if y_true == 1) > 0 else 0.0
            
            precision_recall.append((precision, recall))
        
        # Calcula AP usando interpolación
        ap = 0.0
        for i in range(1, len(precision_recall)):
            recall_diff = precision_recall[i][1] - precision_recall[i-1][1]
            precision_avg = (precision_recall[i][0] + precision_recall[i-1][0]) / 2
            ap += recall_diff * precision_avg
        
        return ap
    
    def _analizar_errores(self, X: List[List[float]], y: List[int], 
                          predicciones: List[int], modelo_svm: Any) -> Dict[str, Any]:
        """Analiza los errores del modelo"""
        print(f"  Analizando errores...")
        
        # Identifica errores
        errores = []
        aciertos = []
        
        for i in range(len(y)):
            if y[i] != predicciones[i]:
                errores.append({
                    'indice': i,
                    'caracteristicas': X[i],
                    'clase_verdadera': y[i],
                    'clase_predicha': predicciones[i],
                    'tipo_error': 'FP' if predicciones[i] == 1 else 'FN'
                })
            else:
                aciertos.append({
                    'indice': i,
                    'caracteristicas': X[i],
                    'clase': y[i]
                })
        
        # Estadísticas de errores
        n_errores = len(errores)
        n_aciertos = len(aciertos)
        
        fp_count = sum(1 for error in errores if error['tipo_error'] == 'FP')
        fn_count = sum(1 for error in errores if error['tipo_error'] == 'FN')
        
        # Análisis de características de errores
        if errores:
            # Características promedio de errores
            caracteristicas_errores = []
            for j in range(len(X[0])):  # Para cada característica
                valores = [error['caracteristicas'][j] for error in errores]
                caracteristicas_errores.append({
                    'promedio': sum(valores) / len(valores),
                    'std': math.sqrt(sum((v - sum(valores)/len(valores))**2 for v in valores) / len(valores)) if len(valores) > 1 else 0.0
                })
        else:
            caracteristicas_errores = []
        
        analisis_errores = {
            'n_errores': n_errores,
            'n_aciertos': n_aciertos,
            'tasa_error': n_errores / (n_errores + n_aciertos) if (n_errores + n_aciertos) > 0 else 0.0,
            'fp_count': fp_count,
            'fn_count': fn_count,
            'caracteristicas_errores': caracteristicas_errores,
            'ejemplos_errores': errores[:10]  # Primeros 10 errores
        }
        
        return analisis_errores
    
    def generar_reporte_evaluacion(self, resultado: ResultadoEvaluacionAvanzada) -> str:
        """Genera un reporte completo de evaluación"""
        reporte = "=== REPORTE DE EVALUACIÓN AVANZADA SVM ===\n\n"
        
        # 1. Métricas básicas
        reporte += "1. MÉTRICAS BÁSICAS:\n"
        reporte += "-" * 50 + "\n"
        for metrica, valor in resultado.metricas_basicas.items():
            if isinstance(valor, float):
                reporte += f"{metrica}: {valor:.4f}\n"
            else:
                reporte += f"{metrica}: {valor}\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # 2. Métricas avanzadas
        reporte += "2. MÉTRICAS AVANZADAS:\n"
        reporte += "-" * 50 + "\n"
        for metrica, valor in resultado.metricas_avanzadas.items():
            if isinstance(valor, float):
                reporte += f"{metrica}: {valor:.4f}\n"
            else:
                reporte += f"{metrica}: {valor}\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # 3. Validación cruzada
        reporte += "3. VALIDACIÓN CRUZADA:\n"
        reporte += "-" * 50 + "\n"
        cv = resultado.validacion_cruzada
        reporte += f"Score promedio: {cv['score_promedio']:.4f}\n"
        reporte += f"Score std: {cv['score_std']:.4f}\n"
        reporte += f"Score min: {cv['score_min']:.4f}\n"
        reporte += f"Score max: {cv['score_max']:.4f}\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # 4. Bootstrap
        reporte += "4. ANÁLISIS BOOTSTRAP:\n"
        reporte += "-" * 50 + "\n"
        bootstrap = resultado.bootstrap
        reporte += f"Score promedio: {bootstrap['score_promedio']:.4f}\n"
        reporte += f"Score std: {bootstrap['score_std']:.4f}\n"
        reporte += f"Score min: {bootstrap['score_min']:.4f}\n"
        reporte += f"Score max: {bootstrap['score_max']:.4f}\n"
        
        reporte += "\nIntervalos de confianza:\n"
        for confianza, intervalo in bootstrap['intervalos_confianza'].items():
            reporte += f"  {confianza}: [{intervalo['inferior']:.4f}, {intervalo['superior']:.4f}]\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # 5. Curvas ROC
        reporte += "5. CURVAS ROC:\n"
        reporte += "-" * 50 + "\n"
        roc = resultado.curvas_roc
        reporte += f"AUC: {roc['auc']:.4f}\n"
        reporte += f"Puntos en la curva: {len(roc['umbrales'])}\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # 6. Curvas Precision-Recall
        reporte += "6. CURVAS PRECISION-RECALL:\n"
        reporte += "-" * 50 + "\n"
        pr = resultado.curvas_precision_recall
        reporte += f"Average Precision: {pr['average_precision']:.4f}\n"
        reporte += f"Puntos en la curva: {len(pr['umbrales'])}\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # 7. Análisis de errores
        reporte += "7. ANÁLISIS DE ERRORES:\n"
        reporte += "-" * 50 + "\n"
        errores = resultado.analisis_errores
        reporte += f"Número de errores: {errores['n_errores']}\n"
        reporte += f"Tasa de error: {errores['tasa_error']:.4f}\n"
        reporte += f"Falsos positivos: {errores['fp_count']}\n"
        reporte += f"Falsos negativos: {errores['fn_count']}\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # 8. Resumen temporal
        reporte += "8. RESUMEN TEMPORAL:\n"
        reporte += "-" * 50 + "\n"
        reporte += f"Tiempo total de evaluación: {resultado.tiempo_evaluacion:.4f} segundos\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== EVALUACIÓN AVANZADA IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo
    X = [
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
        [6, 7], [7, 8], [8, 9], [9, 10], [10, 11],
        [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]
    ]
    y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1, 1, 1, 1, 1, 1]
    
    print("1. CONFIGURACIÓN DE EVALUACIÓN:")
    
    # Configuración de evaluación
    config = ConfiguracionEvaluacionAvanzada(
        metricas_evaluacion=['accuracy', 'precision', 'recall', 'f1'],
        cv_folds=3,
        n_bootstrap=50,
        intervalos_confianza=[0.90, 0.95]
    )
    
    # Crea evaluador
    evaluador = EvaluadorAvanzadoSVM(config)
    
    print("\n" + "="*80)
    
    print("\n2. MODELO SVM SIMULADO:")
    
    # Crea un modelo SVM simulado para demostración
    class ModeloSVMSimulado:
        def __init__(self):
            self.entrenado = False
        
        def entrenar(self, X, y):
            self.entrenado = True
        
        def predecir(self, X):
            # Predicciones simuladas
            return [1 if i < len(X)//2 else -1 for i in range(len(X))]
        
        def predecir_proba(self, X):
            # Probabilidades simuladas
            return [0.8 if i < len(X)//2 else 0.2 for i in range(len(X))]
    
    modelo = ModeloSVMSimulado()
    
    print("\n" + "="*80)
    
    print("\n3. EVALUACIÓN COMPLETA:")
    
    # Realiza evaluación completa
    resultado = evaluador.evaluar_completo(X, y, modelo)
    
    print("\n" + "="*80)
    
    print("\n4. REPORTE DE EVALUACIÓN:")
    
    # Genera reporte
    reporte = evaluador.generar_reporte_evaluacion(resultado)
    print(reporte)
    
    print("\n" + "="*80)
    print("✓ Evaluación avanzada implementada exitosamente")
    print("✓ Métricas básicas y avanzadas implementadas")
    print("✓ Validación cruzada implementada")
    print("✓ Análisis bootstrap implementado")
    print("✓ Curvas ROC y Precision-Recall implementadas")
    print("✓ Análisis de errores implementado")
    print("✓ Reportes completos generados")

