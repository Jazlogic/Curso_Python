"""
Clase 11: Algoritmos de Optimización Avanzados - Optimización Convexa
======================================================================

Este archivo implementa algoritmos de optimización para problemas convexos,
incluyendo métodos de punto interior, SQP, barrera y optimización semidefinida.

Autor: Curso de Machine Learning Completo
"""

import numpy as np
from typing import List, Tuple, Dict, Any, Callable
from dataclasses import dataclass
from fundamentos_optimizacion import ProblemaOptimizacion, ResultadoOptimizacion

@dataclass
class ConfiguracionPuntoInterior:
    """Configuración para métodos de punto interior."""
    mu: float = 0.1  # Parámetro de barrera
    tolerancia: float = 1e-6
    max_iteraciones: int = 100
    alpha: float = 0.5  # Factor de reducción de paso

class MetodoPuntoInterior:
    """Implementación del método de punto interior para optimización convexa."""
    
    def __init__(self, config: ConfiguracionPuntoInterior):
        self.config = config
        self.historial = {'x': [], 'f': [], 'mu': [], 'gap_dualidad': []}
    
    def optimizar(self, problema: ProblemaOptimizacion, x0: np.ndarray) -> ResultadoOptimizacion:
        """Optimizar usando método de punto interior."""
        import time
        inicio = time.time()
        
        x = x0.copy()
        mu = self.config.mu
        
        for iteracion in range(self.config.max_iteraciones):
            # Guardar estado actual
            self.historial['x'].append(x.copy())
            self.historial['f'].append(problema.funcion_objetivo(x))
            self.historial['mu'].append(mu)
            
            # Calcular función de barrera
            f_barrera = self._calcular_funcion_barrera(problema, x, mu)
            
            # Calcular gradiente y hessiano
            gradiente = self._calcular_gradiente(f_barrera, x)
            hessiano = self._calcular_hessiano(f_barrera, x)
            
            # Resolver sistema lineal para dirección de búsqueda
            try:
                direccion = np.linalg.solve(hessiano, -gradiente)
            except np.linalg.LinAlgError:
                # Si hessiano es singular, usar pseudo-inversa
                direccion = -np.linalg.pinv(hessiano) @ gradiente
            
            # Búsqueda de línea
            paso = self._busqueda_linea(problema, x, direccion, mu)
            
            # Actualizar x
            x_nuevo = x + paso * direccion
            
            # Verificar convergencia
            if np.linalg.norm(x_nuevo - x) < self.config.tolerancia:
                x = x_nuevo
                break
            
            x = x_nuevo
            
            # Reducir mu
            mu *= self.config.alpha
        
        tiempo_total = time.time() - inicio
        
        return ResultadoOptimizacion(
            optimo=x,
            valor_optimo=problema.funcion_objetivo(x),
            convergio=iteracion < self.config.max_iteraciones - 1,
            iteraciones=iteracion + 1,
            tiempo_ejecucion=tiempo_total,
            historial=self.historial
        )
    
    def _calcular_funcion_barrera(self, problema: ProblemaOptimizacion, 
                                 x: np.ndarray, mu: float) -> Callable:
        """Calcular función de barrera logarítmica."""
        def f_barrera(x_val):
            f_original = problema.funcion_objetivo(x_val)
            
            # Agregar barreras para restricciones de desigualdad
            if problema.restricciones_desigualdad:
                for restriccion in problema.restricciones_desigualdad:
                    g_val = restriccion(x_val)
                    if g_val <= 0:
                        f_original -= mu * np.log(-g_val)
                    else:
                        f_original = float('inf')
            
            return f_original
        
        return f_barrera
    
    def _calcular_gradiente(self, f: Callable, x: np.ndarray) -> np.ndarray:
        """Calcular gradiente usando diferencias finitas."""
        h = 1e-7
        gradiente = np.zeros_like(x)
        
        for i in range(len(x)):
            x_plus = x.copy()
            x_plus[i] += h
            x_minus = x.copy()
            x_minus[i] -= h
            
            f_plus = f(x_plus)
            f_minus = f(x_minus)
            
            if np.isfinite(f_plus) and np.isfinite(f_minus):
                gradiente[i] = (f_plus - f_minus) / (2 * h)
            else:
                gradiente[i] = 0
        
        return gradiente
    
    def _calcular_hessiano(self, f: Callable, x: np.ndarray) -> np.ndarray:
        """Calcular hessiano usando diferencias finitas."""
        h = 1e-5
        n = len(x)
        hessiano = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                x_pp = x.copy()
                x_pm = x.copy()
                x_mp = x.copy()
                x_mm = x.copy()
                
                x_pp[i] += h
                x_pp[j] += h
                x_pm[i] += h
                x_pm[j] -= h
                x_mp[i] -= h
                x_mp[j] += h
                x_mm[i] -= h
                x_mm[j] -= h
                
                f_pp = f(x_pp) if np.isfinite(f(x_pp)) else 0
                f_pm = f(x_pm) if np.isfinite(f(x_pm)) else 0
                f_mp = f(x_mp) if np.isfinite(f(x_mp)) else 0
                f_mm = f(x_mm) if np.isfinite(f(x_mm)) else 0
                
                hessiano[i, j] = (f_pp - f_pm - f_mp + f_mm) / (4 * h * h)
        
        # Hacer hessiano simétrico
        hessiano = (hessiano + hessiano.T) / 2
        
        # Agregar regularización para estabilidad
        hessiano += 1e-8 * np.eye(n)
        
        return hessiano
    
    def _busqueda_linea(self, problema: ProblemaOptimizacion, x: np.ndarray, 
                        direccion: np.ndarray, mu: float) -> float:
        """Búsqueda de línea para determinar paso óptimo."""
        alpha = 1.0
        rho = 0.5
        c = 0.1
        
        f_barrera = self._calcular_funcion_barrera(problema, x, mu)
        gradiente = self._calcular_gradiente(f_barrera, x)
        
        f0 = f_barrera(x)
        
        while alpha > 1e-10:
            x_nuevo = x + alpha * direccion
            
            # Verificar factibilidad
            factible = True
            if problema.restricciones_desigualdad:
                for restriccion in problema.restricciones_desigualdad:
                    if restriccion(x_nuevo) >= 0:
                        factible = False
                        break
            
            if factible:
                f_nuevo = f_barrera(x_nuevo)
                
                # Condición de Armijo
                if f_nuevo <= f0 + c * alpha * np.dot(gradiente, direccion):
                    return alpha
            
            alpha *= rho
        
        return 1e-10

class ProgramacionCuadraticaSecuencial:
    """Implementación de SQP (Sequential Quadratic Programming)."""
    
    def __init__(self, tolerancia: float = 1e-6, max_iteraciones: int = 50):
        self.tolerancia = tolerancia
        self.max_iteraciones = max_iteraciones
        self.historial = {'x': [], 'f': [], 'lagrange': []}
    
    def optimizar(self, problema: ProblemaOptimizacion, x0: np.ndarray) -> ResultadoOptimizacion:
        """Optimizar usando SQP."""
        import time
        inicio = time.time()
        
        x = x0.copy()
        lambda_val = np.zeros(len(problema.restricciones_igualdad or []) + 
                             len(problema.restricciones_desigualdad or []))
        
        for iteracion in range(self.max_iteraciones):
            # Guardar estado
            self.historial['x'].append(x.copy())
            self.historial['f'].append(problema.funcion_objetivo(x))
            self.historial['lagrange'].append(lambda_val.copy())
            
            # Resolver subproblema QP
            delta_x, lambda_nuevo = self._resolver_subproblema_qp(problema, x, lambda_val)
            
            # Actualizar variables
            x += delta_x
            lambda_val = lambda_nuevo
            
            # Verificar convergencia
            if np.linalg.norm(delta_x) < self.tolerancia:
                break
        
        tiempo_total = time.time() - inicio
        
        return ResultadoOptimizacion(
            optimo=x,
            valor_optimo=problema.funcion_objetivo(x),
            convergio=iteracion < self.max_iteraciones - 1,
            iteraciones=iteracion + 1,
            tiempo_ejecucion=tiempo_total,
            historial=self.historial
        )
    
    def _resolver_subproblema_qp(self, problema: ProblemaOptimizacion, x: np.ndarray, 
                                lambda_val: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Resolver subproblema QP en cada iteración de SQP."""
        # Implementación simplificada del subproblema QP
        # En práctica se usaría un solver QP especializado
        
        # Calcular gradiente y hessiano de la función objetivo
        gradiente = self._calcular_gradiente(problema.funcion_objetivo, x)
        hessiano = self._calcular_hessiano(problema.funcion_objetivo, x)
        
        # Calcular jacobiano de restricciones
        jacobiano_igualdad = []
        jacobiano_desigualdad = []
        
        if problema.restricciones_igualdad:
            for restriccion in problema.restricciones_igualdad:
                jac = self._calcular_gradiente(restriccion, x)
                jacobiano_igualdad.append(jac)
        
        if problema.restricciones_desigualdad:
            for restriccion in problema.restricciones_desigualdad:
                jac = self._calcular_gradiente(restriccion, x)
                jacobiano_desigualdad.append(jac)
        
        # Construir sistema KKT
        n = len(x)
        m = len(jacobiano_igualdad) + len(jacobiano_desigualdad)
        
        if m == 0:
            # Sin restricciones, resolver directamente
            delta_x = np.linalg.solve(hessiano, -gradiente)
            return delta_x, np.array([])
        
        # Sistema KKT: [H A^T; A 0] [dx; dλ] = [-g; -c]
        A = np.vstack(jacobiano_igualdad + jacobiano_desigualdad)
        c = np.array([restriccion(x) for restriccion in 
                     (problema.restricciones_igualdad or []) + 
                     (problema.restricciones_desigualdad or [])])
        
        # Construir matriz KKT
        kkt_superior = np.hstack([hessiano, A.T])
        kkt_inferior = np.hstack([A, np.zeros((m, m))])
        kkt = np.vstack([kkt_superior, kkt_inferior])
        
        # Lado derecho
        b = np.hstack([-gradiente, -c])
        
        # Resolver sistema
        try:
            solucion = np.linalg.solve(kkt, b)
            delta_x = solucion[:n]
            delta_lambda = solucion[n:]
        except np.linalg.LinAlgError:
            # Usar pseudo-inversa si el sistema es singular
            solucion = np.linalg.pinv(kkt) @ b
            delta_x = solucion[:n]
            delta_lambda = solucion[n:]
        
        return delta_x, lambda_val + delta_lambda
    
    def _calcular_gradiente(self, f: Callable, x: np.ndarray) -> np.ndarray:
        """Calcular gradiente usando diferencias finitas."""
        h = 1e-7
        gradiente = np.zeros_like(x)
        
        for i in range(len(x)):
            x_plus = x.copy()
            x_plus[i] += h
            x_minus = x.copy()
            x_minus[i] -= h
            
            f_plus = f(x_plus)
            f_minus = f(x_minus)
            
            gradiente[i] = (f_plus - f_minus) / (2 * h)
        
        return gradiente
    
    def _calcular_hessiano(self, f: Callable, x: np.ndarray) -> np.ndarray:
        """Calcular hessiano usando diferencias finitas."""
        h = 1e-5
        n = len(x)
        hessiano = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                x_pp = x.copy()
                x_pm = x.copy()
                x_mp = x.copy()
                x_mm = x.copy()
                
                x_pp[i] += h
                x_pp[j] += h
                x_pm[i] += h
                x_pm[j] -= h
                x_mp[i] -= h
                x_mp[j] += h
                x_mm[i] -= h
                x_mm[j] -= h
                
                f_pp = f(x_pp)
                f_pm = f(x_pm)
                f_mp = f(x_mp)
                f_mm = f(x_mm)
                
                hessiano[i, j] = (f_pp - f_pm - f_mp + f_mm) / (4 * h * h)
        
        # Hacer hessiano simétrico y regularizar
        hessiano = (hessiano + hessiano.T) / 2
        hessiano += 1e-8 * np.eye(n)
        
        return hessiano

class OptimizacionSemidefinida:
    """Implementación básica de optimización semidefinida."""
    
    def __init__(self, tolerancia: float = 1e-6, max_iteraciones: int = 100):
        self.tolerancia = tolerancia
        self.max_iteraciones = max_iteraciones
    
    def optimizar_sdp_basico(self, C: np.ndarray, A_list: List[np.ndarray], 
                           b: np.ndarray) -> Tuple[np.ndarray, float]:
        """Resolver problema SDP básico: min tr(CX) s.t. tr(A_i X) = b_i, X >= 0."""
        # Implementación simplificada usando método de barrera
        n = C.shape[0]
        X = np.eye(n)  # Inicialización factible
        
        for iteracion in range(self.max_iteraciones):
            # Calcular gradiente de la función objetivo
            gradiente = C.copy()
            
            # Calcular gradiente de las restricciones
            for i, A_i in enumerate(A_list):
                gradiente += lambda_val[i] * A_i
            
            # Calcular dirección de búsqueda
            # En SDP real se usaría un método más sofisticado
            direccion = -gradiente
            
            # Búsqueda de línea
            paso = self._busqueda_linea_sdp(C, A_list, b, X, direccion)
            
            # Actualizar X
            X_nuevo = X + paso * direccion
            
            # Proyectar a semidefinida positiva
            X_nuevo = self._proyectar_semidefinida_positiva(X_nuevo)
            
            # Verificar convergencia
            if np.linalg.norm(X_nuevo - X) < self.tolerancia:
                X = X_nuevo
                break
            
            X = X_nuevo
        
        valor_optimo = np.trace(C @ X)
        return X, valor_optimo
    
    def _proyectar_semidefinida_positiva(self, X: np.ndarray) -> np.ndarray:
        """Proyectar matriz a semidefinida positiva."""
        eigenvalores, eigenvectores = np.linalg.eigh(X)
        eigenvalores = np.maximum(eigenvalores, 0)  # Proyectar a >= 0
        return eigenvectores @ np.diag(eigenvalores) @ eigenvectores.T
    
    def _busqueda_linea_sdp(self, C: np.ndarray, A_list: List[np.ndarray], 
                           b: np.ndarray, X: np.ndarray, 
                           direccion: np.ndarray) -> float:
        """Búsqueda de línea para SDP."""
        alpha = 1.0
        rho = 0.5
        c = 0.1
        
        f0 = np.trace(C @ X)
        gradiente = C.copy()
        
        while alpha > 1e-10:
            X_nuevo = X + alpha * direccion
            
            # Verificar factibilidad
            factible = True
            for i, A_i in enumerate(A_list):
                if abs(np.trace(A_i @ X_nuevo) - b[i]) > 1e-6:
                    factible = False
                    break
            
            # Verificar semidefinida positiva
            eigenvalores = np.linalg.eigvalsh(X_nuevo)
            if np.any(eigenvalores < -1e-6):
                factible = False
            
            if factible:
                f_nuevo = np.trace(C @ X_nuevo)
                if f_nuevo <= f0 + c * alpha * np.trace(gradiente @ direccion):
                    return alpha
            
            alpha *= rho
        
        return 1e-10

# Ejemplo de uso
if __name__ == "__main__":
    print("=== OPTIMIZACIÓN CONVEXA ===")
    
    # Problema de ejemplo: min x^2 + y^2 s.t. x + y >= 1
    def funcion_objetivo(x):
        return x[0]**2 + x[1]**2
    
    def restriccion(x):
        return 1 - x[0] - x[1]  # g(x) <= 0
    
    problema = ProblemaOptimizacion(
        funcion_objetivo=funcion_objetivo,
        variables=['x', 'y'],
        restricciones_desigualdad=[restriccion]
    )
    
    # Método de punto interior
    config = ConfiguracionPuntoInterior()
    metodo_pi = MetodoPuntoInterior(config)
    x0 = np.array([2.0, 2.0])
    
    resultado_pi = metodo_pi.optimizar(problema, x0)
    print(f"Punto Interior - Óptimo: {resultado_pi.optimo}")
    print(f"Valor óptimo: {resultado_pi.valor_optimo:.6f}")
    print(f"Convergió: {resultado_pi.convergio}")
    
    # SQP
    sqp = ProgramacionCuadraticaSecuencial()
    resultado_sqp = sqp.optimizar(problema, x0)
    print(f"\nSQP - Óptimo: {resultado_sqp.optimo}")
    print(f"Valor óptimo: {resultado_sqp.valor_optimo:.6f}")
    
    # Optimización semidefinida
    sdp = OptimizacionSemidefinida()
    C = np.array([[1, 0], [0, 1]])
    A1 = np.array([[1, 0], [0, 0]])
    A2 = np.array([[0, 0], [0, 1]])
    A_list = [A1, A2]
    b = np.array([1, 1])
    
    X_opt, valor_opt = sdp.optimizar_sdp_basico(C, A_list, b)
    print(f"\nSDP - Valor óptimo: {valor_opt:.6f}")
    
    print("\n✅ Optimización convexa implementada exitosamente!")

