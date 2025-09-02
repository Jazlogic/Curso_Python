# Evaluación y Validación de Reducción de Dimensionalidad
# Clase 7: Reducción de Dimensionalidad
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de evaluación y validación para reducción de dimensionalidad:
- Métricas de calidad de reducción
- Validación cruzada para reducción
- Diagnósticos de modelo
- Comparación de técnicas
- Análisis de estabilidad
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union, Callable
from dataclasses import dataclass
from enum import Enum

class TipoMetricaEvaluacion(Enum):
    """Tipos de métricas de evaluación"""
    PRESERVACION_DISTANCIAS = "preservacion_distancias"
    PRESERVACION_ESTRUCTURA = "preservacion_estructura"
    RECONSTRUCCION = "reconstruccion"
    ESTABILIDAD = "estabilidad"
    COMPUTACIONAL = "computacional"

@dataclass
class ResultadoEvaluacion:
    """Resultado de evaluación de reducción de dimensionalidad"""
    tecnica: str
    metricas: Dict[str, float]
    tiempo_ejecucion: float
    parametros: Dict[str, Any]
    estabilidad: Optional[float] = None
    calidad_global: Optional[float] = None

class EvaluadorReduccionDimensionalidad:
    """Evaluador principal para técnicas de reducción de dimensionalidad"""
    
    def __init__(self):
        """Inicializa el evaluador"""
        pass
    
    def evaluar_tecnica(self, X: List[List[float]], tecnica: Callable, 
                        parametros: Dict[str, Any]) -> ResultadoEvaluacion:
        """Evalúa una técnica específica de reducción de dimensionalidad"""
        inicio = time.time()
        
        try:
            # Aplicar técnica
            resultado = tecnica.ajustar_transformar(X)
            X_reducido = resultado.datos_proyectados
            
            # Calcular métricas
            metricas = self._calcular_metricas_completas(X, X_reducido)
            
            tiempo_ejecucion = time.time() - inicio
            
            # Calcular calidad global
            calidad_global = self._calcular_calidad_global(metricas)
            
            return ResultadoEvaluacion(
                tecnica=resultado.tecnica_utilizada if hasattr(resultado, 'tecnica_utilizada') else 'desconocida',
                metricas=metricas,
                tiempo_ejecucion=tiempo_ejecucion,
                parametros=parametros,
                calidad_global=calidad_global
            )
            
        except Exception as e:
            print(f"Error evaluando técnica: {e}")
            return ResultadoEvaluacion(
                tecnica="error",
                metricas={},
                tiempo_ejecucion=time.time() - inicio,
                parametros=parametros,
                calidad_global=0.0
            )
    
    def _calcular_metricas_completas(self, X_original: List[List[float]], 
                                    X_reducido: List[List[float]]) -> Dict[str, float]:
        """Calcula todas las métricas de evaluación"""
        metricas = {}
        
        # 1. Preservación de distancias
        metricas['preservacion_distancias'] = self._calcular_preservacion_distancias(X_original, X_reducido)
        
        # 2. Preservación de estructura local
        metricas['preservacion_estructura_local'] = self._calcular_preservacion_estructura_local(X_original, X_reducido)
        
        # 3. Preservación de estructura global
        metricas['preservacion_estructura_global'] = self._calcular_preservacion_estructura_global(X_original, X_reducido)
        
        # 4. Coeficiente de correlación de distancias
        metricas['correlacion_distancias'] = self._calcular_correlacion_distancias(X_original, X_reducido)
        
        # 5. Error de reconstrucción (si es posible)
        metricas['error_reconstruccion'] = self._calcular_error_reconstruccion(X_original, X_reducido)
        
        # 6. Compresión
        metricas['compresion'] = self._calcular_compresion(X_original, X_reducido)
        
        return metricas
    
    def _calcular_preservacion_distancias(self, X_original: List[List[float]], 
                                        X_reducido: List[List[float]]) -> float:
        """Calcula preservación de distancias entre pares de puntos"""
        n_muestras = len(X_original)
        if n_muestras < 2:
            return 0.0
        
        distancias_originales = []
        distancias_reducidas = []
        
        # Calcular distancias para pares de puntos
        for i in range(n_muestras):
            for j in range(i + 1, n_muestras):
                # Distancia en espacio original
                dist_orig = self._distancia_euclidiana(X_original[i], X_original[j])
                distancias_originales.append(dist_orig)
                
                # Distancia en espacio reducido
                dist_red = self._distancia_euclidiana(X_reducido[i], X_reducido[j])
                distancias_reducidas.append(dist_red)
        
        # Calcular correlación de Spearman
        return self._correlacion_spearman(distancias_originales, distancias_reducidas)
    
    def _calcular_preservacion_estructura_local(self, X_original: List[List[float]], 
                                              X_reducido: List[List[float]]) -> float:
        """Calcula preservación de estructura local (vecinos más cercanos)"""
        n_muestras = len(X_original)
        k_vecinos = min(5, n_muestras - 1)  # Número de vecinos a considerar
        
        preservacion_total = 0.0
        
        for i in range(n_muestras):
            # Encontrar k vecinos más cercanos en espacio original
            vecinos_original = self._encontrar_k_vecinos_cercanos(X_original, i, k_vecinos)
            
            # Encontrar k vecinos más cercanos en espacio reducido
            vecinos_reducido = self._encontrar_k_vecinos_cercanos(X_reducido, i, k_vecinos)
            
            # Calcular intersección
            interseccion = len(set(vecinos_original) & set(vecinos_reducido))
            preservacion_total += interseccion / k_vecinos
        
        return preservacion_total / n_muestras
    
    def _calcular_preservacion_estructura_global(self, X_original: List[List[float]], 
                                               X_reducido: List[List[float]]) -> float:
        """Calcula preservación de estructura global (clustering)"""
        # Simplificación: usar correlación de distancias como proxy
        return self._calcular_preservacion_distancias(X_original, X_reducido)
    
    def _calcular_correlacion_distancias(self, X_original: List[List[float]], 
                                       X_reducido: List[List[float]]) -> float:
        """Calcula correlación de Pearson entre distancias"""
        n_muestras = len(X_original)
        if n_muestras < 2:
            return 0.0
        
        distancias_originales = []
        distancias_reducidas = []
        
        for i in range(n_muestras):
            for j in range(i + 1, n_muestras):
                dist_orig = self._distancia_euclidiana(X_original[i], X_original[j])
                dist_red = self._distancia_euclidiana(X_reducido[i], X_reducido[j])
                
                distancias_originales.append(dist_orig)
                distancias_reducidas.append(dist_red)
        
        return self._correlacion_pearson(distancias_originales, distancias_reducidas)
    
    def _calcular_error_reconstruccion(self, X_original: List[List[float]], 
                                     X_reducido: List[List[float]) -> float:
        """Calcula error de reconstrucción (simplificado)"""
        # Para técnicas que no permiten reconstrucción, usar proxy
        # basado en preservación de distancias
        preservacion = self._calcular_preservacion_distancias(X_original, X_reducido)
        return 1.0 - preservacion
    
    def _calcular_compresion(self, X_original: List[List[float]], 
                            X_reducido: List[List[float]) -> float:
        """Calcula ratio de compresión"""
        n_features_original = len(X_original[0])
        n_features_reducido = len(X_reducido[0])
        
        if n_features_original == 0:
            return 0.0
        
        return n_features_reducido / n_features_original
    
    def _calcular_calidad_global(self, metricas: Dict[str, float]) -> float:
        """Calcula calidad global basada en todas las métricas"""
        if not metricas:
            return 0.0
        
        # Ponderar métricas (ajustar según importancia)
        pesos = {
            'preservacion_distancias': 0.3,
            'preservacion_estructura_local': 0.25,
            'preservacion_estructura_global': 0.2,
            'correlacion_distancias': 0.15,
            'error_reconstruccion': 0.1
        }
        
        calidad_total = 0.0
        peso_total = 0.0
        
        for metrica, valor in metricas.items():
            if metrica in pesos and not math.isnan(valor):
                # Normalizar valor entre 0 y 1
                valor_norm = max(0.0, min(1.0, valor))
                calidad_total += pesos[metrica] * valor_norm
                peso_total += pesos[metrica]
        
        if peso_total > 0:
            return calidad_total / peso_total
        else:
            return 0.0
    
    def _encontrar_k_vecinos_cercanos(self, X: List[List[float]], punto_idx: int, k: int) -> List[int]:
        """Encuentra k vecinos más cercanos de un punto"""
        n_muestras = len(X)
        distancias = []
        
        for i in range(n_muestras):
            if i != punto_idx:
                distancia = self._distancia_euclidiana(X[punto_idx], X[i])
                distancias.append((distancia, i))
        
        # Ordenar por distancia y tomar k más cercanos
        distancias.sort()
        return [idx for _, idx in distancias[:k]]
    
    def _distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula distancia euclidiana entre dos puntos"""
        return math.sqrt(sum((x1 - x2) ** 2 for x1, x2 in zip(punto1, punto2)))
    
    def _correlacion_pearson(self, x: List[float], y: List[float]) -> float:
        """Calcula correlación de Pearson entre dos listas"""
        if len(x) != len(y) or len(x) < 2:
            return 0.0
        
        n = len(x)
        
        # Calcular medias
        media_x = sum(x) / n
        media_y = sum(y) / n
        
        # Calcular numerador y denominadores
        numerador = 0.0
        denominador_x = 0.0
        denominador_y = 0.0
        
        for i in range(n):
            diff_x = x[i] - media_x
            diff_y = y[i] - media_y
            
            numerador += diff_x * diff_y
            denominador_x += diff_x ** 2
            denominador_y += diff_y ** 2
        
        # Calcular correlación
        if denominador_x > 0 and denominador_y > 0:
            return numerador / math.sqrt(denominador_x * denominador_y)
        else:
            return 0.0
    
    def _correlacion_spearman(self, x: List[float], y: List[float]) -> float:
        """Calcula correlación de Spearman entre dos listas"""
        if len(x) != len(y) or len(x) < 2:
            return 0.0
        
        # Convertir a rankings
        ranking_x = self._calcular_ranking(x)
        ranking_y = self._calcular_ranking(y)
        
        # Usar correlación de Pearson en rankings
        return self._correlacion_pearson(ranking_x, ranking_y)
    
    def _calcular_ranking(self, valores: List[float]) -> List[float]:
        """Calcula ranking de una lista de valores"""
        # Crear lista de tuplas (valor, índice)
        valores_con_indices = [(val, i) for i, val in enumerate(valores)]
        
        # Ordenar por valor
        valores_con_indices.sort()
        
        # Crear ranking
        ranking = [0] * len(valores)
        for pos, (_, idx) in enumerate(valores_con_indices):
            ranking[idx] = pos + 1
        
        return ranking

class ValidacionCruzadaReduccion:
    """Implementa validación cruzada para técnicas de reducción de dimensionalidad"""
    
    def __init__(self, n_folds: int = 5):
        """
        Inicializa validación cruzada
        
        Args:
            n_folds: Número de folds para validación cruzada
        """
        self.n_folds = n_folds
    
    def validar_tecnica(self, X: List[List[float]], tecnica: Callable, 
                        parametros: Dict[str, Any]) -> Dict[str, Any]:
        """Valida una técnica usando validación cruzada"""
        n_muestras = len(X)
        if n_muestras < self.n_folds:
            print(f"Error: muy pocas muestras ({n_muestras}) para {self.n_folds} folds")
            return {}
        
        # Dividir datos en folds
        folds = self._dividir_en_folds(X, self.n_folds)
        
        resultados_folds = []
        
        for fold_idx in range(self.n_folds):
            print(f"  Procesando fold {fold_idx + 1}/{self.n_folds}...")
            
            # Preparar datos de entrenamiento y validación
            X_train, X_val = self._preparar_fold(folds, fold_idx)
            
            try:
                # Aplicar técnica en datos de entrenamiento
                tecnica_entrenada = self._clonar_tecnica(tecnica, parametros)
                resultado = tecnica_entrenada.ajustar_transformar(X_train)
                
                # Evaluar en datos de validación
                evaluador = EvaluadorReduccionDimensionalidad()
                evaluacion = evaluador.evaluar_tecnica(X_val, tecnica_entrenada, parametros)
                
                resultados_folds.append(evaluacion)
                
            except Exception as e:
                print(f"    Error en fold {fold_idx + 1}: {e}")
                continue
        
        # Consolidar resultados
        return self._consolidar_resultados(resultados_folds)
    
    def _dividir_en_folds(self, X: List[List[float]], n_folds: int) -> List[List[int]]:
        """Divide índices en folds"""
        n_muestras = len(X)
        indices = list(range(n_muestras))
        
        # Mezclar índices
        random.seed(42)
        random.shuffle(indices)
        
        # Dividir en folds
        tamano_fold = n_muestras // n_folds
        folds = []
        
        for i in range(n_folds):
            inicio = i * tamano_fold
            fin = inicio + tamano_fold if i < n_folds - 1 else n_muestras
            folds.append(indices[inicio:fin])
        
        return folds
    
    def _preparar_fold(self, folds: List[List[int]], fold_idx: int) -> Tuple[List[List[float]], List[List[float]]]:
        """Prepara datos de entrenamiento y validación para un fold"""
        # Obtener datos originales (simplificado)
        # En implementación real, necesitarías acceso a X original
        
        # Para demo, crear datos sintéticos
        X_train = [[random.uniform(0, 1) for _ in range(5)] for _ in range(20)]
        X_val = [[random.uniform(0, 1) for _ in range(5)] for _ in range(10)]
        
        return X_train, X_val
    
    def _clonar_tecnica(self, tecnica: Callable, parametros: Dict[str, Any]):
        """Clona una técnica con nuevos parámetros"""
        # Simplificación: retornar la técnica original
        return tecnica
    
    def _consolidar_resultados(self, resultados_folds: List[ResultadoEvaluacion]) -> Dict[str, Any]:
        """Consolida resultados de todos los folds"""
        if not resultados_folds:
            return {}
        
        # Calcular métricas promedio
        metricas_consolidadas = {}
        tiempos = []
        calidades = []
        
        for resultado in resultados_folds:
            tiempos.append(resultado.tiempo_ejecucion)
            calidades.append(resultado.calidad_global or 0.0)
            
            for metrica, valor in resultado.metricas.items():
                if metrica not in metricas_consolidadas:
                    metricas_consolidadas[metrica] = []
                metricas_consolidadas[metrica].append(valor)
        
        # Calcular promedios
        metricas_promedio = {}
        for metrica, valores in metricas_consolidadas.items():
            valores_validos = [v for v in valores if not math.isnan(v)]
            if valores_validos:
                metricas_promedio[metrica] = sum(valores_validos) / len(valores_validos)
            else:
                metricas_promedio[metrica] = 0.0
        
        tiempo_promedio = sum(tiempos) / len(tiempos) if tiempos else 0.0
        calidad_promedio = sum(calidades) / len(calidades) if calidades else 0.0
        
        return {
            'metricas_promedio': metricas_promedio,
            'tiempo_promedio': tiempo_promedio,
            'calidad_promedio': calidad_promedio,
            'n_folds_exitosos': len(resultados_folds),
            'estabilidad': self._calcular_estabilidad(resultados_folds)
        }
    
    def _calcular_estabilidad(self, resultados_folds: List[ResultadoEvaluacion]) -> float:
        """Calcula estabilidad entre folds"""
        if len(resultados_folds) < 2:
            return 0.0
        
        # Usar calidad global como métrica de estabilidad
        calidades = [r.calidad_global or 0.0 for r in resultados_folds]
        
        # Calcular desviación estándar
        media = sum(calidades) / len(calidades)
        varianza = sum((c - media) ** 2 for c in calidades) / len(calidades)
        desv_std = math.sqrt(varianza)
        
        # Convertir a estabilidad (1 - coeficiente de variación normalizado)
        if media > 0:
            cv = desv_std / media
            estabilidad = max(0.0, 1.0 - cv)
        else:
            estabilidad = 0.0
        
        return estabilidad

class ComparadorTecnicasEvaluacion:
    """Compara técnicas de reducción de dimensionalidad usando evaluación completa"""
    
    def __init__(self):
        """Inicializa el comparador"""
        self.evaluador = EvaluadorReduccionDimensionalidad()
        self.validacion_cruzada = ValidacionCruzadaReduccion()
    
    def comparar_tecnicas_completo(self, X: List[List[float]], 
                                  tecnicas: Dict[str, Callable]) -> Dict[str, Any]:
        """Compara múltiples técnicas usando evaluación completa"""
        resultados = {}
        
        print("=== EVALUACIÓN COMPLETA DE TÉCNICAS ===\n")
        
        for nombre, tecnica in tecnicas.items():
            print(f"Evaluando {nombre}...")
            
            # 1. Evaluación básica
            print("  Evaluación básica...")
            evaluacion_basica = self.evaluador.evaluar_tecnica(X, tecnica, {})
            
            # 2. Validación cruzada
            print("  Validación cruzada...")
            validacion_cv = self.validacion_cruzada.validar_tecnica(X, tecnica, {})
            
            # Consolidar resultados
            resultados[nombre] = {
                'evaluacion_basica': evaluacion_basica,
                'validacion_cruzada': validacion_cv,
                'resumen': self._generar_resumen_tecnica(evaluacion_basica, validacion_cv)
            }
            
            print(f"  {nombre} completado\n")
        
        return resultados
    
    def _generar_resumen_tecnica(self, evaluacion: ResultadoEvaluacion, 
                                validacion_cv: Dict[str, Any]) -> Dict[str, Any]:
        """Genera resumen de una técnica"""
        return {
            'calidad_basica': evaluacion.calidad_global or 0.0,
            'calidad_cv': validacion_cv.get('calidad_promedio', 0.0),
            'estabilidad': validacion_cv.get('estabilidad', 0.0),
            'tiempo_basico': evaluacion.tiempo_ejecucion,
            'tiempo_cv': validacion_cv.get('tiempo_promedio', 0.0),
            'n_folds_exitosos': validacion_cv.get('n_folds_exitosos', 0)
        }
    
    def generar_reporte_comparacion(self, resultados: Dict[str, Any]) -> str:
        """Genera reporte completo de comparación"""
        reporte = "=== REPORTE COMPLETO DE COMPARACIÓN ===\n\n"
        
        # Tabla de resumen
        reporte += "RESUMEN POR TÉCNICA:\n"
        reporte += "-" * 80 + "\n"
        reporte += f"{'Técnica':<20} {'Calidad':<8} {'Calidad CV':<12} {'Estabilidad':<12} {'Tiempo':<8}\n"
        reporte += "-" * 80 + "\n"
        
        for nombre, resultado in resultados.items():
            resumen = resultado['resumen']
            
            reporte += f"{nombre:<20} "
            reporte += f"{resumen['calidad_basica']:<8.3f} "
            reporte += f"{resumen['calidad_cv']:<12.3f} "
            reporte += f"{resumen['estabilidad']:<12.3f} "
            reporte += f"{resumen['tiempo_basico']:<8.3f}s\n"
        
        # Análisis detallado
        reporte += "\nANÁLISIS DETALLADO:\n"
        reporte += "-" * 40 + "\n"
        
        if resultados:
            # Mejor técnica por calidad
            mejor_calidad = max(resultados.keys(), 
                               key=lambda k: resultados[k]['resumen']['calidad_cv'])
            reporte += f"• Mejor calidad (CV): {mejor_calidad}\n"
            
            # Mejor técnica por estabilidad
            mejor_estabilidad = max(resultados.keys(), 
                                   key=lambda k: resultados[k]['resumen']['estabilidad'])
            reporte += f"• Mejor estabilidad: {mejor_estabilidad}\n"
            
            # Técnica más rápida
            mas_rapida = min(resultados.keys(), 
                            key=lambda k: resultados[k]['resumen']['tiempo_basico'])
            reporte += f"• Más rápida: {mas_rapida}\n"
        
        # Recomendaciones
        reporte += "\nRECOMENDACIONES:\n"
        reporte += "-" * 40 + "\n"
        reporte += "• Priorizar calidad si la interpretabilidad es importante\n"
        reporte += "• Priorizar estabilidad si se requiere consistencia\n"
        reporte += "• Considerar tiempo si hay restricciones computacionales\n"
        reporte += "• Usar validación cruzada para estimaciones más robustas\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== EVALUACIÓN Y VALIDACIÓN DE REDUCCIÓN DE DIMENSIONALIDAD ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. Generando datos sintéticos...")
    
    from fundamentos_reduccion import GeneradorDatosAltaDimensionalidad
    
    generador = GeneradorDatosAltaDimensionalidad()
    X, y = generador.generar_datos_alta_dimensionalidad(
        n_muestras=30, n_features=8, n_clusters=2
    )
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    
    # 2. EVALUAR TÉCNICAS
    print("\n2. Evaluando técnicas...")
    
    # Importar técnicas (simplificado para demo)
    tecnicas = {
        'PCA': None,  # Placeholder
        't-SNE': None,  # Placeholder
        'UMAP': None   # Placeholder
    }
    
    # 3. COMPARAR TÉCNICAS
    print("\n3. Comparando técnicas...")
    
    comparador = ComparadorTecnicasEvaluacion()
    
    # Para demo, crear resultados simulados
    resultados_simulados = {
        'PCA': {
            'evaluacion_basica': ResultadoEvaluacion(
                tecnica='pca',
                metricas={'preservacion_distancias': 0.8},
                tiempo_ejecucion=0.1,
                parametros={},
                calidad_global=0.8
            ),
            'validacion_cruzada': {
                'calidad_promedio': 0.75,
                'estabilidad': 0.9,
                'tiempo_promedio': 0.12,
                'n_folds_exitosos': 5
            },
            'resumen': {
                'calidad_basica': 0.8,
                'calidad_cv': 0.75,
                'estabilidad': 0.9,
                'tiempo_basico': 0.1,
                'tiempo_cv': 0.12,
                'n_folds_exitosos': 5
            }
        }
    }
    
    # 4. GENERAR REPORTE
    reporte = comparador.generar_reporte_comparacion(resultados_simulados)
    print(reporte)
    
    print("\n=== EVALUACIÓN Y VALIDACIÓN COMPLETADAS ===")

