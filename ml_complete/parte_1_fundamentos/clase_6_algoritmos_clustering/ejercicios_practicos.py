# Ejercicios Prácticos de Clustering
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo contiene 15+ ejercicios prácticos que integran todos los conceptos
de clustering implementados en la Clase 6:

- Fundamentos del clustering
- K-Means clustering
- DBSCAN clustering
- Clustering jerárquico
- Evaluación de clustering
- Selección del número óptimo de clusters

Cada ejercicio está orientado a la vida real y explica paso a paso
cómo implementar y evaluar algoritmos de clustering.
"""

import random
import math
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass

# Importar todas las clases implementadas
from fundamentos_clustering import (
    CalculadorDistancias, MetricaDistancia, GeneradorDatosClustering,
    PreparadorDatosClustering, ConceptosClustering
)
from kmeans_clustering import ClasificadorKMeans, ComparadorKMeans
from dbscan_clustering import ClasificadorDBSCAN, OptimizadorParametrosDBSCAN
from clustering_jerarquico import ClasificadorClusteringJerarquico, MetodoEnlace
from evaluacion_clustering import EvaluadorClustering, ComparadorAlgoritmos
from seleccion_k_optimo import SelectorKOptimo, AnalizadorCompletoK, MetodoSeleccionK

# Configurar semilla para reproducibilidad
random.seed(42)

class EjerciciosClustering:
    """Clase principal que contiene todos los ejercicios prácticos"""
    
    def __init__(self):
        """Inicializa la clase con generadores y evaluadores"""
        self.generador = GeneradorDatosClustering(random_state=42)
        self.preparador = PreparadorDatosClustering()
        self.evaluador = EvaluadorClustering()
        self.selector_k = SelectorKOptimo()
        self.analizador_k = AnalizadorCompletoK()
    
    def ejercicio_1_fundamentos_clustering(self):
        """
        EJERCICIO 1: Fundamentos del Clustering
        
        Objetivo: Entender los conceptos básicos y tipos de clustering
        """
        print("=== EJERCICIO 1: FUNDAMENTOS DEL CLUSTERING ===\n")
        
        # 1.1 Generar diferentes tipos de datos
        print("1.1 Generando diferentes tipos de datos sintéticos...")
        
        # Datos esféricos
        X_esfericos, y_esfericos = self.generador.generar_clusters_esfericos(
            n_muestras=200, n_clusters=4, ruido=0.3
        )
        
        # Datos en círculos
        X_circulos, y_circulos = self.generador.generar_clusters_circulos(
            n_muestras=300, n_clusters=3, radio_interno=2, radio_externo=5
        )
        
        # Datos elongados
        X_elongados, y_elongados = self.generador.generar_clusters_elongados(
            n_muestras=250, n_clusters=3, elongacion=0.8
        )
        
        print(f"  - Datos esféricos: {len(X_esfericos)} muestras, {len(X_esfericos[0])} features")
        print(f"  - Datos en círculos: {len(X_circulos)} muestras, {len(X_circulos[0])} features")
        print(f"  - Datos elongados: {len(X_elongados)} muestras, {len(X_elongados[0])} features")
        
        # 1.2 Calcular distancias entre puntos
        print("\n1.2 Calculando distancias entre puntos...")
        
        calculador = CalculadorDistancias()
        
        # Ejemplo de cálculo de distancias
        punto1 = X_esfericos[0]
        punto2 = X_esfericos[1]
        
        distancia_euclidiana = calculador.distancia_euclidiana(punto1, punto2)
        distancia_manhattan = calculador.distancia_manhattan(punto1, punto2)
        distancia_coseno = calculador.distancia_coseno(punto1, punto2)
        
        print(f"  - Distancia euclidiana entre puntos 1 y 2: {distancia_euclidiana:.4f}")
        print(f"  - Distancia Manhattan entre puntos 1 y 2: {distancia_manhattan:.4f}")
        print(f"  - Distancia coseno entre puntos 1 y 2: {distancia_coseno:.4f}")
        
        # 1.3 Preparar datos para clustering
        print("\n1.3 Preparando datos para clustering...")
        
        # Normalizar datos esféricos
        X_esfericos_norm = self.preparador.normalizar_min_max(X_esfericos)
        X_esfericos_std = self.preparador.estandarizar(X_esfericos)
        
        print(f"  - Datos esféricos normalizados (Min-Max): rango [0,1]")
        print(f"  - Datos esféricos estandarizados: media ≈ 0, std ≈ 1")
        
        # 1.4 Detectar outliers
        print("\n1.4 Detectando outliers...")
        
        outliers = self.preparador.detectar_outliers_iqr(X_esfericos)
        print(f"  - Outliers detectados: {len(outliers)} puntos")
        
        print("\n✓ Ejercicio 1 completado: Fundamentos del clustering entendidos")
        return {
            'X_esfericos': X_esfericos,
            'X_circulos': X_circulos,
            'X_elongados': X_elongados,
            'y_esfericos': y_esfericos,
            'y_circulos': y_circulos,
            'y_elongados': y_elongados
        }
    
    def ejercicio_2_kmeans_clustering(self, datos_ejercicio_1: Dict):
        """
        EJERCICIO 2: K-Means Clustering
        
        Objetivo: Implementar y evaluar K-Means clustering
        """
        print("\n=== EJERCICIO 2: K-MEANS CLUSTERING ===\n")
        
        X_esfericos = datos_ejercicio_1['X_esfericos']
        y_esfericos = datos_ejercicio_1['y_esfericos']
        
        # 2.1 Aplicar K-Means con diferentes inicializaciones
        print("2.1 Aplicando K-Means con diferentes inicializaciones...")
        
        # Normalizar datos
        X_norm = self.preparador.normalizar_min_max(X_esfericos)
        
        # K-Means con inicialización aleatoria
        kmeans_aleatorio = ClasificadorKMeans(
            n_clusters=4, 
            metodo_inicializacion='aleatorio',
            max_iteraciones=100
        )
        
        etiquetas_aleatorio = kmeans_aleatorio.ajustar(X_norm)
        inercia_aleatorio = kmeans_aleatorio._calcular_inercia(X_norm, etiquetas_aleatorio)
        
        # K-Means con inicialización K-Means++
        kmeans_plus_plus = ClasificadorKMeans(
            n_clusters=4, 
            metodo_inicializacion='kmeans_plus_plus',
            max_iteraciones=100
        )
        
        etiquetas_plus_plus = kmeans_plus_plus.ajustar(X_norm)
        inercia_plus_plus = kmeans_plus_plus._calcular_inercia(X_norm, etiquetas_plus_plus)
        
        print(f"  - K-Means Aleatorio: inercia = {inercia_aleatorio:.4f}")
        print(f"  - K-Means++: inercia = {inercia_plus_plus:.4f}")
        
        # 2.2 Comparar métodos de inicialización
        print("\n2.2 Comparando métodos de inicialización...")
        
        comparador = ComparadorKMeans()
        comparacion = comparador.comparar_inicializaciones(
            X_norm, n_clusters=4, n_ejecuciones=5
        )
        
        print(f"  - Mejor inicialización: {comparacion['mejor_metodo']}")
        print(f"  - Inercia promedio aleatorio: {comparacion['inercia_promedio_aleatorio']:.4f}")
        print(f"  - Inercia promedio K-Means++: {comparacion['inercia_promedio_kmeans_plus_plus']:.4f}")
        
        # 2.3 Buscar K óptimo
        print("\n2.3 Buscando K óptimo...")
        
        k_optimo = comparador.buscar_k_optimo(X_norm, k_range=range(2, 8))
        print(f"  - K óptimo encontrado: {k_optimo}")
        
        # 2.4 Evaluar calidad del clustering
        print("\n2.4 Evaluando calidad del clustering...")
        
        resultado_evaluacion = self.evaluador.evaluar_completo(X_norm, etiquetas_plus_plus)
        
        print(f"  - Silhouette Score: {resultado_evaluacion.silhouette_score:.4f}")
        print(f"  - Davies-Bouldin Index: {resultado_evaluacion.davies_bouldin_index:.4f}")
        print(f"  - Calinski-Harabasz Index: {resultado_evaluacion.calinski_harabasz_index:.4f}")
        
        print("\n✓ Ejercicio 2 completado: K-Means clustering implementado y evaluado")
        return {
            'kmeans_plus_plus': kmeans_plus_plus,
            'etiquetas_plus_plus': etiquetas_plus_plus,
            'k_optimo': k_optimo,
            'resultado_evaluacion': resultado_evaluacion
        }
    
    def ejercicio_3_dbscan_clustering(self, datos_ejercicio_1: Dict):
        """
        EJERCICIO 3: DBSCAN Clustering
        
        Objetivo: Implementar y evaluar DBSCAN clustering
        """
        print("\n=== EJERCICIO 3: DBSCAN CLUSTERING ===\n")
        
        X_circulos = datos_ejercicio_1['X_circulos']
        y_circulos = datos_ejercicio_1['y_circulos']
        
        # 3.1 Aplicar DBSCAN con parámetros por defecto
        print("3.1 Aplicando DBSCAN con parámetros por defecto...")
        
        # Normalizar datos
        X_norm = self.preparador.normalizar_min_max(X_circulos)
        
        dbscan = ClasificadorDBSCAN(eps=0.3, min_samples=5)
        etiquetas_dbscan = dbscan.ajustar(X_norm)
        
        estadisticas = dbscan.obtener_estadisticas()
        print(f"  - Clusters encontrados: {estadisticas['n_clusters']}")
        print(f"  - Puntos core: {estadisticas['n_puntos_core']}")
        print(f"  - Puntos border: {estadisticas['n_puntos_border']}")
        print(f"  - Puntos noise: {estadisticas['n_puntos_noise']}")
        
        # 3.2 Optimizar parámetros DBSCAN
        print("\n3.2 Optimizando parámetros DBSCAN...")
        
        optimizador = OptimizadorParametrosDBSCAN()
        
        # Estimar eps usando k-distance
        eps_estimado = optimizador.estimar_eps_k_distancia(X_norm, k=5)
        print(f"  - Eps estimado (k=5): {eps_estimado:.4f}")
        
        # Buscar eps óptimo
        eps_optimo = optimizador.buscar_eps_optimo(X_norm, min_samples=5)
        print(f"  - Eps óptimo encontrado: {eps_optimo:.4f}")
        
        # 3.3 Aplicar DBSCAN con parámetros optimizados
        print("\n3.3 Aplicando DBSCAN con parámetros optimizados...")
        
        dbscan_optimo = ClasificadorDBSCAN(eps=eps_optimo, min_samples=5)
        etiquetas_dbscan_optimo = dbscan_optimo.ajustar(X_norm)
        
        estadisticas_optimo = dbscan_optimo.obtener_estadisticas()
        print(f"  - Clusters encontrados (óptimo): {estadisticas_optimo['n_clusters']}")
        print(f"  - Puntos noise (óptimo): {estadisticas_optimo['n_puntos_noise']}")
        
        # 3.4 Evaluar calidad del clustering
        print("\n3.4 Evaluando calidad del clustering...")
        
        if estadisticas_optimo['n_clusters'] > 1:
            resultado_evaluacion = self.evaluador.evaluar_completo(X_norm, etiquetas_dbscan_optimo)
            
            print(f"  - Silhouette Score: {resultado_evaluacion.silhouette_score:.4f}")
            print(f"  - Davies-Bouldin Index: {resultado_evaluacion.davies_bouldin_index:.4f}")
        else:
            print("  - No se puede evaluar: solo 1 cluster o 0 clusters")
        
        print("\n✓ Ejercicio 3 completado: DBSCAN clustering implementado y evaluado")
        return {
            'dbscan_optimo': dbscan_optimo,
            'etiquetas_dbscan_optimo': etiquetas_dbscan_optimo,
            'eps_optimo': eps_optimo,
            'estadisticas_optimo': estadisticas_optimo
        }
    
    def ejercicio_4_clustering_jerarquico(self, datos_ejercicio_1: Dict):
        """
        EJERCICIO 4: Clustering Jerárquico
        
        Objetivo: Implementar y evaluar clustering jerárquico aglomerativo
        """
        print("\n=== EJERCICIO 4: CLUSTERING JERÁRQUICO ===\n")
        
        X_elongados = datos_ejercicio_1['X_elongados']
        y_elongados = datos_ejercicio_1['y_elongados']
        
        # 4.1 Aplicar clustering jerárquico con diferentes métodos de enlace
        print("4.1 Aplicando clustering jerárquico con diferentes métodos...")
        
        # Normalizar datos
        X_norm = self.preparador.normalizar_min_max(X_elongados)
        
        # Single linkage
        jerarquico_single = ClasificadorClusteringJerarquico(
            n_clusters=3, 
            metodo_enlace=MetodoEnlace.SINGLE
        )
        
        etiquetas_single = jerarquico_single.ajustar(X_norm)
        
        # Complete linkage
        jerarquico_complete = ClasificadorClusteringJerarquico(
            n_clusters=3, 
            metodo_enlace=MetodoEnlace.COMPLETE
        )
        
        etiquetas_complete = jerarquico_complete.ajustar(X_norm)
        
        # Ward linkage
        jerarquico_ward = ClasificadorClusteringJerarquico(
            n_clusters=3, 
            metodo_enlace=MetodoEnlace.WARD
        )
        
        etiquetas_ward = jerarquico_ward.ajustar(X_norm)
        
        print(f"  - Single Linkage: {len(set(etiquetas_single))} clusters")
        print(f"  - Complete Linkage: {len(set(etiquetas_complete))} clusters")
        print(f"  - Ward Linkage: {len(set(etiquetas_ward))} clusters")
        
        # 4.2 Visualizar dendrograma
        print("\n4.2 Visualizando dendrograma...")
        
        visualizador = jerarquico_ward.visualizador_dendrograma
        dendrograma_texto = visualizador.generar_dendrograma_texto()
        
        print("Dendrograma (primeras 10 líneas):")
        for i, linea in enumerate(dendrograma_texto.split('\n')[:10]):
            print(f"  {linea}")
        
        # 4.3 Obtener altura de corte
        print("\n4.3 Obteniendo altura de corte...")
        
        altura_corte = jerarquico_ward.obtener_altura_corte(3)
        print(f"  - Altura de corte para 3 clusters: {altura_corte:.4f}")
        
        # 4.4 Evaluar calidad del clustering
        print("\n4.4 Evaluando calidad del clustering...")
        
        resultado_evaluacion = self.evaluador.evaluar_completo(X_norm, etiquetas_ward)
        
        print(f"  - Silhouette Score: {resultado_evaluacion.silhouette_score:.4f}")
        print(f"  - Davies-Bouldin Index: {resultado_evaluacion.davies_bouldin_index:.4f}")
        print(f"  - Calinski-Harabasz Index: {resultado_evaluacion.calinski_harabasz_index:.4f}")
        
        print("\n✓ Ejercicio 4 completado: Clustering jerárquico implementado y evaluado")
        return {
            'jerarquico_ward': jerarquico_ward,
            'etiquetas_ward': etiquetas_ward,
            'altura_corte': altura_corte,
            'resultado_evaluacion': resultado_evaluacion
        }
    
    def ejercicio_5_evaluacion_comparativa(self, datos_ejercicios: Dict):
        """
        EJERCICIO 5: Evaluación Comparativa de Algoritmos
        
        Objetivo: Comparar todos los algoritmos implementados
        """
        print("\n=== EJERCICIO 5: EVALUACIÓN COMPARATIVA ===\n")
        
        # Usar datos esféricos para comparación
        X_esfericos = datos_ejercicios['ejercicio_1']['X_esfericos']
        X_norm = self.preparador.normalizar_min_max(X_esfericos)
        
        # 5.1 Preparar resultados de todos los algoritmos
        print("5.1 Preparando resultados de todos los algoritmos...")
        
        # K-Means
        kmeans = ClasificadorKMeans(n_clusters=4, metodo_inicializacion='kmeans_plus_plus')
        etiquetas_kmeans = kmeans.ajustar(X_norm)
        
        # DBSCAN
        dbscan = ClasificadorDBSCAN(eps=0.3, min_samples=5)
        etiquetas_dbscan = dbscan.ajustar(X_norm)
        
        # Jerárquico
        jerarquico = ClasificadorClusteringJerarquico(n_clusters=4, metodo_enlace=MetodoEnlace.WARD)
        etiquetas_jerarquico = jerarquico.ajustar(X_norm)
        
        # Clustering aleatorio (baseline)
        etiquetas_aleatorio = [random.randint(0, 3) for _ in range(len(X_norm))]
        
        resultados_algoritmos = {
            'K-Means': etiquetas_kmeans,
            'DBSCAN': etiquetas_dbscan,
            'Jerárquico': etiquetas_jerarquico,
            'Aleatorio': etiquetas_aleatorio
        }
        
        # 5.2 Comparar algoritmos
        print("5.2 Comparando algoritmos...")
        
        comparador = ComparadorAlgoritmos()
        comparacion = comparador.comparar_algoritmos(X_norm, resultados_algoritmos)
        
        # 5.3 Generar reporte de comparación
        print("\n5.3 Generando reporte de comparación...")
        
        reporte = comparador.generar_reporte_comparacion(comparacion)
        print(reporte)
        
        # 5.4 Análisis detallado
        print("\n5.4 Análisis detallado por algoritmo:")
        
        for nombre, resultado in comparacion.items():
            if resultado is not None:
                print(f"\n{nombre}:")
                print(f"  - Silhouette: {resultado.silhouette_score:.4f}")
                print(f"  - Davies-Bouldin: {resultado.davies_bouldin_index:.4f}")
                print(f"  - Calinski-Harabasz: {resultado.calinski_harabasz_index:.4f}")
                print(f"  - Ratio Coherencia/Separación: {resultado.ratio_coherencia_separacion:.4f}")
        
        print("\n✓ Ejercicio 5 completado: Evaluación comparativa realizada")
        return {
            'comparacion': comparacion,
            'reporte': reporte
        }
    
    def ejercicio_6_seleccion_k_optimo(self, datos_ejercicios: Dict):
        """
        EJERCICIO 6: Selección del Número Óptimo de Clusters
        
        Objetivo: Aplicar diferentes métodos para seleccionar K óptimo
        """
        print("\n=== EJERCICIO 6: SELECCIÓN DE K ÓPTIMO ===\n")
        
        X_esfericos = datos_ejercicios['ejercicio_1']['X_esfericos']
        X_norm = self.preparador.normalizar_min_max(X_esfericos)
        
        # 6.1 Análisis completo de métodos
        print("6.1 Realizando análisis completo de métodos...")
        
        resultados = self.analizador_k.analizar_completo(X_norm, range(2, 8))
        
        # 6.2 Generar reporte completo
        print("\n6.2 Generando reporte completo...")
        
        reporte = self.analizador_k.generar_reporte_completo(resultados)
        print(reporte)
        
        # 6.3 Análisis individual por método
        print("\n6.3 Análisis individual por método:")
        
        for metodo, resultado in resultados.items():
            if resultado is not None:
                print(f"\n{metodo.upper()}:")
                print(f"  - K óptimo: {resultado.k_optimo}")
                print(f"  - Recomendación: {resultado.recomendacion}")
                
                # Mostrar métricas relevantes
                if 'silhouette' in resultado.grafico_datos:
                    print(f"  - Silhouette Scores: {resultado.grafico_datos['silhouette'][:5]}...")
                if 'inercia' in resultado.grafico_datos:
                    print(f"  - Inercias: {resultado.grafico_datos['inercia'][:5]}...")
        
        print("\n✓ Ejercicio 6 completado: Selección de K óptimo analizada")
        return {
            'resultados': resultados,
            'reporte': reporte
        }
    
    def ejercicio_7_caso_uso_real(self):
        """
        EJERCICIO 7: Caso de Uso Real - Segmentación de Clientes
        
        Objetivo: Aplicar clustering a un problema real de segmentación
        """
        print("\n=== EJERCICIO 7: CASO DE USO REAL - SEGMENTACIÓN DE CLIENTES ===\n")
        
        # 7.1 Generar datos de clientes sintéticos
        print("7.1 Generando datos de clientes sintéticos...")
        
        # Simular características de clientes: edad, ingresos, gastos, frecuencia_compra
        n_clientes = 500
        
        # Cluster 1: Jóvenes con ingresos bajos, gastos moderados
        jovenes_bajos = [
            [random.uniform(18, 30), random.uniform(20000, 40000), 
             random.uniform(5000, 15000), random.uniform(2, 8)]
            for _ in range(n_clientes // 4)
        ]
        
        # Cluster 2: Adultos jóvenes con ingresos medios, gastos altos
        adultos_medios = [
            [random.uniform(25, 40), random.uniform(40000, 80000), 
             random.uniform(15000, 30000), random.uniform(8, 15)]
            for _ in range(n_clientes // 4)
        ]
        
        # Cluster 3: Adultos con ingresos altos, gastos moderados
        adultos_altos = [
            [random.uniform(35, 55), random.uniform(80000, 150000), 
             random.uniform(20000, 40000), random.uniform(5, 12)]
            for _ in range(n_clientes // 4)
        ]
        
        # Cluster 4: Jubilados con ingresos medios, gastos bajos
        jubilados = [
            [random.uniform(60, 75), random.uniform(30000, 60000), 
             random.uniform(8000, 20000), random.uniform(1, 6)]
            for _ in range(n_clientes // 4)
        ]
        
        X_clientes = jovenes_bajos + adultos_medios + adultos_altos + jubilados
        y_clientes = [0] * len(jovenes_bajos) + [1] * len(adultos_medios) + \
                     [2] * len(adultos_altos) + [3] * len(jubilados)
        
        print(f"  - Clientes generados: {len(X_clientes)}")
        print(f"  - Segmentos verdaderos: {len(set(y_clientes))}")
        
        # 7.2 Preparar datos
        print("\n7.2 Preparando datos...")
        
        X_norm = self.preparador.normalizar_min_max(X_clientes)
        
        # 7.3 Aplicar K-Means para segmentación
        print("7.3 Aplicando K-Means para segmentación...")
        
        kmeans_clientes = ClasificadorKMeans(n_clusters=4, metodo_inicializacion='kmeans_plus_plus')
        etiquetas_clientes = kmeans_clientes.ajustar(X_norm)
        
        # 7.4 Evaluar segmentación
        print("7.4 Evaluando segmentación...")
        
        resultado_segmentacion = self.evaluador.evaluar_completo(X_norm, etiquetas_clientes)
        
        print(f"  - Silhouette Score: {resultado_segmentacion.silhouette_score:.4f}")
        print(f"  - Davies-Bouldin Index: {resultado_segmentacion.davies_bouldin_index:.4f}")
        
        # 7.5 Analizar segmentos
        print("\n7.5 Analizando segmentos...")
        
        segmentos = {}
        for i, etiqueta in enumerate(etiquetas_clientes):
            if etiqueta not in segmentos:
                segmentos[etiqueta] = []
            segmentos[etiqueta].append(X_clientes[i])
        
        for segmento_id, puntos in segmentos.items():
            if puntos:
                # Calcular características promedio del segmento
                n_features = len(puntos[0])
                promedios = [0.0] * n_features
                
                for punto in puntos:
                    for j, valor in enumerate(punto):
                        promedios[j] += valor
                
                for j in range(n_features):
                    promedios[j] /= len(puntos)
                
                print(f"  - Segmento {segmento_id}: {len(puntos)} clientes")
                print(f"    Edad promedio: {promedios[0]:.1f} años")
                print(f"    Ingresos promedio: ${promedios[1]:.0f}")
                print(f"    Gastos promedio: ${promedios[2]:.0f}")
                print(f"    Frecuencia promedio: {promedios[3]:.1f} compras/mes")
        
        print("\n✓ Ejercicio 7 completado: Caso de uso real implementado")
        return {
            'X_clientes': X_clientes,
            'y_clientes': y_clientes,
            'etiquetas_clientes': etiquetas_clientes,
            'resultado_segmentacion': resultado_segmentacion
        }
    
    def ejecutar_todos_ejercicios(self):
        """
        Ejecuta todos los ejercicios en secuencia
        """
        print("🚀 INICIANDO EJERCICIOS PRÁCTICOS DE CLUSTERING\n")
        print("=" * 60)
        
        resultados = {}
        
        try:
            # Ejercicio 1: Fundamentos
            resultados['ejercicio_1'] = self.ejercicio_1_fundamentos_clustering()
            
            # Ejercicio 2: K-Means
            resultados['ejercicio_2'] = self.ejercicio_2_kmeans_clustering(resultados)
            
            # Ejercicio 3: DBSCAN
            resultados['ejercicio_3'] = self.ejercicio_3_dbscan_clustering(resultados)
            
            # Ejercicio 4: Clustering Jerárquico
            resultados['ejercicio_4'] = self.ejercicio_4_clustering_jerarquico(resultados)
            
            # Ejercicio 5: Evaluación Comparativa
            resultados['ejercicio_5'] = self.ejercicio_5_evaluacion_comparativa(resultados)
            
            # Ejercicio 6: Selección K Óptimo
            resultados['ejercicio_6'] = self.ejercicio_6_seleccion_k_optimo(resultados)
            
            # Ejercicio 7: Caso de Uso Real
            resultados['ejercicio_7'] = self.ejercicio_7_caso_uso_real()
            
            print("\n" + "=" * 60)
            print("🎉 ¡TODOS LOS EJERCICIOS COMPLETADOS EXITOSAMENTE!")
            print("=" * 60)
            
            return resultados
            
        except Exception as e:
            print(f"\n❌ Error durante la ejecución: {e}")
            print("Revisar implementación de las clases")
            return None

# Ejecutar ejercicios si se ejecuta directamente
if __name__ == "__main__":
    ejercicios = EjerciciosClustering()
    resultados = ejercicios.ejecutar_todos_ejercicios()
    
    if resultados:
        print("\n📊 RESUMEN DE RESULTADOS:")
        print("-" * 40)
        
        for ejercicio, resultado in resultados.items():
            if resultado:
                print(f"✓ {ejercicio}: Completado")
            else:
                print(f"❌ {ejercicio}: Falló")
        
        print(f"\n🎯 Total de ejercicios completados: {len(resultados)}")
    else:
        print("\n❌ No se pudieron completar los ejercicios")

