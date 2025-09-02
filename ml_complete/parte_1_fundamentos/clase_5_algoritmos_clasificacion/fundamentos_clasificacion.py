# Fundamentos de Clasificación
# Clase 5: Algoritmos de Clasificación
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa los conceptos fundamentales de clasificación desde cero, incluyendo:
- Tipos de problemas de clasificación
- Preparación de datos para clasificación
- Balanceo de clases
- Métricas de evaluación básicas
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class TipoClasificacion(Enum):
    """Tipos de problemas de clasificación"""
    BINARIA = "binaria"
    MULTICLASE = "multiclase"
    MULTILABEL = "multilabel"

class MetodoBalanceo(Enum):
    """Métodos de balanceo de clases"""
    OVERSAMPLING = "oversampling"
    UNDERSAMPLING = "undersampling"
    SYNTHETIC = "synthetic"

@dataclass
class EstadisticasClases:
    """Estadísticas de distribución de clases"""
    clases: List[Any]
    conteos: List[int]
    proporciones: List[float]
    clase_mayoritaria: Any
    clase_minoritaria: Any
    ratio_desbalance: float
    esta_balanceado: bool

@dataclass
class ResultadoClasificacion:
    """Resultado de clasificación"""
    predicciones: List[Any]
    probabilidades: Optional[List[List[float]]]
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    matriz_confusion: List[List[int]]

class ConceptosClasificacion:
    """Conceptos fundamentales de clasificación"""
    
    def __init__(self):
        """Inicializa los conceptos de clasificación"""
        pass
    
    def explicar_conceptos(self) -> Dict[str, str]:
        """Explica los conceptos básicos de clasificación"""
        conceptos = {
            "clasificacion": """
            La clasificación es una tarea de aprendizaje supervisado donde el objetivo
            es predecir la clase o categoría a la que pertenece una nueva observación
            basándose en un conjunto de datos de entrenamiento etiquetados.
            """,
            
            "clasificacion_binaria": """
            Clasificación binaria: Problema donde solo existen dos clases posibles.
            Ejemplos: spam/no spam, enfermo/sano, fraude/no fraude.
            """,
            
            "clasificacion_multiclase": """
            Clasificación multiclase: Problema donde existen más de dos clases mutuamente
            excluyentes. Ejemplos: reconocimiento de dígitos (0-9), clasificación de especies.
            """,
            
            "clasificacion_multilabel": """
            Clasificación multilabel: Problema donde una instancia puede pertenecer a
            múltiples clases simultáneamente. Ejemplo: etiquetado de imágenes.
            """,
            
            "overfitting_clasificacion": """
            Overfitting en clasificación: El modelo memoriza los datos de entrenamiento
            pero no generaliza bien. Se detecta cuando la accuracy en train es mucho
            mayor que en validación.
            """,
            
            "underfitting_clasificacion": """
            Underfitting en clasificación: El modelo es demasiado simple para capturar
            los patrones. Se detecta cuando tanto train como validación tienen baja accuracy.
            """,
            
            "bias_varianza_clasificacion": """
            Bias-Varianza en clasificación:
            - Alto bias: el modelo hace suposiciones incorrectas (underfitting)
            - Alta varianza: el modelo es sensible a pequeños cambios (overfitting)
            """
        }
        
        return conceptos
    
    def identificar_tipo_problema(self, y: List[Any]) -> TipoClasificacion:
        """Identifica el tipo de problema de clasificación"""
        clases_unicas = list(set(y))
        n_clases = len(clases_unicas)
        
        if n_clases == 2:
            return TipoClasificacion.BINARIA
        elif n_clases > 2:
            return TipoClasificacion.MULTICLASE
        else:
            raise ValueError("No se puede determinar el tipo de clasificación")

class PreparadorDatosClasificacion:
    """Preparador de datos específico para clasificación"""
    
    def __init__(self, random_state: Optional[int] = None):
        """Inicializa el preparador"""
        self.random_state = random_state
        if random_state is not None:
            random.seed(random_state)
    
    def analizar_distribucion_clases(self, y: List[Any]) -> EstadisticasClases:
        """Analiza la distribución de clases en el dataset"""
        # Contar clases
        conteo_clases = {}
        for clase in y:
            conteo_clases[clase] = conteo_clases.get(clase, 0) + 1
        
        clases = list(conteo_clases.keys())
        conteos = list(conteo_clases.values())
        total = sum(conteos)
        proporciones = [c / total for c in conteos]
        
        # Identificar clases mayoritaria y minoritaria
        idx_max = conteos.index(max(conteos))
        idx_min = conteos.index(min(conteos))
        
        clase_mayoritaria = clases[idx_max]
        clase_minoritaria = clases[idx_min]
        
        # Calcular ratio de desbalance
        ratio_desbalance = max(conteos) / min(conteos)
        
        # Determinar si está balanceado (threshold arbitrario de 2:1)
        esta_balanceado = ratio_desbalance <= 2.0
        
        return EstadisticasClases(
            clases=clases,
            conteos=conteos,
            proporciones=proporciones,
            clase_mayoritaria=clase_mayoritaria,
            clase_minoritaria=clase_minoritaria,
            ratio_desbalance=ratio_desbalance,
            esta_balanceado=esta_balanceado
        )
    
    def dividir_train_test(self, X: List[List[float]], y: List[Any], 
                          test_size: float = 0.2, 
                          estratificado: bool = True) -> Tuple[List[List[float]], List[List[float]], 
                                                              List[Any], List[Any]]:
        """Divide los datos en train y test de manera estratificada"""
        if not estratificado:
            return self._dividir_aleatorio(X, y, test_size)
        
        # División estratificada
        return self._dividir_estratificado(X, y, test_size)
    
    def _dividir_aleatorio(self, X: List[List[float]], y: List[Any], 
                          test_size: float) -> Tuple[List[List[float]], List[List[float]], 
                                                    List[Any], List[Any]]:
        """División aleatoria simple"""
        n_samples = len(X)
        n_test = int(n_samples * test_size)
        
        indices = list(range(n_samples))
        random.shuffle(indices)
        
        test_indices = indices[:n_test]
        train_indices = indices[n_test:]
        
        X_train = [X[i] for i in train_indices]
        X_test = [X[i] for i in test_indices]
        y_train = [y[i] for i in train_indices]
        y_test = [y[i] for i in test_indices]
        
        return X_train, X_test, y_train, y_test
    
    def _dividir_estratificado(self, X: List[List[float]], y: List[Any], 
                              test_size: float) -> Tuple[List[List[float]], List[List[float]], 
                                                        List[Any], List[Any]]:
        """División estratificada manteniendo proporciones de clases"""
        # Agrupar por clases
        clases_indices = {}
        for i, clase in enumerate(y):
            if clase not in clases_indices:
                clases_indices[clase] = []
            clases_indices[clase].append(i)
        
        train_indices = []
        test_indices = []
        
        for clase, indices in clases_indices.items():
            random.shuffle(indices)
            n_test_clase = int(len(indices) * test_size)
            
            test_indices.extend(indices[:n_test_clase])
            train_indices.extend(indices[n_test_clase:])
        
        X_train = [X[i] for i in train_indices]
        X_test = [X[i] for i in test_indices]
        y_train = [y[i] for i in train_indices]
        y_test = [y[i] for i in test_indices]
        
        return X_train, X_test, y_train, y_test

class BalanceadorClases:
    """Balanceador de clases para datasets desbalanceados"""
    
    def __init__(self, random_state: Optional[int] = None):
        """Inicializa el balanceador"""
        self.random_state = random_state
        if random_state is not None:
            random.seed(random_state)
    
    def balancear_oversampling(self, X: List[List[float]], y: List[Any]) -> Tuple[List[List[float]], List[Any]]:
        """Balanceo por oversampling de la clase minoritaria"""
        # Analizar distribución
        conteo_clases = {}
        indices_por_clase = {}
        
        for i, clase in enumerate(y):
            if clase not in conteo_clases:
                conteo_clases[clase] = 0
                indices_por_clase[clase] = []
            conteo_clases[clase] += 1
            indices_por_clase[clase].append(i)
        
        # Encontrar la clase mayoritaria
        max_count = max(conteo_clases.values())
        
        X_balanceado = []
        y_balanceado = []
        
        for clase, indices in indices_por_clase.items():
            # Agregar todas las muestras originales
            for idx in indices:
                X_balanceado.append(X[idx])
                y_balanceado.append(y[idx])
            
            # Oversample si es necesario
            n_samples_needed = max_count - len(indices)
            if n_samples_needed > 0:
                for _ in range(n_samples_needed):
                    idx_random = random.choice(indices)
                    X_balanceado.append(X[idx_random])
                    y_balanceado.append(y[idx_random])
        
        return X_balanceado, y_balanceado
    
    def balancear_undersampling(self, X: List[List[float]], y: List[Any]) -> Tuple[List[List[float]], List[Any]]:
        """Balanceo por undersampling de la clase mayoritaria"""
        # Analizar distribución
        indices_por_clase = {}
        
        for i, clase in enumerate(y):
            if clase not in indices_por_clase:
                indices_por_clase[clase] = []
            indices_por_clase[clase].append(i)
        
        # Encontrar la clase minoritaria
        min_count = min(len(indices) for indices in indices_por_clase.values())
        
        X_balanceado = []
        y_balanceado = []
        
        for clase, indices in indices_por_clase.items():
            # Seleccionar aleatoriamente min_count muestras
            indices_seleccionados = random.sample(indices, min_count)
            
            for idx in indices_seleccionados:
                X_balanceado.append(X[idx])
                y_balanceado.append(y[idx])
        
        return X_balanceado, y_balanceado

class EvaluadorClasificacion:
    """Evaluador básico de clasificación"""
    
    def __init__(self):
        """Inicializa el evaluador"""
        pass
    
    def calcular_accuracy(self, y_true: List[Any], y_pred: List[Any]) -> float:
        """Calcula la accuracy"""
        if len(y_true) != len(y_pred):
            raise ValueError("y_true e y_pred deben tener la misma longitud")
        
        correctos = sum(1 for true, pred in zip(y_true, y_pred) if true == pred)
        return correctos / len(y_true)
    
    def calcular_matriz_confusion(self, y_true: List[Any], y_pred: List[Any]) -> Tuple[List[List[int]], List[Any]]:
        """Calcula la matriz de confusión"""
        clases = sorted(list(set(y_true + y_pred)))
        n_clases = len(clases)
        
        # Crear mapeo de clase a índice
        clase_a_idx = {clase: i for i, clase in enumerate(clases)}
        
        # Inicializar matriz
        matriz = [[0 for _ in range(n_clases)] for _ in range(n_clases)]
        
        # Llenar matriz
        for true, pred in zip(y_true, y_pred):
            i = clase_a_idx[true]
            j = clase_a_idx[pred]
            matriz[i][j] += 1
        
        return matriz, clases
    
    def calcular_precision_recall_f1(self, y_true: List[Any], y_pred: List[Any], 
                                   promedio: str = "weighted") -> Tuple[float, float, float]:
        """Calcula precision, recall y F1-score"""
        matriz, clases = self.calcular_matriz_confusion(y_true, y_pred)
        n_clases = len(clases)
        
        precision_por_clase = []
        recall_por_clase = []
        f1_por_clase = []
        
        for i in range(n_clases):
            # True Positives
            tp = matriz[i][i]
            
            # False Positives
            fp = sum(matriz[j][i] for j in range(n_clases) if j != i)
            
            # False Negatives
            fn = sum(matriz[i][j] for j in range(n_clases) if j != i)
            
            # Precision
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            precision_por_clase.append(precision)
            
            # Recall
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            recall_por_clase.append(recall)
            
            # F1-Score
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
            f1_por_clase.append(f1)
        
        # Promediado
        if promedio == "macro":
            precision_promedio = sum(precision_por_clase) / n_clases
            recall_promedio = sum(recall_por_clase) / n_clases
            f1_promedio = sum(f1_por_clase) / n_clases
        elif promedio == "weighted":
            # Promedio ponderado por soporte de cada clase
            soporte_por_clase = [sum(matriz[i]) for i in range(n_clases)]
            total_soporte = sum(soporte_por_clase)
            
            precision_promedio = sum(p * s for p, s in zip(precision_por_clase, soporte_por_clase)) / total_soporte
            recall_promedio = sum(r * s for r, s in zip(recall_por_clase, soporte_por_clase)) / total_soporte
            f1_promedio = sum(f * s for f, s in zip(f1_por_clase, soporte_por_clase)) / total_soporte
        else:
            raise ValueError("promedio debe ser 'macro' o 'weighted'")
        
        return precision_promedio, recall_promedio, f1_promedio
    
    def evaluar_completo(self, y_true: List[Any], y_pred: List[Any], 
                        probabilidades: Optional[List[List[float]]] = None) -> ResultadoClasificacion:
        """Evaluación completa del clasificador"""
        accuracy = self.calcular_accuracy(y_true, y_pred)
        precision, recall, f1 = self.calcular_precision_recall_f1(y_true, y_pred)
        matriz, _ = self.calcular_matriz_confusion(y_true, y_pred)
        
        return ResultadoClasificacion(
            predicciones=y_pred,
            probabilidades=probabilidades,
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            matriz_confusion=matriz
        )

# Ejemplo de uso
if __name__ == "__main__":
    print("=== FUNDAMENTOS DE CLASIFICACIÓN ===\n")
    
    # 1. CONCEPTOS BÁSICOS
    print("1. CONCEPTOS BÁSICOS")
    print("-" * 30)
    
    conceptos = ConceptosClasificacion()
    explicaciones = conceptos.explicar_conceptos()
    
    for concepto, explicacion in explicaciones.items():
        print(f"{concepto.upper()}:")
        print(explicacion.strip())
        print()
    
    # 2. DATOS DE EJEMPLO
    print("2. ANÁLISIS DE DATOS DE EJEMPLO")
    print("-" * 40)
    
    # Generar datos sintéticos
    X_ejemplo = [[random.uniform(0, 10), random.uniform(0, 10)] for _ in range(100)]
    y_ejemplo = []
    
    for x in X_ejemplo:
        if x[0] + x[1] > 10:
            y_ejemplo.append("Clase_A")
        elif x[0] + x[1] > 5:
            y_ejemplo.append("Clase_B")  
        else:
            y_ejemplo.append("Clase_C")
    
    # Añadir desbalance
    y_ejemplo = y_ejemplo[:30] + ["Clase_A"] * 40 + y_ejemplo[30:]
    
    preparador = PreparadorDatosClasificacion(random_state=42)
    stats = preparador.analizar_distribucion_clases(y_ejemplo)
    
    print(f"Clases encontradas: {stats.clases}")
    print(f"Conteos por clase: {stats.conteos}")
    print(f"Proporciones: {[f'{p:.3f}' for p in stats.proporciones]}")
    print(f"Clase mayoritaria: {stats.clase_mayoritaria}")
    print(f"Clase minoritaria: {stats.clase_minoritaria}")
    print(f"Ratio de desbalance: {stats.ratio_desbalance:.2f}")
    print(f"¿Está balanceado?: {stats.esta_balanceado}")
    
    # 3. BALANCEO DE CLASES
    print(f"\n3. BALANCEO DE CLASES")
    print("-" * 30)
    
    balanceador = BalanceadorClases(random_state=42)
    X_bal, y_bal = balanceador.balancear_oversampling(X_ejemplo, y_ejemplo)
    
    stats_bal = preparador.analizar_distribucion_clases(y_bal)
    print(f"Después del oversampling:")
    print(f"Conteos por clase: {stats_bal.conteos}")
    print(f"Ratio de desbalance: {stats_bal.ratio_desbalance:.2f}")
    
    # 4. EVALUACIÓN
    print(f"\n4. EVALUACIÓN DE CLASIFICACIÓN")
    print("-" * 40)
    
    # Simular predicciones
    y_true = ["A", "B", "A", "B", "C", "A", "C", "B", "A", "C"]
    y_pred = ["A", "B", "A", "A", "C", "A", "B", "B", "A", "C"]
    
    evaluador = EvaluadorClasificacion()
    resultado = evaluador.evaluar_completo(y_true, y_pred)
    
    print(f"Accuracy: {resultado.accuracy:.3f}")
    print(f"Precision: {resultado.precision:.3f}")
    print(f"Recall: {resultado.recall:.3f}")
    print(f"F1-Score: {resultado.f1_score:.3f}")
    print(f"Matriz de confusión:")
    for fila in resultado.matriz_confusion:
        print(f"  {fila}")
    
    print("\n=== FUNDAMENTOS COMPLETADOS ===")

