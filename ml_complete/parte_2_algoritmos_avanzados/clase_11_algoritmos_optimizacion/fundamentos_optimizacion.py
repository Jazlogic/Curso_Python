"""
Clase 11: Algoritmos de Optimización Avanzados - Fundamentos
================================================================

Este archivo implementa los conceptos fundamentales de optimización
matemática necesarios para machine learning avanzado.

Autor: Curso de Machine Learning Completo
"""

import numpy as np
from typing import List, Tuple, Dict, Any, Callable
from dataclasses import dataclass
from enum import Enum

class TipoProblema(Enum):
    """Tipos de problemas de optimización."""
    MINIMIZACION = "minimizacion"
    MAXIMIZACION = "maximizacion"

class TipoConvexidad(Enum):
    """Tipos de convexidad."""
    CONVEXO = "convexo"
    NO_CONVEXO = "no_convexo"
    CONCAVO = "concavo"
    INDEFINIDO = "indefinido"

@dataclass
class ProblemaOptimizacion:
    """Estructura para definir un problema de optimización."""
    funcion_objetivo: Callable
    variables: List[str]
    restricciones_igualdad: List[Callable] = None
    restricciones_desigualdad: List[Callable] = None
    tipo: TipoProblema = TipoProblema.MINIMIZACION
    dominio: Dict[str, Tuple[float, float]] = None

@dataclass
class ResultadoOptimizacion:
    """Resultado de un proceso de optimización."""
    optimo: np.ndarray
    valor_optimo: float
    convergio: bool
    iteraciones: int
    tiempo_ejecucion: float
    historial: Dict[str, List] = None

class AnalizadorConvexidad:
    """Analizador de convexidad de funciones."""
    
    def __init__(self):
        self.epsilon = 1e-6
    
    def verificar_convexidad_funcion(self, f: Callable, x0: np.ndarray, 
                                   direccion: np.ndarray = None) -> TipoConvexidad:
        """Verificar convexidad de una función en un punto."""
        if direccion is None:
            direccion = np.random.randn(len(x0))
            direccion = direccion / np.linalg.norm(direccion)
        
        # Test de convexidad usando definición
        t_values = np.linspace(-0.1, 0.1, 100)
        convexo = True
        concavo = True
        
        for t in t_values:
            x1 = x0 + t * direccion
            x2 = x0 - t * direccion
            
            # Verificar desigualdad de convexidad: f((x1+x2)/2) <= (f(x1)+f(x2))/2
            punto_medio = (x1 + x2) / 2
            f_medio = f(punto_medio)
            f_promedio = (f(x1) + f(x2)) / 2
            
            if f_medio > f_promedio + self.epsilon:
                convexo = False
            
            if f_medio < f_promedio - self.epsilon:
                concavo = False
        
        if convexo:
            return TipoConvexidad.CONVEXO
        elif concavo:
            return TipoConvexidad.CONCAVO
        else:
            return TipoConvexidad.NO_CONVEXO
    
    def verificar_convexidad_restricciones(self, restricciones: List[Callable], 
                                         x0: np.ndarray) -> List[TipoConvexidad]:
        """Verificar convexidad de restricciones."""
        tipos = []
        for restriccion in restricciones:
            # Para restricciones g(x) <= 0, queremos que g sea convexa
            # Para restricciones g(x) >= 0, queremos que g sea cóncava
            tipo = self.verificar_convexidad_funcion(restriccion, x0)
            tipos.append(tipo)
        return tipos

class VerificadorKKT:
    """Verificador de condiciones de Karush-Kuhn-Tucker."""
    
    def __init__(self, epsilon: float = 1e-6):
        self.epsilon = epsilon
    
    def verificar_condiciones_kkt(self, problema: ProblemaOptimizacion, 
                                 x_optimo: np.ndarray, 
                                 multiplicadores: np.ndarray = None) -> Dict[str, bool]:
        """Verificar condiciones KKT para un punto candidato."""
        resultados = {}
        
        # Condición 1: Estacionariedad del Lagrangiano
        if multiplicadores is not None:
            gradiente_lagrangiano = self._calcular_gradiente_lagrangiano(
                problema, x_optimo, multiplicadores
            )
            estacionariedad = np.allclose(gradiente_lagrangiano, 0, atol=self.epsilon)
            resultados['estacionariedad'] = estacionariedad
        
        # Condición 2: Factibilidad primal
        factibilidad_primal = self._verificar_factibilidad_primal(problema, x_optimo)
        resultados['factibilidad_primal'] = factibilidad_primal
        
        # Condición 3: Factibilidad dual
        if multiplicadores is not None:
            factibilidad_dual = np.all(multiplicadores >= -self.epsilon)
            resultados['factibilidad_dual'] = factibilidad_dual
        
        # Condición 4: Complementariedad
        if multiplicadores is not None and problema.restricciones_desigualdad:
            complementariedad = self._verificar_complementariedad(
                problema, x_optimo, multiplicadores
            )
            resultados['complementariedad'] = complementariedad
        
        return resultados
    
    def _calcular_gradiente_lagrangiano(self, problema: ProblemaOptimizacion, 
                                       x: np.ndarray, 
                                       multiplicadores: np.ndarray) -> np.ndarray:
        """Calcular gradiente del Lagrangiano (simplificado)."""
        # Implementación simplificada - en práctica se usaría autograd
        h = 1e-7
        gradiente = np.zeros_like(x)
        
        for i in range(len(x)):
            x_plus = x.copy()
            x_plus[i] += h
            x_minus = x.copy()
            x_minus[i] -= h
            
            f_plus = problema.funcion_objetivo(x_plus)
            f_minus = problema.funcion_objetivo(x_minus)
            
            gradiente[i] = (f_plus - f_minus) / (2 * h)
        
        return gradiente
    
    def _verificar_factibilidad_primal(self, problema: ProblemaOptimizacion, 
                                     x: np.ndarray) -> bool:
        """Verificar que x satisface todas las restricciones."""
        # Restricciones de igualdad
        if problema.restricciones_igualdad:
            for restriccion in problema.restricciones_igualdad:
                if abs(restriccion(x)) > self.epsilon:
                    return False
        
        # Restricciones de desigualdad
        if problema.restricciones_desigualdad:
            for restriccion in problema.restricciones_desigualdad:
                if restriccion(x) > self.epsilon:
                    return False
        
        return True
    
    def _verificar_complementariedad(self, problema: ProblemaOptimizacion, 
                                   x: np.ndarray, 
                                   multiplicadores: np.ndarray) -> bool:
        """Verificar condición de complementariedad."""
        if not problema.restricciones_desigualdad:
            return True
        
        for i, restriccion in enumerate(problema.restricciones_desigualdad):
            valor_restriccion = restriccion(x)
            multiplicador = multiplicadores[i] if i < len(multiplicadores) else 0
            
            # μ_i * g_i(x) = 0
            if abs(multiplicador * valor_restriccion) > self.epsilon:
                return False
        
        return True

class AnalizadorDualidad:
    """Analizador de dualidad para problemas de optimización."""
    
    def __init__(self):
        pass
    
    def calcular_problema_dual(self, problema: ProblemaOptimizacion) -> ProblemaOptimizacion:
        """Calcular el problema dual (simplificado)."""
        # Para problemas convexos con restricciones lineales
        # El dual es: max L(x, λ) s.t. ∇_x L(x, λ) = 0
        
        def lagrangiano(x_lambda):
            # x_lambda = [x, λ]
            x = x_lambda[:len(problema.variables)]
            lambda_val = x_lambda[len(problema.variables):]
            
            L = problema.funcion_objetivo(x)
            
            # Agregar restricciones de igualdad
            if problema.restricciones_igualdad:
                for i, restriccion in enumerate(problema.restricciones_igualdad):
                    L += lambda_val[i] * restriccion(x)
            
            # Agregar restricciones de desigualdad
            if problema.restricciones_desigualdad:
                for i, restriccion in enumerate(problema.restricciones_desigualdad):
                    L += lambda_val[len(problema.restricciones_igualdad or []) + i] * restriccion(x)
            
            return L
        
        # Crear problema dual
        variables_dual = problema.variables + [f"λ_{i}" for i in range(
            len(problema.restricciones_igualdad or []) + 
            len(problema.restricciones_desigualdad or [])
        )]
        
        return ProblemaOptimizacion(
            funcion_objetivo=lagrangiano,
            variables=variables_dual,
            tipo=TipoProblema.MAXIMIZACION
        )
    
    def calcular_gap_dualidad(self, valor_primal: float, 
                             valor_dual: float) -> float:
        """Calcular gap de dualidad."""
        if abs(valor_primal) < 1e-10:
            return float('inf')
        
        return abs(valor_primal - valor_dual) / abs(valor_primal)

class AnalizadorConvergencia:
    """Analizador de convergencia de algoritmos de optimización."""
    
    def __init__(self):
        pass
    
    def calcular_tasa_convergencia(self, historial: List[float]) -> Dict[str, float]:
        """Calcular tasa de convergencia del algoritmo."""
        if len(historial) < 3:
            return {'tasa': 0.0, 'tipo': 'insuficientes_datos'}
        
        # Calcular tasas de convergencia
        tasas = []
        for i in range(2, len(historial)):
            if abs(historial[i-1]) > 1e-10:
                tasa = abs(historial[i] - historial[i-1]) / abs(historial[i-1] - historial[i-2])
                tasas.append(tasa)
        
        if not tasas:
            return {'tasa': 0.0, 'tipo': 'no_calculable'}
        
        tasa_promedio = np.mean(tasas)
        
        # Clasificar tipo de convergencia
        if tasa_promedio < 0.5:
            tipo = 'lineal'
        elif tasa_promedio < 0.9:
            tipo = 'sublineal'
        else:
            tipo = 'lenta'
        
        return {
            'tasa': tasa_promedio,
            'tipo': tipo,
            'estable': tasa_promedio < 1.0
        }
    
    def detectar_convergencia(self, historial: List[float], 
                             tolerancia: float = 1e-6, 
                             ventana: int = 5) -> bool:
        """Detectar si el algoritmo ha convergido."""
        if len(historial) < ventana:
            return False
        
        # Verificar si los últimos valores están dentro de la tolerancia
        valores_recientes = historial[-ventana:]
        variacion = max(valores_recientes) - min(valores_recientes)
        
        return variacion < tolerancia

# Ejemplo de uso
if __name__ == "__main__":
    print("=== FUNDAMENTOS DE OPTIMIZACIÓN ===")
    
    # Crear problema de ejemplo
    def funcion_ejemplo(x):
        return x[0]**2 + x[1]**2  # Función convexa
    
    def restriccion_ejemplo(x):
        return x[0] + x[1] - 1  # Restricción lineal
    
    problema = ProblemaOptimizacion(
        funcion_objetivo=funcion_ejemplo,
        variables=['x1', 'x2'],
        restricciones_desigualdad=[restriccion_ejemplo]
    )
    
    # Analizar convexidad
    analizador_conv = AnalizadorConvexidad()
    x0 = np.array([0.5, 0.5])
    tipo_conv = analizador_conv.verificar_convexidad_funcion(funcion_ejemplo, x0)
    print(f"Tipo de convexidad: {tipo_conv.value}")
    
    # Verificar KKT
    verificador_kkt = VerificadorKKT()
    x_optimo = np.array([0.5, 0.5])
    multiplicadores = np.array([0.0])  # Sin restricciones activas
    condiciones = verificador_kkt.verificar_condiciones_kkt(problema, x_optimo, multiplicadores)
    print(f"Condiciones KKT: {condiciones}")
    
    # Analizar dualidad
    analizador_dual = AnalizadorDualidad()
    problema_dual = analizador_dual.calcular_problema_dual(problema)
    print(f"Problema dual creado con {len(problema_dual.variables)} variables")
    
    # Analizar convergencia
    analizador_conv = AnalizadorConvergencia()
    historial_ejemplo = [1.0, 0.5, 0.25, 0.125, 0.0625]
    tasa = analizador_conv.calcular_tasa_convergencia(historial_ejemplo)
    print(f"Análisis de convergencia: {tasa}")
    
    print("\n✅ Fundamentos de optimización implementados exitosamente!")

