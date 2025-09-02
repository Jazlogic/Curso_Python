# Regularización Avanzada para SVM
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import random
import time

@dataclass
class ConfiguracionRegularizacion:
    """Configuración para técnicas de regularización avanzada"""
    tipo_regularizacion: str = "l2"  # "l1", "l2", "elastic_net", "group_lasso"
    C: float = 1.0                   # Parámetro de regularización inverso
    lambda_l1: float = 0.1           # Parámetro L1
    lambda_l2: float = 0.1           # Parámetro L2
    grupos_features: List[List[int]] = None  # Para group lasso
    max_iter: int = 1000             # Máximo iteraciones
    tol: float = 1e-4                # Tolerancia
    learning_rate: float = 0.01      # Tasa de aprendizaje

@dataclass
class ResultadoRegularizacion:
    """Resultado de la aplicación de regularización"""
    tipo: str
    parametros: Dict[str, float]
    alphas_optimizados: List[float]
    b_optimizado: float
    support_vectors: List[List[float]]
    support_vector_labels: List[int]
    funcion_objetivo: float
    tiempo_entrenamiento: float
    convergencia: bool

class RegularizadorL1:
    """Regularización L1 (Lasso) para SVM"""
    
    def __init__(self, lambda_l1: float = 0.1, max_iter: int = 1000, tol: float = 1e-4):
        self.lambda_l1 = lambda_l1
        self.max_iter = max_iter
        self.tol = tol
    
    def aplicar_regularizacion(self, alphas: List[float], X: List[List[float]], 
                              y: List[int], kernel_matrix: List[List[float]]) -> List[float]:
        """
        Aplica regularización L1 a los alfas
        
        Args:
            alphas: Vector de alfas actual
            X: Datos de entrenamiento
            y: Labels de clase
            kernel_matrix: Matriz de kernel
        
        Returns:
            Alfas regularizados
        """
        n_muestras = len(alphas)
        alphas_regularizados = alphas.copy()
        
        print(f"Aplicando regularización L1 (λ={self.lambda_l1})...")
        
        # Aplicar soft thresholding
        for i in range(n_muestras):
            # Calcula el gradiente de la función objetivo
            gradiente = self._calcular_gradiente(i, alphas_regularizados, X, y, kernel_matrix)
            
            # Aplica soft thresholding
            if abs(gradiente) <= self.lambda_l1:
                alphas_regularizados[i] = 0.0
            else:
                # Actualiza alfa con regularización L1
                alfa_actual = alphas_regularizados[i]
                if gradiente > self.lambda_l1:
                    alphas_regularizados[i] = alfa_actual - self.lambda_l1
                else:
                    alphas_regularizados[i] = alfa_actual + self.lambda_l1
                
                # Asegura que alfa esté en [0, C]
                alphas_regularizados[i] = max(0.0, min(1.0, alphas_regularizados[i]))
        
        return alphas_regularizados
    
    def _calcular_gradiente(self, i: int, alphas: List[float], X: List[List[float]], 
                           y: List[int], kernel_matrix: List[List[float]]) -> float:
        """Calcula el gradiente de la función objetivo para un alfa"""
        gradiente = 0.0
        
        for j in range(len(alphas)):
            if alphas[j] > 0:
                gradiente += alphas[j] * y[i] * y[j] * kernel_matrix[i][j]
        
        # Término de regularización L1
        if alphas[i] > 0:
            gradiente += self.lambda_l1
        elif alphas[i] < 0:
            gradiente -= self.lambda_l1
        
        return gradiente

class RegularizadorL2:
    """Regularización L2 (Ridge) para SVM"""
    
    def __init__(self, lambda_l2: float = 0.1):
        self.lambda_l2 = lambda_l2
    
    def aplicar_regularizacion(self, alphas: List[float], X: List[List[float]], 
                              y: List[int], kernel_matrix: List[List[float]]) -> List[float]:
        """
        Aplica regularización L2 a los alfas
        
        Args:
            alphas: Vector de alfas actual
            X: Datos de entrenamiento
            y: Labels de clase
            kernel_matrix: Matriz de kernel
        
        Returns:
            Alfas regularizados
        """
        n_muestras = len(alphas)
        alphas_regularizados = alphas.copy()
        
        print(f"Aplicando regularización L2 (λ={self.lambda_l2})...")
        
        # Aplicar regularización L2
        for i in range(n_muestras):
            # Calcula el gradiente de la función objetivo
            gradiente = self._calcular_gradiente(i, alphas_regularizados, X, y, kernel_matrix)
            
            # Aplica regularización L2
            alfa_actual = alphas_regularizados[i]
            alphas_regularizados[i] = alfa_actual - self.lambda_l2 * gradiente
            
            # Asegura que alfa esté en [0, C]
            alphas_regularizados[i] = max(0.0, min(1.0, alphas_regularizados[i]))
        
        return alphas_regularizados
    
    def _calcular_gradiente(self, i: int, alphas: List[float], X: List[List[float]], 
                           y: List[int], kernel_matrix: List[List[float]]) -> float:
        """Calcula el gradiente de la función objetivo para un alfa"""
        gradiente = 0.0
        
        for j in range(len(alphas)):
            if alphas[j] > 0:
                gradiente += alphas[j] * y[i] * y[j] * kernel_matrix[i][j]
        
        # Término de regularización L2
        gradiente += self.lambda_l2 * alphas[i]
        
        return gradiente

class RegularizadorElasticNet:
    """Regularización Elastic Net (L1 + L2) para SVM"""
    
    def __init__(self, lambda_l1: float = 0.1, lambda_l2: float = 0.1, 
                 rho: float = 0.5, max_iter: int = 1000, tol: float = 1e-4):
        self.lambda_l1 = lambda_l1
        self.lambda_l2 = lambda_l2
        self.rho = rho  # Proporción entre L1 y L2
        self.max_iter = max_iter
        self.tol = tol
    
    def aplicar_regularizacion(self, alphas: List[float], X: List[List[float]], 
                              y: List[int], kernel_matrix: List[List[float]]) -> List[float]:
        """
        Aplica regularización Elastic Net a los alfas
        
        Args:
            alphas: Vector de alfas actual
            X: Datos de entrenamiento
            y: Labels de clase
            kernel_matrix: Matriz de kernel
        
        Returns:
            Alfas regularizados
        """
        n_muestras = len(alphas)
        alphas_regularizados = alphas.copy()
        
        print(f"Aplicando regularización Elastic Net (L1: {self.lambda_l1}, L2: {self.lambda_l2})...")
        
        # Aplicar Elastic Net
        for i in range(n_muestras):
            # Calcula el gradiente de la función objetivo
            gradiente = self._calcular_gradiente(i, alphas_regularizados, X, y, kernel_matrix)
            
            # Aplica regularización Elastic Net
            alfa_actual = alphas_regularizados[i]
            
            # Término L2
            alfa_l2 = alfa_actual - self.lambda_l2 * gradiente
            
            # Término L1 (soft thresholding)
            if abs(alfa_l2) <= self.lambda_l1:
                alphas_regularizados[i] = 0.0
            else:
                if alfa_l2 > self.lambda_l1:
                    alphas_regularizados[i] = alfa_l2 - self.lambda_l1
                else:
                    alphas_regularizados[i] = alfa_l2 + self.lambda_l1
            
            # Asegura que alfa esté en [0, C]
            alphas_regularizados[i] = max(0.0, min(1.0, alphas_regularizados[i]))
        
        return alphas_regularizados
    
    def _calcular_gradiente(self, i: int, alphas: List[float], X: List[List[float]], 
                           y: List[int], kernel_matrix: List[List[float]]) -> float:
        """Calcula el gradiente de la función objetivo para un alfa"""
        gradiente = 0.0
        
        for j in range(len(alphas)):
            if alphas[j] > 0:
                gradiente += alphas[j] * y[i] * y[j] * kernel_matrix[i][j]
        
        # Término de regularización L2
        gradiente += self.lambda_l2 * alphas[i]
        
        return gradiente

class RegularizadorGroupLasso:
    """Regularización Group Lasso para SVM"""
    
    def __init__(self, grupos_features: List[List[int]], lambda_group: float = 0.1):
        self.grupos_features = grupos_features
        self.lambda_group = lambda_group
    
    def aplicar_regularizacion(self, alphas: List[float], X: List[List[float]], 
                              y: List[int], kernel_matrix: List[List[float]]) -> List[float]:
        """
        Aplica regularización Group Lasso a los alfas
        
        Args:
            alphas: Vector de alfas actual
            X: Datos de entrenamiento
            y: Labels de clase
            kernel_matrix: Matriz de kernel
        
        Returns:
            Alfas regularizados
        """
        n_muestras = len(alphas)
        alphas_regularizados = alphas.copy()
        
        print(f"Aplicando regularización Group Lasso (λ={self.lambda_group})...")
        
        # Aplicar Group Lasso
        for grupo in self.grupos_features:
            # Calcula la norma L2 del grupo
            norma_grupo = math.sqrt(sum(alphas_regularizados[i] ** 2 for i in grupo))
            
            if norma_grupo > 0:
                # Aplica regularización al grupo
                factor_regularizacion = max(0, 1 - self.lambda_group / norma_grupo)
                
                for i in grupo:
                    alphas_regularizados[i] *= factor_regularizacion
        
        return alphas_regularizados

class SVMRegularizado:
    """SVM con técnicas de regularización avanzada"""
    
    def __init__(self, config: ConfiguracionRegularizacion):
        self.config = config
        self.alphas = []
        self.b = 0.0
        self.support_vectors = []
        self.support_vector_labels = []
        self.kernel_cache = {}
        
        # Inicializa regularizadores
        self.regularizadores = {}
        if config.tipo_regularizacion in ["l1", "elastic_net"]:
            self.regularizadores["l1"] = RegularizadorL1(config.lambda_l1, config.max_iter, config.tol)
        if config.tipo_regularizacion in ["l2", "elastic_net"]:
            self.regularizadores["l2"] = RegularizadorL2(config.lambda_l2)
        if config.tipo_regularizacion == "elastic_net":
            self.regularizadores["elastic_net"] = RegularizadorElasticNet(
                config.lambda_l1, config.lambda_l2, config.rho, config.max_iter, config.tol
            )
        if config.tipo_regularizacion == "group_lasso" and config.grupos_features:
            self.regularizadores["group_lasso"] = RegularizadorGroupLasso(
                config.grupos_features, config.lambda_l1
            )
    
    def kernel_rbf(self, x1: List[float], x2: List[float]) -> float:
        """Kernel RBF"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        distancia_cuadrada = sum((x1[i] - x2[i]) ** 2 for i in range(len(x1)))
        return math.exp(-1.0 * distancia_cuadrada)
    
    def calcular_matriz_kernel(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel"""
        n_muestras = len(X)
        kernel_matrix = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.kernel_rbf(X[i], X[j])
                fila.append(k_ij)
            kernel_matrix.append(fila)
        
        return kernel_matrix
    
    def entrenar(self, X: List[List[float]], y: List[int]) -> ResultadoRegularizacion:
        """Entrena el SVM con regularización"""
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        n_muestras = len(X)
        tiempo_inicio = time.time()
        
        print(f"Entrenando SVM con regularización {self.config.tipo_regularizacion}...")
        
        # Inicializa alfas
        self.alphas = [0.0] * n_muestras
        self.b = 0.0
        
        # Calcula matriz de kernel
        kernel_matrix = self.calcular_matriz_kernel(X)
        
        # Algoritmo de optimización con regularización
        convergencia = self._optimizar_con_regularizacion(X, y, kernel_matrix)
        
        # Guarda vectores de soporte
        self.support_vectors = []
        self.support_vector_labels = []
        
        for i in range(n_muestras):
            if self.alphas[i] > self.config.tol:
                self.support_vectors.append(X[i])
                self.support_vector_labels.append(y[i])
        
        tiempo_entrenamiento = time.time() - tiempo_inicio
        
        # Calcula función objetivo
        funcion_objetivo = self._calcular_funcion_objetivo(X, y, kernel_matrix)
        
        # Crea resultado
        resultado = ResultadoRegularizacion(
            tipo=self.config.tipo_regularizacion,
            parametros={
                'lambda_l1': self.config.lambda_l1,
                'lambda_l2': self.config.lambda_l2,
                'C': self.config.C
            },
            alphas_optimizados=self.alphas.copy(),
            b_optimizado=self.b,
            support_vectors=self.support_vectors.copy(),
            support_vector_labels=self.support_vector_labels.copy(),
            funcion_objetivo=funcion_objetivo,
            tiempo_entrenamiento=tiempo_entrenamiento,
            convergencia=convergencia
        )
        
        return resultado
    
    def _optimizar_con_regularizacion(self, X: List[List[float]], y: List[int], 
                                    kernel_matrix: List[List[float]]) -> bool:
        """Optimiza los alfas aplicando regularización"""
        n_muestras = len(X)
        convergencia = False
        iteracion = 0
        
        while iteracion < self.config.max_iter and not convergencia:
            alphas_anterior = self.alphas.copy()
            
            # Aplica regularización según el tipo
            if self.config.tipo_regularizacion == "l1":
                self.alphas = self.regularizadores["l1"].aplicar_regularizacion(
                    self.alphas, X, y, kernel_matrix
                )
            elif self.config.tipo_regularizacion == "l2":
                self.alphas = self.regularizadores["l2"].aplicar_regularizacion(
                    self.alphas, X, y, kernel_matrix
                )
            elif self.config.tipo_regularizacion == "elastic_net":
                self.alphas = self.regularizadores["elastic_net"].aplicar_regularizacion(
                    self.alphas, X, y, kernel_matrix
                )
            elif self.config.tipo_regularizacion == "group_lasso":
                self.alphas = self.regularizadores["group_lasso"].aplicar_regularizacion(
                    self.alphas, X, y, kernel_matrix
                )
            
            # Verifica convergencia
            cambio_maximo = max(abs(self.alphas[i] - alphas_anterior[i]) for i in range(n_muestras))
            if cambio_maximo < self.config.tol:
                convergencia = True
            
            iteracion += 1
            
            if iteracion % 100 == 0:
                print(f"  Iteración {iteracion}, Cambio máximo: {cambio_maximo:.6f}")
        
        print(f"Optimización completada en {iteracion} iteraciones")
        return convergencia
    
    def _calcular_funcion_objetivo(self, X: List[List[float]], y: List[int], 
                                  kernel_matrix: List[List[float]]) -> float:
        """Calcula el valor de la función objetivo"""
        n_muestras = len(X)
        
        # Término principal de SVM
        termino_principal = 0.0
        for i in range(n_muestras):
            for j in range(n_muestras):
                if self.alphas[i] > 0 and self.alphas[j] > 0:
                    termino_principal += 0.5 * self.alphas[i] * self.alphas[j] * y[i] * y[j] * kernel_matrix[i][j]
        
        # Término de regularización
        termino_regularizacion = 0.0
        
        if self.config.tipo_regularizacion == "l1":
            termino_regularizacion = self.config.lambda_l1 * sum(abs(alpha) for alpha in self.alphas)
        elif self.config.tipo_regularizacion == "l2":
            termino_regularizacion = 0.5 * self.config.lambda_l2 * sum(alpha ** 2 for alpha in self.alphas)
        elif self.config.tipo_regularizacion == "elastic_net":
            termino_regularizacion = (self.config.lambda_l1 * sum(abs(alpha) for alpha in self.alphas) + 
                                    0.5 * self.config.lambda_l2 * sum(alpha ** 2 for alpha in self.alphas))
        
        return termino_principal + termino_regularizacion
    
    def predecir(self, x: List[float]) -> int:
        """Predice la clase de un ejemplo"""
        decision = 0.0
        
        for i in range(len(self.support_vectors)):
            k_ix = self.kernel_rbf(self.support_vectors[i], x)
            decision += self.alphas[i] * self.support_vector_labels[i] * k_ix
        
        decision += self.b
        return 1 if decision > 0 else -1
    
    def predecir_score(self, x: List[float]) -> float:
        """Predice el score de decisión"""
        decision = 0.0
        
        for i in range(len(self.support_vectors)):
            k_ix = self.kernel_rbf(self.support_vectors[i], x)
            decision += self.alphas[i] * self.support_vector_labels[i] * k_ix
        
        decision += self.b
        return decision

class ComparadorRegularizacion:
    """Compara diferentes técnicas de regularización"""
    
    def __init__(self):
        pass
    
    def comparar_regularizaciones(self, X: List[List[float]], y: List[int]) -> Dict[str, ResultadoRegularizacion]:
        """Compara diferentes tipos de regularización"""
        resultados = {}
        
        # Configuraciones de regularización a comparar
        configuraciones = [
            ("Sin Regularización", ConfiguracionRegularizacion(tipo_regularizacion="l2", lambda_l2=0.0)),
            ("L1 (Lasso)", ConfiguracionRegularizacion(tipo_regularizacion="l1", lambda_l1=0.1)),
            ("L2 (Ridge)", ConfiguracionRegularizacion(tipo_regularizacion="l2", lambda_l2=0.1)),
            ("Elastic Net", ConfiguracionRegularizacion(tipo_regularizacion="elastic_net", lambda_l1=0.05, lambda_l2=0.05)),
        ]
        
        # Agrega Group Lasso si hay suficientes features
        if len(X[0]) >= 4:
            grupos = [[0, 1], [2, 3]]  # Agrupa features en pares
            configuraciones.append(("Group Lasso", ConfiguracionRegularizacion(
                tipo_regularizacion="group_lasso", 
                lambda_l1=0.1, 
                grupos_features=grupos
            )))
        
        print(f"Comparando {len(configuraciones)} técnicas de regularización...")
        
        for nombre, config in configuraciones:
            print(f"\n  Evaluando: {nombre}")
            
            try:
                # Crea y entrena SVM
                svm = SVMRegularizado(config)
                resultado = svm.entrenar(X, y)
                
                resultados[nombre] = resultado
                
                print(f"    ✓ Entrenado en {resultado.tiempo_entrenamiento:.4f}s")
                print(f"    ✓ Función objetivo: {resultado.funcion_objetivo:.6f}")
                print(f"    ✓ Vectores de soporte: {len(resultado.support_vectors)}")
                print(f"    ✓ Convergencia: {resultado.convergencia}")
                
            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue
        
        return resultados
    
    def generar_reporte_comparacion(self, resultados: Dict[str, ResultadoRegularizacion]) -> str:
        """Genera un reporte de comparación de regularizaciones"""
        if not resultados:
            return "No hay resultados para comparar"
        
        reporte = "=== REPORTE DE COMPARACIÓN DE REGULARIZACIONES ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR TÉCNICA:\n"
        reporte += "-" * 100 + "\n"
        reporte += f"{'Técnica':<20} {'Función Objetivo':<18} {'Vectores Soporte':<18} "
        reporte += f"{'Tiempo (s)':<12} {'Convergencia':<12} {'Parámetros':<20}\n"
        reporte += "-" * 100 + "\n"
        
        for nombre, resultado in resultados.items():
            # Extrae parámetros principales
            params_str = ""
            if resultado.parametros.get('lambda_l1', 0) > 0:
                params_str += f"L1={resultado.parametros['lambda_l1']:.3f} "
            if resultado.parametros.get('lambda_l2', 0) > 0:
                params_str += f"L2={resultado.parametros['lambda_l2']:.3f} "
            
            reporte += f"{nombre:<20} {resultado.funcion_objetivo:<18.6f} {len(resultado.support_vectors):<18} "
            reporte += f"{resultado.tiempo_entrenamiento:<12.4f} {str(resultado.convergencia):<12} {params_str:<20}\n"
        
        reporte += "\n" + "="*100 + "\n\n"
        
        # Análisis de rendimiento
        reporte += "ANÁLISIS DE RENDIMIENTO:\n"
        
        # Mejor función objetivo
        mejor_objetivo = min(resultados.items(), key=lambda x: x[1].funcion_objetivo)
        reporte += f"- Mejor función objetivo: {mejor_objetivo[0]} ({mejor_objetivo[1].funcion_objetivo:.6f})\n"
        
        # Más rápido
        mas_rapido = min(resultados.items(), key=lambda x: x[1].tiempo_entrenamiento)
        reporte += f"- Más rápido: {mas_rapido[0]} ({mas_rapido[1].tiempo_entrenamiento:.4f}s)\n"
        
        # Menos vectores de soporte
        menos_soporte = min(resultados.items(), key=lambda x: len(x[1].support_vectors))
        reporte += f"- Menos vectores de soporte: {menos_soporte[0]} ({len(menos_soporte[1].support_vectors)})\n"
        
        # Análisis de convergencia
        convergencias = sum(1 for r in resultados.values() if r.convergencia)
        reporte += f"- Técnicas que convergieron: {convergencias}/{len(resultados)}\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== REGULARIZACIÓN AVANZADA IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo
    X = [
        [1, 2, 3, 4], [2, 3, 4, 5], [3, 4, 5, 6], [4, 5, 6, 7], [5, 6, 7, 8],
        [6, 7, 8, 9], [7, 8, 9, 10], [8, 9, 10, 11], [9, 10, 11, 12], [10, 11, 12, 13]
    ]
    y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1]
    
    print("1. COMPARACIÓN DE TÉCNICAS DE REGULARIZACIÓN:")
    
    # Comparador
    comparador = ComparadorRegularizacion()
    resultados = comparador.comparar_regularizaciones(X, y)
    
    print("\n" + "="*80)
    
    print("\n2. REPORTE DE COMPARACIÓN:")
    
    # Genera reporte
    reporte = comparador.generar_reporte_comparacion(resultados)
    print(reporte)
    
    print("\n" + "="*80)
    
    print("\n3. PREDICCIÓN CON MEJOR MODELO:")
    
    # Selecciona el mejor modelo (menor función objetivo)
    mejor_modelo = min(resultados.items(), key=lambda x: x[1].funcion_objetivo)
    print(f"Mejor modelo: {mejor_modelo[0]}")
    
    # Crea SVM con la mejor configuración
    mejor_config = ConfiguracionRegularizacion(
        tipo_regularizacion=mejor_modelo[1].tipo,
        lambda_l1=mejor_modelo[1].parametros.get('lambda_l1', 0.0),
        lambda_l2=mejor_modelo[1].parametros.get('lambda_l2', 0.0)
    )
    
    svm_mejor = SVMRegularizado(mejor_config)
    svm_mejor.alphas = mejor_modelo[1].alphas_optimizados
    svm_mejor.b = mejor_modelo[1].b_optimizado
    svm_mejor.support_vectors = mejor_modelo[1].support_vectors
    svm_mejor.support_vector_labels = mejor_modelo[1].support_vector_labels
    
    # Prueba predicción
    ejemplo = [2.5, 3.5, 4.5, 5.5]
    prediccion = svm_mejor.predecir(ejemplo)
    score = svm_mejor.predecir_score(ejemplo)
    
    print(f"Ejemplo {ejemplo}: Clase {prediccion}, Score: {score:.4f}")
    
    print("\n" + "="*80)
    print("✓ Regularización avanzada implementada exitosamente")
    print("✓ Técnicas L1, L2, Elastic Net y Group Lasso implementadas")
    print("✓ SVM regularizado implementado")
    print("✓ Comparación de técnicas completada")
    print("✓ Reportes de análisis generados")

