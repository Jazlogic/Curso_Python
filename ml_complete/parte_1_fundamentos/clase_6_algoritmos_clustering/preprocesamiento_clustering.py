# Preprocesamiento para Clustering
# Clase 6: Algoritmos de Clustering
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de preprocesamiento específicas para clustering:
- Escalado de datos (normalización, estandarización)
- Manejo de outliers
- Selección de features
- Reducción de dimensionalidad
- Validación de datos para clustering
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

# Importar utilidades base
from fundamentos_clustering import CalculadorDistancias, MetricaDistancia

class TipoEscalado(Enum):
    """Tipos de escalado disponibles"""
    MIN_MAX = "min_max"
    STANDARD = "standard"
    ROBUST = "robust"
    NORMALIZACION_L2 = "l2_norm"

class TipoOutlier(Enum):
    """Métodos de detección de outliers"""
    IQR = "iqr"
    Z_SCORE = "z_score"
    ISOLATION_FOREST = "isolation_forest"
    LOCAL_OUTLIER_FACTOR = "lof"

@dataclass
class ResultadoPreprocesamiento:
    """Resultado del preprocesamiento de datos"""
    datos_escalados: List[List[float]]
    datos_originales: List[List[float]]
    parametros_escalado: Dict[str, float]
    outliers_detectados: List[int]
    features_seleccionadas: List[int]
    estadisticas_preprocesamiento: Dict[str, Any]

class PreprocesadorClustering:
    """Preprocesador especializado para algoritmos de clustering"""
    
    def __init__(self, metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA):
        """
        Inicializa el preprocesador
        
        Args:
            metrica_distancia: Métrica de distancia a usar
        """
        self.metrica_distancia = metrica_distancia
        self.calculador_distancias = CalculadorDistancias()
    
    def preprocesar_completo(self, X: List[List[float]], 
                             tipo_escalado: TipoEscalado = TipoEscalado.STANDARD,
                             metodo_outlier: TipoOutlier = TipoOutlier.IQR,
                             umbral_outlier: float = 1.5,
                             seleccionar_features: bool = True,
                             umbral_correlacion: float = 0.95) -> ResultadoPreprocesamiento:
        """
        Realiza preprocesamiento completo de los datos
        
        Args:
            X: Datos de entrada
            tipo_escalado: Tipo de escalado a aplicar
            metodo_outlier: Método de detección de outliers
            umbral_outlier: Umbral para detección de outliers
            seleccionar_features: Si aplicar selección de features
            umbral_correlacion: Umbral de correlación para selección
            
        Returns:
            ResultadoPreprocesamiento con datos procesados
        """
        print("Iniciando preprocesamiento completo para clustering...")
        
        datos_originales = X.copy()
        datos_procesados = X.copy()
        
        # 1. Validar datos
        self._validar_datos(X)
        
        # 2. Manejar outliers
        print("  - Detectando y manejando outliers...")
        outliers = self._detectar_outliers(X, metodo_outlier, umbral_outlier)
        datos_sin_outliers = self._remover_outliers(X, outliers)
        
        # 3. Escalar datos
        print(f"  - Aplicando escalado: {tipo_escalado.value}")
        datos_escalados, parametros = self._escalar_datos(datos_sin_outliers, tipo_escalado)
        
        # 4. Seleccionar features (opcional)
        features_seleccionadas = list(range(len(X[0])))
        if seleccionar_features and len(X[0]) > 2:
            print("  - Seleccionando features...")
            features_seleccionadas = self._seleccionar_features(datos_escalados, umbral_correlacion)
            datos_escalados = self._aplicar_seleccion_features(datos_escalados, features_seleccionadas)
        
        # 5. Calcular estadísticas
        estadisticas = self._calcular_estadisticas_preprocesamiento(
            datos_originales, datos_escalados, outliers, features_seleccionadas
        )
        
        print("Preprocesamiento completado")
        
        return ResultadoPreprocesamiento(
            datos_escalados=datos_escalados,
            datos_originales=datos_originales,
            parametros_escalado=parametros,
            outliers_detectados=outliers,
            features_seleccionadas=features_seleccionadas,
            estadisticas_preprocesamiento=estadisticas
        )
    
    def _validar_datos(self, X: List[List[float]]):
        """Valida que los datos sean apropiados para clustering"""
        if not X or len(X) == 0:
            raise ValueError("Los datos están vacíos")
        
        if len(X) < 2:
            raise ValueError("Se necesitan al menos 2 muestras para clustering")
        
        n_features = len(X[0])
        if n_features == 0:
            raise ValueError("Los datos no tienen features")
        
        # Verificar que todas las muestras tengan el mismo número de features
        for i, muestra in enumerate(X):
            if len(muestra) != n_features:
                raise ValueError(f"Muestra {i} tiene {len(muestra)} features, se esperaban {n_features}")
            
            # Verificar que no haya valores NaN o infinitos
            for j, valor in enumerate(muestra):
                if not isinstance(valor, (int, float)) or math.isnan(valor) or math.isinf(valor):
                    raise ValueError(f"Valor inválido en muestra {i}, feature {j}: {valor}")
    
    def _detectar_outliers(self, X: List[List[float]], 
                          metodo: TipoOutlier, 
                          umbral: float) -> List[int]:
        """
        Detecta outliers usando el método especificado
        
        Args:
            X: Datos de entrada
            metodo: Método de detección
            umbral: Umbral para la detección
            
        Returns:
            Lista de índices de outliers
        """
        if metodo == TipoOutlier.IQR:
            return self._detectar_outliers_iqr(X, umbral)
        elif metodo == TipoOutlier.Z_SCORE:
            return self._detectar_outliers_zscore(X, umbral)
        else:
            # Método por defecto: IQR
            return self._detectar_outliers_iqr(X, umbral)
    
    def _detectar_outliers_iqr(self, X: List[List[float]], umbral: float) -> List[int]:
        """Detecta outliers usando el método IQR"""
        outliers = []
        n_features = len(X[0])
        
        for i, muestra in enumerate(X):
            es_outlier = False
            
            for feature in range(n_features):
                valores_feature = [muestra[feature] for muestra in X]
                
                # Calcular Q1, Q3 e IQR
                valores_ordenados = sorted(valores_feature)
                n = len(valores_ordenados)
                
                q1_idx = n // 4
                q3_idx = 3 * n // 4
                
                q1 = valores_ordenados[q1_idx]
                q3 = valores_ordenados[q3_idx]
                iqr = q3 - q1
                
                # Definir límites
                limite_inferior = q1 - umbral * iqr
                limite_superior = q3 + umbral * iqr
                
                if muestra[feature] < limite_inferior or muestra[feature] > limite_superior:
                    es_outlier = True
                    break
            
            if es_outlier:
                outliers.append(i)
        
        return outliers
    
    def _detectar_outliers_zscore(self, X: List[List[float]], umbral: float) -> List[int]:
        """Detecta outliers usando el método Z-Score"""
        outliers = []
        n_features = len(X[0])
        
        for i, muestra in enumerate(X):
            es_outlier = False
            
            for feature in range(n_features):
                valores_feature = [muestra[feature] for muestra in X]
                
                # Calcular media y desviación estándar
                media = sum(valores_feature) / len(valores_feature)
                varianza = sum((x - media) ** 2 for x in valores_feature) / len(valores_feature)
                std = math.sqrt(varianza)
                
                if std > 0:
                    z_score = abs((muestra[feature] - media) / std)
                    if z_score > umbral:
                        es_outlier = True
                        break
            
            if es_outlier:
                outliers.append(i)
        
        return outliers
    
    def _remover_outliers(self, X: List[List[float]], outliers: List[int]) -> List[List[float]]:
        """Remueve outliers de los datos"""
        if not outliers:
            return X
        
        # Crear nueva lista sin outliers
        datos_sin_outliers = []
        for i, muestra in enumerate(X):
            if i not in outliers:
                datos_sin_outliers.append(muestra)
        
        return datos_sin_outliers
    
    def _escalar_datos(self, X: List[List[float]], 
                       tipo: TipoEscalado) -> Tuple[List[List[float]], Dict[str, float]]:
        """
        Escala los datos usando el método especificado
        
        Args:
            X: Datos de entrada
            tipo: Tipo de escalado
            
        Returns:
            Tupla con datos escalados y parámetros del escalado
        """
        if tipo == TipoEscalado.MIN_MAX:
            return self._escalar_min_max(X)
        elif tipo == TipoEscalado.STANDARD:
            return self._escalar_standard(X)
        elif tipo == TipoEscalado.ROBUST:
            return self._escalar_robust(X)
        elif tipo == TipoEscalado.NORMALIZACION_L2:
            return self._normalizar_l2(X)
        else:
            return self._escalar_standard(X)  # Por defecto
    
    def _escalar_min_max(self, X: List[List[float]]) -> Tuple[List[List[float]], Dict[str, float]]:
        """Escala datos usando normalización Min-Max"""
        if not X:
            return [], {}
        
        n_features = len(X[0])
        datos_escalados = []
        parametros = {}
        
        for feature in range(n_features):
            valores_feature = [muestra[feature] for muestra in X]
            min_val = min(valores_feature)
            max_val = max(valores_feature)
            
            parametros[f'min_feature_{feature}'] = min_val
            parametros[f'max_feature_{feature}'] = max_val
            
            # Escalar feature
            for i, muestra in enumerate(X):
                if i >= len(datos_escalados):
                    datos_escalados.append([0.0] * n_features)
                
                if max_val - min_val > 0:
                    datos_escalados[i][feature] = (muestra[feature] - min_val) / (max_val - min_val)
                else:
                    datos_escalados[i][feature] = 0.0
        
        return datos_escalados, parametros
    
    def _escalar_standard(self, X: List[List[float]]) -> Tuple[List[List[float]], Dict[str, float]]:
        """Escala datos usando estandarización (Z-score)"""
        if not X:
            return [], {}
        
        n_features = len(X[0])
        datos_escalados = []
        parametros = {}
        
        for feature in range(n_features):
            valores_feature = [muestra[feature] for muestra in X]
            media = sum(valores_feature) / len(valores_feature)
            varianza = sum((x - media) ** 2 for x in valores_feature) / len(valores_feature)
            std = math.sqrt(varianza)
            
            parametros[f'media_feature_{feature}'] = media
            parametros[f'std_feature_{feature}'] = std
            
            # Escalar feature
            for i, muestra in enumerate(X):
                if i >= len(datos_escalados):
                    datos_escalados.append([0.0] * n_features)
                
                if std > 0:
                    datos_escalados[i][feature] = (muestra[feature] - media) / std
                else:
                    datos_escalados[i][feature] = 0.0
        
        return datos_escalados, parametros
    
    def _escalar_robust(self, X: List[List[float]]) -> Tuple[List[List[float]], Dict[str, float]]:
        """Escala datos usando escalado robusto (basado en percentiles)"""
        if not X:
            return [], {}
        
        n_features = len(X[0])
        datos_escalados = []
        parametros = {}
        
        for feature in range(n_features):
            valores_feature = [muestra[feature] for muestra in X]
            valores_ordenados = sorted(valores_feature)
            n = len(valores_ordenados)
            
            # Calcular percentiles 25 y 75
            q1_idx = n // 4
            q3_idx = 3 * n // 4
            q1 = valores_ordenados[q1_idx]
            q3 = valores_ordenados[q3_idx]
            iqr = q3 - q1
            
            parametros[f'q1_feature_{feature}'] = q1
            parametros[f'q3_feature_{feature}'] = q3
            parametros[f'iqr_feature_{feature}'] = iqr
            
            # Escalar feature
            for i, muestra in enumerate(X):
                if i >= len(datos_escalados):
                    datos_escalados.append([0.0] * n_features)
                
                if iqr > 0:
                    datos_escalados[i][feature] = (muestra[feature] - q1) / iqr
                else:
                    datos_escalados[i][feature] = 0.0
        
        return datos_escalados, parametros
    
    def _normalizar_l2(self, X: List[List[float]]) -> Tuple[List[List[float]], Dict[str, float]]:
        """Normaliza datos usando norma L2"""
        if not X:
            return [], {}
        
        datos_escalados = []
        parametros = {}
        
        for i, muestra in enumerate(X):
            # Calcular norma L2 de la muestra
            norma_l2 = math.sqrt(sum(x ** 2 for x in muestra))
            parametros[f'norma_l2_muestra_{i}'] = norma_l2
            
            if norma_l2 > 0:
                muestra_normalizada = [x / norma_l2 for x in muestra]
            else:
                muestra_normalizada = [0.0] * len(muestra)
            
            datos_escalados.append(muestra_normalizada)
        
        return datos_escalados, parametros
    
    def _seleccionar_features(self, X: List[List[float]], 
                             umbral_correlacion: float) -> List[int]:
        """
        Selecciona features basándose en correlación
        
        Args:
            X: Datos escalados
            umbral_correlacion: Umbral de correlación para eliminar features
            
        Returns:
            Lista de índices de features seleccionadas
        """
        if len(X) < 2 or len(X[0]) < 2:
            return list(range(len(X[0])))
        
        n_features = len(X[0])
        features_a_eliminar = set()
        
        # Calcular matriz de correlación
        for i in range(n_features):
            for j in range(i + 1, n_features):
                correlacion = self._calcular_correlacion_pearson(X, i, j)
                
                if abs(correlacion) > umbral_correlacion:
                    # Eliminar la feature con menor varianza
                    varianza_i = self._calcular_varianza_feature(X, i)
                    varianza_j = self._calcular_varianza_feature(X, j)
                    
                    if varianza_i < varianza_j:
                        features_a_eliminar.add(i)
                    else:
                        features_a_eliminar.add(j)
        
        # Retornar features no eliminadas
        return [i for i in range(n_features) if i not in features_a_eliminar]
    
    def _calcular_correlacion_pearson(self, X: List[List[float]], 
                                     feature1: int, feature2: int) -> float:
        """Calcula correlación de Pearson entre dos features"""
        if len(X) < 2:
            return 0.0
        
        valores1 = [muestra[feature1] for muestra in X]
        valores2 = [muestra[feature2] for muestra in X]
        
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
        if len(X) < 2:
            return 0.0
        
        valores = [muestra[feature] for muestra in X]
        media = sum(valores) / len(valores)
        varianza = sum((x - media) ** 2 for x in valores) / len(valores)
        
        return varianza
    
    def _aplicar_seleccion_features(self, X: List[List[float]], 
                                   features_seleccionadas: List[int]) -> List[List[float]]:
        """Aplica la selección de features a los datos"""
        datos_filtrados = []
        
        for muestra in X:
            muestra_filtrada = [muestra[i] for i in features_seleccionadas]
            datos_filtrados.append(muestra_filtrada)
        
        return datos_filtrados
    
    def _calcular_estadisticas_preprocesamiento(self, datos_originales: List[List[float]],
                                               datos_escalados: List[List[float]],
                                               outliers: List[int],
                                               features_seleccionadas: List[int]) -> Dict[str, Any]:
        """Calcula estadísticas del preprocesamiento"""
        estadisticas = {
            'n_muestras_original': len(datos_originales),
            'n_muestras_final': len(datos_escalados),
            'n_features_original': len(datos_originales[0]) if datos_originales else 0,
            'n_features_final': len(datos_escalados[0]) if datos_escalados else 0,
            'n_outliers_eliminados': len(outliers),
            'porcentaje_outliers': len(outliers) / len(datos_originales) * 100 if datos_originales else 0,
            'features_eliminadas': len(datos_originales[0]) - len(features_seleccionadas) if datos_originales else 0
        }
        
        return estadisticas

class ValidadorPreprocesamiento:
    """Validador de la calidad del preprocesamiento"""
    
    @staticmethod
    def validar_escalado(X: List[List[float]]) -> Dict[str, Any]:
        """
        Valida que el escalado se haya realizado correctamente
        
        Args:
            X: Datos escalados
            
        Returns:
            Diccionario con métricas de validación
        """
        if not X:
            return {'error': 'Datos vacíos'}
        
        n_features = len(X[0])
        metricas = {}
        
        for feature in range(n_features):
            valores = [muestra[feature] for muestra in X]
            
            # Estadísticas básicas
            media = sum(valores) / len(valores)
            varianza = sum((x - media) ** 2 for x in valores) / len(valores)
            std = math.sqrt(varianza)
            
            # Rango
            min_val = min(valores)
            max_val = max(valores)
            rango = max_val - min_val
            
            metricas[f'feature_{feature}'] = {
                'media': media,
                'std': std,
                'min': min_val,
                'max': max_val,
                'rango': rango
            }
        
        return metricas
    
    @staticmethod
    def validar_separabilidad(X: List[List[float]], 
                             metrica_distancia: MetricaDistancia = MetricaDistancia.EUCLIDIANA) -> Dict[str, float]:
        """
        Valida la separabilidad de los datos para clustering
        
        Args:
            X: Datos preprocesados
            metrica_distancia: Métrica de distancia a usar
            
        Returns:
            Métricas de separabilidad
        """
        if len(X) < 2:
            return {'error': 'Datos insuficientes'}
        
        calculador = CalculadorDistancias()
        
        # Calcular distancias entre todas las muestras
        distancias = []
        for i in range(len(X)):
            for j in range(i + 1, len(X)):
                distancia = calculador.calcular_distancia(X[i], X[j], metrica_distancia)
                distancias.append(distancia)
        
        if not distancias:
            return {'error': 'No se pudieron calcular distancias'}
        
        # Estadísticas de distancias
        media_distancia = sum(distancias) / len(distancias)
        varianza_distancia = sum((d - media_distancia) ** 2 for d in distancias) / len(distancias)
        std_distancia = math.sqrt(varianza_distancia)
        
        # Coeficiente de variación
        cv_distancia = std_distancia / media_distancia if media_distancia > 0 else 0
        
        return {
            'media_distancias': media_distancia,
            'std_distancias': std_distancia,
            'cv_distancias': cv_distancia,
            'min_distancia': min(distancias),
            'max_distancia': max(distancias)
        }

# Ejemplo de uso
if __name__ == "__main__":
    print("=== PREPROCESAMIENTO PARA CLUSTERING ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. Generando datos sintéticos...")
    
    from fundamentos_clustering import GeneradorDatosClustering
    
    generador = GeneradorDatosClustering(random_state=42)
    X, y_true = generador.generar_clusters_esfericos(n_muestras=100, n_clusters=3, ruido=0.5)
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    
    # 2. PREPROCESAMIENTO COMPLETO
    print("\n2. Aplicando preprocesamiento completo...")
    
    preprocesador = PreprocesadorClustering()
    resultado = preprocesador.preprocesar_completo(
        X, 
        tipo_escalado=TipoEscalado.STANDARD,
        metodo_outlier=TipoOutlier.IQR,
        umbral_outlier=1.5,
        seleccionar_features=True,
        umbral_correlacion=0.95
    )
    
    print(f"  - Muestras originales: {resultado.estadisticas_preprocesamiento['n_muestras_original']}")
    print(f"  - Muestras finales: {resultado.estadisticas_preprocesamiento['n_muestras_final']}")
    print(f"  - Features originales: {resultado.estadisticas_preprocesamiento['n_features_original']}")
    print(f"  - Features finales: {resultado.estadisticas_preprocesamiento['n_features_final']}")
    print(f"  - Outliers eliminados: {resultado.estadisticas_preprocesamiento['n_outliers_eliminados']}")
    
    # 3. VALIDAR PREPROCESAMIENTO
    print("\n3. Validando preprocesamiento...")
    
    validador = ValidadorPreprocesamiento()
    
    # Validar escalado
    metricas_escalado = validador.validar_escalado(resultado.datos_escalados)
    print("  - Métricas de escalado:")
    for feature, metricas in metricas_escalado.items():
        if isinstance(metricas, dict):
            print(f"    {feature}: media={metricas['media']:.4f}, std={metricas['std']:.4f}")
    
    # Validar separabilidad
    metricas_separabilidad = validador.validar_separabilidad(resultado.datos_escalados)
    print("  - Métricas de separabilidad:")
    for metrica, valor in metricas_separabilidad.items():
        if isinstance(valor, (int, float)):
            print(f"    {metrica}: {valor:.4f}")
    
    print("\n=== PREPROCESAMIENTO COMPLETADO ===")

