# Feature Engineering
# Clase 3: Preprocesamiento de Datos
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de feature engineering
desde cero, incluyendo creación, selección y extracción de features.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from collections import Counter, defaultdict
import copy
from datetime import datetime, timedelta

@dataclass
class FeatureCreada:
    """Información sobre una feature creada"""
    nombre: str
    tipo: str
    descripcion: str
    columnas_origen: List[str]
    valores_unicos: int
    rango_min: Optional[float] = None
    rango_max: Optional[float] = None

class CreadorFeatures:
    """Clase para crear nuevas features a partir de las existentes"""
    
    def __init__(self):
        self.features_creadas = []
        self.transformaciones_aplicadas = []
    
    def crear_features_interaccion(self, datos: List[Dict[str, Any]], 
                                 columnas_numericas: List[str],
                                 operaciones: List[str] = None) -> List[Dict[str, Any]]:
        """Crea features de interacción entre columnas numéricas"""
        if not datos or len(columnas_numericas) < 2:
            return datos
        
        if operaciones is None:
            operaciones = ["suma", "resta", "multiplicacion", "division"]
        
        print(f"🔧 Creando features de interacción para {len(columnas_numericas)} columnas...")
        
        datos_transformados = copy.deepcopy(datos)
        
        for i, col1 in enumerate(columnas_numericas):
            for col2 in columnas_numericas[i+1:]:
                for operacion in operaciones:
                    nombre_feature = f"{col1}_{operacion}_{col2}"
                    
                    if operacion == "suma":
                        self._crear_feature_suma(datos_transformados, col1, col2, nombre_feature)
                    elif operacion == "resta":
                        self._crear_feature_resta(datos_transformados, col1, col2, nombre_feature)
                    elif operacion == "multiplicacion":
                        self._crear_feature_multiplicacion(datos_transformados, col1, col2, nombre_feature)
                    elif operacion == "division":
                        self._crear_feature_division(datos_transformados, col1, col2, nombre_feature)
        
        return datos_transformados
    
    def _crear_feature_suma(self, datos: List[Dict[str, Any]], col1: str, col2: str, nombre_feature: str):
        """Crea feature de suma entre dos columnas"""
        valores_creados = 0
        for fila in datos:
            if fila[col1] is not None and fila[col2] is not None:
                fila[nombre_feature] = fila[col1] + fila[col2]
                valores_creados += 1
        
        if valores_creados > 0:
            self._registrar_feature_creada(nombre_feature, "interaccion_suma", 
                                         f"Suma de {col1} y {col2}", [col1, col2], datos)
    
    def _crear_feature_resta(self, datos: List[Dict[str, Any]], col1: str, col2: str, nombre_feature: str):
        """Crea feature de resta entre dos columnas"""
        valores_creados = 0
        for fila in datos:
            if fila[col1] is not None and fila[col2] is not None:
                fila[nombre_feature] = fila[col1] - fila[col2]
                valores_creados += 1
        
        if valores_creados > 0:
            self._registrar_feature_creada(nombre_feature, "interaccion_resta", 
                                         f"Resta de {col1} y {col2}", [col1, col2], datos)
    
    def _crear_feature_multiplicacion(self, datos: List[Dict[str, Any]], col1: str, col2: str, nombre_feature: str):
        """Crea feature de multiplicación entre dos columnas"""
        valores_creados = 0
        for fila in datos:
            if fila[col1] is not None and fila[col2] is not None:
                fila[nombre_feature] = fila[col1] * fila[col2]
                valores_creados += 1
        
        if valores_creados > 0:
            self._registrar_feature_creada(nombre_feature, "interaccion_multiplicacion", 
                                         f"Multiplicación de {col1} y {col2}", [col1, col2], datos)
    
    def _crear_feature_division(self, datos: List[Dict[str, Any]], col1: str, col2: str, nombre_feature: str):
        """Crea feature de división entre dos columnas"""
        valores_creados = 0
        for fila in datos:
            if fila[col1] is not None and fila[col2] is not None and fila[col2] != 0:
                fila[nombre_feature] = fila[col1] / fila[col2]
                valores_creados += 1
        
        if valores_creados > 0:
            self._registrar_feature_creada(nombre_feature, "interaccion_division", 
                                         f"División de {col1} entre {col2}", [col1, col2], datos)
    
    def crear_features_polinomiales(self, datos: List[Dict[str, Any]], 
                                   columnas_numericas: List[str],
                                   grados: List[int] = None) -> List[Dict[str, Any]]:
        """Crea features polinomiales para columnas numéricas"""
        if not datos or not columnas_numericas:
            return datos
        
        if grados is None:
            grados = [2, 3]
        
        print(f"📈 Creando features polinomiales (grados: {grados})...")
        
        datos_transformados = copy.deepcopy(datos)
        
        for columna in columnas_numericas:
            for grado in grados:
                if grado > 1:  # No crear grado 1 (ya existe)
                    nombre_feature = f"{columna}_grado_{grado}"
                    valores_creados = 0
                    
                    for fila in datos_transformados:
                        if fila[columna] is not None:
                            fila[nombre_feature] = fila[columna] ** grado
                            valores_creados += 1
                    
                    if valores_creados > 0:
                        self._registrar_feature_creada(nombre_feature, "polinomial", 
                                                     f"Grado {grado} de {columna}", [columna], datos)
        
        return datos_transformados
    
    def crear_features_temporales(self, datos: List[Dict[str, Any]], 
                                 columnas_fecha: List[str]) -> List[Dict[str, Any]]:
        """Crea features temporales a partir de columnas de fecha"""
        if not datos or not columnas_fecha:
            return datos
        
        print(f"📅 Creando features temporales para {len(columnas_fecha)} columnas...")
        
        datos_transformados = copy.deepcopy(datos)
        
        for columna_fecha in columnas_fecha:
            # Extraer componentes temporales
            self._extraer_componentes_temporales(datos_transformados, columna_fecha)
            
            # Crear features de estacionalidad
            self._crear_features_estacionalidad(datos_transformados, columna_fecha)
        
        return datos_transformados
    
    def _extraer_componentes_temporales(self, datos: List[Dict[str, Any]], columna_fecha: str):
        """Extrae componentes temporales de una columna de fecha"""
        for fila in datos:
            fecha_str = fila.get(columna_fecha)
            if fecha_str and isinstance(fecha_str, str):
                try:
                    # Intentar parsear la fecha
                    if "-" in fecha_str:
                        fecha = datetime.strptime(fecha_str, "%Y-%m-%d")
                        
                        # Extraer componentes
                        fila[f"{columna_fecha}_año"] = fecha.year
                        fila[f"{columna_fecha}_mes"] = fecha.month
                        fila[f"{columna_fecha}_dia"] = fecha.day
                        fila[f"{columna_fecha}_dia_semana"] = fecha.weekday()
                        fila[f"{columna_fecha}_trimestre"] = (fecha.month - 1) // 3 + 1
                        
                        # Features cíclicas
                        fila[f"{columna_fecha}_mes_sin"] = math.sin(2 * math.pi * fecha.month / 12)
                        fila[f"{columna_fecha}_mes_cos"] = math.cos(2 * math.pi * fecha.month / 12)
                        fila[f"{columna_fecha}_dia_semana_sin"] = math.sin(2 * math.pi * fecha.weekday() / 7)
                        fila[f"{columna_fecha}_dia_semana_cos"] = math.cos(2 * math.pi * fecha.weekday() / 7)
                        
                except ValueError:
                    # Fecha no válida, continuar
                    continue
    
    def _crear_features_estacionalidad(self, datos: List[Dict[str, Any]], columna_fecha: str):
        """Crea features de estacionalidad"""
        for fila in datos:
            fecha_str = fila.get(columna_fecha)
            if fecha_str and isinstance(fecha_str, str):
                try:
                    if "-" in fecha_str:
                        fecha = datetime.strptime(fecha_str, "%Y-%m-%d")
                        
                        # Estaciones del año (hemisferio norte)
                        mes = fecha.month
                        if mes in [12, 1, 2]:
                            estacion = 0  # Invierno
                        elif mes in [3, 4, 5]:
                            estacion = 1  # Primavera
                        elif mes in [6, 7, 8]:
                            estacion = 2  # Verano
                        else:
                            estacion = 3  # Otoño
                        
                        fila[f"{columna_fecha}_estacion"] = estacion
                        
                        # Es fin de semana
                        fila[f"{columna_fecha}_fin_semana"] = 1 if fecha.weekday() >= 5 else 0
                        
                except ValueError:
                    continue
    
    def crear_features_agregacion(self, datos: List[Dict[str, Any]], 
                                columnas_grupo: List[str],
                                columnas_agregacion: List[str],
                                funciones_agregacion: List[str] = None) -> List[Dict[str, Any]]:
        """Crea features de agregación por grupos"""
        if not datos or not columnas_grupo or not columnas_agregacion:
            return datos
        
        if funciones_agregacion is None:
            funciones_agregacion = ["media", "mediana", "max", "min", "std"]
        
        print(f"📊 Creando features de agregación para {len(columnas_agregacion)} columnas...")
        
        # Agrupar datos
        grupos = defaultdict(list)
        for fila in datos:
            clave_grupo = tuple(fila.get(col) for col in columnas_grupo)
            grupos[clave_grupo].append(fila)
        
        # Calcular estadísticas por grupo
        estadisticas_grupos = {}
        for clave_grupo, filas_grupo in grupos.items():
            estadisticas_grupos[clave_grupo] = {}
            
            for col_agregacion in columnas_agregacion:
                valores = [f.get(col_agregacion) for f in filas_grupo if f.get(col_agregacion) is not None]
                
                if valores:
                    estadisticas_grupos[clave_grupo][col_agregacion] = {
                        "media": sum(valores) / len(valores),
                        "mediana": sorted(valores)[len(valores)//2],
                        "max": max(valores),
                        "min": min(valores),
                        "std": math.sqrt(sum((x - sum(valores)/len(valores))**2 for x in valores) / len(valores))
                    }
        
        # Aplicar estadísticas a cada fila
        datos_transformados = copy.deepcopy(datos)
        for fila in datos_transformados:
            clave_grupo = tuple(fila.get(col) for col in columnas_grupo)
            
            if clave_grupo in estadisticas_grupos:
                for col_agregacion in columnas_agregacion:
                    if col_agregacion in estadisticas_grupos[clave_grupo]:
                        stats = estadisticas_grupos[clave_grupo][col_agregacion]
                        
                        for funcion in funciones_agregacion:
                            if funcion in stats:
                                nombre_feature = f"{col_agregacion}_{funcion}_por_{'_'.join(columnas_grupo)}"
                                fila[nombre_feature] = stats[funcion]
        
        return datos_transformados
    
    def crear_features_texto(self, datos: List[Dict[str, Any]], 
                           columnas_texto: List[str]) -> List[Dict[str, Any]]:
        """Crea features a partir de columnas de texto"""
        if not datos or not columnas_texto:
            return datos
        
        print(f"📝 Creando features de texto para {len(columnas_texto)} columnas...")
        
        datos_transformados = copy.deepcopy(datos)
        
        for columna_texto in columnas_texto:
            # Longitud del texto
            nombre_longitud = f"{columna_texto}_longitud"
            for fila in datos_transformados:
                texto = fila.get(columna_texto)
                if texto and isinstance(texto, str):
                    fila[nombre_longitud] = len(texto)
            
            # Número de palabras
            nombre_palabras = f"{columna_texto}_num_palabras"
            for fila in datos_transformados:
                texto = fila.get(columna_texto)
                if texto and isinstance(texto, str):
                    fila[nombre_palabras] = len(texto.split())
            
            # Número de caracteres especiales
            nombre_caracteres_especiales = f"{columna_texto}_caracteres_especiales"
            caracteres_especiales = set("!@#$%^&*()_+-=[]{}|;':\",./<>?")
            for fila in datos_transformados:
                texto = fila.get(columna_texto)
                if texto and isinstance(texto, str):
                    fila[nombre_caracteres_especiales] = sum(1 for c in texto if c in caracteres_especiales)
            
            # Contiene números
            nombre_contiene_numeros = f"{columna_texto}_contiene_numeros"
            for fila in datos_transformados:
                texto = fila.get(columna_texto)
                if texto and isinstance(texto, str):
                    fila[nombre_contiene_numeros] = 1 if any(c.isdigit() for c in texto) else 0
        
        return datos_transformados
    
    def _registrar_feature_creada(self, nombre: str, tipo: str, descripcion: str, 
                                 columnas_origen: List[str], datos: List[Dict[str, Any]]):
        """Registra información sobre una feature creada"""
        # Calcular estadísticas básicas
        valores = [fila.get(nombre) for fila in datos if fila.get(nombre) is not None]
        valores_unicos = len(set(valores)) if valores else 0
        
        rango_min = min(valores) if valores else None
        rango_max = max(valores) if valores else None
        
        feature_info = FeatureCreada(
            nombre=nombre,
            tipo=tipo,
            descripcion=descripcion,
            columnas_origen=columnas_origen,
            valores_unicos=valores_unicos,
            rango_min=rango_min,
            rango_max=rango_max
        )
        
        self.features_creadas.append(feature_info)
        self.transformaciones_aplicadas.append({
            "tipo": "crear_feature",
            "nombre": nombre,
            "tipo_feature": tipo,
            "descripcion": descripcion
        })

class SelectorFeaturesAvanzado:
    """Clase avanzada para selección de features"""
    
    def __init__(self):
        self.features_seleccionadas = []
        self.criterios_aplicados = []
        self.scores_features = {}
    
    def seleccionar_por_informacion_mutua(self, datos: List[Dict[str, Any]], 
                                         columnas_features: List[str],
                                         columna_target: str,
                                         k_features: int = 10) -> List[str]:
        """Selecciona features usando información mutua"""
        if not datos or not columnas_features or columna_target not in datos[0]:
            return []
        
        print(f"🔍 Seleccionando {k_features} features usando información mutua...")
        
        # Calcular información mutua para cada feature
        scores = {}
        for columna in columnas_features:
            if columna != columna_target:
                info_mutua = self._calcular_informacion_mutua(datos, columna, columna_target)
                scores[columna] = info_mutua
        
        # Ordenar por score y seleccionar top k
        features_ordenadas = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        self.features_seleccionadas = [f[0] for f in features_ordenadas[:k_features]]
        self.scores_features = dict(features_ordenadas[:k_features])
        
        self.criterios_aplicados.append({
            "metodo": "informacion_mutua",
            "k_features": k_features,
            "features_seleccionadas": len(self.features_seleccionadas),
            "descripcion": f"Selección por información mutua (top {k_features})"
        })
        
        return self.features_seleccionadas
    
    def _calcular_informacion_mutua(self, datos: List[Dict[str, Any]], 
                                   columna_feature: str, 
                                   columna_target: str) -> float:
        """Calcula la información mutua entre una feature y el target"""
        # Implementación simplificada usando correlación
        valores_feature = [fila[columna_feature] for fila in datos if fila[columna_feature] is not None]
        valores_target = [fila[columna_target] for fila in datos if fila[columna_target] is not None]
        
        if len(valores_feature) != len(valores_target) or len(valores_feature) < 2:
            return 0
        
        # Usar correlación como aproximación de información mutua
        correlacion = self._calcular_correlacion_pearson(valores_feature, valores_target)
        return abs(correlacion) if correlacion is not None else 0
    
    def _calcular_correlacion_pearson(self, valores1: List[float], valores2: List[float]) -> Optional[float]:
        """Calcula la correlación de Pearson entre dos listas"""
        if len(valores1) != len(valores2) or len(valores1) < 2:
            return None
        
        n = len(valores1)
        suma_x = sum(valores1)
        suma_y = sum(valores2)
        suma_xy = sum(x * y for x, y in zip(valores1, valores2))
        suma_x2 = sum(x * x for x in valores1)
        suma_y2 = sum(y * y for y in valores2)
        
        numerador = n * suma_xy - suma_x * suma_y
        denominador = math.sqrt((n * suma_x2 - suma_x * suma_x) * (n * suma_y2 - suma_y * suma_y))
        
        if denominador == 0:
            return None
        
        return numerador / denominador
    
    def seleccionar_por_anova(self, datos: List[Dict[str, Any]], 
                             columnas_features: List[str],
                             columna_target: str,
                             k_features: int = 10) -> List[str]:
        """Selecciona features usando ANOVA F-test"""
        if not datos or not columnas_features or columna_target not in datos[0]:
            return []
        
        print(f"📊 Seleccionando {k_features} features usando ANOVA F-test...")
        
        # Calcular F-score para cada feature
        scores = {}
        for columna in columnas_features:
            if columna != columna_target:
                f_score = self._calcular_f_score_anova(datos, columna, columna_target)
                scores[columna] = f_score
        
        # Ordenar por score y seleccionar top k
        features_ordenadas = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        self.features_seleccionadas = [f[0] for f in features_ordenadas[:k_features]]
        self.scores_features = dict(features_ordenadas[:k_features])
        
        self.criterios_aplicados.append({
            "metodo": "anova_f_test",
            "k_features": k_features,
            "features_seleccionadas": len(self.features_seleccionadas),
            "descripcion": f"Selección por ANOVA F-test (top {k_features})"
        })
        
        return self.features_seleccionadas
    
    def _calcular_f_score_anova(self, datos: List[Dict[str, Any]], 
                               columna_feature: str, 
                               columna_target: str) -> float:
        """Calcula el F-score usando ANOVA"""
        # Agrupar por target
        grupos_target = defaultdict(list)
        for fila in datos:
            target = fila.get(columna_target)
            feature = fila.get(columna_feature)
            if target is not None and feature is not None:
                grupos_target[target].append(feature)
        
        if len(grupos_target) < 2:
            return 0
        
        # Calcular estadísticas por grupo
        medias_grupos = {k: sum(v)/len(v) for k, v in grupos_target.items()}
        media_global = sum(sum(v) for v in grupos_target.values()) / sum(len(v) for v in grupos_target.values())
        
        # Calcular F-score
        numerador = sum(len(v) * (medias_grupos[k] - media_global)**2 for k, v in grupos_target.items())
        denominador = sum(sum((x - medias_grupos[k])**2 for x in v) for k, v in grupos_target.items())
        
        if denominador == 0:
            return 0
        
        return numerador / denominador
    
    def seleccionar_por_recursive_feature_elimination(self, datos: List[Dict[str, Any]], 
                                                    columnas_features: List[str],
                                                    columna_target: str,
                                                    n_features_final: int = 10) -> List[str]:
        """Selecciona features usando eliminación recursiva de features"""
        if not datos or not columnas_features or columna_target not in datos[0]:
            return []
        
        print(f"🔄 Aplicando eliminación recursiva de features...")
        
        features_actuales = columnas_features.copy()
        features_eliminadas = []
        
        while len(features_actuales) > n_features_final:
            # Calcular importancia de cada feature
            importancias = {}
            for feature in features_actuales:
                if feature != columna_target:
                    importancia = self._calcular_importancia_feature(datos, feature, columna_target)
                    importancias[feature] = importancia
            
            # Eliminar la feature menos importante
            if importancias:
                feature_menos_importante = min(importancias.items(), key=lambda x: x[1])[0]
                features_actuales.remove(feature_menos_importante)
                features_eliminadas.append(feature_menos_importante)
                
                print(f"  🗑️ Eliminada feature: {feature_menos_importante} (importancia: {importancias[feature_menos_importante]:.4f})")
        
        self.features_seleccionadas = features_actuales
        
        self.criterios_aplicados.append({
            "metodo": "recursive_feature_elimination",
            "n_features_final": n_features_final,
            "features_seleccionadas": len(self.features_seleccionadas),
            "features_eliminadas": len(features_eliminadas),
            "descripcion": f"Eliminación recursiva hasta {n_features_final} features"
        })
        
        return self.features_seleccionadas
    
    def _calcular_importancia_feature(self, datos: List[Dict[str, Any]], 
                                    columna_feature: str, 
                                    columna_target: str) -> float:
        """Calcula la importancia de una feature"""
        # Usar correlación como medida de importancia
        valores_feature = [fila[columna_feature] for fila in datos if fila[columna_feature] is not None]
        valores_target = [fila[columna_target] for fila in datos if fila[columna_target] is not None]
        
        if len(valores_feature) != len(valores_target) or len(valores_feature) < 2:
            return 0
        
        correlacion = self._calcular_correlacion_pearson(valores_feature, valores_target)
        return abs(correlacion) if correlacion is not None else 0
    
    def obtener_resumen_seleccion(self) -> Dict[str, Any]:
        """Obtiene un resumen de la selección de features"""
        return {
            "features_seleccionadas": self.features_seleccionadas,
            "total_features": len(self.features_seleccionadas),
            "scores_features": self.scores_features,
            "criterios_aplicados": self.criterios_aplicados
        }

class EvaluadorFeatures:
    """Clase para evaluar la calidad de las features creadas"""
    
    def __init__(self):
        self.metricas_evaluacion = {}
    
    def evaluar_calidad_features(self, datos: List[Dict[str, Any]], 
                                columnas_features: List[str],
                                columna_target: str) -> Dict[str, Any]:
        """Evalúa la calidad de las features"""
        if not datos or not columnas_features or columna_target not in datos[0]:
            return {}
        
        print(f"📊 Evaluando calidad de {len(columnas_features)} features...")
        
        metricas = {}
        
        for columna in columnas_features:
            if columna != columna_target:
                metricas_columna = self._evaluar_feature(datos, columna, columna_target)
                metricas[columna] = metricas_columna
        
        # Métricas agregadas
        metricas["agregadas"] = self._calcular_metricas_agregadas(metricas)
        
        self.metricas_evaluacion = metricas
        return metricas
    
    def _evaluar_feature(self, datos: List[Dict[str, Any]], 
                         columna_feature: str, 
                         columna_target: str) -> Dict[str, Any]:
        """Evalúa una feature individual"""
        valores_feature = [fila[columna_feature] for fila in datos if fila[columna_feature] is not None]
        valores_target = [fila[columna_target] for fila in datos if fila[columna_target] is not None]
        
        if len(valores_feature) != len(valores_target) or len(valores_feature) < 2:
            return {"error": "Datos insuficientes"}
        
        # Correlación con target
        correlacion = self._calcular_correlacion_pearson(valores_feature, valores_target)
        
        # Varianza
        media = sum(valores_feature) / len(valores_feature)
        varianza = sum((x - media) ** 2 for x in valores_feature) / len(valores_feature)
        
        # Rango
        rango = max(valores_feature) - min(valores_feature)
        
        # Coeficiente de variación
        cv = math.sqrt(varianza) / media if media != 0 else 0
        
        return {
            "correlacion_target": correlacion if correlacion is not None else 0,
            "varianza": varianza,
            "rango": rango,
            "coeficiente_variacion": cv,
            "valores_unicos": len(set(valores_feature)),
            "porcentaje_valores_unicos": (len(set(valores_feature)) / len(valores_feature)) * 100
        }
    
    def _calcular_correlacion_pearson(self, valores1: List[float], valores2: List[float]) -> Optional[float]:
        """Calcula la correlación de Pearson entre dos listas"""
        if len(valores1) != len(valores2) or len(valores1) < 2:
            return None
        
        n = len(valores1)
        suma_x = sum(valores1)
        suma_y = sum(valores2)
        suma_xy = sum(x * y for x, y in zip(valores1, valores2))
        suma_x2 = sum(x * x for x in valores1)
        suma_y2 = sum(y * y for y in valores2)
        
        numerador = n * suma_xy - suma_x * suma_y
        denominador = math.sqrt((n * suma_x2 - suma_x * suma_x) * (n * suma_y2 - suma_y * suma_y))
        
        if denominador == 0:
            return None
        
        return numerador / denominador
    
    def _calcular_metricas_agregadas(self, metricas_features: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Calcula métricas agregadas de todas las features"""
        if not metricas_features:
            return {}
        
        correlaciones = [m.get("correlacion_target", 0) for m in metricas_features.values() if "correlacion_target" in m]
        varianzas = [m.get("varianza", 0) for m in metricas_features.values() if "varianza" in m]
        rangos = [m.get("rango", 0) for m in metricas_features.values() if "rango" in m]
        
        return {
            "correlacion_promedio": sum(correlaciones) / len(correlaciones) if correlaciones else 0,
            "varianza_promedio": sum(varianzas) / len(varianzas) if varianzas else 0,
            "rango_promedio": sum(rangos) / len(rangos) if rangos else 0,
            "features_con_alta_correlacion": sum(1 for c in correlaciones if abs(c) > 0.5),
            "features_con_baja_varianza": sum(1 for v in varianzas if v < 0.01)
        }

if __name__ == "__main__":
    print("🔧 Feature Engineering")
    print("=" * 60)
    
    # Crear dataset de ejemplo
    from fundamentos_preprocesamiento import GeneradorDatasetEjemplo
    
    generador = GeneradorDatasetEjemplo()
    dataset_ventas = generador.generar_dataset_ventas(200)
    dataset_clientes = generador.generar_dataset_clientes(150)
    
    print(f"📊 Datasets creados:")
    print(f"  • Ventas: {len(dataset_ventas)} filas")
    print(f"  • Clientes: {len(dataset_clientes)} filas")
    
    # 1. Creación de features
    print("\n🔧 CREACIÓN DE FEATURES:")
    creador = CreadorFeatures()
    
    # Identificar columnas numéricas
    columnas_numericas = []
    for columna in dataset_ventas[0].keys():
        valores = [fila[columna] for fila in dataset_ventas if fila[columna] is not None]
        if valores and all(isinstance(v, (int, float)) for v in valores):
            columnas_numericas.append(columna)
    
    print(f"  Columnas numéricas identificadas: {columnas_numericas}")
    
    # Features de interacción
    ventas_con_interacciones = creador.crear_features_interaccion(
        dataset_ventas, 
        columnas_numericas[:3],  # Usar solo las primeras 3 para evitar demasiadas features
        ["suma", "multiplicacion"]
    )
    
    # Features polinomiales
    ventas_con_polinomiales = creador.crear_features_polinomiales(
        ventas_con_interacciones,
        columnas_numericas[:2],
        [2, 3]
    )
    
    # Features temporales
    columnas_fecha = ["fecha"]
    ventas_con_temporales = creador.crear_features_temporales(
        ventas_con_polinomiales,
        columnas_fecha
    )
    
    # Features de agregación
    ventas_con_agregacion = creador.crear_features_agregacion(
        ventas_con_temporales,
        ["vendedor", "ciudad"],
        ["monto"],
        ["media", "max", "min"]
    )
    
    print(f"  Features creadas: {len(creador.features_creadas)}")
    
    # 2. Selección avanzada de features
    print("\n🎯 SELECCIÓN AVANZADA DE FEATURES:")
    selector_avanzado = SelectorFeaturesAvanzado()
    
    # Obtener todas las columnas (incluyendo las creadas)
    todas_columnas = list(ventas_con_agregacion[0].keys())
    columnas_features = [col for col in todas_columnas if col != "id_venta"]  # Excluir ID
    
    # Selección por información mutua
    features_por_info_mutua = selector_avanzado.seleccionar_por_informacion_mutua(
        ventas_con_agregacion,
        columnas_features,
        "monto",
        k_features=15
    )
    
    print(f"  Features seleccionadas por información mutua: {len(features_por_info_mutua)}")
    
    # Selección por ANOVA
    features_por_anova = selector_avanzado.seleccionar_por_anova(
        ventas_con_agregacion,
        columnas_features,
        "monto",
        k_features=12
    )
    
    print(f"  Features seleccionadas por ANOVA: {len(features_por_anova)}")
    
    # 3. Evaluación de features
    print("\n📊 EVALUACIÓN DE FEATURES:")
    evaluador = EvaluadorFeatures()
    
    metricas_calidad = evaluador.evaluar_calidad_features(
        ventas_con_agregacion,
        features_por_info_mutua,
        "monto"
    )
    
    if "agregadas" in metricas_calidad:
        metricas_agregadas = metricas_calidad["agregadas"]
        print(f"  Correlación promedio: {metricas_agregadas['correlacion_promedio']:.4f}")
        print(f"  Features con alta correlación: {metricas_agregadas['features_con_alta_correlacion']}")
        print(f"  Features con baja varianza: {metricas_agregadas['features_con_baja_varianza']}")
    
    # Resumen final
    resumen_creacion = {
        "features_creadas": len(creador.features_creadas),
        "features_seleccionadas_info_mutua": len(features_por_info_mutua),
        "features_seleccionadas_anova": len(features_por_anova),
        "total_transformaciones": len(creador.transformaciones_aplicadas)
    }
    
    print(f"\n📈 RESUMEN FINAL:")
    for clave, valor in resumen_creacion.items():
        print(f"  • {clave}: {valor}")
    
    print("\n🎉 ¡Feature engineering completado!")
    print("\n📁 Próximos archivos a crear:")
    print("  • pipelines_preprocesamiento.py")
    print("  • ejercicios_practicos.py")

