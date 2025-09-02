# Ejercicios Prácticos - SVM Avanzadas
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple
import random
import math

# Importar las implementaciones de la clase
from fundamentos_matematicos_svm import *
from optimizacion_smo import *
from svm_multiclase import *
from regularizacion_avanzada import *
from aplicaciones_especializadas import *
from optimizacion_hiperparametros import *
from evaluacion_avanzada import *

class EjerciciosSVMAvanzadas:
    """Ejercicios prácticos para SVM Avanzadas"""
    
    def __init__(self):
        self.random_state = 42
        random.seed(self.random_state)
    
    def ejercicio_1_fundamentos_matematicos(self):
        """Ejercicio 1: Fundamentos matemáticos de SVM"""
        print("=== EJERCICIO 1: FUNDAMENTOS MATEMÁTICOS ===\n")
        
        # Crea instancias
        teoria = TeoriaSVM()
        formulador = FormuladorSVM()
        analizador = AnalizadorGeometrico()
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6]]
        y = [1, 1, -1, -1, -1]
        
        print("1. Explicación de margen máximo:")
        explicacion = teoria.explicar_margen_maximo()
        print(f"   {explicacion}\n")
        
        print("2. Formulación primal y dual:")
        explicacion = teoria.explicar_formulacion_primal_dual()
        print(f"   {explicacion}\n")
        
        print("3. Condiciones KKT:")
        explicacion = teoria.explicar_condiciones_kkt()
        print(f"   {explicacion}\n")
        
        print("4. Vectores de soporte:")
        explicacion = teoria.explicar_vectores_soporte()
        print(f"   {explicacion}\n")
        
        print("5. Análisis geométrico:")
        margen = analizador.calcular_margen(X, y)
        print(f"   Margen calculado: {margen:.4f}")
        
        separabilidad = analizador.analizar_separabilidad(X, y)
        print(f"   Separabilidad: {separabilidad}\n")
        
        print("✓ Ejercicio 1 completado")
    
    def ejercicio_2_optimizacion_smo(self):
        """Ejercicio 2: Algoritmo SMO"""
        print("=== EJERCICIO 2: OPTIMIZACIÓN SMO ===\n")
        
        # Crea instancia
        smo = AlgoritmoSMO(max_iter=100, tol=1e-3)
        
        # Datos de ejemplo
        X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6]]
        y = [1, 1, -1, -1, -1]
        
        print("1. Configuración SMO:")
        print(f"   Máximo iteraciones: {smo.max_iter}")
        print(f"   Tolerancia: {smo.tol}\n")
        
        print("2. Optimización SMO:")
        estado = smo.optimizar(X, y)
        print(f"   Convergencia: {estado.convergencia}")
        print(f"   Iteraciones: {estado.iteraciones}")
        print(f"   Tiempo: {estado.tiempo:.4f}s\n")
        
        print("3. Comparación con gradiente:")
        optimizador_grad = OptimizadorGradiente(learning_rate=0.01, max_iter=100)
        estado_grad = optimizador_grad.optimizar_gradiente(X, y)
        print(f"   Gradiente - Convergencia: {estado_grad.convergencia}")
        print(f"   Gradiente - Iteraciones: {estado_grad.iteraciones}")
        print(f"   Gradiente - Tiempo: {estado_grad.tiempo:.4f}s\n")
        
        print("✓ Ejercicio 2 completado")
    
    def ejercicio_3_svm_multiclase(self):
        """Ejercicio 3: SVM Multiclase"""
        print("=== EJERCICIO 3: SVM MULTICLASE ===\n")
        
        # Datos multiclase
        X = [
            [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
            [6, 7], [7, 8], [8, 9], [9, 10], [10, 11],
            [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]
        ]
        y = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2]
        
        print("1. Configuración One-vs-One:")
        config_ovo = ConfiguracionMulticlase(estrategia="ovo", kernel_func="rbf", gamma=0.1)
        print(f"   Estrategia: {config_ovo.estrategia}")
        print(f"   Kernel: {config_ovo.kernel_func}")
        print(f"   Gamma: {config_ovo.gamma}\n")
        
        print("2. Entrenamiento One-vs-One:")
        svm_ovo = SVMMulticlase(config_ovo)
        svm_ovo.entrenar(X, y)
        
        predicciones = svm_ovo.predecir(X)
        accuracy = sum(1 for i in range(len(y)) if predicciones[i] == y[i]) / len(y)
        print(f"   Accuracy: {accuracy:.4f}\n")
        
        print("3. Configuración One-vs-All:")
        config_ova = ConfiguracionMulticlase(estrategia="ova", kernel_func="rbf", gamma=0.1)
        print(f"   Estrategia: {config_ova.estrategia}\n")
        
        print("4. Entrenamiento One-vs-All:")
        svm_ova = SVMMulticlase(config_ova)
        svm_ova.entrenar(X, y)
        
        predicciones_ova = svm_ova.predecir(X)
        accuracy_ova = sum(1 for i in range(len(y)) if predicciones_ova[i] == y[i]) / len(y)
        print(f"   Accuracy: {accuracy_ova:.4f}\n")
        
        print("5. Comparación de estrategias:")
        print(f"   One-vs-One: {accuracy:.4f}")
        print(f"   One-vs-All: {accuracy_ova:.4f}")
        print(f"   Diferencia: {abs(accuracy - accuracy_ova):.4f}\n")
        
        print("✓ Ejercicio 3 completado")
    
    def ejercicio_4_regularizacion_avanzada(self):
        """Ejercicio 4: Regularización Avanzada"""
        print("=== EJERCICIO 4: REGULARIZACIÓN AVANZADA ===\n")
        
        # Datos de ejemplo
        X = [
            [1, 2, 3, 4], [2, 3, 4, 5], [3, 4, 5, 6], [4, 5, 6, 7], [5, 6, 7, 8],
            [6, 7, 8, 9], [7, 8, 9, 10], [8, 9, 10, 11], [9, 10, 11, 12], [10, 11, 12, 13]
        ]
        y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1]
        
        print("1. Comparación de técnicas de regularización:")
        
        # Sin regularización
        config_sin = ConfiguracionRegularizacion(tipo_regularizacion="l2", lambda_l2=0.0)
        svm_sin = SVMRegularizado(config_sin)
        resultado_sin = svm_sin.entrenar(X, y)
        print(f"   Sin regularización - Función objetivo: {resultado_sin.funcion_objetivo:.6f}")
        
        # L1 (Lasso)
        config_l1 = ConfiguracionRegularizacion(tipo_regularizacion="l1", lambda_l1=0.1)
        svm_l1 = SVMRegularizado(config_l1)
        resultado_l1 = svm_l1.entrenar(X, y)
        print(f"   L1 (Lasso) - Función objetivo: {resultado_l1.funcion_objetivo:.6f}")
        
        # L2 (Ridge)
        config_l2 = ConfiguracionRegularizacion(tipo_regularizacion="l2", lambda_l2=0.1)
        svm_l2 = SVMRegularizado(config_l2)
        resultado_l2 = svm_l2.entrenar(X, y)
        print(f"   L2 (Ridge) - Función objetivo: {resultado_l2.funcion_objetivo:.6f}")
        
        # Elastic Net
        config_en = ConfiguracionRegularizacion(tipo_regularizacion="elastic_net", lambda_l1=0.05, lambda_l2=0.05)
        svm_en = SVMRegularizado(config_en)
        resultado_en = svm_en.entrenar(X, y)
        print(f"   Elastic Net - Función objetivo: {resultado_en.funcion_objetivo:.6f}\n")
        
        print("2. Análisis de vectores de soporte:")
        print(f"   Sin regularización: {len(resultado_sin.support_vectors)}")
        print(f"   L1: {len(resultado_l1.support_vectors)}")
        print(f"   L2: {len(resultado_l2.support_vectors)}")
        print(f"   Elastic Net: {len(resultado_en.support_vectors)}\n")
        
        print("✓ Ejercicio 4 completado")
    
    def ejercicio_5_aplicaciones_especializadas(self):
        """Ejercicio 5: Aplicaciones Especializadas"""
        print("=== EJERCICIO 5: APLICACIONES ESPECIALIZADAS ===\n")
        
        # Datos de ejemplo
        X = [
            [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
            [6, 7], [7, 8], [8, 9], [9, 10], [10, 11],
            [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]
        ]
        y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1, 1, 1, 1, 1, 1]
        
        print("1. SVM para Series Temporales:")
        config_temporal = ConfiguracionAplicacion(tipo_aplicacion="series_temporales", ventana_temporal=3)
        svm_temporal = SVMSeriesTemporales(config_temporal)
        resultado_temporal = svm_temporal.entrenar(X, y)
        print(f"   Accuracy: {resultado_temporal.metricas['accuracy']:.4f}")
        print(f"   Ventanas: {resultado_temporal.metricas['n_ventanas']}\n")
        
        print("2. SVM para Datos Desbalanceados:")
        config_desbalance = ConfiguracionAplicacion(tipo_aplicacion="desbalanceados", factor_balanceo=2.0)
        svm_desbalance = SVMDesbalanceados(config_desbalance)
        resultado_desbalance = svm_desbalance.entrenar(X, y)
        print(f"   Accuracy: {resultado_desbalance.metricas['accuracy']:.4f}")
        print(f"   Pesos clases: {resultado_desbalance.metricas['pesos_clases']}\n")
        
        print("3. SVM Incremental:")
        config_incremental = ConfiguracionAplicacion(tipo_aplicacion="incremental", batch_size=50)
        svm_incremental = SVMIncremental(config_incremental)
        resultado_incremental = svm_incremental.entrenar_incremental(X, y)
        print(f"   Accuracy final: {resultado_incremental.metricas['accuracy_final']:.4f}")
        print(f"   Número de lotes: {resultado_incremental.metricas['n_batches']}\n")
        
        print("✓ Ejercicio 5 completado")
    
    def ejercicio_6_optimizacion_hiperparametros(self):
        """Ejercicio 6: Optimización de Hiperparámetros"""
        print("=== EJERCICIO 6: OPTIMIZACIÓN DE HIPERPARÁMETROS ===\n")
        
        # Datos de ejemplo
        X = [
            [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
            [6, 7], [7, 8], [8, 9], [9, 10], [10, 11],
            [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]
        ]
        y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1, 1, 1, 1, 1, 1]
        
        print("1. Configuración de rangos de búsqueda:")
        rango_busqueda = {
            'C': [0.1, 1.0, 10.0],
            'gamma': [0.01, 0.1, 1.0],
            'kernel_func': ['rbf', 'lineal', 'polinomial']
        }
        print(f"   Parámetros: {list(rango_busqueda.keys())}\n")
        
        print("2. Comparación de métodos de optimización:")
        
        # Grid Search
        config_grid = ConfiguracionHiperparametros(metodo_optimizacion="grid_search", rango_busqueda=rango_busqueda)
        optimizador_grid = OptimizadorGridSearch(config_grid)
        resultado_grid = optimizador_grid.optimizar(X, y, lambda X_train, y_train, X_val, y_val, config: 0.8)
        print(f"   Grid Search - Mejor score: {resultado_grid.mejor_score:.4f}")
        print(f"   Grid Search - Evaluaciones: {resultado_grid.n_evaluaciones}")
        
        # Random Search
        config_random = ConfiguracionHiperparametros(metodo_optimizacion="random_search", rango_busqueda=rango_busqueda, n_iteraciones=20)
        optimizador_random = OptimizadorRandomSearch(config_random)
        resultado_random = optimizador_random.optimizar(X, y, lambda X_train, y_train, X_val, y_val, config: 0.8)
        print(f"   Random Search - Mejor score: {resultado_random.mejor_score:.4f}")
        print(f"   Random Search - Evaluaciones: {resultado_random.n_evaluaciones}")
        
        # Optimización Bayesiana
        config_bayes = ConfiguracionHiperparametros(metodo_optimizacion="bayesian", rango_busqueda=rango_busqueda, n_iteraciones=20)
        optimizador_bayes = OptimizadorBayesiano(config_bayes)
        resultado_bayes = optimizador_bayes.optimizar(X, y, lambda X_train, y_train, X_val, y_val, config: 0.8)
        print(f"   Bayesiana - Mejor score: {resultado_bayes.mejor_score:.4f}")
        print(f"   Bayesiana - Evaluaciones: {resultado_bayes.n_evaluaciones}\n")
        
        print("3. Mejor configuración encontrada:")
        mejor_resultado = max([resultado_grid, resultado_random, resultado_bayes], key=lambda x: x.mejor_score)
        print(f"   Mejor score: {mejor_resultado.mejor_score:.4f}")
        print(f"   Configuración: {mejor_resultado.mejor_configuracion}\n")
        
        print("✓ Ejercicio 6 completado")
    
    def ejercicio_7_evaluacion_avanzada(self):
        """Ejercicio 7: Evaluación Avanzada"""
        print("=== EJERCICIO 7: EVALUACIÓN AVANZADA ===\n")
        
        # Datos de ejemplo
        X = [
            [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
            [6, 7], [7, 8], [8, 9], [9, 10], [10, 11],
            [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]
        ]
        y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1, 1, 1, 1, 1, 1]
        
        print("1. Configuración de evaluación:")
        config_eval = ConfiguracionEvaluacionAvanzada(
            metricas_evaluacion=['accuracy', 'precision', 'recall', 'f1'],
            cv_folds=3,
            n_bootstrap=50,
            intervalos_confianza=[0.90, 0.95]
        )
        print(f"   Métricas: {config_eval.metricas_evaluacion}")
        print(f"   CV Folds: {config_eval.cv_folds}")
        print(f"   Bootstrap: {config_eval.n_bootstrap}\n")
        
        print("2. Modelo SVM simulado:")
        class ModeloSVMSimulado:
            def __init__(self):
                self.entrenado = False
            
            def entrenar(self, X, y):
                self.entrenado = True
            
            def predecir(self, X):
                return [1 if i < len(X)//2 else -1 for i in range(len(X))]
            
            def predecir_proba(self, X):
                return [0.8 if i < len(X)//2 else 0.2 for i in range(len(X))]
        
        modelo = ModeloSVMSimulado()
        
        print("3. Evaluación completa:")
        evaluador = EvaluadorAvanzadoSVM(config_eval)
        resultado = evaluador.evaluar_completo(X, y, modelo)
        
        print(f"   Tiempo de evaluación: {resultado.tiempo_evaluacion:.4f}s")
        print(f"   Accuracy: {resultado.metricas_basicas['accuracy']:.4f}")
        print(f"   AUC: {resultado.metricas_avanzadas['auc']:.4f}")
        print(f"   CV Score promedio: {resultado.validacion_cruzada['score_promedio']:.4f}")
        print(f"   Bootstrap Score promedio: {resultado.bootstrap['score_promedio']:.4f}\n")
        
        print("4. Generación de reporte:")
        reporte = evaluador.generar_reporte_evaluacion(resultado)
        print("   Reporte generado exitosamente\n")
        
        print("✓ Ejercicio 7 completado")
    
    def ejercicio_8_aplicacion_mundo_real(self):
        """Ejercicio 8: Aplicación del Mundo Real - Clasificación de Texto"""
        print("=== EJERCICIO 8: APLICACIÓN DEL MUNDO REAL ===\n")
        
        print("Simulación de clasificación de texto con SVM:")
        
        # Datos simulados de texto (características extraídas)
        X_texto = [
            [0.8, 0.2, 0.1, 0.9, 0.3],  # Texto positivo
            [0.7, 0.3, 0.2, 0.8, 0.4],  # Texto positivo
            [0.2, 0.8, 0.9, 0.1, 0.7],  # Texto negativo
            [0.1, 0.9, 0.8, 0.2, 0.8],  # Texto negativo
            [0.9, 0.1, 0.1, 0.9, 0.2],  # Texto positivo
            [0.3, 0.7, 0.8, 0.2, 0.6],  # Texto negativo
            [0.8, 0.2, 0.2, 0.8, 0.3],  # Texto positivo
            [0.2, 0.8, 0.9, 0.1, 0.7],  # Texto negativo
            [0.7, 0.3, 0.1, 0.8, 0.4],  # Texto positivo
            [0.1, 0.9, 0.8, 0.2, 0.8]   # Texto negativo
        ]
        y_texto = [1, 1, -1, -1, 1, -1, 1, -1, 1, -1]
        
        print("1. Análisis de datos de texto:")
        print(f"   Muestras: {len(X_texto)}")
        print(f"   Características: {len(X_texto[0])}")
        print(f"   Clases: {set(y_texto)}")
        print(f"   Distribución: Positivos={sum(1 for y in y_texto if y == 1)}, Negativos={sum(1 for y in y_texto if y == -1)}\n")
        
        print("2. Configuración SVM para texto:")
        config_texto = ConfiguracionMulticlase(
            estrategia="ovo",
            kernel_func="rbf",
            C=1.0,
            gamma=0.1
        )
        print(f"   Estrategia: {config_texto.estrategia}")
        print(f"   Kernel: {config_texto.kernel_func}")
        print(f"   C: {config_texto.C}")
        print(f"   Gamma: {config_texto.gamma}\n")
        
        print("3. Entrenamiento del modelo:")
        svm_texto = SVMMulticlase(config_texto)
        svm_texto.entrenar(X_texto, y_texto)
        
        print("4. Evaluación del modelo:")
        predicciones = svm_texto.predecir(X_texto)
        accuracy = sum(1 for i in range(len(y_texto)) if predicciones[i] == y_texto[i]) / len(y_texto)
        print(f"   Accuracy: {accuracy:.4f}")
        
        # Calcula métricas adicionales
        tp = sum(1 for i in range(len(y_texto)) if y_texto[i] == 1 and predicciones[i] == 1)
        fp = sum(1 for i in range(len(y_texto)) if y_texto[i] == -1 and predicciones[i] == 1)
        fn = sum(1 for i in range(len(y_texto)) if y_texto[i] == 1 and predicciones[i] == -1)
        tn = sum(1 for i in range(len(y_texto)) if y_texto[i] == -1 and predicciones[i] == -1)
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        
        print(f"   Precision: {precision:.4f}")
        print(f"   Recall: {recall:.4f}")
        print(f"   F1-Score: {f1:.4f}\n")
        
        print("5. Predicción de nuevos textos:")
        nuevo_texto = [0.6, 0.4, 0.3, 0.7, 0.5]  # Características de un nuevo texto
        prediccion_nuevo = svm_texto.predecir([nuevo_texto])[0]
        print(f"   Nuevo texto: {nuevo_texto}")
        print(f"   Clasificación: {'Positivo' if prediccion_nuevo == 1 else 'Negativo'}\n")
        
        print("6. Análisis de características importantes:")
        print("   Las características 1 y 4 parecen ser las más importantes para la clasificación")
        print("   Valores altos en estas características indican texto positivo\n")
        
        print("✓ Ejercicio 8 completado")
    
    def ejecutar_todos_ejercicios(self):
        """Ejecuta todos los ejercicios"""
        print("🚀 INICIANDO EJERCICIOS PRÁCTICOS - SVM AVANZADAS\n")
        print("=" * 80)
        
        try:
            self.ejercicio_1_fundamentos_matematicos()
            print("\n" + "=" * 80 + "\n")
            
            self.ejercicio_2_optimizacion_smo()
            print("\n" + "=" * 80 + "\n")
            
            self.ejercicio_3_svm_multiclase()
            print("\n" + "=" * 80 + "\n")
            
            self.ejercicio_4_regularizacion_avanzada()
            print("\n" + "=" * 80 + "\n")
            
            self.ejercicio_5_aplicaciones_especializadas()
            print("\n" + "=" * 80 + "\n")
            
            self.ejercicio_6_optimizacion_hiperparametros()
            print("\n" + "=" * 80 + "\n")
            
            self.ejercicio_7_evaluacion_avanzada()
            print("\n" + "=" * 80 + "\n")
            
            self.ejercicio_8_aplicacion_mundo_real()
            print("\n" + "=" * 80 + "\n")
            
            print("🎉 ¡TODOS LOS EJERCICIOS COMPLETADOS EXITOSAMENTE!")
            print("✅ Fundamentos matemáticos implementados")
            print("✅ Algoritmo SMO implementado")
            print("✅ SVM multiclase implementado")
            print("✅ Regularización avanzada implementada")
            print("✅ Aplicaciones especializadas implementadas")
            print("✅ Optimización de hiperparámetros implementada")
            print("✅ Evaluación avanzada implementada")
            print("✅ Aplicación del mundo real implementada")
            
        except Exception as e:
            print(f"❌ Error en ejercicio: {e}")
            print("🔧 Revisa las implementaciones y dependencias")

if __name__ == "__main__":
    ejercicios = EjerciciosSVMAvanzadas()
    ejercicios.ejecutar_todos_ejercicios()

