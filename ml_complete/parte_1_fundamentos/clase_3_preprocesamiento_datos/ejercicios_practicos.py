# Ejercicios Prácticos - Preprocesamiento de Datos
# Clase 3: Preprocesamiento de Datos
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo contiene 15+ ejercicios prácticos para aplicar
los conceptos aprendidos en preprocesamiento de datos.
"""

import math
import random
from typing import List, Dict, Any, Tuple
from fundamentos_preprocesamiento import GeneradorDatasetEjemplo, ConceptosPreprocesamiento
from limpieza_exploracion import LimpiadorDatos, ExploradorDatos
from transformacion_features import TransformadorFeatures, TransformadorNoLineal, SelectorFeatures
from encoding_categoricas import LabelEncoder, OneHotEncoder, TargetEncoder, FrequencyEncoder
from feature_engineering import CreadorFeatures, SelectorFeaturesAvanzado, EvaluadorFeatures
from pipelines_preprocesamiento import PipelinePreprocesamientoCompleto, PipelinePredefinido

def ejercicio_1_conceptos_basicos():
    """Ejercicio 1: Conceptos fundamentales del preprocesamiento"""
    print("🔬 EJERCICIO 1: Conceptos Fundamentales")
    print("-" * 50)
    
    conceptos = ConceptosPreprocesamiento()
    
    # Explicar conceptos clave
    conceptos_clave = ["preprocesamiento", "calidad_datos", "consistencia"]
    for concepto in conceptos_clave:
        explicacion = conceptos.explicar_concepto(concepto)
        print(f"  • {concepto}: {explicacion}")
    
    # Mostrar importancia
    importancia = conceptos.importancia_preprocesamiento()
    print(f"\n  🎯 Importancia del preprocesamiento:")
    for aspecto, descripcion in importancia.items():
        print(f"    - {aspecto}: {descripcion}")
    
    print("  ✅ Ejercicio 1 completado\n")

def ejercicio_2_limpieza_datos():
    """Ejercicio 2: Limpieza automática de datos"""
    print("🧹 EJERCICIO 2: Limpieza Automática de Datos")
    print("-" * 50)
    
    # Generar dataset con problemas
    generador = GeneradorDatasetEjemplo()
    dataset_sucio = generador.generar_dataset_ventas(100)
    
    print(f"  📊 Dataset original: {len(dataset_sucio)} filas")
    
    # Aplicar limpieza
    limpiador = LimpiadorDatos()
    dataset_limpio = limpiador.limpiar_dataset(dataset_sucio)
    
    # Mostrar resultados
    resumen = limpiador.obtener_resumen_limpieza()
    print(f"  🧹 Resumen de limpieza:")
    print(f"    - Filas originales: {resumen['datos_originales']}")
    print(f"    - Filas finales: {resumen['datos_finales']}")
    print(f"    - Filas eliminadas: {resumen['filas_eliminadas']}")
    
    print("  ✅ Ejercicio 2 completado\n")

def ejercicio_3_exploracion_datos():
    """Ejercicio 3: Exploración automática de datos"""
    print("🔍 EJERCICIO 3: Exploración Automática de Datos")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(150)
    
    # Realizar EDA
    explorador = ExploradorDatos()
    resultado_eda = explorador.explorar_dataset(dataset)
    
    # Mostrar insights
    if "insights" in resultado_eda:
        print(f"  💡 Insights generados: {len(resultado_eda['insights'])}")
        for insight in resultado_eda["insights"][:3]:  # Mostrar solo los primeros 3
            print(f"    - {insight}")
    
    print("  ✅ Ejercicio 3 completado\n")

def ejercicio_4_transformacion_features():
    """Ejercicio 4: Transformación de features numéricas"""
    print("🔄 EJERCICIO 4: Transformación de Features")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(200)
    
    # Identificar columnas numéricas
    columnas_numericas = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and all(isinstance(v, (int, float)) for v in valores):
            columnas_numericas.append(columna)
    
    print(f"  📊 Columnas numéricas identificadas: {len(columnas_numericas)}")
    
    # Aplicar diferentes transformaciones
    transformador = TransformadorFeatures()
    
    # Estandarización
    dataset_estandarizado = transformador.transformar_dataset(
        dataset, columnas_numericas, "estandarizacion"
    )
    
    # Normalización
    dataset_normalizado = transformador.transformar_dataset(
        dataset, columnas_numericas, "normalizacion"
    )
    
    print(f"  ✅ Transformaciones aplicadas: estandarización y normalización")
    print("  ✅ Ejercicio 4 completado\n")

def ejercicio_5_transformaciones_no_lineales():
    """Ejercicio 5: Transformaciones no lineales"""
    print("📈 EJERCICIO 5: Transformaciones No Lineales")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(100)
    
    # Identificar columnas numéricas
    columnas_numericas = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and all(isinstance(v, (int, float)) for v in valores):
            columnas_numericas.append(columna)
    
    # Aplicar transformaciones no lineales
    transformador_no_lineal = TransformadorNoLineal()
    transformaciones = ["logaritmica", "raiz_cuadrada", "cuadratica"]
    
    dataset_transformado = transformador_no_lineal.aplicar_transformaciones(
        dataset, columnas_numericas, transformaciones
    )
    
    print(f"  🔧 Transformaciones aplicadas: {len(transformador_no_lineal.transformaciones_aplicadas)}")
    print("  ✅ Ejercicio 5 completado\n")

def ejercicio_6_encoding_categoricas():
    """Ejercicio 6: Encoding de variables categóricas"""
    print("🔤 EJERCICIO 6: Encoding de Variables Categóricas")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_clientes(100)
    
    # Identificar columnas categóricas
    columnas_categoricas = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and isinstance(valores[0], str):
            columnas_categoricas.append(columna)
    
    print(f"  📝 Columnas categóricas identificadas: {len(columnas_categoricas)}")
    
    # Aplicar diferentes encodings
    # Label Encoding
    label_encoder = LabelEncoder()
    dataset_label = label_encoder.fit_transform(dataset, columnas_categoricas)
    
    # One-Hot Encoding
    onehot_encoder = OneHotEncoder(drop_first=False)
    dataset_onehot = onehot_encoder.fit_transform(dataset, columnas_categoricas)
    
    # Frequency Encoding
    frequency_encoder = FrequencyEncoder()
    dataset_frequency = frequency_encoder.fit_transform(dataset, columnas_categoricas)
    
    print(f"  🔤 Encodings aplicados: Label, One-Hot, Frequency")
    print("  ✅ Ejercicio 6 completado\n")

def ejercicio_7_target_encoding():
    """Ejercicio 7: Target Encoding con diferentes estrategias"""
    print("🎯 EJERCICIO 7: Target Encoding")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_clientes(150)
    
    # Identificar columnas categóricas
    columnas_categoricas = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and isinstance(valores[0], str):
            columnas_categoricas.append(columna)
    
    if 'ingresos' in dataset[0]:
        # Target Encoding con diferentes estrategias
        estrategias = ["media", "mediana", "moda"]
        
        for estrategia in estrategias:
            target_encoder = TargetEncoder(columna_target='ingresos', estrategia=estrategia)
            dataset_encoded = target_encoder.fit_transform(dataset, columnas_categoricas)
            
            print(f"    ✅ Target encoding con estrategia '{estrategia}' aplicado")
    
    print("  ✅ Ejercicio 7 completado\n")

def ejercicio_8_feature_engineering_basico():
    """Ejercicio 8: Feature Engineering básico"""
    print("🔧 EJERCICIO 8: Feature Engineering Básico")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(200)
    
    # Identificar columnas numéricas
    columnas_numericas = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and all(isinstance(v, (int, float)) for v in valores):
            columnas_numericas.append(columna)
    
    creador = CreadorFeatures()
    
    # Features de interacción
    dataset_con_interacciones = creador.crear_features_interaccion(
        dataset, columnas_numericas[:3], ["suma", "multiplicacion"]
    )
    
    # Features polinomiales
    dataset_con_polinomiales = creador.crear_features_polinomiales(
        dataset_con_interacciones, columnas_numericas[:2], [2, 3]
    )
    
    print(f"  🔧 Features creadas: {len(creador.features_creadas)}")
    print("  ✅ Ejercicio 8 completado\n")

def ejercicio_9_features_temporales():
    """Ejercicio 9: Features temporales y estacionalidad"""
    print("📅 EJERCICIO 9: Features Temporales")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(300)
    
    creador = CreadorFeatures()
    
    # Crear features temporales
    columnas_fecha = ["fecha"]
    dataset_con_temporales = creador.crear_features_temporales(dataset, columnas_fecha)
    
    # Crear features de agregación temporal
    dataset_con_agregacion = creador.crear_features_agregacion(
        dataset_con_temporales,
        ["fecha_mes", "fecha_dia_semana"],
        ["monto"],
        ["media", "max", "min"]
    )
    
    print(f"  📅 Features temporales creadas exitosamente")
    print("  ✅ Ejercicio 9 completado\n")

def ejercicio_10_features_texto():
    """Ejercicio 10: Features de texto"""
    print("📝 EJERCICIO 10: Features de Texto")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_clientes(100)
    
    creador = CreadorFeatures()
    
    # Identificar columnas de texto
    columnas_texto = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and isinstance(valores[0], str):
            columnas_texto.append(columna)
    
    # Crear features de texto
    dataset_con_texto = creador.crear_features_texto(dataset, columnas_texto)
    
    print(f"  📝 Features de texto creadas para {len(columnas_texto)} columnas")
    print("  ✅ Ejercicio 10 completado\n")

def ejercicio_11_seleccion_features():
    """Ejercicio 11: Selección avanzada de features"""
    print("🎯 EJERCICIO 11: Selección Avanzada de Features")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(250)
    
    # Crear features primero
    creador = CreadorFeatures()
    columnas_numericas = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and all(isinstance(v, (int, float)) for v in valores):
            columnas_numericas.append(columna)
    
    dataset_con_features = creador.crear_features_interaccion(
        dataset, columnas_numericas[:3], ["suma", "multiplicacion"]
    )
    
    # Selección por información mutua
    selector = SelectorFeaturesAvanzado()
    todas_columnas = list(dataset_con_features[0].keys())
    columnas_features = [col for col in todas_columnas if col != "id_venta"]
    
    features_seleccionadas = selector.seleccionar_por_informacion_mutua(
        dataset_con_features, columnas_features, "monto", k_features=15
    )
    
    print(f"  🎯 Features seleccionadas: {len(features_seleccionadas)}")
    print("  ✅ Ejercicio 11 completado\n")

def ejercicio_12_evaluacion_features():
    """Ejercicio 12: Evaluación de calidad de features"""
    print("📊 EJERCICIO 12: Evaluación de Features")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(200)
    
    # Crear features
    creador = CreadorFeatures()
    columnas_numericas = []
    for columna in dataset[0].keys():
        valores = [fila[columna] for fila in dataset if fila[columna] is not None]
        if valores and all(isinstance(v, (int, float)) for v in valores):
            columnas_numericas.append(columna)
    
    dataset_con_features = creador.crear_features_interaccion(
        dataset, columnas_numericas[:2], ["suma"]
    )
    
    # Evaluar calidad
    evaluador = EvaluadorFeatures()
    todas_columnas = list(dataset_con_features[0].keys())
    columnas_features = [col for col in todas_columnas if col != "id_venta"]
    
    metricas_calidad = evaluador.evaluar_calidad_features(
        dataset_con_features, columnas_features, "monto"
    )
    
    if "agregadas" in metricas_calidad:
        metricas_agregadas = metricas_calidad["agregadas"]
        print(f"  📊 Correlación promedio: {metricas_agregadas['correlacion_promedio']:.4f}")
        print(f"  📊 Features con alta correlación: {metricas_agregadas['features_con_alta_correlacion']}")
    
    print("  ✅ Ejercicio 12 completado\n")

def ejercicio_13_pipeline_personalizado():
    """Ejercicio 13: Pipeline personalizado"""
    print("🔄 EJERCICIO 13: Pipeline Personalizado")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(150)
    
    # Crear pipeline personalizado
    pipeline = PipelinePreprocesamientoCompleto("Pipeline_Ventas_Ejercicio")
    
    # Paso 1: Limpieza básica
    def limpieza_custom(datos, **kwargs):
        """Limpieza personalizada"""
        datos_limpios = []
        for fila in datos:
            if fila.get("monto") is not None and fila.get("monto") > 0:
                datos_limpios.append(fila)
        return datos_limpios
    
    # Paso 2: Feature engineering
    def feature_engineering_custom(datos, **kwargs):
        """Feature engineering personalizado"""
        for fila in datos:
            if fila.get("monto") is not None:
                fila["monto_categorizado"] = "bajo" if fila["monto"] < 1000 else "medio" if fila["monto"] < 3000 else "alto"
        return datos
    
    pipeline.agregar_paso("Limpieza Custom", limpieza_custom, {}, "Limpieza personalizada", True)
    pipeline.agregar_paso("Feature Engineering Custom", feature_engineering_custom, {}, "Features personalizadas", False)
    
    # Ejecutar pipeline
    dataset_procesado = pipeline.ejecutar_pipeline(dataset)
    
    resumen = pipeline.obtener_resumen_pipeline()
    print(f"  🔄 Pipeline ejecutado: {resumen['metricas_globales']['pasos_exitosos']}/{resumen['metricas_globales']['pasos_totales']} pasos exitosos")
    print("  ✅ Ejercicio 13 completado\n")

def ejercicio_14_pipeline_predefinido():
    """Ejercicio 14: Pipeline predefinido"""
    print("📋 EJERCICIO 14: Pipeline Predefinido")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset = generador.generar_dataset_ventas(200)
    
    # Usar pipeline predefinido
    pipeline_ml = PipelinePredefinido.pipeline_ml_completo()
    
    print(f"  📋 Pipeline creado: {pipeline_ml.nombre}")
    print(f"  📋 Pasos configurados: {len(pipeline_ml.pasos)}")
    
    # Mostrar pasos del pipeline
    for i, paso in enumerate(pipeline_ml.pasos):
        print(f"    {i+1}. {paso.nombre}: {paso.descripcion}")
    
    print("  ✅ Ejercicio 14 completado\n")

def ejercicio_15_pipeline_completo():
    """Ejercicio 15: Pipeline completo end-to-end"""
    print("🚀 EJERCICIO 15: Pipeline Completo End-to-End")
    print("-" * 50)
    
    generador = GeneradorDatasetEjemplo()
    dataset_ventas = generador.generar_dataset_ventas(500)
    dataset_clientes = generador.generar_dataset_clientes(300)
    
    print(f"  📊 Datasets creados:")
    print(f"    - Ventas: {len(dataset_ventas)} filas")
    print(f"    - Clientes: {len(dataset_clientes)} filas")
    
    # Pipeline completo para ventas
    pipeline_ventas = PipelinePreprocesamientoCompleto("Pipeline_Ventas_Completo")
    
    # Paso 1: Limpieza
    limpiador = LimpiadorDatos()
    pipeline_ventas.agregar_paso("Limpieza", limpiador.limpiar_dataset, {}, "Limpieza automática", True)
    
    # Paso 2: Transformación
    transformador = TransformadorFeatures()
    pipeline_ventas.agregar_paso("Transformación", transformador.transformar_dataset, 
                                {"estrategia": "estandarizacion"}, "Estandarización", False)
    
    # Paso 3: Feature Engineering
    creador = CreadorFeatures()
    pipeline_ventas.agregar_paso("Feature Engineering", creador.crear_features_interaccion,
                                {"operaciones": ["suma", "multiplicacion"]}, "Features de interacción", False)
    
    # Ejecutar pipeline completo
    ventas_procesadas = pipeline_ventas.ejecutar_pipeline(dataset_ventas)
    
    resumen_final = pipeline_ventas.obtener_resumen_pipeline()
    print(f"  🎉 Pipeline completo ejecutado exitosamente")
    print(f"  📊 Resultado: {resumen_final['metricas_globales']['datos_finales']} filas procesadas")
    print("  ✅ Ejercicio 15 completado\n")

def ejecutar_todos_ejercicios():
    """Ejecuta todos los ejercicios prácticos"""
    print("🎯 EJERCICIOS PRÁCTICOS - PREPROCESAMIENTO DE DATOS")
    print("=" * 80)
    print("Clase 3: Preprocesamiento de Datos")
    print("Parte 1: Fundamentos del Machine Learning")
    print("=" * 80)
    
    ejercicios = [
        ejercicio_1_conceptos_basicos,
        ejercicio_2_limpieza_datos,
        ejercicio_3_exploracion_datos,
        ejercicio_4_transformacion_features,
        ejercicio_5_transformaciones_no_lineales,
        ejercicio_6_encoding_categoricas,
        ejercicio_7_target_encoding,
        ejercicio_8_feature_engineering_basico,
        ejercicio_9_features_temporales,
        ejercicio_10_features_texto,
        ejercicio_11_seleccion_features,
        ejercicio_12_evaluacion_features,
        ejercicio_13_pipeline_personalizado,
        ejercicio_14_pipeline_predefinido,
        ejercicio_15_pipeline_completo
    ]
    
    for i, ejercicio in enumerate(ejercicios, 1):
        try:
            ejercicio()
        except Exception as e:
            print(f"  ❌ Error en ejercicio {i}: {str(e)}")
            print(f"  ⚠️ Continuando con el siguiente ejercicio...\n")
    
    print("🎉 ¡TODOS LOS EJERCICIOS COMPLETADOS!")
    print("=" * 80)
    print("📚 RESUMEN DE LO APRENDIDO:")
    print("  • Conceptos fundamentales del preprocesamiento")
    print("  • Limpieza automática de datos")
    print("  • Exploración automática de datos (EDA)")
    print("  • Transformación de features numéricas")
    print("  • Transformaciones no lineales")
    print("  • Encoding de variables categóricas")
    print("  • Target encoding con diferentes estrategias")
    print("  • Feature engineering básico y avanzado")
    print("  • Features temporales y de texto")
    print("  • Selección avanzada de features")
    print("  • Evaluación de calidad de features")
    print("  • Pipelines personalizados y predefinidos")
    print("  • Pipeline completo end-to-end")
    
    print("\n🔗 NAVEGACIÓN:")
    print("  ← Anterior: Clase 2 - Introducción a Machine Learning")
    print("  → Siguiente: Clase 4 - Algoritmos de Regresión")
    print("  📁 Volver al índice: README.md")

if __name__ == "__main__":
    ejecutar_todos_ejercicios()

