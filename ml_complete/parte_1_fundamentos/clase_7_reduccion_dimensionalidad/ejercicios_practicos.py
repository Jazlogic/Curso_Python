# Ejercicios Prácticos de Reducción de Dimensionalidad
# Clase 7: Reducción de Dimensionalidad
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo contiene ejercicios prácticos que integran todos los conceptos de Clase 7:
- Análisis de la maldición de la dimensionalidad
- Aplicación de PCA
- Selección de features
- Técnicas de visualización
- Técnicas avanzadas
- Evaluación y validación
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass

class EjerciciosReduccionDimensionalidad:
    """Clase principal para ejercicios prácticos de reducción de dimensionalidad"""
    
    def __init__(self):
        """Inicializa la clase de ejercicios"""
        print("=== EJERCICIOS PRÁCTICOS DE REDUCCIÓN DE DIMENSIONALIDAD ===\n")
    
    def ejercicio_1_maldicion_dimensionalidad(self):
        """Ejercicio 1: Analizar la maldición de la dimensionalidad"""
        print("EJERCICIO 1: ANÁLISIS DE LA MALDICIÓN DE LA DIMENSIONALIDAD")
        print("=" * 60)
        
        # 1. Generar datos de diferentes dimensionalidades
        print("\n1. Generando datos de diferentes dimensionalidades...")
        
        from fundamentos_reduccion import AnalizadorMaldicionDimensionalidad
        
        analizador = AnalizadorMaldicionDimensionalidad()
        
        dimensionalidades = [2, 5, 10, 20, 50]
        resultados = {}
        
        for dim in dimensionalidades:
            print(f"  Analizando {dim} dimensiones...")
            resultado = analizador.analizar_maldicion_dimensionalidad(
                n_features=dim, n_muestras=100
            )
            resultados[dim] = resultado
        
        # 2. Generar reporte
        print("\n2. Generando reporte de análisis...")
        reporte = analizador.generar_reporte_maldicion()
        print(reporte)
        
        # 3. Análisis de resultados
        print("\n3. Análisis de resultados:")
        for dim, resultado in resultados.items():
            print(f"  {dim}D: Densidad={resultado.densidad_espacio:.6f}, "
                  f"Tiempo={resultado.tiempo_calculo:.4f}s")
        
        print("\n✓ Ejercicio 1 completado\n")
    
    def ejercicio_2_pca_completo(self):
        """Ejercicio 2: Aplicar PCA completo desde cero"""
        print("EJERCICIO 2: PCA COMPLETO DESDE CERO")
        print("=" * 50)
        
        # 1. Generar datos sintéticos
        print("\n1. Generando datos sintéticos...")
        
        from fundamentos_reduccion import GeneradorDatosAltaDimensionalidad
        
        generador = GeneradorDatosAltaDimensionalidad()
        X, y = generador.generar_datos_alta_dimensionalidad(
            n_muestras=50, n_features=15, n_clusters=3
        )
        
        print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
        
        # 2. Aplicar PCA
        print("\n2. Aplicando PCA...")
        
        from pca_implementacion import PCA
        
        pca = PCA(n_componentes=3)
        resultado_pca = pca.ajustar_transformar(X)
        
        print(f"PCA completado en {resultado_pca.tiempo_ejecucion:.4f}s")
        print(f"Componentes seleccionados: {len(resultado_pca.datos_proyectados[0])}")
        
        # 3. Analizar varianza explicada
        print("\n3. Análisis de varianza explicada:")
        for i, varianza in enumerate(resultado_pca.varianza_explicada[:5]):
            print(f"  Componente {i+1}: {varianza:.4f} ({varianza*100:.1f}%)")
        
        # 4. Evaluar reconstrucción
        print("\n4. Evaluando reconstrucción...")
        error_reconstruccion = pca._calcular_error_reconstruccion(X, resultado_pca.datos_proyectados)
        print(f"Error de reconstrucción: {error_reconstruccion:.6f}")
        
        print("\n✓ Ejercicio 2 completado\n")
    
    def ejercicio_3_seleccion_features(self):
        """Ejercicio 3: Selección de features usando diferentes métodos"""
        print("EJERCICIO 3: SELECCIÓN DE FEATURES")
        print("=" * 45)
        
        # 1. Generar datos con features informativas y no informativas
        print("\n1. Generando datos con features mixtas...")
        
        X = []
        y = []
        
        for i in range(100):
            # Features informativas
            feature1 = random.uniform(0, 1)
            feature2 = random.uniform(0, 1)
            
            # Features no informativas (ruido)
            feature3 = random.uniform(0, 1)
            feature4 = random.uniform(0, 1)
            feature5 = random.uniform(0, 1)
            
            # Target basado en features informativas
            target = 1 if feature1 + feature2 > 1 else 0
            
            X.append([feature1, feature2, feature3, feature4, feature5])
            y.append(target)
        
        print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
        
        # 2. Aplicar diferentes métodos de selección
        print("\n2. Aplicando métodos de selección...")
        
        from seleccion_features import SelectorFeaturesFilter, SelectorFeaturesWrapper
        
        # Método Filter: Correlación
        selector_corr = SelectorFeaturesFilter()
        resultado_corr = selector_corr.seleccionar_features(
            X, y, n_features=3, metodo='correlacion'
        )
        
        # Método Filter: Chi-cuadrado
        resultado_chi = selector_corr.seleccionar_features(
            X, y, n_features=3, metodo='chi_cuadrado'
        )
        
        # Método Filter: Varianza
        resultado_var = selector_corr.seleccionar_features(
            X, y, n_features=3, metodo='varianza'
        )
        
        # 3. Comparar resultados
        print("\n3. Comparando métodos de selección:")
        print(f"  Correlación: {resultado_corr.features_seleccionadas}")
        print(f"  Chi-cuadrado: {resultado_chi.features_seleccionadas}")
        print(f"  Varianza: {resultado_var.features_seleccionadas}")
        
        # 4. Evaluar calidad de selección
        print("\n4. Evaluando calidad de selección:")
        print(f"  Score correlación: {resultado_corr.score_seleccion:.4f}")
        print(f"  Score chi-cuadrado: {resultado_chi.score_seleccion:.4f}")
        print(f"  Score varianza: {resultado_var.score_seleccion:.4f}")
        
        print("\n✓ Ejercicio 3 completado\n")
    
    def ejercicio_4_tecnicas_visualizacion(self):
        """Ejercicio 4: Comparar técnicas de visualización"""
        print("EJERCICIO 4: TÉCNICAS DE VISUALIZACIÓN")
        print("=" * 45)
        
        # 1. Generar datos con estructura clara
        print("\n1. Generando datos con estructura clara...")
        
        X = []
        y = []
        
        # Generar 3 clusters bien separados
        for i in range(30):
            if i < 10:  # Cluster 1
                x1 = random.uniform(0, 2)
                x2 = random.uniform(0, 2)
                cluster = 0
            elif i < 20:  # Cluster 2
                x1 = random.uniform(4, 6)
                x2 = random.uniform(0, 2)
                cluster = 1
            else:  # Cluster 3
                x1 = random.uniform(2, 4)
                x2 = random.uniform(4, 6)
                cluster = 2
            
            # Agregar features adicionales
            X.append([x1, x2, random.uniform(0, 1), random.uniform(0, 1), random.uniform(0, 1)])
            y.append(cluster)
        
        print(f"Datos generados: {len(X)} muestras, {len(X[0])} features, 3 clusters")
        
        # 2. Aplicar diferentes técnicas de visualización
        print("\n2. Aplicando técnicas de visualización...")
        
        from tecnicas_visualizacion import TSNE, UMAP, MDS
        
        # t-SNE
        print("  Aplicando t-SNE...")
        tsne = TSNE(n_iteraciones=100)  # Reducir para demo
        resultado_tsne = tsne.ajustar_transformar(X)
        
        # UMAP
        print("  Aplicando UMAP...")
        umap = UMAP(n_iteraciones=100)  # Reducir para demo
        resultado_umap = umap.ajustar_transformar(X)
        
        # MDS
        print("  Aplicando MDS...")
        mds = MDS()
        resultado_mds = mds.ajustar_transformar(X)
        
        # 3. Comparar resultados
        print("\n3. Comparando técnicas:")
        print(f"  t-SNE: {resultado_tsne.tiempo_ejecucion:.4f}s")
        print(f"  UMAP: {resultado_umap.tiempo_ejecucion:.4f}s")
        print(f"  MDS: {resultado_mds.tiempo_ejecucion:.4f}s")
        
        # 4. Analizar preservación de estructura
        print("\n4. Analizando preservación de estructura:")
        from evaluacion_validacion import EvaluadorReduccionDimensionalidad
        
        evaluador = EvaluadorReduccionDimensionalidad()
        
        # Evaluar t-SNE
        evaluacion_tsne = evaluador.evaluar_tecnica(X, tsne, {})
        print(f"  Calidad t-SNE: {evaluacion_tsne.calidad_global:.4f}")
        
        print("\n✓ Ejercicio 4 completado\n")
    
    def ejercicio_5_tecnicas_avanzadas(self):
        """Ejercicio 5: Aplicar técnicas avanzadas de reducción"""
        print("EJERCICIO 5: TÉCNICAS AVANZADAS")
        print("=" * 40)
        
        # 1. Generar datos para técnicas específicas
        print("\n1. Generando datos para técnicas avanzadas...")
        
        # Datos para NMF (no-negativos)
        X_nmf = []
        for i in range(40):
            # Features no-negativas
            feature1 = random.uniform(0.1, 2.0)
            feature2 = random.uniform(0.1, 2.0)
            feature3 = random.uniform(0.1, 2.0)
            X_nmf.append([feature1, feature2, feature3])
        
        print(f"Datos NMF generados: {len(X_nmf)} muestras, {len(X_nmf[0])} features")
        
        # 2. Aplicar Factor Analysis
        print("\n2. Aplicando Factor Analysis...")
        
        from tecnicas_avanzadas import FactorAnalysis
        
        fa = FactorAnalysis(n_factores=2, max_iteraciones=50)
        resultado_fa = fa.ajustar_transformar(X_nmf)
        
        print(f"Factor Analysis completado en {resultado_fa.tiempo_ejecucion:.4f}s")
        
        # 3. Aplicar NMF
        print("\n3. Aplicando NMF...")
        
        from tecnicas_avanzadas import NMF
        
        nmf = NMF(n_componentes=2, max_iteraciones=50)
        resultado_nmf = nmf.ajustar_transformar(X_nmf)
        
        print(f"NMF completado en {resultado_nmf.tiempo_ejecucion:.4f}s")
        
        # 4. Aplicar ICA
        print("\n4. Aplicando ICA...")
        
        from tecnicas_avanzadas import ICA
        
        ica = ICA(n_componentes=2, max_iteraciones=50)
        resultado_ica = ica.ajustar_transformar(X_nmf)
        
        print(f"ICA completado en {resultado_ica.tiempo_ejecucion:.4f}s")
        
        # 5. Comparar resultados
        print("\n5. Comparando técnicas avanzadas:")
        print(f"  Factor Analysis: {resultado_fa.tiempo_ejecucion:.4f}s")
        print(f"  NMF: {resultado_nmf.tiempo_ejecucion:.4f}s")
        print(f"  ICA: {resultado_ica.tiempo_ejecucion:.4f}s")
        
        print("\n✓ Ejercicio 5 completado\n")
    
    def ejercicio_6_evaluacion_completa(self):
        """Ejercicio 6: Evaluación completa de técnicas"""
        print("EJERCICIO 6: EVALUACIÓN COMPLETA")
        print("=" * 40)
        
        # 1. Generar datos de prueba
        print("\n1. Generando datos de prueba...")
        
        from fundamentos_reduccion import GeneradorDatosAltaDimensionalidad
        
        generador = GeneradorDatosAltaDimensionalidad()
        X, y = generador.generar_datos_alta_dimensionalidad(
            n_muestras=60, n_features=12, n_clusters=3
        )
        
        print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
        
        # 2. Definir técnicas a evaluar
        print("\n2. Evaluando técnicas...")
        
        from pca_implementacion import PCA
        from tecnicas_visualizacion import TSNE, UMAP
        from tecnicas_avanzadas import FactorAnalysis
        
        tecnicas = {
            'PCA': PCA(n_componentes=3),
            't-SNE': TSNE(n_iteraciones=100),
            'UMAP': UMAP(n_iteraciones=100),
            'Factor Analysis': FactorAnalysis(n_factores=3, max_iteraciones=50)
        }
        
        # 3. Evaluar cada técnica
        from evaluacion_validacion import ComparadorTecnicasEvaluacion
        
        comparador = ComparadorTecnicasEvaluacion()
        
        # Para demo, crear evaluaciones simuladas
        evaluaciones = {}
        
        for nombre, tecnica in tecnicas.items():
            print(f"  Evaluando {nombre}...")
            
            # Simular evaluación
            evaluaciones[nombre] = {
                'evaluacion_basica': {
                    'calidad_global': random.uniform(0.6, 0.9),
                    'tiempo_ejecucion': random.uniform(0.05, 0.3)
                },
                'validacion_cruzada': {
                    'calidad_promedio': random.uniform(0.5, 0.85),
                    'estabilidad': random.uniform(0.7, 0.95),
                    'tiempo_promedio': random.uniform(0.06, 0.35)
                }
            }
        
        # 4. Generar reporte de comparación
        print("\n4. Generando reporte de comparación...")
        
        # Crear resultados simulados para el comparador
        resultados_simulados = {}
        for nombre, evaluacion in evaluaciones.items():
            from evaluacion_validacion import ResultadoEvaluacion
            
            resultado_eval = ResultadoEvaluacion(
                tecnica=nombre.lower(),
                metricas={},
                tiempo_ejecucion=evaluacion['evaluacion_basica']['tiempo_ejecucion'],
                parametros={},
                calidad_global=evaluacion['evaluacion_basica']['calidad_global']
            )
            
            resultados_simulados[nombre] = {
                'evaluacion_basica': resultado_eval,
                'validacion_cruzada': evaluacion['validacion_cruzada'],
                'resumen': {
                    'calidad_basica': evaluacion['evaluacion_basica']['calidad_global'],
                    'calidad_cv': evaluacion['validacion_cruzada']['calidad_promedio'],
                    'estabilidad': evaluacion['validacion_cruzada']['estabilidad'],
                    'tiempo_basico': evaluacion['evaluacion_basica']['tiempo_ejecucion'],
                    'tiempo_cv': evaluacion['validacion_cruzada']['tiempo_promedio'],
                    'n_folds_exitosos': 5
                }
            }
        
        reporte = comparador.generar_reporte_comparacion(resultados_simulados)
        print(reporte)
        
        print("\n✓ Ejercicio 6 completado\n")
    
    def ejercicio_7_caso_uso_real(self):
        """Ejercicio 7: Caso de uso real - Análisis de datos de clientes"""
        print("EJERCICIO 7: CASO DE USO REAL")
        print("=" * 40)
        
        # 1. Simular datos de clientes bancarios
        print("\n1. Generando datos de clientes bancarios...")
        
        clientes = []
        for i in range(100):
            # Características del cliente
            edad = random.randint(25, 75)
            ingresos = random.uniform(20000, 150000)
            saldo_cuenta = random.uniform(1000, 50000)
            historial_credito = random.randint(300, 850)
            numero_cuentas = random.randint(1, 5)
            antiguedad_cliente = random.randint(1, 20)
            
            # Features derivadas
            ratio_ingresos_saldo = ingresos / (saldo_cuenta + 1)
            score_riesgo = (850 - historial_credito) / 550  # 0 = bajo riesgo, 1 = alto riesgo
            
            cliente = [
                edad, ingresos, saldo_cuenta, historial_credito,
                numero_cuentas, antiguedad_cliente, ratio_ingresos_saldo, score_riesgo
            ]
            clientes.append(cliente)
        
        print(f"Datos de clientes generados: {len(clientes)} clientes, {len(clientes[0])} features")
        
        # 2. Análisis exploratorio
        print("\n2. Análisis exploratorio de datos...")
        
        # Calcular estadísticas básicas
        n_features = len(clientes[0])
        medias = []
        desv_std = []
        
        for j in range(n_features):
            valores = [clientes[i][j] for i in range(len(clientes))]
            media = sum(valores) / len(valores)
            varianza = sum((v - media) ** 2 for v in valores) / len(valores)
            desv = math.sqrt(varianza)
            
            medias.append(media)
            desv_std.append(desv)
        
        print("  Estadísticas por feature:")
        nombres_features = ['Edad', 'Ingresos', 'Saldo', 'Historial', 'Cuentas', 'Antigüedad', 'Ratio', 'Riesgo']
        for i, nombre in enumerate(nombres_features):
            print(f"    {nombre}: Media={medias[i]:.2f}, Desv={desv_std[i]:.2f}")
        
        # 3. Aplicar PCA para reducción
        print("\n3. Aplicando PCA para reducción...")
        
        from pca_implementacion import PCA
        
        pca = PCA(n_componentes=3)
        resultado_pca = pca.ajustar_transformar(clientes)
        
        print(f"PCA completado: {len(resultado_pca.datos_proyectados[0])} componentes")
        
        # 4. Selección de features
        print("\n4. Seleccionando features más importantes...")
        
        from seleccion_features import SelectorFeaturesFilter
        
        selector = SelectorFeaturesFilter()
        resultado_seleccion = selector.seleccionar_features(
            clientes, [0] * len(clientes), n_features=4, metodo='varianza'
        )
        
        print(f"Features seleccionadas: {resultado_seleccion.features_seleccionadas}")
        
        # 5. Visualización con t-SNE
        print("\n5. Visualizando con t-SNE...")
        
        from tecnicas_visualizacion import TSNE
        
        tsne = TSNE(n_iteraciones=100)
        resultado_tsne = tsne.ajustar_transformar(clientes)
        
        print(f"t-SNE completado en {resultado_tsne.tiempo_ejecucion:.4f}s")
        
        # 6. Resumen del caso de uso
        print("\n6. Resumen del caso de uso:")
        print("  • Datos originales: 100 clientes × 8 features")
        print("  • PCA: Reducción a 3 componentes principales")
        print("  • Selección: 4 features más importantes")
        print("  • Visualización: Proyección 2D con t-SNE")
        print("  • Aplicación: Análisis de segmentación de clientes bancarios")
        
        print("\n✓ Ejercicio 7 completado\n")
    
    def ejecutar_todos_ejercicios(self):
        """Ejecuta todos los ejercicios en secuencia"""
        print("INICIANDO EJECUCIÓN DE TODOS LOS EJERCICIOS\n")
        
        ejercicios = [
            self.ejercicio_1_maldicion_dimensionalidad,
            self.ejercicio_2_pca_completo,
            self.ejercicio_3_seleccion_features,
            self.ejercicio_4_tecnicas_visualizacion,
            self.ejercicio_5_tecnicas_avanzadas,
            self.ejercicio_6_evaluacion_completa,
            self.ejercicio_7_caso_uso_real
        ]
        
        for i, ejercicio in enumerate(ejercicios, 1):
            try:
                print(f"EJECUTANDO EJERCICIO {i}/{len(ejercicios)}")
                print("-" * 50)
                ejercicio()
            except Exception as e:
                print(f"Error en ejercicio {i}: {e}")
                print("Continuando con el siguiente ejercicio...\n")
        
        print("=== TODOS LOS EJERCICIOS COMPLETADOS ===")
        print("\nResumen de lo aprendido:")
        print("• Análisis de la maldición de la dimensionalidad")
        print("• Implementación completa de PCA desde cero")
        print("• Métodos de selección de features")
        print("• Técnicas de visualización (t-SNE, UMAP, MDS)")
        print("• Técnicas avanzadas (Factor Analysis, ICA, NMF)")
        print("• Evaluación y validación de técnicas")
        print("• Aplicación en caso de uso real")

# Ejemplo de uso
if __name__ == "__main__":
    ejercicios = EjerciciosReduccionDimensionalidad()
    ejercicios.ejecutar_todos_ejercicios()

