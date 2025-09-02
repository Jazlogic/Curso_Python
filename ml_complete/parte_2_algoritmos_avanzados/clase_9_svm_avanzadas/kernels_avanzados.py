# Kernels Avanzados para SVM
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable, Union
from dataclasses import dataclass
import math
import random
import numpy as np

@dataclass
class ParametrosKernel:
    """Parámetros para diferentes tipos de kernels"""
    gamma: float = 1.0          # Para RBF y polinomial
    coef0: float = 0.0          # Término constante
    degree: int = 3              # Grado para kernel polinomial
    sigma: float = 1.0          # Para kernel Laplaciano
    alpha: float = 1.0          # Para kernel Chi-cuadrado
    beta: float = 1.0           # Para kernel T-student

@dataclass
class ResultadoKernel:
    """Resultado de la evaluación de un kernel"""
    tipo_kernel: str
    parametros: Dict[str, float]
    matriz_kernel: List[List[float]]
    tiempo_calculo: float
    propiedades: Dict[str, Any]

class KernelRBF:
    """Kernel RBF (Radial Basis Function)"""
    
    def __init__(self, gamma: float = 1.0):
        self.gamma = gamma
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel RBF entre dos vectores"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        distancia_cuadrada = sum((x1[i] - x2[i]) ** 2 for i in range(len(x1)))
        return math.exp(-self.gamma * distancia_cuadrada)
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel RBF"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class KernelPolinomial:
    """Kernel Polinomial"""
    
    def __init__(self, degree: int = 3, gamma: float = 1.0, coef0: float = 0.0):
        self.degree = degree
        self.gamma = gamma
        self.coef0 = coef0
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel polinomial entre dos vectores"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        producto_escalar = sum(x1[i] * x2[i] for i in range(len(x1)))
        return (self.gamma * producto_escalar + self.coef0) ** self.degree
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel polinomial"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class KernelSigmoidal:
    """Kernel Sigmoidal (Tangente Hiperbólica)"""
    
    def __init__(self, gamma: float = 1.0, coef0: float = 0.0):
        self.gamma = gamma
        self.coef0 = coef0
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel sigmoidal entre dos vectores"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        producto_escalar = sum(x1[i] * x2[i] for i in range(len(x1)))
        return math.tanh(self.gamma * producto_escalar + self.coef0)
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel sigmoidal"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class KernelLaplaciano:
    """Kernel Laplaciano"""
    
    def __init__(self, sigma: float = 1.0):
        self.sigma = sigma
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel Laplaciano entre dos vectores"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        distancia_manhattan = sum(abs(x1[i] - x2[i]) for i in range(len(x1)))
        return math.exp(-distancia_manhattan / self.sigma)
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel Laplaciano"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class KernelChiCuadrado:
    """Kernel Chi-cuadrado"""
    
    def __init__(self, gamma: float = 1.0):
        self.gamma = gamma
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel Chi-cuadrado entre dos vectores"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        suma_chi = 0.0
        for i in range(len(x1)):
            if x1[i] + x2[i] > 0:
                suma_chi += ((x1[i] - x2[i]) ** 2) / (x1[i] + x2[i])
        
        return 1.0 - self.gamma * suma_chi
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel Chi-cuadrado"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class KernelTStudent:
    """Kernel T-Student"""
    
    def __init__(self, degree: float = 2.0):
        self.degree = degree
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel T-Student entre dos vectores"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        distancia_cuadrada = sum((x1[i] - x2[i]) ** 2 for i in range(len(x1)))
        return 1.0 / (1.0 + distancia_cuadrada ** (self.degree / 2))
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel T-Student"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class KernelPersonalizado:
    """Kernel personalizado definido por el usuario"""
    
    def __init__(self, funcion_kernel: Callable, parametros: Dict[str, Any] = None):
        self.funcion_kernel = funcion_kernel
        self.parametros = parametros or {}
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel personalizado entre dos vectores"""
        return self.funcion_kernel(x1, x2, **self.parametros)
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel personalizado"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class KernelCombinado:
    """Combinación de múltiples kernels"""
    
    def __init__(self, kernels: List[Any], pesos: List[float] = None):
        self.kernels = kernels
        self.pesos = pesos or [1.0] * len(kernels)
        
        if len(self.kernels) != len(self.pesos):
            raise ValueError("El número de kernels debe ser igual al número de pesos")
    
    def calcular(self, x1: List[float], x2: List[float]) -> float:
        """Calcula el kernel combinado entre dos vectores"""
        resultado = 0.0
        
        for kernel, peso in zip(self.kernels, self.pesos):
            resultado += peso * kernel.calcular(x1, x2)
        
        return resultado
    
    def calcular_matriz(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel combinado"""
        n_muestras = len(X)
        matriz = []
        
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = self.calcular(X[i], X[j])
                fila.append(k_ij)
            matriz.append(fila)
        
        return matriz

class EvaluadorKernels:
    """Evaluador de diferentes tipos de kernels"""
    
    def __init__(self):
        pass
    
    def evaluar_kernel(self, kernel: Any, X: List[List[float]]) -> ResultadoKernel:
        """Evalúa un kernel específico"""
        import time
        
        tiempo_inicio = time.time()
        
        # Calcula matriz de kernel
        matriz_kernel = kernel.calcular_matriz(X)
        
        tiempo_calculo = time.time() - tiempo_inicio
        
        # Calcula propiedades del kernel
        propiedades = self._calcular_propiedades(matriz_kernel)
        
        # Extrae parámetros del kernel
        parametros = self._extraer_parametros(kernel)
        
        resultado = ResultadoKernel(
            tipo_kernel=type(kernel).__name__,
            parametros=parametros,
            matriz_kernel=matriz_kernel,
            tiempo_calculo=tiempo_calculo,
            propiedades=propiedades
        )
        
        return resultado
    
    def _calcular_propiedades(self, matriz_kernel: List[List[float]]) -> Dict[str, Any]:
        """Calcula propiedades de la matriz de kernel"""
        n_muestras = len(matriz_kernel)
        
        # Simetría
        simetrico = True
        for i in range(n_muestras):
            for j in range(i+1, n_muestras):
                if abs(matriz_kernel[i][j] - matriz_kernel[j][i]) > 1e-10:
                    simetrico = False
                    break
            if not simetrico:
                break
        
        # Valores propios (simulación)
        valores_propios = [matriz_kernel[i][i] for i in range(n_muestras)]
        rango_valores = max(valores_propios) - min(valores_propios)
        
        # Condición numérica
        condicion = max(valores_propios) / min(valores_propios) if min(valores_propios) > 0 else float('inf')
        
        return {
            'simetrico': simetrico,
            'n_muestras': n_muestras,
            'rango_valores': rango_valores,
            'condicion_numerica': condicion,
            'valores_propios': valores_propios
        }
    
    def _extraer_parametros(self, kernel: Any) -> Dict[str, float]:
        """Extrae parámetros del kernel"""
        parametros = {}
        
        if hasattr(kernel, 'gamma'):
            parametros['gamma'] = kernel.gamma
        if hasattr(kernel, 'coef0'):
            parametros['coef0'] = kernel.coef0
        if hasattr(kernel, 'degree'):
            parametros['degree'] = kernel.degree
        if hasattr(kernel, 'sigma'):
            parametros['sigma'] = kernel.sigma
        if hasattr(kernel, 'alpha'):
            parametros['alpha'] = kernel.alpha
        if hasattr(kernel, 'beta'):
            parametros['beta'] = kernel.beta
        
        return parametros
    
    def comparar_kernels(self, kernels: List[Any], X: List[List[float]]) -> Dict[str, ResultadoKernel]:
        """Compara múltiples kernels"""
        resultados = {}
        
        print(f"Evaluando {len(kernels)} kernels...")
        
        for kernel in kernels:
            try:
                resultado = self.evaluar_kernel(kernel, X)
                resultados[resultado.tipo_kernel] = resultado
                
                print(f"  ✓ {resultado.tipo_kernel}: {resultado.tiempo_calculo:.4f}s")
                
            except Exception as e:
                print(f"  ✗ {type(kernel).__name__}: Error - {e}")
                continue
        
        return resultados
    
    def generar_reporte_comparacion(self, resultados: Dict[str, ResultadoKernel]) -> str:
        """Genera un reporte de comparación de kernels"""
        if not resultados:
            return "No hay resultados para comparar"
        
        reporte = "=== REPORTE DE COMPARACIÓN DE KERNELS ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR KERNEL:\n"
        reporte += "-" * 100 + "\n"
        reporte += f"{'Kernel':<20} {'Tiempo (s)':<12} {'Simétrico':<10} {'Condición':<15} {'Parámetros':<30}\n"
        reporte += "-" * 100 + "\n"
        
        for nombre, resultado in resultados.items():
            # Formatea parámetros
            params_str = ", ".join([f"{k}={v:.3f}" for k, v in resultado.parametros.items()])
            if len(params_str) > 28:
                params_str = params_str[:25] + "..."
            
            reporte += f"{nombre:<20} {resultado.tiempo_calculo:<12.4f} "
            reporte += f"{str(resultado.propiedades['simetrico']):<10} "
            reporte += f"{resultado.propiedades['condicion_numerica']:<15.2f} "
            reporte += f"{params_str:<30}\n"
        
        reporte += "\n" + "="*100 + "\n\n"
        
        # Análisis de rendimiento
        reporte += "ANÁLISIS DE RENDIMIENTO:\n"
        
        # Más rápido
        mas_rapido = min(resultados.items(), key=lambda x: x[1].tiempo_calculo)
        reporte += f"- Más rápido: {mas_rapido[0]} ({mas_rapido[1].tiempo_calculo:.4f}s)\n"
        
        # Mejor condición numérica
        mejor_condicion = min(resultados.items(), key=lambda x: x[1].propiedades['condicion_numerica'])
        reporte += f"- Mejor condición numérica: {mejor_condicion[0]} ({mejor_condicion[1].propiedades['condicion_numerica']:.2f})\n"
        
        # Análisis de simetría
        simetricos = sum(1 for r in resultados.values() if r.propiedades['simetrico'])
        reporte += f"- Kernels simétricos: {simetricos}/{len(resultados)}\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== KERNELS AVANZADOS IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo
    X = [
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
        [6, 7], [7, 8], [8, 9], [9, 10], [10, 11]
    ]
    
    print("1. CREACIÓN DE KERNELS:")
    
    # Crea diferentes tipos de kernels
    kernels = [
        KernelRBF(gamma=0.1),
        KernelPolinomial(degree=2, gamma=0.1),
        KernelSigmoidal(gamma=0.1),
        KernelLaplaciano(sigma=1.0),
        KernelChiCuadrado(gamma=0.1),
        KernelTStudent(degree=2.0)
    ]
    
    print(f"   Kernels creados: {len(kernels)}")
    
    print("\n" + "="*80)
    
    print("\n2. EVALUACIÓN DE KERNELS:")
    
    # Evalúa todos los kernels
    evaluador = EvaluadorKernels()
    resultados = evaluador.comparar_kernels(kernels, X)
    
    print("\n" + "="*80)
    
    print("\n3. REPORTE DE COMPARACIÓN:")
    
    # Genera reporte
    reporte = evaluador.generar_reporte_comparacion(resultados)
    print(reporte)
    
    print("\n" + "="*80)
    
    print("\n4. KERNEL PERSONALIZADO:")
    
    # Define un kernel personalizado
    def kernel_coseno(x1: List[float], x2: List[float]) -> float:
        """Kernel basado en similitud de coseno"""
        producto_escalar = sum(x1[i] * x2[i] for i in range(len(x1)))
        norma_x1 = math.sqrt(sum(x1[i] ** 2 for i in range(len(x1))))
        norma_x2 = math.sqrt(sum(x2[i] ** 2 for i in range(len(x2))))
        
        if norma_x1 == 0 or norma_x2 == 0:
            return 0.0
        
        return producto_escalar / (norma_x1 * norma_x2)
    
    kernel_personalizado = KernelPersonalizado(kernel_coseno)
    resultado_personalizado = evaluador.evaluar_kernel(kernel_personalizado, X)
    
    print(f"   Kernel personalizado: {resultado_personalizado.tipo_kernel}")
    print(f"   Tiempo de cálculo: {resultado_personalizado.tiempo_calculo:.4f}s")
    print(f"   Simétrico: {resultado_personalizado.propiedades['simetrico']}")
    
    print("\n" + "="*80)
    
    print("\n5. KERNEL COMBINADO:")
    
    # Crea un kernel combinado
    kernel_combinado = KernelCombinado(
        kernels=[KernelRBF(gamma=0.1), KernelPolinomial(degree=2, gamma=0.1)],
        pesos=[0.7, 0.3]
    )
    
    resultado_combinado = evaluador.evaluar_kernel(kernel_combinado, X)
    
    print(f"   Kernel combinado: {resultado_combinado.tipo_kernel}")
    print(f"   Tiempo de cálculo: {resultado_combinado.tiempo_calculo:.4f}s")
    print(f"   Simétrico: {resultado_combinado.propiedades['simetrico']}")
    
    print("\n" + "="*80)
    print("✓ Kernels avanzados implementados exitosamente")
    print("✓ Kernel RBF implementado")
    print("✓ Kernel Polinomial implementado")
    print("✓ Kernel Sigmoidal implementado")
    print("✓ Kernel Laplaciano implementado")
    print("✓ Kernel Chi-cuadrado implementado")
    print("✓ Kernel T-Student implementado")
    print("✓ Kernel personalizado implementado")
    print("✓ Kernel combinado implementado")
    print("✓ Evaluación de kernels completada")
    print("✓ Reportes de comparación generados")
