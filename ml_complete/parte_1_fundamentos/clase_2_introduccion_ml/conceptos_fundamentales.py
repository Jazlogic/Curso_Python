# Conceptos Fundamentales de Machine Learning
# Clase 2: Introducción a Machine Learning
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa los conceptos fundamentales del Machine Learning
desde cero, explicando qué es, cómo funciona y sus aplicaciones.

Navegación:
- Anterior: [Clase 1 - Matemáticas y Estadística](../clase_1_matematicas_estadistica/README.md)
- Siguiente: [tipos_aprendizaje.py](tipos_aprendizaje.py)
- Volver a: [Parte 1: Fundamentos](../README.md)
"""

import math
import random
from typing import List, Dict, Any, Callable, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

# =============================================================================
# 1. DEFINICIÓN Y CONCEPTOS BÁSICOS DE MACHINE LEARNING
# =============================================================================

class TipoProblema(Enum):
    """Enum para clasificar tipos de problemas de ML"""
    CLASIFICACION = "clasificacion"
    REGRESION = "regresion"
    CLUSTERING = "clustering"
    REDUCCION_DIMENSIONALIDAD = "reduccion_dimensionalidad"
    APRENDIZAJE_REFUERZO = "aprendizaje_refuerzo"

class ConceptosML:
    """
    Clase que explica los conceptos fundamentales del Machine Learning.
    Esta clase proporciona definiciones claras y ejemplos prácticos.
    """
    
    def __init__(self):
        """Constructor de la clase de conceptos de ML"""
        self.definicion = """
        Machine Learning es una rama de la inteligencia artificial que permite
        a las computadoras aprender y mejorar automáticamente a partir de la
        experiencia sin ser programadas explícitamente.
        """
        
        self.diferencias_programacion_tradicional = {
            "programacion_tradicional": [
                "Reglas explícitas y fijas",
                "Lógica determinista",
                "No aprende de los datos",
                "Requiere programación manual",
                "Solución específica para cada problema"
            ],
            "machine_learning": [
                "Aprende patrones de los datos",
                "Lógica adaptativa",
                "Mejora con más datos",
                "Entrenamiento automático",
                "Solución generalizable"
            ]
        }
    
    def explicar_que_es_ml(self) -> str:
        """
        Explica qué es Machine Learning de manera clara y comprensible.
        
        Returns:
            Explicación completa de ML
        """
        explicacion = f"""
        {self.definicion}
        
        En lugar de escribir reglas específicas para cada tarea, el ML:
        1. Analiza grandes cantidades de datos
        2. Identifica patrones y relaciones
        3. Construye modelos que pueden hacer predicciones
        4. Mejora automáticamente con más datos
        
        Ejemplo práctico:
        - Programación tradicional: "Si temperatura > 25°C, activar aire acondicionado"
        - Machine Learning: Analiza patrones de uso y optimiza automáticamente
        """
        
        return explicacion
    
    def mostrar_diferencias(self) -> Dict[str, List[str]]:
        """
        Muestra las diferencias entre programación tradicional y ML.
        
        Returns:
            Diccionario con las diferencias clave
        """
        return self.diferencias_programacion_tradicional
    
    def dar_ejemplos_mundo_real(self) -> List[Dict[str, str]]:
        """
        Proporciona ejemplos del mundo real de Machine Learning.
        
        Returns:
            Lista de ejemplos con descripción
        """
        ejemplos = [
            {
                "aplicacion": "Recomendación de productos",
                "descripcion": "Amazon, Netflix y Spotify usan ML para sugerir contenido",
                "tipo": "Aprendizaje supervisado"
            },
            {
                "aplicacion": "Detección de fraude",
                "descripcion": "Bancos usan ML para identificar transacciones sospechosas",
                "tipo": "Aprendizaje supervisado"
            },
            {
                "aplicacion": "Reconocimiento de voz",
                "descripcion": "Siri, Alexa y Google Assistant procesan lenguaje natural",
                "tipo": "Deep Learning"
            },
            {
                "aplicacion": "Autos autónomos",
                "descripcion": "Tesla y Waymo usan ML para navegación y detección de objetos",
                "tipo": "Aprendizaje por refuerzo + Computer Vision"
            },
            {
                "aplicacion": "Diagnóstico médico",
                "descripcion": "ML ayuda a detectar cáncer y otras enfermedades",
                "tipo": "Aprendizaje supervisado"
            }
        ]
        
        return ejemplos

# =============================================================================
# 2. CÓMO FUNCIONA EL MACHINE LEARNING
# =============================================================================

class ProcesoML:
    """
    Clase que explica cómo funciona el proceso de Machine Learning.
    Implementa el flujo completo desde datos hasta predicciones.
    """
    
    def __init__(self):
        """Constructor de la clase de proceso de ML"""
        self.etapas = [
            "Recolección de datos",
            "Preprocesamiento",
            "Selección de características",
            "Entrenamiento del modelo",
            "Evaluación",
            "Predicción"
        ]
    
    def explicar_proceso(self) -> str:
        """
        Explica el proceso completo de Machine Learning.
        
        Returns:
            Explicación detallada del proceso
        """
        explicacion = """
        El proceso de Machine Learning sigue estas etapas:
        
        1. RECOLECCIÓN DE DATOS:
           - Obtener datos relevantes para el problema
           - Asegurar calidad y cantidad suficiente
        
        2. PREPROCESAMIENTO:
           - Limpiar datos (valores faltantes, outliers)
           - Normalizar y escalar variables
           - Codificar variables categóricas
        
        3. SELECCIÓN DE CARACTERÍSTICAS:
           - Identificar variables más importantes
           - Reducir dimensionalidad si es necesario
           - Crear nuevas características
        
        4. ENTRENAMIENTO DEL MODELO:
           - Dividir datos en entrenamiento y validación
           - Elegir algoritmo apropiado
           - Ajustar hiperparámetros
        
        5. EVALUACIÓN:
           - Medir rendimiento del modelo
           - Usar métricas apropiadas
           - Validar generalización
        
        6. PREDICCIÓN:
           - Aplicar modelo a nuevos datos
           - Monitorear rendimiento
           - Actualizar modelo si es necesario
        """
        
        return explicacion
    
    def simular_proceso_simple(self, datos_entrada: List[float], 
                              etiquetas: List[float]) -> Dict[str, Any]:
        """
        Simula un proceso simple de ML con datos de ejemplo.
        
        Args:
            datos_entrada: Lista de valores de entrada
            etiquetas: Lista de valores objetivo
            
        Returns:
            Diccionario con resultados del proceso
        """
        if len(datos_entrada) != len(etiquetas):
            raise ValueError("Los datos de entrada y etiquetas deben tener la misma longitud")
        
        # Simular preprocesamiento
        datos_limpios = [x for x in datos_entrada if x is not None]
        etiquetas_limpias = [y for i, y in enumerate(etiquetas) 
                           if datos_entrada[i] is not None]
        
        # Simular selección de características
        caracteristicas_seleccionadas = datos_limpios  # Simplificado
        
        # Simular entrenamiento (regresión lineal simple)
        n = len(caracteristicas_seleccionadas)
        if n > 0:
            media_x = sum(caracteristicas_seleccionadas) / n
            media_y = sum(etiquetas_limpias) / n
            
            # Calcular coeficientes de regresión
            numerador = sum((caracteristicas_seleccionadas[i] - media_x) * 
                          (etiquetas_limpias[i] - media_y) for i in range(n))
            denominador = sum((caracteristicas_seleccionadas[i] - media_x) ** 2 
                            for i in range(n))
            
            if denominador != 0:
                pendiente = numerador / denominador
                intercepto = media_y - pendiente * media_x
            else:
                pendiente = 0
                intercepto = media_y
        else:
            pendiente = 0
            intercepto = 0
        
        # Simular evaluación
        predicciones = [pendiente * x + intercepto for x in caracteristicas_seleccionadas]
        errores = [abs(pred - real) for pred, real in zip(predicciones, etiquetas_limpias)]
        error_medio = sum(errores) / len(errores) if errores else 0
        
        # Simular predicción en nuevos datos
        nuevo_dato = 10.0
        nueva_prediccion = pendiente * nuevo_dato + intercepto
        
        resultados = {
            "datos_originales": len(datos_entrada),
            "datos_limpios": len(datos_limpios),
            "pendiente": pendiente,
            "intercepto": intercepto,
            "error_medio": error_medio,
            "nueva_prediccion": {
                "entrada": nuevo_dato,
                "salida": nueva_prediccion
            },
            "ecuacion": f"y = {pendiente:.2f}x + {intercepto:.2f}"
        }
        
        return resultados

# =============================================================================
# 3. FUNCIÓN OBJETIVO Y OPTIMIZACIÓN
# =============================================================================

class FuncionObjetivo:
    """
    Clase que explica y implementa funciones objetivo en Machine Learning.
    Demuestra cómo se optimizan los modelos.
    """
    
    def __init__(self):
        """Constructor de la clase de función objetivo"""
        self.tipos_funciones = {
            "clasificacion": ["Entropía cruzada", "Pérdida de bisagra", "Pérdida logarítmica"],
            "regresion": ["Error cuadrático medio (MSE)", "Error absoluto medio (MAE)", "Error absoluto medio logarítmico"],
            "clustering": ["Inercia", "Silhouette score", "Calinski-Harabasz"]
        }
    
    def explicar_funcion_objetivo(self) -> str:
        """
        Explica qué es una función objetivo en ML.
        
        Returns:
            Explicación de la función objetivo
        """
        explicacion = """
        FUNCIÓN OBJETIVO EN MACHINE LEARNING:
        
        La función objetivo (también llamada función de pérdida o función de costo)
        es una medida que cuantifica qué tan bien está funcionando el modelo.
        
        Propósito:
        - Guiar el proceso de entrenamiento
        - Indicar la dirección de mejora
        - Proporcionar métrica de evaluación
        
        Características:
        - Debe ser diferenciable (para optimización)
        - Debe reflejar el objetivo del problema
        - Debe ser computacionalmente eficiente
        
        Ejemplos:
        - Clasificación: Minimizar errores de clasificación
        - Regresión: Minimizar diferencia entre predicción y valor real
        - Clustering: Maximizar similitud dentro de grupos
        """
        
        return explicacion
    
    def implementar_mse(self, predicciones: List[float], 
                        valores_reales: List[float]) -> float:
        """
        Implementa el Error Cuadrático Medio (MSE).
        
        Args:
            predicciones: Lista de predicciones del modelo
            valores_reales: Lista de valores reales
            
        Returns:
            Valor del MSE
        """
        if len(predicciones) != len(valores_reales):
            raise ValueError("Las predicciones y valores reales deben tener la misma longitud")
        
        # Calcular diferencias al cuadrado
        diferencias_cuadrado = [(pred - real) ** 2 for pred, real in zip(predicciones, valores_reales)]
        
        # Calcular media
        mse = sum(diferencias_cuadrado) / len(diferencias_cuadrado)
        
        return mse
    
    def implementar_mae(self, predicciones: List[float], 
                        valores_reales: List[float]) -> float:
        """
        Implementa el Error Absoluto Medio (MAE).
        
        Args:
            predicciones: Lista de predicciones del modelo
            valores_reales: Lista de valores reales
            
        Returns:
            Valor del MAE
        """
        if len(predicciones) != len(valores_reales):
            raise ValueError("Las predicciones y valores reales deben tener la misma longitud")
        
        # Calcular diferencias absolutas
        diferencias_absolutas = [abs(pred - real) for pred, real in zip(predicciones, valores_reales)]
        
        # Calcular media
        mae = sum(diferencias_absolutas) / len(diferencias_absolutas)
        
        return mae
    
    def implementar_entropia_cruzada(self, probabilidades: List[float], 
                                    etiquetas_reales: List[int]) -> float:
        """
        Implementa la Entropía Cruzada Binaria.
        
        Args:
            probabilidades: Lista de probabilidades predichas (0-1)
            etiquetas_reales: Lista de etiquetas reales (0 o 1)
            
        Returns:
            Valor de la entropía cruzada
        """
        if len(probabilidades) != len(etiquetas_reales):
            raise ValueError("Las probabilidades y etiquetas deben tener la misma longitud")
        
        # Evitar log(0) y log(1)
        epsilon = 1e-15
        probabilidades = [max(epsilon, min(1 - epsilon, p)) for p in probabilidades]
        
        # Calcular entropía cruzada
        entropia = 0
        for prob, etiqueta in zip(probabilidades, etiquetas_reales):
            if etiqueta == 1:
                entropia -= math.log(prob)
            else:
                entropia -= math.log(1 - prob)
        
        # Promedio
        entropia_promedio = entropia / len(probabilidades)
        
        return entropia_promedio

# =============================================================================
# 4. SISTEMA DE CLASIFICACIÓN AUTOMÁTICA DE PROBLEMAS
# =============================================================================

class ClasificadorProblemasML:
    """
    Clase que clasifica automáticamente problemas de Machine Learning.
    Ayuda a identificar qué tipo de ML usar para cada problema.
    """
    
    def __init__(self):
        """Constructor del clasificador de problemas"""
        self.reglas_clasificacion = {
            "clasificacion": [
                "¿Tienes etiquetas para los datos?",
                "¿Quieres predecir una categoría?",
                "¿El resultado es discreto (sí/no, A/B/C)?"
            ],
            "regresion": [
                "¿Tienes etiquetas para los datos?",
                "¿Quieres predecir un valor numérico?",
                "¿El resultado es continuo?"
            ],
            "clustering": [
                "¿NO tienes etiquetas para los datos?",
                "¿Quieres agrupar datos similares?",
                "¿Quieres descubrir patrones ocultos?"
            ],
            "reduccion_dimensionalidad": [
                "¿Tienes muchas características?",
                "¿Quieres reducir la complejidad?",
                "¿Quieres visualizar datos en 2D/3D?"
            ]
        }
    
    def clasificar_problema(self, caracteristicas: Dict[str, Any]) -> TipoProblema:
        """
        Clasifica un problema basándose en sus características.
        
        Args:
            caracteristicas: Diccionario con características del problema
            
        Returns:
            Tipo de problema identificado
        """
        puntuaciones = {
            TipoProblema.CLASIFICACION: 0,
            TipoProblema.REGRESION: 0,
            TipoProblema.CLUSTERING: 0,
            TipoProblema.REDUCCION_DIMENSIONALIDAD: 0
        }
        
        # Evaluar características para clasificación
        if caracteristicas.get("tiene_etiquetas", False):
            if caracteristicas.get("tipo_salida") == "categorica":
                puntuaciones[TipoProblema.CLASIFICACION] += 3
            elif caracteristicas.get("tipo_salida") == "numerica":
                puntuaciones[TipoProblema.REGRESION] += 3
        
        # Evaluar características para clustering
        if not caracteristicas.get("tiene_etiquetas", True):
            puntuaciones[TipoProblema.CLUSTERING] += 3
        
        # Evaluar características para reducción de dimensionalidad
        if caracteristicas.get("num_caracteristicas", 0) > 10:
            puntuaciones[TipoProblema.REDUCCION_DIMENSIONALIDAD] += 2
        
        # Evaluar objetivo del problema
        objetivo = caracteristicas.get("objetivo", "")
        if "agrupar" in objetivo.lower() or "segmentar" in objetivo.lower():
            puntuaciones[TipoProblema.CLUSTERING] += 2
        elif "predecir" in objetivo.lower():
            if caracteristicas.get("tiene_etiquetas", False):
                puntuaciones[TipoProblema.CLASIFICACION] += 1
                puntuaciones[TipoProblema.REGRESION] += 1
        
        # Retornar tipo con mayor puntuación
        tipo_seleccionado = max(puntuaciones, key=puntuaciones.get)
        
        return tipo_seleccionado
    
    def generar_recomendaciones(self, tipo_problema: TipoProblema) -> List[str]:
        """
        Genera recomendaciones para el tipo de problema identificado.
        
        Args:
            tipo_problema: Tipo de problema identificado
            
        Returns:
            Lista de recomendaciones
        """
        recomendaciones = {
            TipoProblema.CLASIFICACION: [
                "Usar algoritmos como: Random Forest, SVM, Redes Neuronales",
                "Dividir datos en entrenamiento (70%) y validación (30%)",
                "Usar métricas como: precisión, recall, F1-score",
                "Considerar técnicas de balanceo si las clases están desbalanceadas"
            ],
            TipoProblema.REGRESION: [
                "Usar algoritmos como: Regresión Lineal, Random Forest, XGBoost",
                "Dividir datos en entrenamiento (70%) y validación (30%)",
                "Usar métricas como: MSE, MAE, R²",
                "Considerar transformaciones logarítmicas si los datos están sesgados"
            ],
            TipoProblema.CLUSTERING: [
                "Usar algoritmos como: K-Means, DBSCAN, Hierarchical Clustering",
                "No dividir datos (usar todos para clustering)",
                "Usar métricas como: Silhouette score, Inertia",
                "Determinar número óptimo de clusters usando elbow method"
            ],
            TipoProblema.REDUCCION_DIMENSIONALIDAD: [
                "Usar algoritmos como: PCA, t-SNE, UMAP",
                "Aplicar antes de otros algoritmos de ML",
                "Evaluar varianza explicada por componentes",
                "Considerar interpretabilidad de las características"
            ]
        }
        
        return recomendaciones.get(tipo_problema, ["Tipo de problema no reconocido"])

# =============================================================================
# 5. EJEMPLOS PRÁCTICOS Y DEMOSTRACIONES
# =============================================================================

def demostrar_conceptos_fundamentales():
    """Demuestra los conceptos fundamentales de ML"""
    print("=== DEMOSTRACIÓN DE CONCEPTOS FUNDAMENTALES DE ML ===")
    
    # Crear instancia de conceptos
    conceptos = ConceptosML()
    
    # Explicar qué es ML
    print("¿QUÉ ES MACHINE LEARNING?")
    print(conceptos.explicar_que_es_ml())
    
    # Mostrar diferencias con programación tradicional
    print("\nDIFERENCIAS CON PROGRAMACIÓN TRADICIONAL:")
    diferencias = conceptos.mostrar_diferencias()
    for tipo, caracteristicas in diferencias.items():
        print(f"\n{tipo.replace('_', ' ').title()}:")
        for i, caracteristica in enumerate(caracteristicas, 1):
            print(f"  {i}. {caracteristica}")
    
    # Mostrar ejemplos del mundo real
    print("\nEJEMPLOS DEL MUNDO REAL:")
    ejemplos = conceptos.dar_ejemplos_mundo_real()
    for i, ejemplo in enumerate(ejemplos, 1):
        print(f"\n{i}. {ejemplo['aplicacion']}")
        print(f"   Descripción: {ejemplo['descripcion']}")
        print(f"   Tipo: {ejemplo['tipo']}")

def demostrar_proceso_ml():
    """Demuestra el proceso de Machine Learning"""
    print("\n=== DEMOSTRACIÓN DEL PROCESO DE ML ===")
    
    # Crear instancia del proceso
    proceso = ProcesoML()
    
    # Explicar el proceso
    print("PROCESO COMPLETO DE MACHINE LEARNING:")
    print(proceso.explicar_proceso())
    
    # Simular proceso simple
    print("\nSIMULACIÓN DE PROCESO SIMPLE:")
    datos_entrada = [1, 2, 3, 4, 5, None, 7, 8, 9, 10]
    etiquetas = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
    
    try:
        resultados = proceso.simular_proceso_simple(datos_entrada, etiquetas)
        
        print(f"Datos originales: {datos_entrada}")
        print(f"Etiquetas: {etiquetas}")
        print(f"Resultados del proceso:")
        for clave, valor in resultados.items():
            if clave != "nueva_prediccion":
                print(f"  {clave}: {valor}")
        
        print(f"Predicción en nuevo dato:")
        print(f"  Entrada: {resultados['nueva_prediccion']['entrada']}")
        print(f"  Salida: {resultados['nueva_prediccion']['salida']:.2f}")
        
    except Exception as e:
        print(f"Error en la simulación: {e}")

def demostrar_funciones_objetivo():
    """Demuestra las funciones objetivo en ML"""
    print("\n=== DEMOSTRACIÓN DE FUNCIONES OBJETIVO ===")
    
    # Crear instancia de funciones objetivo
    funciones = FuncionObjetivo()
    
    # Explicar función objetivo
    print("FUNCIÓN OBJETIVO:")
    print(funciones.explicar_funcion_objetivo())
    
    # Mostrar tipos de funciones
    print("\nTIPOS DE FUNCIONES OBJETIVO:")
    for tipo, funciones_tipo in funciones.tipos_funciones.items():
        print(f"\n{tipo.title()}:")
        for i, funcion in enumerate(funciones_tipo, 1):
            print(f"  {i}. {funcion}")
    
    # Demostrar implementaciones
    print("\nIMPLEMENTACIONES PRÁCTICAS:")
    
    # MSE
    predicciones = [1.1, 2.2, 3.3, 4.4, 5.5]
    valores_reales = [1.0, 2.0, 3.0, 4.0, 5.0]
    
    mse = funciones.implementar_mse(predicciones, valores_reales)
    mae = funciones.implementar_mae(predicciones, valores_reales)
    
    print(f"Predicciones: {predicciones}")
    print(f"Valores reales: {valores_reales}")
    print(f"MSE: {mse:.4f}")
    print(f"MAE: {mae:.4f}")
    
    # Entropía cruzada
    probabilidades = [0.9, 0.1, 0.8, 0.2, 0.7]
    etiquetas = [1, 0, 1, 0, 1]
    
    entropia = funciones.implementar_entropia_cruzada(probabilidades, etiquetas)
    print(f"\nProbabilidades: {probabilidades}")
    print(f"Etiquetas: {etiquetas}")
    print(f"Entropía cruzada: {entropia:.4f}")

def demostrar_clasificacion_problemas():
    """Demuestra la clasificación automática de problemas"""
    print("\n=== DEMOSTRACIÓN DE CLASIFICACIÓN DE PROBLEMAS ===")
    
    # Crear instancia del clasificador
    clasificador = ClasificadorProblemasML()
    
    # Ejemplos de problemas
    problemas = [
        {
            "nombre": "Predicción de precios de casas",
            "caracteristicas": {
                "tiene_etiquetas": True,
                "tipo_salida": "numerica",
                "num_caracteristicas": 15,
                "objetivo": "predecir precio de venta"
            }
        },
        {
            "nombre": "Clasificación de emails (spam/no spam)",
            "caracteristicas": {
                "tiene_etiquetas": True,
                "tipo_salida": "categorica",
                "num_caracteristicas": 1000,
                "objetivo": "clasificar emails como spam o no spam"
            }
        },
        {
            "nombre": "Segmentación de clientes",
            "caracteristicas": {
                "tiene_etiquetas": False,
                "tipo_salida": "ninguna",
                "num_caracteristicas": 20,
                "objetivo": "agrupar clientes por comportamiento"
            }
        },
        {
            "nombre": "Análisis de componentes principales",
            "caracteristicas": {
                "tiene_etiquetas": False,
                "tipo_salida": "ninguna",
                "num_caracteristicas": 50,
                "objetivo": "reducir dimensionalidad de datos"
            }
        }
    ]
    
    # Clasificar cada problema
    for problema in problemas:
        print(f"\nProblema: {problema['nombre']}")
        print(f"Características: {problema['caracteristicas']}")
        
        tipo = clasificador.clasificar_problema(problema['caracteristicas'])
        print(f"Tipo identificado: {tipo.value}")
        
        recomendaciones = clasificador.generar_recomendaciones(tipo)
        print("Recomendaciones:")
        for i, recomendacion in enumerate(recomendaciones, 1):
            print(f"  {i}. {recomendacion}")

# =============================================================================
# 6. FUNCIÓN PRINCIPAL
# =============================================================================

if __name__ == "__main__":
    """
    Función principal que ejecuta todas las demostraciones.
    Ejecuta este archivo para ver ejemplos de uso de todos los conceptos.
    """
    print("CONCEPTOS FUNDAMENTALES DE MACHINE LEARNING")
    print("=" * 60)
    print("Este archivo implementa desde cero:")
    print("- Definición y conceptos básicos de ML")
    print("- Proceso completo de Machine Learning")
    print("- Funciones objetivo y optimización")
    print("- Clasificación automática de problemas")
    print()
    
    try:
        # Ejecutar todas las demostraciones
        demostrar_conceptos_fundamentales()
        demostrar_proceso_ml()
        demostrar_funciones_objetivo()
        demostrar_clasificacion_problemas()
        
        print("\n" + "=" * 60)
        print("TODAS LAS DEMOSTRACIONES COMPLETADAS EXITOSAMENTE")
        print("¡Los conceptos fundamentales de ML están claros!")
        
    except Exception as e:
        print(f"\nError durante la demostración: {e}")
        print("Revisa el código y asegúrate de que todas las funciones estén implementadas correctamente.")

# =============================================================================
# NAVEGACIÓN DEL ARCHIVO
# =============================================================================
"""
Navegación hacia otros archivos de la clase:

ANTERIOR:
- [Clase 1: Matemáticas y Estadística](../clase_1_matematicas_estadistica/README.md)

SIGUIENTE:
- [tipos_aprendizaje.py](tipos_aprendizaje.py) - Tipos de aprendizaje
- [overfitting_underfitting.py](overfitting_underfitting.py) - Overfitting y underfitting
- [bias_variance_tradeoff.py](bias_variance_tradeoff.py) - Tradeoff bias-variance
- [ejercicios_practicos.py](ejercicios_practicos.py) - 15+ ejercicios prácticos

NAVEGACIÓN PRINCIPAL:
- [Volver a Parte 1: Fundamentos](../README.md)
- [Volver al Módulo Principal](../../README.md)
"""
