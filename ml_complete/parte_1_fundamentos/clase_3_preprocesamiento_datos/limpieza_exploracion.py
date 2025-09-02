# Limpieza y Exploración de Datos (EDA)
# Clase 3: Preprocesamiento de Datos
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de limpieza y exploración de datos
desde cero, incluyendo EDA, detección de outliers y limpieza de datos.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from collections import Counter, defaultdict
import copy

@dataclass
class ResumenColumna:
    """Resumen estadístico de una columna"""
    nombre: str
    tipo: str
    total_valores: int
    valores_validos: int
    valores_faltantes: int
    porcentaje_faltantes: float
    valores_unicos: int
    estadisticas: Dict[str, Any]

class LimpiadorDatos:
    """Clase para limpiar y preparar datasets"""
    
    def __init__(self):
        self.transformaciones_aplicadas = []
        self.datos_originales = None
        self.datos_limpios = None
    
    def limpiar_dataset(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Limpia el dataset completo aplicando múltiples técnicas"""
        self.datos_originales = copy.deepcopy(datos)
        self.datos_limpios = copy.deepcopy(datos)
        self.transformaciones_aplicadas = []
        
        print(f"🧹 Iniciando limpieza de dataset con {len(datos)} filas...")
        
        # 1. Eliminar filas completamente vacías
        self.datos_limpios = self._eliminar_filas_vacias(self.datos_limpios)
        
        # 2. Limpiar valores faltantes
        self.datos_limpios = self._limpiar_valores_faltantes(self.datos_limpios)
        
        # 3. Detectar y manejar outliers
        self.datos_limpios = self._manejar_outliers(self.datos_limpios)
        
        # 4. Normalizar formatos
        self.datos_limpios = self._normalizar_formatos(self.datos_limpios)
        
        # 5. Eliminar duplicados
        self.datos_limpios = self._eliminar_duplicados(self.datos_limpios)
        
        print(f"✅ Limpieza completada: {len(self.datos_originales)} → {len(self.datos_limpios)} filas")
        return self.datos_limpios
    
    def _eliminar_filas_vacias(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Elimina filas que están completamente vacías"""
        filas_antes = len(datos)
        datos_limpios = []
        
        for fila in datos:
            # Verificar si la fila tiene al menos un valor no vacío
            valores_fila = [v for v in fila.values() if v is not None and v != ""]
            if valores_fila:
                datos_limpios.append(fila)
        
        filas_eliminadas = filas_antes - len(datos_limpios)
        if filas_eliminadas > 0:
            self.transformaciones_aplicadas.append({
                "tipo": "eliminar_filas_vacias",
                "filas_eliminadas": filas_eliminadas,
                "descripcion": f"Eliminadas {filas_eliminadas} filas completamente vacías"
            })
        
        return datos_limpios
    
    def _limpiar_valores_faltantes(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Limpia valores faltantes usando diferentes estrategias"""
        if not datos:
            return datos
        
        columnas = list(datos[0].keys())
        estrategias = {}
        
        # Determinar estrategia para cada columna
        for columna in columnas:
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            
            if not valores:  # Todos los valores son None
                estrategias[columna] = "eliminar_columna"
            elif len(valores) < len(datos) * 0.5:  # Más del 50% faltantes
                estrategias[columna] = "eliminar_columna"
            elif len(valores) < len(datos) * 0.8:  # Entre 20-50% faltantes
                estrategias[columna] = "imputar_media_mediana"
            else:  # Pocos faltantes
                estrategias[columna] = "imputar_moda"
        
        # Aplicar estrategias
        for columna, estrategia in estrategias.items():
            if estrategia == "eliminar_columna":
                datos = self._eliminar_columna(datos, columna)
            elif estrategia == "imputar_media_mediana":
                datos = self._imputar_media_mediana(datos, columna)
            elif estrategia == "imputar_moda":
                datos = self._imputar_moda(datos, columna)
        
        return datos
    
    def _eliminar_columna(self, datos: List[Dict[str, Any]], columna: str) -> List[Dict[str, Any]]:
        """Elimina una columna del dataset"""
        for fila in datos:
            if columna in fila:
                del fila[columna]
        
        self.transformaciones_aplicadas.append({
            "tipo": "eliminar_columna",
            "columna": columna,
            "descripcion": f"Columna '{columna}' eliminada por exceso de valores faltantes"
        })
        
        return datos
    
    def _imputar_media_mediana(self, datos: List[Dict[str, Any]], columna: str) -> List[Dict[str, Any]]:
        """Imputa valores faltantes usando media o mediana"""
        valores_validos = [fila[columna] for fila in datos if fila[columna] is not None and isinstance(fila[columna], (int, float))]
        
        if not valores_validos:
            return datos
        
        # Usar mediana si hay outliers, media si no
        valores_ordenados = sorted(valores_validos)
        mediana = valores_ordenados[len(valores_ordenados)//2]
        media = sum(valores_validos) / len(valores_validos)
        
        # Detectar outliers usando IQR
        q1 = valores_ordenados[len(valores_ordenados)//4]
        q3 = valores_ordenados[3*len(valores_ordenados)//4]
        iqr = q3 - q1
        limite_inferior = q1 - 1.5 * iqr
        limite_superior = q3 + 1.5 * iqr
        
        outliers = [v for v in valores_validos if v < limite_inferior or v > limite_superior]
        
        valor_imputacion = mediana if len(outliers) > len(valores_validos) * 0.1 else media
        
        # Imputar valores
        valores_imputados = 0
        for fila in datos:
            if fila[columna] is None:
                fila[columna] = valor_imputacion
                valores_imputados += 1
        
        if valores_imputados > 0:
            self.transformaciones_aplicadas.append({
                "tipo": "imputar_media_mediana",
                "columna": columna,
                "valores_imputados": valores_imputados,
                "valor_usado": valor_imputacion,
                "descripcion": f"Imputados {valores_imputados} valores en '{columna}' usando {'mediana' if len(outliers) > len(valores_validos) * 0.1 else 'media'}"
            })
        
        return datos
    
    def _imputar_moda(self, datos: List[Dict[str, Any]], columna: str) -> List[Dict[str, Any]]:
        """Imputa valores faltantes usando la moda"""
        valores_validos = [fila[columna] for fila in datos if fila[columna] is not None]
        
        if not valores_validos:
            return datos
        
        # Calcular moda
        conteo = Counter(valores_validos)
        moda = conteo.most_common(1)[0][0]
        
        # Imputar valores
        valores_imputados = 0
        for fila in datos:
            if fila[columna] is None:
                fila[columna] = moda
                valores_imputados += 1
        
        if valores_imputados > 0:
            self.transformaciones_aplicadas.append({
                "tipo": "imputar_moda",
                "columna": columna,
                "valores_imputados": valores_imputados,
                "valor_usado": moda,
                "descripcion": f"Imputados {valores_imputados} valores en '{columna}' usando moda"
            })
        
        return datos
    
    def _manejar_outliers(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detecta y maneja outliers en columnas numéricas"""
        if not datos:
            return datos
        
        columnas_numericas = []
        for columna in datos[0].keys():
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores and all(isinstance(v, (int, float)) for v in valores):
                columnas_numericas.append(columna)
        
        for columna in columnas_numericas:
            datos = self._manejar_outliers_columna(datos, columna)
        
        return datos
    
    def _manejar_outliers_columna(self, datos: List[Dict[str, Any]], columna: str) -> List[Dict[str, Any]]:
        """Maneja outliers en una columna específica"""
        valores = [fila[columna] for fila in datos if fila[columna] is not None]
        
        if len(valores) < 10:  # Necesitamos suficientes datos
            return datos
        
        # Calcular estadísticas
        valores_ordenados = sorted(valores)
        q1 = valores_ordenados[len(valores_ordenados)//4]
        q3 = valores_ordenados[3*len(valores_ordenados)//4]
        iqr = q3 - q1
        limite_inferior = q1 - 1.5 * iqr
        limite_superior = q3 + 1.5 * iqr
        
        # Identificar outliers
        outliers = []
        for i, fila in enumerate(datos):
            if fila[columna] is not None:
                if fila[columna] < limite_inferior or fila[columna] > limite_superior:
                    outliers.append((i, fila[columna]))
        
        if outliers:
            # Estrategia: recortar outliers a los límites
            valores_recortados = 0
            for indice, valor in outliers:
                if datos[indice][columna] < limite_inferior:
                    datos[indice][columna] = limite_inferior
                else:
                    datos[indice][columna] = limite_superior
                valores_recortados += 1
            
            self.transformaciones_aplicadas.append({
                "tipo": "manejar_outliers",
                "columna": columna,
                "outliers_detectados": len(outliers),
                "valores_recortados": valores_recortados,
                "limite_inferior": limite_inferior,
                "limite_superior": limite_superior,
                "descripcion": f"Recortados {valores_recortados} outliers en '{columna}'"
            })
        
        return datos
    
    def _normalizar_formatos(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normaliza formatos de datos (fechas, texto, etc.)"""
        if not datos:
            return datos
        
        # Normalizar texto (eliminar espacios extra, convertir a minúsculas)
        for fila in datos:
            for columna, valor in fila.items():
                if isinstance(valor, str):
                    # Limpiar espacios
                    valor_limpio = " ".join(valor.split())
                    # Convertir a minúsculas (excepto para nombres propios)
                    if columna.lower() not in ["nombre", "ciudad", "pais", "direccion"]:
                        valor_limpio = valor_limpio.lower()
                    fila[columna] = valor_limpio
        
        # Normalizar fechas (formato YYYY-MM-DD)
        for fila in datos:
            for columna, valor in fila.items():
                if isinstance(valor, str) and self._es_fecha(valor):
                    fecha_normalizada = self._normalizar_fecha(valor)
                    if fecha_normalizada:
                        fila[columna] = fecha_normalizada
        
        self.transformaciones_aplicadas.append({
            "tipo": "normalizar_formatos",
            "descripcion": "Formatos de texto y fechas normalizados"
        })
        
        return datos
    
    def _es_fecha(self, valor: str) -> bool:
        """Determina si un string puede ser una fecha"""
        # Patrones básicos de fecha
        patrones = [
            r"\d{4}-\d{2}-\d{2}",  # YYYY-MM-DD
            r"\d{2}/\d{2}/\d{4}",  # MM/DD/YYYY
            r"\d{2}-\d{2}-\d{4}",  # MM-DD-YYYY
        ]
        
        import re
        for patron in patrones:
            if re.match(patron, valor):
                return True
        return False
    
    def _normalizar_fecha(self, fecha_str: str) -> Optional[str]:
        """Normaliza una fecha al formato YYYY-MM-DD"""
        try:
            # Implementación básica para formato YYYY-MM-DD
            if fecha_str.count("-") == 2:
                partes = fecha_str.split("-")
                if len(partes[0]) == 4:  # Ya está en formato correcto
                    return fecha_str
                elif len(partes[2]) == 4:  # Formato MM-DD-YYYY
                    return f"{partes[2]}-{partes[0]}-{partes[1]}"
            
            # Para otros formatos, retornar None por simplicidad
            return None
        except:
            return None
    
    def _eliminar_duplicados(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Elimina filas duplicadas del dataset"""
        filas_antes = len(datos)
        
        # Convertir cada fila a tupla para poder usar set
        filas_tuplas = []
        for fila in datos:
            fila_tupla = tuple(sorted(fila.items()))
            filas_tuplas.append(fila_tupla)
        
        # Eliminar duplicados
        filas_unicas = list(set(filas_tuplas))
        
        # Convertir de vuelta a diccionarios
        datos_limpios = []
        for fila_tupla in filas_unicas:
            fila_dict = dict(fila_tupla)
            datos_limpios.append(fila_dict)
        
        duplicados_eliminados = filas_antes - len(datos_limpios)
        if duplicados_eliminados > 0:
            self.transformaciones_aplicadas.append({
                "tipo": "eliminar_duplicados",
                "duplicados_eliminados": duplicados_eliminados,
                "descripcion": f"Eliminadas {duplicados_eliminados} filas duplicadas"
            })
        
        return datos_limpios
    
    def obtener_resumen_limpieza(self) -> Dict[str, Any]:
        """Obtiene un resumen de todas las transformaciones aplicadas"""
        return {
            "datos_originales": len(self.datos_originales) if self.datos_originales else 0,
            "datos_finales": len(self.datos_limpios) if self.datos_limpios else 0,
            "filas_eliminadas": (len(self.datos_originales) if self.datos_originales else 0) - 
                               (len(self.datos_limpios) if self.datos_limpios else 0),
            "transformaciones": self.transformaciones_aplicadas
        }

class ExploradorDatos:
    """Clase para realizar Exploratory Data Analysis (EDA)"""
    
    def __init__(self):
        self.resumenes_columnas = {}
        self.correlaciones = {}
        self.patrones_detectados = {}
    
    def explorar_dataset(self, datos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Realiza un análisis exploratorio completo del dataset"""
        if not datos:
            return {"error": "Dataset vacío"}
        
        print(f"🔍 Iniciando exploración de dataset con {len(datos)} filas...")
        
        # 1. Resumen general
        resumen_general = self._generar_resumen_general(datos)
        
        # 2. Análisis por columna
        self.resumenes_columnas = self._analizar_columnas(datos)
        
        # 3. Detectar correlaciones
        self.correlaciones = self._detectar_correlaciones(datos)
        
        # 4. Detectar patrones
        self.patrones_detectados = self._detectar_patrones(datos)
        
        # 5. Generar insights
        insights = self._generar_insights(datos)
        
        resultado = {
            "resumen_general": resumen_general,
            "resumenes_columnas": self.resumenes_columnas,
            "correlaciones": self.correlaciones,
            "patrones": self.patrones_detectados,
            "insights": insights
        }
        
        print("✅ Exploración completada")
        return resultado
    
    def _generar_resumen_general(self, datos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Genera un resumen general del dataset"""
        if not datos:
            return {}
        
        columnas = list(datos[0].keys())
        total_filas = len(datos)
        
        # Contar tipos de datos
        tipos_datos = {}
        for columna in columnas:
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores:
                tipo = type(valores[0]).__name__
                tipos_datos[tipo] = tipos_datos.get(tipo, 0) + 1
        
        # Calcular completitud general
        total_celdas = total_filas * len(columnas)
        celdas_con_datos = sum(1 for fila in datos for valor in fila.values() if valor is not None)
        completitud = (celdas_con_datos / total_celdas) * 100 if total_celdas > 0 else 0
        
        return {
            "total_filas": total_filas,
            "total_columnas": len(columnas),
            "tipos_datos": tipos_datos,
            "completitud_general": round(completitud, 2),
            "columnas": columnas
        }
    
    def _analizar_columnas(self, datos: List[Dict[str, Any]]) -> Dict[str, ResumenColumna]:
        """Analiza cada columna del dataset"""
        if not datos:
            return {}
        
        resumenes = {}
        columnas = list(datos[0].keys())
        
        for columna in columnas:
            valores = [fila[columna] for fila in datos]
            resumen = self._analizar_columna(columna, valores)
            resumenes[columna] = resumen
        
        return resumenes
    
    def _analizar_columna(self, nombre: str, valores: List[Any]) -> ResumenColumna:
        """Analiza una columna específica"""
        valores_validos = [v for v in valores if v is not None]
        valores_faltantes = len(valores) - len(valores_validos)
        porcentaje_faltantes = (valores_faltantes / len(valores)) * 100 if valores else 0
        
        # Determinar tipo
        tipo = "desconocido"
        if valores_validos:
            tipo = type(valores_validos[0]).__name__
        
        # Estadísticas específicas por tipo
        estadisticas = {}
        if valores_validos:
            if isinstance(valores_validos[0], (int, float)):
                estadisticas = self._estadisticas_numericas(valores_validos)
            elif isinstance(valores_validos[0], str):
                estadisticas = self._estadisticas_texto(valores_validos)
            elif isinstance(valores_validos[0], bool):
                estadisticas = self._estadisticas_booleanas(valores_validos)
        
        return ResumenColumna(
            nombre=nombre,
            tipo=tipo,
            total_valores=len(valores),
            valores_validos=len(valores_validos),
            valores_faltantes=valores_faltantes,
            porcentaje_faltantes=round(porcentaje_faltantes, 2),
            valores_unicos=len(set(valores_validos)),
            estadisticas=estadisticas
        )
    
    def _estadisticas_numericas(self, valores: List[Union[int, float]]) -> Dict[str, Any]:
        """Calcula estadísticas para columnas numéricas"""
        if not valores:
            return {}
        
        valores_ordenados = sorted(valores)
        n = len(valores)
        
        # Estadísticas básicas
        media = sum(valores) / n
        mediana = valores_ordenados[n//2] if n % 2 == 1 else (valores_ordenados[n//2-1] + valores_ordenados[n//2]) / 2
        
        # Varianza y desviación estándar
        varianza = sum((x - media) ** 2 for x in valores) / n
        desv_estandar = math.sqrt(varianza)
        
        # Cuartiles
        q1 = valores_ordenados[n//4]
        q3 = valores_ordenados[3*n//4]
        iqr = q3 - q1
        
        # Outliers
        limite_inferior = q1 - 1.5 * iqr
        limite_superior = q3 + 1.5 * iqr
        outliers = [x for x in valores if x < limite_inferior or x > limite_superior]
        
        return {
            "min": min(valores),
            "max": max(valores),
            "media": round(media, 4),
            "mediana": round(mediana, 4),
            "varianza": round(varianza, 4),
            "desv_estandar": round(desv_estandar, 4),
            "q1": round(q1, 4),
            "q3": round(q3, 4),
            "iqr": round(iqr, 4),
            "outliers": len(outliers),
            "limite_inferior": round(limite_inferior, 4),
            "limite_superior": round(limite_superior, 4)
        }
    
    def _estadisticas_texto(self, valores: List[str]) -> Dict[str, Any]:
        """Calcula estadísticas para columnas de texto"""
        if not valores:
            return {}
        
        # Longitudes
        longitudes = [len(v) for v in valores]
        longitudes_ordenadas = sorted(longitudes)
        n = len(longitudes)
        
        # Estadísticas de longitud
        media_longitud = sum(longitudes) / n
        mediana_longitud = longitudes_ordenadas[n//2] if n % 2 == 1 else (longitudes_ordenadas[n//2-1] + longitudes_ordenadas[n//2]) / 2
        
        # Palabras
        total_palabras = sum(len(v.split()) for v in valores)
        palabras_por_valor = total_palabras / n
        
        # Valores más comunes
        conteo = Counter(valores)
        top_5 = conteo.most_common(5)
        
        return {
            "longitud_min": min(longitudes),
            "longitud_max": max(longitudes),
            "longitud_media": round(media_longitud, 2),
            "longitud_mediana": round(mediana_longitud, 2),
            "total_palabras": total_palabras,
            "palabras_por_valor": round(palabras_por_valor, 2),
            "valores_mas_comunes": top_5
        }
    
    def _estadisticas_booleanas(self, valores: List[bool]) -> Dict[str, Any]:
        """Calcula estadísticas para columnas booleanas"""
        if not valores:
            return {}
        
        total_true = sum(1 for v in valores if v)
        total_false = sum(1 for v in valores if not v)
        total = len(valores)
        
        return {
            "total_true": total_true,
            "total_false": total_false,
            "porcentaje_true": round((total_true / total) * 100, 2),
            "porcentaje_false": round((total_false / total) * 100, 2)
        }
    
    def _detectar_correlaciones(self, datos: List[Dict[str, Any]]) -> Dict[str, float]:
        """Detecta correlaciones entre columnas numéricas"""
        if not datos:
            return {}
        
        columnas_numericas = []
        for columna in datos[0].keys():
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores and all(isinstance(v, (int, float)) for v in valores):
                columnas_numericas.append(columna)
        
        correlaciones = {}
        for i, col1 in enumerate(columnas_numericas):
            for col2 in columnas_numericas[i+1:]:
                correlacion = self._calcular_correlacion_pearson(datos, col1, col2)
                if correlacion is not None:
                    correlaciones[f"{col1}_vs_{col2}"] = round(correlacion, 4)
        
        return correlaciones
    
    def _calcular_correlacion_pearson(self, datos: List[Dict[str, Any]], col1: str, col2: str) -> Optional[float]:
        """Calcula la correlación de Pearson entre dos columnas"""
        valores1 = [fila[col1] for fila in datos if fila[col1] is not None]
        valores2 = [fila[col2] for fila in datos if fila[col2] is not None]
        
        # Solo usar filas donde ambas columnas tienen valores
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
    
    def _detectar_patrones(self, datos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detecta patrones en los datos"""
        if not datos:
            return {}
        
        patrones = {}
        
        # Patrones temporales
        patrones["temporales"] = self._detectar_patrones_temporales(datos)
        
        # Patrones de valores faltantes
        patrones["valores_faltantes"] = self._detectar_patrones_faltantes(datos)
        
        # Patrones de distribución
        patrones["distribucion"] = self._detectar_patrones_distribucion(datos)
        
        return patrones
    
    def _detectar_patrones_temporales(self, datos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detecta patrones temporales en los datos"""
        # Implementación básica - buscar columnas de fecha
        columnas_fecha = []
        for columna in datos[0].keys():
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores and isinstance(valores[0], str):
                # Verificar si parece fecha
                if any("-" in str(v) and len(str(v).split("-")) == 3 for v in valores):
                    columnas_fecha.append(columna)
        
        return {
            "columnas_fecha_detectadas": columnas_fecha,
            "total_columnas_temporales": len(columnas_fecha)
        }
    
    def _detectar_patrones_faltantes(self, datos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detecta patrones en valores faltantes"""
        if not datos:
            return {}
        
        columnas = list(datos[0].keys())
        patrones = {}
        
        for columna in columnas:
            valores = [fila[columna] for fila in datos]
            valores_faltantes = [i for i, v in enumerate(valores) if v is None]
            
            if valores_faltantes:
                # Verificar si hay patrones (ej: faltantes consecutivos)
                consecutivos = 0
                max_consecutivos = 0
                for i in range(len(valores_faltantes) - 1):
                    if valores_faltantes[i+1] - valores_faltantes[i] == 1:
                        consecutivos += 1
                        max_consecutivos = max(max_consecutivos, consecutivos)
                    else:
                        consecutivos = 0
                
                patrones[columna] = {
                    "total_faltantes": len(valores_faltantes),
                    "max_consecutivos": max_consecutivos,
                    "porcentaje_faltantes": round((len(valores_faltantes) / len(valores)) * 100, 2)
                }
        
        return patrones
    
    def _detectar_patrones_distribucion(self, datos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detecta patrones en la distribución de los datos"""
        if not datos:
            return {}
        
        columnas_numericas = []
        for columna in datos[0].keys():
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if valores and all(isinstance(v, (int, float)) for v in valores):
                columnas_numericas.append(columna)
        
        patrones = {}
        for columna in columnas_numericas:
            valores = [fila[columna] for fila in datos if fila[columna] is not None]
            if len(valores) >= 10:  # Necesitamos suficientes datos
                # Detectar si la distribución es normal
                media = sum(valores) / len(valores)
                desv = math.sqrt(sum((x - media) ** 2 for x in valores) / len(valores))
                
                # Regla empírica del 68-95-99.7
                dentro_1sd = sum(1 for x in valores if abs(x - media) <= desv)
                dentro_2sd = sum(1 for x in valores if abs(x - media) <= 2*desv)
                dentro_3sd = sum(1 for x in valores if abs(x - media) <= 3*desv)
                
                porcentaje_1sd = (dentro_1sd / len(valores)) * 100
                porcentaje_2sd = (dentro_2sd / len(valores)) * 100
                porcentaje_3sd = (dentro_3sd / len(valores)) * 100
                
                # Evaluar normalidad
                normal_1sd = abs(porcentaje_1sd - 68.27) < 10
                normal_2sd = abs(porcentaje_2sd - 95.45) < 10
                normal_3sd = abs(porcentaje_3sd - 99.73) < 10
                
                patrones[columna] = {
                    "tamaño_muestra": len(valores),
                    "porcentaje_1sd": round(porcentaje_1sd, 2),
                    "porcentaje_2sd": round(porcentaje_2sd, 2),
                    "porcentaje_3sd": round(porcentaje_3sd, 2),
                    "parece_normal": normal_1sd and normal_2sd and normal_3sd
                }
        
        return patrones
    
    def _generar_insights(self, datos: List[Dict[str, Any]]) -> List[str]:
        """Genera insights automáticos basados en el análisis"""
        insights = []
        
        if not datos:
            return insights
        
        # Insight sobre completitud
        completitud_general = self.resumenes_columnas.get("completitud_general", 0)
        if completitud_general < 80:
            insights.append(f"⚠️ Completitud general baja ({completitud_general}%). Considerar estrategias de imputación.")
        
        # Insights sobre outliers
        for columna, resumen in self.resumenes_columnas.items():
            if resumen.tipo in ["int", "float"]:
                outliers = resumen.estadisticas.get("outliers", 0)
                if outliers > 0:
                    porcentaje_outliers = (outliers / resumen.valores_validos) * 100
                    if porcentaje_outliers > 5:
                        insights.append(f"🔍 Columna '{columna}' tiene {outliers} outliers ({porcentaje_outliers:.1f}%). Considerar limpieza.")
        
        # Insights sobre correlaciones
        correlaciones_fuertes = {k: v for k, v in self.correlaciones.items() if abs(v) > 0.7}
        if correlaciones_fuertes:
            insights.append(f"📊 Se detectaron {len(correlaciones_fuertes)} correlaciones fuertes. Considerar reducción de dimensionalidad.")
        
        # Insights sobre valores faltantes
        columnas_con_faltantes = [col for col, res in self.resumenes_columnas.items() if res.porcentaje_faltantes > 20]
        if columnas_con_faltantes:
            insights.append(f"❌ Columnas con muchos valores faltantes: {', '.join(columnas_con_faltantes[:3])}")
        
        return insights

if __name__ == "__main__":
    print("🧹 Limpieza y Exploración de Datos (EDA)")
    print("=" * 60)
    
    # Crear datasets de ejemplo
    from fundamentos_preprocesamiento import GeneradorDatasetEjemplo
    
    generador = GeneradorDatasetEjemplo()
    dataset_ventas = generador.generar_dataset_ventas(50)
    dataset_clientes = generador.generar_dataset_clientes(30)
    
    print(f"📊 Datasets creados:")
    print(f"  • Ventas: {len(dataset_ventas)} filas")
    print(f"  • Clientes: {len(dataset_clientes)} filas")
    
    # 1. Limpieza de datos
    print("\n🧹 LIMPIEZA DE DATOS:")
    limpiador = LimpiadorDatos()
    
    ventas_limpias = limpiador.limpiar_dataset(dataset_ventas)
    resumen_limpieza = limpiador.obtener_resumen_limpieza()
    
    print(f"  Resumen de limpieza:")
    for transformacion in resumen_limpieza["transformaciones"]:
        print(f"    • {transformacion['descripcion']}")
    
    # 2. Exploración de datos
    print("\n🔍 EXPLORACIÓN DE DATOS:")
    explorador = ExploradorDatos()
    
    resultado_eda = explorador.explorar_dataset(ventas_limpias)
    
    print(f"  Resumen general:")
    resumen = resultado_eda["resumen_general"]
    print(f"    • Filas: {resumen['total_filas']}")
    print(f"    • Columnas: {resumen['total_columnas']}")
    print(f"    • Completitud: {resumen['completitud_general']}%")
    
    print(f"  Análisis de columnas:")
    for columna, resumen_col in resultado_eda["resumenes_columnas"].items():
        print(f"    • {columna}: {resumen_col.tipo}, {resumen_col.porcentaje_faltantes}% faltantes")
    
    print(f"  Correlaciones detectadas: {len(resultado_eda['correlaciones'])}")
    
    print(f"  Insights generados:")
    for insight in resultado_eda["insights"]:
        print(f"    • {insight}")
    
    print("\n🎉 ¡Limpieza y exploración completadas!")
    print("\n📁 Próximos archivos a crear:")
    print("  • transformacion_features.py")
    print("  • encoding_categoricas.py")
    print("  • feature_engineering.py")
    print("  • pipelines_preprocesamiento.py")
    print("  • ejercicios_practicos.py")

