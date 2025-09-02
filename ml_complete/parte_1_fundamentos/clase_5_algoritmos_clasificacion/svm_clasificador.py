# Support Vector Machine (SVM) Clasificador
# Clase 5: Algoritmos de Clasificación
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el algoritmo Support Vector Machine desde cero, incluyendo:
- SVM Lineal con margen máximo
- Kernel trick (RBF, Polinomial, Sigmoid)
- Optimización mediante gradiente descendente
- Clasificación binaria y multiclase
"""

import math
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Union, Callable
from dataclasses import dataclass
from enum import Enum

class TipoKernel(Enum):
    """Tipos de kernels para SVM"""
    LINEAL = "lineal"
    RBF = "rbf"
    POLINOMIAL = "polinomial"
    SIGMOID = "sigmoid"

@dataclass
class ResultadoSVM:
    """Resultado de clasificación SVM"""
    predicciones: List[Any]
    probabilidades: List[List[float]]
    vectores_soporte: List[int]
    alphas: List[float]
    bias: float
    accuracy: float
    tiempo_entrenamiento: float
    tiempo_prediccion: float

class KernelSVM:
    """Implementación de diferentes kernels para SVM"""
    
    def __init__(self):
        """Inicializa el kernel SVM"""
        pass
    
    def kernel_lineal(self, x1: List[float], x2: List[float]) -> float:
        """Kernel lineal (producto punto)"""
        return sum(a * b for a, b in zip(x1, x2))
    
    def kernel_rbf(self, x1: List[float], x2: List[float], gamma: float = 1.0) -> float:
        """Kernel RBF (Radial Basis Function)"""
        # Calcular distancia euclidiana al cuadrado
        distancia_sq = sum((a - b) ** 2 for a, b in zip(x1, x2))
        return math.exp(-gamma * distancia_sq)
    
    def kernel_polinomial(self, x1: List[float], x2: List[float], grado: int = 2, 
                         coef0: float = 1.0) -> float:
        """Kernel polinomial"""
        producto_punto = sum(a * b for a, b in zip(x1, x2))
        return (producto_punto + coef0) ** grado
    
    def kernel_sigmoid(self, x1: List[float], x2: List[float], gamma: float = 1.0, 
                      coef0: float = 0.0) -> float:
        """Kernel sigmoid"""
        producto_punto = sum(a * b for a, b in zip(x1, x2))
        return math.tanh(gamma * producto_punto + coef0)
    
    def calcular_kernel(self, x1: List[float], x2: List[float], tipo: TipoKernel, 
                       **kwargs) -> float:
        """Calcula el kernel según el tipo especificado"""
        if tipo == TipoKernel.LINEAL:
            return self.kernel_lineal(x1, x2)
        elif tipo == TipoKernel.RBF:
            gamma = kwargs.get('gamma', 1.0)
            return self.kernel_rbf(x1, x2, gamma)
        elif tipo == TipoKernel.POLINOMIAL:
            grado = kwargs.get('grado', 2)
            coef0 = kwargs.get('coef0', 1.0)
            return self.kernel_polinomial(x1, x2, grado, coef0)
        elif tipo == TipoKernel.SIGMOID:
            gamma = kwargs.get('gamma', 1.0)
            coef0 = kwargs.get('coef0', 0.0)
            return self.kernel_sigmoid(x1, x2, gamma, coef0)
        else:
            raise ValueError(f"Tipo de kernel no soportado: {tipo}")

class ClasificadorSVM:
    """Clasificador Support Vector Machine implementado desde cero"""
    
    def __init__(self, C: float = 1.0, tipo_kernel: TipoKernel = TipoKernel.LINEAL,
                 max_iter: int = 1000, tolerance: float = 1e-6, 
                 random_state: Optional[int] = None, **kernel_params):
        """
        Inicializa el clasificador SVM
        
        Args:
            C: Parámetro de regularización (trade-off entre margen y error)
            tipo_kernel: Tipo de kernel a usar
            max_iter: Número máximo de iteraciones
            tolerance: Tolerancia para convergencia
            random_state: Semilla para reproducibilidad
            **kernel_params: Parámetros adicionales del kernel
        """
        self.C = C
        self.tipo_kernel = tipo_kernel
        self.max_iter = max_iter
        self.tolerance = tolerance
        self.random_state = random_state
        self.kernel_params = kernel_params
        
        # Datos de entrenamiento
        self.X_train = None
        self.y_train = None
        
        # Parámetros del modelo
        self.alphas = None
        self.bias = 0.0
        self.vectores_soporte = []
        
        # Kernel
        self.kernel = KernelSVM()
        
        # Para reproducibilidad
        if random_state is not None:
            random.seed(random_state)
    
    def _convertir_labels(self, y: List[Any]) -> List[int]:
        """Convierte labels a formato binario (-1, 1)"""
        labels_unicos = list(set(y))
        if len(labels_unicos) != 2:
            raise ValueError("SVM solo soporta clasificación binaria")
        
        # Mapear a -1 y 1
        label_a_valor = {labels_unicos[0]: -1, labels_unicos[1]: 1}
        return [label_a_valor[label] for label in y]
    
    def _calcular_matriz_kernel(self, X: List[List[float]]) -> List[List[float]]:
        """Calcula la matriz de kernel para todos los pares de puntos"""
        n_samples = len(X)
        matriz_kernel = [[0.0 for _ in range(n_samples)] for _ in range(n_samples)]
        
        for i in range(n_samples):
            for j in range(n_samples):
                matriz_kernel[i][j] = self.kernel.calcular_kernel(
                    X[i], X[j], self.tipo_kernel, **self.kernel_params
                )
        
        return matriz_kernel
    
    def _calcular_funcion_decision(self, x: List[float]) -> float:
        """Calcula la función de decisión para un punto"""
        if self.alphas is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        suma = 0.0
        for i, alpha in enumerate(self.alphas):
            if alpha > self.tolerance:  # Solo vectores soporte
                kernel_val = self.kernel.calcular_kernel(
                    x, self.X_train[i], self.tipo_kernel, **self.kernel_params
                )
                suma += alpha * self.y_train[i] * kernel_val
        
        return suma + self.bias
    
    def ajustar(self, X: List[List[float]], y: List[Any]) -> 'ClasificadorSVM':
        """
        Entrena el modelo SVM usando SMO simplificado
        
        Args:
            X: Features de entrenamiento
            y: Labels de entrenamiento
            
        Returns:
            self: Instancia del modelo entrenado
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        if len(X) == 0:
            raise ValueError("Los datos de entrenamiento no pueden estar vacíos")
        
        # Almacenar datos de entrenamiento
        self.X_train = X.copy()
        self.y_train = self._convertir_labels(y)
        
        n_samples = len(X)
        
        # Inicializar alphas
        self.alphas = [0.0] * n_samples
        
        # Calcular matriz de kernel
        matriz_kernel = self._calcular_matriz_kernel(X)
        
        # Algoritmo SMO simplificado
        self._entrenar_smo_simplificado(matriz_kernel)
        
        # Identificar vectores soporte
        self.vectores_soporte = [i for i, alpha in enumerate(self.alphas) if alpha > self.tolerance]
        
        # Calcular bias
        self._calcular_bias(matriz_kernel)
        
        return self
    
    def _entrenar_smo_simplificado(self, matriz_kernel: List[List[float]]):
        """Entrenamiento usando SMO simplificado"""
        n_samples = len(self.X_train)
        
        for iteracion in range(self.max_iter):
            alpha_changed = False
            
            for i in range(n_samples):
                # Calcular error para el punto i
                Ei = self._calcular_error(i, matriz_kernel)
                
                # Verificar condiciones de KKT
                if self._verificar_condiciones_kkt(i, Ei):
                    continue
                
                # Seleccionar segundo alpha aleatoriamente
                j = random.randint(0, n_samples - 1)
                while j == i:
                    j = random.randint(0, n_samples - 1)
                
                # Calcular error para el punto j
                Ej = self._calcular_error(j, matriz_kernel)
                
                # Calcular límites para alpha_j
                L, H = self._calcular_limites_alpha(i, j)
                
                if L == H:
                    continue
                
                # Calcular eta (segunda derivada)
                eta = 2 * matriz_kernel[i][j] - matriz_kernel[i][i] - matriz_kernel[j][j]
                
                if eta >= 0:
                    continue
                
                # Calcular nuevo alpha_j
                alpha_j_old = self.alphas[j]
                self.alphas[j] = alpha_j_old - self.y_train[j] * (Ei - Ej) / eta
                
                # Aplicar límites
                self.alphas[j] = max(L, min(H, self.alphas[j]))
                
                # Verificar cambio significativo
                if abs(self.alphas[j] - alpha_j_old) < self.tolerance:
                    continue
                
                # Calcular nuevo alpha_i
                alpha_i_old = self.alphas[i]
                self.alphas[i] = alpha_i_old + self.y_train[i] * self.y_train[j] * (alpha_j_old - self.alphas[j])
                
                # Aplicar límites para alpha_i
                self.alphas[i] = max(0, min(self.C, self.alphas[i]))
                
                alpha_changed = True
            
            # Verificar convergencia
            if not alpha_changed:
                break
    
    def _calcular_error(self, i: int, matriz_kernel: List[List[float]]) -> float:
        """Calcula el error para un punto específico"""
        suma = 0.0
        for j, alpha in enumerate(self.alphas):
            if alpha > self.tolerance:
                suma += alpha * self.y_train[j] * matriz_kernel[i][j]
        
        return suma + self.bias - self.y_train[i]
    
    def _verificar_condiciones_kkt(self, i: int, Ei: float) -> bool:
        """Verifica las condiciones de Karush-Kuhn-Tucker"""
        yi = self.y_train[i]
        alpha_i = self.alphas[i]
        ri = yi * Ei
        
        # Condiciones KKT
        if (ri < -self.tolerance and alpha_i < self.C) or (ri > self.tolerance and alpha_i > 0):
            return False
        
        return True
    
    def _calcular_limites_alpha(self, i: int, j: int) -> Tuple[float, float]:
        """Calcula los límites para alpha_j"""
        yi, yj = self.y_train[i], self.y_train[j]
        alpha_i, alpha_j = self.alphas[i], self.alphas[j]
        
        if yi != yj:
            L = max(0, alpha_j - alpha_i)
            H = min(self.C, self.C + alpha_j - alpha_i)
        else:
            L = max(0, alpha_i + alpha_j - self.C)
            H = min(self.C, alpha_i + alpha_j)
        
        return L, H
    
    def _calcular_bias(self, matriz_kernel: List[List[float]]):
        """Calcula el bias del modelo"""
        if not self.vectores_soporte:
            return
        
        # Calcular bias usando vectores soporte
        bias_sum = 0.0
        n_soporte = 0
        
        for i in self.vectores_soporte:
            Ei = self._calcular_error(i, matriz_kernel)
            bias_sum += Ei
            n_soporte += 1
        
        if n_soporte > 0:
            self.bias = bias_sum / n_soporte
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[Any, List[Any]]:
        """
        Predice la clase de nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Predicción o lista de predicciones
        """
        if self.alphas is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        predicciones = []
        for punto in X:
            # Calcular función de decisión
            decision = self._calcular_funcion_decision(punto)
            
            # Convertir a clase
            if decision > 0:
                predicciones.append(1)
            else:
                predicciones.append(-1)
        
        # Convertir de vuelta a labels originales
        labels_originales = list(set(self.y_train))
        if len(labels_originales) == 2:
            label_a_original = {-1: labels_originales[0], 1: labels_originales[1]}
            predicciones = [label_a_original[pred] for pred in predicciones]
        
        # Retornar predicción única si solo se predijo un punto
        return predicciones[0] if len(X) == 1 else predicciones
    
    def predecir_proba(self, X: Union[List[float], List[List[float]]]) -> Union[List[float], List[List[float]]]:
        """
        Predice las probabilidades de cada clase (aproximación)
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Probabilidades o lista de probabilidades
        """
        if self.alphas is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        todas_probabilidades = []
        for punto in X:
            # Calcular función de decisión
            decision = self._calcular_funcion_decision(punto)
            
            # Convertir a probabilidades usando sigmoid
            prob_positiva = 1.0 / (1.0 + math.exp(-decision))
            prob_negativa = 1.0 - prob_positiva
            
            todas_probabilidades.append([prob_negativa, prob_positiva])
        
        # Retornar probabilidades únicas si solo se predijo un punto
        return todas_probabilidades[0] if len(X) == 1 else todas_probabilidades
    
    def obtener_vectores_soporte(self) -> List[int]:
        """Retorna los índices de los vectores soporte"""
        return self.vectores_soporte.copy()
    
    def obtener_margen(self) -> float:
        """Calcula el margen del hiperplano"""
        if not self.vectores_soporte:
            return 0.0
        
        # Calcular margen usando vectores soporte
        margen_sum = 0.0
        n_soporte = 0
        
        for i in self.vectores_soporte:
            # Calcular distancia al hiperplano
            decision = self._calcular_funcion_decision(self.X_train[i])
            margen_sum += abs(decision)
            n_soporte += 1
        
        if n_soporte > 0:
            return margen_sum / n_soporte
        
        return 0.0

class SVMKernelRBF(ClasificadorSVM):
    """SVM con kernel RBF optimizado"""
    
    def __init__(self, C: float = 1.0, gamma: float = 1.0, max_iter: int = 1000, 
                 tolerance: float = 1e-6, random_state: Optional[int] = None):
        """Inicializa SVM con kernel RBF"""
        super().__init__(C=C, tipo_kernel=TipoKernel.RBF, max_iter=max_iter, 
                        tolerance=tolerance, random_state=random_state, gamma=gamma)

class SVMKernelPolinomial(ClasificadorSVM):
    """SVM con kernel polinomial optimizado"""
    
    def __init__(self, C: float = 1.0, grado: int = 2, coef0: float = 1.0, 
                 max_iter: int = 1000, tolerance: float = 1e-6, random_state: Optional[int] = None):
        """Inicializa SVM con kernel polinomial"""
        super().__init__(C=C, tipo_kernel=TipoKernel.POLINOMIAL, max_iter=max_iter, 
                        tolerance=tolerance, random_state=random_state, 
                        grado=grado, coef0=coef0)

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLASIFICADOR SUPPORT VECTOR MACHINE ===\n")
    
    # 1. GENERAR DATOS DE EJEMPLO
    print("1. GENERANDO DATOS DE EJEMPLO")
    print("-" * 40)
    
    # Generar datos sintéticos para clasificación
    random.seed(42)
    X_ejemplo = []
    y_ejemplo = []
    
    # Clase A: puntos en el círculo interior
    for _ in range(50):
        r = random.uniform(0, 2)
        theta = random.uniform(0, 2 * math.pi)
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        X_ejemplo.append([x, y])
        y_ejemplo.append("Clase_A")
    
    # Clase B: puntos en el anillo exterior
    for _ in range(50):
        r = random.uniform(3, 5)
        theta = random.uniform(0, 2 * math.pi)
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        X_ejemplo.append([x, y])
        y_ejemplo.append("Clase_B")
    
    print(f"Total de muestras: {len(X_ejemplo)}")
    print(f"Distribución de clases:")
    clases_unicas = list(set(y_ejemplo))
    for clase in clases_unicas:
        count = y_ejemplo.count(clase)
        print(f"  {clase}: {count} muestras")
    
    # 2. DIVIDIR DATOS EN TRAIN Y TEST
    print(f"\n2. DIVIDIENDO DATOS EN TRAIN Y TEST")
    print("-" * 40)
    
    n_test = len(X_ejemplo) // 5
    indices = list(range(len(X_ejemplo)))
    random.shuffle(indices)
    
    test_indices = indices[:n_test]
    train_indices = indices[n_test:]
    
    X_train = [X_ejemplo[i] for i in train_indices]
    y_train = [y_ejemplo[i] for i in train_indices]
    X_test = [X_ejemplo[i] for i in test_indices]
    y_test = [y_ejemplo[i] for i in test_indices]
    
    print(f"Tamaño de entrenamiento: {len(X_train)}")
    print(f"Tamaño de test: {len(X_test)}")
    
    # 3. ENTRENAR SVM LINEAL
    print(f"\n3. ENTRENANDO SVM LINEAL")
    print("-" * 40)
    
    svm_lineal = ClasificadorSVM(C=1.0, tipo_kernel=TipoKernel.LINEAL, max_iter=1000)
    
    tiempo_inicio = time.time()
    svm_lineal.ajustar(X_train, y_train)
    tiempo_entrenamiento = time.time() - tiempo_inicio
    
    print(f"Tiempo de entrenamiento: {tiempo_entrenamiento:.4f} segundos")
    print(f"Vectores soporte encontrados: {len(svm_lineal.obtener_vectores_soporte())}")
    print(f"Margen del hiperplano: {svm_lineal.obtener_margen():.4f}")
    
    # 4. ENTRENAR SVM CON KERNEL RBF
    print(f"\n4. ENTRENANDO SVM CON KERNEL RBF")
    print("-" * 40)
    
    svm_rbf = SVMKernelRBF(C=1.0, gamma=0.5, max_iter=1000)
    
    tiempo_inicio = time.time()
    svm_rbf.ajustar(X_train, y_train)
    tiempo_entrenamiento_rbf = time.time() - tiempo_inicio
    
    print(f"Tiempo de entrenamiento: {tiempo_entrenamiento_rbf:.4f} segundos")
    print(f"Vectores soporte encontrados: {len(svm_rbf.obtener_vectores_soporte())}")
    
    # 5. COMPARAR RENDIMIENTO
    print(f"\n5. COMPARANDO RENDIMIENTO")
    print("-" * 40)
    
    # SVM Lineal
    y_pred_lineal = svm_lineal.predecir(X_test)
    correctos_lineal = sum(1 for true, pred in zip(y_test, y_pred_lineal) if true == pred)
    accuracy_lineal = correctos_lineal / len(y_test)
    
    # SVM RBF
    y_pred_rbf = svm_rbf.predecir(X_test)
    correctos_rbf = sum(1 for true, pred in zip(y_test, y_pred_rbf) if true == pred)
    accuracy_rbf = correctos_rbf / len(y_test)
    
    print(f"SVM Lineal:     {accuracy_lineal:.4f}")
    print(f"SVM RBF:        {accuracy_rbf:.4f}")
    
    # 6. PREDICCIÓN CON PROBABILIDADES
    print(f"\n6. PREDICCIÓN CON PROBABILIDADES")
    print("-" * 40)
    
    # Predecir probabilidades para algunos puntos de test
    n_ejemplos = min(5, len(X_test))
    X_ejemplos = X_test[:n_ejemplos]
    
    probabilidades_rbf = svm_rbf.predecir_proba(X_ejemplos)
    
    print(f"Probabilidades SVM RBF para {n_ejemplos} puntos de test:")
    for i, (x, prob) in enumerate(zip(X_ejemplos, probabilidades_rbf)):
        print(f"  Punto {i+1}: {x}")
        print(f"    Clase A: {prob[0]:.3f}")
        print(f"    Clase B: {prob[1]:.3f}")
    
    # 7. ANÁLISIS DE VECTORES SOPORTE
    print(f"\n7. ANÁLISIS DE VECTORES SOPORTE")
    print("-" * 40)
    
    vectores_soporte = svm_rbf.obtener_vectores_soporte()
    print(f"Número de vectores soporte: {len(vectores_soporte)}")
    print(f"Porcentaje de vectores soporte: {len(vectores_soporte)/len(X_train)*100:.1f}%")
    
    # Mostrar algunos vectores soporte
    if vectores_soporte:
        print(f"Primeros 5 vectores soporte:")
        for i, idx in enumerate(vectores_soporte[:5]):
            print(f"  V.S. {i+1}: {X_train[idx]} -> {y_train[idx]}")
    
    print("\n=== SVM COMPLETADO ===")

