# Selección del Número Óptimo de Clusters
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa métodos para seleccionar el número óptimo de clusters:
- Método del Codo (Elbow Method)
- Análisis de Silhouette
- Estadístico Gap
- Método de la Silueta Promedio
- Método de la Inercia
- Validación cruzada para clustering
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

# Importar utilidades
from fundamentos_clustering import CalculadorDistancias, MetricaDistancia
from evaluacion_clustering import EvaluadorClustering

class MetodoSeleccionK(Enum):
    """Métodos para seleccionar el número óptimo de clusters"""
    CODO = "codo"
    SILHOUETTE = "silhouette"
    GAP_STATISTIC = "gap_statistic"
    INERCIA = "inercia"
    VALIDACION_CRUZADA = "validacion_cruzada"

@dataclass
class ResultadoSeleccionK:
    """Resultado de la selección del número óptimo de clusters"""
    k_optimo: int
    metodo_utilizado: MetodoSeleccionK
    metricas_por_k: Dict[int, Dict[str, float]]
    recomendacion: str
    grafico_datos: Dict[str, List[float]]

class SelectorKOptimo:
    """Selector del número óptimo de clusters usando múltiples métodos"""
    
    def __init__(self, metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el selector
        
        Args:
            metrica_distancia: Métrica de distancia a usar
        """
        self.metrica_distancia = metrica_distancia
        self.evaluador = EvaluadorClustering(metrica_distancia)
        self.calculador_distancias = CalculadorDistancias()
    
    def seleccionar_k_optimo(self, X: List[List[float]], 
                            k_range: range = range(2, 11),
                            metodo: MetodoSeleccionK = MetodoSeleccionK.SILHOUETTE) -> ResultadoSeleccionK:
        """
        Selecciona el número óptimo de clusters usando el método especificado
        
        Args:
            X: Datos de entrada
            k_range: Rango de valores de k a evaluar
            metodo: Método de selección a usar
            
        Returns:
            ResultadoSeleccionK con la recomendación
        """
        print(f"Seleccionando K óptimo usando método: {metodo.value}")
        
        if metodo == MetodoSeleccionK.CODO:
            return self._metodo_codo(X, k_range)
        elif metodo == MetodoSeleccionK.SILHOUETTE:
            return self._metodo_silhouette(X, k_range)
        elif metodo == MetodoSeleccionK.GAP_STATISTIC:
            return self._metodo_gap_statistic(X, k_range)
        elif metodo == MetodoSeleccionK.INERCIA:
            return self._metodo_inercia(X, k_range)
        elif metodo == MetodoSeleccionK.VALIDACION_CRUZADA:
            return self._metodo_validacion_cruzada(X, k_range)
        else:
            raise ValueError(f"Método no soportado: {metodo}")
    
    def _metodo_codo(self, X: List[List[float]], k_range: range) -> ResultadoSeleccionK:
        """
        Método del Codo: Busca el punto donde la inercia deja de disminuir significativamente
        
        Args:
            X: Datos de entrada
            k_range: Rango de valores de k
            
        Returns:
            ResultadoSeleccionK
        """
        print("Aplicando Método del Codo...")
        
        metricas_por_k = {}
        inercias = []
        
        for k in k_range:
            print(f"  Evaluando k={k}...")
            
            # Generar clustering sintético para este k
            etiquetas = self._generar_clustering_sintetico(X, k)
            
            # Calcular inercia
            inercia = self._calcular_inercia(X, etiquetas)
            inercias.append(inercia)
            
            metricas_por_k[k] = {
                'inercia': inercia,
                'silhouette': 0.0,  # No calculamos silhouette en este método
                'davies_bouldin': 0.0
            }
        
        # Encontrar el codo
        k_optimo = self._encontrar_codo(list(k_range), inercias)
        
        recomendacion = f"K óptimo: {k_optimo} (Método del Codo)"
        
        return ResultadoSeleccionK(
            k_optimo=k_optimo,
            metodo_utilizado=MetodoSeleccionK.CODO,
            metricas_por_k=metricas_por_k,
            recomendacion=recomendacion,
            grafico_datos={
                'k_values': list(k_range),
                'inercia': inercias
            }
        )
    
    def _metodo_silhouette(self, X: List[List[float]], k_range: range) -> ResultadoSeleccionK:
        """
        Método de Silhouette: Selecciona el k que maximiza el Silhouette Score
        
        Args:
            X: Datos de entrada
            k_range: Rango de valores de k
            
        Returns:
            ResultadoSeleccionK
        """
        print("Aplicando Método de Silhouette...")
        
        metricas_por_k = {}
        silhouette_scores = []
        
        for k in k_range:
            print(f"  Evaluando k={k}...")
            
            # Generar clustering sintético para este k
            etiquetas = self._generar_clustering_sintetico(X, k)
            
            # Calcular Silhouette Score
            try:
                silhouette = self.evaluador.calcular_silhouette_score(X, etiquetas)
                silhouette_scores.append(silhouette)
                
                metricas_por_k[k] = {
                    'silhouette': silhouette,
                    'inercia': self._calcular_inercia(X, etiquetas),
                    'davies_bouldin': 0.0
                }
            except Exception as e:
                print(f"    Error calculando silhouette para k={k}: {e}")
                silhouette_scores.append(0.0)
                metricas_por_k[k] = {
                    'silhouette': 0.0,
                    'inercia': 0.0,
                    'davies_bouldin': 0.0
                }
        
        # Encontrar k con mayor Silhouette Score
        k_optimo = list(k_range)[silhouette_scores.index(max(silhouette_scores))]
        
        recomendacion = f"K óptimo: {k_optimo} (Máximo Silhouette Score: {max(silhouette_scores):.4f})"
        
        return ResultadoSeleccionK(
            k_optimo=k_optimo,
            metodo_utilizado=MetodoSeleccionK.SILHOUETTE,
            metricas_por_k=metricas_por_k,
            recomendacion=recomendacion,
            grafico_datos={
                'k_values': list(k_range),
                'silhouette': silhouette_scores
            }
        )
    
    def _metodo_gap_statistic(self, X: List[List[float]], k_range: range, 
                              n_bootstrap: int = 10) -> ResultadoSeleccionK:
        """
        Método Gap Statistic: Compara la inercia real con la esperada bajo hipótesis nula
        
        Args:
            X: Datos de entrada
            k_range: Rango de valores de k
            n_bootstrap: Número de muestras bootstrap
            
        Returns:
            ResultadoSeleccionK
        """
        print("Aplicando Método Gap Statistic...")
        
        metricas_por_k = {}
        gap_scores = []
        
        for k in k_range:
            print(f"  Evaluando k={k}...")
            
            # Inercia real
            etiquetas_reales = self._generar_clustering_sintetico(X, k)
            inercia_real = self._calcular_inercia(X, etiquetas_reales)
            
            # Inercia esperada (bootstrap)
            inercias_bootstrap = []
            for _ in range(n_bootstrap):
                # Generar datos de referencia (uniforme en el rango de los datos)
                X_bootstrap = self._generar_datos_referencia(X)
                etiquetas_bootstrap = self._generar_clustering_sintetico(X_bootstrap, k)
                inercia_bootstrap = self._calcular_inercia(X_bootstrap, etiquetas_bootstrap)
                inercias_bootstrap.append(inercia_bootstrap)
            
            inercia_esperada = sum(inercias_bootstrap) / len(inercias_bootstrap)
            
            # Gap statistic
            gap = math.log(inercia_esperada) - math.log(inercia_real)
            gap_scores.append(gap)
            
            metricas_por_k[k] = {
                'gap_statistic': gap,
                'inercia_real': inercia_real,
                'inercia_esperada': inercia_esperada,
                'silhouette': 0.0
            }
        
        # Encontrar k con mayor Gap Statistic
        k_optimo = list(k_range)[gap_scores.index(max(gap_scores))]
        
        recomendacion = f"K óptimo: {k_optimo} (Máximo Gap Statistic: {max(gap_scores):.4f})"
        
        return ResultadoSeleccionK(
            k_optimo=k_optimo,
            metodo_utilizado=MetodoSeleccionK.GAP_STATISTIC,
            metricas_por_k=metricas_por_k,
            recomendacion=recomendacion,
            grafico_datos={
                'k_values': list(k_range),
                'gap_statistic': gap_scores
            }
        )
    
    def _metodo_inercia(self, X: List[List[float]], k_range: range) -> ResultadoSeleccionK:
        """
        Método de Inercia: Selecciona k basándose en la tasa de cambio de inercia
        
        Args:
            X: Datos de entrada
            k_range: Rango de valores de k
            
        Returns:
            ResultadoSeleccionK
        """
        print("Aplicando Método de Inercia...")
        
        metricas_por_k = {}
        inercias = []
        
        for k in k_range:
            print(f"  Evaluando k={k}...")
            
            etiquetas = self._generar_clustering_sintetico(X, k)
            inercia = self._calcular_inercia(X, etiquetas)
            inercias.append(inercia)
            
            metricas_por_k[k] = {
                'inercia': inercia,
                'silhouette': 0.0,
                'davies_bouldin': 0.0
            }
        
        # Encontrar k óptimo basándose en la tasa de cambio
        k_optimo = self._encontrar_codo(list(k_range), inercias)
        
        recomendacion = f"K óptimo: {k_optimo} (Método de Inercia)"
        
        return ResultadoSeleccionK(
            k_optimo=k_optimo,
            metodo_utilizado=MetodoSeleccionK.INERCIA,
            metricas_por_k=metricas_por_k,
            recomendacion=recomendacion,
            grafico_datos={
                'k_values': list(k_range),
                'inercia': inercias
            }
        )
    
    def _metodo_validacion_cruzada(self, X: List[List[float]], k_range: range, 
                                   n_folds: int = 5) -> ResultadoSeleccionK:
        """
        Validación cruzada para clustering: Divide datos y evalúa estabilidad
        
        Args:
            X: Datos de entrada
            k_range: Rango de valores de k
            n_folds: Número de folds para validación cruzada
            
        Returns:
            ResultadoSeleccionK
        """
        print("Aplicando Validación Cruzada para Clustering...")
        
        metricas_por_k = {}
        estabilidad_scores = []
        
        for k in k_range:
            print(f"  Evaluando k={k}...")
            
            # Dividir datos en folds
            folds = self._dividir_en_folds(X, n_folds)
            
            # Evaluar estabilidad entre folds
            estabilidad = self._calcular_estabilidad_folds(folds, k)
            estabilidad_scores.append(estabilidad)
            
            metricas_por_k[k] = {
                'estabilidad': estabilidad,
                'silhouette': 0.0,
                'inercia': 0.0
            }
        
        # Encontrar k con mayor estabilidad
        k_optimo = list(k_range)[estabilidad_scores.index(max(estabilidad_scores))]
        
        recomendacion = f"K óptimo: {k_optimo} (Máxima estabilidad: {max(estabilidad_scores):.4f})"
        
        return ResultadoSeleccionK(
            k_optimo=k_optimo,
            metodo_utilizado=MetodoSeleccionK.VALIDACION_CRUZADA,
            metricas_por_k=metricas_por_k,
            recomendacion=recomendacion,
            grafico_datos={
                'k_values': list(k_range),
                'estabilidad': estabilidad_scores
            }
        )
    
    def _encontrar_codo(self, k_values: List[int], metricas: List[float]) -> int:
        """
        Encuentra el punto del codo en una curva de métricas
        
        Args:
            k_values: Valores de k
            metricas: Métricas correspondientes
            
        Returns:
            K correspondiente al codo
        """
        if len(metricas) < 3:
            return k_values[0] if k_values else 2
        
        # Calcular tasas de cambio
        tasas_cambio = []
        for i in range(1, len(metricas)):
            tasa = abs(metricas[i] - metricas[i-1])
            tasas_cambio.append(tasa)
        
        # Encontrar el punto donde la tasa de cambio es máxima
        if tasas_cambio:
            indice_max_tasa = tasas_cambio.index(max(tasas_cambio))
            return k_values[indice_max_tasa + 1]  # +1 porque tasas_cambio tiene un elemento menos
        
        return k_values[0]
    
    def _generar_clustering_sintetico(self, X: List[List[float]], k: int) -> List[int]:
        """
        Genera un clustering sintético para un valor de k dado
        
        Args:
            X: Datos de entrada
            k: Número de clusters
            
        Returns:
            Lista de etiquetas de clusters
        """
        # Implementación simple: asignar puntos aleatoriamente a clusters
        # En un caso real, aquí se ejecutaría el algoritmo de clustering
        n_muestras = len(X)
        etiquetas = [random.randint(0, k-1) for _ in range(n_muestras)]
        
        # Asegurar que todos los clusters tengan al menos un punto
        for i in range(k):
            if i not in etiquetas:
                etiquetas[random.randint(0, n_muestras-1)] = i
        
        return etiquetas
    
    def _calcular_inercia(self, X: List[List[float]], etiquetas: List[int]) -> float:
        """
        Calcula la inercia total del clustering
        
        Args:
            X: Datos de entrada
            etiquetas: Etiquetas de clusters
            
        Returns:
            Inercia total
        """
        clusters_unicos = list(set(etiquetas))
        inercia_total = 0.0
        
        for cluster_id in clusters_unicos:
            puntos_cluster = [i for i, etiqueta in enumerate(etiquetas) if etiqueta == cluster_id]
            
            if puntos_cluster:
                # Calcular centroide del cluster
                n_features = len(X[0])
                centroide = [0.0] * n_features
                
                for punto_idx in puntos_cluster:
                    for feature in range(n_features):
                        centroide[feature] += X[punto_idx][feature]
                
                # Normalizar
                for feature in range(n_features):
                    centroide[feature] /= len(puntos_cluster)
                
                # Sumar distancias al centroide
                for punto_idx in puntos_cluster:
                    distancia = self.calculador_distancias.calcular_distancia(
                        X[punto_idx], centroide, self.metrica_distancia
                    )
                    inercia_total += distancia ** 2
        
        return inercia_total
    
    def _generar_datos_referencia(self, X: List[List[float]]) -> List[List[float]]:
        """
        Genera datos de referencia para el Gap Statistic
        
        Args:
            X: Datos originales
            
        Returns:
            Datos de referencia generados uniformemente
        """
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Encontrar rango de cada feature
        rangos_features = []
        for feature in range(n_features):
            valores_feature = [punto[feature] for punto in X]
            min_val = min(valores_feature)
            max_val = max(valores_feature)
            rangos_features.append((min_val, max_val))
        
        # Generar datos uniformes en estos rangos
        X_referencia = []
        for _ in range(n_muestras):
            punto = []
            for feature in range(n_features):
                min_val, max_val = rangos_features[feature]
                valor = random.uniform(min_val, max_val)
                punto.append(valor)
            X_referencia.append(punto)
        
        return X_referencia
    
    def _dividir_en_folds(self, X: List[List[float]], n_folds: int) -> List[List[List[float]]]:
        """
        Divide los datos en folds para validación cruzada
        
        Args:
            X: Datos de entrada
            n_folds: Número de folds
            
        Returns:
            Lista de folds
        """
        n_muestras = len(X)
        tamano_fold = n_muestras // n_folds
        
        folds = []
        indices = list(range(n_muestras))
        random.shuffle(indices)
        
        for i in range(n_folds):
            inicio = i * tamano_fold
            fin = inicio + tamano_fold if i < n_folds - 1 else n_muestras
            
            fold_indices = indices[inicio:fin]
            fold_data = [X[idx] for idx in fold_indices]
            folds.append(fold_data)
        
        return folds
    
    def _calcular_estabilidad_folds(self, folds: List[List[List[float]]], k: int) -> float:
        """
        Calcula la estabilidad entre folds para un valor de k
        
        Args:
            folds: Lista de folds
            k: Número de clusters
            
        Returns:
            Score de estabilidad
        """
        if len(folds) < 2:
            return 1.0
        
        # Generar clustering para cada fold
        etiquetas_folds = []
        for fold in folds:
            etiquetas = self._generar_clustering_sintetico(fold, k)
            etiquetas_folds.append(etiquetas)
        
        # Calcular similitud entre pares de folds
        similitudes = []
        for i in range(len(folds)):
            for j in range(i + 1, len(folds)):
                # Calcular similitud entre fold i y fold j
                similitud = self._calcular_similitud_clustering(
                    etiquetas_folds[i], etiquetas_folds[j]
                )
                similitudes.append(similitud)
        
        return sum(similitudes) / len(similitudes) if similitudes else 0.0
    
    def _calcular_similitud_clustering(self, etiquetas1: List[int], etiquetas2: List[int]) -> float:
        """
        Calcula la similitud entre dos clusterings
        
        Args:
            etiquetas1: Etiquetas del primer clustering
            etiquetas2: Etiquetas del segundo clustering
            
        Returns:
            Score de similitud (0 a 1)
        """
        if len(etiquetas1) != len(etiquetas2):
            return 0.0
        
        # Método simple: proporción de puntos con la misma etiqueta
        coincidencias = sum(1 for e1, e2 in zip(etiquetas1, etiquetas2) if e1 == e2)
        return coincidencias / len(etiquetas1)

class AnalizadorCompletoK:
    """Analizador que combina múltiples métodos para seleccionar K óptimo"""
    
    def __init__(self, metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el analizador
        
        Args:
            metrica_distancia: Métrica de distancia a usar
        """
        self.metrica_distancia = metrica_distancia
        self.selector = SelectorKOptimo(metrica_distancia)
    
    def analizar_completo(self, X: List[List[float]], 
                          k_range: range = range(2, 11)) -> Dict[str, ResultadoSeleccionK]:
        """
        Analiza todos los métodos disponibles para seleccionar K óptimo
        
        Args:
            X: Datos de entrada
            k_range: Rango de valores de k a evaluar
            
        Returns:
            Diccionario con resultados de todos los métodos
        """
        print("=== ANÁLISIS COMPLETO PARA SELECCIÓN DE K ÓPTIMO ===\n")
        
        metodos = [
            MetodoSeleccionK.CODO,
            MetodoSeleccionK.SILHOUETTE,
            MetodoSeleccionK.GAP_STATISTIC,
            MetodoSeleccionK.INERCIA,
            MetodoSeleccionK.VALIDACION_CRUZADA
        ]
        
        resultados = {}
        
        for metodo in metodos:
            try:
                print(f"Analizando método: {metodo.value}")
                resultado = self.selector.seleccionar_k_optimo(X, k_range, metodo)
                resultados[metodo.value] = resultado
                print(f"  Resultado: {resultado.recomendacion}\n")
            except Exception as e:
                print(f"  Error en método {metodo.value}: {e}\n")
                resultados[metodo.value] = None
        
        return resultados
    
    def generar_reporte_completo(self, resultados: Dict[str, ResultadoSeleccionK]) -> str:
        """
        Genera un reporte completo de todos los métodos
        
        Args:
            resultados: Resultados de analizar_completo
            
        Returns:
            Reporte en formato texto
        """
        reporte = "=== REPORTE COMPLETO DE SELECCIÓN DE K ÓPTIMO ===\n\n"
        
        # Resumen de recomendaciones
        reporte += "RESUMEN DE RECOMENDACIONES:\n"
        reporte += "-" * 50 + "\n"
        
        for metodo, resultado in resultados.items():
            if resultado is not None:
                reporte += f"{metodo.upper()}: {resultado.recomendacion}\n"
            else:
                reporte += f"{metodo.upper()}: Error en el análisis\n"
        
        # Análisis de consistencia
        reporte += "\nANÁLISIS DE CONSISTENCIA:\n"
        reporte += "-" * 50 + "\n"
        
        k_recomendados = []
        for resultado in resultados.values():
            if resultado is not None:
                k_recomendados.append(resultado.k_optimo)
        
        if k_recomendados:
            k_unicos = list(set(k_recomendados))
            reporte += f"Valores de K recomendados: {k_unicos}\n"
            
            if len(k_unicos) == 1:
                reporte += "✓ CONSISTENCIA PERFECTA: Todos los métodos recomiendan el mismo K\n"
            elif len(k_unicos) <= 2:
                reporte += "✓ CONSISTENCIA ALTA: Métodos recomiendan valores similares\n"
            else:
                reporte += "⚠ CONSISTENCIA BAJA: Métodos recomiendan valores diferentes\n"
                reporte += "  Considerar el contexto del problema y validar con dominio experto\n"
        
        # Recomendación final
        reporte += "\nRECOMENDACIÓN FINAL:\n"
        reporte += "-" * 50 + "\n"
        
        if k_recomendados:
            # Usar el valor más frecuente
            from collections import Counter
            k_frecuente = Counter(k_recomendados).most_common(1)[0][0]
            reporte += f"Basándose en la mayoría de métodos: K = {k_frecuente}\n"
            
            # Considerar el método más confiable
            if MetodoSeleccionK.SILHOUETTE.value in resultados and resultados[MetodoSeleccionK.SILHOUETTE.value] is not None:
                k_silhouette = resultados[MetodoSeleccionK.SILHOUETTE.value].k_optimo
                reporte += f"Silhouette Score (método más confiable): K = {k_silhouette}\n"
        else:
            reporte += "No se pudo determinar K óptimo. Revisar datos y parámetros.\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== SELECCIÓN DEL NÚMERO ÓPTIMO DE CLUSTERS ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. GENERANDO DATOS SINTÉTICOS")
    print("-" * 40)
    
    from fundamentos_clustering import GeneradorDatosClustering
    
    generador = GeneradorDatosClustering(random_state=42)
    X, y_true = generador.generar_clusters_esfericos(n_muestras=300, n_clusters=5, ruido=0.3)
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    print(f"Clusters verdaderos: {len(set(y_true))}")
    
    # 2. ANÁLISIS COMPLETO
    print(f"\n2. ANÁLISIS COMPLETO DE MÉTODOS")
    print("-" * 40)
    
    analizador = AnalizadorCompletoK()
    resultados = analizador.analizar_completo(X, range(2, 11))
    
    # 3. GENERAR REPORTE
    print(f"\n3. GENERANDO REPORTE COMPLETO")
    print("-" * 40)
    
    reporte = analizador.generar_reporte_completo(resultados)
    print(reporte)
    
    # 4. ANÁLISIS DETALLADO POR MÉTODO
    print(f"\n4. ANÁLISIS DETALLADO POR MÉTODO")
    print("-" * 40)
    
    for metodo, resultado in resultados.items():
        if resultado is not None:
            print(f"\n{metodo.upper()}:")
            print(f"  K óptimo: {resultado.k_optimo}")
            print(f"  Recomendación: {resultado.recomendacion}")
            
            # Mostrar algunas métricas
            if 'silhouette' in resultado.grafico_datos:
                print(f"  Silhouette Scores: {resultado.grafico_datos['silhouette'][:5]}...")
            if 'inercia' in resultado.grafico_datos:
                print(f"  Inercias: {resultado.grafico_datos['inercia'][:5]}...")
    
    print("\n=== ANÁLISIS COMPLETADO ===")

