# Fundamentos Matemáticos para Machine Learning
# Clase 1: Matemáticas y Estadística para ML
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa los fundamentos matemáticos esenciales para Machine Learning.
Cada función está completamente documentada línea por línea para facilitar el aprendizaje.

Navegación:
- Anterior: [README.md](README.md)
- Siguiente: [estadistica_descriptiva.py](estadistica_descriptiva.py)
- Volver a: [Parte 1: Fundamentos](../README.md)
"""

import math
import random
from typing import List, Tuple, Optional, Callable
from dataclasses import dataclass

# =============================================================================
# 1. CLASE VECTOR - IMPLEMENTACIÓN DESDE CERO
# =============================================================================

class Vector:
    """
    Clase Vector implementada desde cero para operaciones matemáticas básicas.
    Esta clase demuestra cómo implementar operaciones vectoriales sin librerías externas.
    """
    
    def __init__(self, components: List[float]):
        """
        Constructor del vector.
        
        Args:
            components: Lista de componentes numéricos del vector
        """
        # Validar que todos los componentes sean números
        if not all(isinstance(x, (int, float)) for x in components):
            raise ValueError("Todos los componentes deben ser números")
        
        # Almacenar componentes del vector
        self.components = components.copy()  # Copia para evitar modificaciones externas
        self.dimension = len(components)    # Dimensión del vector
    
    def __str__(self) -> str:
        """Representación en string del vector"""
        return f"Vector({self.components})"
    
    def __repr__(self) -> str:
        """Representación detallada del vector"""
        return f"Vector(dimension={self.dimension}, components={self.components})"
    
    def __len__(self) -> int:
        """Retorna la dimensión del vector"""
        return self.dimension
    
    def __getitem__(self, index: int) -> float:
        """Acceso a componentes por índice"""
        return self.components[index]
    
    def __setitem__(self, index: int, value: float):
        """Modificación de componentes por índice"""
        self.components[index] = float(value)
    
    def __add__(self, other: 'Vector') -> 'Vector':
        """
        Suma de vectores elemento por elemento.
        
        Args:
            other: Otro vector de la misma dimensión
            
        Returns:
            Nuevo vector con la suma
        """
        # Verificar que ambos vectores tengan la misma dimensión
        if self.dimension != other.dimension:
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        # Sumar componente por componente
        result_components = [
            self.components[i] + other.components[i] 
            for i in range(self.dimension)
        ]
        
        return Vector(result_components)
    
    def __sub__(self, other: 'Vector') -> 'Vector':
        """
        Resta de vectores elemento por elemento.
        
        Args:
            other: Otro vector de la misma dimensión
            
        Returns:
            Nuevo vector con la resta
        """
        # Verificar que ambos vectores tengan la misma dimensión
        if self.dimension != other.dimension:
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        # Restar componente por componente
        result_components = [
            self.components[i] - other.components[i] 
            for i in range(self.dimension)
        ]
        
        return Vector(result_components)
    
    def __mul__(self, scalar: float) -> 'Vector':
        """
        Multiplicación del vector por un escalar.
        
        Args:
            scalar: Número por el cual multiplicar el vector
            
        Returns:
            Nuevo vector escalado
        """
        # Multiplicar cada componente por el escalar
        result_components = [component * scalar for component in self.components]
        return Vector(result_components)
    
    def __rmul__(self, scalar: float) -> 'Vector':
        """Multiplicación conmutativa (escalar * vector)"""
        return self * scalar
    
    def dot_product(self, other: 'Vector') -> float:
        """
        Producto punto (escalar) entre dos vectores.
        
        Args:
            other: Otro vector de la misma dimensión
            
        Returns:
            Valor escalar del producto punto
        """
        # Verificar que ambos vectores tengan la misma dimensión
        if self.dimension != other.dimension:
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        # Calcular producto punto: suma de productos componente por componente
        dot_product = sum(
            self.components[i] * other.components[i] 
            for i in range(self.dimension)
        )
        
        return dot_product
    
    def magnitude(self) -> float:
        """
        Magnitud (norma) del vector.
        
        Returns:
            Raíz cuadrada de la suma de cuadrados de componentes
        """
        # Calcular suma de cuadrados
        sum_squares = sum(component ** 2 for component in self.components)
        
        # Retornar raíz cuadrada
        return math.sqrt(sum_squares)
    
    def normalize(self) -> 'Vector':
        """
        Vector unitario (normalizado) en la dirección del vector original.
        
        Returns:
            Nuevo vector con magnitud 1
        """
        # Obtener magnitud del vector
        mag = self.magnitude()
        
        # Evitar división por cero
        if mag == 0:
            raise ValueError("No se puede normalizar un vector de magnitud cero")
        
        # Dividir cada componente por la magnitud
        normalized_components = [component / mag for component in self.components]
        return Vector(normalized_components)
    
    def angle_with(self, other: 'Vector') -> float:
        """
        Ángulo entre dos vectores en radianes.
        
        Args:
            other: Otro vector de la misma dimensión
            
        Returns:
            Ángulo en radianes
        """
        # Calcular producto punto
        dot_product = self.dot_product(other)
        
        # Calcular magnitudes
        mag1 = self.magnitude()
        mag2 = other.magnitude()
        
        # Evitar división por cero
        if mag1 == 0 or mag2 == 0:
            raise ValueError("No se puede calcular ángulo con vectores de magnitud cero")
        
        # Calcular coseno del ángulo
        cos_angle = dot_product / (mag1 * mag2)
        
        # Limitar coseno al rango [-1, 1] para evitar errores numéricos
        cos_angle = max(-1, min(1, cos_angle))
        
        # Retornar ángulo en radianes
        return math.acos(cos_angle)

# =============================================================================
# 2. CLASE MATRIZ - IMPLEMENTACIÓN DESDE CERO
# =============================================================================

class Matrix:
    """
    Clase Matrix implementada desde cero para operaciones matriciales básicas.
    Esta clase demuestra cómo implementar operaciones con matrices sin librerías externas.
    """
    
    def __init__(self, data: List[List[float]]):
        """
        Constructor de la matriz.
        
        Args:
            data: Lista de listas representando las filas de la matriz
        """
        # Validar que data no esté vacía
        if not data or not data[0]:
            raise ValueError("La matriz no puede estar vacía")
        
        # Validar que todas las filas tengan la misma longitud
        row_lengths = [len(row) for row in data]
        if len(set(row_lengths)) != 1:
            raise ValueError("Todas las filas deben tener la misma longitud")
        
        # Validar que todos los elementos sean números
        for row in data:
            if not all(isinstance(x, (int, float)) for x in row):
                raise ValueError("Todos los elementos deben ser números")
        
        # Almacenar datos de la matriz
        self.data = [row.copy() for row in data]  # Copia profunda
        self.rows = len(data)                      # Número de filas
        self.cols = len(data[0])                  # Número de columnas
    
    def __str__(self) -> str:
        """Representación en string de la matriz"""
        return f"Matrix({self.rows}x{self.cols})"
    
    def __repr__(self) -> str:
        """Representación detallada de la matriz"""
        return f"Matrix(rows={self.rows}, cols={self.cols}, data={self.data})"
    
    def __getitem__(self, key: Tuple[int, int]) -> float:
        """Acceso a elementos por posición (fila, columna)"""
        row, col = key
        return self.data[row][col]
    
    def __setitem__(self, key: Tuple[int, int], value: float):
        """Modificación de elementos por posición (fila, columna)"""
        row, col = key
        self.data[row][col] = float(value)
    
    def get_row(self, row_index: int) -> List[float]:
        """Obtiene una fila específica de la matriz"""
        if 0 <= row_index < self.rows:
            return self.data[row_index].copy()
        raise IndexError("Índice de fila fuera de rango")
    
    def get_column(self, col_index: int) -> List[float]:
        """Obtiene una columna específica de la matriz"""
        if 0 <= col_index < self.cols:
            return [self.data[row][col_index] for row in range(self.rows)]
        raise IndexError("Índice de columna fuera de rango")
    
    def transpose(self) -> 'Matrix':
        """
        Matriz transpuesta (intercambia filas y columnas).
        
        Returns:
            Nueva matriz transpuesta
        """
        # Crear nueva matriz con dimensiones intercambiadas
        transposed_data = []
        
        # Para cada columna, crear una nueva fila
        for col in range(self.cols):
            new_row = []
            for row in range(self.rows):
                new_row.append(self.data[row][col])
            transposed_data.append(new_row)
        
        return Matrix(transposed_data)
    
    def __add__(self, other: 'Matrix') -> 'Matrix':
        """
        Suma de matrices elemento por elemento.
        
        Args:
            other: Otra matriz de las mismas dimensiones
            
        Returns:
            Nueva matriz con la suma
        """
        # Verificar que ambas matrices tengan las mismas dimensiones
        if self.rows != other.rows or self.cols != other.cols:
            raise ValueError("Las matrices deben tener las mismas dimensiones")
        
        # Sumar elemento por elemento
        result_data = []
        for row in range(self.rows):
            new_row = []
            for col in range(self.cols):
                new_row.append(self.data[row][col] + other.data[row][col])
            result_data.append(new_row)
        
        return Matrix(result_data)
    
    def __mul__(self, other: 'Matrix') -> 'Matrix':
        """
        Multiplicación de matrices.
        
        Args:
            other: Otra matriz compatible para multiplicación
            
        Returns:
            Nueva matriz producto
        """
        # Verificar compatibilidad para multiplicación
        if self.cols != other.rows:
            raise ValueError(
                f"No se pueden multiplicar matrices {self.rows}x{self.cols} "
                f"y {other.rows}x{other.cols}"
            )
        
        # Crear matriz resultado
        result_data = []
        
        # Para cada fila de la primera matriz
        for row in range(self.rows):
            new_row = []
            # Para cada columna de la segunda matriz
            for col in range(other.cols):
                # Calcular producto punto entre fila y columna
                element = 0
                for k in range(self.cols):
                    element += self.data[row][k] * other.data[k][col]
                new_row.append(element)
            result_data.append(new_row)
        
        return Matrix(result_data)
    
    def determinant(self) -> float:
        """
        Determinante de la matriz (solo para matrices cuadradas).
        
        Returns:
            Valor del determinante
        """
        # Verificar que la matriz sea cuadrada
        if self.rows != self.cols:
            raise ValueError("El determinante solo está definido para matrices cuadradas")
        
        # Caso base: matriz 1x1
        if self.rows == 1:
            return self.data[0][0]
        
        # Caso base: matriz 2x2
        if self.rows == 2:
            return (self.data[0][0] * self.data[1][1] - 
                   self.data[0][1] * self.data[1][0])
        
        # Para matrices más grandes, usar expansión por cofactores
        det = 0
        for col in range(self.cols):
            # Crear submatriz eliminando primera fila y columna actual
            submatrix_data = []
            for row in range(1, self.rows):
                new_row = []
                for c in range(self.cols):
                    if c != col:
                        new_row.append(self.data[row][c])
                submatrix_data.append(new_row)
            
            submatrix = Matrix(submatrix_data)
            # Alternar signos y sumar términos
            det += ((-1) ** col) * self.data[0][col] * submatrix.determinant()
        
        return det

# =============================================================================
# 3. FUNCIONES DE CÁLCULO - IMPLEMENTACIÓN DESDE CERO
# =============================================================================

def derivative_numerical(func: Callable[[float], float], x: float, h: float = 1e-7) -> float:
    """
    Calcula la derivada numérica de una función usando diferencias finitas.
    
    Args:
        func: Función de la cual calcular la derivada
        x: Punto donde calcular la derivada
        h: Tamaño del paso para la aproximación
        
    Returns:
        Aproximación de la derivada en el punto x
    """
    # Usar fórmula de diferencias finitas centradas para mayor precisión
    derivative = (func(x + h) - func(x - h)) / (2 * h)
    return derivative

def gradient_numerical(func: Callable[[List[float]], float], 
                      point: List[float], 
                      h: float = 1e-7) -> List[float]:
    """
    Calcula el gradiente numérico de una función multivariable.
    
    Args:
        func: Función multivariable
        point: Punto donde calcular el gradiente
        h: Tamaño del paso para la aproximación
        
    Returns:
        Lista con las derivadas parciales (gradiente)
    """
    gradient = []
    dimension = len(point)
    
    # Calcular derivada parcial para cada variable
    for i in range(dimension):
        # Crear punto con incremento en la i-ésima variable
        point_plus = point.copy()
        point_plus[i] += h
        
        # Crear punto con decremento en la i-ésima variable
        point_minus = point.copy()
        point_minus[i] -= h
        
        # Calcular derivada parcial usando diferencias finitas centradas
        partial_derivative = (func(point_plus) - func(point_minus)) / (2 * h)
        gradient.append(partial_derivative)
    
    return gradient

def find_root_bisection(func: Callable[[float], float], 
                       a: float, 
                       b: float, 
                       tolerance: float = 1e-10,
                       max_iterations: int = 1000) -> float:
    """
    Encuentra una raíz de una función usando el método de bisección.
    
    Args:
        func: Función de la cual encontrar la raíz
        a: Extremo izquierdo del intervalo
        b: Extremo derecho del intervalo
        tolerance: Tolerancia para la convergencia
        max_iterations: Número máximo de iteraciones
        
    Returns:
        Aproximación de la raíz
    """
    # Verificar que la función cambie de signo en el intervalo
    if func(a) * func(b) > 0:
        raise ValueError("La función debe cambiar de signo en el intervalo [a, b]")
    
    # Iterar hasta convergencia o máximo de iteraciones
    for iteration in range(max_iterations):
        # Calcular punto medio
        c = (a + b) / 2
        
        # Evaluar función en el punto medio
        fc = func(c)
        
        # Verificar convergencia
        if abs(fc) < tolerance:
            return c
        
        # Actualizar intervalo
        if fc * func(a) < 0:
            b = c  # La raíz está en la mitad izquierda
        else:
            a = c  # La raíz está en la mitad derecha
    
    # Si no convergió, retornar la mejor aproximación
    return (a + b) / 2

# =============================================================================
# 4. FUNCIONES DE OPTIMIZACIÓN - IMPLEMENTACIÓN DESDE CERO
# =============================================================================

def gradient_descent(func: Callable[[List[float]], float],
                    gradient_func: Callable[[List[float]], List[float]],
                    initial_point: List[float],
                    learning_rate: float = 0.01,
                    max_iterations: int = 1000,
                    tolerance: float = 1e-6) -> Tuple[List[float], List[float]]:
    """
    Implementa el algoritmo de descenso de gradiente para optimización.
    
    Args:
        func: Función objetivo a minimizar
        gradient_func: Función que calcula el gradiente
        initial_point: Punto inicial para la búsqueda
        learning_rate: Tasa de aprendizaje
        max_iterations: Número máximo de iteraciones
        tolerance: Tolerancia para la convergencia
        
    Returns:
        Tupla con (punto_óptimo, historial_de_valores)
    """
    current_point = initial_point.copy()
    history = [func(current_point)]
    
    for iteration in range(max_iterations):
        # Calcular gradiente en el punto actual
        gradient = gradient_func(current_point)
        
        # Actualizar punto: x = x - learning_rate * gradient
        for i in range(len(current_point)):
            current_point[i] -= learning_rate * gradient[i]
        
        # Calcular nuevo valor de la función
        current_value = func(current_point)
        history.append(current_value)
        
        # Verificar convergencia
        if len(history) > 1 and abs(history[-1] - history[-2]) < tolerance:
            break
    
    return current_point, history

# =============================================================================
# 5. FUNCIONES DE UTILIDAD MATEMÁTICA
# =============================================================================

def euclidean_distance(point1: List[float], point2: List[float]) -> float:
    """
    Calcula la distancia euclidiana entre dos puntos.
    
    Args:
        point1: Primer punto como lista de coordenadas
        point2: Segundo punto como lista de coordenadas
        
    Returns:
        Distancia euclidiana entre los puntos
    """
    if len(point1) != len(point2):
        raise ValueError("Los puntos deben tener la misma dimensión")
    
    # Calcular suma de cuadrados de diferencias
    sum_squares = sum((point1[i] - point2[i]) ** 2 for i in range(len(point1)))
    
    # Retornar raíz cuadrada
    return math.sqrt(sum_squares)

def cosine_similarity(vector1: List[float], vector2: List[float]) -> float:
    """
    Calcula la similitud coseno entre dos vectores.
    
    Args:
        vector1: Primer vector
        vector2: Segundo vector
        
    Returns:
        Similitud coseno (valor entre -1 y 1)
    """
    if len(vector1) != len(vector2):
        raise ValueError("Los vectores deben tener la misma dimensión")
    
    # Calcular producto punto
    dot_product = sum(vector1[i] * vector2[i] for i in range(len(vector1)))
    
    # Calcular magnitudes
    mag1 = math.sqrt(sum(x ** 2 for x in vector1))
    mag2 = math.sqrt(sum(x ** 2 for x in vector2))
    
    # Evitar división por cero
    if mag1 == 0 or mag2 == 0:
        return 0
    
    # Retornar similitud coseno
    return dot_product / (mag1 * mag2)

# =============================================================================
# 6. EJEMPLOS DE USO Y DEMOSTRACIONES
# =============================================================================

def demonstrate_vector_operations():
    """Demuestra las operaciones básicas con vectores"""
    print("=== DEMOSTRACIÓN DE OPERACIONES CON VECTORES ===")
    
    # Crear vectores de ejemplo
    v1 = Vector([1, 2, 3])
    v2 = Vector([4, 5, 6])
    
    print(f"Vector 1: {v1}")
    print(f"Vector 2: {v2}")
    print(f"Dimensión de v1: {len(v1)}")
    
    # Operaciones básicas
    suma = v1 + v2
    resta = v1 - v2
    escalado = v1 * 2
    
    print(f"v1 + v2 = {suma}")
    print(f"v1 - v2 = {resta}")
    print(f"v1 * 2 = {escalado}")
    
    # Producto punto y magnitud
    dot = v1.dot_product(v2)
    mag1 = v1.magnitude()
    
    print(f"v1 · v2 = {dot}")
    print(f"|v1| = {mag1:.4f}")
    
    # Vector normalizado
    v1_norm = v1.normalize()
    print(f"v1 normalizado: {v1_norm}")
    print(f"Magnitud del normalizado: {v1_norm.magnitude():.6f}")
    
    # Ángulo entre vectores
    angle = v1.angle_with(v2)
    print(f"Ángulo entre v1 y v2: {math.degrees(angle):.2f}°")

def demonstrate_matrix_operations():
    """Demuestra las operaciones básicas con matrices"""
    print("\n=== DEMOSTRACIÓN DE OPERACIONES CON MATRICES ===")
    
    # Crear matrices de ejemplo
    m1_data = [[1, 2], [3, 4]]
    m2_data = [[5, 6], [7, 8]]
    
    m1 = Matrix(m1_data)
    m2 = Matrix(m2_data)
    
    print(f"Matriz 1: {m1}")
    print(f"Matriz 2: {m2}")
    print(f"Dimensiones de m1: {m1.rows}x{m1.cols}")
    
    # Acceso a elementos
    print(f"Elemento (0,1) de m1: {m1[0, 1]}")
    
    # Suma de matrices
    suma = m1 + m2
    print(f"m1 + m2 = {suma}")
    
    # Multiplicación de matrices
    producto = m1 * m2
    print(f"m1 * m2 = {producto}")
    
    # Transpuesta
    transpuesta = m1.transpose()
    print(f"Transpuesta de m1: {transpuesta}")
    
    # Determinante
    det = m1.determinant()
    print(f"Determinante de m1: {det}")

def demonstrate_calculus_functions():
    """Demuestra las funciones de cálculo"""
    print("\n=== DEMOSTRACIÓN DE FUNCIONES DE CÁLCULO ===")
    
    # Función de ejemplo: f(x) = x^2
    def f(x):
        return x ** 2
    
    # Derivada en x = 2
    x = 2
    derivada = derivative_numerical(f, x)
    print(f"Derivada de f(x) = x² en x = {x}: {derivada:.6f}")
    print(f"Valor exacto: 2x = {2*x}")
    
    # Función multivariable: f(x,y) = x² + y²
    def f_multivar(point):
        return point[0] ** 2 + point[1] ** 2
    
    # Gradiente en (1, 2)
    point = [1, 2]
    gradiente = gradient_numerical(f_multivar, point)
    print(f"Gradiente de f(x,y) = x² + y² en ({point[0]}, {point[1]}): {gradiente}")
    print(f"Valor exacto: [2x, 2y] = [{2*point[0]}, {2*point[1]}]")
    
    # Encontrar raíz de f(x) = x² - 4 en [0, 3]
    def f_root(x):
        return x ** 2 - 4
    
    raiz = find_root_bisection(f_root, 0, 3)
    print(f"Raíz de f(x) = x² - 4 en [0, 3]: {raiz:.6f}")
    print(f"Valor exacto: √4 = 2")

def demonstrate_optimization():
    """Demuestra las funciones de optimización"""
    print("\n=== DEMOSTRACIÓN DE OPTIMIZACIÓN ===")
    
    # Función objetivo: f(x,y) = (x-2)² + (y-3)² (mínimo en (2,3))
    def objective_function(point):
        return (point[0] - 2) ** 2 + (point[1] - 3) ** 2
    
    def objective_gradient(point):
        return [2 * (point[0] - 2), 2 * (point[1] - 3)]
    
    # Punto inicial
    initial_point = [0, 0]
    print(f"Punto inicial: {initial_point}")
    
    # Optimizar usando descenso de gradiente
    optimal_point, history = gradient_descent(
        objective_function, 
        objective_gradient, 
        initial_point,
        learning_rate=0.1,
        max_iterations=100
    )
    
    print(f"Punto óptimo encontrado: {[round(x, 6) for x in optimal_point]}")
    print(f"Valor mínimo: {objective_function(optimal_point):.6f}")
    print(f"Iteraciones realizadas: {len(history)}")
    
    # Mostrar convergencia
    print(f"Primeros 5 valores: {[round(x, 6) for x in history[:5]]}")
    print(f"Últimos 5 valores: {[round(x, 6) for x in history[-5:]]}")

# =============================================================================
# 7. FUNCIÓN PRINCIPAL
# =============================================================================

if __name__ == "__main__":
    """
    Función principal que ejecuta todas las demostraciones.
    Ejecuta este archivo para ver ejemplos de uso de todas las funciones.
    """
    print("FUNDAMENTOS MATEMÁTICOS PARA MACHINE LEARNING")
    print("=" * 50)
    print("Este archivo implementa desde cero:")
    print("- Clase Vector con operaciones básicas")
    print("- Clase Matrix con operaciones matriciales")
    print("- Funciones de cálculo numérico")
    print("- Algoritmos de optimización")
    print("- Funciones de utilidad matemática")
    print()
    
    try:
        # Ejecutar todas las demostraciones
        demonstrate_vector_operations()
        demonstrate_matrix_operations()
        demonstrate_calculus_functions()
        demonstrate_optimization()
        
        print("\n" + "=" * 50)
        print("TODAS LAS DEMOSTRACIONES COMPLETADAS EXITOSAMENTE")
        print("¡Los fundamentos matemáticos están funcionando correctamente!")
        
    except Exception as e:
        print(f"\nError durante la demostración: {e}")
        print("Revisa el código y asegúrate de que todas las funciones estén implementadas correctamente.")

# =============================================================================
# NAVEGACIÓN DEL ARCHIVO
# =============================================================================
"""
Navegación hacia otros archivos de la clase:

ANTERIOR:
- [README.md](README.md) - Descripción general de la clase

SIGUIENTE:
- [estadistica_descriptiva.py](estadistica_descriptiva.py) - Estadísticas descriptivas
- [distribuciones_probabilidad.py](distribuciones_probabilidad.py) - Distribuciones de probabilidad
- [algebra_lineal_basico.py](algebra_lineal_basico.py) - Álgebra lineal avanzado
- [ejercicios_practicos.py](ejercicios_practicos.py) - 20 ejercicios prácticos

NAVEGACIÓN PRINCIPAL:
- [Volver a Parte 1: Fundamentos](../README.md)
- [Volver al Módulo Principal](../../README.md)
"""
