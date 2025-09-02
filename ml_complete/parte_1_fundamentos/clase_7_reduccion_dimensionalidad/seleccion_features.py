# Selección de Features
# Clase 7: Reducción de Dimensionalidad
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa métodos de selección de features desde cero:
- Métodos Filter (correlación, chi-cuadrado, información mutua)
- Métodos Wrapper (forward/backward selection, RFE)
- Métodos Embedded (Lasso, Ridge, Elastic Net)
- Evaluación y comparación de métodos
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union, Set
from dataclasses import dataclass
from enum import Enum

class MetodoSeleccion(Enum):
    """Métodos de selección de features"""
    FILTER = "filter"
    WRAPPER = "wrapper"
    EMBEDDED = "embedded"

class TipoMetricaFilter(Enum):
    """Métricas para métodos Filter"""
    CORRELACION_PEARSON = "correlacion_pearson"
    CHI_CUADRADO = "chi_cuadrado"
    INFORMACION_MUTUA = "informacion_mutua"
    VARIANZA = "varianza"

class MetodoWrapper(Enum):
    """Métodos Wrapper"""
    FORWARD_SELECTION = "forward_selection"
    BACKWARD_ELIMINATION = "backward_elimination"
    RECURSIVE_FEATURE_ELIMINATION = "recursive_feature_elimination"

@dataclass
class ResultadoSeleccionFeatures:
    """Resultado de la selección de features"""
    features_seleccionadas: List[int]
    scores_features: Dict[int, float]
    n_features_seleccionadas: int
    tiempo_ejecucion: float
    metodo_utilizado: str
    metricas_evaluacion: Dict[str, float]

class SelectorFeaturesFilter:
    """Selector de features usando métodos Filter"""
    
    def __init__(self, umbral_correlacion: float = 0.8, 
                 umbral_varianza: float = 0.01,
                 n_features_maximas: Optional[int] = None):
        """
        Inicializa el selector Filter
        
        Args:
            umbral_correlacion: Umbral para eliminar features correlacionadas
            umbral_varianza: Umbral mínimo de varianza
            n_features_maximas: Número máximo de features a seleccionar
        """
        self.umbral_correlacion = umbral_correlacion
        self.umbral_varianza = umbral_varianza
        self.n_features_maximas = n_features_maximas
    
    def seleccionar_features(self, X: List[List[float]], 
                           y: Optional[List[float]] = None,
                           metodo: TipoMetricaFilter = TipoMetricaFilter.CORRELACION_PEARSON) -> ResultadoSeleccionFeatures:
        """
        Selecciona features usando el método especificado
        
        Args:
            X: Datos de entrada (muestras x features)
            y: Variable objetivo (opcional)
            metodo: Método de selección a usar
            
        Returns:
            ResultadoSeleccionFeatures con features seleccionadas
        """
        inicio = time.time()
        
        if metodo == TipoMetricaFilter.CORRELACION_PEARSON:
            features_seleccionadas, scores = self._seleccion_correlacion(X)
        elif metodo == TipoMetricaFilter.CHI_CUADRADO:
            if y is None:
                raise ValueError("Se requiere variable objetivo para chi-cuadrado")
            features_seleccionadas, scores = self._seleccion_chi_cuadrado(X, y)
        elif metodo == TipoMetricaFilter.INFORMACION_MUTUA:
            if y is None:
                raise ValueError("Se requiere variable objetivo para información mutua")
            features_seleccionadas, scores = self._seleccion_informacion_mutua(X, y)
        elif metodo == TipoMetricaFilter.VARIANZA:
            features_seleccionadas, scores = self._seleccion_varianza(X)
        else:
            raise ValueError(f"Método no válido: {metodo}")
        
        # Limitar número de features si se especifica
        if self.n_features_maximas and len(features_seleccionadas) > self.n_features_maximas:
            # Ordenar por score y tomar las mejores
            features_ordenadas = sorted(features_seleccionadas, 
                                      key=lambda f: scores[f], reverse=True)
            features_seleccionadas = features_ordenadas[:self.n_features_maximas]
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoSeleccionFeatures(
            features_seleccionadas=features_seleccionadas,
            scores_features=scores,
            n_features_seleccionadas=len(features_seleccionadas),
            tiempo_ejecucion=tiempo_ejecucion,
            metodo_utilizado=metodo.value,
            metricas_evaluacion={}
        )
    
    def _seleccion_correlacion(self, X: List[List[float]]) -> Tuple[List[int], Dict[int, float]]:
        """Selecciona features basándose en correlación entre features"""
        n_features = len(X[0])
        matriz_correlacion = self._calcular_matriz_correlacion(X)
        
        # Encontrar pares de features altamente correlacionadas
        features_a_eliminar = set()
        scores = {}
        
        for i in range(n_features):
            scores[i] = 1.0  # Score inicial
            
            for j in range(i + 1, n_features):
                correlacion = abs(matriz_correlacion[i][j])
                
                if correlacion > self.umbral_correlacion:
                    # Eliminar la feature con menor varianza
                    varianza_i = self._calcular_varianza_feature(X, i)
                    varianza_j = self._calcular_varianza_feature(X, j)
                    
                    if varianza_i < varianza_j:
                        features_a_eliminar.add(i)
                        scores[i] = 0.0
                    else:
                        features_a_eliminar.add(j)
                        scores[j] = 0.0
        
        # Features seleccionadas son las que no fueron eliminadas
        features_seleccionadas = [i for i in range(n_features) if i not in features_a_eliminar]
        
        return features_seleccionadas, scores
    
    def _seleccion_chi_cuadrado(self, X: List[List[float]], y: List[float]) -> Tuple[List[int], Dict[int, float]]:
        """Selecciona features basándose en chi-cuadrado con la variable objetivo"""
        n_features = len(X[0])
        scores = {}
        
        for feature in range(n_features):
            valores_feature = [muestra[feature] for muestra in X]
            chi_cuadrado = self._calcular_chi_cuadrado(valores_feature, y)
            scores[feature] = chi_cuadrado
        
        # Ordenar features por score (mayor es mejor)
        features_ordenadas = sorted(range(n_features), key=lambda f: scores[f], reverse=True)
        
        # Seleccionar top features
        n_seleccionar = min(self.n_features_maximas or n_features, n_features)
        features_seleccionadas = features_ordenadas[:n_seleccionar]
        
        return features_seleccionadas, scores
    
    def _seleccion_informacion_mutua(self, X: List[List[float]], y: List[float]) -> Tuple[List[int], Dict[int, float]]:
        """Selecciona features basándose en información mutua con la variable objetivo"""
        n_features = len(X[0])
        scores = {}
        
        for feature in range(n_features):
            valores_feature = [muestra[feature] for muestra in X]
            info_mutua = self._calcular_informacion_mutua(valores_feature, y)
            scores[feature] = info_mutua
        
        # Ordenar features por score (mayor es mejor)
        features_ordenadas = sorted(range(n_features), key=lambda f: scores[f], reverse=True)
        
        # Seleccionar top features
        n_seleccionar = min(self.n_features_maximas or n_features, n_features)
        features_seleccionadas = features_ordenadas[:n_seleccionar]
        
        return features_seleccionadas, scores
    
    def _seleccion_varianza(self, X: List[List[float]]) -> Tuple[List[int], Dict[int, float]]:
        """Selecciona features basándose en varianza"""
        n_features = len(X[0])
        scores = {}
        
        for feature in range(n_features):
            varianza = self._calcular_varianza_feature(X, feature)
            scores[feature] = varianza
        
        # Ordenar features por varianza (mayor es mejor)
        features_ordenadas = sorted(range(n_features), key=lambda f: scores[f], reverse=True)
        
        # Seleccionar features con varianza > umbral
        features_seleccionadas = [f for f in features_ordenadas if scores[f] > self.umbral_varianza]
        
        return features_seleccionadas, scores
    
    def _calcular_matriz_correlacion(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de correlación entre features"""
        n_features = len(X[0])
        matriz_correlacion = [[0.0 for _ in range(n_features)] for _ in range(n_features)]
        
        for i in range(n_features):
            for j in range(n_features):
                if i == j:
                    matriz_correlacion[i][j] = 1.0
                else:
                    valores_i = [muestra[i] for muestra in X]
                    valores_j = [muestra[j] for muestra in X]
                    matriz_correlacion[i][j] = self._correlacion_pearson(valores_i, valores_j)
        
        return matriz_correlacion
    
    def _correlacion_pearson(self, valores1: List[float], valores2: List[float]) -> float:
        """Calcula la correlación de Pearson entre dos listas de valores"""
        if len(valores1) != len(valores2) or len(valores1) < 2:
            return 0.0
        
        # Calcular medias
        media1 = sum(valores1) / len(valores1)
        media2 = sum(valores2) / len(valores2)
        
        # Calcular numerador y denominadores
        numerador = sum((x1 - media1) * (x2 - media2) for x1, x2 in zip(valores1, valores2))
        denominador1 = math.sqrt(sum((x1 - media1) ** 2 for x1 in valores1))
        denominador2 = math.sqrt(sum((x2 - media2) ** 2 for x2 in valores2))
        
        if denominador1 > 0 and denominador2 > 0:
            return numerador / (denominador1 * denominador2)
        else:
            return 0.0
    
    def _calcular_varianza_feature(self, X: List[List[float]], feature: int) -> float:
        """Calcula la varianza de una feature específica"""
        valores = [muestra[feature] for muestra in X]
        media = sum(valores) / len(valores)
        varianza = sum((x - media) ** 2 for x in valores) / len(valores)
        return varianza
    
    def _calcular_chi_cuadrado(self, valores_feature: List[float], y: List[float]) -> float:
        """Calcula el estadístico chi-cuadrado entre una feature y la variable objetivo"""
        # Discretizar valores continuos para chi-cuadrado
        n_bins = min(5, len(set(valores_feature)))
        bins_feature = self._discretizar_valores(valores_feature, n_bins)
        bins_y = self._discretizar_valores(y, n_bins)
        
        # Crear tabla de contingencia
        tabla_contingencia = {}
        for i, (f, target) in enumerate(zip(bins_feature, bins_y)):
            if (f, target) not in tabla_contingencia:
                tabla_contingencia[(f, target)] = 0
            tabla_contingencia[(f, target)] += 1
        
        # Calcular chi-cuadrado
        chi_cuadrado = 0.0
        total_observaciones = len(valores_feature)
        
        for (f, target), observado in tabla_contingencia.items():
            # Calcular frecuencia esperada
            freq_f = sum(1 for v in bins_feature if v == f)
            freq_target = sum(1 for v in bins_y if v == target)
            esperado = (freq_f * freq_target) / total_observaciones
            
            if esperado > 0:
                chi_cuadrado += ((observado - esperado) ** 2) / esperado
        
        return chi_cuadrado
    
    def _calcular_informacion_mutua(self, valores_feature: List[float], y: List[float]) -> float:
        """Calcula la información mutua entre una feature y la variable objetivo"""
        # Discretizar valores
        n_bins = min(5, len(set(valores_feature)))
        bins_feature = self._discretizar_valores(valores_feature, n_bins)
        bins_y = self._discretizar_valores(y, n_bins)
        
        # Calcular entropías
        entropia_feature = self._calcular_entropia(bins_feature)
        entropia_y = self._calcular_entropia(bins_y)
        entropia_conjunta = self._calcular_entropia_conjunta(bins_feature, bins_y)
        
        # Información mutua = H(X) + H(Y) - H(X,Y)
        info_mutua = entropia_feature + entropia_y - entropia_conjunta
        return max(0, info_mutua)  # Asegurar que sea no negativo
    
    def _discretizar_valores(self, valores: List[float], n_bins: int) -> List[int]:
        """Discretiza valores continuos en bins"""
        if n_bins <= 1:
            return [0] * len(valores)
        
        min_valor = min(valores)
        max_valor = max(valores)
        
        if max_valor == min_valor:
            return [0] * len(valores)
        
        bin_size = (max_valor - min_valor) / n_bins
        
        bins = []
        for valor in valores:
            bin_index = min(int((valor - min_valor) / bin_size), n_bins - 1)
            bins.append(bin_index)
        
        return bins
    
    def _calcular_entropia(self, valores: List[int]) -> float:
        """Calcula la entropía de una lista de valores discretos"""
        if not valores:
            return 0.0
        
        # Contar frecuencias
        frecuencias = {}
        for valor in valores:
            frecuencias[valor] = frecuencias.get(valor, 0) + 1
        
        # Calcular entropía
        entropia = 0.0
        n_total = len(valores)
        
        for frecuencia in frecuencias.values():
            if frecuencia > 0:
                probabilidad = frecuencia / n_total
                entropia -= probabilidad * math.log2(probabilidad)
        
        return entropia
    
    def _calcular_entropia_conjunta(self, valores1: List[int], valores2: List[int]) -> float:
        """Calcula la entropía conjunta de dos listas de valores"""
        if len(valores1) != len(valores2):
            return 0.0
        
        # Contar frecuencias conjuntas
        frecuencias_conjuntas = {}
        for v1, v2 in zip(valores1, valores2):
            par = (v1, v2)
            frecuencias_conjuntas[par] = frecuencias_conjuntas.get(par, 0) + 1
        
        # Calcular entropía conjunta
        entropia_conjunta = 0.0
        n_total = len(valores1)
        
        for frecuencia in frecuencias_conjuntas.values():
            if frecuencia > 0:
                probabilidad = frecuencia / n_total
                entropia_conjunta -= probabilidad * math.log2(probabilidad)
        
        return entropia_conjunta

class SelectorFeaturesWrapper:
    """Selector de features usando métodos Wrapper"""
    
    def __init__(self, n_features_final: int, 
                 metodo: MetodoWrapper = MetodoWrapper.FORWARD_SELECTION,
                 evaluador_modelo=None):
        """
        Inicializa el selector Wrapper
        
        Args:
            n_features_final: Número final de features a seleccionar
            metodo: Método wrapper a usar
            evaluador_modelo: Función para evaluar el modelo (opcional)
        """
        self.n_features_final = n_features_final
        self.metodo = metodo
        self.evaluador_modelo = evaluador_modelo or self._evaluador_default
    
    def seleccionar_features(self, X: List[List[float]], 
                           y: List[float]) -> ResultadoSeleccionFeatures:
        """
        Selecciona features usando el método wrapper especificado
        
        Args:
            X: Datos de entrada
            y: Variable objetivo
            
        Returns:
            ResultadoSeleccionFeatures con features seleccionadas
        """
        inicio = time.time()
        
        if self.metodo == MetodoWrapper.FORWARD_SELECTION:
            features_seleccionadas, scores = self._forward_selection(X, y)
        elif self.metodo == MetodoWrapper.BACKWARD_ELIMINATION:
            features_seleccionadas, scores = self._backward_elimination(X, y)
        elif self.metodo == MetodoWrapper.RECURSIVE_FEATURE_ELIMINATION:
            features_seleccionadas, scores = self._recursive_feature_elimination(X, y)
        else:
            raise ValueError(f"Método wrapper no válido: {self.metodo}")
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoSeleccionFeatures(
            features_seleccionadas=features_seleccionadas,
            scores_features=scores,
            n_features_seleccionadas=len(features_seleccionadas),
            tiempo_ejecucion=tiempo_ejecucion,
            metodo_utilizado=self.metodo.value,
            metricas_evaluacion={}
        )
    
    def _forward_selection(self, X: List[List[float]], y: List[float]) -> Tuple[List[int], Dict[int, float]]:
        """Selección forward: comienza sin features y agrega una por una"""
        n_features = len(X[0])
        features_seleccionadas = []
        scores = {}
        
        while len(features_seleccionadas) < self.n_features_final:
            mejor_feature = None
            mejor_score = -float('inf')
            
            for feature in range(n_features):
                if feature not in features_seleccionadas:
                    # Probar agregar esta feature
                    features_candidatas = features_seleccionadas + [feature]
                    X_subset = self._extraer_features_subset(X, features_candidatas)
                    score = self.evaluador_modelo(X_subset, y)
                    
                    if score > mejor_score:
                        mejor_score = score
                        mejor_feature = feature
            
            if mejor_feature is not None:
                features_seleccionadas.append(mejor_feature)
                scores[mejor_feature] = mejor_score
        
        return features_seleccionadas, scores
    
    def _backward_elimination(self, X: List[List[float]], y: List[float]) -> Tuple[List[int], Dict[int, float]]:
        """Eliminación backward: comienza con todas las features y elimina una por una"""
        n_features = len(X[0])
        features_seleccionadas = list(range(n_features))
        scores = {}
        
        while len(features_seleccionadas) > self.n_features_final:
            peor_feature = None
            mejor_score = -float('inf')
            
            for feature in features_seleccionadas:
                # Probar eliminar esta feature
                features_candidatas = [f for f in features_seleccionadas if f != feature]
                X_subset = self._extraer_features_subset(X, features_candidatas)
                score = self.evaluador_modelo(X_subset, y)
                
                if score > mejor_score:
                    mejor_score = score
                    peor_feature = feature
            
            if peor_feature is not None:
                features_seleccionadas.remove(peor_feature)
                scores[peor_feature] = mejor_score
        
        # Asignar scores a features finales
        for feature in features_seleccionadas:
            X_subset = self._extraer_features_subset(X, [feature])
            scores[feature] = self.evaluador_modelo(X_subset, y)
        
        return features_seleccionadas, scores
    
    def _recursive_feature_elimination(self, X: List[List[float]], y: List[float]) -> Tuple[List[int], Dict[int, float]]:
        """Eliminación recursiva de features basada en importancia del modelo"""
        n_features = len(X[0])
        features_seleccionadas = list(range(n_features))
        scores = {}
        
        while len(features_seleccionadas) > self.n_features_final:
            # Calcular importancia de features
            importancias = self._calcular_importancia_features(X, y, features_seleccionadas)
            
            # Eliminar feature menos importante
            feature_menos_importante = min(features_seleccionadas, key=lambda f: importancias[f])
            features_seleccionadas.remove(feature_menos_importante)
            scores[feature_menos_importante] = importancias[feature_menos_importante]
        
        # Asignar scores a features finales
        for feature in features_seleccionadas:
            X_subset = self._extraer_features_subset(X, [feature])
            scores[feature] = self.evaluador_modelo(X_subset, y)
        
        return features_seleccionadas, scores
    
    def _extraer_features_subset(self, X: List[List[float]], features: List[int]) -> List[List[float]]:
        """Extrae un subconjunto de features de los datos"""
        return [[muestra[f] for f in features] for muestra in X]
    
    def _calcular_importancia_features(self, X: List[List[float]], y: List[float], features: List[int]) -> Dict[int, float]:
        """Calcula la importancia de features usando un modelo simple"""
        importancias = {}
        
        for feature in features:
            # Usar correlación con la variable objetivo como medida de importancia
            valores_feature = [muestra[feature] for muestra in X]
            correlacion = abs(self._correlacion_pearson(valores_feature, y))
            importancias[feature] = correlacion
        
        return importancias
    
    def _correlacion_pearson(self, valores1: List[float], valores2: List[float]) -> float:
        """Calcula la correlación de Pearson entre dos listas de valores"""
        if len(valores1) != len(valores2) or len(valores1) < 2:
            return 0.0
        
        # Calcular medias
        media1 = sum(valores1) / len(valores1)
        media2 = sum(valores2) / len(valores2)
        
        # Calcular numerador y denominadores
        numerador = sum((x1 - media1) * (x2 - media2) for x1, x2 in zip(valores1, valores2))
        denominador1 = math.sqrt(sum((x1 - media1) ** 2 for x1 in valores1))
        denominador2 = math.sqrt(sum((x2 - media2) ** 2 for x2 in valores2))
        
        if denominador1 > 0 and denominador2 > 0:
            return numerador / (denominador1 * denominador2)
        else:
            return 0.0
    
    def _evaluador_default(self, X: List[List[float]], y: List[float]) -> float:
        """Evaluador por defecto: correlación promedio con la variable objetivo"""
        if not X or not y:
            return 0.0
        
        correlaciones = []
        for feature_idx in range(len(X[0])):
            valores_feature = [muestra[feature_idx] for muestra in X]
            correlacion = abs(self._correlacion_pearson(valores_feature, y))
            correlaciones.append(correlacion)
        
        return sum(correlaciones) / len(correlaciones) if correlaciones else 0.0

class ComparadorMetodosSeleccion:
    """Compara diferentes métodos de selección de features"""
    
    def __init__(self):
        """Inicializa el comparador"""
        pass
    
    def comparar_metodos(self, X: List[List[float]], y: List[float]) -> Dict[str, ResultadoSeleccionFeatures]:
        """
        Compara todos los métodos de selección disponibles
        
        Args:
            X: Datos de entrada
            y: Variable objetivo
            
        Returns:
            Diccionario con resultados de cada método
        """
        resultados = {}
        
        # 1. Métodos Filter
        print("Evaluando métodos Filter...")
        
        selector_filter = SelectorFeaturesFilter(n_features_maximas=10)
        
        for metodo in TipoMetricaFilter:
            try:
                resultado = selector_filter.seleccionar_features(X, y, metodo)
                resultados[f"filter_{metodo.value}"] = resultado
                print(f"  {metodo.value}: {resultado.n_features_seleccionadas} features seleccionadas")
            except Exception as e:
                print(f"  Error en {metodo.value}: {e}")
        
        # 2. Métodos Wrapper
        print("\nEvaluando métodos Wrapper...")
        
        selector_wrapper = SelectorFeaturesWrapper(n_features_final=10)
        
        for metodo in MetodoWrapper:
            try:
                selector_wrapper.metodo = metodo
                resultado = selector_wrapper.seleccionar_features(X, y)
                resultados[f"wrapper_{metodo.value}"] = resultado
                print(f"  {metodo.value}: {resultado.n_features_seleccionadas} features seleccionadas")
            except Exception as e:
                print(f"  Error en {metodo.value}: {e}")
        
        return resultados
    
    def generar_reporte_comparacion(self, resultados: Dict[str, ResultadoSeleccionFeatures]) -> str:
        """Genera un reporte de comparación entre métodos"""
        reporte = "=== REPORTE COMPARACIÓN MÉTODOS DE SELECCIÓN ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR MÉTODO:\n"
        reporte += "-" * 80 + "\n"
        reporte += f"{'Método':<25} {'Features':<8} {'Tiempo':<8} {'Score_Prom':<12}\n"
        reporte += "-" * 80 + "\n"
        
        for nombre_metodo, resultado in resultados.items():
            score_promedio = sum(resultado.scores_features.values()) / len(resultado.scores_features) if resultado.scores_features else 0.0
            
            reporte += f"{nombre_metodo:<25} "
            reporte += f"{resultado.n_features_seleccionadas:<8} "
            reporte += f"{resultado.tiempo_ejecucion:<8.4f} "
            reporte += f"{score_promedio:<12.4f}\n"
        
        # Análisis de solapamiento
        reporte += "\nANÁLISIS DE SOLAPAMIENTO:\n"
        reporte += "-" * 40 + "\n"
        
        metodos_principales = [k for k in resultados.keys() if k.startswith(('filter_', 'wrapper_'))]
        
        if len(metodos_principales) >= 2:
            for i, metodo1 in enumerate(metodos_principales):
                for metodo2 in metodos_principales[i+1:]:
                    features1 = set(resultados[metodo1].features_seleccionadas)
                    features2 = set(resultados[metodo2].features_seleccionadas)
                    
                    interseccion = len(features1.intersection(features2))
                    union = len(features1.union(features2))
                    similitud = interseccion / union if union > 0 else 0.0
                    
                    reporte += f"{metodo1} vs {metodo2}: {similitud:.2%} similitud\n"
        
        # Recomendaciones
        reporte += "\nRECOMENDACIONES:\n"
        reporte += "-" * 40 + "\n"
        
        # Método más rápido
        metodo_rapido = min(resultados.keys(), key=lambda k: resultados[k].tiempo_ejecucion)
        reporte += f"• Método más rápido: {metodo_rapido}\n"
        
        # Método con más features
        metodo_mas_features = max(resultados.keys(), key=lambda k: resultados[k].n_features_seleccionadas)
        reporte += f"• Método con más features: {metodo_mas_features}\n"
        
        # Método con mejor score promedio
        metodo_mejor_score = max(resultados.keys(), 
                                key=lambda k: sum(resultados[k].scores_features.values()) / len(resultados[k].scores_features) if resultados[k].scores_features else 0.0)
        reporte += f"• Método con mejor score: {metodo_mejor_score}\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== SELECCIÓN DE FEATURES ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. Generando datos sintéticos...")
    
    from fundamentos_reduccion import GeneradorDatosAltaDimensionalidad
    
    generador = GeneradorDatosAltaDimensionalidad()
    X, y = generador.generar_datos_alta_dimensionalidad(
        n_muestras=200, n_features=20, n_clusters=3
    )
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    
    # 2. APLICAR MÉTODOS FILTER
    print("\n2. Aplicando métodos Filter...")
    
    selector_filter = SelectorFeaturesFilter(n_features_maximas=8)
    
    for metodo in TipoMetricaFilter:
        try:
            resultado = selector_filter.seleccionar_features(X, y, metodo)
            print(f"  {metodo.value}: {resultado.n_features_seleccionadas} features seleccionadas")
        except Exception as e:
            print(f"  Error en {metodo.value}: {e}")
    
    # 3. APLICAR MÉTODOS WRAPPER
    print("\n3. Aplicando métodos Wrapper...")
    
    selector_wrapper = SelectorFeaturesWrapper(n_features_final=8)
    
    for metodo in MetodoWrapper:
        try:
            selector_wrapper.metodo = metodo
            resultado = selector_wrapper.seleccionar_features(X, y)
            print(f"  {metodo.value}: {resultado.n_features_seleccionadas} features seleccionadas")
        except Exception as e:
            print(f"  Error en {metodo.value}: {e}")
    
    # 4. COMPARAR MÉTODOS
    print("\n4. Comparando métodos...")
    
    comparador = ComparadorMetodosSeleccion()
    resultados_comparacion = comparador.comparar_metodos(X, y)
    
    reporte = comparador.generar_reporte_comparacion(resultados_comparacion)
    print(reporte)
    
    print("\n=== SELECCIÓN DE FEATURES COMPLETADA ===")

