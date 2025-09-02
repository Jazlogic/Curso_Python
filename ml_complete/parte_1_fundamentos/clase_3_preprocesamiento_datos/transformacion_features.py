# Transformación de Features
# Clase 3: Preprocesamiento de Datos
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de transformación de features
desde cero, incluyendo normalización, escalado y transformaciones no lineales.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from collections import defaultdict
import copy

@dataclass
class EstadisticasEscalado:
    """Estadísticas para escalado de features"""
    media: float
    desv_estandar: float
    min_valor: float
    max_valor: float
    q1: float
    q3: float
    iqr: float

class TransformadorFeatures:
    """Clase para transformar y escalar features"""
    
    def __init__(self):
        self.estadisticas_guardadas = {}
        self.transformaciones_aplicadas = []
        self.datos_originales = None
        self.datos_transformados = None
    
    def transformar_dataset(self, datos: List[Dict[str, Any]], 
                          columnas_numericas: Optional[List[str]] = None,
                          estrategia: str = "estandarizacion") -> List[Dict[str, Any]]:
        """Transforma el dataset completo usando la estrategia especificada"""
        self.datos_originales = copy.deepcopy(datos)
        self.datos_transformados = copy.deepcopy(datos)
        self.transformaciones_aplicadas = []
        
        if not datos:
            return datos
        
        # Determinar columnas numéricas si no se especifican
        if columnas_numericas is None:
            columnas_numericas = self._identificar_columnas_numericas(datos)
        
        print(f"🔄 Transformando {len(columnas_numericas)} columnas numéricas usando {estrategia}...")
        
        # Calcular estadísticas para cada columna
        for columna in columnas_numericas:
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores:
                self.estadisticas_guardadas[columna] = self._calcular_estadisticas_escalado(valores)
        
        # Aplicar transformación según la estrategia
        if estrategia == "estandarizacion":
            self.datos_transformados = self._aplicar_estandarizacion(datos, columnas_numericas)
        elif estrategia == "normalizacion":
            self.datos_transformados = self._aplicar_normalizacion(datos, columnas_numericas)
        elif estrategia == "robusto":
            self.datos_transformados = self._aplicar_escalado_robusto(datos, columnas_numericas)
        elif estrategia == "minmax":
            self.datos_transformados = self._aplicar_minmax(datos, columnas_numericas)
        else:
            print(f"⚠️ Estrategia '{estrategia}' no reconocida. Usando estandarización.")
            self.datos_transformados = self._aplicar_estandarizacion(datos, columnas_numericas)
        
        print(f"✅ Transformación completada")
        return self.datos_transformados
    
    def _identificar_columnas_numericas(self, datos: List[Dict[str, Any]]) -> List[str]:
        """Identifica automáticamente las columnas numéricas"""
        if not datos:
            return []
        
        columnas_numericas = []
        for columna in datos[0].keys():
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores and all(isinstance(v, (int, float)) for v in valores):
                columnas_numericas.append(columna)
        
        return columnas_numericas
    
    def _calcular_estadisticas_escalado(self, valores: List[float]) -> EstadisticasEscalado:
        """Calcula estadísticas necesarias para el escalado"""
        if not valores:
            return EstadisticasEscalado(0, 0, 0, 0, 0, 0, 0)
        
        valores_ordenados = sorted(valores)
        n = len(valores)
        
        # Estadísticas básicas
        media = sum(valores) / n
        varianza = sum((x - media) ** 2 for x in valores) / n
        desv_estandar = math.sqrt(varianza)
        
        # Valores mínimo y máximo
        min_valor = min(valores)
        max_valor = max(valores)
        
        # Cuartiles
        q1 = valores_ordenados[n//4]
        q3 = valores_ordenados[3*n//4]
        iqr = q3 - q1
        
        return EstadisticasEscalado(
            media=media,
            desv_estandar=desv_estandar,
            min_valor=min_valor,
            max_valor=max_valor,
            q1=q1,
            q3=q3,
            iqr=iqr
        )
    
    def _aplicar_estandarizacion(self, datos: List[Dict[str, Any]], 
                                columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica estandarización Z-score a las columnas numéricas"""
        datos_transformados = copy.deepcopy(datos)
        
        for columna in columnas_numericas:
            if columna in self.estadisticas_guardadas:
                stats = self.estadisticas_guardadas[columna]
                
                if stats.desv_estandar == 0:
                    print(f"⚠️ Columna '{columna}' tiene desviación estándar 0. Omitiendo.")
                    continue
                
                valores_transformados = 0
                for fila in datos_transformados:
                    if fila[columna] is not None:
                        # Fórmula: z = (x - μ) / σ
                        fila[columna] = (fila[columna] - stats.media) / stats.desv_estandar
                        valores_transformados += 1
                
                self.transformaciones_aplicadas.append({
                    "tipo": "estandarizacion",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "media_original": stats.media,
                    "desv_estandar_original": stats.desv_estandar,
                    "descripcion": f"Estandarización Z-score aplicada a '{columna}'"
                })
        
        return datos_transformados
    
    def _aplicar_normalizacion(self, datos: List[Dict[str, Any]], 
                              columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica normalización Min-Max a las columnas numéricas"""
        datos_transformados = copy.deepcopy(datos)
        
        for columna in columnas_numericas:
            if columna in self.estadisticas_guardadas:
                stats = self.estadisticas_guardadas[columna]
                
                if stats.max_valor == stats.min_valor:
                    print(f"⚠️ Columna '{columna}' tiene rango 0. Omitiendo.")
                    continue
                
                valores_transformados = 0
                for fila in datos_transformados:
                    if fila[columna] is not None:
                        # Fórmula: x_norm = (x - min) / (max - min)
                        fila[columna] = (fila[columna] - stats.min_valor) / (stats.max_valor - stats.min_valor)
                        valores_transformados += 1
                
                self.transformaciones_aplicadas.append({
                    "tipo": "normalizacion",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "min_original": stats.min_valor,
                    "max_original": stats.max_valor,
                    "descripcion": f"Normalización Min-Max aplicada a '{columna}'"
                })
        
        return datos_transformados
    
    def _aplicar_escalado_robusto(self, datos: List[Dict[str, Any]], 
                                 columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica escalado robusto usando IQR a las columnas numéricas"""
        datos_transformados = copy.deepcopy(datos)
        
        for columna in columnas_numericas:
            if columna in self.estadisticas_guardadas:
                stats = self.estadisticas_guardadas[columna]
                
                if stats.iqr == 0:
                    print(f"⚠️ Columna '{columna}' tiene IQR 0. Omitiendo.")
                    continue
                
                valores_transformados = 0
                for fila in datos_transformados:
                    if fila[columna] is not None:
                        # Fórmula: x_robust = (x - Q2) / IQR
                        mediana = (stats.q1 + stats.q3) / 2  # Aproximación de Q2
                        fila[columna] = (fila[columna] - mediana) / stats.iqr
                        valores_transformados += 1
                
                self.transformaciones_aplicadas.append({
                    "tipo": "escalado_robusto",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "q1_original": stats.q1,
                    "q3_original": stats.q3,
                    "iqr_original": stats.iqr,
                    "descripcion": f"Escalado robusto aplicado a '{columna}'"
                })
        
        return datos_transformados
    
    def _aplicar_minmax(self, datos: List[Dict[str, Any]], 
                        columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica escalado Min-Max personalizado a las columnas numéricas"""
        datos_transformados = copy.deepcopy(datos)
        
        for columna in columnas_numericas:
            if columna in self.estadisticas_guardadas:
                stats = self.estadisticas_guardadas[columna]
                
                if stats.max_valor == stats.min_valor:
                    print(f"⚠️ Columna '{columna}' tiene rango 0. Omitiendo.")
                    continue
                
                # Rango personalizado (ej: 0-1, -1-1, etc.)
                rango_min = -1
                rango_max = 1
                
                valores_transformados = 0
                for fila in datos_transformados:
                    if fila[columna] is not None:
                        # Fórmula: x_scaled = rango_min + (x - min) * (rango_max - rango_min) / (max - min)
                        fila[columna] = rango_min + (fila[columna] - stats.min_valor) * (rango_max - rango_min) / (stats.max_valor - stats.min_valor)
                        valores_transformados += 1
                
                self.transformaciones_aplicadas.append({
                    "tipo": "minmax_personalizado",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "rango_objetivo": f"{rango_min} a {rango_max}",
                    "min_original": stats.min_valor,
                    "max_original": stats.max_valor,
                    "descripcion": f"Escalado Min-Max personalizado aplicado a '{columna}'"
                })
        
        return datos_transformados
    
    def transformar_nuevos_datos(self, datos: List[Dict[str, Any]], 
                                columnas_numericas: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Transforma nuevos datos usando las estadísticas guardadas"""
        if not self.estadisticas_guardadas:
            print("⚠️ No hay estadísticas guardadas. Ejecute transformar_dataset primero.")
            return datos
        
        if columnas_numericas is None:
            columnas_numericas = list(self.estadisticas_guardadas.keys())
        
        datos_transformados = copy.deepcopy(datos)
        
        for columna in columnas_numericas:
            if columna in self.estadisticas_guardadas:
                stats = self.estadisticas_guardadas[columna]
                
                for fila in datos_transformados:
                    if fila[columna] is not None:
                        # Aplicar la misma transformación que se usó originalmente
                        if hasattr(stats, 'desv_estandar') and stats.desv_estandar > 0:
                            fila[columna] = (fila[columna] - stats.media) / stats.desv_estandar
        
        return datos_transformados
    
    def obtener_resumen_transformacion(self) -> Dict[str, Any]:
        """Obtiene un resumen de todas las transformaciones aplicadas"""
        return {
            "estadisticas_guardadas": len(self.estadisticas_guardadas),
            "transformaciones": self.transformaciones_aplicadas,
            "columnas_transformadas": list(self.estadisticas_guardadas.keys())
        }

class TransformadorNoLineal:
    """Clase para aplicar transformaciones no lineales a features"""
    
    def __init__(self):
        self.transformaciones_aplicadas = []
    
    def aplicar_transformaciones(self, datos: List[Dict[str, Any]], 
                               columnas_numericas: List[str],
                               transformaciones: List[str]) -> List[Dict[str, Any]]:
        """Aplica múltiples transformaciones no lineales"""
        datos_transformados = copy.deepcopy(datos)
        
        print(f"🔄 Aplicando transformaciones no lineales: {', '.join(transformaciones)}")
        
        for transformacion in transformaciones:
            if transformacion == "logaritmica":
                datos_transformados = self._aplicar_logaritmica(datos_transformados, columnas_numericas)
            elif transformacion == "raiz_cuadrada":
                datos_transformados = self._aplicar_raiz_cuadrada(datos_transformados, columnas_numericas)
            elif transformacion == "cuadratica":
                datos_transformados = self._aplicar_cuadratica(datos_transformados, columnas_numericas)
            elif transformacion == "reciproca":
                datos_transformados = self._aplicar_reciproca(datos_transformados, columnas_numericas)
            elif transformacion == "box_cox":
                datos_transformados = self._aplicar_box_cox(datos_transformados, columnas_numericas)
        
        return datos_transformados
    
    def _aplicar_logaritmica(self, datos: List[Dict[str, Any]], 
                            columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica transformación logarítmica"""
        for columna in columnas_numericas:
            valores_transformados = 0
            for fila in datos:
                if fila[columna] is not None and fila[columna] > 0:
                    fila[columna] = math.log(fila[columna])
                    valores_transformados += 1
            
            if valores_transformados > 0:
                self.transformaciones_aplicadas.append({
                    "tipo": "logaritmica",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "descripcion": f"Transformación logarítmica aplicada a '{columna}'"
                })
        
        return datos
    
    def _aplicar_raiz_cuadrada(self, datos: List[Dict[str, Any]], 
                              columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica transformación de raíz cuadrada"""
        for columna in columnas_numericas:
            valores_transformados = 0
            for fila in datos:
                if fila[columna] is not None and fila[columna] >= 0:
                    fila[columna] = math.sqrt(fila[columna])
                    valores_transformados += 1
            
            if valores_transformados > 0:
                self.transformaciones_aplicadas.append({
                    "tipo": "raiz_cuadrada",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "descripcion": f"Transformación de raíz cuadrada aplicada a '{columna}'"
                })
        
        return datos
    
    def _aplicar_cuadratica(self, datos: List[Dict[str, Any]], 
                           columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica transformación cuadrática"""
        for columna in columnas_numericas:
            valores_transformados = 0
            for fila in datos:
                if fila[columna] is not None:
                    fila[columna] = fila[columna] ** 2
                    valores_transformados += 1
            
            if valores_transformados > 0:
                self.transformaciones_aplicadas.append({
                    "tipo": "cuadratica",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "descripcion": f"Transformación cuadrática aplicada a '{columna}'"
                })
        
        return datos
    
    def _aplicar_reciproca(self, datos: List[Dict[str, Any]], 
                          columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica transformación recíproca"""
        for columna in columnas_numericas:
            valores_transformados = 0
            for fila in datos:
                if fila[columna] is not None and fila[columna] != 0:
                    fila[columna] = 1 / fila[columna]
                    valores_transformados += 1
            
            if valores_transformados > 0:
                self.transformaciones_aplicadas.append({
                    "tipo": "reciproca",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "descripcion": f"Transformación recíproca aplicada a '{columna}'"
                })
        
        return datos
    
    def _aplicar_box_cox(self, datos: List[Dict[str, Any]], 
                         columnas_numericas: List[str]) -> List[Dict[str, Any]]:
        """Aplica transformación Box-Cox simplificada"""
        for columna in columnas_numericas:
            valores_transformados = 0
            lambda_valor = 0.5  # Valor lambda fijo para simplificar
            
            for fila in datos:
                if fila[columna] is not None and fila[columna] > 0:
                    if lambda_valor == 0:
                        fila[columna] = math.log(fila[columna])
                    else:
                        fila[columna] = (fila[columna] ** lambda_valor - 1) / lambda_valor
                    valores_transformados += 1
            
            if valores_transformados > 0:
                self.transformaciones_aplicadas.append({
                    "tipo": "box_cox",
                    "columna": columna,
                    "valores_transformados": valores_transformados,
                    "lambda": lambda_valor,
                    "descripcion": f"Transformación Box-Cox (λ={lambda_valor}) aplicada a '{columna}'"
                })
        
        return datos

class SelectorFeatures:
    """Clase para seleccionar y filtrar features"""
    
    def __init__(self):
        self.features_seleccionadas = []
        self.criterios_aplicados = []
    
    def seleccionar_por_varianza(self, datos: List[Dict[str, Any]], 
                                columnas_numericas: List[str],
                                umbral_varianza: float = 0.01) -> List[str]:
        """Selecciona features basándose en la varianza"""
        features_seleccionadas = []
        
        for columna in columnas_numericas:
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores:
                varianza = self._calcular_varianza(valores)
                if varianza > umbral_varianza:
                    features_seleccionadas.append(columna)
        
        self.features_seleccionadas = features_seleccionadas
        self.criterios_aplicados.append({
            "metodo": "seleccion_por_varianza",
            "umbral": umbral_varianza,
            "features_seleccionadas": len(features_seleccionadas),
            "descripcion": f"Selección por varianza (umbral: {umbral_varianza})"
        })
        
        return features_seleccionadas
    
    def seleccionar_por_correlacion(self, datos: List[Dict[str, Any]], 
                                   columnas_numericas: List[str],
                                   umbral_correlacion: float = 0.95) -> List[str]:
        """Selecciona features eliminando correlaciones altas"""
        if len(columnas_numericas) < 2:
            return columnas_numericas
        
        # Calcular matriz de correlación
        correlaciones = self._calcular_matriz_correlacion(datos, columnas_numericas)
        
        # Seleccionar features eliminando correlaciones altas
        features_seleccionadas = []
        features_eliminadas = set()
        
        for i, col1 in enumerate(columnas_numericas):
            if col1 in features_eliminadas:
                continue
            
            features_seleccionadas.append(col1)
            
            # Eliminar features altamente correlacionadas
            for j, col2 in enumerate(columnas_numericas[i+1:], i+1):
                if col2 not in features_eliminadas:
                    corr = abs(correlaciones[i][j])
                    if corr > umbral_correlacion:
                        features_eliminadas.add(col2)
        
        self.features_seleccionadas = features_seleccionadas
        self.criterios_aplicados.append({
            "metodo": "seleccion_por_correlacion",
            "umbral": umbral_correlacion,
            "features_seleccionadas": len(features_seleccionadas),
            "features_eliminadas": len(features_eliminadas),
            "descripcion": f"Selección por correlación (umbral: {umbral_correlacion})"
        })
        
        return features_seleccionadas
    
    def _calcular_varianza(self, valores: List[float]) -> float:
        """Calcula la varianza de una lista de valores"""
        if len(valores) < 2:
            return 0
        
        media = sum(valores) / len(valores)
        varianza = sum((x - media) ** 2 for x in valores) / len(valores)
        return varianza
    
    def _calcular_matriz_correlacion(self, datos: List[Dict[str, Any]], 
                                   columnas: List[str]) -> List[List[float]]:
        """Calcula la matriz de correlación entre columnas"""
        n = len(columnas)
        matriz = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            matriz[i][i] = 1.0  # Correlación consigo misma
            
            for j in range(i+1, n):
                correlacion = self._calcular_correlacion_pearson(datos, columnas[i], columnas[j])
                matriz[i][j] = correlacion if correlacion is not None else 0.0
                matriz[j][i] = matriz[i][j]
        
        return matriz
    
    def _calcular_correlacion_pearson(self, datos: List[Dict[str, Any]], 
                                    col1: str, col2: str) -> Optional[float]:
        """Calcula la correlación de Pearson entre dos columnas"""
        valores1 = [fila[col1] for fila in datos if fila[col1] is not None]
        valores2 = [fila[col2] for fila in datos if fila[col2] is not None]
        
        pares = [(v1, v2) for v1, v2 in zip(valores1, valores2) if v1 is not None and v2 is not None]
        
        if len(pares) < 2:
            return None
        
        x_vals = [p[0] for p in pares]
        y_vals = [p[1] for p in pares]
        
        n = len(pares)
        suma_x = sum(x_vals)
        suma_y = sum(y_vals)
        suma_xy = sum(x * y for x, y in pares)
        suma_x2 = sum(x * x for x in x_vals)
        suma_y2 = sum(y * y for y in y_vals)
        
        numerador = n * suma_xy - suma_x * suma_y
        denominador = math.sqrt((n * suma_x2 - suma_x * suma_x) * (n * suma_y2 - suma_y * suma_y))
        
        if denominador == 0:
            return None
        
        return numerador / denominador
    
    def obtener_resumen_seleccion(self) -> Dict[str, Any]:
        """Obtiene un resumen de la selección de features"""
        return {
            "features_seleccionadas": self.features_seleccionadas,
            "total_features": len(self.features_seleccionadas),
            "criterios_aplicados": self.criterios_aplicados
        }

if __name__ == "__main__":
    print("🔄 Transformación de Features")
    print("=" * 60)
    
    # Crear dataset de ejemplo
    from fundamentos_preprocesamiento import GeneradorDatasetEjemplo
    
    generador = GeneradorDatasetEjemplo()
    dataset_ventas = generador.generar_dataset_ventas(100)
    
    print(f"📊 Dataset creado: {len(dataset_ventas)} filas")
    
    # 1. Transformación de features
    print("\n🔄 TRANSFORMACIÓN DE FEATURES:")
    transformador = TransformadorFeatures()
    
    # Identificar columnas numéricas
    columnas_numericas = []
    for columna in dataset_ventas[0].keys():
        valores = [fila[columna] for fila in dataset_ventas if fila[columna] is not None]
        if valores and all(isinstance(v, (int, float)) for v in valores):
            columnas_numericas.append(columna)
    
    print(f"  Columnas numéricas identificadas: {columnas_numericas}")
    
    # Aplicar estandarización
    ventas_estandarizadas = transformador.transformar_dataset(
        dataset_ventas, 
        columnas_numericas, 
        "estandarizacion"
    )
    
    resumen_transformacion = transformador.obtener_resumen_transformacion()
    print(f"  Transformaciones aplicadas: {len(resumen_transformacion['transformaciones'])}")
    
    # 2. Transformaciones no lineales
    print("\n📈 TRANSFORMACIONES NO LINEALES:")
    transformador_no_lineal = TransformadorNoLineal()
    
    transformaciones = ["logaritmica", "raiz_cuadrada"]
    ventas_transformadas = transformador_no_lineal.aplicar_transformaciones(
        ventas_estandarizadas, 
        columnas_numericas, 
        transformaciones
    )
    
    print(f"  Transformaciones no lineales aplicadas: {len(transformador_no_lineal.transformaciones_aplicadas)}")
    
    # 3. Selección de features
    print("\n🎯 SELECCIÓN DE FEATURES:")
    selector = SelectorFeatures()
    
    # Selección por varianza
    features_por_varianza = selector.seleccionar_por_varianza(
        ventas_transformadas, 
        columnas_numericas, 
        umbral_varianza=0.01
    )
    
    print(f"  Features seleccionadas por varianza: {len(features_por_varianza)}")
    
    # Selección por correlación
    features_por_correlacion = selector.seleccionar_por_correlacion(
        ventas_transformadas, 
        columnas_numericas, 
        umbral_correlacion=0.8
    )
    
    print(f"  Features seleccionadas por correlación: {len(features_por_correlacion)}")
    
    resumen_seleccion = selector.obtener_resumen_seleccion()
    print(f"  Total criterios aplicados: {len(resumen_seleccion['criterios_aplicados'])}")
    
    print("\n🎉 ¡Transformación de features completada!")
    print("\n📁 Próximos archivos a crear:")
    print("  • encoding_categoricas.py")
    print("  • feature_engineering.py")
    print("  • pipelines_preprocesamiento.py")
    print("  • ejercicios_practicos.py")

