# Técnicas de Visualización
# Clase 7: Reducción de Dimensionalidad
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de visualización desde cero:
- t-SNE (t-Distributed Stochastic Neighbor Embedding)
- UMAP (Uniform Manifold Approximation and Projection)
- MDS (Multidimensional Scaling)
- Comparación de técnicas
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class TipoVisualizacion(Enum):
    """Tipos de técnicas de visualización"""
    TSNE = "tsne"
    UMAP = "umap"
    MDS = "mds"

@dataclass
class ResultadoVisualizacion:
    """Resultado de la visualización"""
    datos_proyectados: List[List[float]]
    tiempo_ejecucion: float
    metodo_utilizado: str
    parametros: Dict[str, Any]
    metricas_calidad: Dict[str, float]

class TSNE:
    """Implementación de t-SNE desde cero"""
    
    def __init__(self, n_componentes: int = 2, perplexity: float = 30.0, 
                 learning_rate: float = 200.0, n_iteraciones: int = 1000):
        """
        Inicializa t-SNE
        
        Args:
            n_componentes: Número de dimensiones de salida
            perplexity: Perplejidad (número efectivo de vecinos)
            learning_rate: Tasa de aprendizaje
            n_iteraciones: Número de iteraciones
        """
        self.n_componentes = n_componentes
        self.perplexity = perplexity
        self.learning_rate = learning_rate
        self.n_iteraciones = n_iteraciones
    
    def ajustar_transformar(self, X: List[List[float]]) -> ResultadoVisualizacion:
        """Ajusta y transforma los datos usando t-SNE"""
        inicio = time.time()
        
        # 1. Calcular matriz de similitud en espacio original
        P = self._calcular_similitud_original(X)
        
        # 2. Inicializar proyección aleatoria
        Y = self._inicializar_proyeccion(len(X))
        
        # 3. Optimizar iterativamente
        for iteracion in range(self.n_iteraciones):
            # Calcular similitud en espacio de baja dimensión
            Q = self._calcular_similitud_proyeccion(Y)
            
            # Calcular gradientes
            gradientes = self._calcular_gradientes(P, Q, Y)
            
            # Actualizar proyección
            Y = self._actualizar_proyeccion(Y, gradientes, iteracion)
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoVisualizacion(
            datos_proyectados=Y,
            tiempo_ejecucion=tiempo_ejecucion,
            metodo_utilizado="tsne",
            parametros={
                'perplexity': self.perplexity,
                'learning_rate': self.learning_rate,
                'n_iteraciones': self.n_iteraciones
            },
            metricas_calidad={}
        )
    
    def _calcular_similitud_original(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula matriz de similitud en espacio original"""
        n_muestras = len(X)
        P = [[0.0 for _ in range(n_muestras)] for _ in range(n_muestras)]
        
        # Calcular distancias euclidianas
        for i in range(n_muestras):
            for j in range(i + 1, n_muestras):
                distancia = self._distancia_euclidiana(X[i], X[j])
                # Convertir distancia a similitud usando kernel gaussiano
                similitud = math.exp(-distancia / (2 * self.perplexity ** 2))
                P[i][j] = similitud
                P[j][i] = similitud
        
        # Normalizar
        suma_total = sum(sum(fila) for fila in P)
        if suma_total > 0:
            for i in range(n_muestras):
                for j in range(n_muestras):
                    P[i][j] /= suma_total
        
        return P
    
    def _calcular_similitud_proyeccion(self, Y: List[List[float]]) -> List[List[float]]:
        """Calcula matriz de similitud en espacio de proyección"""
        n_muestras = len(Y)
        Q = [[0.0 for _ in range(n_muestras)] for _ in range(n_muestras)]
        
        # Calcular similitud usando distribución t-Student
        for i in range(n_muestras):
            for j in range(i + 1, n_muestras):
                distancia = self._distancia_euclidiana(Y[i], Y[j])
                similitud = 1 / (1 + distancia ** 2)
                Q[i][j] = similitud
                Q[j][i] = similitud
        
        # Normalizar
        suma_total = sum(sum(fila) for fila in Q)
        if suma_total > 0:
            for i in range(n_muestras):
                for j in range(n_muestras):
                    Q[i][j] /= suma_total
        
        return Q
    
    def _calcular_gradientes(self, P: List[List[float]], Q: List[List[float]], 
                            Y: List[List[float]]) -> List[List[float]]:
        """Calcula gradientes para optimización"""
        n_muestras = len(Y)
        gradientes = [[0.0 for _ in range(self.n_componentes)] for _ in range(n_muestras)]
        
        for i in range(n_muestras):
            for j in range(n_muestras):
                if i != j:
                    # Calcular gradiente para cada componente
                    for d in range(self.n_componentes):
                        factor = 4 * (P[i][j] - Q[i][j]) * (Y[i][d] - Y[j][d])
                        gradientes[i][d] += factor
        
        return gradientes
    
    def _actualizar_proyeccion(self, Y: List[List[float]], gradientes: List[List[float]], 
                              iteracion: int) -> List[List[float]]:
        """Actualiza la proyección usando gradientes"""
        n_muestras = len(Y)
        
        # Aplicar gradientes con momentum
        for i in range(n_muestras):
            for d in range(self.n_componentes):
                Y[i][d] -= self.learning_rate * gradientes[i][d]
        
        return Y
    
    def _inicializar_proyeccion(self, n_muestras: int) -> List[List[float]]:
        """Inicializa proyección aleatoria"""
        random.seed(42)
        return [[random.uniform(-1, 1) for _ in range(self.n_componentes)] for _ in range(n_muestras)]
    
    def _distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula distancia euclidiana entre dos puntos"""
        return math.sqrt(sum((x1 - x2) ** 2 for x1, x2 in zip(punto1, punto2)))

class UMAP:
    """Implementación simplificada de UMAP"""
    
    def __init__(self, n_componentes: int = 2, n_vecinos: int = 15, 
                 min_dist: float = 0.1, n_iteraciones: int = 200):
        """
        Inicializa UMAP
        
        Args:
            n_componentes: Número de dimensiones de salida
            n_vecinos: Número de vecinos para construcción de grafo
            min_dist: Distancia mínima entre puntos
            n_iteraciones: Número de iteraciones
        """
        self.n_componentes = n_componentes
        self.n_vecinos = n_vecinos
        self.min_dist = min_dist
        self.n_iteraciones = n_iteraciones
    
    def ajustar_transformar(self, X: List[List[float]]) -> ResultadoVisualizacion:
        """Ajusta y transforma los datos usando UMAP"""
        inicio = time.time()
        
        # 1. Construir grafo de vecinos más cercanos
        grafo = self._construir_grafo_vecinos(X)
        
        # 2. Inicializar proyección aleatoria
        Y = self._inicializar_proyeccion(len(X))
        
        # 3. Optimizar iterativamente
        for iteracion in range(self.n_iteraciones):
            # Calcular atractores y repulsores
            atractores, repulsores = self._calcular_fuerzas(grafo, Y)
            
            # Actualizar proyección
            Y = self._actualizar_proyeccion(Y, atractores, repulsores, iteracion)
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoVisualizacion(
            datos_proyectados=Y,
            tiempo_ejecucion=tiempo_ejecucion,
            metodo_utilizado="umap",
            parametros={
                'n_vecinos': self.n_vecinos,
                'min_dist': self.min_dist,
                'n_iteraciones': self.n_iteraciones
            },
            metricas_calidad={}
        )
    
    def _construir_grafo_vecinos(self, X: List[List[float]]) -> Dict[int, List[int]]:
        """Construye grafo de vecinos más cercanos"""
        n_muestras = len(X)
        grafo = {}
        
        for i in range(n_muestras):
            # Calcular distancias a todos los demás puntos
            distancias = []
            for j in range(n_muestras):
                if i != j:
                    distancia = self._distancia_euclidiana(X[i], X[j])
                    distancias.append((distancia, j))
            
            # Ordenar por distancia y tomar n_vecinos más cercanos
            distancias.sort()
            vecinos = [j for _, j in distancias[:self.n_vecinos]]
            grafo[i] = vecinos
        
        return grafo
    
    def _calcular_fuerzas(self, grafo: Dict[int, List[int]], Y: List[List[float]]) -> Tuple[List[List[float]], List[List[float]]]:
        """Calcula fuerzas atractivas y repulsivas"""
        n_muestras = len(Y)
        atractores = [[0.0 for _ in range(self.n_componentes)] for _ in range(n_muestras)]
        repulsores = [[0.0 for _ in range(self.n_componentes)] for _ in range(n_muestras)]
        
        for i in range(n_muestras):
            # Fuerzas atractivas con vecinos
            for j in grafo.get(i, []):
                for d in range(self.n_componentes):
                    fuerza = Y[j][d] - Y[i][d]
                    atractores[i][d] += fuerza
            
            # Fuerzas repulsivas con puntos alejados (simplificado)
            for j in range(n_muestras):
                if j != i and j not in grafo.get(i, []):
                    distancia = self._distancia_euclidiana(Y[i], Y[j])
                    if distancia < self.min_dist:
                        for d in range(self.n_componentes):
                            fuerza = (Y[i][d] - Y[j][d]) / (distancia + 1e-8)
                            repulsores[i][d] += fuerza
        
        return atractores, repulsores
    
    def _actualizar_proyeccion(self, Y: List[List[float]], atractores: List[List[float]], 
                              repulsores: List[List[float]], iteracion: int) -> List[List[float]]:
        """Actualiza la proyección usando fuerzas"""
        n_muestras = len(Y)
        learning_rate = 0.1 * (1 - iteracion / self.n_iteraciones)
        
        for i in range(n_muestras):
            for d in range(self.n_componentes):
                # Combinar fuerzas atractivas y repulsivas
                fuerza_total = atractores[i][d] + 0.1 * repulsores[i][d]
                Y[i][d] += learning_rate * fuerza_total
        
        return Y
    
    def _inicializar_proyeccion(self, n_muestras: int) -> List[List[float]]:
        """Inicializa proyección aleatoria"""
        random.seed(42)
        return [[random.uniform(-1, 1) for _ in range(self.n_componentes)] for _ in range(n_muestras)]
    
    def _distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula distancia euclidiana entre dos puntos"""
        return math.sqrt(sum((x1 - x2) ** 2 for x1, x2 in zip(punto1, punto2)))

class MDS:
    """Implementación de MDS (Multidimensional Scaling)"""
    
    def __init__(self, n_componentes: int = 2, metric: bool = True):
        """
        Inicializa MDS
        
        Args:
            n_componentes: Número de dimensiones de salida
            metric: Si usar MDS métrico o no métrico
        """
        self.n_componentes = n_componentes
        self.metric = metric
    
    def ajustar_transformar(self, X: List[List[float]]) -> ResultadoVisualizacion:
        """Ajusta y transforma los datos usando MDS"""
        inicio = time.time()
        
        # 1. Calcular matriz de distancias
        matriz_distancias = self._calcular_matriz_distancias(X)
        
        # 2. Aplicar MDS
        if self.metric:
            Y = self._mds_metrico(matriz_distancias)
        else:
            Y = self._mds_no_metrico(matriz_distancias)
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoVisualizacion(
            datos_proyectados=Y,
            tiempo_ejecucion=tiempo_ejecucion,
            metodo_utilizado="mds",
            parametros={'metric': self.metric},
            metricas_calidad={}
        )
    
    def _calcular_matriz_distancias(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula matriz de distancias euclidianas"""
        n_muestras = len(X)
        matriz_distancias = [[0.0 for _ in range(n_muestras)] for _ in range(n_muestras)]
        
        for i in range(n_muestras):
            for j in range(i + 1, n_muestras):
                distancia = self._distancia_euclidiana(X[i], X[j])
                matriz_distancias[i][j] = distancia
                matriz_distancias[j][i] = distancia
        
        return matriz_distancias
    
    def _mds_metrico(self, matriz_distancias: List[List[float]]) -> List[List[float]]:
        """Implementa MDS métrico usando eigenvalores"""
        n_muestras = len(matriz_distancias)
        
        # 1. Convertir distancias a productos internos
        matriz_B = self._distancias_a_productos_internos(matriz_distancias)
        
        # 2. Descomposición en eigenvalores
        eigenvalores, eigenvectores = self._descomposicion_eigen_simple(matriz_B)
        
        # 3. Proyección usando eigenvectores principales
        Y = []
        for i in range(n_muestras):
            proyeccion = []
            for d in range(self.n_componentes):
                if d < len(eigenvalores) and eigenvalores[d] > 0:
                    valor = eigenvectores[i][d] * math.sqrt(eigenvalores[d])
                else:
                    valor = 0.0
                proyeccion.append(valor)
            Y.append(proyeccion)
        
        return Y
    
    def _mds_no_metrico(self, matriz_distancias: List[List[float]]) -> List[List[float]]:
        """Implementa MDS no métrico simplificado"""
        # Para simplificar, usamos MDS métrico
        return self._mds_metrico(matriz_distancias)
    
    def _distancias_a_productos_internos(self, matriz_distancias: List[List[float]]) -> List[List[float]]:
        """Convierte matriz de distancias a matriz de productos internos"""
        n_muestras = len(matriz_distancias)
        
        # 1. Centrar matriz de distancias
        matriz_centrada = [[0.0 for _ in range(n_muestras)] for _ in range(n_muestras)]
        
        # Calcular medias por fila y columna
        medias_fila = [sum(matriz_distancias[i]) / n_muestras for i in range(n_muestras)]
        media_total = sum(medias_fila) / n_muestras
        
        # Centrar
        for i in range(n_muestras):
            for j in range(n_muestras):
                matriz_centrada[i][j] = matriz_distancias[i][j] - medias_fila[i] - medias_fila[j] + media_total
        
        # 2. Convertir a productos internos
        matriz_B = [[-0.5 * matriz_centrada[i][j] for j in range(n_muestras)] for i in range(n_muestras)]
        
        return matriz_B
    
    def _descomposicion_eigen_simple(self, matriz: List[List[float]]) -> Tuple[List[float], List[List[float]]]:
        """Descomposición en eigenvalores simplificada"""
        n = len(matriz)
        
        # Inicializar eigenvectores
        eigenvectores = []
        for i in range(n):
            eigenvector = [0.0] * n
            eigenvector[i] = 1.0
            eigenvectores.append(eigenvector)
        
        eigenvalores = []
        
        # Método de potencias simplificado
        for _ in range(n):
            # Encontrar eigenvalor dominante
            eigenvalor, eigenvector = self._metodo_potencias_simple(matriz, eigenvectores[-1])
            eigenvalores.append(eigenvalor)
            eigenvectores.append(eigenvector)
        
        return eigenvalores, eigenvectores
    
    def _metodo_potencias_simple(self, matriz: List[List[float]], vector_inicial: List[float]) -> Tuple[float, List[float]]:
        """Método de potencias simplificado"""
        n = len(matriz)
        vector = vector_inicial.copy()
        
        for _ in range(50):  # Máximo 50 iteraciones
            # Multiplicar matriz por vector
            vector_nuevo = [0.0] * n
            for i in range(n):
                for j in range(n):
                    vector_nuevo[i] += matriz[i][j] * vector[j]
            
            # Normalizar
            norma = math.sqrt(sum(x ** 2 for x in vector_nuevo))
            if norma > 0:
                vector_nuevo = [x / norma for x in vector_nuevo]
            
            # Calcular eigenvalor
            eigenvalor = sum(sum(matriz[i][j] * vector_nuevo[j] for j in range(n)) * vector_nuevo[i] for i in range(n))
            
            vector = vector_nuevo
        
        return eigenvalor, vector
    
    def _distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula distancia euclidiana entre dos puntos"""
        return math.sqrt(sum((x1 - x2) ** 2 for x1, x2 in zip(punto1, punto2)))

class ComparadorTecnicasVisualizacion:
    """Compara diferentes técnicas de visualización"""
    
    def __init__(self):
        """Inicializa el comparador"""
        pass
    
    def comparar_tecnicas(self, X: List[List[float]]) -> Dict[str, ResultadoVisualizacion]:
        """Compara todas las técnicas de visualización disponibles"""
        resultados = {}
        
        # 1. t-SNE
        print("Aplicando t-SNE...")
        tsne = TSNE(n_iteraciones=100)  # Reducir iteraciones para demo
        try:
            resultado_tsne = tsne.ajustar_transformar(X)
            resultados['tsne'] = resultado_tsne
            print(f"  t-SNE completado en {resultado_tsne.tiempo_ejecucion:.2f}s")
        except Exception as e:
            print(f"  Error en t-SNE: {e}")
        
        # 2. UMAP
        print("Aplicando UMAP...")
        umap = UMAP(n_iteraciones=100)  # Reducir iteraciones para demo
        try:
            resultado_umap = umap.ajustar_transformar(X)
            resultados['umap'] = resultado_umap
            print(f"  UMAP completado en {resultado_umap.tiempo_ejecucion:.2f}s")
        except Exception as e:
            print(f"  Error en UMAP: {e}")
        
        # 3. MDS
        print("Aplicando MDS...")
        mds = MDS()
        try:
            resultado_mds = mds.ajustar_transformar(X)
            resultados['mds'] = resultado_mds
            print(f"  MDS completado en {resultado_mds.tiempo_ejecucion:.2f}s")
        except Exception as e:
            print(f"  Error en MDS: {e}")
        
        return resultados
    
    def generar_reporte_comparacion(self, resultados: Dict[str, ResultadoVisualizacion]) -> str:
        """Genera reporte de comparación entre técnicas"""
        reporte = "=== REPORTE COMPARACIÓN TÉCNICAS DE VISUALIZACIÓN ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR TÉCNICA:\n"
        reporte += "-" * 60 + "\n"
        reporte += f"{'Técnica':<15} {'Tiempo':<10} {'Componentes':<12} {'Parámetros':<20}\n"
        reporte += "-" * 60 + "\n"
        
        for nombre_tecnica, resultado in resultados.items():
            parametros_str = str(resultado.parametros)[:18] + "..." if len(str(resultado.parametros)) > 18 else str(resultado.parametros)
            
            reporte += f"{nombre_tecnica:<15} "
            reporte += f"{resultado.tiempo_ejecucion:<10.4f} "
            reporte += f"{len(resultado.datos_proyectados[0]):<12} "
            reporte += f"{parametros_str:<20}\n"
        
        # Análisis de rendimiento
        reporte += "\nANÁLISIS DE RENDIMIENTO:\n"
        reporte += "-" * 40 + "\n"
        
        if resultados:
            # Técnica más rápida
            tecnica_rapida = min(resultados.keys(), key=lambda k: resultados[k].tiempo_ejecucion)
            reporte += f"• Técnica más rápida: {tecnica_rapida}\n"
            
            # Técnica más lenta
            tecnica_lenta = max(resultados.keys(), key=lambda k: resultados[k].tiempo_ejecucion)
            reporte += f"• Técnica más lenta: {tecnica_lenta}\n"
            
            # Comparación de tiempos
            tiempos = {k: v.tiempo_ejecucion for k, v in resultados.items()}
            tiempo_promedio = sum(tiempos.values()) / len(tiempos)
            reporte += f"• Tiempo promedio: {tiempo_promedio:.4f}s\n"
        
        # Recomendaciones
        reporte += "\nRECOMENDACIONES:\n"
        reporte += "-" * 40 + "\n"
        reporte += "• t-SNE: Mejor para preservar estructura local, más lento\n"
        reporte += "• UMAP: Balance entre velocidad y calidad, escalable\n"
        reporte += "• MDS: Más rápido, preserva distancias globales\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== TÉCNICAS DE VISUALIZACIÓN ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. Generando datos sintéticos...")
    
    from fundamentos_reduccion import GeneradorDatosAltaDimensionalidad
    
    generador = GeneradorDatosAltaDimensionalidad()
    X, y = generador.generar_datos_alta_dimensionalidad(
        n_muestras=100, n_features=15, n_clusters=3
    )
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    
    # 2. COMPARAR TÉCNICAS
    print("\n2. Comparando técnicas de visualización...")
    
    comparador = ComparadorTecnicasVisualizacion()
    resultados = comparador.comparar_tecnicas(X)
    
    # 3. GENERAR REPORTE
    reporte = comparador.generar_reporte_comparacion(resultados)
    print(reporte)
    
    print("\n=== TÉCNICAS DE VISUALIZACIÓN COMPLETADAS ===")

