# K-Nearest Neighbors (KNN) Clasificador
# Clase 5: Algoritmos de Clasificación
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el algoritmo K-Nearest Neighbors desde cero, incluyendo:
- Cálculo de distancias (Euclidiana, Manhattan, Minkowski)
- Selección del parámetro K óptimo
- Validación cruzada para KNN
- Clasificación binaria y multiclase
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class TipoDistancia(Enum):
    """Tipos de métricas de distancia"""
    EUCLIDIANA = "euclidiana"
    MANHATTAN = "manhattan"
    MINKOWSKI = "minkowski"
    COSENO = "coseno"

@dataclass
class ResultadoKNN:
    """Resultado de clasificación KNN"""
    predicciones: List[Any]
    probabilidades: List[List[float]]
    vecinos_cercanos: List[List[Tuple[int, float, Any]]]
    accuracy: float
    tiempo_entrenamiento: float
    tiempo_prediccion: float

class CalculadorDistancias:
    """Calculador de diferentes métricas de distancia"""
    
    def __init__(self):
        """Inicializa el calculador de distancias"""
        pass
    
    def distancia_euclidiana(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia euclidiana entre dos puntos"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        suma_cuadrados = sum((a - b) ** 2 for a, b in zip(punto1, punto2))
        return math.sqrt(suma_cuadrados)
    
    def distancia_manhattan(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia Manhattan (L1) entre dos puntos"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        suma_absolutos = sum(abs(a - b) for a, b in zip(punto1, punto2))
        return suma_absolutos
    
    def distancia_minkowski(self, punto1: List[float], punto2: List[float], p: float = 2) -> float:
        """Calcula la distancia Minkowski (Lp) entre dos puntos"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        if p <= 0:
            raise ValueError("El parámetro p debe ser positivo")
        
        suma_potencias = sum(abs(a - b) ** p for a, b in zip(punto1, punto2))
        return suma_potencias ** (1/p)
    
    def distancia_coseno(self, punto1: List[float], punto2: List[float]) -> float:
        """Calcula la distancia del coseno entre dos puntos"""
        if len(punto1) != len(punto2):
            raise ValueError("Los puntos deben tener la misma dimensión")
        
        # Producto punto
        producto_punto = sum(a * b for a, b in zip(punto1, punto2))
        
        # Normas de los vectores
        norma1 = math.sqrt(sum(a ** 2 for a in punto1))
        norma2 = math.sqrt(sum(b ** 2 for b in punto2))
        
        if norma1 == 0 or norma2 == 0:
            return 1.0  # Máxima distancia si algún vector es cero
        
        # Coseno del ángulo
        coseno = producto_punto / (norma1 * norma2)
        
        # Convertir a distancia (1 - coseno)
        return 1 - coseno
    
    def calcular_distancia(self, punto1: List[float], punto2: List[float], 
                          tipo: TipoDistancia, **kwargs) -> float:
        """Calcula la distancia según el tipo especificado"""
        if tipo == TipoDistancia.EUCLIDIANA:
            return self.distancia_euclidiana(punto1, punto2)
        elif tipo == TipoDistancia.MANHATTAN:
            return self.distancia_manhattan(punto1, punto2)
        elif tipo == TipoDistancia.MINKOWSKI:
            p = kwargs.get('p', 2)
            return self.distancia_minkowski(punto1, punto2, p)
        elif tipo == TipoDistancia.COSENO:
            return self.distancia_coseno(punto1, punto2)
        else:
            raise ValueError(f"Tipo de distancia no soportado: {tipo}")

class ClasificadorKNN:
    """Clasificador K-Nearest Neighbors implementado desde cero"""
    
    def __init__(self, k: int = 3, tipo_distancia: TipoDistancia = TipoDistancia.EUCLIDIANA,
                 pesos: str = "uniforme", random_state: Optional[int] = None):
        """
        Inicializa el clasificador KNN
        
        Args:
            k: Número de vecinos más cercanos
            tipo_distancia: Tipo de métrica de distancia
            pesos: Tipo de ponderación ("uniforme" o "distancia")
            random_state: Semilla para reproducibilidad
        """
        self.k = k
        self.tipo_distancia = tipo_distancia
        self.pesos = pesos
        self.random_state = random_state
        
        # Datos de entrenamiento
        self.X_train = None
        self.y_train = None
        
        # Calculador de distancias
        self.calculador_distancias = CalculadorDistancias()
        
        # Para reproducibilidad
        if random_state is not None:
            random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List[Any]) -> 'ClasificadorKNN':
        """
        Ajusta el modelo con los datos de entrenamiento
        
        Args:
            X: Features de entrenamiento
            y: Labels de entrenamiento
            
        Returns:
            self: Instancia del modelo ajustado
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        if len(X) == 0:
            raise ValueError("Los datos de entrenamiento no pueden estar vacíos")
        
        # Almacenar datos de entrenamiento
        self.X_train = X.copy()
        self.y_train = y.copy()
        
        return self
    
    def _encontrar_vecinos_cercanos(self, punto: List[float]) -> List[Tuple[int, float, Any]]:
        """Encuentra los k vecinos más cercanos a un punto"""
        if self.X_train is None:
            raise ValueError("El modelo debe ser ajustado antes de predecir")
        
        # Calcular distancias a todos los puntos de entrenamiento
        distancias = []
        for i, (x_train, y_train) in enumerate(zip(self.X_train, self.y_train)):
            distancia = self.calculador_distancias.calcular_distancia(
                punto, x_train, self.tipo_distancia
            )
            distancias.append((i, distancia, y_train))
        
        # Ordenar por distancia (ascendente)
        distancias.sort(key=lambda x: x[1])
        
        # Retornar los k más cercanos
        return distancias[:self.k]
    
    def _calcular_probabilidades(self, vecinos: List[Tuple[int, float, Any]]) -> Dict[Any, float]:
        """Calcula las probabilidades de cada clase basándose en los vecinos"""
        conteo_clases = {}
        total_peso = 0.0
        
        for _, distancia, clase in vecinos:
            if self.pesos == "distancia":
                # Peso inversamente proporcional a la distancia
                peso = 1.0 / (distancia + 1e-8)  # Evitar división por cero
            else:
                # Peso uniforme
                peso = 1.0
            
            conteo_clases[clase] = conteo_clases.get(clase, 0.0) + peso
            total_peso += peso
        
        # Normalizar probabilidades
        probabilidades = {}
        for clase, peso in conteo_clases.items():
            probabilidades[clase] = peso / total_peso
        
        return probabilidades
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[Any, List[Any]]:
        """
        Predice la clase de nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Predicción o lista de predicciones
        """
        if self.X_train is None:
            raise ValueError("El modelo debe ser ajustado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        predicciones = []
        for punto in X:
            # Encontrar vecinos más cercanos
            vecinos = self._encontrar_vecinos_cercanos(punto)
            
            # Calcular probabilidades
            probabilidades = self._calcular_probabilidades(vecinos)
            
            # Predecir la clase con mayor probabilidad
            clase_predicha = max(probabilidades.items(), key=lambda x: x[1])[0]
            predicciones.append(clase_predicha)
        
        # Retornar predicción única si solo se predijo un punto
        return predicciones[0] if len(X) == 1 else predicciones
    
    def predecir_proba(self, X: Union[List[float], List[List[float]]]) -> Union[List[float], List[List[float]]]:
        """
        Predice las probabilidades de cada clase
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Probabilidades o lista de probabilidades
        """
        if self.X_train is None:
            raise ValueError("El modelo debe ser ajustado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        todas_probabilidades = []
        for punto in X:
            # Encontrar vecinos más cercanos
            vecinos = self._encontrar_vecinos_cercanos(punto)
            
            # Calcular probabilidades
            probabilidades = self._calcular_probabilidades(vecinos)
            
            # Obtener todas las clases únicas del entrenamiento
            clases_unicas = sorted(list(set(self.y_train)))
            
            # Crear vector de probabilidades ordenado
            prob_vector = []
            for clase in clases_unicas:
                prob_vector.append(probabilidades.get(clase, 0.0))
            
            todas_probabilidades.append(prob_vector)
        
        # Retornar probabilidades únicas si solo se predijo un punto
        return todas_probabilidades[0] if len(X) == 1 else todas_probabilidades
    
    def predecir_con_vecinos(self, X: Union[List[float], List[List[float]]]) -> Tuple[Union[Any, List[Any]], 
                                                                                    Union[List[Tuple[int, float, Any]], 
                                                                                         List[List[Tuple[int, float, Any]]]]]:
        """
        Predice la clase y retorna información de los vecinos más cercanos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Tupla con predicciones e información de vecinos
        """
        if self.X_train is None:
            raise ValueError("El modelo debe ser ajustado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        predicciones = []
        todos_vecinos = []
        
        for punto in X:
            # Encontrar vecinos más cercanos
            vecinos = self._encontrar_vecinos_cercanos(punto)
            
            # Calcular probabilidades
            probabilidades = self._calcular_probabilidades(vecinos)
            
            # Predecir la clase con mayor probabilidad
            clase_predicha = max(probabilidades.items(), key=lambda x: x[1])[0]
            predicciones.append(clase_predicha)
            todos_vecinos.append(vecinos)
        
        # Retornar predicción única si solo se predijo un punto
        if len(X) == 1:
            return predicciones[0], todos_vecinos[0]
        else:
            return predicciones, todos_vecinos

class SelectorKOptimo:
    """Selector del parámetro K óptimo usando validación cruzada"""
    
    def __init__(self, k_range: List[int] = None, cv_folds: int = 5, 
                 tipo_distancia: TipoDistancia = TipoDistancia.EUCLIDIANA,
                 random_state: Optional[int] = None):
        """
        Inicializa el selector de K óptimo
        
        Args:
            k_range: Rango de valores de K a probar
            cv_folds: Número de folds para validación cruzada
            tipo_distancia: Tipo de métrica de distancia
            random_state: Semilla para reproducibilidad
        """
        if k_range is None:
            self.k_range = list(range(1, 21))  # K de 1 a 20
        else:
            self.k_range = k_range
        
        self.cv_folds = cv_folds
        self.tipo_distancia = tipo_distancia
        self.random_state = random_state
        
        if random_state is not None:
            random.seed(random_state)
    
    def _dividir_folds(self, X: List[List[float]], y: List[Any]) -> List[Tuple[List[List[float]], List[Any], 
                                                                              List[List[float]], List[Any]]]:
        """Divide los datos en folds para validación cruzada"""
        n_samples = len(X)
        fold_size = n_samples // self.cv_folds
        
        folds = []
        indices = list(range(n_samples))
        random.shuffle(indices)
        
        for i in range(self.cv_folds):
            start_idx = i * fold_size
            end_idx = start_idx + fold_size if i < self.cv_folds - 1 else n_samples
            
            test_indices = indices[start_idx:end_idx]
            train_indices = indices[:start_idx] + indices[end_idx:]
            
            X_train = [X[j] for j in train_indices]
            y_train = [y[j] for j in train_indices]
            X_test = [X[j] for j in test_indices]
            y_test = [y[j] for j in test_indices]
            
            folds.append((X_train, y_train, X_test, y_test))
        
        return folds
    
    def seleccionar_k(self, X: List[List[float]], y: List[Any]) -> Dict[str, Any]:
        """
        Selecciona el valor óptimo de K usando validación cruzada
        
        Args:
            X: Features de entrenamiento
            y: Labels de entrenamiento
            
        Returns:
            Diccionario con resultados de la selección
        """
        if len(X) < self.cv_folds:
            raise ValueError(f"Se necesitan al menos {self.cv_folds} muestras para {self.cv_folds}-fold CV")
        
        # Dividir en folds
        folds = self._dividir_folds(X, y)
        
        # Evaluar cada valor de K
        resultados_k = {}
        
        for k in self.k_range:
            if k > len(X):
                continue  # K no puede ser mayor que el número de muestras
            
            accuracies = []
            
            for X_train, y_train, X_test, y_test in folds:
                # Entrenar modelo con este K
                modelo = ClasificadorKNN(k=k, tipo_distancia=self.tipo_distancia)
                modelo.ajustar(X_train, y_train)
                
                # Predecir y evaluar
                y_pred = modelo.predecir(X_test)
                
                # Calcular accuracy
                correctos = sum(1 for true, pred in zip(y_test, y_pred) if true == pred)
                accuracy = correctos / len(y_test)
                accuracies.append(accuracy)
            
            # Estadísticas para este K
            accuracy_promedio = sum(accuracies) / len(accuracies)
            accuracy_std = math.sqrt(sum((acc - accuracy_promedio) ** 2 for acc in accuracies) / len(accuracies))
            
            resultados_k[k] = {
                'accuracy_promedio': accuracy_promedio,
                'accuracy_std': accuracy_std,
                'accuracies_folds': accuracies
            }
        
        # Encontrar el mejor K
        mejor_k = max(resultados_k.keys(), key=lambda k: resultados_k[k]['accuracy_promedio'])
        
        return {
            'mejor_k': mejor_k,
            'resultados_por_k': resultados_k,
            'accuracy_mejor_k': resultados_k[mejor_k]['accuracy_promedio'],
            'std_mejor_k': resultados_k[mejor_k]['accuracy_std']
        }

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLASIFICADOR K-NEAREST NEIGHBORS ===\n")
    
    # 1. GENERAR DATOS DE EJEMPLO
    print("1. GENERANDO DATOS DE EJEMPLO")
    print("-" * 40)
    
    # Generar datos sintéticos para clasificación
    random.seed(42)
    X_ejemplo = []
    y_ejemplo = []
    
    # Clase A: puntos en el cuadrante superior derecho
    for _ in range(30):
        x = random.uniform(5, 10)
        y = random.uniform(5, 10)
        X_ejemplo.append([x, y])
        y_ejemplo.append("Clase_A")
    
    # Clase B: puntos en el cuadrante inferior izquierdo
    for _ in range(30):
        x = random.uniform(0, 5)
        y = random.uniform(0, 5)
        X_ejemplo.append([x, y])
        y_ejemplo.append("Clase_B")
    
    # Clase C: puntos en los otros dos cuadrantes
    for _ in range(20):
        x = random.uniform(0, 5)
        y = random.uniform(5, 10)
        X_ejemplo.append([x, y])
        y_ejemplo.append("Clase_C")
    
    for _ in range(20):
        x = random.uniform(5, 10)
        y = random.uniform(0, 5)
        X_ejemplo.append([x, y])
        y_ejemplo.append("Clase_C")
    
    print(f"Total de muestras: {len(X_ejemplo)}")
    print(f"Distribución de clases:")
    clases_unicas = list(set(y_ejemplo))
    for clase in clases_unicas:
        count = y_ejemplo.count(clase)
        print(f"  {clase}: {count} muestras")
    
    # 2. SELECCIÓN DEL K ÓPTIMO
    print(f"\n2. SELECCIÓN DEL K ÓPTIMO")
    print("-" * 40)
    
    selector = SelectorKOptimo(k_range=list(range(1, 16)), cv_folds=5, random_state=42)
    resultado_seleccion = selector.seleccionar_k(X_ejemplo, y_ejemplo)
    
    print(f"Mejor K: {resultado_seleccion['mejor_k']}")
    print(f"Accuracy con mejor K: {resultado_seleccion['accuracy_mejor_k']:.4f}")
    print(f"Desviación estándar: {resultado_seleccion['std_mejor_k']:.4f}")
    
    print(f"\nResultados por K:")
    for k in sorted(resultado_seleccion['resultados_por_k'].keys()):
        acc = resultado_seleccion['resultados_por_k'][k]['accuracy_promedio']
        std = resultado_seleccion['resultados_por_k'][k]['accuracy_std']
        print(f"  K={k:2d}: {acc:.4f} ± {std:.4f}")
    
    # 3. ENTRENAMIENTO Y PREDICCIÓN
    print(f"\n3. ENTRENAMIENTO Y PREDICCIÓN")
    print("-" * 40)
    
    # Usar el mejor K encontrado
    mejor_k = resultado_seleccion['mejor_k']
    
    # Dividir datos en train y test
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
    
    # Entrenar modelo
    modelo_knn = ClasificadorKNN(k=mejor_k, tipo_distancia=TipoDistancia.EUCLIDIANA)
    modelo_knn.ajustar(X_train, y_train)
    
    # Predecir
    y_pred = modelo_knn.predecir(X_test)
    
    # Evaluar
    correctos = sum(1 for true, pred in zip(y_test, y_pred) if true == pred)
    accuracy = correctos / len(y_test)
    
    print(f"Accuracy en test: {accuracy:.4f}")
    
    # 4. COMPARACIÓN DE MÉTRICAS DE DISTANCIA
    print(f"\n4. COMPARACIÓN DE MÉTRICAS DE DISTANCIA")
    print("-" * 50)
    
    metricas = [TipoDistancia.EUCLIDIANA, TipoDistancia.MANHATTAN, TipoDistancia.COSENO]
    
    for metrica in metricas:
        modelo = ClasificadorKNN(k=mejor_k, tipo_distancia=metrica)
        modelo.ajustar(X_train, y_train)
        
        y_pred = modelo.predecir(X_test)
        correctos = sum(1 for true, pred in zip(y_test, y_pred) if true == pred)
        accuracy = correctos / len(y_test)
        
        print(f"{metrica.value:12s}: {accuracy:.4f}")
    
    # 5. PREDICCIÓN CON PROBABILIDADES
    print(f"\n5. PREDICCIÓN CON PROBABILIDADES")
    print("-" * 40)
    
    # Predecir probabilidades para algunos puntos de test
    n_ejemplos = min(5, len(X_test))
    X_ejemplos = X_test[:n_ejemplos]
    
    probabilidades = modelo_knn.predecir_proba(X_ejemplos)
    
    print(f"Probabilidades para {n_ejemplos} puntos de test:")
    for i, (x, prob) in enumerate(zip(X_ejemplos, probabilidades)):
        print(f"  Punto {i+1}: {x}")
        for j, clase in enumerate(clases_unicas):
            print(f"    {clase}: {prob[j]:.3f}")
    
    print("\n=== KNN COMPLETADO ===")

