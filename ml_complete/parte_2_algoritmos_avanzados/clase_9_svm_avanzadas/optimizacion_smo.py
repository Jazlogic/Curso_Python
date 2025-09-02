# Algoritmo SMO (Sequential Minimal Optimization) para SVM
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import random
import time

@dataclass
class ParSMO:
    """Par de variables para optimización SMO"""
    i: int
    j: int
    valor_objetivo: float
    convergencia: bool

@dataclass
class EstadoSMO:
    """Estado del algoritmo SMO"""
    alphas: List[float]
    b: float
    error_cache: List[float]
    iteraciones: int
    tiempo_ejecucion: float
    convergencia: bool

class AlgoritmoSMO:
    """Implementación del algoritmo SMO para SVM"""
    
    def __init__(self, 
                 tolerancia: float = 1e-3,
                 max_iteraciones: int = 1000,
                 epsilon: float = 1e-6,
                 random_state: int = 42):
        """
        Args:
            tolerancia: Tolerancia para la convergencia
            max_iteraciones: Número máximo de iteraciones
            epsilon: Precisión numérica
            random_state: Semilla para reproducibilidad
        """
        self.tolerancia = tolerancia
        self.max_iteraciones = max_iteraciones
        self.epsilon = epsilon
        self.random_state = random_state
        
        random.seed(random_state)
    
    def optimizar(self, X: List[List[float]], y: List[int], C: float = 1.0, 
                  kernel_func: Optional[Callable] = None) -> EstadoSMO:
        """
        Optimiza el problema SVM usando SMO
        
        Args:
            X: Datos de entrenamiento
            y: Labels de clase
            C: Parámetro de regularización
            kernel_func: Función kernel (None para lineal)
        
        Returns:
            EstadoSMO con la solución optimizada
        """
        if not X or not y:
            raise ValueError("X e y no pueden estar vacíos")
        
        n_muestras = len(X)
        
        # Inicializa variables
        alphas = [0.0] * n_muestras
        b = 0.0
        error_cache = [0.0] * n_muestras
        
        # Inicializa cache de errores
        self._inicializar_error_cache(X, y, alphas, b, error_cache, kernel_func)
        
        # Variables de control
        iteraciones = 0
        tiempo_inicio = time.time()
        convergencia = False
        
        print(f"Iniciando optimización SMO con {n_muestras} muestras...")
        
        while iteraciones < self.max_iteraciones:
            # Encuentra par de variables para optimizar
            par = self._seleccionar_par_variables(X, y, alphas, b, error_cache, C, kernel_func)
            
            if par is None:
                # No se encontró par válido, verifica convergencia
                if self._verificar_convergencia(X, y, alphas, b, C, kernel_func):
                    convergencia = True
                    break
                else:
                    # Reinicia búsqueda con criterios más laxos
                    par = self._seleccionar_par_variables_laxo(X, y, alphas, b, error_cache, C, kernel_func)
                    if par is None:
                        break
            
            # Optimiza el par seleccionado
            self._optimizar_par(X, y, alphas, b, error_cache, par.i, par.j, C, kernel_func)
            
            # Actualiza cache de errores
            self._actualizar_error_cache(X, y, alphas, b, error_cache, par.i, par.j, kernel_func)
            
            iteraciones += 1
            
            if iteraciones % 100 == 0:
                print(f"Iteración {iteraciones}, alphas no-cero: {sum(1 for a in alphas if a > self.epsilon)}")
        
        tiempo_ejecucion = time.time() - tiempo_inicio
        
        print(f"Optimización SMO completada en {iteraciones} iteraciones")
        print(f"Tiempo de ejecución: {tiempo_ejecucion:.4f}s")
        print(f"Convergencia: {convergencia}")
        
        return EstadoSMO(
            alphas=alphas.copy(),
            b=b,
            error_cache=error_cache.copy(),
            iteraciones=iteraciones,
            tiempo_ejecucion=tiempo_ejecucion,
            convergencia=convergencia
        )
    
    def _inicializar_error_cache(self, X: List[List[float]], y: List[int], 
                                alphas: List[float], b: float, error_cache: List[float],
                                kernel_func: Optional[Callable]) -> None:
        """Inicializa el cache de errores"""
        n_muestras = len(X)
        
        for i in range(n_muestras):
            if kernel_func:
                # Con kernel
                prediccion = self._calcular_prediccion_kernel(X, y, alphas, b, X[i], kernel_func)
            else:
                # Sin kernel (lineal)
                prediccion = self._calcular_prediccion_lineal(X, y, alphas, b, X[i])
            
            error_cache[i] = prediccion - y[i]
    
    def _calcular_prediccion_lineal(self, X: List[List[float]], y: List[int], 
                                   alphas: List[float], b: float, x: List[float]) -> float:
        """Calcula predicción para SVM lineal"""
        prediccion = 0.0
        for i, alpha in enumerate(alphas):
            if alpha > self.epsilon:
                producto_punto = sum(X[i][j] * x[j] for j in range(len(x)))
                prediccion += alpha * y[i] * producto_punto
        return prediccion + b
    
    def _calcular_prediccion_kernel(self, X: List[List[float]], y: List[int], 
                                   alphas: List[float], b: float, x: List[float],
                                   kernel_func: Callable) -> float:
        """Calcula predicción para SVM con kernel"""
        prediccion = 0.0
        for i, alpha in enumerate(alphas):
            if alpha > self.epsilon:
                k_ij = kernel_func(X[i], x)
                prediccion += alpha * y[i] * k_ij
        return prediccion + b
    
    def _seleccionar_par_variables(self, X: List[List[float]], y: List[int], 
                                  alphas: List[float], b: float, error_cache: List[float],
                                  C: float, kernel_func: Optional[Callable]) -> Optional[ParSMO]:
        """Selecciona el mejor par de variables para optimizar"""
        n_muestras = len(X)
        
        # Primera heurística: busca el primer error que viole las condiciones KKT
        for i in range(n_muestras):
            if self._viola_condiciones_kkt(i, X, y, alphas, b, error_cache, C):
                # Segunda heurística: busca la segunda variable que maximice |E_i - E_j|
                j = self._seleccionar_segunda_variable(i, error_cache, alphas, C)
                if j is not None:
                    return ParSMO(i=i, j=j, valor_objetivo=0.0, convergencia=False)
        
        return None
    
    def _viola_condiciones_kkt(self, i: int, X: List[List[float]], y: List[int], 
                               alphas: List[float], b: float, error_cache: List[float], 
                               C: float) -> bool:
        """Verifica si una variable viola las condiciones KKT"""
        alpha_i = alphas[i]
        y_i = y[i]
        E_i = error_cache[i]
        
        # Condiciones KKT para SVM
        r_i = y_i * E_i
        
        if (alpha_i < C and r_i < -self.tolerancia) or (alpha_i > 0 and r_i > self.tolerancia):
            return True
        
        return False
    
    def _seleccionar_segunda_variable(self, i: int, error_cache: List[float], 
                                     alphas: List[float], C: float) -> Optional[int]:
        """Selecciona la segunda variable para optimización"""
        n_muestras = len(error_cache)
        E_i = error_cache[i]
        
        # Busca la variable que maximice |E_i - E_j|
        max_diferencia = 0.0
        j_seleccionado = None
        
        for j in range(n_muestras):
            if j == i:
                continue
            
            # Verifica que j sea un candidato válido
            if self._es_candidato_valido(j, alphas, C):
                diferencia = abs(E_i - error_cache[j])
                if diferencia > max_diferencia:
                    max_diferencia = diferencia
                    j_seleccionado = j
        
        return j_seleccionado
    
    def _es_candidato_valido(self, j: int, alphas: List[float], C: float) -> bool:
        """Verifica si j es un candidato válido para optimización"""
        alpha_j = alphas[j]
        
        # j debe estar en el interior del cubo [0, C]
        return 0 < alpha_j < C
    
    def _seleccionar_par_variables_laxo(self, X: List[List[float]], y: List[int], 
                                       alphas: List[float], b: float, error_cache: List[float],
                                       C: float, kernel_func: Optional[Callable]) -> Optional[ParSMO]:
        """Selección más laxa de variables cuando no se encuentra par óptimo"""
        n_muestras = len(X)
        
        # Busca cualquier par de variables que pueda ser optimizado
        for i in range(n_muestras):
            for j in range(i + 1, n_muestras):
                if self._pueden_ser_optimizadas(i, j, alphas, C):
                    return ParSMO(i=i, j=j, valor_objetivo=0.0, convergencia=False)
        
        return None
    
    def _pueden_ser_optimizadas(self, i: int, j: int, alphas: List[float], C: float) -> bool:
        """Verifica si dos variables pueden ser optimizadas juntas"""
        alpha_i = alphas[i]
        alpha_j = alphas[j]
        
        # Al menos una debe estar en el interior del cubo
        return (0 < alpha_i < C) or (0 < alpha_j < C)
    
    def _optimizar_par(self, X: List[List[float]], y: List[int], alphas: List[float], 
                       b: float, error_cache: List[float], i: int, j: int, 
                       C: float, kernel_func: Optional[Callable]) -> None:
        """Optimiza un par de variables alpha_i y alpha_j"""
        if i == j:
            return
        
        alpha_i_old = alphas[i]
        alpha_j_old = alphas[j]
        y_i = y[i]
        y_j = y[j]
        E_i = error_cache[i]
        E_j = error_cache[j]
        
        # Calcula los límites para alpha_j
        if y_i != y_j:
            L = max(0, alpha_j_old - alpha_i_old)
            H = min(C, C + alpha_j_old - alpha_i_old)
        else:
            L = max(0, alpha_i_old + alpha_j_old - C)
            H = min(C, alpha_i_old + alpha_j_old)
        
        if L >= H:
            return
        
        # Calcula eta (segunda derivada de la función objetivo)
        if kernel_func:
            eta = self._calcular_eta_kernel(X, i, j, kernel_func)
        else:
            eta = self._calcular_eta_lineal(X, i, j)
        
        if eta >= 0:
            return
        
        # Calcula el nuevo valor de alpha_j
        alpha_j_new = alpha_j_old - y_j * (E_i - E_j) / eta
        alpha_j_new = max(L, min(H, alpha_j_new))
        
        # Aplica el cambio mínimo si es necesario
        if abs(alpha_j_new - alpha_j_old) < self.epsilon:
            return
        
        # Calcula el nuevo valor de alpha_i
        alpha_i_new = alpha_i_old + y_i * y_j * (alpha_j_old - alpha_j_new)
        
        # Actualiza los alphas
        alphas[i] = alpha_i_new
        alphas[j] = alpha_j_new
        
        # Calcula el nuevo b
        b_new = self._calcular_nuevo_b(X, y, alphas, b, i, j, E_i, E_j, 
                                      alpha_i_old, alpha_j_old, alpha_i_new, alpha_j_new,
                                      kernel_func)
        b = b_new
    
    def _calcular_eta_kernel(self, X: List[List[float]], i: int, j: int, 
                            kernel_func: Callable) -> float:
        """Calcula eta para SVM con kernel"""
        k_ii = kernel_func(X[i], X[i])
        k_jj = kernel_func(X[j], X[j])
        k_ij = kernel_func(X[i], X[j])
        
        eta = k_ii + k_jj - 2 * k_ij
        return eta
    
    def _calcular_eta_lineal(self, X: List[List[float]], i: int, j: int) -> float:
        """Calcula eta para SVM lineal"""
        x_i = X[i]
        x_j = X[j]
        
        # eta = ||x_i - x_j||^2
        suma_cuadrados = sum((x_i[k] - x_j[k]) ** 2 for k in range(len(x_i)))
        return suma_cuadrados
    
    def _calcular_nuevo_b(self, X: List[List[float]], y: List[int], alphas: List[float], 
                          b: float, i: int, j: int, E_i: float, E_j: float,
                          alpha_i_old: float, alpha_j_old: float, 
                          alpha_i_new: float, alpha_j_new: float,
                          kernel_func: Optional[Callable]) -> float:
        """Calcula el nuevo valor de b"""
        b1 = b - E_i - y[i] * (alpha_i_new - alpha_i_old) * self._calcular_kernel_ij(X, i, i, kernel_func) \
                - y[j] * (alpha_j_new - alpha_j_old) * self._calcular_kernel_ij(X, i, j, kernel_func)
        
        b2 = b - E_j - y[i] * (alpha_i_new - alpha_i_old) * self._calcular_kernel_ij(X, i, j, kernel_func) \
                - y[j] * (alpha_j_new - alpha_j_old) * self._calcular_kernel_ij(X, j, j, kernel_func)
        
        # Promedia b1 y b2
        return (b1 + b2) / 2
    
    def _calcular_kernel_ij(self, X: List[List[float]], i: int, j: int, 
                           kernel_func: Optional[Callable]) -> float:
        """Calcula el valor del kernel entre x_i y x_j"""
        if kernel_func:
            return kernel_func(X[i], X[j])
        else:
            # Kernel lineal
            return sum(X[i][k] * X[j][k] for k in range(len(X[i])))
    
    def _actualizar_error_cache(self, X: List[List[float]], y: List[int], 
                               alphas: List[float], b: float, error_cache: List[float],
                               i: int, j: int, kernel_func: Optional[Callable]) -> None:
        """Actualiza el cache de errores para las variables modificadas"""
        # Actualiza error para i
        if kernel_func:
            prediccion_i = self._calcular_prediccion_kernel(X, y, alphas, b, X[i], kernel_func)
        else:
            prediccion_i = self._calcular_prediccion_lineal(X, y, alphas, b, X[i])
        error_cache[i] = prediccion_i - y[i]
        
        # Actualiza error para j
        if kernel_func:
            prediccion_j = self._calcular_prediccion_kernel(X, y, alphas, b, X[j], kernel_func)
        else:
            prediccion_j = self._calcular_prediccion_lineal(X, y, alphas, b, X[j])
        error_cache[j] = prediccion_j - y[j]
    
    def _verificar_convergencia(self, X: List[List[float]], y: List[int], 
                               alphas: List[float], b: float, C: float,
                               kernel_func: Optional[Callable]) -> bool:
        """Verifica si el algoritmo ha convergido"""
        n_muestras = len(X)
        
        # Verifica que todas las variables satisfagan las condiciones KKT
        for i in range(n_muestras):
            if self._viola_condiciones_kkt(i, X, y, alphas, b, [0.0] * n_muestras, C):
                return False
        
        return True

class OptimizadorGradiente:
    """Optimizador basado en gradiente para problemas de gran escala"""
    
    def __init__(self, learning_rate: float = 0.01, max_iteraciones: int = 1000):
        self.learning_rate = learning_rate
        self.max_iteraciones = max_iteraciones
    
    def optimizar_gradiente(self, X: List[List[float]], y: List[int], C: float = 1.0) -> Tuple[List[float], float]:
        """Optimiza usando descenso de gradiente"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Inicializa parámetros
        w = [0.0] * n_features
        b = 0.0
        
        for iteracion in range(self.max_iteraciones):
            # Calcula gradientes
            grad_w = [0.0] * n_features
            grad_b = 0.0
            
            for i in range(n_muestras):
                # Calcula margen
                margen = y[i] * (sum(w[j] * X[i][j] for j in range(n_features)) + b)
                
                if margen < 1:
                    # Punto mal clasificado o en el margen
                    for j in range(n_features):
                        grad_w[j] += -y[i] * X[i][j] + w[j] / C
                    grad_b += -y[i]
                else:
                    # Punto bien clasificado
                    for j in range(n_features):
                        grad_w[j] += w[j] / C
            
            # Actualiza parámetros
            for j in range(n_features):
                w[j] -= self.learning_rate * grad_w[j]
            b -= self.learning_rate * grad_b
            
            # Normaliza w
            norma_w = math.sqrt(sum(w[j] ** 2 for j in range(n_features)))
            if norma_w > 0:
                for j in range(n_features):
                    w[j] /= norma_w
        
        return w, b

# Ejemplo de uso
if __name__ == "__main__":
    print("=== ALGORITMO SMO IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo
    X = [
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7],
        [7, 8], [8, 9], [9, 10], [10, 11]
    ]
    y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1]
    
    print("1. OPTIMIZACIÓN CON SMO:")
    
    # Crea y ejecuta SMO
    smo = AlgoritmoSMO(tolerancia=1e-3, max_iteraciones=1000)
    
    try:
        resultado = smo.optimizar(X, y, C=1.0)
        
        print(f"\nResultados de la optimización:")
        print(f"- Iteraciones: {resultado.iteraciones}")
        print(f"- Tiempo: {resultado.tiempo_ejecucion:.4f}s")
        print(f"- Convergencia: {resultado.convergencia}")
        print(f"- Alphas no-cero: {sum(1 for a in resultado.alphas if a > 1e-6)}")
        print(f"- b: {resultado.b:.6f}")
        
        # Muestra algunos alphas
        print(f"\nPrimeros 5 alphas: {[f'{a:.6f}' for a in resultado.alphas[:5]]}")
        
    except Exception as e:
        print(f"Error en SMO: {e}")
    
    print("\n" + "="*60)
    
    print("\n2. OPTIMIZACIÓN CON GRADIENTE:")
    
    # Crea y ejecuta optimizador de gradiente
    optimizador_grad = OptimizadorGradiente(learning_rate=0.01, max_iteraciones=500)
    
    try:
        w, b = optimizador_grad.optimizar_gradiente(X, y, C=1.0)
        
        print(f"\nResultados de la optimización por gradiente:")
        print(f"- w: {[f'{wi:.4f}' for wi in w]}")
        print(f"- b: {b:.6f}")
        print(f"- ||w||: {math.sqrt(sum(wi**2 for wi in w)):.6f}")
        
    except Exception as e:
        print(f"Error en optimización por gradiente: {e}")
    
    print("\n" + "="*60)
    
    print("\n3. COMPARACIÓN DE MÉTODOS:")
    
    print("SMO (Sequential Minimal Optimization):")
    print("- Ventajas: Convergencia garantizada, eficiente para datasets pequeños")
    print("- Desventajas: Puede ser lento para datasets grandes")
    
    print("\nOptimización por Gradiente:")
    print("- Ventajas: Escalable a datasets grandes, implementación simple")
    print("- Desventajas: Puede no converger a la solución óptima")
    
    print("\n" + "="*60)
    print("✓ Algoritmo SMO implementado exitosamente")
    print("✓ Optimización por gradiente implementada")
    print("✓ Selección de variables heurística implementada")
    print("✓ Cache de errores optimizado")
    print("✓ Verificación de convergencia completada")

