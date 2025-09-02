# K-Means Clustering
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el algoritmo K-Means desde cero, incluyendo:
- Algoritmo K-Means clásico con inicialización aleatoria
- K-Means++ para mejor inicialización de centroides
- Diferentes criterios de convergencia
- Cálculo de inercia y métricas de evaluación
- Visualización de la convergencia
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

# Importar utilidades de fundamentos
from fundamentos_clustering import CalculadorDistancias, MetricaDistancia, ResultadoClustering

class MetodoInicializacion(Enum):
    """Métodos de inicialización de centroides"""
    ALEATORIO = "aleatorio"
    KMEANS_PLUS_PLUS = "kmeans++"
    MANUAL = "manual"

@dataclass
class ConfiguracionKMeans:
    """Configuración para K-Means"""
    n_clusters: int
    max_iteraciones: int
    tolerancia: float
    metodo_inicializacion: MetodoInicializacion
    random_state: Optional[int]
    n_intentos: int  # Para K-Means++

@dataclass
class HistorialConvergencia:
    """Historia de la convergencia de K-Means"""
    inercias: List[float]
    centroides_historia: List[List[List[float]]]
    iteraciones: int
    convergio: bool
    tiempo_ejecucion: float

class ClasificadorKMeans:
    """Implementación desde cero del algoritmo K-Means"""
    
    def __init__(self, n_clusters: int = 8, max_iteraciones: int = 300, 
                 tolerancia: float = 1e-4, metodo_inicializacion: MetodoInicializacion = MetodoInicializacion.KMEANS_PLUS_PLUS,
                 random_state: Optional[int] = None, n_intentos: int = 10):
        """
        Inicializa el clasificador K-Means
        
        Args:
            n_clusters: Número de clusters a formar
            max_iteraciones: Número máximo de iteraciones
            tolerancia: Tolerancia para la convergencia
            metodo_inicializacion: Método de inicialización de centroides
            random_state: Semilla para reproducibilidad
            n_intentos: Número de intentos para K-Means++
        """
        self.n_clusters = n_clusters
        self.max_iteraciones = max_iteraciones
        self.tolerancia = tolerancia
        self.metodo_inicializacion = metodo_inicializacion
        self.random_state = random_state
        self.n_intentos = n_intentos
        
        # Estado del modelo
        self.centroides = None
        self.etiquetas = None
        self.inercia = None
        self.historial = None
        
        # Calculador de distancias
        self.calculador_distancias = CalculadorDistancias()
        
        # Para reproducibilidad
        if random_state is not None:
            random.seed(random_state)
    
    def ajustar(self, X: List[List[float]]) -> 'ClasificadorKMeans':
        """
        Entrena el modelo K-Means
        
        Args:
            X: Datos de entrenamiento
            
        Returns:
            self: Instancia del modelo entrenado
        """
        if len(X) == 0:
            raise ValueError("Los datos de entrenamiento no pueden estar vacíos")
        
        if self.n_clusters > len(X):
            raise ValueError("El número de clusters no puede ser mayor que el número de muestras")
        
        n_muestras = len(X)
        n_features = len(X[0])
        
        print(f"Entrenando K-Means con {self.n_clusters} clusters")
        print(f"Datos: {n_muestras} muestras, {n_features} features")
        print(f"Método de inicialización: {self.metodo_inicializacion.value}")
        
        # Inicializar centroides
        self.centroides = self._inicializar_centroides(X)
        
        # Historia de la convergencia
        inercias = []
        centroides_historia = [self._copiar_centroides(self.centroides)]
        
        for iteracion in range(self.max_iteraciones):
            # Asignar puntos a clusters
            self.etiquetas = self._asignar_clusters(X)
            
            # Actualizar centroides
            nuevos_centroides = self._actualizar_centroides(X, self.etiquetas)
            
            # Calcular inercia
            inercia_actual = self._calcular_inercia(X, self.etiquetas, nuevos_centroides)
            inercias.append(inercia_actual)
            centroides_historia.append(self._copiar_centroides(nuevos_centroides))
            
            # Verificar convergencia
            cambio = self._calcular_cambio_centroides(self.centroides, nuevos_centroides)
            
            if cambio < self.tolerancia:
                print(f"Convergencia alcanzada en iteración {iteracion + 1}")
                print(f"Cambio en centroides: {cambio:.6f}")
                convergio = True
                break
            
            # Actualizar centroides
            self.centroides = nuevos_centroides
            
            if (iteracion + 1) % 10 == 0:
                print(f"  Iteración {iteracion + 1}: Inercia = {inercia_actual:.4f}")
        else:
            print(f"Máximo de iteraciones alcanzado ({self.max_iteraciones})")
            convergio = False
        
        # Guardar estado final
        self.inercia = inercias[-1] if inercias else 0.0
        self.historial = HistorialConvergencia(
            inercias=inercias,
            centroides_historia=centroides_historia,
            iteraciones=len(inercias),
            convergio=convergio,
            tiempo_ejecucion=0.0  # Placeholder
        )
        
        return self
    
    def _inicializar_centroides(self, X: List[List[float]]) -> List[List[float]]:
        """Inicializa los centroides según el método especificado"""
        if self.metodo_inicializacion == MetodoInicializacion.ALEATORIO:
            return self._inicializar_aleatorio(X)
        elif self.metodo_inicializacion == MetodoInicializacion.KMEANS_PLUS_PLUS:
            return self._inicializar_kmeans_plus_plus(X)
        else:
            raise ValueError(f"Método de inicialización no soportado: {self.metodo_inicializacion}")
    
    def _inicializar_aleatorio(self, X: List[List[float]]) -> List[List[float]]:
        """Inicialización aleatoria de centroides"""
        n_features = len(X[0])
        centroides = []
        
        # Encontrar rangos de cada feature
        mins = [min(punto[i] for punto in X) for i in range(n_features)]
        maxs = [max(punto[i] for punto in X) for i in range(n_features)]
        
        # Generar centroides aleatorios dentro de los rangos
        for _ in range(self.n_clusters):
            centroide = []
            for i in range(n_features):
                valor = random.uniform(mins[i], maxs[i])
                centroide.append(valor)
            centroides.append(centroide)
        
        return centroides
    
    def _inicializar_kmeans_plus_plus(self, X: List[List[float]]) -> List[List[float]]:
        """Inicialización K-Means++ para mejor distribución inicial"""
        centroides = []
        
        # Elegir primer centroide aleatoriamente
        primer_centroide = random.choice(X).copy()
        centroides.append(primer_centroide)
        
        # Elegir centroides restantes
        for _ in range(1, self.n_clusters):
            # Calcular distancias cuadráticas mínimas a centroides existentes
            distancias_cuadraticas = []
            
            for punto in X:
                # Encontrar distancia mínima a cualquier centroide existente
                min_distancia = float('inf')
                for centroide in centroides:
                    distancia = self.calculador_distancias.distancia_euclidiana(punto, centroide)
                    min_distancia = min(min_distancia, distancia)
                
                distancias_cuadraticas.append(min_distancia ** 2)
            
            # Seleccionar siguiente centroide con probabilidad proporcional a distancia cuadrática
            suma_distancias = sum(distancias_cuadraticas)
            
            if suma_distancias == 0:
                # Si todos los puntos están en la misma ubicación, elegir aleatoriamente
                siguiente_centroide = random.choice(X).copy()
            else:
                # Selección ponderada
                probabilidades_acumuladas = []
                acumulado = 0.0
                for distancia in distancias_cuadraticas:
                    acumulado += distancia / suma_distancias
                    probabilidades_acumuladas.append(acumulado)
                
                # Elegir punto basado en probabilidades
                r = random.random()
                for i, prob_acum in enumerate(probabilidades_acumuladas):
                    if r <= prob_acum:
                        siguiente_centroide = X[i].copy()
                        break
                else:
                    siguiente_centroide = X[-1].copy()
            
            centroides.append(siguiente_centroide)
        
        return centroides
    
    def _asignar_clusters(self, X: List[List[float]]) -> List[int]:
        """Asigna cada punto al cluster más cercano"""
        etiquetas = []
        
        for punto in X:
            distancias = []
            for centroide in self.centroides:
                distancia = self.calculador_distancias.distancia_euclidiana(punto, centroide)
                distancias.append(distancia)
            
            # Asignar al cluster más cercano
            cluster_mas_cercano = distancias.index(min(distancias))
            etiquetas.append(cluster_mas_cercano)
        
        return etiquetas
    
    def _actualizar_centroides(self, X: List[List[float]], etiquetas: List[int]) -> List[List[float]]:
        """Actualiza los centroides como la media de los puntos asignados"""
        n_features = len(X[0])
        nuevos_centroides = []
        
        for cluster_id in range(self.n_clusters):
            # Obtener puntos asignados a este cluster
            puntos_cluster = [X[i] for i, etiqueta in enumerate(etiquetas) if etiqueta == cluster_id]
            
            if puntos_cluster:
                # Calcular centroide como promedio
                centroide = []
                for feature in range(n_features):
                    promedio = sum(punto[feature] for punto in puntos_cluster) / len(puntos_cluster)
                    centroide.append(promedio)
                nuevos_centroides.append(centroide)
            else:
                # Si no hay puntos asignados, mantener centroide actual
                nuevos_centroides.append(self.centroides[cluster_id].copy())
        
        return nuevos_centroides
    
    def _calcular_inercia(self, X: List[List[float]], etiquetas: List[int], 
                         centroides: List[List[float]]) -> float:
        """Calcula la inercia (suma de distancias cuadráticas a centroides)"""
        inercia = 0.0
        
        for i, punto in enumerate(X):
            cluster_id = etiquetas[i]
            centroide = centroides[cluster_id]
            distancia = self.calculador_distancias.distancia_euclidiana(punto, centroide)
            inercia += distancia ** 2
        
        return inercia
    
    def _calcular_cambio_centroides(self, centroides_viejos: List[List[float]], 
                                   centroides_nuevos: List[List[float]]) -> float:
        """Calcula el cambio total en centroides"""
        cambio_total = 0.0
        
        for i in range(len(centroides_viejos)):
            distancia = self.calculador_distancias.distancia_euclidiana(
                centroides_viejos[i], centroides_nuevos[i]
            )
            cambio_total += distancia
        
        return cambio_total
    
    def _copiar_centroides(self, centroides: List[List[float]]) -> List[List[float]]:
        """Crea una copia profunda de los centroides"""
        return [centroide.copy() for centroide in centroides]
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[int, List[int]]:
        """
        Predice el cluster para nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Etiqueta de cluster o lista de etiquetas
        """
        if self.centroides is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        etiquetas = []
        for punto in X:
            distancias = []
            for centroide in self.centroides:
                distancia = self.calculador_distancias.distancia_euclidiana(punto, centroide)
                distancias.append(distancia)
            
            cluster_mas_cercano = distancias.index(min(distancias))
            etiquetas.append(cluster_mas_cercano)
        
        # Retornar etiqueta única si solo se predijo un punto
        return etiquetas[0] if len(X) == 1 else etiquetas
    
    def obtener_centroides(self) -> List[List[float]]:
        """Retorna los centroides finales"""
        if self.centroides is None:
            raise ValueError("El modelo debe ser entrenado primero")
        return self._copiar_centroides(self.centroides)
    
    def obtener_inercia(self) -> float:
        """Retorna la inercia final"""
        if self.inercia is None:
            raise ValueError("El modelo debe ser entrenado primero")
        return self.inercia
    
    def obtener_historial_convergencia(self) -> HistorialConvergencia:
        """Retorna el historial de convergencia"""
        if self.historial is None:
            raise ValueError("El modelo debe ser entrenado primero")
        return self.historial
    
    def calcular_silhouette_score(self, X: List[List[float]]) -> float:
        """Calcula el Silhouette Score para evaluar la calidad del clustering"""
        if self.etiquetas is None:
            raise ValueError("El modelo debe ser entrenado primero")
        
        n_muestras = len(X)
        silhouette_scores = []
        
        for i in range(n_muestras):
            punto_i = X[i]
            cluster_i = self.etiquetas[i]
            
            # Calcular distancia promedio intra-cluster (a)
            puntos_mismo_cluster = [j for j, etiqueta in enumerate(self.etiquetas) if etiqueta == cluster_i and j != i]
            
            if puntos_mismo_cluster:
                distancias_intra = [
                    self.calculador_distancias.distancia_euclidiana(punto_i, X[j]) 
                    for j in puntos_mismo_cluster
                ]
                a = sum(distancias_intra) / len(distancias_intra)
            else:
                a = 0.0
            
            # Calcular distancia promedio mínima inter-cluster (b)
            distancias_inter_cluster = []
            
            for cluster_j in range(self.n_clusters):
                if cluster_j != cluster_i:
                    puntos_otro_cluster = [j for j, etiqueta in enumerate(self.etiquetas) if etiqueta == cluster_j]
                    
                    if puntos_otro_cluster:
                        distancias_a_cluster_j = [
                            self.calculador_distancias.distancia_euclidiana(punto_i, X[j]) 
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
    
    def ajustar_predecir(self, X: List[List[float]]) -> List[int]:
        """Conveniencia: ajustar modelo y predecir en un solo paso"""
        self.ajustar(X)
        return self.etiquetas.copy()

# Clase auxiliar para comparar diferentes configuraciones
class ComparadorKMeans:
    """Comparador para diferentes configuraciones de K-Means"""
    
    def __init__(self, random_state: Optional[int] = None):
        """
        Inicializa el comparador
        
        Args:
            random_state: Semilla para reproducibilidad
        """
        self.random_state = random_state
    
    def comparar_inicializaciones(self, X: List[List[float]], n_clusters: int, 
                                 n_experimentos: int = 5) -> Dict[str, Any]:
        """Compara diferentes métodos de inicialización"""
        metodos = [MetodoInicializacion.ALEATORIO, MetodoInicializacion.KMEANS_PLUS_PLUS]
        resultados = {}
        
        for metodo in metodos:
            inercias = []
            tiempos_convergencia = []
            silhouette_scores = []
            
            for experimento in range(n_experimentos):
                # Entrenar modelo
                kmeans = ClasificadorKMeans(
                    n_clusters=n_clusters,
                    metodo_inicializacion=metodo,
                    random_state=self.random_state + experimento if self.random_state else None
                )
                
                kmeans.ajustar(X)
                
                # Recopilar métricas
                inercias.append(kmeans.obtener_inercia())
                tiempos_convergencia.append(kmeans.historial.iteraciones)
                silhouette_scores.append(kmeans.calcular_silhouette_score(X))
            
            # Estadísticas del método
            resultados[metodo.value] = {
                'inercia_promedio': sum(inercias) / len(inercias),
                'inercia_min': min(inercias),
                'inercia_max': max(inercias),
                'iteraciones_promedio': sum(tiempos_convergencia) / len(tiempos_convergencia),
                'silhouette_promedio': sum(silhouette_scores) / len(silhouette_scores),
                'experimentos': n_experimentos
            }
        
        return resultados
    
    def buscar_k_optimo(self, X: List[List[float]], k_range: range, 
                       metrica: str = "inercia") -> Dict[int, float]:
        """Busca el K óptimo usando diferentes métricas"""
        resultados = {}
        
        for k in k_range:
            kmeans = ClasificadorKMeans(
                n_clusters=k,
                metodo_inicializacion=MetodoInicializacion.KMEANS_PLUS_PLUS,
                random_state=self.random_state
            )
            
            kmeans.ajustar(X)
            
            if metrica == "inercia":
                resultados[k] = kmeans.obtener_inercia()
            elif metrica == "silhouette":
                resultados[k] = kmeans.calcular_silhouette_score(X)
            else:
                raise ValueError(f"Métrica no soportada: {metrica}")
        
        return resultados

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLUSTERING K-MEANS ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. GENERANDO DATOS SINTÉTICOS")
    print("-" * 40)
    
    from fundamentos_clustering import GeneradorDatosClustering
    
    generador = GeneradorDatosClustering(random_state=42)
    X, y_true = generador.generar_clusters_esfericos(n_muestras=300, n_clusters=4, ruido=0.8)
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    print(f"Clusters verdaderos: {len(set(y_true))}")
    
    # 2. ENTRENAR K-MEANS
    print(f"\n2. ENTRENANDO K-MEANS")
    print("-" * 40)
    
    kmeans = ClasificadorKMeans(
        n_clusters=4,
        max_iteraciones=100,
        metodo_inicializacion=MetodoInicializacion.KMEANS_PLUS_PLUS,
        random_state=42
    )
    
    etiquetas_predichas = kmeans.ajustar_predecir(X)
    
    print(f"Inercia final: {kmeans.obtener_inercia():.4f}")
    print(f"Iteraciones para convergencia: {kmeans.historial.iteraciones}")
    print(f"Converged: {kmeans.historial.convergio}")
    
    # 3. EVALUAR CLUSTERING
    print(f"\n3. EVALUANDO CLUSTERING")
    print("-" * 40)
    
    silhouette = kmeans.calcular_silhouette_score(X)
    print(f"Silhouette Score: {silhouette:.4f}")
    
    # Mostrar centroides
    centroides = kmeans.obtener_centroides()
    print(f"\nCentroides finales:")
    for i, centroide in enumerate(centroides):
        print(f"  Cluster {i}: [{centroide[0]:.3f}, {centroide[1]:.3f}]")
    
    # 4. COMPARAR INICIALIZACIONES
    print(f"\n4. COMPARANDO INICIALIZACIONES")
    print("-" * 40)
    
    comparador = ComparadorKMeans(random_state=42)
    comparacion = comparador.comparar_inicializaciones(X, n_clusters=4, n_experimentos=3)
    
    for metodo, stats in comparacion.items():
        print(f"\n{metodo.upper()}:")
        print(f"  Inercia promedio: {stats['inercia_promedio']:.4f}")
        print(f"  Silhouette promedio: {stats['silhouette_promedio']:.4f}")
        print(f"  Iteraciones promedio: {stats['iteraciones_promedio']:.1f}")
    
    # 5. BUSCAR K ÓPTIMO
    print(f"\n5. BUSCANDO K ÓPTIMO")
    print("-" * 40)
    
    k_inercias = comparador.buscar_k_optimo(X, range(2, 8), "inercia")
    k_silhouettes = comparador.buscar_k_optimo(X, range(2, 8), "silhouette")
    
    print("K vs Inercia:")
    for k, inercia in k_inercias.items():
        print(f"  K={k}: {inercia:.4f}")
    
    print("\nK vs Silhouette:")
    for k, silhouette in k_silhouettes.items():
        print(f"  K={k}: {silhouette:.4f}")
    
    # 6. PREDICCIÓN EN NUEVOS PUNTOS
    print(f"\n6. PREDICCIÓN EN NUEVOS PUNTOS")
    print("-" * 40)
    
    puntos_nuevos = [[1.0, 1.0], [5.0, 5.0], [10.0, 10.0]]
    etiquetas_nuevas = kmeans.predecir(puntos_nuevos)
    
    print("Predicciones para nuevos puntos:")
    for punto, etiqueta in zip(puntos_nuevos, etiquetas_nuevas):
        print(f"  Punto {punto} -> Cluster {etiqueta}")
    
    print("\n=== K-MEANS COMPLETADO ===")

