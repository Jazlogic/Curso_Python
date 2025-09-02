# Bagging y Random Forest Avanzado
# Clase 8: Ensemble Methods y Boosting
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
import random
import math
from fundamentos_ensemble import GeneradorDiversidad, EvaluadorDiversidad, CombinadorModelos

class ClasificadorBase:
    """Clasificador base simple para demostrar bagging"""
    
    def __init__(self, max_depth: int = 3):
        self.max_depth = max_depth
        self.entrenado = False
        self.reglas = []
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena el clasificador base"""
        if len(X) == 0:
            return
        
        self.reglas = self._generar_reglas_simples(X, y)
        self.entrenado = True
    
    def predecir(self, X: List[List[float]]) -> List:
        """Predice las clases"""
        if not self.entrenado:
            return [0] * len(X)
        
        predicciones = []
        for muestra in X:
            prediccion = self._aplicar_reglas(muestra)
            predicciones.append(prediccion)
        
        return predicciones
    
    def _generar_reglas_simples(self, X: List[List[float]], y: List) -> List[Dict]:
        """Genera reglas simples de clasificación"""
        reglas = []
        n_features = len(X[0]) if X else 0
        
        # Genera reglas basadas en umbrales de features
        for feature_idx in range(min(n_features, 3)):  # Máximo 3 reglas
            valores = [muestra[feature_idx] for muestra in X]
            umbral = sum(valores) / len(valores)
            
            # Encuentra la clase mayoritaria para cada lado del umbral
            clase_izquierda = self._clase_mayoritaria([y[i] for i, v in enumerate(valores) if v <= umbral])
            clase_derecha = self._clase_mayoritaria([y[i] for i, v in enumerate(valores) if v > umbral])
            
            regla = {
                'feature_idx': feature_idx,
                'umbral': umbral,
                'clase_izquierda': clase_izquierda,
                'clase_derecha': clase_derecha
            }
            reglas.append(regla)
        
        return reglas
    
    def _aplicar_reglas(self, muestra: List[float]) -> int:
        """Aplica las reglas para predecir una muestra"""
        if not self.reglas:
            return 0
        
        # Usa la primera regla que se pueda aplicar
        regla = self.reglas[0]
        feature_idx = regla['feature_idx']
        umbral = regla['umbral']
        
        if muestra[feature_idx] <= umbral:
            return regla['clase_izquierda']
        else:
            return regla['clase_derecha']
    
    def _clase_mayoritaria(self, clases: List) -> int:
        """Encuentra la clase más frecuente"""
        if not clases:
            return 0
        
        conteo = {}
        for clase in clases:
            conteo[clase] = conteo.get(clase, 0) + 1
        
        return max(conteo.items(), key=lambda x: x[1])[0]

class ClasificadorBagging:
    """Implementación de Bagging (Bootstrap Aggregating)"""
    
    def __init__(self, 
                 n_estimadores: int = 10,
                 max_samples: float = 1.0,
                 random_state: int = 42):
        """
        Args:
            n_estimadores: Número de estimadores en el ensemble
            max_samples: Proporción de muestras para cada estimador
            random_state: Semilla para reproducibilidad
        """
        self.n_estimadores = n_estimadores
        self.max_samples = max_samples
        self.random_state = random_state
        self.estimadores = []
        self.generador_diversidad = GeneradorDiversidad(random_state)
        
        # Inicializa los estimadores
        for i in range(n_estimadores):
            estimador = ClasificadorBase(max_depth=3)
            self.estimadores.append(estimador)
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena todos los estimadores del ensemble"""
        n_muestras = len(X)
        n_samples_bootstrap = int(n_muestras * self.max_samples)
        
        for estimador in self.estimadores:
            # Genera muestra bootstrap
            X_bootstrap, y_bootstrap = self.generador_diversidad.bootstrap_sampling(
                X, y, n_samples_bootstrap
            )
            
            # Entrena el estimador
            estimador.ajustar(X_bootstrap, y_bootstrap)
    
    def predecir(self, X: List[List[float]]) -> List:
        """Predice usando votación mayoritaria"""
        if not self.estimadores:
            return [0] * len(X)
        
        # Obtiene predicciones de todos los estimadores
        predicciones = []
        for estimador in self.estimadores:
            pred = estimador.predecir(X)
            predicciones.append(pred)
        
        # Combina predicciones usando votación mayoritaria
        return CombinadorModelos.votacion_mayoritaria(predicciones)
    
    def predecir_proba(self, X: List[List[float]]) -> List[List[float]]:
        """Predice probabilidades basadas en votos"""
        if not self.estimadores:
            return [[1.0, 0.0]] * len(X)
        
        # Obtiene predicciones de todos los estimadores
        predicciones = []
        for estimador in self.estimadores:
            pred = estimador.predecir(X)
            predicciones.append(pred)
        
        # Calcula probabilidades basadas en votos
        probabilidades = []
        for i in range(len(X)):
            votos = {}
            total_votos = len(predicciones)
            
            for pred_modelo in predicciones:
                clase = pred_modelo[i]
                votos[clase] = votos.get(clase, 0) + 1
            
            # Convierte votos a probabilidades
            prob = []
            for clase in sorted(votos.keys()):
                prob.append(votos[clase] / total_votos)
            
            probabilidades.append(prob)
        
        return probabilidades

class ClasificadorRandomForest:
    """Implementación avanzada de Random Forest"""
    
    def __init__(self, 
                 n_estimadores: int = 10,
                 max_features: float = 0.7,
                 max_samples: float = 1.0,
                 max_depth: int = 5,
                 min_samples_split: int = 2,
                 random_state: int = 42):
        """
        Args:
            n_estimadores: Número de árboles en el forest
            max_features: Proporción de features a considerar
            max_samples: Proporción de muestras para cada árbol
            max_depth: Profundidad máxima de cada árbol
            min_samples_split: Mínimo de muestras para dividir un nodo
            random_state: Semilla para reproducibilidad
        """
        self.n_estimadores = n_estimadores
        self.max_features = max_features
        self.max_samples = max_samples
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        
        self.arboles = []
        self.feature_importances = {}
        self.generador_diversidad = GeneradorDiversidad(random_state)
        
        # Inicializa los árboles
        for i in range(n_estimadores):
            arbol = ArbolDecision(
                max_depth=max_depth,
                min_samples_split=min_samples_split,
                random_state=random_state + i
            )
            self.arboles.append(arbol)
    
    def ajustar(self, X: List[List[float]], y: List) -> None:
        """Entrena todos los árboles del forest"""
        n_muestras = len(X)
        n_features = len(X[0]) if X else 0
        
        # Calcula número de features a usar
        n_features_seleccionadas = max(1, int(n_features * self.max_features))
        
        # Calcula número de muestras bootstrap
        n_samples_bootstrap = int(n_muestras * self.max_samples)
        
        # Reinicia importancias de features
        self.feature_importances = {i: 0.0 for i in range(n_features)}
        
        for arbol in self.arboles:
            # Genera muestra bootstrap
            X_bootstrap, y_bootstrap = self.generador_diversidad.bootstrap_sampling(
                X, y, n_samples_bootstrap
            )
            
            # Selecciona features aleatorias
            features_seleccionadas = self.generador_diversidad.feature_sampling(
                n_features, n_features_seleccionadas
            )
            
            # Entrena el árbol con features seleccionadas
            arbol.ajustar(X_bootstrap, y_bootstrap, features_seleccionadas)
            
            # Actualiza importancias de features
            self._actualizar_importancias_features(arbol, features_seleccionadas)
        
        # Normaliza importancias
        total_importancia = sum(self.feature_importances.values())
        if total_importancia > 0:
            for feature in self.feature_importances:
                self.feature_importances[feature] /= total_importancia
    
    def predecir(self, X: List[List[float]]) -> List:
        """Predice usando votación mayoritaria"""
        if not self.arboles:
            return [0] * len(X)
        
        # Obtiene predicciones de todos los árboles
        predicciones = []
        for arbol in self.arboles:
            pred = arbol.predecir(X)
            predicciones.append(pred)
        
        # Combina predicciones usando votación mayoritaria
        return CombinadorModelos.votacion_mayoritaria(predicciones)
    
    def predecir_proba(self, X: List[List[float]]) -> List[List[float]]:
        """Predice probabilidades basadas en votos"""
        if not self.arboles:
            return [[1.0, 0.0]] * len(X)
        
        # Obtiene predicciones de todos los árboles
        predicciones = []
        for arbol in self.arboles:
            pred = arbol.predecir(X)
            predicciones.append(pred)
        
        # Calcula probabilidades basadas en votos
        probabilidades = []
        for i in range(len(X)):
            votos = {}
            total_votos = len(predicciones)
            
            for pred_modelo in predicciones:
                clase = pred_modelo[i]
                votos[clase] = votos.get(clase, 0) + 1
            
            # Convierte votos a probabilidades
            prob = []
            for clase in sorted(votos.keys()):
                prob.append(votos[clase] / total_votos)
            
            probabilidades.append(prob)
        
        return probabilidades
    
    def obtener_importancia_features(self) -> Dict[int, float]:
        """Retorna la importancia de cada feature"""
        return self.feature_importances.copy()
    
    def _actualizar_importancias_features(self, arbol: 'ArbolDecision', features_usadas: List[int]) -> None:
        """Actualiza las importancias de features basado en un árbol"""
        if not hasattr(arbol, 'feature_importances'):
            return
        
        for feature_idx, importancia in arbol.feature_importances.items():
            if feature_idx in features_usadas:
                self.feature_importances[feature_idx] += importancia
    
    def estimar_oob_score(self, X: List[List[float]], y: List) -> float:
        """Estima el score Out-of-Bag"""
        if not self.arboles:
            return 0.0
        
        predicciones_oob = []
        muestras_oob = []
        
        for i, muestra in enumerate(X):
            # Encuentra árboles que no usaron esta muestra
            arboles_oob = []
            for j, arbol in enumerate(self.arboles):
                if not self._muestra_usada_en_arbol(i, j, X, y):
                    arboles_oob.append(arbol)
            
            if arboles_oob:
                # Predice usando solo árboles OOB
                pred_oob = []
                for arbol in arboles_oob:
                    pred = arbol.predecir([muestra])
                    pred_oob.append(pred[0])
                
                # Votación mayoritaria
                prediccion_final = CombinadorModelos.votacion_mayoritaria([pred_oob])
                predicciones_oob.append(prediccion_final[0])
                muestras_oob.append(i)
        
        if not predicciones_oob:
            return 0.0
        
        # Calcula accuracy OOB
        correctas = sum(1 for i, pred in zip(muestras_oob, predicciones_oob) if pred == y[i])
        return correctas / len(predicciones_oob)
    
    def _muestra_usada_en_arbol(self, muestra_idx: int, arbol_idx: int, X: List, y: List) -> bool:
        """Determina si una muestra fue usada en un árbol específico"""
        # Implementación simplificada - en la práctica se mantendría un registro
        # de qué muestras fueron usadas en cada árbol
        random.seed(self.random_state + arbol_idx)
        n_muestras = len(X)
        n_samples_bootstrap = int(n_muestras * self.max_samples)
        
        # Simula el bootstrap sampling
        indices_bootstrap = [random.randint(0, n_muestras - 1) for _ in range(n_samples_bootstrap)]
        return muestra_idx in indices_bootstrap

class ArbolDecision:
    """Árbol de decisión simple para Random Forest"""
    
    def __init__(self, max_depth: int = 5, min_samples_split: int = 2, random_state: int = 42):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.raiz = None
        self.feature_importances = {}
        self.features_usadas = []
    
    def ajustar(self, X: List[List[float]], y: List, features_disponibles: List[int] = None) -> None:
        """Entrena el árbol de decisión"""
        if not X:
            return
        
        if features_disponibles is None:
            features_disponibles = list(range(len(X[0])))
        
        self.features_usadas = features_disponibles
        
        # Inicializa importancias de features
        self.feature_importances = {i: 0.0 for i in features_disponibles}
        
        # Construye el árbol
        self.raiz = self._construir_nodo(X, y, features_disponibles, depth=0)
    
    def predecir(self, X: List[List[float]]) -> List:
        """Predice las clases"""
        if not self.raiz:
            return [0] * len(X)
        
        predicciones = []
        for muestra in X:
            prediccion = self._predecir_muestra(muestra, self.raiz)
            predicciones.append(prediccion)
        
        return predicciones
    
    def _construir_nodo(self, X: List[List[float]], y: List, features_disponibles: List[int], depth: int) -> Dict:
        """Construye un nodo del árbol recursivamente"""
        if depth >= self.max_depth or len(X) < self.min_samples_split:
            return self._crear_nodo_hoja(y)
        
        # Encuentra la mejor división
        mejor_division = self._encontrar_mejor_division(X, y, features_disponibles)
        
        if mejor_division is None:
            return self._crear_nodo_hoja(y)
        
        # Crea el nodo de división
        feature_idx = mejor_division['feature_idx']
        umbral = mejor_division['umbral']
        
        # Divide los datos
        X_izquierda, y_izquierda, X_derecha, y_derecha = self._dividir_datos(X, y, feature_idx, umbral)
        
        # Actualiza importancias de features
        self.feature_importances[feature_idx] += mejor_division['reduccion_impureza']
        
        # Construye nodos hijos
        nodo_izquierdo = self._construir_nodo(X_izquierda, y_izquierda, features_disponibles, depth + 1)
        nodo_derecho = self._construir_nodo(X_derecha, y_derecha, features_disponibles, depth + 1)
        
        return {
            'tipo': 'division',
            'feature_idx': feature_idx,
            'umbral': umbral,
            'izquierda': nodo_izquierdo,
            'derecha': nodo_derecho
        }
    
    def _encontrar_mejor_division(self, X: List[List[float]], y: List, features_disponibles: List[int]) -> Optional[Dict]:
        """Encuentra la mejor división posible"""
        mejor_division = None
        mejor_reduccion = -1
        
        for feature_idx in features_disponibles:
            valores = [muestra[feature_idx] for muestra in X]
            valores_unicos = sorted(set(valores))
            
            for umbral in valores_unicos[:-1]:  # Excluye el último valor
                # Divide los datos
                X_izq, y_izq, X_der, y_der = self._dividir_datos(X, y, feature_idx, umbral)
                
                if len(y_izq) == 0 or len(y_der) == 0:
                    continue
                
                # Calcula reducción de impureza
                impureza_inicial = self._calcular_impureza(y)
                impureza_izq = self._calcular_impureza(y_izq)
                impureza_der = self._calcular_impureza(y_der)
                
                n_total = len(y)
                n_izq = len(y_izq)
                n_der = len(y_der)
                
                reduccion = impureza_inicial - (n_izq/n_total * impureza_izq + n_der/n_total * impureza_der)
                
                if reduccion > mejor_reduccion:
                    mejor_reduccion = reduccion
                    mejor_division = {
                        'feature_idx': feature_idx,
                        'umbral': umbral,
                        'reduccion_impureza': reduccion
                    }
        
        return mejor_division
    
    def _dividir_datos(self, X: List[List[float]], y: List, feature_idx: int, umbral: float) -> Tuple:
        """Divide los datos según un umbral"""
        X_izquierda, y_izquierda = [], []
        X_derecha, y_derecha = [], []
        
        for i, muestra in enumerate(X):
            if muestra[feature_idx] <= umbral:
                X_izquierda.append(muestra)
                y_izquierda.append(y[i])
            else:
                X_derecha.append(muestra)
                y_derecha.append(y[i])
        
        return X_izquierda, y_izquierda, X_derecha, y_derecha
    
    def _calcular_impureza(self, y: List) -> float:
        """Calcula la impureza usando entropía"""
        if not y:
            return 0.0
        
        # Calcula frecuencias de clases
        conteo = {}
        for clase in y:
            conteo[clase] = conteo.get(clase, 0) + 1
        
        # Calcula entropía
        entropia = 0.0
        n_total = len(y)
        
        for frecuencia in conteo.values():
            p = frecuencia / n_total
            if p > 0:
                entropia -= p * math.log2(p)
        
        return entropia
    
    def _crear_nodo_hoja(self, y: List) -> Dict:
        """Crea un nodo hoja"""
        clase_mayoritaria = self._clase_mayoritaria(y)
        return {
            'tipo': 'hoja',
            'clase': clase_mayoritaria,
            'n_muestras': len(y)
        }
    
    def _clase_mayoritaria(self, y: List) -> int:
        """Encuentra la clase más frecuente"""
        if not y:
            return 0
        
        conteo = {}
        for clase in y:
            conteo[clase] = conteo.get(clase, 0) + 1
        
        return max(conteo.items(), key=lambda x: x[1])[0]
    
    def _predecir_muestra(self, muestra: List[float], nodo: Dict) -> int:
        """Predice una muestra recorriendo el árbol"""
        if nodo['tipo'] == 'hoja':
            return nodo['clase']
        
        feature_idx = nodo['feature_idx']
        umbral = nodo['umbral']
        
        if muestra[feature_idx] <= umbral:
            return self._predecir_muestra(muestra, nodo['izquierda'])
        else:
            return self._predecir_muestra(muestra, nodo['derecha'])

# Ejemplo de uso
if __name__ == "__main__":
    print("=== BAGGING Y RANDOM FOREST ===\n")
    
    # Datos de ejemplo
    X_ejemplo = [
        [1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12],
        [13, 14, 15], [16, 17, 18], [19, 20, 21], [22, 23, 24]
    ]
    y_ejemplo = [0, 0, 0, 0, 1, 1, 1, 1]
    
    print("Datos de entrenamiento:")
    for i, (x, y) in enumerate(zip(X_ejemplo, y_ejemplo)):
        print(f"Muestra {i}: {x} -> Clase {y}")
    
    print("\n" + "="*50)
    
    # Prueba Bagging
    print("\n1. PRUEBA DE BAGGING:")
    bagging = ClasificadorBagging(n_estimadores=5, random_state=42)
    bagging.ajustar(X_ejemplo, y_ejemplo)
    
    predicciones_bagging = bagging.predecir(X_ejemplo)
    print(f"Predicciones Bagging: {predicciones_bagging}")
    
    print("\n" + "="*50)
    
    # Prueba Random Forest
    print("\n2. PRUEBA DE RANDOM FOREST:")
    random_forest = ClasificadorRandomForest(
        n_estimadores=5, 
        max_features=0.7, 
        random_state=42
    )
    random_forest.ajustar(X_ejemplo, y_ejemplo)
    
    predicciones_rf = random_forest.predecir(X_ejemplo)
    print(f"Predicciones Random Forest: {predicciones_rf}")
    
    # Importancia de features
    importancias = random_forest.obtener_importancia_features()
    print(f"\nImportancia de features: {importancias}")
    
    # Score OOB
    oob_score = random_forest.estimar_oob_score(X_ejemplo, y_ejemplo)
    print(f"Score OOB estimado: {oob_score:.4f}")
    
    print("\n" + "="*50)
    
    # Comparación de métodos
    print("\n3. COMPARACIÓN DE MÉTODOS:")
    
    # Clasificador base
    clasificador_base = ClasificadorBase()
    clasificador_base.ajustar(X_ejemplo, y_ejemplo)
    pred_base = clasificador_base.predecir(X_ejemplo)
    
    print(f"Clasificador Base: {pred_base}")
    print(f"Bagging:           {predicciones_bagging}")
    print(f"Random Forest:     {predicciones_rf}")
    
    # Calcula accuracy
    def calcular_accuracy(pred, y_true):
        return sum(1 for p, y in zip(pred, y_true) if p == y) / len(y_true)
    
    accuracy_base = calcular_accuracy(pred_base, y_ejemplo)
    accuracy_bagging = calcular_accuracy(predicciones_bagging, y_ejemplo)
    accuracy_rf = calcular_accuracy(predicciones_rf, y_ejemplo)
    
    print(f"\nAccuracy Base:        {accuracy_base:.4f}")
    print(f"Accuracy Bagging:     {accuracy_bagging:.4f}")
    print(f"Accuracy Random Forest: {accuracy_rf:.4f}")

