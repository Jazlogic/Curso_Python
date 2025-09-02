# Fundamentos de Reducción de Dimensionalidad
# Clase 7: Reducción de Dimensionalidad
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa los fundamentos de reducción de dimensionalidad:
- La Maldición de la Dimensionalidad
- Tipos de reducción: Feature Selection vs Feature Extraction
- Métricas de evaluación de calidad
- Generación de datos sintéticos de alta dimensionalidad
- Análisis de impacto de la dimensionalidad
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class TipoReduccion(Enum):
    """Tipos de reducción de dimensionalidad"""
    FEATURE_SELECTION = "feature_selection"
    FEATURE_EXTRACTION = "feature_extraction"
    FEATURE_AGGREGATION = "feature_aggregation"

class MetricaEvaluacion(Enum):
    """Métricas para evaluar la calidad de la reducción"""
    PRESERVACION_DISTANCIAS = "preservacion_distancias"
    PRESERVACION_ESTRUCTURA = "preservacion_estructura"
    VARIANZA_EXPLICADA = "varianza_explicada"
    RECONSTRUCCION_ERROR = "reconstruccion_error"
    CORRELACION_ORIGINAL = "correlacion_original"

@dataclass
class ResultadoAnalisisDimensionalidad:
    """Resultado del análisis de dimensionalidad"""
    n_dimensiones: int
    n_muestras: int
    densidad_espacio: float
    distancia_promedio: float
    varianza_distancias: float
    tiempo_calculo: float
    metricas_rendimiento: Dict[str, float]

class AnalizadorMaldicionDimensionalidad:
    """Analizador de la maldición de la dimensionalidad"""
    
    def __init__(self, random_state: int = 42):
        """
        Inicializa el analizador
        
        Args:
            random_state: Semilla para reproducibilidad
        """
        self.random_state = random_state
        random.seed(random_state)
    
    def analizar_maldicion_dimensionalidad(self, 
                                          dimensiones_range: range = range(1, 21),
                                          n_muestras: int = 1000) -> Dict[int, ResultadoAnalisisDimensionalidad]:
        """
        Analiza el impacto de la dimensionalidad en las propiedades del espacio
        
        Args:
            dimensiones_range: Rango de dimensiones a analizar
            n_muestras: Número de muestras para el análisis
            
        Returns:
            Diccionario con resultados para cada dimensionalidad
        """
        print("Analizando la maldición de la dimensionalidad...")
        
        resultados = {}
        
        for d in dimensiones_range:
            print(f"  Analizando {d} dimensiones...")
            
            # Generar datos aleatorios en d dimensiones
            datos = self._generar_datos_aleatorios(n_muestras, d)
            
            # Calcular métricas
            densidad = self._calcular_densidad_espacio(datos, d)
            distancia_promedio, varianza_distancias = self._calcular_metricas_distancias(datos)
            tiempo_calculo = self._medir_tiempo_calculo(datos)
            
            # Métricas de rendimiento (simuladas)
            metricas_rendimiento = self._calcular_metricas_rendimiento(datos, d)
            
            resultados[d] = ResultadoAnalisisDimensionalidad(
                n_dimensiones=d,
                n_muestras=n_muestras,
                densidad_espacio=densidad,
                distancia_promedio=distancia_promedio,
                varianza_distancias=varianza_distancias,
                tiempo_calculo=tiempo_calculo,
                metricas_rendimiento=metricas_rendimiento
            )
        
        return resultados
    
    def _generar_datos_aleatorios(self, n_muestras: int, n_dimensiones: int) -> List[List[float]]:
        """Genera datos aleatorios uniformes en el hipercubo unitario"""
        datos = []
        for _ in range(n_muestras):
            muestra = [random.uniform(0, 1) for _ in range(n_dimensiones)]
            datos.append(muestra)
        return datos
    
    def _calcular_densidad_espacio(self, datos: List[List[float]], n_dimensiones: int) -> float:
        """
        Calcula la densidad del espacio (proporción del espacio ocupado por los datos)
        
        Args:
            datos: Datos de entrada
            n_dimensiones: Número de dimensiones
            
        Returns:
            Densidad del espacio (0 a 1)
        """
        # En alta dimensionalidad, la densidad tiende a 0
        # Esto es una aproximación simplificada
        volumen_ocupado = len(datos) / (2 ** n_dimensiones)
        return min(volumen_ocupado, 1.0)
    
    def _calcular_metricas_distancias(self, datos: List[List[float]]) -> Tuple[float, float]:
        """
        Calcula métricas de distancias entre puntos
        
        Args:
            datos: Datos de entrada
            
        Returns:
            Tupla con distancia promedio y varianza
        """
        if len(datos) < 2:
            return 0.0, 0.0
        
        distancias = []
        
        # Calcular distancias euclidianas entre pares de puntos
        for i in range(len(datos)):
            for j in range(i + 1, len(datos)):
                distancia = self._distancia_euclidiana(datos[i], datos[j])
                distancias.append(distancia)
        
        if not distancias:
            return 0.0, 0.0
        
        # Calcular estadísticas
        distancia_promedio = sum(distancias) / len(distancias)
        varianza = sum((d - distancia_promedio) ** 2 for d in distancias) / len(distancias)
        
        return distancia_promedio, varianza
    
    def _distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia euclidiana entre dos puntos"""
        return math.sqrt(sum((x1 - x2) ** 2 for x1, x2 in zip(punto1, punto2)))
    
    def _medir_tiempo_calculo(self, datos: List[List[float]]) -> float:
        """Mide el tiempo de cálculo de distancias"""
        inicio = time.time()
        
        # Calcular algunas distancias como ejemplo
        for i in range(min(100, len(datos))):
            for j in range(i + 1, min(i + 10, len(datos))):
                self._distancia_euclidiana(datos[i], datos[j])
        
        fin = time.time()
        return fin - inicio
    
    def _calcular_metricas_rendimiento(self, datos: List[List[float]], n_dimensiones: int) -> Dict[str, float]:
        """Calcula métricas de rendimiento simuladas"""
        # Simular métricas de rendimiento que se degradan con la dimensionalidad
        precision_clasificacion = max(0.5, 1.0 - n_dimensiones * 0.02)
        tiempo_entrenamiento = n_dimensiones * 0.1
        memoria_requerida = n_dimensiones * 0.05
        
        return {
            'precision_clasificacion': precision_clasificacion,
            'tiempo_entrenamiento': tiempo_entrenamiento,
            'memoria_requerida': memoria_requerida,
            'overfitting_risk': min(1.0, n_dimensiones * 0.1)
        }
    
    def generar_reporte_maldicion(self, resultados: Dict[int, ResultadoAnalisisDimensionalidad]) -> str:
        """
        Genera un reporte detallado de la maldición de la dimensionalidad
        
        Args:
            resultados: Resultados del análisis
            
        Returns:
            Reporte en formato texto
        """
        reporte = "=== REPORTE: MALDICIÓN DE LA DIMENSIONALIDAD ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR DIMENSIÓN:\n"
        reporte += "-" * 80 + "\n"
        reporte += f"{'Dim':<4} {'Muestras':<8} {'Densidad':<10} {'Dist_Prom':<10} {'Var_Dist':<10} {'Tiempo':<8}\n"
        reporte += "-" * 80 + "\n"
        
        for d, resultado in resultados.items():
            reporte += f"{d:<4} {resultado.n_muestras:<8} "
            reporte += f"{resultado.densidad_espacio:<10.6f} "
            reporte += f"{resultado.distancia_promedio:<10.4f} "
            reporte += f"{resultado.varianza_distancias:<10.4f} "
            reporte += f"{resultado.tiempo_calculo:<8.4f}\n"
        
        # Análisis de tendencias
        reporte += "\nANÁLISIS DE TENDENCIAS:\n"
        reporte += "-" * 40 + "\n"
        
        dimensiones = list(resultados.keys())
        densidades = [r.densidad_espacio for r in resultados.values()]
        distancias = [r.distancia_promedio for r in resultados.values()]
        tiempos = [r.tiempo_calculo for r in resultados.values()]
        
        # Calcular tasas de cambio
        if len(dimensiones) > 1:
            tasa_cambio_densidad = (densidades[-1] - densidades[0]) / (dimensiones[-1] - dimensiones[0])
            tasa_cambio_distancia = (distancias[-1] - distancias[0]) / (dimensiones[-1] - dimensiones[0])
            tasa_cambio_tiempo = (tiempos[-1] - tiempos[0]) / (dimensiones[-1] - dimensiones[0])
            
            reporte += f"Tasa de cambio densidad: {tasa_cambio_densidad:.6f} por dimensión\n"
            reporte += f"Tasa de cambio distancia: {tasa_cambio_distancia:.4f} por dimensión\n"
            reporte += f"Tasa de cambio tiempo: {tasa_cambio_tiempo:.4f} segundos por dimensión\n"
        
        # Conclusiones
        reporte += "\nCONCLUSIONES:\n"
        reporte += "-" * 40 + "\n"
        reporte += "1. La densidad del espacio disminuye exponencialmente con la dimensionalidad\n"
        reporte += "2. Las distancias entre puntos se vuelven más uniformes en alta dimensionalidad\n"
        reporte += "3. El tiempo de cálculo aumenta linealmente con la dimensionalidad\n"
        reporte += "4. El riesgo de overfitting aumenta con la dimensionalidad\n"
        reporte += "5. Se requiere más datos para mantener la misma densidad de información\n"
        
        return reporte

class GeneradorDatosAltaDimensionalidad:
    """Generador de datos sintéticos de alta dimensionalidad"""
    
    def __init__(self, random_state: int = 42):
        """
        Inicializa el generador
        
        Args:
            random_state: Semilla para reproducibilidad
        """
        self.random_state = random_state
        random.seed(random_state)
    
    def generar_datos_alta_dimensionalidad(self, 
                                          n_muestras: int = 1000,
                                          n_features: int = 50,
                                          n_clusters: int = 5,
                                          ruido: float = 0.3) -> Tuple[List[List[float]], List[int]]:
        """
        Genera datos sintéticos de alta dimensionalidad con estructura oculta
        
        Args:
            n_muestras: Número de muestras
            n_features: Número de features
            n_clusters: Número de clusters ocultos
            ruido: Nivel de ruido
            
        Returns:
            Tupla con datos y etiquetas de clusters
        """
        print(f"Generando datos de alta dimensionalidad: {n_muestras} muestras, {n_features} features")
        
        # Generar centroides de clusters
        centroides = []
        for _ in range(n_clusters):
            centroide = [random.uniform(-2, 2) for _ in range(n_features)]
            centroides.append(centroide)
        
        # Generar datos alrededor de los centroides
        datos = []
        etiquetas = []
        
        muestras_por_cluster = n_muestras // n_clusters
        
        for cluster_id in range(n_clusters):
            for _ in range(muestras_por_cluster):
                # Generar punto cerca del centroide
                punto = []
                for j in range(n_features):
                    valor_base = centroides[cluster_id][j]
                    ruido_valor = random.gauss(0, ruido)
                    punto.append(valor_base + ruido_valor)
                
                datos.append(punto)
                etiquetas.append(cluster_id)
        
        # Agregar muestras restantes
        muestras_restantes = n_muestras - len(datos)
        for _ in range(muestras_restantes):
            cluster_id = random.randint(0, n_clusters - 1)
            punto = []
            for j in range(n_features):
                valor_base = centroides[cluster_id][j]
                ruido_valor = random.gauss(0, ruido)
                punto.append(valor_base + ruido_valor)
            
            datos.append(punto)
            etiquetas.append(cluster_id)
        
        return datos, etiquetas
    
    def generar_datos_imagenes_sinteticas(self, 
                                         n_imagenes: int = 500,
                                         n_pixeles: int = 100) -> Tuple[List[List[float]], List[int]]:
        """
        Genera datos sintéticos simulando imágenes
        
        Args:
            n_imagenes: Número de imágenes
            n_pixeles: Número de píxeles por imagen
            
        Returns:
            Tupla con datos de imágenes y etiquetas
        """
        print(f"Generando datos de imágenes sintéticas: {n_imagenes} imágenes, {n_pixeles} píxeles")
        
        # Simular diferentes tipos de imágenes
        tipos_imagen = ['cara', 'coche', 'animal', 'paisaje', 'objeto']
        n_tipos = len(tipos_imagen)
        
        datos = []
        etiquetas = []
        
        imagenes_por_tipo = n_imagenes // n_tipos
        
        for tipo_id, tipo in enumerate(tipos_imagen):
            for _ in range(imagenes_por_tipo):
                # Generar patrón específico para cada tipo
                imagen = self._generar_patron_imagen(tipo, n_pixeles)
                datos.append(imagen)
                etiquetas.append(tipo_id)
        
        # Agregar imágenes restantes
        imagenes_restantes = n_imagenes - len(datos)
        for _ in range(imagenes_restantes):
            tipo_id = random.randint(0, n_tipos - 1)
            tipo = tipos_imagen[tipo_id]
            imagen = self._generar_patron_imagen(tipo, n_pixeles)
            datos.append(imagen)
            etiquetas.append(tipo_id)
        
        return datos, etiquetas
    
    def _generar_patron_imagen(self, tipo: str, n_pixeles: int) -> List[float]:
        """Genera un patrón específico para un tipo de imagen"""
        imagen = []
        
        if tipo == 'cara':
            # Patrón simétrico con características faciales
            for i in range(n_pixeles):
                # Simular simetría facial
                posicion = i / n_pixeles
                if posicion < 0.3 or posicion > 0.7:  # Bordes (ojos, boca)
                    valor = random.uniform(0.7, 1.0)
                else:  # Centro (nariz, mejillas)
                    valor = random.uniform(0.3, 0.6)
                imagen.append(valor)
        
        elif tipo == 'coche':
            # Patrón rectangular con líneas
            for i in range(n_pixeles):
                posicion = i / n_pixeles
                if posicion < 0.2 or posicion > 0.8:  # Bordes del coche
                    valor = random.uniform(0.8, 1.0)
                else:  # Centro del coche
                    valor = random.uniform(0.2, 0.5)
                imagen.append(valor)
        
        elif tipo == 'animal':
            # Patrón orgánico con variaciones
            for i in range(n_pixeles):
                posicion = i / n_pixeles
                # Simular textura de pelaje
                valor = random.uniform(0.1, 0.9)
                # Agregar variaciones basadas en posición
                valor += math.sin(posicion * 10) * 0.1
                imagen.append(max(0, min(1, valor)))
        
        elif tipo == 'paisaje':
            # Patrón con gradientes
            for i in range(n_pixeles):
                posicion = i / n_pixeles
                # Simular gradiente de cielo a tierra
                valor = 0.8 - posicion * 0.6
                valor += random.uniform(-0.1, 0.1)
                imagen.append(max(0, min(1, valor)))
        
        else:  # objeto
            # Patrón aleatorio con estructura
            for i in range(n_pixeles):
                posicion = i / n_pixeles
                valor = random.uniform(0.2, 0.8)
                # Agregar estructura basada en posición
                if posicion < 0.5:
                    valor += 0.1
                imagen.append(max(0, min(1, valor)))
        
        return imagen
    
    def generar_datos_texto_sinteticos(self, 
                                      n_documentos: int = 300,
                                      n_palabras: int = 200) -> Tuple[List[List[float]], List[int]]:
        """
        Genera datos sintéticos simulando documentos de texto (TF-IDF)
        
        Args:
            n_documentos: Número de documentos
            n_palabras: Número de palabras en el vocabulario
            
        Returns:
            Tupla con datos TF-IDF y etiquetas de tópicos
        """
        print(f"Generando datos de texto sintéticos: {n_documentos} documentos, {n_palabras} palabras")
        
        # Simular diferentes tópicos
        topicos = ['tecnologia', 'deportes', 'politica', 'entretenimiento', 'ciencia']
        n_topicos = len(topicos)
        
        datos = []
        etiquetas = []
        
        documentos_por_topico = n_documentos // n_topicos
        
        for topico_id, topico in enumerate(topicos):
            for _ in range(documentos_por_topico):
                # Generar documento específico para cada tópico
                documento = self._generar_documento_topico(topico, n_palabras)
                datos.append(documento)
                etiquetas.append(topico_id)
        
        # Agregar documentos restantes
        documentos_restantes = n_documentos - len(datos)
        for _ in range(documentos_restantes):
            topico_id = random.randint(0, n_topicos - 1)
            topico = topicos[topico_id]
            documento = self._generar_documento_topico(topico, n_palabras)
            datos.append(documento)
            etiquetas.append(topico_id)
        
        return datos, etiquetas
    
    def _generar_documento_topico(self, topico: str, n_palabras: int) -> List[float]:
        """Genera un documento específico para un tópico"""
        documento = []
        
        # Definir palabras relevantes para cada tópico
        palabras_relevantes = {
            'tecnologia': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            'deportes': [10, 11, 12, 13, 14, 15, 16, 17, 18, 19],
            'politica': [20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
            'entretenimiento': [30, 31, 32, 33, 34, 35, 36, 37, 38, 39],
            'ciencia': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49]
        }
        
        palabras_topico = palabras_relevantes.get(topico, [])
        
        for i in range(n_palabras):
            if i in palabras_topico:
                # Palabra relevante para el tópico (alta frecuencia)
                tf_idf = random.uniform(0.5, 1.0)
            else:
                # Palabra no relevante (baja frecuencia)
                tf_idf = random.uniform(0.0, 0.3)
            
            documento.append(tf_idf)
        
        return documento

class EvaluadorCalidadReduccion:
    """Evaluador de la calidad de la reducción de dimensionalidad"""
    
    def __init__(self):
        """Inicializa el evaluador"""
        pass
    
    def evaluar_preservacion_distancias(self, 
                                       datos_originales: List[List[float]],
                                       datos_reducidos: List[List[float]]) -> float:
        """
        Evalúa la preservación de distancias entre la reducción
        
        Args:
            datos_originales: Datos originales
            datos_reducidos: Datos después de la reducción
            
        Returns:
            Score de preservación (0 a 1, mayor es mejor)
        """
        if len(datos_originales) != len(datos_reducidos):
            raise ValueError("Los datos originales y reducidos deben tener la misma longitud")
        
        if len(datos_originales) < 2:
            return 1.0
        
        # Calcular distancias en espacio original
        distancias_originales = []
        for i in range(len(datos_originales)):
            for j in range(i + 1, len(datos_originales)):
                distancia = self._distancia_euclidiana(datos_originales[i], datos_originales[j])
                distancias_originales.append(distancia)
        
        # Calcular distancias en espacio reducido
        distancias_reducidas = []
        for i in range(len(datos_reducidos)):
            for j in range(i + 1, len(datos_reducidos)):
                distancia = self._distancia_euclidiana(datos_reducidos[i], datos_reducidos[j])
                distancias_reducidas.append(distancia)
        
        # Calcular correlación entre distancias
        correlacion = self._calcular_correlacion_pearson(distancias_originales, distancias_reducidas)
        
        return max(0, correlacion)  # Asegurar que sea no negativo
    
    def evaluar_preservacion_estructura(self, 
                                       datos_originales: List[List[float]],
                                       datos_reducidos: List[List[float]]) -> float:
        """
        Evalúa la preservación de estructura local
        
        Args:
            datos_originales: Datos originales
            datos_reducidos: Datos después de la reducción
            
        Returns:
            Score de preservación de estructura
        """
        if len(datos_originales) < 10:
            return 1.0
        
        # Encontrar vecinos más cercanos en espacio original
        k = min(5, len(datos_originales) // 10)
        
        preservaciones = []
        
        for i in range(len(datos_originales)):
            # Calcular distancias a todos los demás puntos
            distancias = []
            for j in range(len(datos_originales)):
                if i != j:
                    distancia = self._distancia_euclidiana(datos_originales[i], datos_originales[j])
                    distancias.append((distancia, j))
            
            # Ordenar por distancia y tomar k vecinos más cercanos
            distancias.sort()
            vecinos_originales = set(distancias[j][1] for j in range(k))
            
            # Encontrar vecinos más cercanos en espacio reducido
            distancias_reducidas = []
            for j in range(len(datos_reducidos)):
                if i != j:
                    distancia = self._distancia_euclidiana(datos_reducidos[i], datos_reducidos[j])
                    distancias_reducidas.append((distancia, j))
            
            distancias_reducidas.sort()
            vecinos_reducidos = set(distancias_reducidas[j][1] for j in range(k))
            
            # Calcular preservación de vecinos
            interseccion = len(vecinos_originales.intersection(vecinos_reducidos))
            preservacion = interseccion / k
            preservaciones.append(preservacion)
        
        return sum(preservaciones) / len(preservaciones)
    
    def _distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia euclidiana entre dos puntos"""
        return math.sqrt(sum((x1 - x2) ** 2 for x1, x2 in zip(punto1, punto2)))
    
    def _calcular_correlacion_pearson(self, valores1: List[float], valores2: List[float]) -> float:
        """Calcula la correlación de Pearson entre dos listas de valores"""
        if len(valores1) != len(valores2) or len(valores1) < 2:
            return 0.0
        
        # Calcular medias
        media1 = sum(valores1) / len(valores1)
        media2 = sum(valores2) / len(valores2)
        
        # Calcular numerador y denominadores
        numerador = sum((x1 - media1) * (x2 - media2) for x1, x2 in zip(valores1, valores2))
        denominador1 = math.sqrt(sum((x1 - media1) ** 2 for x1 in valores1))
        denominador2 = math.sqrt(sum((x2 - media2) ** 2 for x2 in valores2))
        
        if denominador1 > 0 and denominador2 > 0:
            return numerador / (denominador1 * denominador2)
        else:
            return 0.0

# Ejemplo de uso
if __name__ == "__main__":
    print("=== FUNDAMENTOS DE REDUCCIÓN DE DIMENSIONALIDAD ===\n")
    
    # 1. ANALIZAR LA MALDICIÓN DE LA DIMENSIONALIDAD
    print("1. ANALIZANDO LA MALDICIÓN DE LA DIMENSIONALIDAD")
    print("-" * 50)
    
    analizador = AnalizadorMaldicionDimensionalidad()
    resultados_maldicion = analizador.analizar_maldicion_dimensionalidad(range(1, 11), 500)
    
    reporte = analizador.generar_reporte_maldicion(resultados_maldicion)
    print(reporte)
    
    # 2. GENERAR DATOS SINTÉTICOS
    print("\n2. GENERANDO DATOS SINTÉTICOS")
    print("-" * 50)
    
    generador = GeneradorDatosAltaDimensionalidad()
    
    # Datos de alta dimensionalidad
    datos_alta_dim, etiquetas_alta_dim = generador.generar_datos_alta_dimensionalidad(
        n_muestras=1000, n_features=50, n_clusters=5
    )
    print(f"  - Datos alta dimensionalidad: {len(datos_alta_dim)} muestras, {len(datos_alta_dim[0])} features")
    
    # Datos de imágenes sintéticas
    datos_imagenes, etiquetas_imagenes = generador.generar_datos_imagenes_sinteticas(
        n_imagenes=500, n_pixeles=100
    )
    print(f"  - Datos imágenes: {len(datos_imagenes)} imágenes, {len(datos_imagenes[0])} píxeles")
    
    # Datos de texto sintéticos
    datos_texto, etiquetas_texto = generador.generar_datos_texto_sinteticos(
        n_documentos=300, n_palabras=200
    )
    print(f"  - Datos texto: {len(datos_texto)} documentos, {len(datos_texto[0])} palabras")
    
    # 3. EVALUAR CALIDAD (ejemplo con datos reducidos sintéticos)
    print("\n3. EVALUANDO CALIDAD DE REDUCCIÓN")
    print("-" * 50)
    
    evaluador = EvaluadorCalidadReduccion()
    
    # Simular reducción (tomar solo las primeras 2 dimensiones)
    datos_reducidos = [[muestra[0], muestra[1]] for muestra in datos_alta_dim[:100]]
    datos_originales = datos_alta_dim[:100]
    
    preservacion_distancias = evaluador.evaluar_preservacion_distancias(
        datos_originales, datos_reducidos
    )
    preservacion_estructura = evaluador.evaluar_preservacion_estructura(
        datos_originales, datos_reducidos
    )
    
    print(f"  - Preservación de distancias: {preservacion_distancias:.4f}")
    print(f"  - Preservación de estructura: {preservacion_estructura:.4f}")
    
    print("\n=== FUNDAMENTOS COMPLETADOS ===")

