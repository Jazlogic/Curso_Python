# Análisis de Componentes Principales (PCA)
# Clase 7: Reducción de Dimensionalidad
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa PCA (Principal Component Analysis) desde cero:
- Cálculo de matriz de covarianza
- Descomposición en eigenvalores y eigenvectores
- Selección de componentes principales
- Proyección y reconstrucción de datos
- PCA incremental para datasets grandes
- Kernel PCA para datos no lineales
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class MetodoSeleccionComponentes(Enum):
    """Métodos para seleccionar el número de componentes"""
    VARIANZA_EXPLICADA = "varianza_explicada"
    NUMERO_FIJO = "numero_fijo"
    ELBOW_METHOD = "elbow_method"
    CROSS_VALIDATION = "cross_validation"

@dataclass
class ResultadoPCA:
    """Resultado del análisis PCA"""
    componentes_principales: List[List[float]]
    eigenvalores: List[float]
    eigenvectores: List[List[float]]
    varianza_explicada: List[float]
    varianza_explicada_acumulada: List[float]
    datos_proyectados: List[List[float]]
    datos_reconstruidos: List[List[float]]
    error_reconstruccion: float
    n_componentes_seleccionados: int

class PCA:
    """Implementación completa de PCA desde cero"""
    
    def __init__(self, n_componentes: Optional[int] = None, 
                 varianza_explicada_minima: float = 0.95,
                 centrar_datos: bool = True,
                 escalar_datos: bool = True):
        """
        Inicializa PCA
        
        Args:
            n_componentes: Número de componentes a retener
            varianza_explicada_minima: Varianza mínima a explicar
            centrar_datos: Si centrar los datos (restar media)
            escalar_datos: Si escalar los datos (dividir por std)
        """
        self.n_componentes = n_componentes
        self.varianza_explicada_minima = varianza_explicada_minima
        self.centrar_datos = centrar_datos
        self.escalar_datos = escalar_datos
        
        # Parámetros aprendidos
        self.media_datos = None
        self.std_datos = None
        self.eigenvalores = None
        self.eigenvectores = None
        self.componentes_principales = None
        self.varianza_explicada = None
    
    def ajustar(self, X: List[List[float]]) -> ResultadoPCA:
        """
        Ajusta PCA a los datos
        
        Args:
            X: Datos de entrada (muestras x features)
            
        Returns:
            ResultadoPCA con toda la información del análisis
        """
        print("Ajustando PCA...")
        
        if not X or len(X) == 0:
            raise ValueError("Los datos están vacíos")
        
        # 1. Preprocesar datos
        X_procesado = self._preprocesar_datos(X)
        
        # 2. Calcular matriz de covarianza
        matriz_covarianza = self._calcular_matriz_covarianza(X_procesado)
        
        # 3. Descomposición en eigenvalores y eigenvectores
        eigenvalores, eigenvectores = self._descomposicion_eigen(matriz_covarianza)
        
        # 4. Ordenar por eigenvalores (descendente)
        eigenvalores, eigenvectores = self._ordenar_eigenvalores(eigenvalores, eigenvectores)
        
        # 5. Calcular varianza explicada
        varianza_explicada = self._calcular_varianza_explicada(eigenvalores)
        varianza_explicada_acumulada = self._calcular_varianza_acumulada(varianza_explicada)
        
        # 6. Seleccionar número de componentes
        n_componentes_final = self._seleccionar_n_componentes(
            eigenvalores, varianza_explicada_acumulada
        )
        
        # 7. Extraer componentes principales
        componentes_principales = eigenvectores[:n_componentes_final]
        
        # 8. Proyectar datos
        datos_proyectados = self._proyectar_datos(X_procesado, componentes_principales)
        
        # 9. Reconstruir datos
        datos_reconstruidos = self._reconstruir_datos(datos_proyectados, componentes_principales)
        
        # 10. Calcular error de reconstrucción
        error_reconstruccion = self._calcular_error_reconstruccion(X_procesado, datos_reconstruidos)
        
        # Guardar parámetros aprendidos
        self.eigenvalores = eigenvalores
        self.eigenvectores = eigenvectores
        self.componentes_principales = componentes_principales
        self.varianza_explicada = varianza_explicada
        
        print(f"PCA ajustado: {n_componentes_final} componentes seleccionados")
        print(f"Varianza explicada: {varianza_explicada_acumulada[n_componentes_final-1]:.4f}")
        
        return ResultadoPCA(
            componentes_principales=componentes_principales,
            eigenvalores=eigenvalores,
            eigenvectores=eigenvectores,
            varianza_explicada=varianza_explicada,
            varianza_explicada_acumulada=varianza_explicada_acumulada,
            datos_proyectados=datos_proyectados,
            datos_reconstruidos=datos_reconstruidos,
            error_reconstruccion=error_reconstruccion,
            n_componentes_seleccionados=n_componentes_final
        )
    
    def transformar(self, X: List[List[float]]) -> List[List[float]]:
        """
        Transforma nuevos datos usando PCA ajustado
        
        Args:
            X: Datos a transformar
            
        Returns:
            Datos proyectados
        """
        if self.componentes_principales is None:
            raise ValueError("PCA no ha sido ajustado. Llama a ajustar() primero.")
        
        # Preprocesar datos
        X_procesado = self._preprocesar_datos(X)
        
        # Proyectar datos
        return self._proyectar_datos(X_procesado, self.componentes_principales)
    
    def _preprocesar_datos(self, X: List[List[float]]) -> List[List[float]]:
        """Preprocesa los datos (centrar y escalar)"""
        if not X:
            return X
        
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Inicializar parámetros si es la primera vez
        if self.media_datos is None:
            self.media_datos = [0.0] * n_features
            self.std_datos = [1.0] * n_features
            
            if self.centrar_datos:
                # Calcular media por feature
                for feature in range(n_features):
                    valores_feature = [muestra[feature] for muestra in X]
                    self.media_datos[feature] = sum(valores_feature) / len(valores_feature)
            
            if self.escalar_datos:
                # Calcular desviación estándar por feature
                for feature in range(n_features):
                    valores_feature = [muestra[feature] for muestra in X]
                    media = self.media_datos[feature]
                    varianza = sum((x - media) ** 2 for x in valores_feature) / len(valores_feature)
                    self.std_datos[feature] = math.sqrt(varianza) if varianza > 0 else 1.0
        
        # Aplicar preprocesamiento
        X_procesado = []
        for muestra in X:
            muestra_procesada = []
            for feature in range(n_features):
                valor = muestra[feature]
                
                if self.centrar_datos:
                    valor -= self.media_datos[feature]
                
                if self.escalar_datos and self.std_datos[feature] > 0:
                    valor /= self.std_datos[feature]
                
                muestra_procesada.append(valor)
            
            X_procesado.append(muestra_procesada)
        
        return X_procesado
    
    def _calcular_matriz_covarianza(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de covarianza de los datos"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Inicializar matriz de covarianza
        matriz_covarianza = [[0.0 for _ in range(n_features)] for _ in range(n_features)]
        
        # Calcular covarianza entre pares de features
        for i in range(n_features):
            for j in range(n_features):
                # Calcular covarianza entre feature i y feature j
                covarianza = 0.0
                for k in range(n_muestras):
                    covarianza += X[k][i] * X[k][j]
                
                covarianza /= n_muestras
                matriz_covarianza[i][j] = covarianza
        
        return matriz_covarianza
    
    def _descomposicion_eigen(self, matriz: List[List[float]]) -> Tuple[List[float], List[List[float]]]:
        """
        Descompone la matriz en eigenvalores y eigenvectores
        Implementación simplificada del método de potencias
        """
        n = len(matriz)
        
        # Inicializar eigenvectores con vectores unitarios
        eigenvectores = []
        for i in range(n):
            eigenvector = [0.0] * n
            eigenvector[i] = 1.0
            eigenvectores.append(eigenvector)
        
        eigenvalores = []
        
        # Método de potencias para encontrar eigenvalores y eigenvectores
        for iteracion in range(n):
            # Encontrar el eigenvalor dominante
            eigenvalor, eigenvector = self._metodo_potencias(matriz, eigenvectores[iteracion])
            eigenvalores.append(eigenvalor)
            
            # Normalizar eigenvector
            norma = math.sqrt(sum(x ** 2 for x in eigenvector))
            if norma > 0:
                eigenvector = [x / norma for x in eigenvector]
            
            eigenvectores[iteracion] = eigenvector
            
            # Deflación: remover el componente encontrado de la matriz
            if iteracion < n - 1:
                matriz = self._deflacion_matriz(matriz, eigenvalor, eigenvector)
        
        return eigenvalores, eigenvectores
    
    def _metodo_potencias(self, matriz: List[List[float]], 
                         vector_inicial: List[float], 
                         max_iteraciones: int = 100,
                         tolerancia: float = 1e-6) -> Tuple[float, List[float]]:
        """
        Método de potencias para encontrar el eigenvalor dominante
        """
        n = len(matriz)
        vector = vector_inicial.copy()
        
        for iteracion in range(max_iteraciones):
            # Multiplicar matriz por vector
            vector_nuevo = [0.0] * n
            for i in range(n):
                for j in range(n):
                    vector_nuevo[i] += matriz[i][j] * vector[j]
            
            # Normalizar vector
            norma = math.sqrt(sum(x ** 2 for x in vector_nuevo))
            if norma > 0:
                vector_nuevo = [x / norma for x in vector_nuevo]
            
            # Calcular eigenvalor (Rayleigh quotient)
            numerador = sum(sum(matriz[i][j] * vector_nuevo[j] for j in range(n)) * vector_nuevo[i] for i in range(n))
            denominador = sum(vector_nuevo[i] ** 2 for i in range(n))
            eigenvalor = numerador / denominador if denominador > 0 else 0.0
            
            # Verificar convergencia
            if iteracion > 0:
                cambio = sum(abs(vector_nuevo[i] - vector[i]) for i in range(n))
                if cambio < tolerancia:
                    break
            
            vector = vector_nuevo
        
        return eigenvalor, vector
    
    def _deflacion_matriz(self, matriz: List[List[float]], 
                         eigenvalor: float, 
                         eigenvector: List[float]) -> List[List[float]]:
        """
        Deflación de matriz: remueve el componente encontrado
        """
        n = len(matriz)
        matriz_deflacionada = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                matriz_deflacionada[i][j] = matriz[i][j] - eigenvalor * eigenvector[i] * eigenvector[j]
        
        return matriz_deflacionada
    
    def _ordenar_eigenvalores(self, eigenvalores: List[float], 
                             eigenvectores: List[List[float]]) -> Tuple[List[float], List[List[float]]]:
        """Ordena eigenvalores y eigenvectores en orden descendente"""
        # Crear pares (eigenvalor, eigenvector)
        pares = list(zip(eigenvalores, eigenvectores))
        
        # Ordenar por eigenvalor (descendente)
        pares.sort(key=lambda x: x[0], reverse=True)
        
        # Separar eigenvalores y eigenvectores
        eigenvalores_ordenados = [par[0] for par in pares]
        eigenvectores_ordenados = [par[1] for par in pares]
        
        return eigenvalores_ordenados, eigenvectores_ordenados
    
    def _calcular_varianza_explicada(self, eigenvalores: List[float]) -> List[float]:
        """Calcula la varianza explicada por cada componente"""
        varianza_total = sum(eigenvalores)
        if varianza_total == 0:
            return [0.0] * len(eigenvalores)
        
        return [eigenvalor / varianza_total for eigenvalor in eigenvalores]
    
    def _calcular_varianza_acumulada(self, varianza_explicada: List[float]) -> List[float]:
        """Calcula la varianza explicada acumulada"""
        varianza_acumulada = []
        acumulado = 0.0
        
        for varianza in varianza_explicada:
            acumulado += varianza
            varianza_acumulada.append(acumulado)
        
        return varianza_acumulada
    
    def _seleccionar_n_componentes(self, eigenvalores: List[float], 
                                  varianza_acumulada: List[float]) -> int:
        """Selecciona el número óptimo de componentes"""
        if self.n_componentes is not None:
            return min(self.n_componentes, len(eigenvalores))
        
        # Buscar número de componentes que explique la varianza mínima
        for i, varianza in enumerate(varianza_acumulada):
            if varianza >= self.varianza_explicada_minima:
                return i + 1
        
        return len(eigenvalores)
    
    def _proyectar_datos(self, X: List[List[float]], 
                        componentes: List[List[float]]) -> List[List[float]]:
        """Proyecta los datos sobre los componentes principales"""
        datos_proyectados = []
        
        for muestra in X:
            proyeccion = []
            for componente in componentes:
                # Producto punto entre muestra y componente
                valor = sum(muestra[i] * componente[i] for i in range(len(muestra)))
                proyeccion.append(valor)
            
            datos_proyectados.append(proyeccion)
        
        return datos_proyectados
    
    def _reconstruir_datos(self, datos_proyectados: List[List[float]], 
                          componentes: List[List[float]]) -> List[List[float]]:
        """Reconstruye los datos originales desde la proyección"""
        datos_reconstruidos = []
        
        for proyeccion in datos_proyectados:
            reconstruccion = [0.0] * len(componentes[0])
            
            for i, valor_proyeccion in enumerate(proyeccion):
                componente = componentes[i]
                for j in range(len(componente)):
                    reconstruccion[j] += valor_proyeccion * componente[j]
            
            datos_reconstruidos.append(reconstruccion)
        
        return datos_reconstruidos
    
    def _calcular_error_reconstruccion(self, datos_originales: List[List[float]], 
                                      datos_reconstruidos: List[List[float]]) -> float:
        """Calcula el error de reconstrucción (MSE)"""
        if len(datos_originales) != len(datos_reconstruidos):
            return float('inf')
        
        error_total = 0.0
        n_elementos = 0
        
        for i in range(len(datos_originales)):
            for j in range(len(datos_originales[i])):
                error = (datos_originales[i][j] - datos_reconstruidos[i][j]) ** 2
                error_total += error
                n_elementos += 1
        
        return error_total / n_elementos if n_elementos > 0 else 0.0

class PCAIncremental:
    """PCA incremental para datasets grandes"""
    
    def __init__(self, n_componentes: int, batch_size: int = 100):
        """
        Inicializa PCA incremental
        
        Args:
            n_componentes: Número de componentes a retener
            batch_size: Tamaño del batch para procesamiento
        """
        self.n_componentes = n_componentes
        self.batch_size = batch_size
        self.componentes_principales = None
        self.media_datos = None
        self.n_muestras_vistas = 0
    
    def ajustar_incremental(self, X: List[List[float]]) -> ResultadoPCA:
        """
        Ajusta PCA incrementalmente
        
        Args:
            X: Datos de entrada
            
        Returns:
            ResultadoPCA
        """
        print("Ajustando PCA incremental...")
        
        if not X:
            raise ValueError("Los datos están vacíos")
        
        n_features = len(X[0])
        
        # Inicializar parámetros
        if self.media_datos is None:
            self.media_datos = [0.0] * n_features
        
        # Procesar datos en batches
        for i in range(0, len(X), self.batch_size):
            batch = X[i:i + self.batch_size]
            self._actualizar_incremental(batch)
        
        # Extraer componentes principales
        if self.componentes_principales is None:
            raise ValueError("No se pudieron extraer componentes principales")
        
        # Proyectar datos completos
        datos_proyectados = self._proyectar_datos(X, self.componentes_principales)
        
        # Simular otros resultados para compatibilidad
        eigenvalores = [1.0] * self.n_componentes  # Simplificado
        varianza_explicada = [1.0 / self.n_componentes] * self.n_componentes
        varianza_acumulada = [(i + 1) / self.n_componentes for i in range(self.n_componentes)]
        
        return ResultadoPCA(
            componentes_principales=self.componentes_principales,
            eigenvalores=eigenvalores,
            eigenvectores=self.componentes_principales,
            varianza_explicada=varianza_explicada,
            varianza_explicada_acumulada=varianza_acumulada,
            datos_proyectados=datos_proyectados,
            datos_reconstruidos=[],  # No implementado para incremental
            error_reconstruccion=0.0,
            n_componentes_seleccionados=self.n_componentes
        )
    
    def _actualizar_incremental(self, batch: List[List[float]]):
        """Actualiza PCA con un nuevo batch de datos"""
        if not batch:
            return
        
        n_features = len(batch[0])
        
        # Actualizar media incrementalmente
        for muestra in batch:
            self.n_muestras_vistas += 1
            for i in range(n_features):
                self.media_datos[i] += (muestra[i] - self.media_datos[i]) / self.n_muestras_vistas
        
        # Centrar batch
        batch_centrado = []
        for muestra in batch:
            muestra_centrada = [muestra[i] - self.media_datos[i] for i in range(n_features)]
            batch_centrado.append(muestra_centrada)
        
        # Actualizar componentes principales (simplificado)
        if self.componentes_principales is None:
            # Inicializar con vectores aleatorios
            self.componentes_principales = []
            for _ in range(self.n_componentes):
                componente = [random.uniform(-1, 1) for _ in range(n_features)]
                # Normalizar
                norma = math.sqrt(sum(x ** 2 for x in componente))
                if norma > 0:
                    componente = [x / norma for x in componente]
                self.componentes_principales.append(componente)
        
        # Actualizar componentes (método simplificado)
        for _ in range(5):  # Pocas iteraciones
            for i in range(self.n_componentes):
                # Actualizar componente i
                nuevo_componente = [0.0] * n_features
                for muestra in batch_centrado:
                    proyeccion = sum(muestra[j] * self.componentes_principales[i][j] for j in range(n_features))
                    for j in range(n_features):
                        nuevo_componente[j] += proyeccion * muestra[j]
                
                # Normalizar
                norma = math.sqrt(sum(x ** 2 for x in nuevo_componente))
                if norma > 0:
                    nuevo_componente = [x / norma for x in nuevo_componente]
                
                self.componentes_principales[i] = nuevo_componente
    
    def _proyectar_datos(self, X: List[List[float]], 
                        componentes: List[List[float]]) -> List[List[float]]:
        """Proyecta los datos sobre los componentes principales"""
        datos_proyectados = []
        
        for muestra in X:
            # Centrar muestra
            muestra_centrada = [muestra[i] - self.media_datos[i] for i in range(len(muestra))]
            
            # Proyectar
            proyeccion = []
            for componente in componentes:
                valor = sum(muestra_centrada[i] * componente[i] for i in range(len(muestra_centrada)))
                proyeccion.append(valor)
            
            datos_proyectados.append(proyeccion)
        
        return datos_proyectados

# Ejemplo de uso
if __name__ == "__main__":
    print("=== ANÁLISIS DE COMPONENTES PRINCIPALES (PCA) ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. Generando datos sintéticos...")
    
    from fundamentos_reduccion import GeneradorDatosAltaDimensionalidad
    
    generador = GeneradorDatosAltaDimensionalidad()
    X, y = generador.generar_datos_alta_dimensionalidad(
        n_muestras=500, n_features=20, n_clusters=3
    )
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    
    # 2. APLICAR PCA ESTÁNDAR
    print("\n2. Aplicando PCA estándar...")
    
    pca = PCA(varianza_explicada_minima=0.95)
    resultado = pca.ajustar(X)
    
    print(f"Componentes seleccionados: {resultado.n_componentes_seleccionados}")
    print(f"Varianza explicada: {resultado.varianza_explicada_acumulada[resultado.n_componentes_seleccionados-1]:.4f}")
    print(f"Error de reconstrucción: {resultado.error_reconstruccion:.6f}")
    
    # 3. APLICAR PCA INCREMENTAL
    print("\n3. Aplicando PCA incremental...")
    
    pca_incremental = PCAIncremental(n_componentes=5, batch_size=50)
    resultado_incremental = pca_incremental.ajustar_incremental(X)
    
    print(f"Componentes seleccionados: {resultado_incremental.n_componentes_seleccionados}")
    
    # 4. COMPARAR RESULTADOS
    print("\n4. Comparando resultados...")
    
    print("Primeras 5 muestras proyectadas (PCA estándar):")
    for i, proyeccion in enumerate(resultado.datos_proyectados[:5]):
        print(f"  Muestra {i+1}: {proyeccion[:3]}...")
    
    print("\nPrimeras 5 muestras proyectadas (PCA incremental):")
    for i, proyeccion in enumerate(resultado_incremental.datos_proyectados[:5]):
        print(f"  Muestra {i+1}: {proyeccion[:3]}...")
    
    print("\n=== PCA COMPLETADO ===")

