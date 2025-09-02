# DBSCAN Clustering
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el algoritmo DBSCAN (Density-Based Spatial Clustering 
of Applications with Noise) desde cero, incluyendo:
- Identificación de puntos core, border y noise
- Expansión de clusters basada en densidad
- Manejo automático del número de clusters
- Detección de outliers y ruido
- Clustering de formas arbitrarias
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Set, Union
from dataclasses import dataclass
from enum import Enum

# Importar utilidades de fundamentos
from fundamentos_clustering import CalculadorDistancias, MetricaDistancia

class TipoPunto(Enum):
    """Tipos de puntos en DBSCAN"""
    CORE = "core"        # Punto núcleo
    BORDER = "border"    # Punto frontera
    NOISE = "noise"      # Ruido/outlier

@dataclass
class ConfiguracionDBSCAN:
    """Configuración para DBSCAN"""
    eps: float                    # Radio de vecindad
    min_samples: int             # Mínimo número de puntos en vecindad
    metrica_distancia: MetricaDistancia
    algoritmo: str               # Para compatibilidad (no usado)

@dataclass
class ResultadoDBSCAN:
    """Resultado del clustering DBSCAN"""
    etiquetas: List[int]         # -1 para ruido, >=0 para clusters
    tipos_puntos: List[TipoPunto]
    n_clusters: int
    n_noise: int
    puntos_core: List[int]       # Índices de puntos core
    vecindarios: Dict[int, List[int]]  # Vecindarios de cada punto

class ClasificadorDBSCAN:
    """Implementación desde cero del algoritmo DBSCAN"""
    
    def __init__(self, eps: float = 0.5, min_samples: int = 5, 
                 metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el clasificador DBSCAN
        
        Args:
            eps: Radio máximo de vecindad para que un punto sea considerado vecino
            min_samples: Número mínimo de puntos en la vecindad para ser punto core
            metrica_distancia: Métrica de distancia a usar
        """
        self.eps = eps
        self.min_samples = min_samples
        self.metrica_distancia = metrica_distancia
        
        # Estado del modelo
        self.etiquetas = None
        self.tipos_puntos = None
        self.puntos_core = None
        self.vecindarios = None
        self.n_clusters = 0
        self.n_noise = 0
        
        # Calculador de distancias
        self.calculador_distancias = CalculadorDistancias()
    
    def ajustar(self, X: List[List[float]]) -> 'ClasificadorDBSCAN':
        """
        Entrena el modelo DBSCAN
        
        Args:
            X: Datos de entrenamiento
            
        Returns:
            self: Instancia del modelo entrenado
        """
        if len(X) == 0:
            raise ValueError("Los datos de entrenamiento no pueden estar vacíos")
        
        n_muestras = len(X)
        n_features = len(X[0])
        
        print(f"Entrenando DBSCAN")
        print(f"Datos: {n_muestras} muestras, {n_features} features")
        print(f"Parámetros: eps={self.eps}, min_samples={self.min_samples}")
        
        # Paso 1: Calcular vecindarios para todos los puntos
        print("Calculando vecindarios...")
        self.vecindarios = self._calcular_vecindarios(X)
        
        # Paso 2: Identificar puntos core
        print("Identificando puntos core...")
        self.puntos_core = self._identificar_puntos_core()
        
        # Paso 3: Formar clusters expandiendo desde puntos core
        print("Formando clusters...")
        self.etiquetas = self._formar_clusters(X)
        
        # Paso 4: Clasificar tipos de puntos
        print("Clasificando tipos de puntos...")
        self.tipos_puntos = self._clasificar_tipos_puntos()
        
        # Estadísticas finales
        self.n_clusters = len(set(label for label in self.etiquetas if label != -1))
        self.n_noise = sum(1 for label in self.etiquetas if label == -1)
        
        print(f"Clustering completado:")
        print(f"  Clusters encontrados: {self.n_clusters}")
        print(f"  Puntos de ruido: {self.n_noise}")
        print(f"  Puntos core: {len(self.puntos_core)}")
        
        return self
    
    def _calcular_vecindarios(self, X: List[List[float]]) -> Dict[int, List[int]]:
        """Calcula el vecindario de cada punto"""
        vecindarios = {}
        n_muestras = len(X)
        
        for i in range(n_muestras):
            vecinos = []
            punto_i = X[i]
            
            for j in range(n_muestras):
                if i != j:
                    punto_j = X[j]
                    distancia = self.calculador_distancias.calcular_distancia(
                        punto_i, punto_j, self.metrica_distancia
                    )
                    
                    if distancia <= self.eps:
                        vecinos.append(j)
            
            # Incluir el punto mismo en su vecindario
            vecinos.append(i)
            vecindarios[i] = vecinos
        
        return vecindarios
    
    def _identificar_puntos_core(self) -> List[int]:
        """Identifica puntos core basándose en el número de vecinos"""
        puntos_core = []
        
        for punto_id, vecinos in self.vecindarios.items():
            if len(vecinos) >= self.min_samples:
                puntos_core.append(punto_id)
        
        return puntos_core
    
    def _formar_clusters(self, X: List[List[float]]) -> List[int]:
        """Forma clusters expandiendo desde puntos core"""
        n_muestras = len(X)
        etiquetas = [-1] * n_muestras  # -1 indica que no está asignado
        cluster_id = 0
        
        for punto_core in self.puntos_core:
            if etiquetas[punto_core] != -1:
                continue  # Ya asignado a un cluster
            
            # Crear nuevo cluster
            etiquetas[punto_core] = cluster_id
            
            # Expandir cluster usando DFS (Depth-First Search)
            stack = [punto_core]
            
            while stack:
                punto_actual = stack.pop()
                
                # Si es punto core, agregar sus vecinos no visitados
                if punto_actual in self.puntos_core:
                    for vecino in self.vecindarios[punto_actual]:
                        if etiquetas[vecino] == -1:  # No asignado
                            etiquetas[vecino] = cluster_id
                            stack.append(vecino)
            
            cluster_id += 1
        
        return etiquetas
    
    def _clasificar_tipos_puntos(self) -> List[TipoPunto]:
        """Clasifica cada punto como core, border o noise"""
        tipos = []
        
        for i in range(len(self.etiquetas)):
            if i in self.puntos_core:
                tipos.append(TipoPunto.CORE)
            elif self.etiquetas[i] != -1:
                tipos.append(TipoPunto.BORDER)
            else:
                tipos.append(TipoPunto.NOISE)
        
        return tipos
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[int, List[int]]:
        """
        Predice el cluster para nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Etiqueta de cluster o lista de etiquetas (-1 para ruido)
        """
        if self.etiquetas is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        # Para DBSCAN, la predicción requiere re-entrenar o usar una estrategia especial
        # Aquí implementamos asignación al cluster del punto core más cercano
        etiquetas_predichas = []
        
        for punto_nuevo in X:
            etiqueta_predicha = self._predecir_punto(punto_nuevo)
            etiquetas_predichas.append(etiqueta_predicha)
        
        return etiquetas_predichas[0] if len(X) == 1 else etiquetas_predichas
    
    def _predecir_punto(self, punto_nuevo: List[float]) -> int:
        """Predice el cluster de un punto individual"""
        if not hasattr(self, '_X_entrenamiento'):
            # Si no tenemos los datos de entrenamiento guardados, no podemos predecir
            return -1
        
        # Encontrar el punto core más cercano
        distancia_minima = float('inf')
        cluster_mas_cercano = -1
        
        for punto_core_idx in self.puntos_core:
            punto_core = self._X_entrenamiento[punto_core_idx]
            distancia = self.calculador_distancias.calcular_distancia(
                punto_nuevo, punto_core, self.metrica_distancia
            )
            
            if distancia < distancia_minima:
                distancia_minima = distancia
                cluster_mas_cercano = self.etiquetas[punto_core_idx]
        
        # Si está dentro del radio eps del punto core más cercano, asignar su cluster
        if distancia_minima <= self.eps:
            return cluster_mas_cercano
        else:
            return -1  # Ruido
    
    def ajustar_predecir(self, X: List[List[float]]) -> List[int]:
        """Conveniencia: ajustar modelo y retornar etiquetas"""
        # Guardar datos de entrenamiento para predicción futura
        self._X_entrenamiento = [punto.copy() for punto in X]
        self.ajustar(X)
        return self.etiquetas.copy()
    
    def obtener_estadisticas(self) -> Dict[str, Any]:
        """Retorna estadísticas del clustering"""
        if self.etiquetas is None:
            raise ValueError("El modelo debe ser entrenado primero")
        
        # Contar puntos por tipo
        conteo_tipos = {tipo.value: 0 for tipo in TipoPunto}
        for tipo in self.tipos_puntos:
            conteo_tipos[tipo.value] += 1
        
        # Tamaños de clusters
        tamanos_clusters = {}
        for etiqueta in set(self.etiquetas):
            if etiqueta != -1:
                tamanos_clusters[etiqueta] = self.etiquetas.count(etiqueta)
        
        return {
            'n_clusters': self.n_clusters,
            'n_noise': self.n_noise,
            'n_core_points': len(self.puntos_core),
            'conteo_tipos': conteo_tipos,
            'tamanos_clusters': tamanos_clusters,
            'parametros': {
                'eps': self.eps,
                'min_samples': self.min_samples,
                'metrica': self.metrica_distancia.value
            }
        }
    
    def obtener_vecindarios(self, punto_id: int) -> List[int]:
        """Retorna el vecindario de un punto específico"""
        if self.vecindarios is None:
            raise ValueError("El modelo debe ser entrenado primero")
        
        return self.vecindarios.get(punto_id, [])
    
    def es_punto_core(self, punto_id: int) -> bool:
        """Verifica si un punto es core"""
        if self.puntos_core is None:
            raise ValueError("El modelo debe ser entrenado primero")
        
        return punto_id in self.puntos_core
    
    def obtener_puntos_por_tipo(self, tipo: TipoPunto) -> List[int]:
        """Retorna índices de puntos de un tipo específico"""
        if self.tipos_puntos is None:
            raise ValueError("El modelo debe ser entrenado primero")
        
        return [i for i, t in enumerate(self.tipos_puntos) if t == tipo]

class OptimizadorParametrosDBSCAN:
    """Optimizador de parámetros para DBSCAN"""
    
    def __init__(self, metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el optimizador
        
        Args:
            metrica_distancia: Métrica de distancia a usar
        """
        self.metrica_distancia = metrica_distancia
        self.calculador_distancias = CalculadorDistancias()
    
    def estimar_eps_k_distancia(self, X: List[List[float]], k: int = 4) -> List[float]:
        """
        Estima eps usando el método de k-distancia
        
        Args:
            X: Datos de entrenamiento
            k: Número de vecinos más cercanos a considerar
            
        Returns:
            Lista de k-distancias ordenadas
        """
        k_distancias = []
        
        for i, punto in enumerate(X):
            # Calcular distancias a todos los otros puntos
            distancias = []
            for j, otro_punto in enumerate(X):
                if i != j:
                    distancia = self.calculador_distancias.calcular_distancia(
                        punto, otro_punto, self.metrica_distancia
                    )
                    distancias.append(distancia)
            
            # Ordenar y tomar la k-ésima distancia
            distancias.sort()
            if len(distancias) >= k:
                k_distancias.append(distancias[k-1])
            else:
                k_distancias.append(distancias[-1] if distancias else 0.0)
        
        # Ordenar k-distancias de forma descendente para el gráfico de codo
        k_distancias.sort(reverse=True)
        return k_distancias
    
    def buscar_eps_optimo(self, X: List[List[float]], k: int = 4, 
                         percentil: float = 95.0) -> float:
        """
        Busca un eps óptimo usando el método de k-distancia
        
        Args:
            X: Datos de entrenamiento
            k: Número de vecinos más cercanos
            percentil: Percentil para seleccionar eps
            
        Returns:
            Valor de eps recomendado
        """
        k_distancias = self.estimar_eps_k_distancia(X, k)
        
        # Calcular percentil especificado
        n = len(k_distancias)
        indice = int((percentil / 100.0) * n)
        indice = min(indice, n - 1)
        
        eps_recomendado = k_distancias[indice]
        return eps_recomendado
    
    def evaluar_parametros(self, X: List[List[float]], eps_range: List[float], 
                          min_samples_range: List[int]) -> Dict[Tuple[float, int], Dict[str, Any]]:
        """
        Evalúa diferentes combinaciones de parámetros
        
        Args:
            X: Datos de entrenamiento
            eps_range: Lista de valores de eps a probar
            min_samples_range: Lista de valores de min_samples a probar
            
        Returns:
            Diccionario con resultados para cada combinación
        """
        resultados = {}
        
        for eps in eps_range:
            for min_samples in min_samples_range:
                print(f"Evaluando eps={eps:.3f}, min_samples={min_samples}")
                
                # Entrenar DBSCAN
                dbscan = ClasificadorDBSCAN(eps=eps, min_samples=min_samples)
                etiquetas = dbscan.ajustar_predecir(X)
                
                # Recopilar estadísticas
                stats = dbscan.obtener_estadisticas()
                
                # Calcular métricas adicionales
                n_clusters = stats['n_clusters']
                n_noise = stats['n_noise']
                proporcion_noise = n_noise / len(X) if len(X) > 0 else 0.0
                
                resultados[(eps, min_samples)] = {
                    'n_clusters': n_clusters,
                    'n_noise': n_noise,
                    'proporcion_noise': proporcion_noise,
                    'n_core_points': stats['n_core_points'],
                    'tamanos_clusters': stats['tamanos_clusters'],
                    'valido': n_clusters > 0 and proporcion_noise < 0.5  # Criterio simple
                }
        
        return resultados

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLUSTERING DBSCAN ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. GENERANDO DATOS SINTÉTICOS")
    print("-" * 40)
    
    from fundamentos_clustering import GeneradorDatosClustering
    
    generador = GeneradorDatosClustering(random_state=42)
    
    # Generar clusters con formas no esféricas
    X_circulos, y_true_circulos = generador.generar_clusters_circulos(n_muestras=200, ruido=0.1)
    X_elongados, y_true_elongados = generador.generar_clusters_elongados(n_muestras=150, ruido=0.2)
    
    print(f"Datos en círculos: {len(X_circulos)} muestras")
    print(f"Datos elongados: {len(X_elongados)} muestras")
    
    # 2. OPTIMIZAR PARÁMETROS
    print(f"\n2. OPTIMIZANDO PARÁMETROS")
    print("-" * 40)
    
    optimizador = OptimizadorParametrosDBSCAN()
    
    # Estimar eps para datos circulares
    eps_recomendado = optimizador.buscar_eps_optimo(X_circulos, k=4, percentil=95)
    print(f"Eps recomendado para datos circulares: {eps_recomendado:.4f}")
    
    # 3. ENTRENAR DBSCAN EN DATOS CIRCULARES
    print(f"\n3. ENTRENANDO DBSCAN EN DATOS CIRCULARES")
    print("-" * 40)
    
    dbscan_circulos = ClasificadorDBSCAN(eps=0.3, min_samples=5)
    etiquetas_circulos = dbscan_circulos.ajustar_predecir(X_circulos)
    
    stats_circulos = dbscan_circulos.obtener_estadisticas()
    
    print(f"Resultados:")
    print(f"  Clusters encontrados: {stats_circulos['n_clusters']}")
    print(f"  Puntos de ruido: {stats_circulos['n_noise']}")
    print(f"  Puntos core: {stats_circulos['n_core_points']}")
    print(f"  Tamaños de clusters: {stats_circulos['tamanos_clusters']}")
    
    # 4. ENTRENAR DBSCAN EN DATOS ELONGADOS
    print(f"\n4. ENTRENANDO DBSCAN EN DATOS ELONGADOS")
    print("-" * 40)
    
    dbscan_elongados = ClasificadorDBSCAN(eps=0.8, min_samples=3)
    etiquetas_elongados = dbscan_elongados.ajustar_predecir(X_elongados)
    
    stats_elongados = dbscan_elongados.obtener_estadisticas()
    
    print(f"Resultados:")
    print(f"  Clusters encontrados: {stats_elongados['n_clusters']}")
    print(f"  Puntos de ruido: {stats_elongados['n_noise']}")
    print(f"  Puntos core: {stats_elongados['n_core_points']}")
    
    # 5. ANALIZAR TIPOS DE PUNTOS
    print(f"\n5. ANALIZANDO TIPOS DE PUNTOS")
    print("-" * 40)
    
    puntos_core = dbscan_circulos.obtener_puntos_por_tipo(TipoPunto.CORE)
    puntos_border = dbscan_circulos.obtener_puntos_por_tipo(TipoPunto.BORDER)
    puntos_noise = dbscan_circulos.obtener_puntos_por_tipo(TipoPunto.NOISE)
    
    print(f"Clasificación de puntos (datos circulares):")
    print(f"  Core: {len(puntos_core)} puntos")
    print(f"  Border: {len(puntos_border)} puntos")
    print(f"  Noise: {len(puntos_noise)} puntos")
    
    # 6. EVALUACIÓN DE PARÁMETROS
    print(f"\n6. EVALUACIÓN DE PARÁMETROS")
    print("-" * 40)
    
    eps_range = [0.2, 0.3, 0.4, 0.5]
    min_samples_range = [3, 5, 7]
    
    evaluacion = optimizador.evaluar_parametros(X_circulos, eps_range, min_samples_range)
    
    print("Resultados de evaluación (top 3):")
    # Ordenar por número de clusters y proporción de ruido
    evaluacion_ordenada = sorted(
        evaluacion.items(),
        key=lambda x: (x[1]['n_clusters'], -x[1]['proporcion_noise']),
        reverse=True
    )
    
    for i, ((eps, min_samples), resultado) in enumerate(evaluacion_ordenada[:3]):
        print(f"  {i+1}. eps={eps}, min_samples={min_samples}")
        print(f"     Clusters: {resultado['n_clusters']}, Ruido: {resultado['proporcion_noise']:.2%}")
    
    # 7. PREDICCIÓN EN NUEVOS PUNTOS
    print(f"\n7. PREDICCIÓN EN NUEVOS PUNTOS")
    print("-" * 40)
    
    puntos_nuevos = [[0.0, 0.0], [3.0, 3.0], [10.0, 10.0]]
    etiquetas_nuevas = dbscan_circulos.predecir(puntos_nuevos)
    
    print("Predicciones para nuevos puntos:")
    for punto, etiqueta in zip(puntos_nuevos, etiquetas_nuevas):
        tipo_str = "Ruido" if etiqueta == -1 else f"Cluster {etiqueta}"
        print(f"  Punto {punto} -> {tipo_str}")
    
    print("\n=== DBSCAN COMPLETADO ===")

