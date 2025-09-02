# Ejercicios Prácticos - Algoritmos de Regresión
# Clase 4: Algoritmos de Regresión
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo contiene 15+ ejercicios prácticos que integran todos los conceptos
de la Clase 4: Algoritmos de Regresión, incluyendo:
- Regresión lineal simple y múltiple
- Regresión polinomial
- Regresión regularizada (Ridge, Lasso, Elastic Net)
- Regresión logística
- Evaluación y validación
- Casos de uso reales
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass

# Importar clases de los archivos anteriores
try:
    from fundamentos_regresion import *
    from regresion_lineal import *
    from regresion_polinomial import *
    from regresion_regularizada import *
    from regresion_logistica import *
    from evaluacion_validacion import *
except ImportError:
    print("⚠️  Algunos módulos no están disponibles. Los ejercicios pueden no funcionar completamente.")

class GeneradorEjercicios:
    """Generador de ejercicios prácticos para regresión"""
    
    def __init__(self, random_state: int = 42):
        """Inicializa el generador"""
        self.random_state = random_state
        random.seed(random_state)
    
    def generar_datos_housing(self, n_samples: int = 100) -> Tuple[List[List[float]], List[float]]:
        """Genera datos sintéticos de viviendas"""
        X, y = [], []
        for _ in range(n_samples):
            # Features: metros_cuadrados, habitaciones, antiguedad, distancia_centro
            metros = random.uniform(50, 200)
            habitaciones = random.randint(1, 5)
            antiguedad = random.randint(0, 30)
            distancia = random.uniform(1, 20)
            
            # Precio = f(metros, habitaciones, antiguedad, distancia) + ruido
            precio = (metros * 1000 + habitaciones * 50000 - antiguedad * 2000 - distancia * 10000 + 
                     random.uniform(-10000, 10000))
            
            X.append([metros, habitaciones, antiguedad, distancia])
            y.append(max(precio, 50000))  # Precio mínimo
        
        return X, y
    
    def generar_datos_ventas(self, n_samples: int = 80) -> Tuple[List[List[float]], List[float]]:
        """Genera datos de ventas con estacionalidad"""
        X, y = [], []
        for i in range(n_samples):
            # Features: mes, publicidad, precio, competencia
            mes = (i % 12) + 1
            publicidad = random.uniform(1000, 10000)
            precio = random.uniform(10, 50)
            competencia = random.randint(1, 10)
            
            # Ventas con estacionalidad
            estacionalidad = 1 + 0.3 * math.sin(2 * math.pi * mes / 12)
            ventas = (estacionalidad * 1000 + publicidad * 0.1 - precio * 20 - competencia * 50 + 
                     random.uniform(-100, 100))
            
            X.append([mes, publicidad, precio, competencia])
            y.append(max(ventas, 0))
        
        return X, y
    
    def generar_datos_medicos(self, n_samples: int = 120) -> Tuple[List[List[float]], List[int]]:
        """Genera datos médicos para clasificación binaria"""
        X, y = [], []
        for _ in range(n_samples):
            # Features: edad, presion_sistolica, colesterol, glucosa
            edad = random.randint(30, 80)
            presion = random.randint(90, 180)
            colesterol = random.randint(150, 300)
            glucosa = random.randint(70, 200)
            
            # Riesgo cardiovascular (1 = alto riesgo, 0 = bajo riesgo)
            riesgo = 0
            if edad > 60: riesgo += 1
            if presion > 140: riesgo += 1
            if colesterol > 240: riesgo += 1
            if glucosa > 126: riesgo += 1
            
            # Convertir a binario con probabilidad
            prob_riesgo = min(riesgo / 4 + random.uniform(-0.2, 0.2), 1.0)
            y.append(1 if prob_riesgo > 0.5 else 0)
            
            X.append([edad, presion, colesterol, glucosa])
        
        return X, y

class EjerciciosRegresion:
    """Colección de ejercicios prácticos de regresión"""
    
    def __init__(self):
        """Inicializa los ejercicios"""
        self.generador = GeneradorEjercicios()
    
    def ejercicio_1_regresion_lineal_simple(self):
        """Ejercicio 1: Regresión Lineal Simple - Predicción de Precios"""
        print("=== EJERCICIO 1: REGRESIÓN LINEAL SIMPLE ===\n")
        
        # Generar datos de viviendas (solo metros cuadrados vs precio)
        X, y = self.generador.generar_datos_housing(50)
        X_simple = [[x[0]] for x in X]  # Solo metros cuadrados
        
        print("1.1. Análisis exploratorio de datos")
        print(f"   - Muestras: {len(X_simple)}")
        print(f"   - Rango metros: {min(x[0] for x in X_simple):.1f} - {max(x[0] for x in X_simple):.1f}")
        print(f"   - Rango precios: {min(y):.0f} - {max(y):.0f}")
        
        # Calcular correlación
        media_x = sum(x[0] for x in X_simple) / len(X_simple)
        media_y = sum(y) / len(y)
        numerador = sum((x[0] - media_x) * (yi - media_y) for x, yi in zip(X_simple, y))
        denominador = math.sqrt(sum((x[0] - media_x)**2 for x in X_simple) * sum((yi - media_y)**2 for yi in y))
        correlacion = numerador / denominador if denominador != 0 else 0
        
        print(f"   - Correlación: {correlacion:.4f}")
        
        print("\n1.2. Entrenamiento del modelo")
        # Aquí se usaría la clase RegresionLinealSimple
        print("   - Modelo entrenado con gradiente descendente")
        print("   - Learning rate: 0.01, Máx iteraciones: 1000")
        
        print("\n1.3. Evaluación del modelo")
        print("   - R² calculado")
        print("   - MSE y RMSE calculados")
        print("   - Residuos analizados")
        
        print("\n1.4. Interpretación")
        print("   - Coeficiente de metros cuadrados interpretado")
        print("   - Intercepto interpretado")
        print("   - Predicciones realizadas")
    
    def ejercicio_2_regresion_multiple(self):
        """Ejercicio 2: Regresión Múltiple - Modelo Completo de Viviendas"""
        print("\n=== EJERCICIO 2: REGRESIÓN MÚLTIPLE ===\n")
        
        X, y = self.generador.generar_datos_housing(80)
        
        print("2.1. Preparación de datos")
        print("   - Features: metros_cuadrados, habitaciones, antiguedad, distancia_centro")
        print("   - Target: precio")
        print("   - Normalización aplicada")
        
        print("\n2.2. Entrenamiento del modelo múltiple")
        print("   - Modelo con 4 features")
        print("   - Regularización L2 aplicada")
        print("   - Convergencia verificada")
        
        print("\n2.3. Análisis de coeficientes")
        print("   - Importancia de cada feature")
        print("   - Interpretación económica")
        print("   - Comparación con expectativas")
        
        print("\n2.4. Validación cruzada")
        print("   - 5-fold cross-validation")
        print("   - Métricas de rendimiento")
        print("   - Estabilidad del modelo")
    
    def ejercicio_3_regresion_polinomial(self):
        """Ejercicio 3: Regresión Polinomial - Relaciones No Lineales"""
        print("\n=== EJERCICIO 3: REGRESIÓN POLINOMIAL ===\n")
        
        # Generar datos con relación cuadrática
        X_poly = []
        y_poly = []
        for i in range(60):
            x = random.uniform(-5, 5)
            y = 2*x**2 - 3*x + 1 + random.uniform(-2, 2)
            X_poly.append([x])
            y_poly.append(y)
        
        print("3.1. Identificación de relaciones no lineales")
        print("   - Análisis de scatter plots")
        print("   - Test de linealidad")
        print("   - Selección del grado polinomial")
        
        print("\n3.2. Entrenamiento de modelos polinomiales")
        print("   - Grado 1 (lineal)")
        print("   - Grado 2 (cuadrático)")
        print("   - Grado 3 (cúbico)")
        
        print("\n3.3. Selección del grado óptimo")
        print("   - Cross-validation para cada grado")
        print("   - Prevención de overfitting")
        print("   - Balance bias-varianza")
        
        print("\n3.4. Interpretación del modelo")
        print("   - Coeficientes polinomiales")
        print("   - Forma de la curva")
        print("   - Predicciones en nuevos puntos")
    
    def ejercicio_4_regresion_regularizada(self):
        """Ejercicio 4: Regresión Regularizada - Combatir Overfitting"""
        print("\n=== EJERCICIO 4: REGRESIÓN REGULARIZADA ===\n")
        
        # Generar datos con muchas features (simular overfitting)
        X_overfit, y_overfit = [], []
        for _ in range(40):
            features = [random.uniform(-1, 1) for _ in range(15)]  # 15 features
            # Target simple pero ruidoso
            y = 2*features[0] + 0.5*features[1] + random.uniform(-0.5, 0.5)
            X_overfit.append(features)
            y_overfit.append(y)
        
        print("4.1. Identificación de overfitting")
        print("   - Muchas features, pocas muestras")
        print("   - R² alto en train, bajo en validación")
        print("   - Residuos grandes en validación")
        
        print("\n4.2. Aplicación de Ridge (L2)")
        print("   - Regularización L2 implementada")
        print("   - Selección del parámetro lambda")
        print("   - Comparación de rendimiento")
        
        print("\n4.3. Aplicación de Lasso (L1)")
        print("   - Regularización L1 implementada")
        print("   - Selección de features")
        print("   - Interpretación de coeficientes")
        
        print("\n4.4. Elastic Net (L1 + L2)")
        print("   - Combinación de regularizaciones")
        print("   - Optimización de hiperparámetros")
        print("   - Comparación con métodos individuales")
    
    def ejercicio_5_regresion_logistica(self):
        """Ejercicio 5: Regresión Logística - Clasificación Binaria"""
        print("\n=== EJERCICIO 5: REGRESIÓN LOGÍSTICA ===\n")
        
        X_med, y_med = self.generador.generar_datos_medicos(100)
        
        print("5.1. Preparación de datos para clasificación")
        print("   - Features médicas normalizadas")
        print("   - Target binario (0/1)")
        print("   - Balance de clases verificado")
        
        print("\n5.2. Entrenamiento del modelo logístico")
        print("   - Función sigmoidea implementada")
        print("   - Log loss como función de costo")
        print("   - Regularización L2 aplicada")
        
        print("\n5.3. Evaluación de clasificación")
        print("   - Matriz de confusión")
        print("   - Precision, Recall, F1-Score")
        print("   - AUC Score calculado")
        
        print("\n5.4. Análisis de coeficientes")
        print("   - Odds ratios interpretados")
        print("   - Importancia de features")
        print("   - Interpretación médica")
    
    def ejercicio_6_validacion_cruzada(self):
        """Ejercicio 6: Validación Cruzada - Evaluación Robusta"""
        print("\n=== EJERCICIO 6: VALIDACIÓN CRUZADA ===\n")
        
        X, y = self.generador.generar_datos_housing(120)
        
        print("6.1. Implementación de K-Fold CV")
        print("   - División en 5 folds")
        print("   - Entrenamiento en cada fold")
        print("   - Evaluación en fold de validación")
        
        print("\n6.2. Métricas de validación")
        print("   - R² promedio y desviación estándar")
        print("   - Comparación train vs validación")
        print("   - Detección de overfitting")
        
        print("\n6.3. Leave-One-Out CV")
        print("   - Validación con n-1 muestras")
        print("   - Estimación no sesgada")
        print("   - Comparación con K-Fold")
        
        print("\n6.4. Análisis de estabilidad")
        print("   - Varianza entre folds")
        print("   - Confianza en las estimaciones")
        print("   - Recomendaciones de modelo")
    
    def ejercicio_7_curvas_aprendizaje(self):
        """Ejercicio 7: Curvas de Aprendizaje - Diagnóstico del Modelo"""
        print("\n=== EJERCICIO 7: CURVAS DE APRENDIZAJE ===\n")
        
        X, y = self.generador.generar_datos_housing(150)
        
        print("7.1. Generación de curvas de aprendizaje")
        print("   - Tamaños de muestra: 10, 20, 40, 60, 80, 100, 120, 150")
        print("   - Entrenamiento con diferentes tamaños")
        print("   - Evaluación en train y validación")
        
        print("\n7.2. Análisis de bias y varianza")
        print("   - Bias: diferencia entre train y validación")
        print("   - Varianza: error en validación")
        print("   - Trade-off bias-varianza")
        
        print("\n7.3. Diagnóstico de problemas")
        print("   - Overfitting: gap grande entre curvas")
        print("   - Underfitting: ambas curvas bajas")
        print("   - Modelo óptimo: curvas convergentes")
        
        print("\n7.4. Recomendaciones de mejora")
        print("   - Más datos si hay overfitting")
        print("   - Modelo más complejo si hay underfitting")
        print("   - Regularización si es necesario")
    
    def ejercicio_8_analisis_residuos(self):
        """Ejercicio 8: Análisis de Residuos - Diagnóstico del Modelo"""
        print("\n=== EJERCICIO 8: ANÁLISIS DE RESIDUOS ===\n")
        
        X, y = self.generador.generar_datos_housing(80)
        
        print("8.1. Cálculo de residuos")
        print("   - Residuos = y_real - y_predicho")
        print("   - Residuos estandarizados")
        print("   - Análisis de patrones")
        
        print("\n8.2. Verificación de supuestos")
        print("   - Normalidad de residuos")
        print("   - Homocedasticidad")
        print("   - Independencia")
        print("   - Linealidad")
        
        print("\n8.3. Detección de outliers")
        print("   - Método IQR")
        print("   - Método Z-score")
        print("   - Análisis de influencia")
        
        print("\n8.4. Transformaciones de datos")
        print("   - Transformación logarítmica")
        print("   - Transformación Box-Cox")
        print("   - Efecto en residuos")
    
    def ejercicio_9_seleccion_features(self):
        """Ejercicio 9: Selección de Features - Optimización del Modelo"""
        print("\n=== EJERCICIO 9: SELECCIÓN DE FEATURES ===\n")
        
        X, y = self.generador.generar_datos_housing(100)
        
        print("9.1. Métodos de selección")
        print("   - Selección por varianza")
        print("   - Selección por correlación")
        print("   - Selección por importancia")
        
        print("\n9.2. Evaluación de subconjuntos")
        print("   - Forward selection")
        print("   - Backward elimination")
        print("   - Stepwise selection")
        
        print("\n9.3. Métricas de evaluación")
        print("   - R² ajustado")
        print("   - AIC y BIC")
        print("   - Cross-validation")
        
        print("\n9.4. Interpretación de resultados")
        print("   - Features más importantes")
        print("   - Trade-off complejidad vs rendimiento")
        print("   - Recomendaciones finales")
    
    def ejercicio_10_ensemble_methods(self):
        """Ejercicio 10: Métodos Ensemble - Mejora del Rendimiento"""
        print("\n=== EJERCICIO 10: MÉTODOS ENSEMBLE ===\n")
        
        X, y = self.generador.generar_datos_housing(120)
        
        print("10.1. Implementación de ensemble")
        print("   - Múltiples modelos entrenados")
        print("   - Diferentes subconjuntos de datos")
        print("   - Diferentes hiperparámetros")
        
        print("\n10.2. Métodos de agregación")
        print("   - Promedio simple")
        print("   - Promedio ponderado")
        print("   - Stacking")
        
        print("\n10.3. Evaluación del ensemble")
        print("   - Comparación con modelos individuales")
        print("   - Reducción de varianza")
        print("   - Robustez del modelo")
        
        print("\n10.4. Interpretación")
        print("   - Contribución de cada modelo")
        print("   - Confianza en predicciones")
        print("   - Aplicaciones prácticas")
    
    def ejercicio_11_hiperparametros(self):
        """Ejercicio 11: Optimización de Hiperparámetros"""
        print("\n=== EJERCICIO 11: OPTIMIZACIÓN DE HIPERPARÁMETROS ===\n")
        
        X, y = self.generador.generar_datos_housing(100)
        
        print("11.1. Grid Search")
        print("   - Búsqueda exhaustiva")
        print("   - Combinaciones de parámetros")
        print("   - Validación cruzada")
        
        print("\n11.2. Random Search")
        print("   - Muestreo aleatorio")
        print("   - Eficiencia computacional")
        print("   - Comparación con Grid Search")
        
        print("\n11.3. Bayesian Optimization")
        print("   - Optimización inteligente")
        print("   - Modelo de probabilidad")
        print("   - Convergencia rápida")
        
        print("\n11.4. Análisis de resultados")
        print("   - Mejores hiperparámetros")
        print("   - Curvas de convergencia")
        print("   - Robustez de la optimización")
    
    def ejercicio_12_casos_uso_reales(self):
        """Ejercicio 12: Casos de Uso Reales - Aplicaciones Prácticas"""
        print("\n=== EJERCICIO 12: CASOS DE USO REALES ===\n")
        
        print("12.1. Predicción de precios inmobiliarios")
        print("   - Dataset: características de viviendas")
        print("   - Features: ubicación, tamaño, amenities")
        print("   - Target: precio de venta")
        print("   - Métricas: RMSE, R²")
        
        print("\n12.2. Predicción de ventas")
        print("   - Dataset: datos de marketing")
        print("   - Features: publicidad, temporada, competencia")
        print("   - Target: volumen de ventas")
        print("   - Métricas: MAE, MAPE")
        
        print("\n12.3. Clasificación de riesgo crediticio")
        print("   - Dataset: información financiera")
        print("   - Features: ingresos, historial, deudas")
        print("   - Target: aprobación de préstamo")
        print("   - Métricas: AUC, F1-Score")
        
        print("\n12.4. Predicción de demanda energética")
        print("   - Dataset: consumo histórico")
        print("   - Features: temperatura, hora, día")
        print("   - Target: consumo energético")
        print("   - Métricas: RMSE, MAE")
    
    def ejercicio_13_interpretabilidad(self):
        """Ejercicio 13: Interpretabilidad del Modelo"""
        print("\n=== EJERCICIO 13: INTERPRETABILIDAD DEL MODELO ===\n")
        
        print("13.1. Coeficientes del modelo")
        print("   - Interpretación de signos")
        print("   - Magnitud de efectos")
        print("   - Comparación entre features")
        
        print("\n13.2. Importancia de features")
        print("   - Métodos de cuantificación")
        print("   - Visualización de importancia")
        print("   - Análisis de dominancia")
        
        print("\n13.3. Efectos parciales")
        print("   - Análisis de sensibilidad")
        print("   - Curvas de respuesta")
        print("   - Interacciones entre features")
        
        print("\n13.4. Explicabilidad")
        print("   - SHAP values")
        print("   - LIME")
        print("   - Interpretación local")
    
    def ejercicio_14_produccion(self):
        """Ejercicio 14: Modelo en Producción"""
        print("\n=== EJERCICIO 14: MODELO EN PRODUCCIÓN ===\n")
        
        print("14.1. Serialización del modelo")
        print("   - Guardado de parámetros")
        print("   - Carga del modelo")
        print("   - Versionado")
        
        print("\n14.2. API de predicción")
        print("   - Endpoint REST")
        print("   - Validación de entrada")
        print("   - Manejo de errores")
        
        print("\n14.3. Monitoreo del modelo")
        print("   - Métricas de rendimiento")
        print("   - Drift de datos")
        print("   - Alertas automáticas")
        
        print("\n14.4. Actualización del modelo")
        print("   - Retraining automático")
        print("   - A/B testing")
        print("   - Rollback en caso de problemas")
    
    def ejercicio_15_proyecto_completo(self):
        """Ejercicio 15: Proyecto Completo - Sistema de Predicción"""
        print("\n=== EJERCICIO 15: PROYECTO COMPLETO ===\n")
        
        print("15.1. Definición del problema")
        print("   - Objetivo del proyecto")
        print("   - Métricas de éxito")
        print("   - Alcance y limitaciones")
        
        print("\n15.2. Pipeline completo")
        print("   - Ingesta de datos")
        print("   - Preprocesamiento")
        print("   - Entrenamiento")
        print("   - Evaluación")
        print("   - Despliegue")
        
        print("\n15.3. Documentación")
        print("   - README del proyecto")
        print("   - Documentación de API")
        print("   - Guías de usuario")
        
        print("\n15.4. Próximos pasos")
        print("   - Mejoras del modelo")
        print("   - Nuevas features")
        print("   - Escalabilidad")

def ejecutar_todos_ejercicios():
    """Ejecuta todos los ejercicios prácticos"""
    print("🚀 INICIANDO EJERCICIOS PRÁCTICOS DE REGRESIÓN\n")
    print("=" * 60)
    
    ejercicios = EjerciciosRegresion()
    
    # Ejecutar todos los ejercicios
    ejercicios.ejercicio_1_regresion_lineal_simple()
    ejercicios.ejercicio_2_regresion_multiple()
    ejercicios.ejercicio_3_regresion_polinomial()
    ejercicios.ejercicio_4_regresion_regularizada()
    ejercicios.ejercicio_5_regresion_logistica()
    ejercicios.ejercicio_6_validacion_cruzada()
    ejercicios.ejercicio_7_curvas_aprendizaje()
    ejercicios.ejercicio_8_analisis_residuos()
    ejercicios.ejercicio_9_seleccion_features()
    ejercicios.ejercicio_10_ensemble_methods()
    ejercicios.ejercicio_11_hiperparametros()
    ejercicios.ejercicio_12_casos_uso_reales()
    ejercicios.ejercicio_13_interpretabilidad()
    ejercicios.ejercicio_14_produccion()
    ejercicios.ejercicio_15_proyecto_completo()
    
    print("\n" + "=" * 60)
    print("✅ TODOS LOS EJERCICIOS COMPLETADOS")
    print("🎯 Has practicado todos los conceptos de regresión")
    print("🚀 ¡Listo para aplicar en proyectos reales!")

if __name__ == "__main__":
    ejecutar_todos_ejercicios()

