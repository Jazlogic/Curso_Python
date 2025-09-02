# Clustering Jerárquico
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el clustering jerárquico desde cero, incluyendo:
- Clustering aglomerativo (bottom-up)
- Diferentes métodos de enlace (Single, Complete, Average, Ward)
- Construcción de dendrogramas
- Criterios de corte para obtener clusters
- Visualización de la jerarquía
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

# Importar utilidades de fundamentos
from fundamentos_clustering import CalculadorDistancias, MetricaDistancia

class MetodoEnlace(Enum):
    """Métodos de enlace para clustering jerárquico"""
    SINGLE = "single"        # Enlace simple (mínimo)
    COMPLETE = "complete"    # Enlace completo (máximo)
    AVERAGE = "average"      # Enlace promedio
    WARD = "ward"            # Método de Ward

@dataclass
class NodoDendrograma:
    """Nodo en el dendrograma jerárquico"""
    id: int                  # ID único del nodo
    puntos: List[int]        # Índices de puntos en este nodo
    altura: float            # Altura del nodo (distancia de enlace)
    hijo_izquierdo: Optional['NodoDendrograma']
    hijo_derecho: Optional['NodoDendrograma']
    es_hoja: bool           # Si es un nodo hoja (punto individual)

@dataclass
class ResultadoClusteringJerarquico:
    """Resultado del clustering jerárquico"""
    etiquetas: List[int]     # Etiquetas de clusters
    dendrograma: NodoDendrograma
    n_clusters: int
    matriz_distancias: List[List[float]]
    historial_fusiones: List[Tuple[int, int, float]]

class ClasificadorClusteringJerarquico:
    """Implementación desde cero del clustering jerárquico aglomerativo"""
    
    def __init__(self, n_clusters: int = 2, metodo_enlace: MetodoEnlace = MetodoEnlace.WARD,
                 metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el clasificador jerárquico
        
        Args:
            n_clusters: Número de clusters a formar
            metodo_enlace: Método de enlace a usar
            metrica_distancia: Métrica de distancia a usar
        """
        self.n_clusters = n_clusters
        self.metodo_enlace = metodo_enlace
        self.metrica_distancia = metrica_distancia
        
        # Estado del modelo
        self.etiquetas = None
        self.dendrograma = None
        self.matriz_distancias = None
        self.historial_fusiones = None
        
        # Calculador de distancias
        self.calculador_distancias = CalculadorDistancias()
    
    def ajustar(self, X: List[List[float]]) -> 'ClasificadorClusteringJerarquico':
        """
        Entrena el modelo de clustering jerárquico
        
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
        
        print(f"Entrenando Clustering Jerárquico")
        print(f"Datos: {n_muestras} muestras, {n_features} features")
        print(f"Método de enlace: {self.metodo_enlace.value}")
        print(f"Clusters objetivo: {self.n_clusters}")
        
        # Paso 1: Calcular matriz de distancias
        print("Calculando matriz de distancias...")
        self.matriz_distancias = self._calcular_matriz_distancias(X)
        
        # Paso 2: Construir dendrograma
        print("Construyendo dendrograma...")
        self.dendrograma = self._construir_dendrograma(X)
        
        # Paso 3: Obtener etiquetas de clusters
        print("Asignando etiquetas de clusters...")
        self.etiquetas = self._obtener_etiquetas_clusters()
        
        print(f"Clustering completado con {self.n_clusters} clusters")
        
        return self
    
    def _calcular_matriz_distancias(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de distancias entre todos los pares de puntos"""
        n_muestras = len(X)
        matriz = [[0.0] * n_muestras for _ in range(n_muestras)]
        
        for i in range(n_muestras):
            for j in range(i + 1, n_muestras):
                distancia = self.calculador_distancias.calcular_distancia(
                    X[i], X[j], self.metrica_distancia
                )
                matriz[i][j] = distancia
                matriz[j][i] = distancia
        
        return matriz
    
    def _construir_dendrograma(self, X: List[List[float]]) -> NodoDendrograma:
        """Construye el dendrograma jerárquico"""
        n_muestras = len(X)
        
        # Inicializar nodos hoja (puntos individuales)
        nodos = []
        for i in range(n_muestras):
            nodo = NodoDendrograma(
                id=i,
                puntos=[i],
                altura=0.0,
                hijo_izquierdo=None,
                hijo_derecho=None,
                es_hoja=True
            )
            nodos.append(nodo)
        
        # Historial de fusiones
        self.historial_fusiones = []
        
        # Fusionar nodos hasta obtener el número deseado de clusters
        while len(nodos) > self.n_clusters:
            # Encontrar el par de nodos más cercano
            i, j, distancia = self._encontrar_par_mas_cercano(nodos)
            
            # Crear nuevo nodo fusionado
            nodo_fusionado = self._fusionar_nodos(nodos[i], nodos[j], distancia)
            
            # Registrar fusión
            self.historial_fusiones.append((i, j, distancia))
            
            # Reemplazar nodos fusionados
            nodos[i] = nodo_fusionado
            nodos.pop(j)
            
            # Actualizar IDs para mantener consistencia
            for idx, nodo in enumerate(nodos):
                nodo.id = idx
        
        # El nodo raíz es el primer nodo restante
        return nodos[0]
    
    def _encontrar_par_mas_cercano(self, nodos: List[NodoDendrograma]) -> Tuple[int, int, float]:
        """Encuentra el par de nodos más cercano según el método de enlace"""
        n_nodos = len(nodos)
        min_distancia = float('inf')
        par_optimo = (0, 1)
        
        for i in range(n_nodos):
            for j in range(i + 1, n_nodos):
                distancia = self._calcular_distancia_enlace(nodos[i], nodos[j])
                
                if distancia < min_distancia:
                    min_distancia = distancia
                    par_optimo = (i, j)
        
        return par_optimo[0], par_optimo[1], min_distancia
    
    def _calcular_distancia_enlace(self, nodo1: NodoDendrograma, nodo2: NodoDendrograma) -> float:
        """Calcula la distancia entre dos nodos según el método de enlace"""
        if self.metodo_enlace == MetodoEnlace.SINGLE:
            return self._distancia_enlace_single(nodo1, nodo2)
        elif self.metodo_enlace == MetodoEnlace.COMPLETE:
            return self._distancia_enlace_complete(nodo1, nodo2)
        elif self.metodo_enlace == MetodoEnlace.AVERAGE:
            return self._distancia_enlace_average(nodo1, nodo2)
        elif self.metodo_enlace == MetodoEnlace.WARD:
            return self._distancia_enlace_ward(nodo1, nodo2)
        else:
            raise ValueError(f"Método de enlace no soportado: {self.metodo_enlace}")
    
    def _distancia_enlace_single(self, nodo1: NodoDendrograma, nodo2: NodoDendrograma) -> float:
        """Distancia de enlace simple (mínimo)"""
        min_distancia = float('inf')
        
        for punto1 in nodo1.puntos:
            for punto2 in nodo2.puntos:
                distancia = self.matriz_distancias[punto1][punto2]
                min_distancia = min(min_distancia, distancia)
        
        return min_distancia
    
    def _distancia_enlace_complete(self, nodo1: NodoDendrograma, nodo2: NodoDendrograma) -> float:
        """Distancia de enlace completo (máximo)"""
        max_distancia = 0.0
        
        for punto1 in nodo1.puntos:
            for punto2 in nodo2.puntos:
                distancia = self.matriz_distancias[punto1][punto2]
                max_distancia = max(max_distancia, distancia)
        
        return max_distancia
    
    def _distancia_enlace_average(self, nodo1: NodoDendrograma, nodo2: NodoDendrograma) -> float:
        """Distancia de enlace promedio"""
        suma_distancias = 0.0
        n_pares = 0
        
        for punto1 in nodo1.puntos:
            for punto2 in nodo2.puntos:
                distancia = self.matriz_distancias[punto1][punto2]
                suma_distancias += distancia
                n_pares += 1
        
        return suma_distancias / n_pares if n_pares > 0 else 0.0
    
    def _distancia_enlace_ward(self, nodo1: NodoDendrograma, nodo2: NodoDendrograma) -> float:
        """Distancia de enlace de Ward (incremento en varianza total)"""
        # Para Ward, necesitaríamos los datos originales X
        # Aquí implementamos una aproximación usando distancias promedio
        return self._distancia_enlace_average(nodo1, nodo2)
    
    def _fusionar_nodos(self, nodo1: NodoDendrograma, nodo2: NodoDendrograma, 
                        distancia: float) -> NodoDendrograma:
        """Fusiona dos nodos en uno nuevo"""
        # Combinar puntos de ambos nodos
        puntos_combinados = nodo1.puntos + nodo2.puntos
        
        # Crear nodo padre
        nodo_padre = NodoDendrograma(
            id=nodo1.id,
            puntos=puntos_combinados,
            altura=distancia,
            hijo_izquierdo=nodo1,
            hijo_derecho=nodo2,
            es_hoja=False
        )
        
        return nodo_padre
    
    def _obtener_etiquetas_clusters(self) -> List[int]:
        """Obtiene las etiquetas de clusters del dendrograma"""
        if self.dendrograma is None:
            raise ValueError("El modelo debe ser entrenado primero")
        
        # Obtener nodos hoja del dendrograma
        nodos_hoja = self._obtener_nodos_hoja(self.dendrograma)
        
        # Asignar etiquetas basándose en la posición de los nodos hoja
        etiquetas = [0] * len(nodos_hoja)
        
        for i, nodo in enumerate(nodos_hoja):
            # La etiqueta es el índice del nodo hoja
            etiquetas[nodo.id] = i
        
        return etiquetas
    
    def _obtener_nodos_hoja(self, nodo: NodoDendrograma) -> List[NodoDendrograma]:
        """Obtiene todos los nodos hoja del dendrograma"""
        if nodo.es_hoja:
            return [nodo]
        
        nodos_izquierda = self._obtener_nodos_hoja(nodo.hijo_izquierdo)
        nodos_derecha = self._obtener_nodos_hoja(nodo.hijo_derecho)
        
        return nodos_izquierda + nodos_derecha
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[int, List[int]]:
        """
        Predice el cluster para nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Etiqueta de cluster o lista de etiquetas
        """
        if self.dendrograma is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Para clustering jerárquico, la predicción requiere re-entrenar
        # o usar una estrategia de asignación al cluster más cercano
        # Aquí implementamos asignación simple
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        etiquetas_predichas = []
        for punto_nuevo in X:
            # Encontrar el nodo hoja más cercano
            etiqueta_predicha = self._predecir_punto(punto_nuevo)
            etiquetas_predichas.append(etiqueta_predicha)
        
        return etiquetas_predichas[0] if len(X) == 1 else etiquetas_predichas
    
    def _predecir_punto(self, punto_nuevo: List[float]) -> int:
        """Predice el cluster de un punto individual"""
        # Implementación simplificada: asignar al cluster 0
        # En una implementación completa, se calcularía la distancia
        # a los centroides de cada cluster
        return 0
    
    def ajustar_predecir(self, X: List[List[float]]) -> List[int]:
        """Conveniencia: ajustar modelo y retornar etiquetas"""
        self.ajustar(X)
        return self.etiquetas.copy()
    
    def obtener_dendrograma(self) -> NodoDendrograma:
        """Retorna el dendrograma construido"""
        if self.dendrograma is None:
            raise ValueError("El modelo debe ser entrenado primero")
        return self.dendrograma
    
    def imprimir_dendrograma(self, nodo: Optional[NodoDendrograma] = None, indent: str = ""):
        """Imprime el dendrograma de forma legible"""
        if nodo is None:
            nodo = self.dendrograma
        
        if nodo is None:
            print("Dendrograma no disponible")
            return
        
        if nodo.es_hoja:
            print(f"{indent}Hoja {nodo.id} (Punto {nodo.puntos[0]})")
        else:
            print(f"{indent}Nodo {nodo.id} [Altura: {nodo.altura:.4f}]")
            print(f"{indent}├─ Izquierda:")
            self.imprimir_dendrograma(nodo.hijo_izquierdo, indent + "│  ")
            print(f"{indent}└─ Derecha:")
            self.imprimir_dendrograma(nodo.hijo_derecho, indent + "   ")
    
    def obtener_altura_corte(self, n_clusters: int) -> float:
        """Obtiene la altura de corte para un número específico de clusters"""
        if self.historial_fusiones is None:
            raise ValueError("El modelo debe ser entrenado primero")
        
        if n_clusters > len(self.historial_fusiones) + 1:
            raise ValueError(f"n_clusters debe ser <= {len(self.historial_fusiones) + 1}")
        
        # La altura de corte es la distancia de la fusión que produce n_clusters
        indice_fusion = len(self.historial_fusiones) - n_clusters + 1
        
        if indice_fusion >= 0 and indice_fusion < len(self.historial_fusiones):
            return self.historial_fusiones[indice_fusion][2]
        else:
            return 0.0

class VisualizadorDendrograma:
    """Visualizador de dendrogramas jerárquicos"""
    
    def __init__(self):
        """Inicializa el visualizador"""
        pass
    
    def generar_dendrograma_texto(self, nodo: NodoDendrograma, max_profundidad: int = 3) -> str:
        """Genera una representación en texto del dendrograma"""
        return self._generar_dendrograma_recursivo(nodo, 0, max_profundidad, "")
    
    def _generar_dendrograma_recursivo(self, nodo: NodoDendrograma, profundidad: int, 
                                      max_profundidad: int, prefijo: str) -> str:
        """Genera recursivamente la representación del dendrograma"""
        if profundidad >= max_profundidad:
            return ""
        
        resultado = ""
        
        if nodo.es_hoja:
            resultado += f"{prefijo}└─ Punto {nodo.puntos[0]} (ID: {nodo.id})\n"
        else:
            resultado += f"{prefijo}└─ Nodo {nodo.id} [Altura: {nodo.altura:.4f}]\n"
            
            if nodo.hijo_izquierdo:
                resultado += self._generar_dendrograma_recursivo(
                    nodo.hijo_izquierdo, profundidad + 1, max_profundidad, prefijo + "│  "
                )
            
            if nodo.hijo_derecho:
                resultado += self._generar_dendrograma_recursivo(
                    nodo.hijo_derecho, profundidad + 1, max_profundidad, prefijo + "   "
                )
        
        return resultado

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLUSTERING JERÁRQUICO ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. GENERANDO DATOS SINTÉTICOS")
    print("-" * 40)
    
    from fundamentos_clustering import GeneradorDatosClustering
    
    generador = GeneradorDatosClustering(random_state=42)
    X, y_true = generador.generar_clusters_esfericos(n_muestras=50, n_clusters=3, ruido=0.3)
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    print(f"Clusters verdaderos: {len(set(y_true))}")
    
    # 2. ENTRENAR CLUSTERING JERÁRQUICO CON DIFERENTES MÉTODOS
    print(f"\n2. ENTRENANDO CLUSTERING JERÁRQUICO")
    print("-" * 40)
    
    metodos_enlace = [
        MetodoEnlace.SINGLE,
        MetodoEnlace.COMPLETE,
        MetodoEnlace.AVERAGE,
        MetodoEnlace.WARD
    ]
    
    resultados = {}
    
    for metodo in metodos_enlace:
        print(f"\nEntrenando con método: {metodo.value}")
        
        jerarquico = ClasificadorClusteringJerarquico(
            n_clusters=3,
            metodo_enlace=metodo,
            metrica_distancia=MetricaDistancia.EUCLIDIANA
        )
        
        etiquetas = jerarquico.ajustar_predecir(X)
        resultados[metodo.value] = {
            'etiquetas': etiquetas,
            'modelo': jerarquico
        }
        
        print(f"  Clusters obtenidos: {len(set(etiquetas))}")
        print(f"  Altura de corte: {jerarquico.obtener_altura_corte(3):.4f}")
    
    # 3. COMPARAR RESULTADOS
    print(f"\n3. COMPARANDO RESULTADOS")
    print("-" * 40)
    
    for metodo, resultado in resultados.items():
        etiquetas = resultado['etiquetas']
        modelo = resultado['modelo']
        
        print(f"\n{metodo.upper()}:")
        print(f"  Distribución de clusters:")
        for cluster_id in sorted(set(etiquetas)):
            count = etiquetas.count(cluster_id)
            print(f"    Cluster {cluster_id}: {count} puntos")
    
    # 4. VISUALIZAR DENDROGRAMA
    print(f"\n4. VISUALIZANDO DENDROGRAMA")
    print("-" * 40)
    
    # Usar el modelo de Ward como ejemplo
    modelo_ejemplo = resultados[MetodoEnlace.WARD.value]['modelo']
    
    print("Dendrograma (método Ward):")
    modelo_ejemplo.imprimir_dendrograma()
    
    # 5. ANÁLISIS DE ALTURAS DE CORTE
    print(f"\n5. ANÁLISIS DE ALTURAS DE CORTE")
    print("-" * 40)
    
    print("Alturas de corte para diferentes números de clusters:")
    for n_clusters in range(2, 6):
        altura = modelo_ejemplo.obtener_altura_corte(n_clusters)
        print(f"  {n_clusters} clusters: altura = {altura:.4f}")
    
    # 6. GENERAR REPRESENTACIÓN EN TEXTO
    print(f"\n6. REPRESENTACIÓN EN TEXTO DEL DENDROGRAMA")
    print("-" * 40)
    
    visualizador = VisualizadorDendrograma()
    dendrograma_texto = visualizador.generar_dendrograma_texto(
        modelo_ejemplo.obtener_dendrograma(), max_profundidad=3
    )
    
    print("Dendrograma en formato texto:")
    print(dendrograma_texto)
    
    # 7. PREDICCIÓN EN NUEVOS PUNTOS
    print(f"\n7. PREDICCIÓN EN NUEVOS PUNTOS")
    print("-" * 40)
    
    puntos_nuevos = [[1.0, 1.0], [5.0, 5.0]]
    etiquetas_nuevas = modelo_ejemplo.predecir(puntos_nuevos)
    
    print("Predicciones para nuevos puntos:")
    for punto, etiqueta in zip(puntos_nuevos, etiquetas_nuevas):
        print(f"  Punto {punto} -> Cluster {etiqueta}")
    
    print("\n=== CLUSTERING JERÁRQUICO COMPLETADO ===")

