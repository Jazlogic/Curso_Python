# Fundamentos del Clustering
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa los conceptos fundamentales del clustering, incluyendo:
- Tipos de clustering y sus características
- Conceptos básicos del agrupamiento
- Métricas de distancia para clustering
- Generación de datos sintéticos para clustering
- Validación y evaluación básica
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class TipoClustering(Enum):
    """Tipos principales de algoritmos de clustering"""
    PARTITIVO = "partitivo"          # K-Means, K-Medoids
    JERARQUICO = "jerarquico"        # Agglomerative, Divisive
    DENSIDAD = "densidad"            # DBSCAN, OPTICS
    DISTRIBUCION = "distribucion"    # EM, Mixture Models
    ESPECTRAL = "espectral"          # Spectral Clustering

class MetricaDistancia(Enum):
    """Métricas de distancia para clustering"""
    EUCLIDIANA = "euclidiana"
    MANHATTAN = "manhattan"
    COSENO = "coseno"
    MINKOWSKI = "minkowski"
    HAMMING = "hamming"

@dataclass
class ParametrosClustering:
    """Parámetros generales para algoritmos de clustering"""
    n_clusters: Optional[int]
    metrica_distancia: MetricaDistancia
    random_state: Optional[int]
    max_iteraciones: int
    tolerancia: float

@dataclass
class ResultadoClustering:
    """Resultado de un algoritmo de clustering"""
    etiquetas: List[int]
    centros: Optional[List[List[float]]]
    inercia: Optional[float]
    n_clusters: int
    n_iteraciones: int
    convergio: bool
    silhouette_score: Optional[float]

class CalculadorDistancias:
    """Calculador de diferentes métricas de distancia"""
    
    def __init__(self):
        """Inicializa el calculador de distancias"""
        pass
    
    def distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia euclidiana entre dos puntos"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        suma_cuadrados = sum((x1 - x2) ** 2 for x1, x2 in zip(punto1, punto2))
        return math.sqrt(suma_cuadrados)
    
    def distancia_manhattan(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia Manhattan entre dos puntos"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        return sum(abs(x1 - x2) for x1, x2 in zip(punto1, punto2))
    
    def distancia_coseno(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia coseno entre dos puntos (1 - similitud coseno)"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        # Producto punto
        producto_punto = sum(x1 * x2 for x1, x2 in zip(punto1, punto2))
        
        # Normas
        norma1 = math.sqrt(sum(x ** 2 for x in punto1))
        norma2 = math.sqrt(sum(x ** 2 for x in punto2))
        
        if norma1 == 0 or norma2 == 0:
            return 1.0  # Máxima distancia si algún vector es cero
        
        # Similitud coseno
        similitud = producto_punto / (norma1 * norma2)
        
        # Distancia coseno (1 - similitud)
        return 1.0 - similitud
    
    def distancia_minkowski(self, punto1: List[float], punto2: List[float], p: float = 2) -> float:
        """Calcula la distancia Minkowski entre dos puntos"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        if p <= 0:
            raise ValueError("p debe ser mayor que 0")
        
        suma_potencias = sum(abs(x1 - x2) ** p for x1, x2 in zip(punto1, punto2))
        return suma_potencias ** (1.0 / p)
    
    def calcular_distancia(self, punto1: List[float], punto2: List[float], 
                          metrica: MetricaDistancia, **kwargs) -> float:
        """Calcula la distancia según la métrica especificada"""
        if metrica == MetricaDistancia.EUCLIDIANA:
            return self.distancia_euclidiana(punto1, punto2)
        elif metrica == MetricaDistancia.MANHATTAN:
            return self.distancia_manhattan(punto1, punto2)
        elif metrica == MetricaDistancia.COSENO:
            return self.distancia_coseno(punto1, punto2)
        elif metrica == MetricaDistancia.MINKOWSKI:
            p = kwargs.get('p', 2)
            return self.distancia_minkowski(punto1, punto2, p)
        else:
            raise ValueError(f"Métrica de distancia no soportada: {metrica}")

class GeneradorDatosClustering:
    """Generador de datos sintéticos para clustering"""
    
    def __init__(self, random_state: Optional[int] = None):
        """
        Inicializa el generador de datos
        
        Args:
            random_state: Semilla para reproducibilidad
        """
        self.random_state = random_state
        if random_state is not None:
            random.seed(random_state)
    
    def generar_clusters_esfericos(self, n_muestras: int = 300, n_clusters: int = 3, 
                                  n_features: int = 2, ruido: float = 0.1) -> Tuple[List[List[float]], List[int]]:
        """
        Genera clusters esféricos bien separados
        
        Args:
            n_muestras: Número total de muestras
            n_clusters: Número de clusters
            n_features: Número de features
            ruido: Nivel de ruido a añadir
            
        Returns:
            Tupla con features y etiquetas verdaderas
        """
        X = []
        y = []
        
        muestras_por_cluster = n_muestras // n_clusters
        
        # Generar centros de clusters distribuidos
        centros = []
        for i in range(n_clusters):
            centro = []
            for j in range(n_features):
                # Distribuir centros en una grilla
                coord = (i % int(math.sqrt(n_clusters)) + 1) * 3.0
                if j == 1 and n_features > 1:
                    coord = (i // int(math.sqrt(n_clusters)) + 1) * 3.0
                centro.append(coord)
            centros.append(centro)
        
        # Generar puntos alrededor de cada centro
        for cluster_id in range(n_clusters):
            centro = centros[cluster_id]
            
            for _ in range(muestras_por_cluster):
                punto = []
                for j in range(n_features):
                    # Distribución normal alrededor del centro
                    valor = random.gauss(centro[j], ruido)
                    punto.append(valor)
                
                X.append(punto)
                y.append(cluster_id)
        
        return X, y
    
    def generar_clusters_circulos(self, n_muestras: int = 200, ruido: float = 0.1) -> Tuple[List[List[float]], List[int]]:
        """
        Genera clusters en forma de círculos concéntricos
        
        Args:
            n_muestras: Número total de muestras
            ruido: Nivel de ruido a añadir
            
        Returns:
            Tupla con features y etiquetas verdaderas
        """
        X = []
        y = []
        
        muestras_por_cluster = n_muestras // 2
        
        # Cluster interior (círculo pequeño)
        for _ in range(muestras_por_cluster):
            angulo = random.uniform(0, 2 * math.pi)
            radio = random.uniform(0.5, 1.0)
            
            x = radio * math.cos(angulo) + random.gauss(0, ruido)
            y_coord = radio * math.sin(angulo) + random.gauss(0, ruido)
            
            X.append([x, y_coord])
            y.append(0)
        
        # Cluster exterior (anillo)
        for _ in range(muestras_por_cluster):
            angulo = random.uniform(0, 2 * math.pi)
            radio = random.uniform(2.5, 3.5)
            
            x = radio * math.cos(angulo) + random.gauss(0, ruido)
            y_coord = radio * math.sin(angulo) + random.gauss(0, ruido)
            
            X.append([x, y_coord])
            y.append(1)
        
        return X, y
    
    def generar_clusters_elongados(self, n_muestras: int = 200, ruido: float = 0.2) -> Tuple[List[List[float]], List[int]]:
        """
        Genera clusters elongados (forma elíptica)
        
        Args:
            n_muestras: Número total de muestras
            ruido: Nivel de ruido a añadir
            
        Returns:
            Tupla con features y etiquetas verdaderas
        """
        X = []
        y = []
        
        muestras_por_cluster = n_muestras // 2
        
        # Cluster 1: elongado horizontalmente
        for _ in range(muestras_por_cluster):
            x = random.gauss(0, 2.0) + random.gauss(0, ruido)
            y_coord = random.gauss(0, 0.5) + random.gauss(0, ruido)
            
            X.append([x, y_coord])
            y.append(0)
        
        # Cluster 2: elongado verticalmente, desplazado
        for _ in range(muestras_por_cluster):
            x = random.gauss(4, 0.5) + random.gauss(0, ruido)
            y_coord = random.gauss(0, 2.0) + random.gauss(0, ruido)
            
            X.append([x, y_coord])
            y.append(1)
        
        return X, y

class PreparadorDatosClustering:
    """Preparador de datos específico para clustering"""
    
    def __init__(self):
        """Inicializa el preparador de datos"""
        pass
    
    def normalizar_min_max(self, X: List[List[float]]) -> List[List[float]]:
        """Normaliza los datos al rango [0, 1]"""
        if not X:
            return X
        
        n_features = len(X[0])
        
        # Encontrar min y max de cada feature
        mins = [float('inf')] * n_features
        maxs = [float('-inf')] * n_features
        
        for punto in X:
            for i, valor in enumerate(punto):
                mins[i] = min(mins[i], valor)
                maxs[i] = max(maxs[i], valor)
        
        # Normalizar
        X_normalizado = []
        for punto in X:
            punto_normalizado = []
            for i, valor in enumerate(punto):
                if maxs[i] - mins[i] == 0:
                    punto_normalizado.append(0.0)
                else:
                    valor_norm = (valor - mins[i]) / (maxs[i] - mins[i])
                    punto_normalizado.append(valor_norm)
            X_normalizado.append(punto_normalizado)
        
        return X_normalizado
    
    def estandarizar(self, X: List[List[float]]) -> List[List[float]]:
        """Estandariza los datos (media=0, std=1)"""
        if not X:
            return X
        
        n_features = len(X[0])
        n_muestras = len(X)
        
        # Calcular medias
        medias = [0.0] * n_features
        for punto in X:
            for i, valor in enumerate(punto):
                medias[i] += valor
        medias = [media / n_muestras for media in medias]
        
        # Calcular desviaciones estándar
        varianzas = [0.0] * n_features
        for punto in X:
            for i, valor in enumerate(punto):
                varianzas[i] += (valor - medias[i]) ** 2
        varianzas = [var / n_muestras for var in varianzas]
        desv_std = [math.sqrt(var) for var in varianzas]
        
        # Estandarizar
        X_estandarizado = []
        for punto in X:
            punto_estandarizado = []
            for i, valor in enumerate(punto):
                if desv_std[i] == 0:
                    punto_estandarizado.append(0.0)
                else:
                    valor_std = (valor - medias[i]) / desv_std[i]
                    punto_estandarizado.append(valor_std)
            X_estandarizado.append(punto_estandarizado)
        
        return X_estandarizado
    
    def detectar_outliers_iqr(self, X: List[List[float]], factor: float = 1.5) -> List[bool]:
        """Detecta outliers usando el método IQR"""
        if not X:
            return []
        
        n_features = len(X[0])
        n_muestras = len(X)
        
        es_outlier = [False] * n_muestras
        
        for feature in range(n_features):
            # Extraer valores de la feature
            valores = [punto[feature] for punto in X]
            valores_ordenados = sorted(valores)
            
            # Calcular cuartiles
            q1_idx = n_muestras // 4
            q3_idx = 3 * n_muestras // 4
            
            q1 = valores_ordenados[q1_idx]
            q3 = valores_ordenados[q3_idx]
            iqr = q3 - q1
            
            # Límites para outliers
            limite_inferior = q1 - factor * iqr
            limite_superior = q3 + factor * iqr
            
            # Marcar outliers
            for i, punto in enumerate(X):
                if punto[feature] < limite_inferior or punto[feature] > limite_superior:
                    es_outlier[i] = True
        
        return es_outlier

class ConceptosClustering:
    """Conceptos y definiciones fundamentales del clustering"""
    
    def __init__(self):
        """Inicializa los conceptos de clustering"""
        pass
    
    def explicar_tipos_clustering(self) -> Dict[str, str]:
        """Explica los diferentes tipos de clustering"""
        return {
            "Clustering Partitivo": 
                "Divide los datos en k clusters mutuamente excluyentes. "
                "Cada punto pertenece exactamente a un cluster. "
                "Ejemplos: K-Means, K-Medoids.",
            
            "Clustering Jerárquico": 
                "Crea una jerarquía de clusters que puede representarse como un árbol. "
                "Puede ser aglomerativo (bottom-up) o divisivo (top-down). "
                "Ejemplos: Agglomerative Clustering, Divisive Clustering.",
            
            "Clustering por Densidad": 
                "Encuentra clusters basándose en la densidad de puntos. "
                "Puede encontrar clusters de forma arbitraria y manejar ruido. "
                "Ejemplos: DBSCAN, OPTICS.",
            
            "Clustering por Distribución": 
                "Asume que los datos provienen de una mezcla de distribuciones. "
                "Cada cluster corresponde a una distribución. "
                "Ejemplos: Gaussian Mixture Models, EM Algorithm.",
            
            "Clustering Espectral": 
                "Utiliza los eigenvalues de una matriz de similaridad. "
                "Efectivo para clusters no convexos. "
                "Ejemplos: Spectral Clustering, Normalized Cuts."
        }
    
    def explicar_aplicaciones(self) -> Dict[str, List[str]]:
        """Explica las aplicaciones principales del clustering"""
        return {
            "Marketing y Negocio": [
                "Segmentación de clientes",
                "Análisis de comportamiento de compra",
                "Recomendación de productos",
                "Análisis de mercado"
            ],
            "Bioinformática": [
                "Agrupamiento de genes",
                "Clasificación de proteínas",
                "Análisis de secuencias de ADN",
                "Descubrimiento de patrones evolutivos"
            ],
            "Visión Computacional": [
                "Segmentación de imágenes",
                "Reconocimiento de objetos",
                "Compresión de imágenes",
                "Análisis de texturas"
            ],
            "Análisis de Datos": [
                "Exploración de datos",
                "Detección de anomalías",
                "Reducción de dimensionalidad",
                "Preprocesamiento de datos"
            ]
        }
    
    def explicar_desafios(self) -> List[str]:
        """Explica los principales desafíos del clustering"""
        return [
            "Selección del número correcto de clusters",
            "Manejo de datos de alta dimensionalidad (maldición de dimensionalidad)",
            "Sensibilidad a outliers y ruido",
            "Escalabilidad para grandes volúmenes de datos",
            "Interpretación y validación de resultados",
            "Selección de métricas de distancia apropiadas",
            "Manejo de clusters de diferentes formas y densidades",
            "Evaluación sin etiquetas verdaderas (aprendizaje no supervisado)"
        ]

# Ejemplo de uso
if __name__ == "__main__":
    print("=== FUNDAMENTOS DEL CLUSTERING ===\n")
    
    # 1. EXPLICAR CONCEPTOS
    print("1. CONCEPTOS FUNDAMENTALES")
    print("-" * 40)
    
    conceptos = ConceptosClustering()
    
    tipos = conceptos.explicar_tipos_clustering()
    print("Tipos de Clustering:")
    for tipo, explicacion in tipos.items():
        print(f"\n• {tipo}:")
        print(f"  {explicacion}")
    
    # 2. GENERAR DATOS SINTÉTICOS
    print(f"\n2. GENERACIÓN DE DATOS SINTÉTICOS")
    print("-" * 40)
    
    generador = GeneradorDatosClustering(random_state=42)
    
    # Clusters esféricos
    X_esf, y_esf = generador.generar_clusters_esfericos(n_muestras=150, n_clusters=3)
    print(f"Clusters esféricos: {len(X_esf)} muestras, {len(X_esf[0])} features")
    
    # Clusters en círculos
    X_circ, y_circ = generador.generar_clusters_circulos(n_muestras=100)
    print(f"Clusters circulares: {len(X_circ)} muestras, {len(X_circ[0])} features")
    
    # Clusters elongados
    X_elong, y_elong = generador.generar_clusters_elongados(n_muestras=100)
    print(f"Clusters elongados: {len(X_elong)} muestras, {len(X_elong[0])} features")
    
    # 3. CALCULAR DISTANCIAS
    print(f"\n3. CÁLCULO DE DISTANCIAS")
    print("-" * 40)
    
    calculador = CalculadorDistancias()
    
    punto1 = [1.0, 2.0]
    punto2 = [4.0, 6.0]
    
    dist_eucl = calculador.distancia_euclidiana(punto1, punto2)
    dist_manh = calculador.distancia_manhattan(punto1, punto2)
    dist_cos = calculador.distancia_coseno(punto1, punto2)
    
    print(f"Punto 1: {punto1}")
    print(f"Punto 2: {punto2}")
    print(f"Distancia Euclidiana: {dist_eucl:.4f}")
    print(f"Distancia Manhattan: {dist_manh:.4f}")
    print(f"Distancia Coseno: {dist_cos:.4f}")
    
    # 4. PREPARAR DATOS
    print(f"\n4. PREPARACIÓN DE DATOS")
    print("-" * 40)
    
    preparador = PreparadorDatosClustering()
    
    # Usar datos esféricos como ejemplo
    X_muestra = X_esf[:10]  # Primeros 10 puntos
    
    print("Datos originales (primeros 5 puntos):")
    for i, punto in enumerate(X_muestra[:5]):
        print(f"  Punto {i+1}: [{punto[0]:.3f}, {punto[1]:.3f}]")
    
    # Normalizar
    X_norm = preparador.normalizar_min_max(X_muestra)
    print("\nDatos normalizados (primeros 5 puntos):")
    for i, punto in enumerate(X_norm[:5]):
        print(f"  Punto {i+1}: [{punto[0]:.3f}, {punto[1]:.3f}]")
    
    # Estandarizar
    X_std = preparador.estandarizar(X_muestra)
    print("\nDatos estandarizados (primeros 5 puntos):")
    for i, punto in enumerate(X_std[:5]):
        print(f"  Punto {i+1}: [{punto[0]:.3f}, {punto[1]:.3f}]")
    
    # 5. DETECTAR OUTLIERS
    print(f"\n5. DETECCIÓN DE OUTLIERS")
    print("-" * 40)
    
    outliers = preparador.detectar_outliers_iqr(X_muestra)
    n_outliers = sum(outliers)
    
    print(f"Outliers detectados: {n_outliers} de {len(X_muestra)} puntos")
    if n_outliers > 0:
        print("Índices de outliers:", [i for i, es_outlier in enumerate(outliers) if es_outlier])
    
    # 6. APLICACIONES
    print(f"\n6. APLICACIONES DEL CLUSTERING")
    print("-" * 40)
    
    aplicaciones = conceptos.explicar_aplicaciones()
    for area, usos in aplicaciones.items():
        print(f"\n• {area}:")
        for uso in usos:
            print(f"  - {uso}")
    
    print("\n=== FUNDAMENTOS COMPLETADOS ===")

