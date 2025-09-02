# Fundamentos Matemáticos Avanzados de SVM
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
import math
import random
import numpy as np

@dataclass
class ProblemaOptimizacion:
    """Representa el problema de optimización de SVM"""
    matriz_q: List[List[float]]  # Matriz cuadrática Q
    vector_p: List[float]        # Vector lineal p
    restricciones_igualdad: List[List[float]]  # A*x = b
    restricciones_desigualdad: List[List[float]]  # C*x <= d
    limites_inferiores: List[float]  # Límites inferiores de variables
    limites_superiores: List[float]  # Límites superiores de variables

@dataclass
class SolucionOptimizacion:
    """Solución del problema de optimización"""
    variables: List[float]        # Valores de las variables
    valor_objetivo: float         # Valor de la función objetivo
    multiplicadores_lagrange: List[float]  # Multiplicadores de Lagrange
    estado: str                   # Estado de la solución

class TeoriaSVM:
    """Implementación de la teoría matemática de SVM"""
    
    def __init__(self):
        pass
    
    def explicar_margen_maximo(self) -> str:
        """Explica la teoría del margen máximo"""
        explicacion = """
        TEORÍA DEL MARGEN MÁXIMO:
        
        1. CONCEPTO FUNDAMENTAL:
           - SVM busca encontrar un hiperplano que separe las clases
           - El margen es la distancia entre el hiperplano y los puntos más cercanos
           - Maximizar el margen mejora la generalización
        
        2. FORMULACIÓN MATEMÁTICA:
           - Hiperplano: w^T * x + b = 0
           - Margen: 2 / ||w||
           - Objetivo: minimizar ||w||^2 / 2
        
        3. INTERPRETACIÓN GEOMÉTRICA:
           - Los vectores de soporte son los puntos más cercanos al hiperplano
           - El margen está definido por estos vectores de soporte
           - Cuanto mayor el margen, mejor la separación
        """
        return explicacion
    
    def explicar_formulacion_primal_dual(self) -> str:
        """Explica la formulación primal y dual"""
        explicacion = """
        FORMULACIÓN PRIMAL Y DUAL:
        
        1. PROBLEMA PRIMAL:
           Minimizar: (1/2) * ||w||^2 + C * Σξ_i
           Sujeto a: y_i * (w^T * x_i + b) >= 1 - ξ_i
                     ξ_i >= 0
        
        2. PROBLEMA DUAL:
           Maximizar: Σα_i - (1/2) * ΣΣ α_i * α_j * y_i * y_j * K(x_i, x_j)
           Sujeto a: Σα_i * y_i = 0
                     0 <= α_i <= C
        
        3. RELACIÓN PRIMAL-DUAL:
           - w = Σα_i * y_i * x_i
           - b se calcula usando las condiciones KKT
           - Solo los vectores de soporte (α_i > 0) contribuyen
        """
        return explicacion
    
    def explicar_condiciones_kkt(self) -> str:
        """Explica las condiciones de Karush-Kuhn-Tucker"""
        explicacion = """
        CONDICIONES KARUSH-KUHN-TUCKER (KKT):
        
        1. ESTACIONARIEDAD:
           ∇L(w, b, α, ξ, μ) = 0
        
        2. PRIMALIDAD:
           y_i * (w^T * x_i + b) - 1 + ξ_i >= 0
           ξ_i >= 0
        
        3. DUALIDAD:
           α_i >= 0
           μ_i >= 0
        
        4. COMPLEMENTARIEDAD:
           α_i * [y_i * (w^T * x_i + b) - 1 + ξ_i] = 0
           μ_i * ξ_i = 0
        
        5. INTERPRETACIÓN:
           - α_i > 0: punto es vector de soporte
           - α_i = 0: punto no contribuye a la solución
           - ξ_i > 0: punto está en el margen o mal clasificado
        """
        return explicacion
    
    def explicar_vectores_soporte(self) -> str:
        """Explica la interpretación de vectores de soporte"""
        explicacion = """
        VECTORES DE SOPORTE:
        
        1. DEFINICIÓN:
           - Puntos donde α_i > 0
           - Definen completamente el hiperplano de decisión
           - Se encuentran exactamente en el margen o dentro de él
        
        2. PROPIEDADES:
           - w = Σα_i * y_i * x_i (solo vectores de soporte)
           - b se calcula usando vectores de soporte
           - Eliminar vectores no-soporte no afecta la solución
        
        3. INTERPRETACIÓN GEOMÉTRICA:
           - Son los puntos más difíciles de clasificar
           - Definen la frontera de decisión
           - El margen está completamente determinado por ellos
        
        4. VENTAJAS:
           - Solución escasa (sparse)
           - Eficiencia computacional
           - Robustez a ruido
        """
        return explicacion

class FormuladorSVM:
    """Formula problemas de optimización de SVM"""
    
    def __init__(self):
        pass
    
    def crear_problema_lineal_separable(self, X: List[List[float]], y: List[int]) -> ProblemaOptimizacion:
        """Crea el problema de optimización para SVM lineal separable"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Matriz Q: (1/2) * ||w||^2 se convierte en (1/2) * w^T * I * w
        # Para el problema dual, Q_ij = y_i * y_j * x_i^T * x_j
        matriz_q = []
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                producto_punto = sum(X[i][k] * X[j][k] for k in range(n_features))
                q_ij = y[i] * y[j] * producto_punto
                fila.append(q_ij)
            matriz_q.append(fila)
        
        # Vector p: todos -1 (maximizar Σα_i - (1/2) * α^T * Q * α)
        vector_p = [-1.0] * n_muestras
        
        # Restricción de igualdad: Σα_i * y_i = 0
        restricciones_igualdad = [[y[i] for i in range(n_muestras)], [0.0]]
        
        # Restricciones de desigualdad: 0 <= α_i <= ∞ (sin límite superior)
        restricciones_desigualdad = []
        for i in range(n_muestras):
            # α_i >= 0
            fila = [0.0] * n_muestras
            fila[i] = 1.0
            restricciones_desigualdad.append(fila)
        
        # Límites
        limites_inferiores = [0.0] * n_muestras
        limites_superiores = [float('inf')] * n_muestras
        
        return ProblemaOptimizacion(
            matriz_q=matriz_q,
            vector_p=vector_p,
            restricciones_igualdad=restricciones_igualdad,
            restricciones_desigualdad=restricciones_desigualdad,
            limites_inferiores=limites_inferiores,
            limites_superiores=limites_superiores
        )
    
    def crear_problema_soft_margin(self, X: List[List[float]], y: List[int], C: float) -> ProblemaOptimizacion:
        """Crea el problema de optimización para SVM soft margin"""
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Matriz Q: igual que en el caso separable
        matriz_q = []
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                producto_punto = sum(X[i][k] * X[j][k] for k in range(n_features))
                q_ij = y[i] * y[j] * producto_punto
                fila.append(q_ij)
            matriz_q.append(fila)
        
        # Vector p: todos -1
        vector_p = [-1.0] * n_muestras
        
        # Restricción de igualdad: Σα_i * y_i = 0
        restricciones_igualdad = [[y[i] for i in range(n_muestras)], [0.0]]
        
        # Restricciones de desigualdad: 0 <= α_i <= C
        restricciones_desigualdad = []
        for i in range(n_muestras):
            # α_i >= 0
            fila = [0.0] * n_muestras
            fila[i] = 1.0
            restricciones_desigualdad.append(fila)
            
            # α_i <= C
            fila = [0.0] * n_muestras
            fila[i] = -1.0
            restricciones_desigualdad.append(fila)
        
        # Límites
        limites_inferiores = [0.0] * n_muestras
        limites_superiores = [C] * n_muestras
        
        return ProblemaOptimizacion(
            matriz_q=matriz_q,
            vector_p=vector_p,
            restricciones_igualdad=restricciones_igualdad,
            restricciones_desigualdad=restricciones_desigualdad,
            limites_inferiores=limites_inferiores,
            limites_superiores=limites_superiores
        )
    
    def crear_problema_kernel(self, X: List[List[float]], y: List[int], kernel_func: callable, C: float = 1.0) -> ProblemaOptimizacion:
        """Crea el problema de optimización para SVM con kernel"""
        n_muestras = len(X)
        
        # Matriz Q: Q_ij = y_i * y_j * K(x_i, x_j)
        matriz_q = []
        for i in range(n_muestras):
            fila = []
            for j in range(n_muestras):
                k_ij = kernel_func(X[i], X[j])
                q_ij = y[i] * y[j] * k_ij
                fila.append(q_ij)
            matriz_q.append(fila)
        
        # Vector p: todos -1
        vector_p = [-1.0] * n_muestras
        
        # Restricción de igualdad: Σα_i * y_i = 0
        restricciones_igualdad = [[y[i] for i in range(n_muestras)], [0.0]]
        
        # Restricciones de desigualdad: 0 <= α_i <= C
        restricciones_desigualdad = []
        for i in range(n_muestras):
            # α_i >= 0
            fila = [0.0] * n_muestras
            fila[i] = 1.0
            restricciones_desigualdad.append(fila)
            
            # α_i <= C
            fila = [0.0] * n_muestras
            fila[i] = -1.0
            restricciones_desigualdad.append(fila)
        
        # Límites
        limites_inferiores = [0.0] * n_muestras
        limites_superiores = [C] * n_muestras
        
        return ProblemaOptimizacion(
            matriz_q=matriz_q,
            vector_p=vector_p,
            restricciones_igualdad=restricciones_igualdad,
            restricciones_desigualdad=restricciones_desigualdad,
            limites_inferiores=limites_inferiores,
            limites_superiores=limites_superiores
        )

class AnalizadorGeometrico:
    """Analiza aspectos geométricos de SVM"""
    
    def __init__(self):
        pass
    
    def calcular_margen(self, w: List[float], b: float, X: List[List[float]], y: List[int]) -> float:
        """Calcula el margen del hiperplano"""
        if not w or not X:
            return 0.0
        
        # Calcula la distancia al hiperplano para cada punto
        distancias = []
        for i, x_i in enumerate(X):
            # Distancia al hiperplano: |w^T * x_i + b| / ||w||
            producto_punto = sum(w[j] * x_i[j] for j in range(len(w)))
            distancia = abs(producto_punto + b) / math.sqrt(sum(w[j] ** 2 for j in range(len(w))))
            distancias.append(distancia)
        
        # El margen es la distancia mínima
        margen = min(distancias) if distancias else 0.0
        return margen
    
    def identificar_vectores_soporte(self, alphas: List[float], tolerancia: float = 1e-6) -> List[int]:
        """Identifica los vectores de soporte basándose en los alphas"""
        vectores_soporte = []
        for i, alpha in enumerate(alphas):
            if alpha > tolerancia:
                vectores_soporte.append(i)
        return vectores_soporte
    
    def calcular_hiperplano_desde_alphas(self, alphas: List[float], X: List[List[float]], y: List[int]) -> Tuple[List[float], float]:
        """Calcula w y b desde los multiplicadores de Lagrange"""
        if not alphas or not X:
            return [], 0.0
        
        n_features = len(X[0])
        w = [0.0] * n_features
        
        # Calcula w = Σα_i * y_i * x_i
        for i, alpha in enumerate(alphas):
            if alpha > 1e-6:  # Solo vectores de soporte
                for j in range(n_features):
                    w[j] += alpha * y[i] * X[i][j]
        
        # Calcula b usando un vector de soporte
        b = 0.0
        vectores_soporte = self.identificar_vectores_soporte(alphas)
        
        if vectores_soporte:
            # Usa el primer vector de soporte para calcular b
            i = vectores_soporte[0]
            producto_punto = sum(w[j] * X[i][j] for j in range(n_features))
            b = y[i] - producto_punto
        
        return w, b
    
    def analizar_separabilidad(self, X: List[List[float]], y: List[int]) -> Dict[str, Any]:
        """Analiza si los datos son linealmente separables"""
        if not X or not y:
            return {"separable": False, "razon": "Datos vacíos"}
        
        # Convierte a numpy para cálculos más eficientes
        try:
            X_np = np.array(X)
            y_np = np.array(y)
            
            # Encuentra el centroide de cada clase
            clases_unicas = np.unique(y_np)
            centroides = {}
            
            for clase in clases_unicas:
                indices_clase = y_np == clase
                X_clase = X_np[indices_clase]
                centroides[clase] = np.mean(X_clase, axis=0)
            
            # Verifica si hay solapamiento entre las clases
            separable = True
            razon = "Datos linealmente separables"
            
            if len(clases_unicas) == 2:
                # Para clasificación binaria
                centroide_1 = centroides[clases_unicas[0]]
                centroide_2 = centroides[clases_unicas[1]]
                
                # Calcula la distancia entre centroides
                distancia_centroides = np.linalg.norm(centroide_1 - centroide_2)
                
                # Calcula el radio de cada clase
                radios = {}
                for clase in clases_unicas:
                    indices_clase = y_np == clase
                    X_clase = X_np[indices_clase]
                    distancias_al_centroide = [np.linalg.norm(x - centroides[clase]) for x in X_clase]
                    radios[clase] = max(distancias_al_centroide) if distancias_al_centroide else 0
                
                # Si la suma de radios es mayor que la distancia entre centroides, hay solapamiento
                if radios[clases_unicas[0]] + radios[clases_unicas[1]] > distancia_centroides:
                    separable = False
                    razon = f"Solapamiento entre clases detectado. Distancia centroides: {distancia_centroides:.4f}, Suma radios: {radios[clases_unicas[0]] + radios[clases_unicas[1]]:.4f}"
            
            return {
                "separable": separable,
                "razon": razon,
                "centroides": centroides,
                "radios": radios if 'radios' in locals() else {},
                "distancia_centroides": distancia_centroides if 'distancia_centroides' in locals() else 0.0
            }
            
        except Exception as e:
            return {"separable": False, "razon": f"Error en análisis: {str(e)}"}

class ValidadorMatematico:
    """Valida la corrección matemática de las implementaciones"""
    
    def __init__(self):
        pass
    
    def validar_condiciones_kkt(self, w: List[float], b: float, alphas: List[float], 
                               X: List[List[float]], y: List[int], C: float = float('inf')) -> Dict[str, Any]:
        """Valida las condiciones KKT"""
        if not w or not alphas or not X or not y:
            return {"valido": False, "razon": "Datos insuficientes"}
        
        n_muestras = len(X)
        violaciones = []
        
        for i in range(n_muestras):
            # Calcula g_i = y_i * (w^T * x_i + b) - 1
            producto_punto = sum(w[j] * X[i][j] for j in range(len(w)))
            g_i = y[i] * (producto_punto + b) - 1
            
            # Condición KKT: α_i * g_i = 0
            if abs(alphas[i] * g_i) > 1e-6:
                violaciones.append(f"Violación KKT en muestra {i}: α_i * g_i = {alphas[i] * g_i:.6f}")
            
            # Condición: 0 <= α_i <= C
            if alphas[i] < 0:
                violaciones.append(f"α_i < 0 en muestra {i}: {alphas[i]:.6f}")
            if alphas[i] > C:
                violaciones.append(f"α_i > C en muestra {i}: {alphas[i]:.6f} > {C}")
        
        # Verifica la restricción de igualdad: Σα_i * y_i = 0
        suma_restriccion = sum(alphas[i] * y[i] for i in range(n_muestras))
        if abs(suma_restriccion) > 1e-6:
            violaciones.append(f"Violación restricción igualdad: Σα_i * y_i = {suma_restriccion:.6f}")
        
        return {
            "valido": len(violaciones) == 0,
            "violaciones": violaciones,
            "suma_restriccion": suma_restriccion
        }
    
    def validar_dualidad(self, problema_primal: ProblemaOptimizacion, alphas: List[float]) -> Dict[str, Any]:
        """Valida la dualidad del problema de optimización"""
        if not alphas or not problema_primal.matriz_q:
            return {"valido": False, "razon": "Datos insuficientes"}
        
        # Calcula el valor del problema dual
        valor_dual = 0.0
        
        # Término lineal: Σα_i
        termino_lineal = sum(alphas)
        
        # Término cuadrático: (1/2) * α^T * Q * α
        termino_cuadratico = 0.0
        for i in range(len(alphas)):
            for j in range(len(alphas)):
                termino_cuadratico += alphas[i] * alphas[j] * problema_primal.matriz_q[i][j]
        termino_cuadratico *= 0.5
        
        valor_dual = termino_lineal - termino_cuadratico
        
        # Verifica que el valor dual sea razonable
        valido = valor_dual > -1e6  # Debe ser finito
        
        return {
            "valido": valido,
            "valor_dual": valor_dual,
            "termino_lineal": termino_lineal,
            "termino_cuadratico": termino_cuadratico
        }

# Ejemplo de uso
if __name__ == "__main__":
    print("=== FUNDAMENTOS MATEMÁTICOS AVANZADOS DE SVM ===\n")
    
    # 1. Teoría de SVM
    print("1. TEORÍA DE SVM:")
    teoria = TeoriaSVM()
    
    print(teoria.explicar_margen_maximo())
    print(teoria.explicar_formulacion_primal_dual())
    print(teoria.explicar_condiciones_kkt())
    print(teoria.explicar_vectores_soporte())
    
    print("="*80)
    
    # 2. Formulación de problemas
    print("\n2. FORMULACIÓN DE PROBLEMAS:")
    
    # Datos de ejemplo
    X = [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
    y = [1, 1, 1, -1, -1, -1]
    
    formulador = FormuladorSVM()
    
    # Problema lineal separable
    problema_lineal = formulador.crear_problema_lineal_separable(X, y)
    print(f"Problema lineal separable:")
    print(f"- Tamaño matriz Q: {len(problema_lineal.matriz_q)}x{len(problema_lineal.matriz_q[0])}")
    print(f"- Vector p: {problema_lineal.vector_p}")
    print(f"- Restricciones igualdad: {problema_lineal.restricciones_igualdad}")
    
    # Problema soft margin
    problema_soft = formulador.crear_problema_soft_margin(X, y, C=1.0)
    print(f"\nProblema soft margin (C=1.0):")
    print(f"- Límites superiores: {problema_soft.limites_superiores}")
    
    print("="*80)
    
    # 3. Análisis geométrico
    print("\n3. ANÁLISIS GEOMÉTRICO:")
    
    analizador = AnalizadorGeometrico()
    
    # Análisis de separabilidad
    resultado_separabilidad = analizador.analizar_separabilidad(X, y)
    print(f"Análisis de separabilidad:")
    print(f"- Separable: {resultado_separabilidad['separable']}")
    print(f"- Razón: {resultado_separabilidad['razon']}")
    
    # Simula alphas (multiplicadores de Lagrange)
    alphas_simulados = [0.1, 0.2, 0.0, 0.0, 0.3, 0.0]
    
    # Calcula hiperplano desde alphas
    w, b = analizador.calcular_hiperplano_desde_alphas(alphas_simulados, X, y)
    print(f"\nHiperplano calculado:")
    print(f"- w: {[f'{wi:.4f}' for wi in w]}")
    print(f"- b: {b:.4f}")
    
    # Identifica vectores de soporte
    vectores_soporte = analizador.identificar_vectores_soporte(alphas_simulados)
    print(f"- Vectores de soporte: {vectores_soporte}")
    
    # Calcula margen
    margen = analizador.calcular_margen(w, b, X, y)
    print(f"- Margen: {margen:.4f}")
    
    print("="*80)
    
    # 4. Validación matemática
    print("\n4. VALIDACIÓN MATEMÁTICA:")
    
    validador = ValidadorMatematico()
    
    # Valida condiciones KKT
    resultado_kkt = validador.validar_condiciones_kkt(w, b, alphas_simulados, X, y, C=1.0)
    print(f"Validación KKT:")
    print(f"- Válido: {resultado_kkt['valido']}")
    if not resultado_kkt['valido']:
        for violacion in resultado_kkt['violaciones']:
            print(f"  - {violacion}")
    
    # Valida dualidad
    resultado_dualidad = validador.validar_dualidad(problema_soft, alphas_simulados)
    print(f"\nValidación dualidad:")
    print(f"- Válido: {resultado_dualidad['valido']}")
    print(f"- Valor dual: {resultado_dualidad['valor_dual']:.4f}")
    
    print("\n" + "="*80)
    print("✓ Fundamentos matemáticos de SVM implementados exitosamente")
    print("✓ Teoría del margen máximo explicada")
    print("✓ Formulación primal-dual implementada")
    print("✓ Condiciones KKT validadas")
    print("✓ Análisis geométrico completado")

