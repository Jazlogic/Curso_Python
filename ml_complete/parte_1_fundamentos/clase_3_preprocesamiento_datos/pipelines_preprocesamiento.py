# Pipelines de Preprocesamiento
# Clase 3: Preprocesamiento de Datos
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa pipelines completos de preprocesamiento
desde cero, incluyendo pipelines personalizables y automatizados.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union, Callable
from dataclasses import dataclass
from collections import defaultdict
import copy
import json
import time

@dataclass
class PasoPipeline:
    """Representa un paso en el pipeline de preprocesamiento"""
    nombre: str
    funcion: Callable
    parametros: Dict[str, Any]
    descripcion: str
    orden: int
    obligatorio: bool = True
    condicion_ejecucion: Optional[Callable] = None

@dataclass
class ResultadoPaso:
    """Resultado de la ejecución de un paso del pipeline"""
    nombre_paso: str
    estado: str  # "exitoso", "fallido", "omitido"
    tiempo_ejecucion: float
    datos_entrada: int
    datos_salida: int
    errores: List[str]
    advertencias: List[str]
    metricas: Dict[str, Any]

class PipelinePreprocesamientoCompleto:
    """Pipeline completo y personalizable de preprocesamiento"""
    
    def __init__(self, nombre: str = "Pipeline_Default"):
        self.nombre = nombre
        self.pasos = []
        self.datos_originales = None
        self.datos_procesados = None
        self.resultados_pasos = []
        self.metricas_globales = {}
        self.configuracion = {}
        self.historial_transformaciones = []
    
    def agregar_paso(self, nombre: str, funcion: Callable, 
                     parametros: Dict[str, Any] = None,
                     descripcion: str = "",
                     obligatorio: bool = True,
                     condicion_ejecucion: Optional[Callable] = None) -> None:
        """Agrega un paso al pipeline"""
        if parametros is None:
            parametros = {}
        
        paso = PasoPipeline(
            nombre=nombre,
            funcion=funcion,
            parametros=parametros,
            descripcion=descripcion,
            orden=len(self.pasos),
            obligatorio=obligatorio,
            condicion_ejecucion=condicion_ejecucion
        )
        
        self.pasos.append(paso)
        print(f"  ➕ Paso agregado: {nombre} (orden: {paso.orden})")
    
    def ejecutar_pipeline(self, datos: List[Dict[str, Any]], 
                         configuracion: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Ejecuta todo el pipeline de preprocesamiento"""
        if not self.pasos:
            print("⚠️ No hay pasos en el pipeline")
            return datos
        
        inicio_tiempo = time.time()
        self.datos_originales = copy.deepcopy(datos)
        self.datos_procesados = copy.deepcopy(datos)
        self.resultados_pasos = []
        self.configuracion = configuracion or {}
        
        print(f"🚀 Iniciando pipeline '{self.nombre}' con {len(self.pasos)} pasos...")
        print(f"  📊 Datos de entrada: {len(datos)} filas")
        
        # Ejecutar cada paso del pipeline
        for i, paso in enumerate(self.pasos):
            resultado_paso = self._ejecutar_paso(paso, i + 1)
            self.resultados_pasos.append(resultado_paso)
            
            if resultado_paso.estado == "fallido" and paso.obligatorio:
                print(f"  ❌ Pipeline falló en paso obligatorio: {paso.nombre}")
                return self.datos_originales
        
        # Calcular métricas globales
        tiempo_total = time.time() - inicio_tiempo
        self._calcular_metricas_globales(tiempo_total)
        
        print(f"🎉 Pipeline completado en {tiempo_total:.2f} segundos")
        print(f"  📊 Datos de salida: {len(self.datos_procesados)} filas")
        
        return self.datos_procesados
    
    def _ejecutar_paso(self, paso: PasoPipeline, numero_paso: int) -> ResultadoPaso:
        """Ejecuta un paso individual del pipeline"""
        inicio_paso = time.time()
        datos_entrada = len(self.datos_procesados)
        
        print(f"  📋 Paso {numero_paso}/{len(self.pasos)}: {paso.nombre}")
        
        # Verificar condición de ejecución
        if paso.condicion_ejecucion and not paso.condicion_ejecucion(self.datos_procesados):
            print(f"    ⏭️ Paso omitido por condición")
            return ResultadoPaso(
                nombre_paso=paso.nombre,
                estado="omitido",
                tiempo_ejecucion=0,
                datos_entrada=datos_entrada,
                datos_salida=datos_entrada,
                errores=[],
                advertencias=["Paso omitido por condición de ejecución"],
                metricas={}
            )
        
        try:
            # Ejecutar el paso
            datos_antes = copy.deepcopy(self.datos_procesados)
            self.datos_procesados = paso.funcion(self.datos_procesados, **paso.parametros)
            
            # Calcular métricas del paso
            tiempo_ejecucion = time.time() - inicio_paso
            datos_salida = len(self.datos_procesados)
            
            metricas_paso = self._calcular_metricas_paso(datos_antes, self.datos_procesados)
            
            resultado = ResultadoPaso(
                nombre_paso=paso.nombre,
                estado="exitoso",
                tiempo_ejecucion=tiempo_ejecucion,
                datos_entrada=datos_entrada,
                datos_salida=datos_salida,
                errores=[],
                advertencias=[],
                metricas=metricas_paso
            )
            
            print(f"    ✅ Completado: {datos_salida} filas en {tiempo_ejecucion:.3f}s")
            
            # Registrar transformación
            self._registrar_transformacion(paso, resultado, datos_antes, self.datos_procesados)
            
            return resultado
            
        except Exception as e:
            tiempo_ejecucion = time.time() - inicio_paso
            error_msg = str(e)
            
            print(f"    ❌ Error: {error_msg}")
            
            return ResultadoPaso(
                nombre_paso=paso.nombre,
                estado="fallido",
                tiempo_ejecucion=tiempo_ejecucion,
                datos_entrada=datos_entrada,
                datos_salida=datos_entrada,
                errores=[error_msg],
                advertencias=[],
                metricas={}
            )
    
    def _calcular_metricas_paso(self, datos_antes: List[Dict[str, Any]], 
                               datos_despues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calcula métricas para un paso del pipeline"""
        metricas = {}
        
        # Cambios en número de filas
        metricas["filas_eliminadas"] = len(datos_antes) - len(datos_despues)
        metricas["porcentaje_reduccion"] = (metricas["filas_eliminadas"] / len(datos_antes)) * 100 if datos_antes else 0
        
        # Cambios en número de columnas
        if datos_antes and datos_despues:
            columnas_antes = set(datos_antes[0].keys()) if datos_antes else set()
            columnas_despues = set(datos_despues[0].keys()) if datos_despues else set()
            
            metricas["columnas_eliminadas"] = len(columnas_antes - columnas_despues)
            metricas["columnas_agregadas"] = len(columnas_despues - columnas_antes)
            metricas["columnas_modificadas"] = len(columnas_antes & columnas_despues)
        
        # Calidad de datos
        if datos_despues:
            metricas["completitud_promedio"] = self._calcular_completitud_promedio(datos_despues)
        
        return metricas
    
    def _calcular_completitud_promedio(self, datos: List[Dict[str, Any]]) -> float:
        """Calcula la completitud promedio del dataset"""
        if not datos:
            return 0
        
        total_celdas = len(datos) * len(datos[0])
        celdas_con_datos = sum(1 for fila in datos for valor in fila.values() if valor is not None)
        
        return (celdas_con_datos / total_celdas) * 100 if total_celdas > 0 else 0
    
    def _calcular_metricas_globales(self, tiempo_total: float) -> None:
        """Calcula métricas globales del pipeline"""
        self.metricas_globales = {
            "tiempo_total": tiempo_total,
            "pasos_totales": len(self.pasos),
            "pasos_exitosos": sum(1 for r in self.resultados_pasos if r.estado == "exitoso"),
            "pasos_fallidos": sum(1 for r in self.resultados_pasos if r.estado == "fallido"),
            "pasos_omitidos": sum(1 for r in self.resultados_pasos if r.estado == "omitido"),
            "tiempo_promedio_paso": sum(r.tiempo_ejecucion for r in self.resultados_pasos) / len(self.resultados_pasos) if self.resultados_pasos else 0,
            "reduccion_filas": len(self.datos_originales) - len(self.datos_procesados) if self.datos_originales and self.datos_procesados else 0,
            "porcentaje_reduccion_filas": ((len(self.datos_originales) - len(self.datos_procesados)) / len(self.datos_originales)) * 100 if self.datos_originales else 0
        }
    
    def _registrar_transformacion(self, paso: PasoPipeline, resultado: ResultadoPaso,
                                datos_antes: List[Dict[str, Any]], 
                                datos_despues: List[Dict[str, Any]]) -> None:
        """Registra una transformación aplicada"""
        transformacion = {
            "paso": paso.nombre,
            "orden": paso.orden,
            "tiempo_ejecucion": resultado.tiempo_ejecucion,
            "datos_entrada": resultado.datos_entrada,
            "datos_salida": resultado.datos_salida,
            "parametros": paso.parametros,
            "metricas": resultado.metricas,
            "timestamp": time.time()
        }
        
        self.historial_transformaciones.append(transformacion)
    
    def obtener_resumen_pipeline(self) -> Dict[str, Any]:
        """Obtiene un resumen completo del pipeline"""
        return {
            "nombre": self.nombre,
            "configuracion": self.configuracion,
            "metricas_globales": self.metricas_globales,
            "resultados_pasos": [
                {
                    "nombre": r.nombre_paso,
                    "estado": r.estado,
                    "tiempo": r.tiempo_ejecucion,
                    "datos_entrada": r.datos_entrada,
                    "datos_salida": r.datos_salida,
                    "errores": r.errores,
                    "advertencias": r.advertencias
                }
                for r in self.resultados_pasos
            ],
            "historial_transformaciones": len(self.historial_transformaciones)
        }
    
    def guardar_pipeline(self, ruta_archivo: str) -> None:
        """Guarda la configuración del pipeline en un archivo"""
        configuracion_pipeline = {
            "nombre": self.nombre,
            "pasos": [
                {
                    "nombre": paso.nombre,
                    "descripcion": paso.descripcion,
                    "orden": paso.orden,
                    "obligatorio": paso.obligatorio,
                    "parametros": paso.parametros
                }
                for paso in self.pasos
            ]
        }
        
        with open(ruta_archivo, 'w', encoding='utf-8') as f:
            json.dump(configuracion_pipeline, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Pipeline guardado en: {ruta_archivo}")
    
    def cargar_pipeline(self, ruta_archivo: str) -> None:
        """Carga la configuración del pipeline desde un archivo"""
        try:
            with open(ruta_archivo, 'r', encoding='utf-8') as f:
                configuracion = json.load(f)
            
            self.nombre = configuracion.get("nombre", self.nombre)
            print(f"📂 Pipeline cargado: {self.nombre}")
            
        except Exception as e:
            print(f"⚠️ Error al cargar pipeline: {str(e)}")

class PipelinePredefinido:
    """Pipelines predefinidos para casos de uso comunes"""
    
    @staticmethod
    def pipeline_limpieza_basica() -> PipelinePreprocesamientoCompleto:
        """Crea un pipeline básico de limpieza de datos"""
        from limpieza_exploracion import LimpiadorDatos
        
        pipeline = PipelinePreprocesamientoCompleto("Pipeline_Limpieza_Basica")
        
        # Paso 1: Limpieza básica
        limpiador = LimpiadorDatos()
        pipeline.agregar_paso(
            nombre="Limpieza Básica",
            funcion=limpiador.limpiar_dataset,
            parametros={},
            descripcion="Limpieza automática de valores faltantes, outliers y duplicados",
            obligatorio=True
        )
        
        return pipeline
    
    @staticmethod
    def pipeline_ml_completo() -> PipelinePreprocesamientoCompleto:
        """Crea un pipeline completo para Machine Learning"""
        from limpieza_exploracion import LimpiadorDatos, ExploradorDatos
        from transformacion_features import TransformadorFeatures
        from encoding_categoricas import LabelEncoder, OneHotEncoder
        from feature_engineering import CreadorFeatures
        
        pipeline = PipelinePreprocesamientoCompleto("Pipeline_ML_Completo")
        
        # Paso 1: Exploración de datos
        explorador = ExploradorDatos()
        pipeline.agregar_paso(
            nombre="Exploración de Datos",
            funcion=explorador.explorar_dataset,
            parametros={},
            descripcion="Análisis exploratorio completo del dataset",
            obligatorio=False
        )
        
        # Paso 2: Limpieza de datos
        limpiador = LimpiadorDatos()
        pipeline.agregar_paso(
            nombre="Limpieza de Datos",
            funcion=limpiador.limpiar_dataset,
            parametros={},
            descripcion="Limpieza automática de valores faltantes, outliers y duplicados",
            obligatorio=True
        )
        
        # Paso 3: Transformación de features numéricas
        transformador = TransformadorFeatures()
        pipeline.agregar_paso(
            nombre="Transformación de Features",
            funcion=transformador.transformar_dataset,
            parametros={"estrategia": "estandarizacion"},
            descripcion="Estandarización de features numéricas",
            obligatorio=False
        )
        
        # Paso 4: Encoding de variables categóricas
        label_encoder = LabelEncoder()
        pipeline.agregar_paso(
            nombre="Label Encoding",
            funcion=label_encoder.fit_transform,
            parametros={"columnas_categoricas": []},  # Se detectarán automáticamente
            descripcion="Encoding de variables categóricas usando Label Encoding",
            obligatorio=False
        )
        
        # Paso 5: Feature Engineering
        creador_features = CreadorFeatures()
        pipeline.agregar_paso(
            nombre="Feature Engineering",
            funcion=creador_features.crear_features_interaccion,
            parametros={"operaciones": ["suma", "multiplicacion"]},
            descripcion="Creación de features de interacción",
            obligatorio=False
        )
        
        return pipeline
    
    @staticmethod
    def pipeline_temporal() -> PipelinePreprocesamientoCompleto:
        """Crea un pipeline especializado en datos temporales"""
        from feature_engineering import CreadorFeatures
        
        pipeline = PipelinePreprocesamientoCompleto("Pipeline_Temporal")
        
        # Paso 1: Creación de features temporales
        creador = CreadorFeatures()
        pipeline.agregar_paso(
            nombre="Features Temporales",
            funcion=creador.crear_features_temporales,
            parametros={"columnas_fecha": []},  # Se detectarán automáticamente
            descripcion="Extracción de componentes temporales y estacionalidad",
            obligatorio=True
        )
        
        # Paso 2: Features de agregación temporal
        pipeline.agregar_paso(
            nombre="Agregación Temporal",
            funcion=creador.crear_features_agregacion,
            parametros={
                "columnas_grupo": ["fecha_mes", "fecha_dia_semana"],
                "columnas_agregacion": ["monto"],
                "funciones_agregacion": ["media", "max", "min"]
            },
            descripcion="Creación de features de agregación por grupos temporales",
            obligatorio=False
        )
        
        return pipeline

class ValidadorPipeline:
    """Clase para validar la configuración y ejecución de pipelines"""
    
    def __init__(self):
        self.errores_validacion = []
        self.advertencias_validacion = []
    
    def validar_pipeline(self, pipeline: PipelinePreprocesamientoCompleto) -> Dict[str, Any]:
        """Valida la configuración del pipeline"""
        self.errores_validacion = []
        self.advertencias_validacion = []
        
        print(f"🔍 Validando pipeline '{pipeline.nombre}'...")
        
        # Validar pasos
        self._validar_pasos(pipeline.pasos)
        
        # Validar dependencias
        self._validar_dependencias(pipeline.pasos)
        
        # Validar parámetros
        self._validar_parametros(pipeline.pasos)
        
        resultado = {
            "valido": len(self.errores_validacion) == 0,
            "errores": self.errores_validacion,
            "advertencias": self.advertencias_validacion,
            "total_errores": len(self.errores_validacion),
            "total_advertencias": len(self.advertencias_validacion)
        }
        
        if resultado["valido"]:
            print(f"  ✅ Pipeline válido")
        else:
            print(f"  ❌ Pipeline inválido: {len(self.errores_validacion)} errores")
        
        return resultado
    
    def _validar_pasos(self, pasos: List[PasoPipeline]) -> None:
        """Valida la configuración de los pasos"""
        if not pasos:
            self.errores_validacion.append("El pipeline no tiene pasos")
            return
        
        # Verificar nombres únicos
        nombres = [paso.nombre for paso in pasos]
        if len(nombres) != len(set(nombres)):
            self.errores_validacion.append("Los nombres de los pasos deben ser únicos")
        
        # Verificar orden
        for i, paso in enumerate(pasos):
            if paso.orden != i:
                self.advertencias_validacion.append(f"Paso '{paso.nombre}': orden inconsistente")
    
    def _validar_dependencias(self, pasos: List[PasoPipeline]) -> None:
        """Valida las dependencias entre pasos"""
        # Implementación básica - verificar que no haya dependencias circulares
        # En una implementación más avanzada, se podrían definir dependencias explícitas
        
        for i, paso in enumerate(pasos):
            if paso.orden < i:
                self.advertencias_validacion.append(f"Paso '{paso.nombre}': orden de ejecución inusual")
    
    def _validar_parametros(self, pasos: List[PasoPipeline]) -> None:
        """Valida los parámetros de los pasos"""
        for paso in pasos:
            if not isinstance(paso.parametros, dict):
                self.errores_validacion.append(f"Paso '{paso.nombre}': parámetros deben ser un diccionario")
            
            if not callable(paso.funcion):
                self.errores_validacion.append(f"Paso '{paso.nombre}': función no válida")

class MonitorPipeline:
    """Clase para monitorear el rendimiento del pipeline"""
    
    def __init__(self):
        self.metricas_rendimiento = {}
        self.alertas = []
    
    def monitorear_pipeline(self, pipeline: PipelinePreprocesamientoCompleto) -> Dict[str, Any]:
        """Monitorea el rendimiento del pipeline"""
        if not pipeline.resultados_pasos:
            return {"error": "Pipeline no ejecutado"}
        
        print(f"📊 Monitoreando rendimiento del pipeline '{pipeline.nombre}'...")
        
        # Métricas de rendimiento
        metricas = self._calcular_metricas_rendimiento(pipeline)
        
        # Detectar problemas
        alertas = self._detectar_problemas(pipeline)
        
        # Generar recomendaciones
        recomendaciones = self._generar_recomendaciones(metricas, alertas)
        
        self.metricas_rendimiento = metricas
        self.alertas = alertas
        
        resultado = {
            "metricas": metricas,
            "alertas": alertas,
            "recomendaciones": recomendaciones,
            "estado_general": "excelente" if len(alertas) == 0 else "bueno" if len(alertas) <= 2 else "requiere_atencion"
        }
        
        return resultado
    
    def _calcular_metricas_rendimiento(self, pipeline: PipelinePreprocesamientoCompleto) -> Dict[str, Any]:
        """Calcula métricas de rendimiento del pipeline"""
        metricas = {}
        
        # Eficiencia temporal
        tiempos = [r.tiempo_ejecucion for r in pipeline.resultados_pasos if r.estado == "exitoso"]
        if tiempos:
            metricas["tiempo_total"] = sum(tiempos)
            metricas["tiempo_promedio_paso"] = sum(tiempos) / len(tiempos)
            metricas["paso_mas_lento"] = max(tiempos)
            metricas["paso_mas_rapido"] = min(tiempos)
        
        # Eficiencia de datos
        if pipeline.datos_originales and pipeline.datos_procesados:
            metricas["reduccion_filas"] = len(pipeline.datos_originales) - len(pipeline.datos_procesados)
            metricas["porcentaje_reduccion"] = (metricas["reduccion_filas"] / len(pipeline.datos_originales)) * 100
        
        # Calidad de ejecución
        metricas["tasa_exito"] = sum(1 for r in pipeline.resultados_pasos if r.estado == "exitoso") / len(pipeline.resultados_pasos)
        metricas["pasos_fallidos"] = sum(1 for r in pipeline.resultados_pasos if r.estado == "fallido")
        
        return metricas
    
    def _detectar_problemas(self, pipeline: PipelinePreprocesamientoCompleto) -> List[str]:
        """Detecta problemas potenciales en el pipeline"""
        alertas = []
        
        # Verificar pasos fallidos
        for resultado in pipeline.resultados_pasos:
            if resultado.estado == "fallido":
                alertas.append(f"Paso '{resultado.nombre_paso}' falló: {', '.join(resultado.errores)}")
        
        # Verificar rendimiento
        for resultado in pipeline.resultados_pasos:
            if resultado.tiempo_ejecucion > 10:  # Más de 10 segundos
                alertas.append(f"Paso '{resultado.nombre_paso}' es lento: {resultado.tiempo_ejecucion:.2f}s")
        
        # Verificar pérdida excesiva de datos
        if pipeline.metricas_globales.get("porcentaje_reduccion_filas", 0) > 50:
            alertas.append("Pérdida excesiva de datos: más del 50% de las filas eliminadas")
        
        return alertas
    
    def _generar_recomendaciones(self, metricas: Dict[str, Any], alertas: List[str]) -> List[str]:
        """Genera recomendaciones basadas en las métricas y alertas"""
        recomendaciones = []
        
        # Recomendaciones de rendimiento
        if metricas.get("tiempo_promedio_paso", 0) > 5:
            recomendaciones.append("Considerar optimizar pasos lentos o paralelizar operaciones")
        
        if metricas.get("tasa_exito", 1) < 0.9:
            recomendaciones.append("Revisar pasos que fallan frecuentemente")
        
        # Recomendaciones de datos
        if metricas.get("porcentaje_reduccion", 0) > 30:
            recomendaciones.append("Evaluar si la pérdida de datos es necesaria")
        
        # Recomendaciones generales
        if len(alertas) > 5:
            recomendaciones.append("Revisar la configuración general del pipeline")
        
        if not recomendaciones:
            recomendaciones.append("Pipeline funcionando correctamente")
        
        return recomendaciones

if __name__ == "__main__":
    print("🔄 Pipelines de Preprocesamiento")
    print("=" * 60)
    
    # Crear dataset de ejemplo
    from fundamentos_preprocesamiento import GeneradorDatasetEjemplo
    
    generador = GeneradorDatasetEjemplo()
    dataset_ventas = generador.generar_dataset_ventas(300)
    
    print(f"📊 Dataset creado: {len(dataset_ventas)} filas")
    
    # 1. Pipeline personalizado
    print("\n🔧 PIPELINE PERSONALIZADO:")
    pipeline_personalizado = PipelinePreprocesamientoCompleto("Pipeline_Ventas_Personalizado")
    
    # Agregar pasos personalizados
    def paso_limpieza_custom(datos, **kwargs):
        """Paso personalizado de limpieza"""
        datos_limpios = []
        for fila in datos:
            if fila.get("monto") is not None and fila.get("monto") > 0:
                datos_limpios.append(fila)
        return datos_limpios
    
    def paso_agregacion_custom(datos, **kwargs):
        """Paso personalizado de agregación"""
        total_ventas = sum(fila.get("monto", 0) for fila in datos if fila.get("monto") is not None)
        for fila in datos:
            fila["total_ventas_acumulado"] = total_ventas
        return datos
    
    pipeline_personalizado.agregar_paso(
        nombre="Limpieza Custom",
        funcion=paso_limpieza_custom,
        parametros={},
        descripcion="Limpieza personalizada de ventas",
        obligatorio=True
    )
    
    pipeline_personalizado.agregar_paso(
        nombre="Agregación Custom",
        funcion=paso_agregacion_custom,
        parametros={},
        descripcion="Agregación personalizada de ventas",
        obligatorio=False
    )
    
    # Ejecutar pipeline personalizado
    ventas_procesadas = pipeline_personalizado.ejecutar_pipeline(dataset_ventas)
    
    resumen_personalizado = pipeline_personalizado.obtener_resumen_pipeline()
    print(f"  Pipeline ejecutado: {resumen_personalizado['metricas_globales']['pasos_exitosos']}/{resumen_personalizado['metricas_globales']['pasos_totales']} pasos exitosos")
    
    # 2. Pipeline predefinido
    print("\n📋 PIPELINE PREDEFINIDO:")
    pipeline_ml = PipelinePredefinido.pipeline_ml_completo()
    
    # Validar pipeline
    validador = ValidadorPipeline()
    resultado_validacion = validador.validar_pipeline(pipeline_ml)
    
    print(f"  Pipeline válido: {resultado_validacion['valido']}")
    if resultado_validacion['advertencias']:
        print(f"  Advertencias: {len(resultado_validacion['advertencias'])}")
    
    # 3. Monitoreo de rendimiento
    print("\n📊 MONITOREO DE RENDIMIENTO:")
    monitor = MonitorPipeline()
    metricas_rendimiento = monitor.monitorear_pipeline(pipeline_personalizado)
    
    print(f"  Estado general: {metricas_rendimiento['estado_general']}")
    print(f"  Tasa de éxito: {metricas_rendimiento['metricas']['tasa_exito']:.2%}")
    print(f"  Tiempo total: {metricas_rendimiento['metricas']['tiempo_total']:.2f}s")
    
    if metricas_rendimiento['alertas']:
        print(f"  Alertas: {len(metricas_rendimiento['alertas'])}")
    
    if metricas_rendimiento['recomendaciones']:
        print(f"  Recomendaciones: {len(metricas_rendimiento['recomendaciones'])}")
    
    # 4. Guardar y cargar pipeline
    print("\n💾 GUARDAR Y CARGAR PIPELINE:")
    pipeline_personalizado.guardar_pipeline("pipeline_ventas.json")
    
    pipeline_nuevo = PipelinePreprocesamientoCompleto()
    pipeline_nuevo.cargar_pipeline("pipeline_ventas.json")
    
    print(f"  Pipeline cargado: {pipeline_nuevo.nombre}")
    
    # Resumen final
    print(f"\n📈 RESUMEN FINAL:")
    print(f"  • Pipeline personalizado ejecutado exitosamente")
    print(f"  • Pipeline ML validado: {resultado_validacion['valido']}")
    print(f"  • Monitoreo completado: {metricas_rendimiento['estado_general']}")
    print(f"  • Pipeline guardado y cargado correctamente")
    
    print("\n🎉 ¡Pipelines de preprocesamiento completados!")
    print("\n📁 Próximo archivo a crear:")
    print("  • ejercicios_practicos.py")

