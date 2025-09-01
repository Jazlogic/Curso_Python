# Ejercicios Prácticos - Matemáticas y Estadística para ML
# Clase 1: Matemáticas y Estadística para ML
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo contiene 20 ejercicios prácticos completos para aplicar
los conceptos aprendidos en matemáticas y estadística para ML.

Navegación:
- Anterior: [distribuciones_probabilidad.py](distribuciones_probabilidad.py)
- Volver a: [Parte 1: Fundamentos](../README.md)
"""

import math
import random
from typing import List, Tuple, Dict, Optional
from fundamentos_matematicos import Vector, Matrix, derivative_numerical, gradient_numerical
from estadistica_descriptiva import EstadisticasDescriptivas, correlacion_pearson

# =============================================================================
# EJERCICIOS DE ÁLGEBRA LINEAL (1-5)
# =============================================================================

def ejercicio_1_calculadora_vectores():
    """Ejercicio 1: Calculadora de Vectores"""
    print("=== EJERCICIO 1: CALCULADORA DE VECTORES ===")
    
    # Crear vectores de ejemplo
    v1 = Vector([3, 4, 0])
    v2 = Vector([1, 2, 3])
    
    # Calcular operaciones básicas
    suma = v1 + v2
    resta = v1 - v2
    escalado = v1 * 2
    
    print(f"v1 = {v1}")
    print(f"v2 = {v2}")
    print(f"v1 + v2 = {suma}")
    print(f"v1 - v2 = {resta}")
    print(f"v1 * 2 = {escalado}")
    print(f"v1 · v2 = {v1.dot_product(v2)}")
    print(f"|v1| = {v1.magnitude():.4f}")
    
    return {"suma": suma, "resta": resta, "escalado": escalado}

def ejercicio_2_multiplicador_matrices():
    """Ejercicio 2: Multiplicador de Matrices"""
    print("\n=== EJERCICIO 2: MULTIPLICADOR DE MATRICES ===")
    
    # Crear matrices de ejemplo
    m1 = Matrix([[1, 2], [3, 4]])
    m2 = Matrix([[5, 6], [7, 8]])
    
    # Multiplicar matrices
    producto = m1 * m2
    
    print(f"Matriz 1:\n{m1}")
    print(f"Matriz 2:\n{m2}")
    print(f"Producto:\n{producto}")
    
    return {"producto": producto}

def ejercicio_3_resolvedor_sistemas():
    """Ejercicio 3: Resolvedor de Sistemas Lineales"""
    print("\n=== EJERCICIO 3: RESUELVE SISTEMA LINEAL ===")
    
    # Sistema: 2x + y = 5, x + 3y = 6
    coeficientes = Matrix([[2, 1], [1, 3]])
    constantes = [5, 6]
    
    # Calcular determinante
    det = coeficientes.determinant()
    
    # Usar regla de Cramer
    if det != 0:
        # Matriz para x
        mx = Matrix([[5, 1], [6, 3]])
        # Matriz para y
        my = Matrix([[2, 5], [1, 6]])
        
        x = mx.determinant() / det
        y = my.determinant() / det
        
        print(f"Sistema: 2x + y = 5, x + 3y = 6")
        print(f"x = {x:.2f}, y = {y:.2f}")
        
        return {"x": x, "y": y}
    else:
        print("El sistema no tiene solución única")
        return None

def ejercicio_4_eigenvalores():
    """Ejercicio 4: Calculadora de Eigenvalores 2x2"""
    print("\n=== EJERCICIO 4: EIGENVALORES DE MATRIZ 2X2 ===")
    
    # Matriz 2x2: [[a, b], [c, d]]
    a, b, c, d = 4, 1, 2, 3
    
    # Ecuación característica: λ² - (a+d)λ + (ad-bc) = 0
    # λ² - 7λ + 10 = 0
    # λ = (7 ± √(49-40))/2 = (7 ± 3)/2
    
    lambda1 = (7 + math.sqrt(9)) / 2
    lambda2 = (7 - math.sqrt(9)) / 2
    
    print(f"Matriz: [[{a}, {b}], [{c}, {d}]]")
    print(f"Eigenvalores: λ₁ = {lambda1}, λ₂ = {lambda2}")
    
    return {"lambda1": lambda1, "lambda2": lambda2}

def ejercicio_5_transformaciones_lineales():
    """Ejercicio 5: Transformaciones Lineales"""
    print("\n=== EJERCICIO 5: TRANSFORMACIONES LINEALES ===")
    
    # Matriz de rotación 2D (45 grados)
    angulo = math.pi / 4  # 45 grados
    cos_a = math.cos(angulo)
    sin_a = math.sin(angulo)
    
    matriz_rotacion = Matrix([[cos_a, -sin_a], [sin_a, cos_a]])
    
    # Vector original
    v = Vector([1, 0])
    
    # Aplicar transformación
    v_rotado = Vector([
        matriz_rotacion[0, 0] * v[0] + matriz_rotacion[0, 1] * v[1],
        matriz_rotacion[1, 0] * v[0] + matriz_rotacion[1, 1] * v[1]
    ])
    
    print(f"Vector original: {v}")
    print(f"Matriz de rotación (45°):\n{matriz_rotacion}")
    print(f"Vector rotado: {v_rotado}")
    
    return {"vector_original": v, "vector_rotado": v_rotado}

# =============================================================================
# EJERCICIOS DE ESTADÍSTICA (6-10)
# =============================================================================

def ejercicio_6_analizador_datos():
    """Ejercicio 6: Analizador de Datos Completo"""
    print("\n=== EJERCICIO 6: ANALIZADOR DE DATOS COMPLETO ===")
    
    # Datos de ejemplo: precios de productos
    precios = [25.50, 30.00, 45.75, 22.25, 38.90, 55.00, 42.30, 28.75, 35.60, 48.90]
    
    # Crear objeto de estadísticas
    stats = EstadisticasDescriptivas(precios)
    
    # Obtener resumen completo
    resumen = stats.resumen_completo()
    
    print(f"Datos: {precios}")
    print(f"Media: ${resumen['media']:.2f}")
    print(f"Mediana: ${resumen['mediana']:.2f}")
    print(f"Desviación estándar: ${resumen['desviacion_muestral']:.2f}")
    print(f"Rango: ${resumen['rango']:.2f}")
    
    return resumen

def ejercicio_7_detector_outliers():
    """Ejercicio 7: Detector de Outliers Inteligente"""
    print("\n=== EJERCICIO 7: DETECTOR DE OUTLIERS ===")
    
    # Datos con outliers
    datos = [10, 12, 15, 18, 20, 22, 25, 28, 30, 100, 150, 200]
    
    # Detectar outliers usando ambos métodos
    from estadistica_descriptiva import detectar_outliers_iqr, detectar_outliers_zscore
    
    outliers_iqr = detectar_outliers_iqr(datos)
    outliers_zscore = detectar_outliers_zscore(datos)
    
    print(f"Datos: {datos}")
    print(f"Outliers (IQR): {[datos[i] for i in outliers_iqr]}")
    print(f"Outliers (Z-score): {[datos[i] for i in outliers_zscore]}")
    
    return {"outliers_iqr": outliers_iqr, "outliers_zscore": outliers_zscore}

def ejercicio_8_correlacion_ventas():
    """Ejercicio 8: Análisis de Correlación de Ventas"""
    print("\n=== EJERCICIO 8: CORRELACIÓN DE VENTAS ===")
    
    # Datos de ventas y publicidad
    ventas = [100, 120, 140, 160, 180, 200, 220, 240, 260, 280]
    publicidad = [10, 12, 14, 16, 18, 20, 22, 24, 26, 28]
    
    # Calcular correlación
    correlacion = correlacion_pearson(ventas, publicidad)
    
    print(f"Ventas: {ventas}")
    print(f"Publicidad: {publicidad}")
    print(f"Correlación de Pearson: {correlacion:.4f}")
    
    # Interpretar correlación
    if correlacion > 0.7:
        interpretacion = "Correlación fuerte positiva"
    elif correlacion > 0.3:
        interpretacion = "Correlación moderada positiva"
    elif correlacion > -0.3:
        interpretacion = "Correlación débil"
    elif correlacion > -0.7:
        interpretacion = "Correlación moderada negativa"
    else:
        interpretacion = "Correlación fuerte negativa"
    
    print(f"Interpretación: {interpretacion}")
    
    return {"correlacion": correlacion, "interpretacion": interpretacion}

def ejercicio_9_distribucion_edades():
    """Ejercicio 9: Análisis de Distribución de Edades"""
    print("\n=== EJERCICIO 9: DISTRIBUCIÓN DE EDADES ===")
    
    # Generar datos de edades (distribución normal)
    from estadistica_descriptiva import generar_datos_normales
    
    edades = generar_datos_normales(100, media=35, desviacion=8)
    
    # Crear estadísticas
    stats = EstadisticasDescriptivas(edades)
    
    # Calcular percentiles importantes
    p25 = stats.percentil(25)
    p50 = stats.percentil(50)
    p75 = stats.percentil(75)
    p90 = stats.percentil(90)
    
    print(f"Tamaño de muestra: {len(edades)}")
    print(f"Media: {stats.media_aritmetica():.1f} años")
    print(f"Mediana: {p50:.1f} años")
    print(f"Percentil 25: {p25:.1f} años")
    print(f"Percentil 75: {p75:.1f} años")
    print(f"Percentil 90: {p90:.1f} años")
    
    return {"edades": edades, "percentiles": {"p25": p25, "p50": p50, "p75": p75, "p90": p90}}

def ejercicio_10_testing_hipotesis():
    """Ejercicio 10: Testing de Hipótesis Básico"""
    print("\n=== EJERCICIO 10: TESTING DE HIPÓTESIS ===")
    
    # Datos de dos grupos (ejemplo: tiempo de respuesta)
    grupo_a = [2.1, 2.3, 2.0, 2.2, 2.1, 2.4, 2.0, 2.3]
    grupo_b = [2.5, 2.7, 2.6, 2.4, 2.8, 2.5, 2.6, 2.7]
    
    # Calcular estadísticas de cada grupo
    stats_a = EstadisticasDescriptivas(grupo_a)
    stats_b = EstadisticasDescriptivas(grupo_b)
    
    # Calcular diferencia de medias
    diferencia_medias = stats_b.media_aritmetica() - stats_a.media_aritmetica()
    
    # Calcular error estándar de la diferencia
    var_a = stats_a.varianza(False)
    var_b = stats_b.varianza(False)
    n_a = len(grupo_a)
    n_b = len(grupo_b)
    
    error_estandar = math.sqrt((var_a/n_a) + (var_b/n_b))
    
    # Calcular Z-score
    z_score = diferencia_medias / error_estandar
    
    print(f"Grupo A: {grupo_a}")
    print(f"Grupo B: {grupo_b}")
    print(f"Diferencia de medias: {diferencia_medias:.3f}")
    print(f"Z-score: {z_score:.3f}")
    
    # Interpretar resultado
    if abs(z_score) > 1.96:
        resultado = "Diferencia estadísticamente significativa (p < 0.05)"
    else:
        resultado = "Diferencia no estadísticamente significativa (p ≥ 0.05)"
    
    print(f"Resultado: {resultado}")
    
    return {"z_score": z_score, "resultado": resultado}

# =============================================================================
# EJERCICIOS DE CÁLCULO (11-15)
# =============================================================================

def ejercicio_11_derivadas_numericas():
    """Ejercicio 11: Calculadora de Derivadas Numéricas"""
    print("\n=== EJERCICIO 11: DERIVADAS NUMÉRICAS ===")
    
    # Función: f(x) = x³ - 2x + 1
    def f(x):
        return x**3 - 2*x + 1
    
    # Derivada analítica: f'(x) = 3x² - 2
    def f_derivada(x):
        return 3*x**2 - 2
    
    # Calcular derivada numérica en varios puntos
    puntos = [0, 1, 2, -1]
    
    for x in puntos:
        derivada_numerica = derivative_numerical(f, x)
        derivada_analitica = f_derivada(x)
        error = abs(derivada_numerica - derivada_analitica)
        
        print(f"x = {x}:")
        print(f"  Derivada numérica: {derivada_numerica:.6f}")
        print(f"  Derivada analítica: {derivada_analitica:.6f}")
        print(f"  Error: {error:.6f}")
    
    return {"puntos": puntos, "funcion": "x³ - 2x + 1"}

def ejercicio_12_optimizador_funciones():
    """Ejercicio 12: Optimizador de Funciones"""
    print("\n=== EJERCICIO 12: OPTIMIZADOR DE FUNCIONES ===")
    
    # Función objetivo: f(x,y) = (x-3)² + (y-2)² + 5
    def f(xy):
        x, y = xy
        return (x-3)**2 + (y-2)**2 + 5
    
    def gradiente_f(xy):
        x, y = xy
        return [2*(x-3), 2*(y-2)]
    
    # Punto inicial
    punto_inicial = [0, 0]
    
    # Optimizar usando descenso de gradiente
    from fundamentos_matematicos import gradient_descent
    
    punto_optimo, historial = gradient_descent(
        f, gradiente_f, punto_inicial, 
        learning_rate=0.1, max_iterations=100
    )
    
    print(f"Función: f(x,y) = (x-3)² + (y-2)² + 5")
    print(f"Punto inicial: {punto_inicial}")
    print(f"Punto óptimo: [{punto_optimo[0]:.6f}, {punto_optimo[1]:.6f}]")
    print(f"Valor mínimo: {f(punto_optimo):.6f}")
    print(f"Iteraciones: {len(historial)}")
    
    return {"punto_optimo": punto_optimo, "valor_minimo": f(punto_optimo)}

def ejercicio_13_gradientes_multivariables():
    """Ejercicio 13: Calculadora de Gradientes Multivariables"""
    print("\n=== EJERCICIO 13: GRADIENTES MULTIVARIABLES ===")
    
    # Función: f(x,y,z) = x² + y² + z²
    def f(xyz):
        x, y, z = xyz
        return x**2 + y**2 + z**2
    
    # Puntos donde calcular gradiente
    puntos = [[1, 2, 3], [0, 0, 0], [-1, -2, -3]]
    
    for i, punto in enumerate(puntos):
        gradiente = gradient_numerical(f, punto)
        print(f"Punto {i+1}: {punto}")
        print(f"  Gradiente: {[round(g, 6) for g in gradiente]}")
        
        # Gradiente analítico: [2x, 2y, 2z]
        gradiente_analitico = [2*p for p in punto]
        print(f"  Gradiente analítico: {gradiente_analitico}")
    
    return {"funcion": "f(x,y,z) = x² + y² + z²", "puntos": puntos}

def ejercicio_14_integracion_numerica():
    """Ejercicio 14: Integrador Numérico Básico"""
    print("\n=== EJERCICIO 14: INTEGRACIÓN NUMÉRICA ===")
    
    # Función a integrar: f(x) = x²
    def f(x):
        return x**2
    
    # Integrar de 0 a 2 usando regla del trapecio
    a, b = 0, 2
    n = 1000  # Número de trapecios
    h = (b - a) / n
    
    # Calcular integral
    integral = 0
    for i in range(n):
        x1 = a + i * h
        x2 = a + (i + 1) * h
        integral += (f(x1) + f(x2)) * h / 2
    
    # Valor exacto: ∫x²dx = x³/3 de 0 a 2 = 8/3
    valor_exacto = 8/3
    error = abs(integral - valor_exacto)
    
    print(f"Función: f(x) = x²")
    print(f"Límites: [{a}, {b}]")
    print(f"Integral numérica: {integral:.6f}")
    print(f"Valor exacto: {valor_exacto:.6f}")
    print(f"Error: {error:.6f}")
    
    return {"integral": integral, "valor_exacto": valor_exacto, "error": error}

def ejercicio_15_raices_ecuaciones():
    """Ejercicio 15: Resolvedor de Ecuaciones"""
    print("\n=== EJERCICIO 15: RESUELVE ECUACIONES ===")
    
    # Ecuación: x³ - 6x² + 11x - 6 = 0
    def f(x):
        return x**3 - 6*x**2 + 11*x - 6
    
    # Encontrar raíces en diferentes intervalos
    intervalos = [(0, 2), (2, 4), (4, 6)]
    
    from fundamentos_matematicos import find_root_bisection
    
    raices = []
    for a, b in intervalos:
        try:
            raiz = find_root_bisection(f, a, b)
            raices.append(raiz)
            print(f"Raíz en [{a}, {b}]: x = {raiz:.6f}")
            print(f"  Verificación: f({raiz:.6f}) = {f(raiz):.6f}")
        except ValueError as e:
            print(f"Intervalo [{a}, {b}]: {e}")
    
    return {"ecuacion": "x³ - 6x² + 11x - 6 = 0", "raices": raices}

# =============================================================================
# EJERCICIOS AVANZADOS (16-20)
# =============================================================================

def ejercicio_16_regresion_lineal():
    """Ejercicio 16: Sistema de Regresión Lineal desde Cero"""
    print("\n=== EJERCICIO 16: REGRESIÓN LINEAL DESDE CERO ===")
    
    # Datos de ejemplo: horas de estudio vs calificación
    x = [2, 3, 4, 5, 6, 7, 8, 9, 10]
    y = [65, 70, 75, 80, 85, 88, 92, 95, 98]
    
    # Calcular medias
    n = len(x)
    media_x = sum(x) / n
    media_y = sum(y) / n
    
    # Calcular coeficientes de regresión
    numerador = sum((x[i] - media_x) * (y[i] - media_y) for i in range(n))
    denominador = sum((x[i] - media_x) ** 2 for i in range(n))
    
    if denominador != 0:
        pendiente = numerador / denominador
        intercepto = media_y - pendiente * media_x
        
        print(f"Datos: x={x}, y={y}")
        print(f"Ecuación: y = {pendiente:.2f}x + {intercepto:.2f}")
        
        # Predicción
        horas_estudio = 12
        prediccion = pendiente * horas_estudio + intercepto
        print(f"Predicción para {horas_estudio} horas: {prediccion:.1f}")
        
        return {"pendiente": pendiente, "intercepto": intercepto, "prediccion": prediccion}
    else:
        print("No se puede calcular la regresión (denominador = 0)")
        return None

def ejercicio_17_clasificador_bayesiano():
    """Ejercicio 17: Clasificador Bayesiano Simple"""
    print("\n=== EJERCICIO 17: CLASIFICADOR BAYESIANO ===")
    
    # Datos de entrenamiento: altura y peso para clasificar género
    # (simplificado para el ejemplo)
    alturas_hombres = [175, 180, 185, 170, 178, 182]
    alturas_mujeres = [160, 165, 170, 155, 168, 162]
    
    # Calcular probabilidades a priori
    n_hombres = len(alturas_hombres)
    n_mujeres = len(alturas_mujeres)
    n_total = n_hombres + n_mujeres
    
    p_hombre = n_hombres / n_total
    p_mujer = n_mujeres / n_total
    
    # Calcular medias y desviaciones
    stats_hombres = EstadisticasDescriptivas(alturas_hombres)
    stats_mujeres = EstadisticasDescriptivas(alturas_mujeres)
    
    media_h = stats_hombres.media_aritmetica()
    desv_h = stats_hombres.desviacion_estandar()
    media_m = stats_mujeres.media_aritmetica()
    desv_m = stats_mujeres.desviacion_estandar()
    
    # Función de densidad de probabilidad normal
    def pdf_normal(x, media, desv):
        if desv == 0:
            return 0
        return (1 / (desv * math.sqrt(2 * math.pi))) * math.exp(-0.5 * ((x - media) / desv) ** 2)
    
    # Clasificar nueva altura
    nueva_altura = 175
    
    # Calcular probabilidades posteriores
    p_altura_hombre = pdf_normal(nueva_altura, media_h, desv_h)
    p_altura_mujer = pdf_normal(nueva_altura, media_m, desv_m)
    
    p_hombre_altura = p_altura_hombre * p_hombre
    p_mujer_altura = p_altura_mujer * p_mujer
    
    # Normalizar
    total = p_hombre_altura + p_mujer_altura
    if total > 0:
        p_hombre_altura /= total
        p_mujer_altura /= total
    
    print(f"Altura a clasificar: {nueva_altura} cm")
    print(f"P(Hombre|Altura): {p_hombre_altura:.4f}")
    print(f"P(Mujer|Altura): {p_mujer_altura:.4f}")
    
    clasificacion = "Hombre" if p_hombre_altura > p_mujer_altura else "Mujer"
    print(f"Clasificación: {clasificacion}")
    
    return {"clasificacion": clasificacion, "probabilidades": {"hombre": p_hombre_altura, "mujer": p_mujer_altura}}

def ejercicio_18_pca_basico():
    """Ejercicio 18: Análisis de Componentes Principales Básico"""
    print("\n=== EJERCICIO 18: PCA BÁSICO ===")
    
    # Datos 2D de ejemplo
    datos = [[1, 2], [2, 4], [3, 6], [4, 8], [5, 10]]
    
    # Convertir a formato de columnas
    x = [punto[0] for punto in datos]
    y = [punto[1] for punto in datos]
    
    # Calcular medias
    media_x = sum(x) / len(x)
    media_y = sum(y) / len(y)
    
    # Centrar datos
    x_centrado = [xi - media_x for xi in x]
    y_centrado = [yi - media_y for yi in y]
    
    # Calcular matriz de covarianza
    n = len(x)
    cov_xx = sum(xi * xi for xi in x_centrado) / (n - 1)
    cov_yy = sum(yi * yi for yi in y_centrado) / (n - 1)
    cov_xy = sum(xi * yi for xi, yi in zip(x_centrado, y_centrado)) / (n - 1)
    
    # Para datos 2D, los eigenvalores son las raíces de la ecuación cuadrática
    # λ² - (cov_xx + cov_yy)λ + (cov_xx*cov_yy - cov_xy²) = 0
    
    a = 1
    b = -(cov_xx + cov_yy)
    c = cov_xx * cov_yy - cov_xy**2
    
    # Calcular eigenvalores
    discriminante = b**2 - 4*a*c
    if discriminante >= 0:
        lambda1 = (-b + math.sqrt(discriminante)) / (2*a)
        lambda2 = (-b - math.sqrt(discriminante)) / (2*a)
        
        print(f"Datos originales: {datos}")
        print(f"Eigenvalores: λ₁ = {lambda1:.4f}, λ₂ = {lambda2:.4f}")
        print(f"Varianza explicada por PC1: {lambda1/(lambda1+lambda2)*100:.1f}%")
        
        return {"eigenvalores": [lambda1, lambda2], "varianza_explicada": lambda1/(lambda1+lambda2)}
    else:
        print("No se pueden calcular eigenvalores reales")
        return None

def ejercicio_19_monte_carlo():
    """Ejercicio 19: Simulador de Monte Carlo"""
    print("\n=== EJERCICIO 19: SIMULADOR DE MONTE CARLO ===")
    
    # Estimar π usando Monte Carlo
    n_puntos = 100000
    puntos_dentro = 0
    
    for _ in range(n_puntos):
        # Generar punto aleatorio en cuadrado [-1, 1] x [-1, 1]
        x = random.uniform(-1, 1)
        y = random.uniform(-1, 1)
        
        # Verificar si está dentro del círculo unitario
        if x**2 + y**2 <= 1:
            puntos_dentro += 1
    
    # Estimar π
    pi_estimado = 4 * puntos_dentro / n_puntos
    error = abs(pi_estimado - math.pi)
    
    print(f"Puntos totales: {n_puntos}")
    print(f"Puntos dentro del círculo: {puntos_dentro}")
    print(f"π estimado: {pi_estimado:.6f}")
    print(f"π real: {math.pi:.6f}")
    print(f"Error: {error:.6f}")
    
    return {"pi_estimado": pi_estimado, "error": error, "n_puntos": n_puntos}

def ejercicio_20_optimizador_hiperparametros():
    """Ejercicio 20: Optimizador de Hiperparámetros"""
    print("\n=== EJERCICIO 20: OPTIMIZADOR DE HIPERPARÁMETROS ===")
    
    # Función objetivo simulada (ejemplo: precisión de modelo)
    def funcion_objetivo(params):
        learning_rate, batch_size, epochs = params
        
        # Simular función de pérdida
        # En la práctica, esto sería el entrenamiento real del modelo
        loss = (learning_rate - 0.01)**2 + (batch_size - 32)**2/100 + (epochs - 100)**2/1000
        
        # Convertir a precisión (mayor precisión = menor pérdida)
        precision = max(0, 1 - loss)
        return precision
    
    # Parámetros a optimizar
    learning_rates = [0.001, 0.01, 0.1]
    batch_sizes = [16, 32, 64]
    epochs_list = [50, 100, 200]
    
    # Búsqueda en cuadrícula
    mejor_precision = 0
    mejores_params = None
    
    for lr in learning_rates:
        for bs in batch_sizes:
            for ep in epochs_list:
                params = [lr, bs, ep]
                precision = funcion_objetivo(params)
                
                if precision > mejor_precision:
                    mejor_precision = precision
                    mejores_params = params
    
    print(f"Mejores hiperparámetros encontrados:")
    print(f"  Learning Rate: {mejores_params[0]}")
    print(f"  Batch Size: {mejores_params[1]}")
    print(f"  Epochs: {mejores_params[2]}")
    print(f"Precisión estimada: {mejor_precision:.4f}")
    
    return {"mejores_params": mejores_params, "precision": mejor_precision}

# =============================================================================
# FUNCIÓN PRINCIPAL
# =============================================================================

def ejecutar_todos_ejercicios():
    """Ejecuta todos los ejercicios prácticos"""
    print("EJERCICIOS PRÁCTICOS - MATEMÁTICAS Y ESTADÍSTICA PARA ML")
    print("=" * 60)
    print("Este archivo contiene 20 ejercicios prácticos completos:")
    print("1-5: Álgebra Lineal")
    print("6-10: Estadística")
    print("11-15: Cálculo")
    print("16-20: Aplicaciones Avanzadas")
    print()
    
    resultados = {}
    
    try:
        # Ejecutar ejercicios de álgebra lineal
        print("EJERCICIOS DE ÁLGEBRA LINEAL:")
        print("-" * 30)
        resultados["ejercicio_1"] = ejercicio_1_calculadora_vectores()
        resultados["ejercicio_2"] = ejercicio_2_multiplicador_matrices()
        resultados["ejercicio_3"] = ejercicio_3_resolvedor_sistemas()
        resultados["ejercicio_4"] = ejercicio_4_eigenvalores()
        resultados["ejercicio_5"] = ejercicio_5_transformaciones_lineales()
        
        # Ejecutar ejercicios de estadística
        print("\nEJERCICIOS DE ESTADÍSTICA:")
        print("-" * 30)
        resultados["ejercicio_6"] = ejercicio_6_analizador_datos()
        resultados["ejercicio_7"] = ejercicio_7_detector_outliers()
        resultados["ejercicio_8"] = ejercicio_8_correlacion_ventas()
        resultados["ejercicio_9"] = ejercicio_9_distribucion_edades()
        resultados["ejercicio_10"] = ejercicio_10_testing_hipotesis()
        
        # Ejecutar ejercicios de cálculo
        print("\nEJERCICIOS DE CÁLCULO:")
        print("-" * 30)
        resultados["ejercicio_11"] = ejercicio_11_derivadas_numericas()
        resultados["ejercicio_12"] = ejercicio_12_optimizador_funciones()
        resultados["ejercicio_13"] = ejercicio_13_gradientes_multivariables()
        resultados["ejercicio_14"] = ejercicio_14_integracion_numerica()
        resultados["ejercicio_15"] = ejercicio_15_raices_ecuaciones()
        
        # Ejecutar ejercicios avanzados
        print("\nEJERCICIOS AVANZADOS:")
        print("-" * 30)
        resultados["ejercicio_16"] = ejercicio_16_regresion_lineal()
        resultados["ejercicio_17"] = ejercicio_17_clasificador_bayesiano()
        resultados["ejercicio_18"] = ejercicio_18_pca_basico()
        resultados["ejercicio_19"] = ejercicio_19_monte_carlo()
        resultados["ejercicio_20"] = ejercicio_20_optimizador_hiperparametros()
        
        print("\n" + "=" * 60)
        print("¡TODOS LOS 20 EJERCICIOS COMPLETADOS EXITOSAMENTE!")
        print("Has aplicado exitosamente todos los conceptos de matemáticas y estadística.")
        
        return resultados
        
    except Exception as e:
        print(f"\nError durante la ejecución: {e}")
        print("Revisa el código y asegúrate de que todos los archivos estén disponibles.")
        return None

if __name__ == "__main__":
    # Ejecutar todos los ejercicios
    resultados = ejecutar_todos_ejercicios()
    
    if resultados:
        print(f"\nResumen de resultados obtenidos:")
        for i, (ejercicio, resultado) in enumerate(resultados.items(), 1):
            print(f"Ejercicio {i}: {ejercicio} - Completado")

# =============================================================================
# NAVEGACIÓN DEL ARCHIVO
# =============================================================================
"""
Navegación hacia otros archivos de la clase:

ANTERIOR:
- [distribuciones_probabilidad.py](distribuciones_probabilidad.py) - Distribuciones de probabilidad
- [algebra_lineal_basico.py](algebra_lineal_basico.py) - Álgebra lineal avanzado

SIGUIENTE:
- [Clase 2: Introducción a ML](../clase_2_introduccion_ml/README.md)

NAVEGACIÓN PRINCIPAL:
- [Volver a Parte 1: Fundamentos](../README.md)
- [Volver al Módulo Principal](../../README.md)
"""
