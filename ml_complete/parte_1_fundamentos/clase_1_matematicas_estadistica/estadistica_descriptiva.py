# Estadística Descriptiva para Machine Learning
# Clase 1: Matemáticas y Estadística para ML
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa estadísticas descriptivas completas desde cero.
Cada función está completamente documentada línea por línea para facilitar el aprendizaje.

Navegación:
- Anterior: [fundamentos_matematicos.py](fundamentos_matematicos.py)
- Siguiente: [distribuciones_probabilidad.py](distribuciones_probabilidad.py)
- Volver a: [Parte 1: Fundamentos](../README.md)
"""

import math
import random
from typing import List, Tuple, Dict, Optional, Union
from dataclasses import dataclass
from collections import Counter

# =============================================================================
# 1. CLASE ESTADISTICAS DESCRIPTIVAS - IMPLEMENTACIÓN DESDE CERO
# =============================================================================

class EstadisticasDescriptivas:
    """
    Clase que implementa todas las estadísticas descriptivas básicas desde cero.
    Esta clase proporciona métodos para analizar datos numéricos sin librerías externas.
    """
    
    def __init__(self, datos: List[float]):
        """
        Constructor de la clase de estadísticas descriptivas.
        
        Args:
            datos: Lista de números para analizar
        """
        # Validar que todos los datos sean números
        if not all(isinstance(x, (int, float)) for x in datos):
            raise ValueError("Todos los datos deben ser números")
        
        # Almacenar datos y ordenarlos para cálculos eficientes
        self.datos_originales = datos.copy()  # Copia para preservar datos originales
        self.datos_ordenados = sorted(datos)  # Datos ordenados para cálculos
        self.n = len(datos)                   # Tamaño de la muestra
        
        # Validar que haya datos
        if self.n == 0:
            raise ValueError("La lista de datos no puede estar vacía")
    
    def media_aritmetica(self) -> float:
        """
        Calcula la media aritmética (promedio) de los datos.
        
        Returns:
            Media aritmética de los datos
        """
        # Sumar todos los datos
        suma_total = sum(self.datos_originales)
        
        # Dividir por el número de datos
        media = suma_total / self.n
        
        return media
    
    def mediana(self) -> float:
        """
        Calcula la mediana de los datos.
        La mediana es el valor central cuando los datos están ordenados.
        
        Returns:
            Mediana de los datos
        """
        # Si el número de datos es impar, la mediana es el valor central
        if self.n % 2 == 1:
            # Índice del elemento central
            indice_central = self.n // 2
            mediana = self.datos_ordenados[indice_central]
        else:
            # Si es par, la mediana es el promedio de los dos valores centrales
            indice_central_1 = (self.n // 2) - 1
            indice_central_2 = self.n // 2
            
            valor_1 = self.datos_ordenados[indice_central_1]
            valor_2 = self.datos_ordenados[indice_central_2]
            
            mediana = (valor_1 + valor_2) / 2
        
        return mediana
    
    def moda(self) -> List[float]:
        """
        Calcula la moda de los datos (valores que aparecen con mayor frecuencia).
        
        Returns:
            Lista de valores modales (puede haber más de uno)
        """
        # Contar frecuencia de cada valor
        frecuencias = Counter(self.datos_originales)
        
        # Encontrar la frecuencia máxima
        frecuencia_maxima = max(frecuencias.values())
        
        # Obtener todos los valores con frecuencia máxima
        modas = [valor for valor, frecuencia in frecuencias.items() 
                if frecuencia == frecuencia_maxima]
        
        return modas
    
    def varianza(self, poblacional: bool = False) -> float:
        """
        Calcula la varianza de los datos.
        
        Args:
            poblacional: Si es True, calcula varianza poblacional (n)
                       Si es False, calcula varianza muestral (n-1)
        
        Returns:
            Varianza de los datos
        """
        # Calcular media
        media = self.media_aritmetica()
        
        # Calcular suma de cuadrados de diferencias
        suma_cuadrados = sum((x - media) ** 2 for x in self.datos_originales)
        
        # Dividir por n (poblacional) o n-1 (muestral)
        divisor = self.n if poblacional else (self.n - 1)
        
        # Evitar división por cero
        if divisor == 0:
            return 0
        
        varianza = suma_cuadrados / divisor
        
        return varianza
    
    def desviacion_estandar(self, poblacional: bool = False) -> float:
        """
        Calcula la desviación estándar de los datos.
        
        Args:
            poblacional: Si es True, calcula desviación poblacional
                       Si es False, calcula desviación muestral
        
        Returns:
            Desviación estándar de los datos
        """
        # La desviación estándar es la raíz cuadrada de la varianza
        varianza = self.varianza(poblacional)
        desviacion = math.sqrt(varianza)
        
        return desviacion
    
    def rango(self) -> float:
        """
        Calcula el rango de los datos (diferencia entre máximo y mínimo).
        
        Returns:
            Rango de los datos
        """
        # El rango es la diferencia entre el valor máximo y mínimo
        rango = self.datos_ordenados[-1] - self.datos_ordenados[0]
        
        return rango
    
    def rango_intercuartil(self) -> float:
        """
        Calcula el rango intercuartil (IQR) de los datos.
        
        Returns:
            Rango intercuartil (Q3 - Q1)
        """
        # Calcular primer y tercer cuartil
        q1 = self.percentil(25)
        q3 = self.percentil(75)
        
        # IQR = Q3 - Q1
        iqr = q3 - q1
        
        return iqr
    
    def percentil(self, p: float) -> float:
        """
        Calcula el percentil p de los datos.
        
        Args:
            p: Percentil deseado (0-100)
        
        Returns:
            Valor del percentil p
        """
        # Validar que p esté en el rango [0, 100]
        if not 0 <= p <= 100:
            raise ValueError("El percentil debe estar entre 0 y 100")
        
        # Si p = 0, retornar el valor mínimo
        if p == 0:
            return self.datos_ordenados[0]
        
        # Si p = 100, retornar el valor máximo
        if p == 100:
            return self.datos_ordenados[-1]
        
        # Calcular posición del percentil
        posicion = (p / 100) * (self.n - 1)
        
        # Obtener parte entera y decimal de la posición
        posicion_entera = int(posicion)
        posicion_decimal = posicion - posicion_entera
        
        # Si la posición es exacta, retornar el valor correspondiente
        if posicion_decimal == 0:
            return self.datos_ordenados[posicion_entera]
        
        # Interpolación lineal entre valores adyacentes
        valor_inferior = self.datos_ordenados[posicion_entera]
        valor_superior = self.datos_ordenados[posicion_entera + 1]
        
        # Interpolación: valor = valor_inferior + decimal * (valor_superior - valor_inferior)
        percentil = valor_inferior + posicion_decimal * (valor_superior - valor_inferior)
        
        return percentil
    
    def cuartiles(self) -> Dict[str, float]:
        """
        Calcula los tres cuartiles de los datos.
        
        Returns:
            Diccionario con Q1, Q2 (mediana) y Q3
        """
        cuartiles = {
            'Q1': self.percentil(25),    # Primer cuartil
            'Q2': self.percentil(50),    # Segundo cuartil (mediana)
            'Q3': self.percentil(75)     # Tercer cuartil
        }
        
        return cuartiles
    
    def coeficiente_variacion(self) -> float:
        """
        Calcula el coeficiente de variación (CV = desviación_estándar / media).
        
        Returns:
            Coeficiente de variación
        """
        # Calcular media y desviación estándar
        media = self.media_aritmetica()
        desviacion = self.desviacion_estandar()
        
        # Evitar división por cero
        if media == 0:
            return float('inf') if desviacion > 0 else 0
        
        # CV = desviación_estándar / media
        cv = desviacion / abs(media)
        
        return cv
    
    def asimetria(self) -> float:
        """
        Calcula el coeficiente de asimetría de los datos.
        
        Returns:
            Coeficiente de asimetría
        """
        # Calcular media y desviación estándar
        media = self.media_aritmetica()
        desviacion = self.desviacion_estandar(poblacional=True)
        
        # Evitar división por cero
        if desviacion == 0:
            return 0
        
        # Calcular suma de cubos de diferencias estandarizadas
        suma_cubos = 0
        for x in self.datos_originales:
            z_score = (x - media) / desviacion
            suma_cubos += z_score ** 3
        
        # Coeficiente de asimetría = suma_cubos / n
        asimetria = suma_cubos / self.n
        
        return asimetria
    
    def curtosis(self) -> float:
        """
        Calcula el coeficiente de curtosis de los datos.
        
        Returns:
            Coeficiente de curtosis
        """
        # Calcular media y desviación estándar
        media = self.media_aritmetica()
        desviacion = self.desviacion_estandar(poblacional=True)
        
        # Evitar división por cero
        if desviacion == 0:
            return 0
        
        # Calcular suma de cuartas potencias de diferencias estandarizadas
        suma_cuartas = 0
        for x in self.datos_originales:
            z_score = (x - media) / desviacion
            suma_cuartas += z_score ** 4
        
        # Coeficiente de curtosis = (suma_cuartas / n) - 3
        curtosis = (suma_cuartas / self.n) - 3
        
        return curtosis
    
    def resumen_completo(self) -> Dict[str, Union[float, List[float]]]:
        """
        Genera un resumen completo de todas las estadísticas descriptivas.
        
        Returns:
            Diccionario con todas las estadísticas calculadas
        """
        resumen = {
            'n': self.n,                                    # Tamaño de la muestra
            'media': self.media_aritmetica(),               # Media aritmética
            'mediana': self.mediana(),                      # Mediana
            'moda': self.moda(),                           # Moda
            'varianza_muestral': self.varianza(False),      # Varianza muestral
            'varianza_poblacional': self.varianza(True),    # Varianza poblacional
            'desviacion_muestral': self.desviacion_estandar(False),  # Desv. estándar muestral
            'desviacion_poblacional': self.desviacion_estandar(True), # Desv. estándar poblacional
            'rango': self.rango(),                         # Rango
            'rango_intercuartil': self.rango_intercuartil(), # Rango intercuartil
            'cuartiles': self.cuartiles(),                 # Cuartiles
            'minimo': self.datos_ordenados[0],             # Valor mínimo
            'maximo': self.datos_ordenados[-1],             # Valor máximo
            'coeficiente_variacion': self.coeficiente_variacion(), # Coeficiente de variación
            'asimetria': self.asimetria(),                 # Coeficiente de asimetría
            'curtosis': self.curtosis()                    # Coeficiente de curtosis
        }
        
        return resumen

# =============================================================================
# 2. FUNCIONES DE CORRELACIÓN Y COVARIANZA
# =============================================================================

def covarianza(x: List[float], y: List[float], poblacional: bool = False) -> float:
    """
    Calcula la covarianza entre dos variables.
    
    Args:
        x: Primera variable
        y: Segunda variable
        poblacional: Si es True, calcula covarianza poblacional
        
    Returns:
        Covarianza entre las variables
    """
    # Verificar que ambas listas tengan la misma longitud
    if len(x) != len(y):
        raise ValueError("Las variables deben tener la misma longitud")
    
    # Verificar que haya datos
    n = len(x)
    if n == 0:
        raise ValueError("Las variables no pueden estar vacías")
    
    # Calcular medias
    media_x = sum(x) / n
    media_y = sum(y) / n
    
    # Calcular suma de productos de diferencias
    suma_productos = sum((x[i] - media_x) * (y[i] - media_y) for i in range(n))
    
    # Dividir por n (poblacional) o n-1 (muestral)
    divisor = n if poblacional else (n - 1)
    
    # Evitar división por cero
    if divisor == 0:
        return 0
    
    covarianza = suma_productos / divisor
    
    return covarianza

def correlacion_pearson(x: List[float], y: List[float]) -> float:
    """
    Calcula el coeficiente de correlación de Pearson entre dos variables.
    
    Args:
        x: Primera variable
        y: Segunda variable
        
    Returns:
        Coeficiente de correlación de Pearson (-1 a 1)
    """
    # Verificar que ambas listas tengan la misma longitud
    if len(x) != len(y):
        raise ValueError("Las variables deben tener la misma longitud")
    
    # Verificar que haya datos
    n = len(x)
    if n == 0:
        raise ValueError("Las variables no pueden estar vacías")
    
    # Calcular covarianza
    cov = covarianza(x, y, poblacional=False)
    
    # Calcular desviaciones estándar
    stats_x = EstadisticasDescriptivas(x)
    stats_y = EstadisticasDescriptivas(y)
    
    desv_x = stats_x.desviacion_estandar(poblacional=False)
    desv_y = stats_y.desviacion_estandar(poblacional=False)
    
    # Evitar división por cero
    if desv_x == 0 or desv_y == 0:
        return 0
    
    # Correlación = covarianza / (desv_x * desv_y)
    correlacion = cov / (desv_x * desv_y)
    
    # Limitar al rango [-1, 1] para evitar errores numéricos
    correlacion = max(-1, min(1, correlacion))
    
    return correlacion

def correlacion_spearman(x: List[float], y: List[float]) -> float:
    """
    Calcula el coeficiente de correlación de Spearman entre dos variables.
    
    Args:
        x: Primera variable
        y: Segunda variable
        
    Returns:
        Coeficiente de correlación de Spearman (-1 a 1)
    """
    # Verificar que ambas listas tengan la misma longitud
    if len(x) != len(y):
        raise ValueError("Las variables deben tener la misma longitud")
    
    # Verificar que haya datos
    n = len(x)
    if n == 0:
        raise ValueError("Las variables no pueden estar vacías")
    
    # Crear pares de datos con índices
    pares = list(zip(x, y))
    
    # Ordenar por x y asignar rangos
    pares_ordenados_x = sorted(enumerate(pares), key=lambda p: p[1][0])
    rangos_x = [0] * n
    for i, (indice_original, _) in enumerate(pares_ordenados_x):
        rangos_x[indice_original] = i + 1
    
    # Ordenar por y y asignar rangos
    pares_ordenados_y = sorted(enumerate(pares), key=lambda p: p[1][1])
    rangos_y = [0] * n
    for i, (indice_original, _) in enumerate(pares_ordenados_y):
        rangos_y[indice_original] = i + 1
    
    # Calcular correlación de Pearson entre rangos
    correlacion = correlacion_pearson(rangos_x, rangos_y)
    
    return correlacion

# =============================================================================
# 3. FUNCIONES DE DETECCIÓN DE OUTLIERS
# =============================================================================

def detectar_outliers_iqr(datos: List[float], factor: float = 1.5) -> List[int]:
    """
    Detecta outliers usando el método del rango intercuartil (IQR).
    
    Args:
        datos: Lista de datos numéricos
        factor: Factor multiplicador del IQR (por defecto 1.5)
        
    Returns:
        Lista de índices de los outliers
    """
    # Crear objeto de estadísticas
    stats = EstadisticasDescriptivas(datos)
    
    # Calcular cuartiles
    cuartiles = stats.cuartiles()
    q1 = cuartiles['Q1']
    q3 = cuartiles['Q3']
    
    # Calcular límites
    iqr = q3 - q1
    limite_inferior = q1 - factor * iqr
    limite_superior = q3 + factor * iqr
    
    # Encontrar índices de outliers
    outliers = []
    for i, valor in enumerate(datos):
        if valor < limite_inferior or valor > limite_superior:
            outliers.append(i)
    
    return outliers

def detectar_outliers_zscore(datos: List[float], umbral: float = 3.0) -> List[int]:
    """
    Detecta outliers usando el método del Z-score.
    
    Args:
        datos: Lista de datos numéricos
        umbral: Umbral de Z-score para considerar outlier (por defecto 3.0)
        
    Returns:
        Lista de índices de los outliers
    """
    # Crear objeto de estadísticas
    stats = EstadisticasDescriptivas(datos)
    
    # Calcular media y desviación estándar
    media = stats.media_aritmetica()
    desviacion = stats.desviacion_estandar(poblacional=False)
    
    # Evitar división por cero
    if desviacion == 0:
        return []
    
    # Encontrar índices de outliers
    outliers = []
    for i, valor in enumerate(datos):
        z_score = abs((valor - media) / desviacion)
        if z_score > umbral:
            outliers.append(i)
    
    return outliers

# =============================================================================
# 4. FUNCIONES DE GENERACIÓN DE DATOS SINTÉTICOS
# =============================================================================

def generar_datos_normales(n: int, media: float = 0, desviacion: float = 1) -> List[float]:
    """
    Genera datos con distribución normal usando el método Box-Muller.
    
    Args:
        n: Número de datos a generar
        media: Media de la distribución
        desviacion: Desviación estándar de la distribución
        
    Returns:
        Lista de datos generados
    """
    datos = []
    
    for _ in range(n):
        # Generar dos números aleatorios uniformes
        u1 = random.random()
        u2 = random.random()
        
        # Aplicar transformación Box-Muller
        z0 = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
        
        # Escalar y trasladar
        dato = z0 * desviacion + media
        datos.append(dato)
    
    return datos

def generar_datos_uniformes(n: int, minimo: float = 0, maximo: float = 1) -> List[float]:
    """
    Genera datos con distribución uniforme.
    
    Args:
        n: Número de datos a generar
        minimo: Valor mínimo
        maximo: Valor máximo
        
    Returns:
        Lista de datos generados
    """
    datos = []
    
    for _ in range(n):
        # Generar número aleatorio uniforme
        dato = random.uniform(minimo, maximo)
        datos.append(dato)
    
    return datos

# =============================================================================
# 5. EJEMPLOS DE USO Y DEMOSTRACIONES
# =============================================================================

def demostrar_estadisticas_basicas():
    """Demuestra las estadísticas descriptivas básicas"""
    print("=== DEMOSTRACIÓN DE ESTADÍSTICAS DESCRIPTIVAS ===")
    
    # Generar datos de ejemplo
    datos = [12, 15, 18, 22, 25, 28, 30, 35, 40, 45, 50, 55, 60, 65, 70]
    print(f"Datos de ejemplo: {datos}")
    
    # Crear objeto de estadísticas
    stats = EstadisticasDescriptivas(datos)
    
    # Calcular estadísticas básicas
    print(f"Tamaño de la muestra: {stats.n}")
    print(f"Media aritmética: {stats.media_aritmetica():.2f}")
    print(f"Mediana: {stats.mediana():.2f}")
    print(f"Moda: {stats.moda()}")
    print(f"Desviación estándar muestral: {stats.desviacion_estandar(False):.2f}")
    print(f"Rango: {stats.rango()}")
    print(f"Rango intercuartil: {stats.rango_intercuartil():.2f}")
    
    # Mostrar cuartiles
    cuartiles = stats.cuartiles()
    print(f"Cuartiles: Q1={cuartiles['Q1']:.2f}, Q2={cuartiles['Q2']:.2f}, Q3={cuartiles['Q3']:.2f}")
    
    # Mostrar percentiles específicos
    print(f"Percentil 90: {stats.percentil(90):.2f}")
    print(f"Percentil 10: {stats.percentil(10):.2f}")

def demostrar_correlacion():
    """Demuestra el cálculo de correlaciones"""
    print("\n=== DEMOSTRACIÓN DE CORRELACIONES ===")
    
    # Generar datos correlacionados positivamente
    x = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
    
    print(f"Variable X: {x}")
    print(f"Variable Y: {y}")
    
    # Calcular correlaciones
    pearson = correlacion_pearson(x, y)
    spearman = correlacion_spearman(x, y)
    
    print(f"Correlación de Pearson: {pearson:.4f}")
    print(f"Correlación de Spearman: {spearman:.4f}")
    
    # Generar datos correlacionados negativamente
    y_neg = [20, 18, 16, 14, 12, 10, 8, 6, 4, 2]
    print(f"\nVariable Y (correlación negativa): {y_neg}")
    
    pearson_neg = correlacion_pearson(x, y_neg)
    print(f"Correlación de Pearson (negativa): {pearson_neg:.4f}")

def demostrar_deteccion_outliers():
    """Demuestra la detección de outliers"""
    print("\n=== DEMOSTRACIÓN DE DETECCIÓN DE OUTLIERS ===")
    
    # Generar datos con outliers
    datos = [10, 12, 15, 18, 20, 22, 25, 28, 30, 100, 150]
    print(f"Datos con outliers: {datos}")
    
    # Detectar outliers usando IQR
    outliers_iqr = detectar_outliers_iqr(datos)
    print(f"Outliers detectados (IQR): {outliers_iqr}")
    print(f"Valores outliers (IQR): {[datos[i] for i in outliers_iqr]}")
    
    # Detectar outliers usando Z-score
    outliers_zscore = detectar_outliers_zscore(datos)
    print(f"Outliers detectados (Z-score): {outliers_zscore}")
    print(f"Valores outliers (Z-score): {[datos[i] for i in outliers_zscore]}")

def demostrar_generacion_datos():
    """Demuestra la generación de datos sintéticos"""
    print("\n=== DEMOSTRACIÓN DE GENERACIÓN DE DATOS ===")
    
    # Generar datos normales
    datos_normales = generar_datos_normales(100, media=50, desviacion=10)
    print(f"Generados {len(datos_normales)} datos normales")
    print(f"Primeros 10 datos: {[round(x, 2) for x in datos_normales[:10]]}")
    
    # Generar datos uniformes
    datos_uniformes = generar_datos_uniformes(100, minimo=0, maximo=100)
    print(f"Generados {len(datos_uniformes)} datos uniformes")
    print(f"Primeros 10 datos: {[round(x, 2) for x in datos_uniformes[:10]]}")
    
    # Analizar datos generados
    stats_normales = EstadisticasDescriptivas(datos_normales)
    stats_uniformes = EstadisticasDescriptivas(datos_uniformes)
    
    print(f"\nEstadísticas datos normales:")
    print(f"  Media: {stats_normales.media_aritmetica():.2f}")
    print(f"  Desviación: {stats_normales.desviacion_estandar():.2f}")
    
    print(f"\nEstadísticas datos uniformes:")
    print(f"  Media: {stats_uniformes.media_aritmetica():.2f}")
    print(f"  Desviación: {stats_uniformes.desviacion_estandar():.2f}")

# =============================================================================
# 6. FUNCIÓN PRINCIPAL
# =============================================================================

if __name__ == "__main__":
    """
    Función principal que ejecuta todas las demostraciones.
    Ejecuta este archivo para ver ejemplos de uso de todas las funciones.
    """
    print("ESTADÍSTICA DESCRIPTIVA PARA MACHINE LEARNING")
    print("=" * 50)
    print("Este archivo implementa desde cero:")
    print("- Estadísticas descriptivas completas")
    print("- Correlaciones de Pearson y Spearman")
    print("- Detección de outliers")
    print("- Generación de datos sintéticos")
    print()
    
    try:
        # Ejecutar todas las demostraciones
        demostrar_estadisticas_basicas()
        demostrar_correlacion()
        demostrar_deteccion_outliers()
        demostrar_generacion_datos()
        
        print("\n" + "=" * 50)
        print("TODAS LAS DEMOSTRACIONES COMPLETADAS EXITOSAMENTE")
        print("¡Las estadísticas descriptivas están funcionando correctamente!")
        
    except Exception as e:
        print(f"\nError durante la demostración: {e}")
        print("Revisa el código y asegúrate de que todas las funciones estén implementadas correctamente.")

# =============================================================================
# NAVEGACIÓN DEL ARCHIVO
# =============================================================================
"""
Navegación hacia otros archivos de la clase:

ANTERIOR:
- [fundamentos_matematicos.py](fundamentos_matematicos.py) - Fundamentos matemáticos

SIGUIENTE:
- [distribuciones_probabilidad.py](distribuciones_probabilidad.py) - Distribuciones de probabilidad
- [algebra_lineal_basico.py](algebra_lineal_basico.py) - Álgebra lineal avanzado
- [ejercicios_practicos.py](ejercicios_practicos.py) - 20 ejercicios prácticos

NAVEGACIÓN PRINCIPAL:
- [Volver a Parte 1: Fundamentos](../README.md)
- [Volver al Módulo Principal](../../README.md)
"""
