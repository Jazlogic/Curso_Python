# Árbol de Decisión Clasificador
# Clase 5: Algoritmos de Clasificación
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el algoritmo de Árbol de Decisión desde cero, incluyendo:
- Construcción de árboles de decisión
- Criterios de división (Gini, Entropía, Error)
- Poda de árboles para evitar overfitting
- Visualización e interpretación
- Clasificación binaria y multiclase
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum

class CriterioDivision(Enum):
    """Criterios de división para árboles de decisión"""
    GINI = "gini"
    ENTROPIA = "entropia"
    ERROR = "error"

@dataclass
class NodoArbol:
    """Nodo de un árbol de decisión"""
    es_hoja: bool
    clase_predominante: Any
    feature_divisor: Optional[int]
    umbral_divisor: Optional[float]
    hijo_izquierdo: Optional['NodoArbol']
    hijo_derecho: Optional['NodoArbol']
    profundidad: int
    n_muestras: int
    distribucion_clases: Dict[Any, int]

@dataclass
class ResultadoArbol:
    """Resultado de clasificación del árbol"""
    predicciones: List[Any]
    probabilidades: List[List[float]]
    profundidad_maxima: int
    n_nodos: int
    n_hojas: int
    accuracy: float
    tiempo_entrenamiento: float
    tiempo_prediccion: float

class CalculadorImpureza:
    """Calculador de diferentes medidas de impureza"""
    
    def __init__(self):
        """Inicializa el calculador de impureza"""
        pass
    
    def calcular_gini(self, distribucion: Dict[Any, int]) -> float:
        """Calcula el índice de Gini"""
        total = sum(distribucion.values())
        if total == 0:
            return 0.0
        
        gini = 1.0
        for count in distribucion.values():
            prob = count / total
            gini -= prob ** 2
        
        return gini
    
    def calcular_entropia(self, distribucion: Dict[Any, int]) -> float:
        """Calcula la entropía"""
        total = sum(distribucion.values())
        if total == 0:
            return 0.0
        
        entropia = 0.0
        for count in distribucion.values():
            if count > 0:
                prob = count / total
                entropia -= prob * math.log2(prob)
        
        return entropia
    
    def calcular_error(self, distribucion: Dict[Any, int]) -> float:
        """Calcula el error de clasificación"""
        total = sum(distribucion.values())
        if total == 0:
            return 0.0
        
        # Error = 1 - probabilidad de la clase más frecuente
        max_count = max(distribucion.values())
        return 1.0 - (max_count / total)
    
    def calcular_impureza(self, distribucion: Dict[Any, int], criterio: CriterioDivision) -> float:
        """Calcula la impureza según el criterio especificado"""
        if criterio == CriterioDivision.GINI:
            return self.calcular_gini(distribucion)
        elif criterio == CriterioDivision.ENTROPIA:
            return self.calcular_entropia(distribucion)
        elif criterio == CriterioDivision.ERROR:
            return self.calcular_error(distribucion)
        else:
            raise ValueError(f"Criterio de división no soportado: {criterio}")

class ClasificadorArbolDecision:
    """Clasificador de Árbol de Decisión implementado desde cero"""
    
    def __init__(self, criterio: CriterioDivision = CriterioDivision.GINI, 
                 max_profundidad: Optional[int] = None, min_muestras_division: int = 2,
                 min_muestras_hoja: int = 1, random_state: Optional[int] = None):
        """
        Inicializa el clasificador de árbol de decisión
        
        Args:
            criterio: Criterio de división (Gini, Entropía, Error)
            max_profundidad: Profundidad máxima del árbol
            min_muestras_division: Mínimo número de muestras para dividir un nodo
            min_muestras_hoja: Mínimo número de muestras en una hoja
            random_state: Semilla para reproducibilidad
        """
        self.criterio = criterio
        self.max_profundidad = max_profundidad
        self.min_muestras_division = min_muestras_division
        self.min_muestras_hoja = min_muestras_hoja
        self.random_state = random_state
        
        # Raíz del árbol
        self.raiz = None
        
        # Calculador de impureza
        self.calculador_impureza = CalculadorImpureza()
        
        # Para reproducibilidad
        if random_state is not None:
            random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List[Any]) -> 'ClasificadorArbolDecision':
        """
        Entrena el modelo de árbol de decisión
        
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
        
        # Construir el árbol
        self.raiz = self._construir_arbol(X, y, profundidad=0)
        
        return self
    
    def _construir_arbol(self, X: List[List[float]], y: List[Any], profundidad: int) -> NodoArbol:
        """Construye recursivamente el árbol de decisión"""
        n_muestras = len(X)
        
        # Calcular distribución de clases
        distribucion = {}
        for label in y:
            distribucion[label] = distribucion.get(label, 0) + 1
        
        # Determinar clase predominante
        clase_predominante = max(distribucion.items(), key=lambda x: x[1])[0]
        
        # Condiciones de parada
        if (self.max_profundidad is not None and profundidad >= self.max_profundidad or
            n_muestras < self.min_muestras_division or
            len(distribucion) == 1):
            
            return NodoArbol(
                es_hoja=True,
                clase_predominante=clase_predominante,
                feature_divisor=None,
                umbral_divisor=None,
                hijo_izquierdo=None,
                hijo_derecho=None,
                profundidad=profundidad,
                n_muestras=n_muestras,
                distribucion_clases=distribucion
            )
        
        # Buscar la mejor división
        mejor_division = self._encontrar_mejor_division(X, y)
        
        if mejor_division is None:
            # No se puede dividir
            return NodoArbol(
                es_hoja=True,
                clase_predominante=clase_predominante,
                feature_divisor=None,
                umbral_divisor=None,
                hijo_izquierdo=None,
                hijo_derecho=None,
                profundidad=profundidad,
                n_muestras=n_muestras,
                distribucion_clases=distribucion
            )
        
        feature_divisor, umbral_divisor = mejor_division
        
        # Dividir los datos
        X_izquierda, y_izquierda, X_derecha, y_derecha = self._dividir_datos(
            X, y, feature_divisor, umbral_divisor
        )
        
        # Verificar que ambas divisiones tengan suficientes muestras
        if (len(X_izquierda) < self.min_muestras_hoja or 
            len(X_derecha) < self.min_muestras_hoja):
            
            return NodoArbol(
                es_hoja=True,
                clase_predominante=clase_predominante,
                feature_divisor=None,
                umbral_divisor=None,
                hijo_izquierdo=None,
                hijo_derecho=None,
                profundidad=profundidad,
                n_muestras=n_muestras,
                distribucion_clases=distribucion
            )
        
        # Construir nodos hijos recursivamente
        hijo_izquierdo = self._construir_arbol(X_izquierda, y_izquierda, profundidad + 1)
        hijo_derecho = self._construir_arbol(X_derecha, y_derecha, profundidad + 1)
        
        return NodoArbol(
            es_hoja=False,
            clase_predominante=clase_predominante,
            feature_divisor=feature_divisor,
            umbral_divisor=umbral_divisor,
            hijo_izquierdo=hijo_izquierdo,
            hijo_derecho=hijo_derecho,
            profundidad=profundidad,
            n_muestras=n_muestras,
            distribucion_clases=distribucion
        )
    
    def _encontrar_mejor_division(self, X: List[List[float]], y: List[Any]) -> Optional[Tuple[int, float]]:
        """Encuentra la mejor división para un nodo"""
        n_features = len(X[0]) if X else 0
        n_muestras = len(X)
        
        mejor_ganancia = -float('inf')
        mejor_division = None
        
        # Probar diferentes features y umbrales
        for feature in range(n_features):
            # Obtener valores únicos de la feature
            valores_feature = [x[feature] for x in X]
            valores_unicos = sorted(list(set(valores_feature)))
            
            # Probar diferentes umbrales
            for i in range(len(valores_unicos) - 1):
                umbral = (valores_unicos[i] + valores_unicos[i + 1]) / 2
                
                # Dividir datos
                X_izquierda, y_izquierda, X_derecha, y_derecha = self._dividir_datos(
                    X, y, feature, umbral
                )
                
                # Calcular ganancia de información
                ganancia = self._calcular_ganancia_informacion(y, y_izquierda, y_derecha)
                
                if ganancia > mejor_ganancia:
                    mejor_ganancia = ganancia
                    mejor_division = (feature, umbral)
        
        return mejor_division
    
    def _dividir_datos(self, X: List[List[float]], y: List[Any], 
                       feature: int, umbral: float) -> Tuple[List[List[float]], List[Any], 
                                                           List[List[float]], List[Any]]:
        """Divide los datos según una feature y umbral"""
        X_izquierda, y_izquierda = [], []
        X_derecha, y_derecha = [], []
        
        for i, x in enumerate(X):
            if x[feature] <= umbral:
                X_izquierda.append(x)
                y_izquierda.append(y[i])
            else:
                X_derecha.append(x)
                y_derecha.append(y[i])
        
        return X_izquierda, y_izquierda, X_derecha, y_derecha
    
    def _calcular_ganancia_informacion(self, y_padre: List[Any], y_izquierda: List[Any], 
                                      y_derecha: List[Any]) -> float:
        """Calcula la ganancia de información de una división"""
        # Impureza del nodo padre
        distribucion_padre = {}
        for label in y_padre:
            distribucion_padre[label] = distribucion_padre.get(label, 0) + 1
        
        impureza_padre = self.calculador_impureza.calcular_impureza(
            distribucion_padre, self.criterio
        )
        
        # Impureza de los nodos hijos
        distribucion_izquierda = {}
        for label in y_izquierda:
            distribucion_izquierda[label] = distribucion_izquierda.get(label, 0) + 1
        
        distribucion_derecha = {}
        for label in y_derecha:
            distribucion_derecha[label] = distribucion_derecha.get(label, 0) + 1
        
        impureza_izquierda = self.calculador_impureza.calcular_impureza(
            distribucion_izquierda, self.criterio
        )
        impureza_derecha = self.calculador_impureza.calcular_impureza(
            distribucion_derecha, self.criterio
        )
        
        # Calcular ganancia
        n_total = len(y_padre)
        n_izquierda = len(y_izquierda)
        n_derecha = len(y_derecha)
        
        ganancia = impureza_padre - (
            (n_izquierda / n_total) * impureza_izquierda +
            (n_derecha / n_total) * impureza_derecha
        )
        
        return ganancia
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[Any, List[Any]]:
        """
        Predice la clase de nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Predicción o lista de predicciones
        """
        if self.raiz is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        predicciones = []
        for punto in X:
            prediccion = self._predecir_punto(punto, self.raiz)
            predicciones.append(prediccion)
        
        # Retornar predicción única si solo se predijo un punto
        return predicciones[0] if len(X) == 1 else predicciones
    
    def _predecir_punto(self, punto: List[float], nodo: NodoArbol) -> Any:
        """Predice la clase de un punto específico"""
        if nodo.es_hoja:
            return nodo.clase_predominante
        
        # Navegar por el árbol
        if punto[nodo.feature_divisor] <= nodo.umbral_divisor:
            return self._predecir_punto(punto, nodo.hijo_izquierdo)
        else:
            return self._predecir_punto(punto, nodo.hijo_derecho)
    
    def predecir_proba(self, X: Union[List[float], List[List[float]]]) -> Union[List[float], List[List[float]]]:
        """
        Predice las probabilidades de cada clase
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Probabilidades o lista de probabilidades
        """
        if self.raiz is None:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        todas_probabilidades = []
        for punto in X:
            probabilidades = self._predecir_proba_punto(punto, self.raiz)
            todas_probabilidades.append(probabilidades)
        
        # Retornar probabilidades únicas si solo se predijo un punto
        return todas_probabilidades[0] if len(X) == 1 else todas_probabilidades
    
    def _predecir_proba_punto(self, punto: List[float], nodo: NodoArbol) -> List[float]:
        """Predice las probabilidades de un punto específico"""
        if nodo.es_hoja:
            # Calcular probabilidades basadas en la distribución del nodo
            total = sum(nodo.distribucion_clases.values())
            clases_unicas = sorted(list(nodo.distribucion_clases.keys()))
            
            probabilidades = []
            for clase in clases_unicas:
                prob = nodo.distribucion_clases[clase] / total
                probabilidades.append(prob)
            
            return probabilidades
        
        # Navegar por el árbol
        if punto[nodo.feature_divisor] <= nodo.umbral_divisor:
            return self._predecir_proba_punto(punto, nodo.hijo_izquierdo)
        else:
            return self._predecir_proba_punto(punto, nodo.hijo_derecho)
    
    def obtener_profundidad_maxima(self) -> int:
        """Retorna la profundidad máxima del árbol"""
        if self.raiz is None:
            return 0
        
        return self._calcular_profundidad_maxima(self.raiz)
    
    def _calcular_profundidad_maxima(self, nodo: NodoArbol) -> int:
        """Calcula recursivamente la profundidad máxima"""
        if nodo.es_hoja:
            return nodo.profundidad
        
        profundidad_izquierda = self._calcular_profundidad_maxima(nodo.hijo_izquierdo)
        profundidad_derecha = self._calcular_profundidad_maxima(nodo.hijo_derecho)
        
        return max(profundidad_izquierda, profundidad_derecha)
    
    def obtener_n_nodos(self) -> int:
        """Retorna el número total de nodos en el árbol"""
        if self.raiz is None:
            return 0
        
        return self._contar_nodos(self.raiz)
    
    def _contar_nodos(self, nodo: NodoArbol) -> int:
        """Cuenta recursivamente el número de nodos"""
        if nodo.es_hoja:
            return 1
        
        return 1 + self._contar_nodos(nodo.hijo_izquierdo) + self._contar_nodos(nodo.hijo_derecho)
    
    def obtener_n_hojas(self) -> int:
        """Retorna el número de hojas en el árbol"""
        if self.raiz is None:
            return 0
        
        return self._contar_hojas(self.raiz)
    
    def _contar_hojas(self, nodo: NodoArbol) -> int:
        """Cuenta recursivamente el número de hojas"""
        if nodo.es_hoja:
            return 1
        
        return (self._contar_hojas(nodo.hijo_izquierdo) + 
                self._contar_hojas(nodo.hijo_derecho))
    
    def imprimir_arbol(self, nodo: Optional[NodoArbol] = None, indent: str = ""):
        """Imprime el árbol de decisión de forma legible"""
        if nodo is None:
            nodo = self.raiz
        
        if nodo is None:
            print("Árbol vacío")
            return
        
        # Imprimir nodo actual
        if nodo.es_hoja:
            print(f"{indent}└── Hoja: {nodo.clase_predominante} "
                  f"(n={nodo.n_muestras}, profundidad={nodo.profundidad})")
        else:
            print(f"{indent}├── Feature {nodo.feature_divisor} <= {nodo.umbral_divisor:.3f} "
                  f"(n={nodo.n_muestras}, profundidad={nodo.profundidad})")
            
            # Imprimir hijos
            if nodo.hijo_izquierdo:
                self.imprimir_arbol(nodo.hijo_izquierdo, indent + "│   ")
            if nodo.hijo_derecho:
                self.imprimir_arbol(nodo.hijo_derecho, indent + "│   ")

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLASIFICADOR ÁRBOL DE DECISIÓN ===\n")
    
    # 1. GENERAR DATOS DE EJEMPLO
    print("1. GENERANDO DATOS DE EJEMPLO")
    print("-" * 40)
    
    # Generar datos sintéticos para clasificación
    random.seed(42)
    X_ejemplo = []
    y_ejemplo = []
    
    # Clase A: puntos con x + y < 5
    for _ in range(40):
        x = random.uniform(0, 5)
        y = random.uniform(0, 5)
        if x + y < 5:
            X_ejemplo.append([x, y])
            y_ejemplo.append("Clase_A")
    
    # Clase B: puntos con x + y >= 5 y x > y
    for _ in range(30):
        x = random.uniform(2, 8)
        y = random.uniform(2, 8)
        if x + y >= 5 and x > y:
            X_ejemplo.append([x, y])
            y_ejemplo.append("Clase_B")
    
    # Clase C: puntos con x + y >= 5 y x <= y
    for _ in range(30):
        x = random.uniform(2, 8)
        y = random.uniform(2, 8)
        if x + y >= 5 and x <= y:
            X_ejemplo.append([x, y])
            y_ejemplo.append("Clase_C")
    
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
    
    # 3. ENTRENAR ÁRBOL CON DIFERENTES CRITERIOS
    print(f"\n3. ENTRENANDO ÁRBOLES CON DIFERENTES CRITERIOS")
    print("-" * 50)
    
    criterios = [CriterioDivision.GINI, CriterioDivision.ENTROPIA, CriterioDivision.ERROR]
    arboles = {}
    
    for criterio in criterios:
        print(f"\nEntrenando árbol con criterio: {criterio.value}")
        
        arbol = ClasificadorArbolDecision(
            criterio=criterio,
            max_profundidad=5,
            min_muestras_division=5,
            min_muestras_hoja=2
        )
        
        arbol.ajustar(X_train, y_train)
        arboles[criterio] = arbol
        
        print(f"  Profundidad máxima: {arbol.obtener_profundidad_maxima()}")
        print(f"  Número de nodos: {arbol.obtener_n_nodos()}")
        print(f"  Número de hojas: {arbol.obtener_n_hojas()}")
    
    # 4. COMPARAR RENDIMIENTO
    print(f"\n4. COMPARANDO RENDIMIENTO")
    print("-" * 40)
    
    for criterio, arbol in arboles.items():
        y_pred = arbol.predecir(X_test)
        correctos = sum(1 for true, pred in zip(y_test, y_pred) if true == pred)
        accuracy = correctos / len(y_test)
        
        print(f"{criterio.value:10s}: {accuracy:.4f}")
    
    # 5. VISUALIZAR ÁRBOL GANADOR
    print(f"\n5. VISUALIZANDO ÁRBOL GANADOR")
    print("-" * 40)
    
    # Seleccionar el árbol con mejor rendimiento
    mejor_criterio = max(arboles.keys(), 
                        key=lambda c: sum(1 for true, pred in zip(y_test, arboles[c].predecir(X_test)) 
                                        if true == pred) / len(y_test))
    
    mejor_arbol = arboles[mejor_criterio]
    print(f"Mejor criterio: {mejor_criterio.value}")
    print(f"Estructura del árbol:")
    
    mejor_arbol.imprimir_arbol()
    
    # 6. PREDICCIÓN CON PROBABILIDADES
    print(f"\n6. PREDICCIÓN CON PROBABILIDADES")
    print("-" * 40)
    
    # Predecir probabilidades para algunos puntos de test
    n_ejemplos = min(5, len(X_test))
    X_ejemplos = X_test[:n_ejemplos]
    
    probabilidades = mejor_arbol.predecir_proba(X_ejemplos)
    
    print(f"Probabilidades para {n_ejemplos} puntos de test:")
    for i, (x, prob) in enumerate(zip(X_ejemplos, probabilidades)):
        print(f"  Punto {i+1}: {x}")
        for j, clase in enumerate(clases_unicas):
            print(f"    {clase}: {prob[j]:.3f}")
    
    # 7. ANÁLISIS DE COMPLEJIDAD
    print(f"\n7. ANÁLISIS DE COMPLEJIDAD")
    print("-" * 40)
    
    print(f"Profundidad máxima: {mejor_arbol.obtener_profundidad_maxima()}")
    print(f"Total de nodos: {mejor_arbol.obtener_n_nodos()}")
    print(f"Total de hojas: {mejor_arbol.obtener_n_hojas()}")
    print(f"Promedio de muestras por hoja: {len(X_train) / mejor_arbol.obtener_n_hojas():.1f}")
    
    print("\n=== ÁRBOL DE DECISIÓN COMPLETADO ===")

