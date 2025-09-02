# Evaluación de Clustering
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa métricas de evaluación para clustering desde cero, incluyendo:
- Silhouette Score (coeficiente de silueta)
- Davies-Bouldin Index
- Calinski-Harabasz Index
- Coeficiente de correlación cophenética
- Métricas de cohesión y separación
- Validación interna vs externa
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

# Importar utilidades de fundamentos
from fundamentos_clustering import CalculadorDistancias, MetricaDistancia

class TipoMetrica(Enum):
    """Tipos de métricas de evaluación"""
    SILHOUETTE = "silhouette"
    DAVIES_BOULDIN = "davies_bouldin"
    CALINSKI_HARABASZ = "calinski_harabasz"
    COPHENETIC = "cophenetic"
    INERTIA = "inercia"

@dataclass
class ResultadoEvaluacion:
    """Resultado de la evaluación de clustering"""
    silhouette_score: float
    davies_bouldin_index: float
    calinski_harabasz_index: float
    coherencia_intra_cluster: float
    separacion_inter_cluster: float
    ratio_coherencia_separacion: float

class EvaluadorClustering:
    """Evaluador de calidad de clustering usando métricas internas"""
    
    def __init__(self, metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el evaluador
        
        Args:
            metrica_distancia: Métrica de distancia a usar
        """
        self.metrica_distancia = metrica_distancia
        self.calculador_distancias = CalculadorDistancias()
    
    def evaluar_completo(self, X: List[List[float]], etiquetas: List[int]) -> ResultadoEvaluacion:
        """
        Evalúa el clustering usando todas las métricas disponibles
        
        Args:
            X: Datos de entrada
            etiquetas: Etiquetas de clusters asignadas
            
        Returns:
            ResultadoEvaluacion con todas las métricas
        """
        if len(X) != len(etiquetas):
            raise ValueError("X y etiquetas deben tener la misma longitud")
        
        print("Evaluando calidad del clustering...")
        
        # Calcular métricas
        silhouette = self.calcular_silhouette_score(X, etiquetas)
        davies_bouldin = self.calcular_davies_bouldin_index(X, etiquetas)
        calinski_harabasz = self.calcular_calinski_harabasz_index(X, etiquetas)
        coherencia = self.calcular_coherencia_intra_cluster(X, etiquetas)
        separacion = self.calcular_separacion_inter_cluster(X, etiquetas)
        
        # Ratio coherencia/separación
        ratio = coherencia / separacion if separacion > 0 else float('inf')
        
        resultado = ResultadoEvaluacion(
            silhouette_score=silhouette,
            davies_bouldin_index=davies_bouldin,
            calinski_harabasz_index=calinski_harabasz,
            coherencia_intra_cluster=coherencia,
            separacion_inter_cluster=separacion,
            ratio_coherencia_separacion=ratio
        )
        
        print("Evaluación completada")
        return resultado
    
    def calcular_silhouette_score(self, X: List[List[float]], etiquetas: List[int]) -> float:
        """
        Calcula el Silhouette Score para evaluar la calidad del clustering
        
        Args:
            X: Datos de entrada
            etiquetas: Etiquetas de clusters
            
        Returns:
            Silhouette Score promedio (rango: -1 a 1, mayor es mejor)
        """
        n_muestras = len(X)
        silhouette_scores = []
        
        # Obtener clusters únicos
        clusters_unicos = list(set(etiquetas))
        n_clusters = len(clusters_unicos)
        
        if n_clusters < 2:
            return 0.0  # No hay suficientes clusters para evaluar
        
        for i in range(n_muestras):
            punto_i = X[i]
            cluster_i = etiquetas[i]
            
            # Calcular distancia promedio intra-cluster (a)
            puntos_mismo_cluster = [j for j, etiqueta in enumerate(etiquetas) 
                                  if etiqueta == cluster_i and j != i]
            
            if puntos_mismo_cluster:
                distancias_intra = [
                    self.calculador_distancias.calcular_distancia(
                        punto_i, X[j], self.metrica_distancia
                    ) 
                    for j in puntos_mismo_cluster
                ]
                a = sum(distancias_intra) / len(distancias_intra)
            else:
                a = 0.0
            
            # Calcular distancia promedio mínima inter-cluster (b)
            distancias_inter_cluster = []
            
            for cluster_j in clusters_unicos:
                if cluster_j != cluster_i:
                    puntos_otro_cluster = [j for j, etiqueta in enumerate(etiquetas) 
                                         if etiqueta == cluster_j]
                    
                    if puntos_otro_cluster:
                        distancias_a_cluster_j = [
                            self.calculador_distancias.calcular_distancia(
                                punto_i, X[j], self.metrica_distancia
                            ) 
                            for j in puntos_otro_cluster
                        ]
                        distancia_promedio_j = sum(distancias_a_cluster_j) / len(distancias_a_cluster_j)
                        distancias_inter_cluster.append(distancia_promedio_j)
            
            b = min(distancias_inter_cluster) if distancias_inter_cluster else 0.0
            
            # Calcular Silhouette Score para este punto
            if max(a, b) == 0:
                silhouette_i = 0.0
            else:
                silhouette_i = (b - a) / max(a, b)
            
            silhouette_scores.append(silhouette_i)
        
        # Retornar promedio de todos los scores
        return sum(silhouette_scores) / len(silhouette_scores)
    
    def calcular_davies_bouldin_index(self, X: List[List[float]], etiquetas: List[int]) -> float:
        """
        Calcula el Davies-Bouldin Index (menor es mejor)
        
        Args:
            X: Datos de entrada
            etiquetas: Etiquetas de clusters
            
        Returns:
            Davies-Bouldin Index
        """
        clusters_unicos = list(set(etiquetas))
        n_clusters = len(clusters_unicos)
        
        if n_clusters < 2:
            return float('inf')
        
        # Calcular centroides de cada cluster
        centroides = self._calcular_centroides(X, etiquetas, clusters_unicos)
        
        # Calcular diámetros de clusters (promedio de distancias al centroide)
        diametros = []
        for cluster_id in clusters_unicos:
            puntos_cluster = [i for i, etiqueta in enumerate(etiquetas) if etiqueta == cluster_id]
            
            if puntos_cluster:
                distancias_centroide = [
                    self.calculador_distancias.calcular_distancia(
                        X[i], centroides[cluster_id], self.metrica_distancia
                    )
                    for i in puntos_cluster
                ]
                diametro = sum(distancias_centroide) / len(distancias_centroide)
                diametros.append(diametro)
            else:
                diametros.append(0.0)
        
        # Calcular Davies-Bouldin Index
        db_index = 0.0
        
        for i in range(n_clusters):
            max_ratio = 0.0
            
            for j in range(n_clusters):
                if i != j:
                    # Distancia entre centroides
                    distancia_centroides = self.calculador_distancias.calcular_distancia(
                        centroides[clusters_unicos[i]], 
                        centroides[clusters_unicos[j]], 
                        self.metrica_distancia
                    )
                    
                    if distancia_centroides > 0:
                        # Ratio de Davies-Bouldin
                        ratio = (diametros[i] + diametros[j]) / distancia_centroides
                        max_ratio = max(max_ratio, ratio)
            
            db_index += max_ratio
        
        return db_index / n_clusters
    
    def calcular_calinski_harabasz_index(self, X: List[List[float]], etiquetas: List[int]) -> float:
        """
        Calcula el Calinski-Harabasz Index (mayor es mejor)
        
        Args:
            X: Datos de entrada
            etiquetas: Etiquetas de clusters
            
        Returns:
            Calinski-Harabasz Index
        """
        n_muestras = len(X)
        clusters_unicos = list(set(etiquetas))
        n_clusters = len(clusters_unicos)
        
        if n_clusters < 2 or n_clusters >= n_muestras:
            return 0.0
        
        # Calcular centroide global
        centroide_global = self._calcular_centroide_global(X)
        
        # Calcular centroides de clusters
        centroides_clusters = self._calcular_centroides(X, etiquetas, clusters_unicos)
        
        # Calcular suma de cuadrados entre clusters (B)
        ss_between = 0.0
        for cluster_id in clusters_unicos:
            puntos_cluster = [i for i, etiqueta in enumerate(etiquetas) if etiqueta == cluster_id]
            n_puntos_cluster = len(puntos_cluster)
            
            if n_puntos_cluster > 0:
                distancia_centroides = self.calculador_distancias.calcular_distancia(
                    centroides_clusters[cluster_id], centroide_global, self.metrica_distancia
                )
                ss_between += n_puntos_cluster * (distancia_centroides ** 2)
        
        # Calcular suma de cuadrados dentro de clusters (W)
        ss_within = 0.0
        for cluster_id in clusters_unicos:
            puntos_cluster = [i for i, etiqueta in enumerate(etiquetas) if etiqueta == cluster_id]
            
            for punto_idx in puntos_cluster:
                distancia_centroide = self.calculador_distancias.calcular_distancia(
                    X[punto_idx], centroides_clusters[cluster_id], self.metrica_distancia
                )
                ss_within += distancia_centroide ** 2
        
        # Calcular índice
        if ss_within > 0:
            ch_index = (ss_between / (n_clusters - 1)) / (ss_within / (n_muestras - n_clusters))
        else:
            ch_index = 0.0
        
        return ch_index
    
    def calcular_coherencia_intra_cluster(self, X: List[List[float]], etiquetas: List[int]) -> float:
        """
        Calcula la coherencia intra-cluster (promedio de distancias al centroide)
        
        Args:
            X: Datos de entrada
            etiquetas: Etiquetas de clusters
            
        Returns:
            Coherencia intra-cluster promedio
        """
        clusters_unicos = list(set(etiquetas))
        centroides = self._calcular_centroides(X, etiquetas, clusters_unicos)
        
        coherencias = []
        
        for cluster_id in clusters_unicos:
            puntos_cluster = [i for i, etiqueta in enumerate(etiquetas) if etiqueta == cluster_id]
            
            if puntos_cluster:
                distancias_centroide = [
                    self.calculador_distancias.calcular_distancia(
                        X[i], centroides[cluster_id], self.metrica_distancia
                    )
                    for i in puntos_cluster
                ]
                coherencia_cluster = sum(distancias_centroide) / len(distancias_centroide)
                coherencias.append(coherencia_cluster)
        
        return sum(coherencias) / len(coherencias) if coherencias else 0.0
    
    def calcular_separacion_inter_cluster(self, X: List[List[float]], etiquetas: List[int]) -> float:
        """
        Calcula la separación inter-cluster (distancia promedio entre centroides)
        
        Args:
            X: Datos de entrada
            etiquetas: Etiquetas de clusters
            
        Returns:
            Separación inter-cluster promedio
        """
        clusters_unicos = list(set(etiquetas))
        centroides = self._calcular_centroides(X, etiquetas, clusters_unicos)
        
        distancias_centroides = []
        
        for i in range(len(clusters_unicos)):
            for j in range(i + 1, len(clusters_unicos)):
                distancia = self.calculador_distancias.calcular_distancia(
                    centroides[clusters_unicos[i]], 
                    centroides[clusters_unicos[j]], 
                    self.metrica_distancia
                )
                distancias_centroides.append(distancia)
        
        return sum(distancias_centroides) / len(distancias_centroides) if distancias_centroides else 0.0
    
    def _calcular_centroides(self, X: List[List[float]], etiquetas: List[int], 
                            clusters_unicos: List[int]) -> Dict[int, List[float]]:
        """Calcula los centroides de cada cluster"""
        centroides = {}
        
        for cluster_id in clusters_unicos:
            puntos_cluster = [i for i, etiqueta in enumerate(etiquetas) if etiqueta == cluster_id]
            
            if puntos_cluster:
                n_features = len(X[0])
                centroide = [0.0] * n_features
                
                for punto_idx in puntos_cluster:
                    for feature in range(n_features):
                        centroide[feature] += X[punto_idx][feature]
                
                # Normalizar por número de puntos
                for feature in range(n_features):
                    centroide[feature] /= len(puntos_cluster)
                
                centroides[cluster_id] = centroide
            else:
                centroides[cluster_id] = [0.0] * len(X[0])
        
        return centroides
    
    def _calcular_centroide_global(self, X: List[List[float]]) -> List[float]:
        """Calcula el centroide global de todos los datos"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        centroide = [0.0] * n_features
        
        for punto in X:
            for feature in range(n_features):
                centroide[feature] += punto[feature]
        
        # Normalizar
        for feature in range(n_features):
            centroide[feature] /= n_muestras
        
        return centroide

class ComparadorAlgoritmos:
    """Comparador de diferentes algoritmos de clustering"""
    
    def __init__(self, metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el comparador
        
        Args:
            metrica_distancia: Métrica de distancia a usar
        """
        self.metrica_distancia = metrica_distancia
        self.evaluador = EvaluadorClustering(metrica_distancia)
    
    def comparar_algoritmos(self, X: List[List[float]], 
                           resultados_algoritmos: Dict[str, List[int]]) -> Dict[str, ResultadoEvaluacion]:
        """
        Compara diferentes algoritmos de clustering
        
        Args:
            X: Datos de entrada
            resultados_algoritmos: Diccionario con nombre del algoritmo y etiquetas
            
        Returns:
            Diccionario con resultados de evaluación para cada algoritmo
        """
        comparacion = {}
        
        print("Comparando algoritmos de clustering...")
        
        for nombre_algoritmo, etiquetas in resultados_algoritmos.items():
            print(f"  Evaluando {nombre_algoritmo}...")
            
            try:
                resultado = self.evaluador.evaluar_completo(X, etiquetas)
                comparacion[nombre_algoritmo] = resultado
            except Exception as e:
                print(f"    Error evaluando {nombre_algoritmo}: {e}")
                comparacion[nombre_algoritmo] = None
        
        return comparacion
    
    def generar_reporte_comparacion(self, comparacion: Dict[str, ResultadoEvaluacion]) -> str:
        """
        Genera un reporte de comparación en formato texto
        
        Args:
            comparacion: Resultado de comparar_algoritmos
            
        Returns:
            Reporte en formato texto
        """
        reporte = "=== REPORTE DE COMPARACIÓN DE ALGORITMOS ===\n\n"
        
        # Filtrar algoritmos válidos
        algoritmos_validos = {k: v for k, v in comparacion.items() if v is not None}
        
        if not algoritmos_validos:
            return reporte + "No hay resultados válidos para comparar.\n"
        
        # Tabla de métricas
        reporte += "MÉTRICAS DE EVALUACIÓN:\n"
        reporte += "-" * 80 + "\n"
        reporte += f"{'Algoritmo':<20} {'Silhouette':<12} {'Davies-B':<12} {'Calinski-H':<12} {'Coherencia':<12}\n"
        reporte += "-" * 80 + "\n"
        
        for nombre, resultado in algoritmos_validos.items():
            reporte += f"{nombre:<20} "
            reporte += f"{resultado.silhouette_score:<12.4f} "
            reporte += f"{resultado.davies_bouldin_index:<12.4f} "
            reporte += f"{resultado.calinski_harabasz_index:<12.4f} "
            reporte += f"{resultado.coherencia_intra_cluster:<12.4f}\n"
        
        reporte += "\nINTERPRETACIÓN:\n"
        reporte += "- Silhouette Score: Rango [-1, 1], mayor es mejor\n"
        reporte += "- Davies-Bouldin Index: Menor es mejor\n"
        reporte += "- Calinski-Harabasz Index: Mayor es mejor\n"
        reporte += "- Coherencia Intra-cluster: Menor es mejor\n"
        
        # Rankings
        reporte += "\nRANKINGS:\n"
        reporte += "-" * 40 + "\n"
        
        # Ranking por Silhouette
        ranking_silhouette = sorted(
            algoritmos_validos.items(),
            key=lambda x: x[1].silhouette_score,
            reverse=True
        )
        
        reporte += "Por Silhouette Score:\n"
        for i, (nombre, resultado) in enumerate(ranking_silhouette):
            reporte += f"  {i+1}. {nombre}: {resultado.silhouette_score:.4f}\n"
        
        # Ranking por Davies-Bouldin
        ranking_davies = sorted(
            algoritmos_validos.items(),
            key=lambda x: x[1].davies_bouldin_index
        )
        
        reporte += "\nPor Davies-Bouldin Index:\n"
        for i, (nombre, resultado) in enumerate(ranking_davies):
            reporte += f"  {i+1}. {nombre}: {resultado.davies_bouldin_index:.4f}\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== EVALUACIÓN DE CLUSTERING ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. GENERANDO DATOS SINTÉTICOS")
    print("-" * 40)
    
    from fundamentos_clustering import GeneradorDatosClustering
    
    generador = GeneradorDatosClustering(random_state=42)
    X, y_true = generador.generar_clusters_esfericos(n_muestras=200, n_clusters=4, ruido=0.5)
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    print(f"Clusters verdaderos: {len(set(y_true))}")
    
    # 2. GENERAR CLUSTERING SINTÉTICO PARA EVALUAR
    print(f"\n2. GENERANDO CLUSTERING SINTÉTICO")
    print("-" * 40)
    
    # Clustering perfecto (usando etiquetas verdaderas)
    etiquetas_perfecto = y_true.copy()
    
    # Clustering aleatorio
    etiquetas_aleatorio = [random.randint(0, 3) for _ in range(len(X))]
    
    # Clustering con un solo cluster
    etiquetas_un_cluster = [0] * len(X)
    
    # Clustering con muchos clusters pequeños
    etiquetas_muchos_clusters = [i % 10 for i in range(len(X))]
    
    resultados_algoritmos = {
        "Perfecto": etiquetas_perfecto,
        "Aleatorio": etiquetas_aleatorio,
        "Un Cluster": etiquetas_un_cluster,
        "Muchos Clusters": etiquetas_muchos_clusters
    }
    
    # 3. EVALUAR CLUSTERING INDIVIDUAL
    print(f"\n3. EVALUANDO CLUSTERING INDIVIDUAL")
    print("-" * 40)
    
    evaluador = EvaluadorClustering()
    
    # Evaluar clustering perfecto
    resultado_perfecto = evaluador.evaluar_completo(X, etiquetas_perfecto)
    
    print("Resultados para clustering perfecto:")
    print(f"  Silhouette Score: {resultado_perfecto.silhouette_score:.4f}")
    print(f"  Davies-Bouldin Index: {resultado_perfecto.davies_bouldin_index:.4f}")
    print(f"  Calinski-Harabasz Index: {resultado_perfecto.calinski_harabasz_index:.4f}")
    print(f"  Coherencia Intra-cluster: {resultado_perfecto.coherencia_intra_cluster:.4f}")
    print(f"  Separación Inter-cluster: {resultado_perfecto.separacion_inter_cluster:.4f}")
    
    # 4. COMPARAR ALGORITMOS
    print(f"\n4. COMPARANDO ALGORITMOS")
    print("-" * 40)
    
    comparador = ComparadorAlgoritmos()
    comparacion = comparador.comparar_algoritmos(X, resultados_algoritmos)
    
    # 5. GENERAR REPORTE
    print(f"\n5. GENERANDO REPORTE DE COMPARACIÓN")
    print("-" * 40)
    
    reporte = comparador.generar_reporte_comparacion(comparacion)
    print(reporte)
    
    # 6. ANÁLISIS DETALLADO
    print(f"\n6. ANÁLISIS DETALLADO")
    print("-" * 40)
    
    print("Análisis de métricas:")
    for nombre, resultado in comparacion.items():
        if resultado is not None:
            print(f"\n{nombre}:")
            print(f"  Silhouette: {resultado.silhouette_score:.4f}")
            print(f"  Davies-Bouldin: {resultado.davies_bouldin_index:.4f}")
            print(f"  Calinski-Harabasz: {resultado.calinski_harabasz_index:.4f}")
            print(f"  Ratio Coherencia/Separación: {resultado.ratio_coherencia_separacion:.4f}")
    
    print("\n=== EVALUACIÓN COMPLETADA ===")

