# Ejercicios Prácticos - Ensemble Methods y Boosting
# Clase 8: Ensemble Methods y Boosting
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple
import random
import math

# Importar las implementaciones de la clase
from fundamentos_ensemble import *
from bagging_random_forest import *
from adaboost_implementacion import *
from gradient_boosting import *
from stacking_blending import *
from evaluacion_ensembles import *

class EjerciciosEnsembleMethods:
    """Ejercicios prácticos para Ensemble Methods y Boosting"""
    
    def __init__(self):
        self.random_state = 42
        random.seed(self.random_state)
    
    def ejercicio_1_fundamentos_ensemble(self):
        """Ejercicio 1: Conceptos básicos de ensemble learning"""
        print("=== EJERCICIO 1: FUNDAMENTOS DE ENSEMBLE LEARNING ===\n")
        
        # Crea un generador de diversidad
        generador = GeneradorDiversidad()
        
        # Genera datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6]]
        y = [0, 0, 1, 1, 1]
        
        # Bootstrap sampling
        X_bootstrap, y_bootstrap = generador.bootstrap_sampling(X, y)
        print(f"Bootstrap sampling: {len(X_bootstrap)} muestras")
        print(f"Original: {len(X)} muestras")
        
        # Feature sampling
        X_feature_sampled = generador.feature_sampling(X, n_features=1)
        print(f"Feature sampling: {len(X_feature_sampled[0])} features")
        
        # Parameter perturbation
        perturbed_params = generador.parameter_perturbation({'learning_rate': 0.1, 'max_depth': 3})
        print(f"Parameter perturbation: {perturbed_params}")
        
        return True
    
    def ejercicio_2_bagging_implementacion(self):
        """Ejercicio 2: Implementación de Bagging"""
        print("\n=== EJERCICIO 2: IMPLEMENTACIÓN DE BAGGING ===\n")
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
        y = [0, 0, 0, 1, 1, 1]
        
        # Crea clasificador base
        clasificador_base = ClasificadorBase()
        
        # Crea ensemble de bagging
        bagging = ClasificadorBagging(n_estimadores=5, random_state=42)
        
        # Entrena el ensemble
        bagging.ajustar(X, y)
        
        # Predice
        predicciones = bagging.predecir(X)
        print(f"Predicciones Bagging: {predicciones}")
        
        # Probabilidades
        probas = bagging.predecir_proba(X)
        print(f"Probabilidades: {probas}")
        
        return True
    
    def ejercicio_3_random_forest(self):
        """Ejercicio 3: Random Forest"""
        print("\n=== EJERCICIO 3: RANDOM FOREST ===\n")
        
        # Datos de ejemplo
        X = [[1, 2, 3], [2, 3, 4], [3, 4, 5], [4, 5, 6], [5, 6, 7]]
        y = [0, 0, 1, 1, 1]
        
        # Crea Random Forest
        rf = ClasificadorRandomForest(n_estimadores=3, max_depth=3, random_state=42)
        
        # Entrena
        rf.ajustar(X, y)
        
        # Predice
        predicciones = rf.predecir(X)
        print(f"Predicciones Random Forest: {predicciones}")
        
        # OOB Score
        oob_score = rf.estimar_oob_score(X, y)
        print(f"OOB Score: {oob_score:.4f}")
        
        # Feature importance
        importancia = rf.obtener_importancia_features()
        print(f"Feature importance: {importancia}")
        
        return True
    
    def ejercicio_4_adaboost_clasificacion(self):
        """Ejercicio 4: AdaBoost para clasificación"""
        print("\n=== EJERCICIO 4: ADABOOST PARA CLASIFICACIÓN ===\n")
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
        y = [0, 0, 0, 1, 1, 1]
        
        # Crea AdaBoost
        adaboost = ClasificadorAdaBoost(n_estimadores=10, random_state=42)
        
        # Entrena
        adaboost.ajustar(X, y)
        
        # Predice
        predicciones = adaboost.predecir(X)
        print(f"Predicciones AdaBoost: {predicciones}")
        
        # Probabilidades
        probas = adaboost.predecir_proba(X)
        print(f"Probabilidades: {probas}")
        
        # Estadísticas
        stats = adaboost.obtener_estadisticas_entrenamiento()
        print(f"Estimadores entrenados: {stats['n_estimadores_entrenados']}")
        
        return True
    
    def ejercicio_5_adaboost_regresion(self):
        """Ejercicio 5: AdaBoost para regresión"""
        print("\n=== EJERCICIO 5: ADABOOST PARA REGRESIÓN ===\n")
        
        # Datos de ejemplo
        X = [[1], [2], [3], [4], [5], [6]]
        y = [2.1, 4.2, 6.1, 8.3, 10.2, 12.1]
        
        # Crea AdaBoost para regresión
        adaboost_reg = AdaBoostRegresion(n_estimadores=10, random_state=42)
        
        # Entrena
        adaboost_reg.ajustar(X, y)
        
        # Predice
        predicciones = adaboost_reg.predecir(X)
        print(f"Predicciones AdaBoost Regresión: {[f'{p:.2f}' for p in predicciones]}")
        
        # Estadísticas
        stats = adaboost_reg.obtener_estadisticas_entrenamiento()
        print(f"Estimadores entrenados: {stats['n_estimadores_entrenados']}")
        
        return True
    
    def ejercicio_6_gradient_boosting_regresion(self):
        """Ejercicio 6: Gradient Boosting para regresión"""
        print("\n=== EJERCICIO 6: GRADIENT BOOSTING PARA REGRESIÓN ===\n")
        
        # Datos de ejemplo
        X = [[1], [2], [3], [4], [5], [6]]
        y = [2.1, 4.2, 6.1, 8.3, 10.2, 12.1]
        
        # Crea Gradient Boosting
        gbm = GradientBoostingRegresion(n_estimadores=20, learning_rate=0.1, random_state=42)
        
        # Entrena
        gbm.ajustar(X, y)
        
        # Predice
        predicciones = gbm.predecir(X)
        print(f"Predicciones GBM: {[f'{p:.2f}' for p in predicciones]}")
        
        # Estadísticas
        stats = gbm.obtener_estadisticas_entrenamiento()
        print(f"Estimadores entrenados: {stats['n_estimadores_entrenados']}")
        print(f"Convergencia: {stats['convergencia']}")
        
        return True
    
    def ejercicio_7_gradient_boosting_clasificacion(self):
        """Ejercicio 7: Gradient Boosting para clasificación"""
        print("\n=== EJERCICIO 7: GRADIENT BOOSTING PARA CLASIFICACIÓN ===\n")
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
        y = [0, 0, 0, 1, 1, 1]
        
        # Crea Gradient Boosting para clasificación
        gbm_clf = GradientBoostingClasificacion(n_estimadores=20, learning_rate=0.1, random_state=42)
        
        # Entrena
        gbm_clf.ajustar(X, y)
        
        # Predice
        predicciones = gbm_clf.predecir(X)
        print(f"Predicciones GBM Clasificación: {predicciones}")
        
        # Probabilidades
        probas = gbm_clf.predecir_proba(X)
        print(f"Probabilidades: {probas}")
        
        return True
    
    def ejercicio_8_stacking_ensemble(self):
        """Ejercicio 8: Stacking Ensemble"""
        print("\n=== EJERCICIO 8: STACKING ENSEMBLE ===\n")
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
        y = [0, 0, 0, 1, 1, 1]
        
        # Modelos base simples
        from stacking_blending import RegresorSimple, ClasificadorSimple
        
        modelos_base = [
            ("Clasificador Mayoría", ClasificadorSimple("mayoria")),
            ("Clasificador Umbral", ClasificadorSimple("umbral"))
        ]
        
        # Meta-learner
        meta_learner = ClasificadorSimple("umbral")
        
        # Crea Stacking
        stacking = StackingEnsemble(
            modelos_base=modelos_base,
            meta_learner=meta_learner,
            cv_folds=3,
            random_state=42
        )
        
        # Entrena
        stacking.ajustar(X, y)
        
        # Predice
        predicciones = stacking.predecir(X)
        print(f"Predicciones Stacking: {predicciones}")
        
        # Estadísticas
        stats = stacking.obtener_estadisticas()
        print(f"Modelos base: {stats['nombres_modelos']}")
        
        return True
    
    def ejercicio_9_blending_ensemble(self):
        """Ejercicio 9: Blending Ensemble"""
        print("\n=== EJERCICIO 9: BLENDING ENSEMBLE ===\n")
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
        y = [0, 0, 0, 1, 1, 1]
        
        # Modelos base
        from stacking_blending import RegresorSimple, ClasificadorSimple
        
        modelos_base = [
            ("Clasificador Mayoría", ClasificadorSimple("mayoria")),
            ("Clasificador Umbral", ClasificadorSimple("umbral"))
        ]
        
        # Meta-learner
        meta_learner = ClasificadorSimple("umbral")
        
        # Crea Blending
        blending = BlendingEnsemble(
            modelos_base=modelos_base,
            meta_learner=meta_learner,
            holdout_ratio=0.3,
            random_state=42
        )
        
        # Entrena
        blending.ajustar(X, y)
        
        # Predice
        predicciones = blending.predecir(X)
        print(f"Predicciones Blending: {predicciones}")
        
        # Estadísticas
        stats = blending.obtener_estadisticas()
        print(f"Holdout ratio: {stats['holdout_ratio']}")
        
        return True
    
    def ejercicio_10_evaluacion_ensemble(self):
        """Ejercicio 10: Evaluación de Ensemble"""
        print("\n=== EJERCICIO 10: EVALUACIÓN DE ENSEMBLE ===\n")
        
        # Datos de ejemplo
        X_train = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6]]
        y_train = [0, 0, 0, 1, 1]
        X_test = [[1.5, 2.5], [2.5, 3.5], [3.5, 4.5]]
        y_test = [0, 0, 1]
        
        # Crea ensemble
        ensemble = ClasificadorBagging(n_estimadores=3, random_state=42)
        
        # Evaluador
        evaluador = EvaluadorEnsemble(random_state=42)
        
        # Evalúa
        resultado = evaluador.evaluar_ensemble(
            ensemble, X_train, y_train, X_test, y_test
        )
        
        print(f"Accuracy ensemble: {resultado.accuracy_ensemble:.4f}")
        print(f"Diversidad: {resultado.diversidad_ensemble:.4f}")
        print(f"Estabilidad: {resultado.estabilidad_ensemble:.4f}")
        
        return True
    
    def ejercicio_11_comparacion_ensembles(self):
        """Ejercicio 11: Comparación de Ensembles"""
        print("\n=== EJERCICIO 11: COMPARACIÓN DE ENSEMBLES ===\n")
        
        # Datos de ejemplo
        X_train = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6]]
        y_train = [0, 0, 0, 1, 1]
        X_test = [[1.5, 2.5], [2.5, 3.5], [3.5, 4.5]]
        y_test = [0, 0, 1]
        
        # Crea diferentes ensembles
        bagging = ClasificadorBagging(n_estimadores=3, random_state=42)
        adaboost = ClasificadorAdaBoost(n_estimadores=3, random_state=42)
        
        ensembles = [
            ("Bagging", bagging),
            ("AdaBoost", adaboost)
        ]
        
        # Comparador
        comparador = ComparadorEnsembles(random_state=42)
        
        # Compara
        comparacion = comparador.comparar_ensembles(
            ensembles, X_train, y_train, X_test, y_test
        )
        
        print(f"Ensembles comparados: {comparacion.nombres_ensembles}")
        print(f"Accuracies: {[f'{acc:.4f}' for acc in comparacion.accuracies]}")
        
        return True
    
    def ejercicio_12_analisis_diversidad(self):
        """Ejercicio 12: Análisis de Diversidad"""
        print("\n=== EJERCICIO 12: ANÁLISIS DE DIVERSIDAD ===\n")
        
        # Crea evaluador de diversidad
        evaluador_div = EvaluadorDiversidad()
        
        # Predicciones de ejemplo
        pred1 = [0, 0, 1, 1, 0]
        pred2 = [0, 1, 1, 1, 0]
        pred3 = [1, 0, 0, 1, 1]
        
        # Calcula diversidad basada en predicciones
        diversidad_pred = evaluador_div.calcular_diversidad_predicciones([pred1, pred2, pred3])
        print(f"Diversidad basada en predicciones: {diversidad_pred:.4f}")
        
        # Calcula diversidad basada en errores
        y_true = [0, 0, 1, 1, 0]
        errores = []
        for pred in [pred1, pred2, pred3]:
            error = sum(1 for i in range(len(y_true)) if pred[i] != y_true[i]) / len(y_true)
            errores.append(error)
        
        diversidad_error = evaluador_div.calcular_diversidad_errores(errores)
        print(f"Diversidad basada en errores: {diversidad_error:.4f}")
        
        return True
    
    def ejercicio_13_optimizacion_hiperparametros(self):
        """Ejercicio 13: Optimización de Hiperparámetros"""
        print("\n=== EJERCICIO 13: OPTIMIZACIÓN DE HIPERPARÁMETROS ===\n")
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
        y = [0, 0, 0, 1, 1, 1]
        
        # Diferentes configuraciones
        configuraciones = [
            {"n_estimadores": 5, "max_depth": 2},
            {"n_estimadores": 10, "max_depth": 3},
            {"n_estimadores": 15, "max_depth": 4}
        ]
        
        mejores_params = None
        mejor_score = 0.0
        
        for config in configuraciones:
            # Crea ensemble con configuración
            ensemble = ClasificadorRandomForest(
                n_estimadores=config["n_estimadores"],
                max_depth=config["max_depth"],
                random_state=42
            )
            
            # Entrena y evalúa
            ensemble.ajustar(X, y)
            predicciones = ensemble.predecir(X)
            
            # Calcula accuracy
            accuracy = sum(1 for i in range(len(y)) if predicciones[i] == y[i]) / len(y)
            
            print(f"Configuración {config}: Accuracy = {accuracy:.4f}")
            
            if accuracy > mejor_score:
                mejor_score = accuracy
                mejores_params = config
        
        print(f"\nMejor configuración: {mejores_params}")
        print(f"Mejor score: {mejor_score:.4f}")
        
        return True
    
    def ejercicio_14_ensemble_personalizado(self):
        """Ejercicio 14: Ensemble Personalizado"""
        print("\n=== EJERCICIO 14: ENSEMBLE PERSONALIZADO ===\n")
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
        y = [0, 0, 0, 1, 1, 1]
        
        # Crea diferentes tipos de ensembles
        bagging = ClasificadorBagging(n_estimadores=3, random_state=42)
        adaboost = ClasificadorAdaBoost(n_estimadores=3, random_state=42)
        
        # Entrena ambos
        bagging.ajustar(X, y)
        adaboost.ajustar(X, y)
        
        # Predicciones
        pred_bagging = bagging.predecir(X)
        pred_adaboost = adaboost.predecir(X)
        
        # Combina predicciones (votación mayoritaria)
        combinador = CombinadorModelos()
        
        predicciones_combinadas = []
        for i in range(len(X)):
            votos = [pred_bagging[i], pred_adaboost[i]]
            voto_final = combinador.votacion_mayoritaria(votos)
            predicciones_combinadas.append(voto_final)
        
        print(f"Predicciones Bagging: {pred_bagging}")
        print(f"Predicciones AdaBoost: {pred_adaboost}")
        print(f"Predicciones combinadas: {predicciones_combinadas}")
        
        return True
    
    def ejercicio_15_aplicacion_mundo_real(self):
        """Ejercicio 15: Aplicación del Mundo Real"""
        print("\n=== EJERCICIO 15: APLICACIÓN DEL MUNDO REAL ===\n")
        
        # Simula datos de detección de fraude
        print("Simulando sistema de detección de fraude con ensembles...")
        
        # Características: [monto_transaccion, hora_dia, ubicacion_riesgo, historial_cliente]
        transacciones = [
            [100, 14, 0, 0.8],    # Transacción normal
            [5000, 2, 1, 0.2],    # Transacción sospechosa
            [50, 12, 0, 0.9],     # Transacción normal
            [10000, 3, 1, 0.1],   # Transacción muy sospechosa
            [200, 15, 0, 0.7],    # Transacción normal
            [8000, 1, 1, 0.3]     # Transacción sospechosa
        ]
        
        # Labels: 0 = normal, 1 = fraude
        labels = [0, 1, 0, 1, 0, 1]
        
        # Crea ensemble robusto
        ensemble_fraude = ClasificadorRandomForest(
            n_estimadores=10, 
            max_depth=4, 
            random_state=42
        )
        
        # Entrena
        ensemble_fraude.ajustar(transacciones, labels)
        
        # Predice nuevas transacciones
        nuevas_transacciones = [
            [150, 13, 0, 0.6],    # Probablemente normal
            [15000, 4, 1, 0.0]    # Probablemente fraude
        ]
        
        predicciones = ensemble_fraude.predecir(nuevas_transacciones)
        probas = ensemble_fraude.predecir_proba(nuevas_transacciones)
        
        print("Nuevas transacciones:")
        for i, trans in enumerate(nuevas_transacciones):
            clase = "FRAUDE" if predicciones[i] == 1 else "NORMAL"
            confianza = max(probas[i])
            print(f"Transacción {i+1}: {trans} -> {clase} (confianza: {confianza:.2f})")
        
        print("\nEl ensemble proporciona:")
        print("- Mayor robustez contra ataques adversarios")
        print("- Mejor generalización a nuevos patrones de fraude")
        print("- Reducción de falsos positivos y negativos")
        print("- Interpretabilidad a través de feature importance")
        
        return True
    
    def ejecutar_todos_ejercicios(self):
        """Ejecuta todos los ejercicios"""
        print("=== EJERCICIOS PRÁCTICOS - ENSEMBLE METHODS Y BOOSTING ===\n")
        
        ejercicios = [
            self.ejercicio_1_fundamentos_ensemble,
            self.ejercicio_2_bagging_implementacion,
            self.ejercicio_3_random_forest,
            self.ejercicio_4_adaboost_clasificacion,
            self.ejercicio_5_adaboost_regresion,
            self.ejercicio_6_gradient_boosting_regresion,
            self.ejercicio_7_gradient_boosting_clasificacion,
            self.ejercicio_8_stacking_ensemble,
            self.ejercicio_9_blending_ensemble,
            self.ejercicio_10_evaluacion_ensemble,
            self.ejercicio_11_comparacion_ensembles,
            self.ejercicio_12_analisis_diversidad,
            self.ejercicio_13_optimizacion_hiperparametros,
            self.ejercicio_14_ensemble_personalizado,
            self.ejercicio_15_aplicacion_mundo_real
        ]
        
        resultados = []
        for i, ejercicio in enumerate(ejercicios, 1):
            try:
                print(f"\n{'='*60}")
                print(f"EJECUTANDO EJERCICIO {i}/15")
                print(f"{'='*60}")
                
                resultado = ejercicio()
                resultados.append(resultado)
                
                print(f"\n✓ Ejercicio {i} completado exitosamente")
                
            except Exception as e:
                print(f"\n✗ Error en ejercicio {i}: {e}")
                resultados.append(False)
        
        # Resumen final
        print(f"\n{'='*60}")
        print("RESUMEN FINAL")
        print(f"{'='*60}")
        
        exitosos = sum(resultados)
        total = len(resultados)
        
        print(f"Ejercicios completados exitosamente: {exitosos}/{total}")
        print(f"Porcentaje de éxito: {(exitosos/total)*100:.1f}%")
        
        if exitosos == total:
            print("\n🎉 ¡Todos los ejercicios completados exitosamente!")
        elif exitosos >= total * 0.8:
            print("\n👍 ¡Excelente trabajo! La mayoría de ejercicios completados.")
        else:
            print("\n⚠️ Algunos ejercicios tuvieron problemas. Revisa los errores.")
        
        return resultados

# Ejecutar ejercicios si se ejecuta directamente
if __name__ == "__main__":
    ejercicios = EjerciciosEnsembleMethods()
    ejercicios.ejecutar_todos_ejercicios()

