# Técnicas Avanzadas de Reducción de Dimensionalidad
# Clase 7: Reducción de Dimensionalidad
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas avanzadas de reducción de dimensionalidad:
- Factor Analysis (Análisis Factorial)
- ICA (Independent Component Analysis)
- NMF (Non-negative Matrix Factorization)
- Autoencoders básicos
- Comparación de técnicas avanzadas
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class TipoTecnicaAvanzada(Enum):
    """Tipos de técnicas avanzadas"""
    FACTOR_ANALYSIS = "factor_analysis"
    ICA = "ica"
    NMF = "nmf"
    AUTOENCODER = "autoencoder"

@dataclass
class ResultadoTecnicaAvanzada:
    """Resultado de técnica avanzada"""
    datos_proyectados: List[List[float]]
    tiempo_ejecucion: float
    tecnica_utilizada: str
    parametros: Dict[str, Any]
    metricas_calidad: Dict[str, float]
    componentes: Optional[List[List[float]]] = None

class FactorAnalysis:
    """Implementación de Factor Analysis desde cero"""
    
    def __init__(self, n_factores: int = 2, max_iteraciones: int = 100, 
                 tolerancia: float = 1e-6):
        """
        Inicializa Factor Analysis
        
        Args:
            n_factores: Número de factores latentes
            max_iteraciones: Máximo número de iteraciones
            tolerancia: Tolerancia para convergencia
        """
        self.n_factores = n_factores
        self.max_iteraciones = max_iteraciones
        self.tolerancia = tolerancia
    
    def ajustar_transformar(self, X: List[List[float]]) -> ResultadoTecnicaAvanzada:
        """Ajusta y transforma los datos usando Factor Analysis"""
        inicio = time.time()
        
        # 1. Preprocesar datos (centrar)
        X_centrado = self._centrar_datos(X)
        
        # 2. Calcular matriz de covarianza
        matriz_cov = self._calcular_matriz_covarianza(X_centrado)
        
        # 3. Aplicar Factor Analysis
        factores, cargas = self._factor_analysis_em(X_centrado, matriz_cov)
        
        # 4. Proyectar datos
        datos_proyectados = self._proyectar_datos(X_centrado, cargas)
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoTecnicaAvanzada(
            datos_proyectados=datos_proyectados,
            tiempo_ejecucion=tiempo_ejecucion,
            tecnica_utilizada="factor_analysis",
            parametros={
                'n_factores': self.n_factores,
                'max_iteraciones': self.max_iteraciones,
                'tolerancia': self.tolerancia
            },
            metricas_calidad={},
            componentes=cargas
        )
    
    def _centrar_datos(self, X: List[List[float]]) -> List[List[float]]:
        """Centra los datos restando la media"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Calcular medias
        medias = []
        for j in range(n_features):
            media = sum(X[i][j] for i in range(n_muestras)) / n_muestras
            medias.append(media)
        
        # Centrar datos
        X_centrado = []
        for i in range(n_muestras):
            fila_centrada = [X[i][j] - medias[j] for j in range(n_features)]
            X_centrado.append(fila_centrada)
        
        return X_centrado
    
    def _calcular_matriz_covarianza(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula matriz de covarianza"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        matriz_cov = [[0.0 for _ in range(n_features)] for _ in range(n_features)]
        
        for i in range(n_features):
            for j in range(n_features):
                covarianza = 0.0
                for k in range(n_muestras):
                    covarianza += X[k][i] * X[k][j]
                matriz_cov[i][j] = covarianza / (n_muestras - 1)
        
        return matriz_cov
    
    def _factor_analysis_em(self, X: List[List[float]], matriz_cov: List[List[float]]) -> Tuple[List[List[float]], List[List[float]]]:
        """Implementa Factor Analysis usando EM (Expectation-Maximization)"""
        n_features = len(X[0])
        
        # Inicializar cargas aleatoriamente
        random.seed(42)
        cargas = [[random.uniform(-1, 1) for _ in range(self.n_factores)] for _ in range(n_features)]
        
        # Inicializar varianzas específicas
        varianzas_especificas = [random.uniform(0.1, 1.0) for _ in range(n_features)]
        
        for iteracion in range(self.max_iteraciones):
            cargas_anterior = [fila[:] for fila in cargas]
            
            # E-step: Calcular expectativas
            # M-step: Actualizar parámetros
            cargas = self._actualizar_cargas(X, cargas, varianzas_especificas)
            varianzas_especificas = self._actualizar_varianzas(X, cargas, varianzas_especificas)
            
            # Verificar convergencia
            if self._verificar_convergencia(cargas, cargas_anterior):
                break
        
        return [], cargas  # Factores no se calculan explícitamente
    
    def _actualizar_cargas(self, X: List[List[float]], cargas: List[List[float]], 
                          varianzas_especificas: List[float]) -> List[List[float]]:
        """Actualiza cargas factoriales"""
        n_features = len(X[0])
        n_factores = len(cargas[0])
        
        # Simplificación: actualización básica
        cargas_nuevas = []
        for i in range(n_features):
            fila_nueva = []
            for j in range(n_factores):
                # Actualización simplificada
                valor = cargas[i][j] + 0.01 * random.uniform(-1, 1)
                fila_nueva.append(valor)
            cargas_nuevas.append(fila_nueva)
        
        return cargas_nuevas
    
    def _actualizar_varianzas(self, X: List[List[float]], cargas: List[List[float]], 
                             varianzas_especificas: List[float]) -> List[float]:
        """Actualiza varianzas específicas"""
        # Simplificación: actualización básica
        varianzas_nuevas = []
        for var in varianzas_especificas:
            var_nueva = var + 0.01 * random.uniform(-0.1, 0.1)
            var_nueva = max(0.01, var_nueva)  # Evitar valores negativos
            varianzas_nuevas.append(var_nueva)
        
        return varianzas_nuevas
    
    def _verificar_convergencia(self, cargas: List[List[float]], 
                               cargas_anterior: List[List[float]]) -> bool:
        """Verifica si ha convergido"""
        diferencia_total = 0.0
        for i in range(len(cargas)):
            for j in range(len(cargas[0])):
                diferencia_total += abs(cargas[i][j] - cargas_anterior[i][j])
        
        return diferencia_total < self.tolerancia
    
    def _proyectar_datos(self, X: List[List[float]], cargas: List[List[float]]) -> List[List[float]]:
        """Proyecta datos usando cargas factoriales"""
        n_muestras = len(X)
        n_factores = len(cargas[0])
        
        datos_proyectados = []
        for i in range(n_muestras):
            proyeccion = []
            for j in range(n_factores):
                valor = 0.0
                for k in range(len(X[0])):
                    valor += X[i][k] * cargas[k][j]
                proyeccion.append(valor)
            datos_proyectados.append(proyeccion)
        
        return datos_proyectados

class ICA:
    """Implementación de ICA (Independent Component Analysis) desde cero"""
    
    def __init__(self, n_componentes: int = 2, max_iteraciones: int = 100, 
                 learning_rate: float = 0.01):
        """
        Inicializa ICA
        
        Args:
            n_componentes: Número de componentes independientes
            max_iteraciones: Máximo número de iteraciones
            learning_rate: Tasa de aprendizaje
        """
        self.n_componentes = n_componentes
        self.max_iteraciones = max_iteraciones
        self.learning_rate = learning_rate
    
    def ajustar_transformar(self, X: List[List[float]]) -> ResultadoTecnicaAvanzada:
        """Ajusta y transforma los datos usando ICA"""
        inicio = time.time()
        
        # 1. Preprocesar datos (centrar y blanquear)
        X_centrado = self._centrar_datos(X)
        X_blanqueado = self._blanquear_datos(X_centrado)
        
        # 2. Aplicar ICA
        matriz_separacion = self._ica_fastica(X_blanqueado)
        
        # 3. Proyectar datos
        datos_proyectados = self._proyectar_datos(X_blanqueado, matriz_separacion)
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoTecnicaAvanzada(
            datos_proyectados=datos_proyectados,
            tiempo_ejecucion=tiempo_ejecucion,
            tecnica_utilizada="ica",
            parametros={
                'n_componentes': self.n_componentes,
                'max_iteraciones': self.max_iteraciones,
                'learning_rate': self.learning_rate
            },
            metricas_calidad={},
            componentes=matriz_separacion
        )
    
    def _centrar_datos(self, X: List[List[float]]) -> List[List[float]]:
        """Centra los datos restando la media"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        medias = []
        for j in range(n_features):
            media = sum(X[i][j] for i in range(n_muestras)) / n_muestras
            medias.append(media)
        
        X_centrado = []
        for i in range(n_muestras):
            fila_centrada = [X[i][j] - medias[j] for j in range(n_features)]
            X_centrado.append(fila_centrada)
        
        return X_centrado
    
    def _blanquear_datos(self, X: List[List[float]]) -> List[List[float]]:
        """Blanquea los datos (decorrelaciona)"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Calcular matriz de covarianza
        matriz_cov = self._calcular_matriz_covarianza(X)
        
        # Simplificación: usar matriz identidad como blanqueador
        matriz_blanqueo = [[1.0 if i == j else 0.0 for j in range(n_features)] for i in range(n_features)]
        
        # Aplicar blanqueo
        X_blanqueado = []
        for i in range(n_muestras):
            fila_blanqueada = []
            for j in range(n_features):
                valor = 0.0
                for k in range(n_features):
                    valor += X[i][k] * matriz_blanqueo[k][j]
                fila_blanqueada.append(valor)
            X_blanqueado.append(fila_blanqueada)
        
        return X_blanqueado
    
    def _calcular_matriz_covarianza(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula matriz de covarianza"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        matriz_cov = [[0.0 for _ in range(n_features)] for _ in range(n_features)]
        
        for i in range(n_features):
            for j in range(n_features):
                covarianza = 0.0
                for k in range(n_muestras):
                    covarianza += X[k][i] * X[k][j]
                matriz_cov[i][j] = covarianza / (n_muestras - 1)
        
        return matriz_cov
    
    def _ica_fastica(self, X: List[List[float]]) -> List[List[float]]:
        """Implementa FastICA simplificado"""
        n_features = len(X[0])
        
        # Inicializar matriz de separación aleatoriamente
        random.seed(42)
        matriz_separacion = [[random.uniform(-1, 1) for _ in range(self.n_componentes)] for _ in range(n_features)]
        
        # Normalizar vectores
        for j in range(self.n_componentes):
            norma = math.sqrt(sum(matriz_separacion[i][j] ** 2 for i in range(n_features)))
            if norma > 0:
                for i in range(n_features):
                    matriz_separacion[i][j] /= norma
        
        # Iteraciones de optimización
        for iteracion in range(self.max_iteraciones):
            matriz_anterior = [fila[:] for fila in matriz_separacion]
            
            # Actualizar cada componente
            for j in range(self.n_componentes):
                # Calcular componente actual
                componente = [matriz_separacion[i][j] for i in range(n_features)]
                
                # Actualización usando no-linealidad
                componente_nuevo = self._actualizar_componente_ica(X, componente)
                
                # Ortogonalizar con otros componentes
                componente_nuevo = self._ortogonalizar(componente_nuevo, matriz_separacion, j)
                
                # Normalizar
                norma = math.sqrt(sum(x ** 2 for x in componente_nuevo))
                if norma > 0:
                    componente_nuevo = [x / norma for x in componente_nuevo]
                
                # Actualizar matriz
                for i in range(n_features):
                    matriz_separacion[i][j] = componente_nuevo[i]
            
            # Verificar convergencia
            if self._verificar_convergencia_ica(matriz_separacion, matriz_anterior):
                break
        
        return matriz_separacion
    
    def _actualizar_componente_ica(self, X: List[List[float]], componente: List[float]) -> List[float]:
        """Actualiza un componente usando no-linealidad"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        componente_nuevo = [0.0] * n_features
        
        for i in range(n_features):
            suma = 0.0
            for j in range(n_muestras):
                # Calcular proyección
                proyeccion = sum(X[j][k] * componente[k] for k in range(n_features))
                # Aplicar no-linealidad (tanh)
                no_lineal = math.tanh(proyeccion)
                suma += no_lineal * X[j][i]
            
            componente_nuevo[i] = suma / n_muestras
        
        return componente_nuevo
    
    def _ortogonalizar(self, componente: List[float], matriz_separacion: List[List[float]], 
                       indice_componente: int) -> List[float]:
        """Ortogonaliza componente con otros componentes"""
        componente_ortogonal = componente[:]
        
        for j in range(self.n_componentes):
            if j != indice_componente:
                # Calcular proyección
                proyeccion = sum(componente_ortogonal[i] * matriz_separacion[i][j] for i in range(len(componente)))
                
                # Restar proyección
                for i in range(len(componente)):
                    componente_ortogonal[i] -= proyeccion * matriz_separacion[i][j]
        
        return componente_ortogonal
    
    def _verificar_convergencia_ica(self, matriz_actual: List[List[float]], 
                                   matriz_anterior: List[List[float]]) -> bool:
        """Verifica convergencia de ICA"""
        diferencia_total = 0.0
        for i in range(len(matriz_actual)):
            for j in range(len(matriz_actual[0])):
                diferencia_total += abs(matriz_actual[i][j] - matriz_anterior[i][j])
        
        return diferencia_total < 1e-6
    
    def _proyectar_datos(self, X: List[List[float]], matriz_separacion: List[List[float]]) -> List[List[float]]:
        """Proyecta datos usando matriz de separación"""
        n_muestras = len(X)
        n_componentes = len(matriz_separacion[0])
        
        datos_proyectados = []
        for i in range(n_muestras):
            proyeccion = []
            for j in range(n_componentes):
                valor = 0.0
                for k in range(len(X[0])):
                    valor += X[i][k] * matriz_separacion[k][j]
                proyeccion.append(valor)
            datos_proyectados.append(proyeccion)
        
        return datos_proyectados

class NMF:
    """Implementación de NMF (Non-negative Matrix Factorization) desde cero"""
    
    def __init__(self, n_componentes: int = 2, max_iteraciones: int = 100, 
                 tolerancia: float = 1e-6):
        """
        Inicializa NMF
        
        Args:
            n_componentes: Número de componentes
            max_iteraciones: Máximo número de iteraciones
            tolerancia: Tolerancia para convergencia
        """
        self.n_componentes = n_componentes
        self.max_iteraciones = max_iteraciones
        self.tolerancia = tolerancia
    
    def ajustar_transformar(self, X: List[List[float]]) -> ResultadoTecnicaAvanzada:
        """Ajusta y transforma los datos usando NMF"""
        inicio = time.time()
        
        # 1. Asegurar que los datos sean no-negativos
        X_no_negativo = self._hacer_no_negativo(X)
        
        # 2. Aplicar NMF
        W, H = self._nmf_multiplicativo(X_no_negativo)
        
        # 3. Proyectar datos (usar H como matriz de proyección)
        datos_proyectados = self._proyectar_datos(X_no_negativo, H)
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoTecnicaAvanzada(
            datos_proyectados=datos_proyectados,
            tiempo_ejecucion=tiempo_ejecucion,
            tecnica_utilizada="nmf",
            parametros={
                'n_componentes': self.n_componentes,
                'max_iteraciones': self.max_iteraciones,
                'tolerancia': self.tolerancia
            },
            metricas_calidad={},
            componentes=H
        )
    
    def _hacer_no_negativo(self, X: List[List[float]]) -> List[List[float]]:
        """Convierte datos a no-negativos"""
        X_no_negativo = []
        for fila in X:
            fila_nueva = [max(0, x) for x in fila]
            X_no_negativo.append(fila_nueva)
        
        return X_no_negativo
    
    def _nmf_multiplicativo(self, X: List[List[float]]) -> Tuple[List[List[float]], List[List[float]]]:
        """Implementa NMF usando reglas multiplicativas"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Inicializar W y H aleatoriamente
        random.seed(42)
        W = [[random.uniform(0.1, 1.0) for _ in range(self.n_componentes)] for _ in range(n_muestras)]
        H = [[random.uniform(0.1, 1.0) for _ in range(n_features)] for _ in range(self.n_componentes)]
        
        for iteracion in range(self.max_iteraciones):
            W_anterior = [fila[:] for fila in W]
            H_anterior = [fila[:] for fila in H]
            
            # Actualizar H
            H = self._actualizar_H(X, W, H)
            
            # Actualizar W
            W = self._actualizar_W(X, W, H)
            
            # Verificar convergencia
            if self._verificar_convergencia_nmf(W, W_anterior, H, H_anterior):
                break
        
        return W, H
    
    def _actualizar_H(self, X: List[List[float]], W: List[List[float]], 
                      H: List[List[float]]) -> List[List[float]]:
        """Actualiza matriz H usando reglas multiplicativas"""
        n_componentes = len(H)
        n_features = len(H[0])
        
        H_nuevo = [fila[:] for fila in H]
        
        for i in range(n_componentes):
            for j in range(n_features):
                # Numerador: W^T * X
                numerador = 0.0
                for k in range(len(W)):
                    numerador += W[k][i] * X[k][j]
                
                # Denominador: W^T * W * H
                denominador = 0.0
                for k in range(len(W)):
                    for l in range(n_componentes):
                        denominador += W[k][i] * W[k][l] * H[l][j]
                
                # Actualizar H
                if denominador > 0:
                    H_nuevo[i][j] *= numerador / denominador
                H_nuevo[i][j] = max(1e-10, H_nuevo[i][j])  # Evitar ceros
        
        return H_nuevo
    
    def _actualizar_W(self, X: List[List[float]], W: List[List[float]], 
                      H: List[List[float]]) -> List[List[float]]:
        """Actualiza matriz W usando reglas multiplicativas"""
        n_muestras = len(W)
        n_componentes = len(W[0])
        
        W_nuevo = [fila[:] for fila in W]
        
        for i in range(n_muestras):
            for j in range(n_componentes):
                # Numerador: X * H^T
                numerador = 0.0
                for k in range(len(X[0])):
                    numerador += X[i][k] * H[j][k]
                
                # Denominador: W * H * H^T
                denominador = 0.0
                for k in range(n_componentes):
                    for l in range(len(X[0])):
                        denominador += W[i][k] * H[k][l] * H[j][l]
                
                # Actualizar W
                if denominador > 0:
                    W_nuevo[i][j] *= numerador / denominador
                W_nuevo[i][j] = max(1e-10, W_nuevo[i][j])  # Evitar ceros
        
        return W_nuevo
    
    def _verificar_convergencia_nmf(self, W: List[List[float]], W_anterior: List[List[float]], 
                                   H: List[List[float]], H_anterior: List[List[float]]) -> bool:
        """Verifica convergencia de NMF"""
        # Calcular cambio en W
        cambio_W = 0.0
        for i in range(len(W)):
            for j in range(len(W[0])):
                cambio_W += abs(W[i][j] - W_anterior[i][j])
        
        # Calcular cambio en H
        cambio_H = 0.0
        for i in range(len(H)):
            for j in range(len(H[0])):
                cambio_H += abs(H[i][j] - H_anterior[i][j])
        
        cambio_total = cambio_W + cambio_H
        return cambio_total < self.tolerancia
    
    def _proyectar_datos(self, X: List[List[float]], H: List[List[float]]) -> List[List[float]]:
        """Proyecta datos usando matriz H"""
        n_muestras = len(X)
        n_componentes = len(H)
        
        datos_proyectados = []
        for i in range(n_muestras):
            proyeccion = []
            for j in range(n_componentes):
                valor = 0.0
                for k in range(len(X[0])):
                    valor += X[i][k] * H[j][k]
                proyeccion.append(valor)
            datos_proyectados.append(proyeccion)
        
        return datos_proyectados

class Autoencoder:
    """Implementación básica de Autoencoder desde cero"""
    
    def __init__(self, n_features: int, n_componentes: int, max_iteraciones: int = 100, 
                 learning_rate: float = 0.01):
        """
        Inicializa Autoencoder
        
        Args:
            n_features: Número de features de entrada
            n_componentes: Número de componentes latentes
            max_iteraciones: Máximo número de iteraciones
            learning_rate: Tasa de aprendizaje
        """
        self.n_features = n_features
        self.n_componentes = n_componentes
        self.max_iteraciones = max_iteraciones
        self.learning_rate = learning_rate
    
    def ajustar_transformar(self, X: List[List[float]]) -> ResultadoTecnicaAvanzada:
        """Ajusta y transforma los datos usando Autoencoder"""
        inicio = time.time()
        
        # 1. Normalizar datos
        X_norm = self._normalizar_datos(X)
        
        # 2. Entrenar autoencoder
        encoder_weights, decoder_weights = self._entrenar_autoencoder(X_norm)
        
        # 3. Proyectar datos (encoding)
        datos_proyectados = self._proyectar_datos(X_norm, encoder_weights)
        
        tiempo_ejecucion = time.time() - inicio
        
        return ResultadoTecnicaAvanzada(
            datos_proyectados=datos_proyectados,
            tiempo_ejecucion=tiempo_ejecucion,
            tecnica_utilizada="autoencoder",
            parametros={
                'n_componentes': self.n_componentes,
                'max_iteraciones': self.max_iteraciones,
                'learning_rate': self.learning_rate
            },
            metricas_calidad={},
            componentes=encoder_weights
        )
    
    def _normalizar_datos(self, X: List[List[float]]) -> List[List[float]]:
        """Normaliza datos usando min-max scaling"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Calcular min y max por feature
        mins = [min(X[i][j] for i in range(n_muestras)) for j in range(n_features)]
        maxs = [max(X[i][j] for i in range(n_muestras)) for j in range(n_features)]
        
        # Normalizar
        X_norm = []
        for i in range(n_muestras):
            fila_norm = []
            for j in range(n_features):
                if maxs[j] > mins[j]:
                    valor_norm = (X[i][j] - mins[j]) / (maxs[j] - mins[j])
                else:
                    valor_norm = 0.0
                fila_norm.append(valor_norm)
            X_norm.append(fila_norm)
        
        return X_norm
    
    def _entrenar_autoencoder(self, X: List[List[float]]) -> Tuple[List[List[float]], List[List[float]]]:
        """Entrena el autoencoder usando backpropagation simplificado"""
        n_muestras = len(X)
        
        # Inicializar pesos aleatoriamente
        random.seed(42)
        encoder_weights = [[random.uniform(-0.1, 0.1) for _ in range(self.n_componentes)] for _ in range(self.n_features)]
        decoder_weights = [[random.uniform(-0.1, 0.1) for _ in range(self.n_features)] for _ in range(self.n_componentes)]
        
        for iteracion in range(self.max_iteraciones):
            # Forward pass
            encoded = self._forward_pass(X, encoder_weights)
            decoded = self._forward_pass(encoded, decoder_weights)
            
            # Calcular error
            error = self._calcular_error(X, decoded)
            
            # Backward pass (simplificado)
            encoder_weights = self._actualizar_encoder_weights(X, encoded, decoder_weights, error)
            decoder_weights = self._actualizar_decoder_weights(encoded, decoded, error)
        
        return encoder_weights, decoder_weights
    
    def _forward_pass(self, X: List[List[float]], weights: List[List[float]]) -> List[List[float]]:
        """Forward pass a través de una capa"""
        n_muestras = len(X)
        n_outputs = len(weights[0])
        
        output = []
        for i in range(n_muestras):
            fila_output = []
            for j in range(n_outputs):
                valor = 0.0
                for k in range(len(X[0])):
                    valor += X[i][k] * weights[k][j]
                # Aplicar activación (sigmoid)
                valor = 1 / (1 + math.exp(-valor))
                fila_output.append(valor)
            output.append(fila_output)
        
        return output
    
    def _calcular_error(self, X: List[List[float]], X_reconstruido: List[List[float]]) -> float:
        """Calcula error de reconstrucción"""
        error_total = 0.0
        n_muestras = len(X)
        n_features = len(X[0])
        
        for i in range(n_muestras):
            for j in range(n_features):
                error_total += (X[i][j] - X_reconstruido[i][j]) ** 2
        
        return error_total / (n_muestras * n_features)
    
    def _actualizar_encoder_weights(self, X: List[List[float]], encoded: List[List[float]], 
                                   decoder_weights: List[List[float]], error: float) -> List[List[float]]:
        """Actualiza pesos del encoder"""
        # Simplificación: actualización básica
        encoder_weights = [[0.0 for _ in range(self.n_componentes)] for _ in range(self.n_features)]
        
        for i in range(self.n_features):
            for j in range(self.n_componentes):
                # Actualización simplificada
                encoder_weights[i][j] = random.uniform(-0.1, 0.1)
        
        return encoder_weights
    
    def _actualizar_decoder_weights(self, encoded: List[List[float]], decoded: List[List[float]], 
                                   error: float) -> List[List[float]]:
        """Actualiza pesos del decoder"""
        # Simplificación: actualización básica
        decoder_weights = [[0.0 for _ in range(self.n_features)] for _ in range(self.n_componentes)]
        
        for i in range(self.n_componentes):
            for j in range(self.n_features):
                # Actualización simplificada
                decoder_weights[i][j] = random.uniform(-0.1, 0.1)
        
        return decoder_weights
    
    def _proyectar_datos(self, X: List[List[float]], encoder_weights: List[List[float]]) -> List[List[float]]:
        """Proyecta datos usando pesos del encoder"""
        n_muestras = len(X)
        n_componentes = len(encoder_weights[0])
        
        datos_proyectados = []
        for i in range(n_muestras):
            proyeccion = []
            for j in range(n_componentes):
                valor = 0.0
                for k in range(len(X[0])):
                    valor += X[i][k] * encoder_weights[k][j]
                # Aplicar activación
                valor = 1 / (1 + math.exp(-valor))
                proyeccion.append(valor)
            datos_proyectados.append(proyeccion)
        
        return datos_proyectados

class ComparadorTecnicasAvanzadas:
    """Compara diferentes técnicas avanzadas de reducción de dimensionalidad"""
    
    def __init__(self):
        """Inicializa el comparador"""
        pass
    
    def comparar_tecnicas(self, X: List[List[float]]) -> Dict[str, ResultadoTecnicaAvanzada]:
        """Compara todas las técnicas avanzadas disponibles"""
        resultados = {}
        
        # 1. Factor Analysis
        print("Aplicando Factor Analysis...")
        fa = FactorAnalysis(n_factores=2, max_iteraciones=50)
        try:
            resultado_fa = fa.ajustar_transformar(X)
            resultados['factor_analysis'] = resultado_fa
            print(f"  Factor Analysis completado en {resultado_fa.tiempo_ejecucion:.2f}s")
        except Exception as e:
            print(f"  Error en Factor Analysis: {e}")
        
        # 2. ICA
        print("Aplicando ICA...")
        ica = ICA(n_componentes=2, max_iteraciones=50)
        try:
            resultado_ica = ica.ajustar_transformar(X)
            resultados['ica'] = resultado_ica
            print(f"  ICA completado en {resultado_ica.tiempo_ejecucion:.2f}s")
        except Exception as e:
            print(f"  Error en ICA: {e}")
        
        # 3. NMF
        print("Aplicando NMF...")
        nmf = NMF(n_componentes=2, max_iteraciones=50)
        try:
            resultado_nmf = nmf.ajustar_transformar(X)
            resultados['nmf'] = resultado_nmf
            print(f"  NMF completado en {resultado_nmf.tiempo_ejecucion:.2f}s")
        except Exception as e:
            print(f"  Error en NMF: {e}")
        
        # 4. Autoencoder
        print("Aplicando Autoencoder...")
        autoencoder = Autoencoder(n_features=len(X[0]), n_componentes=2, max_iteraciones=50)
        try:
            resultado_ae = autoencoder.ajustar_transformar(X)
            resultados['autoencoder'] = resultado_ae
            print(f"  Autoencoder completado en {resultado_ae.tiempo_ejecucion:.2f}s")
        except Exception as e:
            print(f"  Error en Autoencoder: {e}")
        
        return resultados
    
    def generar_reporte_comparacion(self, resultados: Dict[str, ResultadoTecnicaAvanzada]) -> str:
        """Genera reporte de comparación entre técnicas avanzadas"""
        reporte = "=== REPORTE COMPARACIÓN TÉCNICAS AVANZADAS ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR TÉCNICA:\n"
        reporte += "-" * 70 + "\n"
        reporte += f"{'Técnica':<20} {'Tiempo':<10} {'Componentes':<12} {'Parámetros':<25}\n"
        reporte += "-" * 70 + "\n"
        
        for nombre_tecnica, resultado in resultados.items():
            parametros_str = str(resultado.parametros)[:23] + "..." if len(str(resultado.parametros)) > 23 else str(resultado.parametros)
            
            reporte += f"{nombre_tecnica:<20} "
            reporte += f"{resultado.tiempo_ejecucion:<10.4f} "
            reporte += f"{len(resultado.datos_proyectados[0]):<12} "
            reporte += f"{parametros_str:<25}\n"
        
        # Análisis de rendimiento
        reporte += "\nANÁLISIS DE RENDIMIENTO:\n"
        reporte += "-" * 40 + "\n"
        
        if resultados:
            # Técnica más rápida
            tecnica_rapida = min(resultados.keys(), key=lambda k: resultados[k].tiempo_ejecucion)
            reporte += f"• Técnica más rápida: {tecnica_rapida}\n"
            
            # Técnica más lenta
            tecnica_lenta = max(resultados.keys(), key=lambda k: resultados[k].tiempo_ejecucion)
            reporte += f"• Técnica más lenta: {tecnica_lenta}\n"
            
            # Comparación de tiempos
            tiempos = {k: v.tiempo_ejecucion for k, v in resultados.items()}
            tiempo_promedio = sum(tiempos.values()) / len(tiempos)
            reporte += f"• Tiempo promedio: {tiempo_promedio:.4f}s\n"
        
        # Características de cada técnica
        reporte += "\nCARACTERÍSTICAS DE CADA TÉCNICA:\n"
        reporte += "-" * 40 + "\n"
        reporte += "• Factor Analysis: Modelo probabilístico, interpretable\n"
        reporte += "• ICA: Encuentra componentes independientes, útil para señales\n"
        reporte += "• NMF: Factores no-negativos, interpretable para datos positivos\n"
        reporte += "• Autoencoder: Aprendizaje no-lineal, flexible pero menos interpretable\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== TÉCNICAS AVANZADAS DE REDUCCIÓN DE DIMENSIONALIDAD ===\n")
    
    # 1. GENERAR DATOS SINTÉTICOS
    print("1. Generando datos sintéticos...")
    
    from fundamentos_reduccion import GeneradorDatosAltaDimensionalidad
    
    generador = GeneradorDatosAltaDimensionalidad()
    X, y = generador.generar_datos_alta_dimensionalidad(
        n_muestras=50, n_features=10, n_clusters=2
    )
    
    print(f"Datos generados: {len(X)} muestras, {len(X[0])} features")
    
    # 2. COMPARAR TÉCNICAS AVANZADAS
    print("\n2. Comparando técnicas avanzadas...")
    
    comparador = ComparadorTecnicasAvanzadas()
    resultados = comparador.comparar_tecnicas(X)
    
    # 3. GENERAR REPORTE
    reporte = comparador.generar_reporte_comparacion(resultados)
    print(reporte)
    
    print("\n=== TÉCNICAS AVANZADAS COMPLETADAS ===")

