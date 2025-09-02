# Evaluación de Ensembles Implementación
# Clase 8: Ensemble Methods y Boosting
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import random
from fundamentos_ensemble import EvaluadorDiversidad, CombinadorModelos

@dataclass
class ResultadoEvaluacionEnsemble:
    """Resultado de la evaluación de un ensemble"""
    accuracy_ensemble: float
    accuracy_modelos_individuales: List[float]
    diversidad_ensemble: float
    correlacion_promedio: float
    estabilidad_ensemble: float
    tiempo_entrenamiento: float
    tiempo_prediccion: float

@dataclass
class ComparacionEnsembles:
    """Comparación entre diferentes ensembles"""
    nombres_ensembles: List[str]
    accuracies: List[float]
    diversidades: List[float]
    estabilidades: List[float]
    tiempos_entrenamiento: List[float]
    tiempos_prediccion: List[float]

class EvaluadorEnsemble:
    """Evaluador completo de ensembles"""
    
    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        random.seed(random_state)
    
    def evaluar_ensemble(self, 
                        ensemble: Any,
                        X_train: List[List[float]], 
                        y_train: List,
                        X_test: List[List[float]], 
                        y_test: List,
                        n_iteraciones: int = 5) -> ResultadoEvaluacionEnsemble:
        """
        Evalúa un ensemble completo
        
        Args:
            ensemble: El ensemble a evaluar
            X_train, y_train: Datos de entrenamiento
            X_test, y_test: Datos de prueba
            n_iteraciones: Número de iteraciones para estabilidad
        
        Returns:
            ResultadoEvaluacionEnsemble con métricas completas
        """
        import time
        
        # Entrenamiento
        tiempo_inicio = time.time()
        ensemble.ajustar(X_train, y_train)
        tiempo_entrenamiento = time.time() - tiempo_inicio
        
        # Predicción
        tiempo_inicio = time.time()
        predicciones_ensemble = ensemble.predecir(X_test)
        tiempo_prediccion = time.time() - tiempo_inicio
        
        # Accuracy del ensemble
        accuracy_ensemble = self._calcular_accuracy(y_test, predicciones_ensemble)
        
        # Accuracy de modelos individuales
        accuracy_modelos_individuales = self._evaluar_modelos_individuales(
            ensemble, X_test, y_test
        )
        
        # Diversidad del ensemble
        diversidad_ensemble = self._calcular_diversidad_ensemble(
            ensemble, X_test, y_test
        )
        
        # Correlación promedio entre modelos
        correlacion_promedio = self._calcular_correlacion_promedio(
            ensemble, X_test
        )
        
        # Estabilidad del ensemble
        estabilidad_ensemble = self._evaluar_estabilidad(
            ensemble, X_train, y_train, X_test, y_test, n_iteraciones
        )
        
        return ResultadoEvaluacionEnsemble(
            accuracy_ensemble=accuracy_ensemble,
            accuracy_modelos_individuales=accuracy_modelos_individuales,
            diversidad_ensemble=diversidad_ensemble,
            correlacion_promedio=correlacion_promedio,
            estabilidad_ensemble=estabilidad_ensemble,
            tiempo_entrenamiento=tiempo_entrenamiento,
            tiempo_prediccion=tiempo_prediccion
        )
    
    def _evaluar_modelos_individuales(self, ensemble: Any, 
                                    X_test: List[List[float]], 
                                    y_test: List) -> List[float]:
        """Evalúa cada modelo individual del ensemble"""
        accuracies = []
        
        # Intenta acceder a los modelos individuales
        if hasattr(ensemble, 'modelos_entrenados'):
            for modelo_stack in ensemble.modelos_entrenados:
                modelo = modelo_stack.modelo
                pred = self._predecir_modelo(modelo, X_test)
                acc = self._calcular_accuracy(y_test, pred)
                accuracies.append(acc)
        
        elif hasattr(ensemble, 'estimadores'):
            for estimador in ensemble.estimadores:
                pred = self._predecir_modelo(estimador, X_test)
                acc = self._calcular_accuracy(y_test, pred)
                accuracies.append(acc)
        
        return accuracies
    
    def _calcular_diversidad_ensemble(self, ensemble: Any, 
                                    X_test: List[List[float]], 
                                    y_test: List) -> float:
        """Calcula la diversidad del ensemble"""
        predicciones_modelos = []
        
        # Obtiene predicciones de todos los modelos
        if hasattr(ensemble, 'modelos_entrenados'):
            for modelo_stack in ensemble.modelos_entrenados:
                modelo = modelo_stack.modelo
                pred = self._predecir_modelo(modelo, X_test)
                predicciones_modelos.append(pred)
        
        elif hasattr(ensemble, 'estimadores'):
            for estimador in ensemble.estimadores:
                pred = self._predecir_modelo(estimador, X_test)
                predicciones_modelos.append(pred)
        
        if len(predicciones_modelos) < 2:
            return 0.0
        
        # Calcula diversidad basada en desacuerdo
        diversidad_total = 0.0
        n_pares = 0
        
        for i in range(len(predicciones_modelos)):
            for j in range(i + 1, len(predicciones_modelos)):
                desacuerdo = self._calcular_desacuerdo(
                    predicciones_modelos[i], 
                    predicciones_modelos[j]
                )
                diversidad_total += desacuerdo
                n_pares += 1
        
        return diversidad_total / n_pares if n_pares > 0 else 0.0
    
    def _calcular_desacuerdo(self, pred1: List, pred2: List) -> float:
        """Calcula el desacuerdo entre dos predicciones"""
        if len(pred1) != len(pred2):
            return 0.0
        
        desacuerdos = 0
        for i in range(len(pred1)):
            # Convierte a clases si es necesario
            clase1 = 1 if pred1[i] > 0.5 else 0
            clase2 = 1 if pred2[i] > 0.5 else 0
            
            if clase1 != clase2:
                desacuerdos += 1
        
        return desacuerdos / len(pred1)
    
    def _calcular_correlacion_promedio(self, ensemble: Any, 
                                      X_test: List[List[float]]) -> float:
        """Calcula la correlación promedio entre modelos"""
        predicciones_modelos = []
        
        # Obtiene predicciones de todos los modelos
        if hasattr(ensemble, 'modelos_entrenados'):
            for modelo_stack in ensemble.modelos_entrenados:
                modelo = modelo_stack.modelo
                pred = self._predecir_modelo(modelo, X_test)
                predicciones_modelos.append(pred)
        
        elif hasattr(ensemble, 'estimadores'):
            for estimador in ensemble.estimadores:
                pred = self._predecir_modelo(estimador, X_test)
                predicciones_modelos.append(pred)
        
        if len(predicciones_modelos) < 2:
            return 0.0
        
        # Calcula correlación promedio
        correlaciones = []
        for i in range(len(predicciones_modelos)):
            for j in range(i + 1, len(predicciones_modelos)):
                corr = self._correlacion_pearson(
                    predicciones_modelos[i], 
                    predicciones_modelos[j]
                )
                correlaciones.append(corr)
        
        return sum(correlaciones) / len(correlaciones) if correlaciones else 0.0
    
    def _correlacion_pearson(self, x: List[float], y: List[float]) -> float:
        """Calcula la correlación de Pearson"""
        if len(x) != len(y) or len(x) == 0:
            return 0.0
        
        n = len(x)
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        sum_y2 = sum(y[i] ** 2 for i in range(n))
        
        numerador = n * sum_xy - sum_x * sum_y
        denominador = math.sqrt((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2))
        
        if denominador == 0:
            return 0.0
        
        return numerador / denominador
    
    def _evaluar_estabilidad(self, ensemble: Any, 
                            X_train: List[List[float]], 
                            y_train: List,
                            X_test: List[List[float]], 
                            y_test: List,
                            n_iteraciones: int) -> float:
        """Evalúa la estabilidad del ensemble"""
        accuracies = []
        
        for _ in range(n_iteraciones):
            # Entrena el ensemble con una semilla diferente
            ensemble_estabilidad = self._clonar_ensemble(ensemble)
            
            # Cambia la semilla aleatoria
            if hasattr(ensemble_estabilidad, 'random_state'):
                ensemble_estabilidad.random_state = random.randint(1, 10000)
            
            # Entrena y evalúa
            ensemble_estabilidad.ajustar(X_train, y_train)
            pred = ensemble_estabilidad.predecir(X_test)
            acc = self._calcular_accuracy(y_test, pred)
            accuracies.append(acc)
        
        # Calcula estabilidad como 1 - desviación estándar
        if len(accuracies) <= 1:
            return 1.0
        
        media = sum(accuracies) / len(accuracies)
        varianza = sum((acc - media) ** 2 for acc in accuracies) / len(accuracies)
        desviacion = math.sqrt(varianza)
        
        # Normaliza la desviación (0 = muy estable, 1 = muy inestable)
        estabilidad = max(0.0, 1.0 - desviacion)
        
        return estabilidad
    
    def _clonar_ensemble(self, ensemble: Any) -> Any:
        """Clona un ensemble"""
        try:
            return type(ensemble)()
        except:
            return ensemble
    
    def _predecir_modelo(self, modelo: Any, X: List[List[float]]) -> List[float]:
        """Predice usando un modelo"""
        try:
            return modelo.predecir(X)
        except:
            try:
                return modelo.predict(X)
            except:
                return [0.0] * len(X)
    
    def _calcular_accuracy(self, y_true: List, y_pred: List) -> float:
        """Calcula accuracy"""
        if len(y_true) != len(y_pred):
            return 0.0
        
        # Convierte predicciones a clases si es necesario
        y_pred_clases = []
        for pred in y_pred:
            if isinstance(pred, (int, float)):
                if pred > 0.5:
                    y_pred_clases.append(1)
                else:
                    y_pred_clases.append(0)
            else:
                y_pred_clases.append(pred)
        
        # Calcula accuracy
        correctos = sum(1 for i in range(len(y_true)) if y_true[i] == y_pred_clases[i])
        return correctos / len(y_true)

class ComparadorEnsembles:
    """Compara diferentes ensembles"""
    
    def __init__(self, random_state: int = 42):
        self.evaluador = EvaluadorEnsemble(random_state)
    
    def comparar_ensembles(self, 
                          ensembles: List[Tuple[str, Any]],
                          X_train: List[List[float]], 
                          y_train: List,
                          X_test: List[List[float]], 
                          y_test: List) -> ComparacionEnsembles:
        """
        Compara múltiples ensembles
        
        Args:
            ensembles: Lista de tuplas (nombre, ensemble)
            X_train, y_train: Datos de entrenamiento
            X_test, y_test: Datos de prueba
        
        Returns:
            ComparacionEnsembles con resultados de comparación
        """
        nombres = []
        accuracies = []
        diversidades = []
        estabilidades = []
        tiempos_entrenamiento = []
        tiempos_prediccion = []
        
        print(f"Comparando {len(ensembles)} ensembles...")
        
        for nombre, ensemble in ensembles:
            print(f"\nEvaluando: {nombre}")
            
            try:
                resultado = self.evaluador.evaluar_ensemble(
                    ensemble, X_train, y_train, X_test, y_test
                )
                
                nombres.append(nombre)
                accuracies.append(resultado.accuracy_ensemble)
                diversidades.append(resultado.diversidad_ensemble)
                estabilidades.append(resultado.estabilidad_ensemble)
                tiempos_entrenamiento.append(resultado.tiempo_entrenamiento)
                tiempos_prediccion.append(resultado.tiempo_prediccion)
                
                print(f"  Accuracy: {resultado.accuracy_ensemble:.4f}")
                print(f"  Diversidad: {resultado.diversidad_ensemble:.4f}")
                print(f"  Estabilidad: {resultado.estabilidad_ensemble:.4f}")
                print(f"  Tiempo entrenamiento: {resultado.tiempo_entrenamiento:.4f}s")
                print(f"  Tiempo predicción: {resultado.tiempo_prediccion:.4f}s")
                
            except Exception as e:
                print(f"  Error evaluando {nombre}: {e}")
                continue
        
        return ComparacionEnsembles(
            nombres_ensembles=nombres,
            accuracies=accuracies,
            diversidades=diversidades,
            estabilidades=estabilidades,
            tiempos_entrenamiento=tiempos_entrenamiento,
            tiempos_prediccion=tiempos_prediccion
        )
    
    def generar_reporte_comparacion(self, comparacion: ComparacionEnsembles) -> str:
        """Genera un reporte de comparación"""
        if not comparacion.nombres_ensembles:
            return "No hay ensembles para comparar"
        
        reporte = "=== REPORTE DE COMPARACIÓN DE ENSEMBLES ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR ENSEMBLE:\n"
        reporte += "-" * 80 + "\n"
        reporte += f"{'Ensemble':<20} {'Accuracy':<10} {'Diversidad':<12} {'Estabilidad':<12} {'Tiempo (s)':<12}\n"
        reporte += "-" * 80 + "\n"
        
        for i, nombre in enumerate(comparacion.nombres_ensembles):
            reporte += f"{nombre:<20} "
            reporte += f"{comparacion.accuracies[i]:<10.4f} "
            reporte += f"{comparacion.diversidades[i]:<12.4f} "
            reporte += f"{comparacion.estabilidades[i]:<12.4f} "
            reporte += f"{comparacion.tiempos_entrenamiento[i]:<12.4f}\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # Análisis de rendimiento
        reporte += "ANÁLISIS DE RENDIMIENTO:\n"
        
        # Mejor accuracy
        mejor_idx = comparacion.accuracies.index(max(comparacion.accuracies))
        reporte += f"- Mejor accuracy: {comparacion.nombres_ensembles[mejor_idx]} ({comparacion.accuracies[mejor_idx]:.4f})\n"
        
        # Mejor diversidad
        mejor_div_idx = comparacion.diversidades.index(max(comparacion.diversidades))
        reporte += f"- Mejor diversidad: {comparacion.nombres_ensembles[mejor_div_idx]} ({comparacion.diversidades[mejor_div_idx]:.4f})\n"
        
        # Mejor estabilidad
        mejor_est_idx = comparacion.estabilidades.index(max(comparacion.estabilidades))
        reporte += f"- Mejor estabilidad: {comparacion.nombres_ensembles[mejor_est_idx]} ({comparacion.estabilidades[mejor_est_idx]:.4f})\n"
        
        # Más rápido
        mas_rapido_idx = comparacion.tiempos_entrenamiento.index(min(comparacion.tiempos_entrenamiento))
        reporte += f"- Más rápido: {comparacion.nombres_ensembles[mas_rapido_idx]} ({comparacion.tiempos_entrenamiento[mas_rapido_idx]:.4f}s)\n"
        
        reporte += "\n" + "="*80 + "\n\n"
        
        # Recomendaciones
        reporte += "RECOMENDACIONES:\n"
        
        # Si hay un ensemble claramente mejor
        if len(comparacion.accuracies) > 1:
            mejor_acc = max(comparacion.accuracies)
            peor_acc = min(comparacion.accuracies)
            mejora = (mejor_acc - peor_acc) / peor_acc * 100
            
            if mejora > 10:
                reporte += f"- El ensemble con mejor accuracy supera al peor por {mejora:.1f}%\n"
            elif mejora > 5:
                reporte += f"- Hay una mejora moderada del {mejora:.1f}% entre ensembles\n"
            else:
                reporte += "- Los ensembles tienen rendimientos similares\n"
        
        # Análisis de diversidad
        diversidad_promedio = sum(comparacion.diversidades) / len(comparacion.diversidades)
        if diversidad_promedio > 0.3:
            reporte += "- Los ensembles muestran buena diversidad en general\n"
        elif diversidad_promedio > 0.1:
            reporte += "- Los ensembles muestran diversidad moderada\n"
        else:
            reporte += "- Los ensembles podrían beneficiarse de mayor diversidad\n"
        
        # Análisis de estabilidad
        estabilidad_promedio = sum(comparacion.estabilidades) / len(comparacion.estabilidades)
        if estabilidad_promedio > 0.8:
            reporte += "- Los ensembles son muy estables\n"
        elif estabilidad_promedio > 0.6:
            reporte += "- Los ensembles son moderadamente estables\n"
        else:
            reporte += "- Los ensembles podrían ser inestables\n"
        
        return reporte

class AnalizadorTendenciasEnsemble:
    """Analiza tendencias en el rendimiento de ensembles"""
    
    def __init__(self):
        pass
    
    def analizar_tendencia_accuracy(self, accuracies: List[float]) -> Dict[str, Any]:
        """Analiza la tendencia en accuracy"""
        if len(accuracies) < 2:
            return {"tendencia": "insuficientes_datos", "descripcion": "Se necesitan al menos 2 puntos"}
        
        # Calcula tendencia lineal
        n = len(accuracies)
        x = list(range(n))
        
        # Regresión lineal simple
        sum_x = sum(x)
        sum_y = sum(accuracies)
        sum_xy = sum(x[i] * accuracies[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        
        numerador = n * sum_xy - sum_x * sum_y
        denominador = n * sum_x2 - sum_x ** 2
        
        if denominador == 0:
            pendiente = 0
        else:
            pendiente = numerador / denominador
        
        # Interpreta la tendencia
        if pendiente > 0.01:
            tendencia = "mejora_significativa"
            descripcion = f"Mejora significativa (pendiente: {pendiente:.4f})"
        elif pendiente > 0.001:
            tendencia = "mejora_moderada"
            descripcion = f"Mejora moderada (pendiente: {pendiente:.4f})"
        elif pendiente > -0.001:
            tendencia = "estable"
            descripcion = f"Estable (pendiente: {pendiente:.4f})"
        elif pendiente > -0.01:
            tendencia = "deterioro_moderado"
            descripcion = f"Deterioro moderado (pendiente: {pendiente:.4f})"
        else:
            tendencia = "deterioro_significativo"
            descripcion = f"Deterioro significativo (pendiente: {pendiente:.4f})"
        
        return {
            "tendencia": tendencia,
            "descripcion": descripcion,
            "pendiente": pendiente,
            "variacion_total": max(accuracies) - min(accuracies)
        }
    
    def analizar_estabilidad_temporal(self, accuracies: List[float]) -> Dict[str, Any]:
        """Analiza la estabilidad temporal del rendimiento"""
        if len(accuracies) < 2:
            return {"estabilidad": "insuficientes_datos"}
        
        # Calcula desviación estándar
        media = sum(accuracies) / len(accuracies)
        varianza = sum((acc - media) ** 2 for acc in accuracies) / len(accuracies)
        desviacion = math.sqrt(varianza)
        
        # Coeficiente de variación
        cv = desviacion / media if media != 0 else 0
        
        # Interpreta la estabilidad
        if cv < 0.05:
            estabilidad = "muy_estable"
            descripcion = "Muy estable (CV < 5%)"
        elif cv < 0.1:
            estabilidad = "estable"
            descripcion = "Estable (CV < 10%)"
        elif cv < 0.2:
            estabilidad = "moderadamente_estable"
            descripcion = "Moderadamente estable (CV < 20%)"
        else:
            estabilidad = "inestable"
            descripcion = f"Inestable (CV: {cv:.1%})"
        
        return {
            "estabilidad": estabilidad,
            "descripcion": descripcion,
            "desviacion_estandar": desviacion,
            "coeficiente_variacion": cv,
            "rango": max(accuracies) - min(accuracies)
        }

# Ejemplo de uso
if __name__ == "__main__":
    print("=== EVALUACIÓN DE ENSEMBLES IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo
    X_train = [
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
        [6, 7], [7, 8], [8, 9], [9, 10], [10, 11]
    ]
    y_train = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]
    
    X_test = [
        [1.5, 2.5], [2.5, 3.5], [3.5, 4.5], [4.5, 5.5]
    ]
    y_test = [0, 0, 1, 1]
    
    print("1. EVALUACIÓN DE UN ENSEMBLE INDIVIDUAL:")
    
    # Crea un ensemble simple para demostración
    from bagging_random_forest import ClasificadorBagging
    from adaboost_implementacion import ClasificadorAdaBoost
    
    # Ensemble 1: Bagging
    ensemble1 = ClasificadorBagging(n_estimadores=5, random_state=42)
    
    # Evaluador
    evaluador = EvaluadorEnsemble(random_state=42)
    
    # Evalúa el ensemble
    resultado = evaluador.evaluar_ensemble(
        ensemble1, X_train, y_train, X_test, y_test
    )
    
    print(f"Resultados del ensemble:")
    print(f"- Accuracy: {resultado.accuracy_ensemble:.4f}")
    print(f"- Diversidad: {resultado.diversidad_ensemble:.4f}")
    print(f"- Estabilidad: {resultado.estabilidad_ensemble:.4f}")
    print(f"- Tiempo entrenamiento: {resultado.tiempo_entrenamiento:.4f}s")
    print(f"- Tiempo predicción: {resultado.tiempo_prediccion:.4f}s")
    
    print("\n" + "="*60)
    
    print("\n2. COMPARACIÓN DE MÚLTIPLES ENSEMBLES:")
    
    # Crea varios ensembles
    ensemble2 = ClasificadorAdaBoost(n_estimadores=5, random_state=42)
    
    # Lista de ensembles para comparar
    ensembles = [
        ("Bagging", ensemble1),
        ("AdaBoost", ensemble2)
    ]
    
    # Comparador
    comparador = ComparadorEnsembles(random_state=42)
    comparacion = comparador.comparar_ensembles(
        ensembles, X_train, y_train, X_test, y_test
    )
    
    print("\n" + "="*60)
    
    print("\n3. REPORTE DE COMPARACIÓN:")
    
    # Genera reporte
    reporte = comparador.generar_reporte_comparacion(comparacion)
    print(reporte)
    
    print("\n" + "="*60)
    
    print("\n4. ANÁLISIS DE TENDENCIAS:")
    
    # Analizador de tendencias
    analizador = AnalizadorTendenciasEnsemble()
    
    # Simula accuracies a lo largo del tiempo
    accuracies_tiempo = [0.75, 0.78, 0.82, 0.85, 0.87]
    
    print("Análisis de tendencia en accuracy:")
    tendencia = analizador.analizar_tendencia_accuracy(accuracies_tiempo)
    print(f"- Tendencia: {tendencia['descripcion']}")
    print(f"- Variación total: {tendencia['variacion_total']:.4f}")
    
    print("\nAnálisis de estabilidad temporal:")
    estabilidad = analizador.analizar_estabilidad_temporal(accuracies_tiempo)
    print(f"- Estabilidad: {estabilidad['descripcion']}")
    print(f"- Coeficiente de variación: {estabilidad['coeficiente_variacion']:.1%}")
    print(f"- Rango: {estabilidad['rango']:.4f}")
    
    print("\n" + "="*60)
    
    print("\n5. RECOMENDACIONES FINALES:")
    
    print("Para mejorar el rendimiento de los ensembles:")
    print("- Aumentar la diversidad entre modelos base")
    print("- Optimizar hiperparámetros de cada algoritmo")
    print("- Considerar diferentes tipos de modelos base")
    print("- Implementar técnicas de regularización")
    print("- Monitorear la estabilidad del ensemble")
    
    print("\nLa evaluación completa de ensembles incluye:")
    print("- Métricas de rendimiento (accuracy, precisión, recall)")
    print("- Análisis de diversidad y correlación")
    print("- Evaluación de estabilidad temporal")
    print("- Comparación de tiempos de entrenamiento y predicción")
    print("- Análisis de tendencias de mejora")

