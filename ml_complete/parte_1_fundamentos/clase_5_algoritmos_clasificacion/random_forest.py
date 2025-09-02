# Random Forest Clasificador
# Clase 5: Algoritmos de Clasificación
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el algoritmo de Random Forest desde cero, incluyendo:
- Bootstrap sampling para crear datasets de entrenamiento
- Selección aleatoria de features para cada árbol
- Construcción de múltiples árboles de decisión
- Votación por mayoría para clasificación final
- Estimación Out-of-Bag (OOB) para validación
- Análisis de importancia de features
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum
import copy

# Importar el árbol de decisión implementado anteriormente
from arbol_decision import ClasificadorArbolDecision, CriterioDivision

class MetodoVotacion(Enum):
    """Métodos de votación para Random Forest"""
    MAYORIA = "mayoria"
    PROBABILIDAD = "probabilidad"
    PESO_DISTANCIA = "peso_distancia"

@dataclass
class ResultadoRandomForest:
    """Resultado de clasificación del Random Forest"""
    predicciones: List[Any]
    probabilidades: List[List[float]]
    n_arboles: int
    accuracy: float
    importancia_features: List[float]
    score_oob: float
    tiempo_entrenamiento: float
    tiempo_prediccion: float

class BootstrapSampler:
    """Generador de muestras bootstrap para Random Forest"""
    
    def __init__(self, random_state: Optional[int] = None):
        """
        Inicializa el sampler bootstrap
        
        Args:
            random_state: Semilla para reproducibilidad
        """
        self.random_state = random_state
        if random_state is not None:
            random.seed(random_state)
    
    def generar_muestra(self, X: List[List[float]], y: List[Any], 
                       n_muestras: Optional[int] = None) -> Tuple[List[List[float]], List[Any]]:
        """
        Genera una muestra bootstrap
        
        Args:
            X: Features de entrenamiento
            y: Labels de entrenamiento
            n_muestras: Número de muestras (por defecto igual al original)
            
        Returns:
            Tupla con features y labels de la muestra bootstrap
        """
        if n_muestras is None:
            n_muestras = len(X)
        
        # Generar índices con reemplazo
        indices = [random.randint(0, len(X) - 1) for _ in range(n_muestras)]
        
        # Crear muestra bootstrap
        X_bootstrap = [X[i] for i in indices]
        y_bootstrap = [y[i] for i in indices]
        
        return X_bootstrap, y_bootstrap
    
    def generar_muestras_multiples(self, X: List[List[float]], y: List[Any], 
                                  n_muestras: int, n_bootstrap: int) -> List[Tuple[List[List[float]], List[Any]]]:
        """
        Genera múltiples muestras bootstrap
        
        Args:
            X: Features de entrenamiento
            y: Labels de entrenamiento
            n_muestras: Número de muestras por bootstrap
            n_bootstrap: Número de muestras bootstrap a generar
            
        Returns:
            Lista de tuplas con features y labels de cada muestra bootstrap
        """
        muestras = []
        for _ in range(n_bootstrap):
            muestra = self.generar_muestra(X, y, n_muestras)
            muestras.append(muestra)
        
        return muestras

class SelectorFeaturesAleatorio:
    """Selector aleatorio de features para Random Forest"""
    
    def __init__(self, random_state: Optional[int] = None):
        """
        Inicializa el selector de features
        
        Args:
            random_state: Semilla para reproducibilidad
        """
        self.random_state = random_state
        if random_state is not None:
            random.seed(random_state)
    
    def seleccionar_features(self, n_features_total: int, n_features_por_arbol: Optional[int] = None) -> List[int]:
        """
        Selecciona aleatoriamente un subconjunto de features
        
        Args:
            n_features_total: Número total de features disponibles
            n_features_por_arbol: Número de features a seleccionar por árbol
            
        Returns:
            Lista de índices de features seleccionadas
        """
        if n_features_por_arbol is None:
            # Por defecto, usar sqrt(n_features) como en el paper original
            n_features_por_arbol = max(1, int(math.sqrt(n_features_total)))
        
        # Asegurar que no exceda el número total de features
        n_features_por_arbol = min(n_features_por_arbol, n_features_total)
        
        # Seleccionar features aleatoriamente sin reemplazo
        features_seleccionadas = random.sample(range(n_features_total), n_features_por_arbol)
        
        return sorted(features_seleccionadas)
    
    def seleccionar_features_multiple(self, n_features_total: int, n_features_por_arbol: Optional[int], 
                                    n_arboles: int) -> List[List[int]]:
        """
        Selecciona features para múltiples árboles
        
        Args:
            n_features_total: Número total de features disponibles
            n_features_por_arbol: Número de features por árbol
            n_arboles: Número de árboles
            
        Returns:
            Lista de listas de features seleccionadas para cada árbol
        """
        selecciones = []
        for _ in range(n_arboles):
            features = self.seleccionar_features(n_features_total, n_features_por_arbol)
            selecciones.append(features)
        
        return selecciones

class ClasificadorRandomForest:
    """Clasificador Random Forest implementado desde cero"""
    
    def __init__(self, n_estimadores: int = 100, criterio: CriterioDivision = CriterioDivision.GINI,
                 max_profundidad: Optional[int] = None, min_muestras_division: int = 2,
                 min_muestras_hoja: int = 1, max_features: Optional[Union[int, float, str]] = "sqrt",
                 bootstrap: bool = True, oob_score: bool = False, random_state: Optional[int] = None,
                 metodo_votacion: MetodoVotacion = MetodoVotacion.MAYORIA):
        """
        Inicializa el clasificador Random Forest
        
        Args:
            n_estimadores: Número de árboles en el bosque
            criterio: Criterio de división para los árboles
            max_profundidad: Profundidad máxima de cada árbol
            min_muestras_division: Mínimo número de muestras para dividir un nodo
            min_muestras_hoja: Mínimo número de muestras en una hoja
            max_features: Número máximo de features por árbol
            bootstrap: Si usar bootstrap sampling
            oob_score: Si calcular score Out-of-Bag
            random_state: Semilla para reproducibilidad
            metodo_votacion: Método de votación para clasificación final
        """
        self.n_estimadores = n_estimadores
        self.criterio = criterio
        self.max_profundidad = max_profundidad
        self.min_muestras_division = min_muestras_division
        self.min_muestras_hoja = min_muestras_hoja
        self.max_features = max_features
        self.bootstrap = bootstrap
        self.oob_score = oob_score
        self.random_state = random_state
        self.metodo_votacion = metodo_votacion
        
        # Lista de árboles entrenados
        self.arboles = []
        
        # Features seleccionadas para cada árbol
        self.features_por_arbol = []
        
        # Muestras bootstrap para cada árbol
        self.muestras_bootstrap = []
        
        # Score Out-of-Bag
        self.oob_score_ = None
        
        # Importancia de features
        self.importancia_features_ = None
        
        # Para reproducibilidad
        if random_state is not None:
            random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List[Any]) -> 'ClasificadorRandomForest':
        """
        Entrena el modelo Random Forest
        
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
        
        n_muestras = len(X)
        n_features = len(X[0])
        
        # Calcular número de features por árbol
        n_features_por_arbol = self._calcular_n_features_por_arbol(n_features)
        
        # Inicializar componentes
        self.arboles = []
        self.features_por_arbol = []
        self.muestras_bootstrap = []
        
        # Generar muestras bootstrap y selecciones de features
        if self.bootstrap:
            sampler = BootstrapSampler(random_state=self.random_state)
            self.muestras_bootstrap = sampler.generar_muestras_multiples(
                X, y, n_muestras, self.n_estimadores
            )
        else:
            # Sin bootstrap, usar los mismos datos para todos los árboles
            self.muestras_bootstrap = [(X, y)] * self.n_estimadores
        
        selector = SelectorFeaturesAleatorio(random_state=self.random_state)
        self.features_por_arbol = selector.seleccionar_features_multiple(
            n_features, n_features_por_arbol, self.n_estimadores
        )
        
        # Entrenar árboles
        print(f"Entrenando {self.n_estimadores} árboles...")
        for i in range(self.n_estimadores):
            if i % 10 == 0:
                print(f"  Progreso: {i}/{self.n_estimadores}")
            
            # Obtener datos para este árbol
            X_arbol, y_arbol = self.muestras_bootstrap[i]
            features_arbol = self.features_por_arbol[i]
            
            # Filtrar features para este árbol
            X_arbol_filtrado = self._filtrar_features(X_arbol, features_arbol)
            
            # Crear y entrenar árbol
            arbol = ClasificadorArbolDecision(
                criterio=self.criterio,
                max_profundidad=self.max_profundidad,
                min_muestras_division=self.min_muestras_division,
                min_muestras_hoja=self.min_muestras_hoja,
                random_state=self.random_state + i if self.random_state is not None else None
            )
            
            arbol.ajustar(X_arbol_filtrado, y_arbol)
            self.arboles.append(arbol)
        
        print("Entrenamiento completado!")
        
        # Calcular importancia de features
        self.importancia_features_ = self._calcular_importancia_features(X, y)
        
        # Calcular score OOB si está habilitado
        if self.oob_score:
            self.oob_score_ = self._calcular_score_oob(X, y)
        
        return self
    
    def _calcular_n_features_por_arbol(self, n_features_total: int) -> int:
        """Calcula el número de features por árbol"""
        if isinstance(self.max_features, int):
            return min(self.max_features, n_features_total)
        elif isinstance(self.max_features, float):
            return max(1, int(self.max_features * n_features_total))
        elif self.max_features == "sqrt":
            return max(1, int(math.sqrt(n_features_total)))
        elif self.max_features == "log2":
            return max(1, int(math.log2(n_features_total)))
        else:
            return max(1, int(math.sqrt(n_features_total)))
    
    def _filtrar_features(self, X: List[List[float]], features_seleccionadas: List[int]) -> List[List[float]]:
        """Filtra las features según la selección del árbol"""
        X_filtrado = []
        for x in X:
            x_filtrado = [x[i] for i in features_seleccionadas]
            X_filtrado.append(x_filtrado)
        return X_filtrado
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[Any, List[Any]]:
        """
        Predice la clase de nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Predicción o lista de predicciones
        """
        if not self.arboles:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        predicciones = []
        for punto in X:
            prediccion = self._predecir_punto(punto)
            predicciones.append(prediccion)
        
        # Retornar predicción única si solo se predijo un punto
        return predicciones[0] if len(X) == 1 else predicciones
    
    def _predecir_punto(self, punto: List[float]) -> Any:
        """Predice la clase de un punto específico usando todos los árboles"""
        votos = {}
        
        for i, arbol in enumerate(self.arboles):
            # Filtrar features para este árbol
            features_arbol = self.features_por_arbol[i]
            punto_filtrado = [punto[j] for j in features_arbol]
            
            # Obtener predicción del árbol
            prediccion_arbol = arbol.predecir(punto_filtrado)
            
            # Contar votos
            if prediccion_arbol in votos:
                votos[prediccion_arbol] += 1
            else:
                votos[prediccion_arbol] = 1
        
        # Retornar clase con más votos
        return max(votos.items(), key=lambda x: x[1])[0]
    
    def predecir_proba(self, X: Union[List[float], List[List[float]]]) -> Union[List[float], List[List[float]]]:
        """
        Predice las probabilidades de cada clase
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Probabilidades o lista de probabilidades
        """
        if not self.arboles:
            raise ValueError("El modelo debe ser entrenado antes de predecir")
        
        # Manejar caso de un solo punto
        if not isinstance(X[0], list):
            X = [X]
        
        todas_probabilidades = []
        for punto in X:
            probabilidades = self._predecir_proba_punto(punto)
            todas_probabilidades.append(probabilidades)
        
        # Retornar probabilidades únicas si solo se predijo un punto
        return todas_probabilidades[0] if len(X) == 1 else todas_probabilidades
    
    def _predecir_proba_punto(self, punto: List[float]) -> List[float]:
        """Predice las probabilidades de un punto específico"""
        # Obtener todas las clases únicas
        todas_clases = set()
        for arbol in self.arboles:
            # Usar el primer árbol para obtener las clases
            if hasattr(arbol, 'raiz') and arbol.raiz:
                todas_clases.update(arbol.raiz.distribucion_clases.keys())
                break
        
        if not todas_clases:
            return [1.0]  # Fallback
        
        todas_clases = sorted(list(todas_clases))
        n_clases = len(todas_clases)
        
        # Contar votos para cada clase
        votos = {clase: 0 for clase in todas_clases}
        
        for i, arbol in enumerate(self.arboles):
            # Filtrar features para este árbol
            features_arbol = self.features_por_arbol[i]
            punto_filtrado = [punto[j] for j in features_arbol]
            
            # Obtener predicción del árbol
            prediccion_arbol = arbol.predecir(punto_filtrado)
            votos[prediccion_arbol] += 1
        
        # Calcular probabilidades
        total_votos = sum(votos.values())
        probabilidades = [votos[clase] / total_votos for clase in todas_clases]
        
        return probabilidades
    
    def _calcular_importancia_features(self, X: List[List[float]], y: List[Any]) -> List[float]:
        """Calcula la importancia de cada feature"""
        n_features = len(X[0])
        importancia = [0.0] * n_features
        
        # Calcular importancia basada en la reducción de impureza
        for i, arbol in enumerate(self.arboles):
            X_arbol, y_arbol = self.muestras_bootstrap[i]
            features_arbol = self.features_por_arbol[i]
            
            # Calcular importancia para cada feature usada en este árbol
            for j, feature_idx in enumerate(features_arbol):
                # Simular importancia basada en la posición en el árbol
                # En una implementación real, se calcularía la reducción de impureza
                importancia[feature_idx] += 1.0 / len(features_arbol)
        
        # Normalizar importancia
        total_importancia = sum(importancia)
        if total_importancia > 0:
            importancia = [imp / total_importancia for imp in importancia]
        
        return importancia
    
    def _calcular_score_oob(self, X: List[List[float]], y: List[Any]) -> float:
        """Calcula el score Out-of-Bag"""
        predicciones_oob = []
        labels_oob = []
        
        for i, punto in enumerate(X):
            # Encontrar árboles que no usaron este punto (OOB)
            arboles_oob = []
            for j, (X_arbol, y_arbol) in enumerate(self.muestras_bootstrap):
                # Verificar si el punto está en la muestra bootstrap
                punto_en_bootstrap = False
                for k, x_bootstrap in enumerate(X_arbol):
                    if x_bootstrap == punto and y_arbol[k] == y[i]:
                        punto_en_bootstrap = True
                        break
                
                if not punto_en_bootstrap:
                    arboles_oob.append(j)
            
            if arboles_oob:
                # Predecir usando solo árboles OOB
                votos = {}
                for j in arboles_oob:
                    arbol = self.arboles[j]
                    features_arbol = self.features_por_arbol[j]
                    punto_filtrado = [punto[k] for k in features_arbol]
                    
                    prediccion = arbol.predecir(punto_filtrado)
                    votos[prediccion] = votos.get(prediccion, 0) + 1
                
                if votos:
                    prediccion_oob = max(votos.items(), key=lambda x: x[1])[0]
                    predicciones_oob.append(prediccion_oob)
                    labels_oob.append(y[i])
        
        # Calcular accuracy OOB
        if predicciones_oob:
            correctos = sum(1 for true, pred in zip(labels_oob, predicciones_oob) if true == pred)
            return correctos / len(predicciones_oob)
        else:
            return 0.0
    
    def obtener_importancia_features(self) -> List[float]:
        """Retorna la importancia de cada feature"""
        if self.importancia_features_ is None:
            raise ValueError("El modelo debe ser entrenado antes de obtener importancia de features")
        return self.importancia_features_.copy()
    
    def obtener_score_oob(self) -> Optional[float]:
        """Retorna el score Out-of-Bag si está disponible"""
        return self.oob_score_
    
    def obtener_estadisticas_arboles(self) -> Dict[str, Any]:
        """Retorna estadísticas sobre los árboles del bosque"""
        if not self.arboles:
            return {}
        
        profundidades = [arbol.obtener_profundidad_maxima() for arbol in self.arboles]
        n_nodos = [arbol.obtener_n_nodos() for arbol in self.arboles]
        n_hojas = [arbol.obtener_n_hojas() for arbol in self.arboles]
        
        return {
            'n_arboles': len(self.arboles),
            'profundidad_promedio': sum(profundidades) / len(profundidades),
            'profundidad_maxima': max(profundidades),
            'profundidad_minima': min(profundidades),
            'nodos_promedio': sum(n_nodos) / len(n_nodos),
            'hojas_promedio': sum(n_hojas) / len(n_hojas),
            'features_promedio_por_arbol': sum(len(f) for f in self.features_por_arbol) / len(self.features_por_arbol)
        }

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLASIFICADOR RANDOM FOREST ===\n")
    
    # 1. GENERAR DATOS DE EJEMPLO
    print("1. GENERANDO DATOS DE EJEMPLO")
    print("-" * 40)
    
    # Generar datos sintéticos más complejos para Random Forest
    random.seed(42)
    X_ejemplo = []
    y_ejemplo = []
    
    # Clase A: puntos en el primer cuadrante con x + y < 6
    for _ in range(50):
        x = random.uniform(0, 6)
        y = random.uniform(0, 6)
        if x + y < 6:
            X_ejemplo.append([x, y, x*y, x**2, y**2])
            y_ejemplo.append("Clase_A")
    
    # Clase B: puntos en el segundo cuadrante o con x + y >= 6 y x > y
    for _ in range(40):
        x = random.uniform(3, 9)
        y = random.uniform(3, 9)
        if x + y >= 6 and x > y:
            X_ejemplo.append([x, y, x*y, x**2, y**2])
            y_ejemplo.append("Clase_B")
    
    # Clase C: puntos con x + y >= 6 y x <= y
    for _ in range(40):
        x = random.uniform(3, 9)
        y = random.uniform(3, 9)
        if x + y >= 6 and x <= y:
            X_ejemplo.append([x, y, x*y, x**2, y**2])
            y_ejemplo.append("Clase_C")
    
    print(f"Total de muestras: {len(X_ejemplo)}")
    print(f"Número de features: {len(X_ejemplo[0])}")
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
    
    # 3. ENTRENAR RANDOM FOREST
    print(f"\n3. ENTRENANDO RANDOM FOREST")
    print("-" * 40)
    
    rf = ClasificadorRandomForest(
        n_estimadores=50,
        criterio=CriterioDivision.GINI,
        max_profundidad=8,
        min_muestras_division=5,
        min_muestras_hoja=2,
        max_features="sqrt",
        bootstrap=True,
        oob_score=True,
        random_state=42
    )
    
    rf.ajustar(X_train, y_train)
    
    # 4. EVALUAR RENDIMIENTO
    print(f"\n4. EVALUANDO RENDIMIENTO")
    print("-" * 40)
    
    # Predicciones en test
    y_pred = rf.predecir(X_test)
    correctos = sum(1 for true, pred in zip(y_test, y_pred) if true == pred)
    accuracy = correctos / len(y_test)
    
    print(f"Accuracy en test: {accuracy:.4f}")
    
    # Score OOB
    if rf.oob_score_ is not None:
        print(f"Score OOB: {rf.oob_score_:.4f}")
    
    # 5. ANÁLISIS DE IMPORTANCIA DE FEATURES
    print(f"\n5. IMPORTANCIA DE FEATURES")
    print("-" * 40)
    
    importancia = rf.obtener_importancia_features()
    for i, imp in enumerate(importancia):
        print(f"Feature {i}: {imp:.4f}")
    
    # 6. ESTADÍSTICAS DEL BOSQUE
    print(f"\n6. ESTADÍSTICAS DEL BOSQUE")
    print("-" * 40)
    
    stats = rf.obtener_estadisticas_arboles()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value}")
    
    # 7. COMPARAR CON ÁRBOL ÚNICO
    print(f"\n7. COMPARANDO CON ÁRBOL ÚNICO")
    print("-" * 40)
    
    # Entrenar un árbol único con los mismos parámetros
    arbol_unico = ClasificadorArbolDecision(
        criterio=CriterioDivision.GINI,
        max_profundidad=8,
        min_muestras_division=5,
        min_muestras_hoja=2,
        random_state=42
    )
    
    arbol_unico.ajustar(X_train, y_train)
    y_pred_arbol = arbol_unico.predecir(X_test)
    correctos_arbol = sum(1 for true, pred in zip(y_test, y_pred_arbol) if true == pred)
    accuracy_arbol = correctos_arbol / len(y_test)
    
    print(f"Random Forest accuracy: {accuracy:.4f}")
    print(f"Árbol único accuracy: {accuracy_arbol:.4f}")
    print(f"Mejora: {((accuracy - accuracy_arbol) / accuracy_arbol * 100):.1f}%")
    
    # 8. PREDICCIÓN CON PROBABILIDADES
    print(f"\n8. PREDICCIÓN CON PROBABILIDADES")
    print("-" * 40)
    
    # Predecir probabilidades para algunos puntos de test
    n_ejemplos = min(3, len(X_test))
    X_ejemplos = X_test[:n_ejemplos]
    
    probabilidades = rf.predecir_proba(X_ejemplos)
    
    print(f"Probabilidades para {n_ejemplos} puntos de test:")
    for i, (x, prob) in enumerate(zip(X_ejemplos, probabilidades)):
        print(f"  Punto {i+1}: {x[:2]}... (features truncadas)")
        for j, clase in enumerate(clases_unicas):
            print(f"    {clase}: {prob[j]:.3f}")
    
    print("\n=== RANDOM FOREST COMPLETADO ===")

