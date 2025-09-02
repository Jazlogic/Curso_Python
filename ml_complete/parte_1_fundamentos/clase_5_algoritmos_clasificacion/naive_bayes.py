# Naive Bayes Clasificador
# Clase 5: Algoritmos de Clasificación
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa el algoritmo de Naive Bayes desde cero, incluyendo:
- Naive Bayes Gaussiano para features continuas
- Naive Bayes Multinomial para features discretas
- Naive Bayes Bernoulli para features binarias
- Cálculo de probabilidades a priori y condicionales
- Suavizado de Laplace para evitar probabilidades cero
- Predicción con probabilidades posteriores
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum
import statistics

class TipoNaiveBayes(Enum):
    """Tipos de clasificador Naive Bayes"""
    GAUSSIANO = "gaussiano"
    MULTINOMIAL = "multinomial"
    BERNOULLI = "bernoulli"

@dataclass
class ResultadoNaiveBayes:
    """Resultado de clasificación del Naive Bayes"""
    predicciones: List[Any]
    probabilidades: List[List[float]]
    log_probabilidades: List[List[float]]
    clases_unicas: List[Any]
    tiempo_entrenamiento: float
    tiempo_prediccion: float

class CalculadorProbabilidades:
    """Calculador de diferentes tipos de probabilidades para Naive Bayes"""
    
    def __init__(self):
        """Inicializa el calculador de probabilidades"""
        pass
    
    def calcular_probabilidad_gaussiana(self, x: float, media: float, desv_std: float) -> float:
        """
        Calcula la probabilidad usando distribución normal
        
        Args:
            x: Valor de la feature
            media: Media de la distribución
            desv_std: Desviación estándar de la distribución
            
        Returns:
            Probabilidad P(x|clase)
        """
        if desv_std == 0:
            # Si la desviación estándar es 0, retornar 1 si x == media, 0 en caso contrario
            return 1.0 if x == media else 0.0
        
        # Fórmula de la distribución normal
        exponente = -0.5 * ((x - media) / desv_std) ** 2
        denominador = desv_std * math.sqrt(2 * math.pi)
        
        return math.exp(exponente) / denominador
    
    def calcular_log_probabilidad_gaussiana(self, x: float, media: float, desv_std: float) -> float:
        """
        Calcula el logaritmo de la probabilidad gaussiana (más estable numéricamente)
        
        Args:
            x: Valor de la feature
            media: Media de la distribución
            desv_std: Desviación estándar de la distribución
            
        Returns:
            Logaritmo de la probabilidad P(x|clase)
        """
        if desv_std == 0:
            return 0.0 if x == media else float('-inf')
        
        # Logaritmo de la fórmula gaussiana
        log_prob = -0.5 * ((x - media) / desv_std) ** 2
        log_prob -= math.log(desv_std * math.sqrt(2 * math.pi))
        
        return log_prob
    
    def calcular_probabilidad_multinomial(self, count: int, total: int, alpha: float = 1.0) -> float:
        """
        Calcula la probabilidad multinomial con suavizado de Laplace
        
        Args:
            count: Conteo de la feature en la clase
            total: Total de features en la clase
            alpha: Parámetro de suavizado (por defecto 1.0)
            
        Returns:
            Probabilidad suavizada
        """
        return (count + alpha) / (total + alpha)
    
    def calcular_log_probabilidad_multinomial(self, count: int, total: int, alpha: float = 1.0) -> float:
        """
        Calcula el logaritmo de la probabilidad multinomial
        
        Args:
            count: Conteo de la feature en la clase
            total: Total de features en la clase
            alpha: Parámetro de suavizado
            
        Returns:
            Logaritmo de la probabilidad
        """
        prob = self.calcular_probabilidad_multinomial(count, total, alpha)
        return math.log(prob) if prob > 0 else float('-inf')
    
    def calcular_probabilidad_bernoulli(self, count: int, total: int, alpha: float = 1.0) -> float:
        """
        Calcula la probabilidad Bernoulli con suavizado
        
        Args:
            count: Conteo de ocurrencias de la feature
            total: Total de muestras en la clase
            alpha: Parámetro de suavizado
            
        Returns:
            Probabilidad de que la feature esté presente
        """
        return (count + alpha) / (total + 2 * alpha)
    
    def calcular_log_probabilidad_bernoulli(self, count: int, total: int, alpha: float = 1.0) -> float:
        """
        Calcula el logaritmo de la probabilidad Bernoulli
        
        Args:
            count: Conteo de ocurrencias de la feature
            total: Total de muestras en la clase
            alpha: Parámetro de suavizado
            
        Returns:
            Logaritmo de la probabilidad
        """
        prob = self.calcular_probabilidad_bernoulli(count, total, alpha)
        return math.log(prob) if prob > 0 else float('-inf')

class ClasificadorNaiveBayes:
    """Clasificador Naive Bayes implementado desde cero"""
    
    def __init__(self, tipo: TipoNaiveBayes = TipoNaiveBayes.GAUSSIANO, 
                 alpha: float = 1.0, random_state: Optional[int] = None):
        """
        Inicializa el clasificador Naive Bayes
        
        Args:
            tipo: Tipo de clasificador (Gaussiano, Multinomial, Bernoulli)
            alpha: Parámetro de suavizado de Laplace
            random_state: Semilla para reproducibilidad
        """
        self.tipo = tipo
        self.alpha = alpha
        self.random_state = random_state
        
        # Parámetros del modelo
        self.clases_unicas = []
        self.probabilidades_clases = {}
        self.parametros_features = {}
        
        # Calculador de probabilidades
        self.calculador = CalculadorProbabilidades()
        
        # Para reproducibilidad
        if random_state is not None:
            random.seed(random_state)
    
    def ajustar(self, X: List[List[float]], y: List[Any]) -> 'ClasificadorNaiveBayes':
        """
        Entrena el modelo Naive Bayes
        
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
        
        # Obtener clases únicas
        self.clases_unicas = sorted(list(set(y)))
        n_clases = len(self.clases_unicas)
        
        print(f"Entrenando Naive Bayes {self.tipo.value}")
        print(f"Número de clases: {n_clases}")
        print(f"Número de features: {n_features}")
        
        # Calcular probabilidades a priori de las clases
        self._calcular_probabilidades_clases(y)
        
        # Calcular parámetros de las features según el tipo
        if self.tipo == TipoNaiveBayes.GAUSSIANO:
            self._ajustar_gaussiano(X, y)
        elif self.tipo == TipoNaiveBayes.MULTINOMIAL:
            self._ajustar_multinomial(X, y)
        elif self.tipo == TipoNaiveBayes.BERNOULLI:
            self._ajustar_bernoulli(X, y)
        else:
            raise ValueError(f"Tipo de Naive Bayes no soportado: {self.tipo}")
        
        return self
    
    def _calcular_probabilidades_clases(self, y: List[Any]):
        """Calcula las probabilidades a priori de cada clase"""
        n_muestras = len(y)
        
        for clase in self.clases_unicas:
            count = y.count(clase)
            self.probabilidades_clases[clase] = count / n_muestras
        
        print("Probabilidades a priori de las clases:")
        for clase, prob in self.probabilidades_clases.items():
            print(f"  {clase}: {prob:.4f}")
    
    def _ajustar_gaussiano(self, X: List[List[float]], y: List[Any]):
        """Ajusta el modelo para features continuas (distribución normal)"""
        n_features = len(X[0])
        
        # Para cada clase, calcular media y desviación estándar de cada feature
        for clase in self.clases_unicas:
            # Obtener muestras de esta clase
            indices_clase = [i for i, label in enumerate(y) if label == clase]
            X_clase = [X[i] for i in indices_clase]
            
            self.parametros_features[clase] = {}
            
            for feature in range(n_features):
                valores_feature = [x[feature] for x in X_clase]
                
                # Calcular media y desviación estándar
                media = statistics.mean(valores_feature)
                desv_std = statistics.stdev(valores_feature) if len(valores_feature) > 1 else 0.0
                
                self.parametros_features[clase][feature] = {
                    'media': media,
                    'desv_std': desv_std
                }
        
        print("Parámetros gaussianos calculados para cada clase y feature")
    
    def _ajustar_multinomial(self, X: List[List[float]], y: List[Any]):
        """Ajusta el modelo para features discretas (conteos)"""
        n_features = len(X[0])
        
        # Para cada clase, calcular conteos de cada feature
        for clase in self.clases_unicas:
            # Obtener muestras de esta clase
            indices_clase = [i for i, label in enumerate(y) if label == clase]
            X_clase = [X[i] for i in indices_clase]
            
            self.parametros_features[clase] = {}
            
            for feature in range(n_features):
                # Sumar todos los valores de esta feature en la clase
                total_feature = sum(x[feature] for x in X_clase)
                
                self.parametros_features[clase][feature] = {
                    'total': total_feature,
                    'n_muestras': len(X_clase)
                }
        
        print("Parámetros multinomiales calculados para cada clase y feature")
    
    def _ajustar_bernoulli(self, X: List[List[float]], y: List[Any]):
        """Ajusta el modelo para features binarias (presente/ausente)"""
        n_features = len(X[0])
        
        # Para cada clase, calcular probabilidad de que cada feature esté presente
        for clase in self.clases_unicas:
            # Obtener muestras de esta clase
            indices_clase = [i for i, label in enumerate(y) if label == clase]
            X_clase = [X[i] for i in indices_clase]
            
            self.parametros_features[clase] = {}
            
            for feature in range(n_features):
                # Contar cuántas muestras tienen esta feature presente (> 0)
                count_presente = sum(1 for x in X_clase if x[feature] > 0)
                
                self.parametros_features[clase][feature] = {
                    'count_presente': count_presente,
                    'n_muestras': len(X_clase)
                }
        
        print("Parámetros Bernoulli calculados para cada clase y feature")
    
    def predecir(self, X: Union[List[float], List[List[float]]]) -> Union[Any, List[Any]]:
        """
        Predice la clase de nuevos puntos
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Predicción o lista de predicciones
        """
        if not self.parametros_features:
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
        """Predice la clase de un punto específico"""
        mejor_clase = None
        mejor_log_prob = float('-inf')
        
        # Calcular logaritmo de probabilidad posterior para cada clase
        for clase in self.clases_unicas:
            # Logaritmo de probabilidad a priori
            log_prob_clase = math.log(self.probabilidades_clases[clase])
            
            # Logaritmo de probabilidad condicional (features)
            log_prob_features = 0.0
            
            for feature in range(len(punto)):
                if self.tipo == TipoNaiveBayes.GAUSSIANO:
                    params = self.parametros_features[clase][feature]
                    log_prob_feature = self.calculador.calcular_log_probabilidad_gaussiana(
                        punto[feature], params['media'], params['desv_std']
                    )
                elif self.tipo == TipoNaiveBayes.MULTINOMIAL:
                    params = self.parametros_features[clase][feature]
                    log_prob_feature = self.calculador.calcular_log_probabilidad_multinomial(
                        punto[feature], params['total'], self.alpha
                    )
                elif self.tipo == TipoNaiveBayes.BERNOULLI:
                    params = self.parametros_features[clase][feature]
                    # Para Bernoulli, convertir a binario (> 0 = presente)
                    valor_binario = 1 if punto[feature] > 0 else 0
                    if valor_binario == 1:
                        log_prob_feature = self.calculador.calcular_log_probabilidad_bernoulli(
                            params['count_presente'], params['n_muestras'], self.alpha
                        )
                    else:
                        # Probabilidad de que la feature esté ausente
                        count_ausente = params['n_muestras'] - params['count_presente']
                        log_prob_feature = self.calculador.calcular_log_probabilidad_bernoulli(
                            count_ausente, params['n_muestras'], self.alpha
                        )
                
                log_prob_features += log_prob_feature
            
            # Logaritmo de probabilidad posterior (a priori + condicional)
            log_prob_posterior = log_prob_clase + log_prob_features
            
            # Actualizar mejor clase
            if log_prob_posterior > mejor_log_prob:
                mejor_log_prob = log_prob_posterior
                mejor_clase = clase
        
        return mejor_clase
    
    def predecir_proba(self, X: Union[List[float], List[List[float]]]) -> Union[List[float], List[List[float]]]:
        """
        Predice las probabilidades de cada clase
        
        Args:
            X: Punto o lista de puntos a predecir
            
        Returns:
            Probabilidades o lista de probabilidades
        """
        if not self.parametros_features:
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
        log_probabilidades = []
        
        # Calcular logaritmo de probabilidad para cada clase
        for clase in self.clases_unicas:
            # Logaritmo de probabilidad a priori
            log_prob_clase = math.log(self.probabilidades_clases[clase])
            
            # Logaritmo de probabilidad condicional (features)
            log_prob_features = 0.0
            
            for feature in range(len(punto)):
                if self.tipo == TipoNaiveBayes.GAUSSIANO:
                    params = self.parametros_features[clase][feature]
                    log_prob_feature = self.calculador.calcular_log_probabilidad_gaussiana(
                        punto[feature], params['media'], params['desv_std']
                    )
                elif self.tipo == TipoNaiveBayes.MULTINOMIAL:
                    params = self.parametros_features[clase][feature]
                    log_prob_feature = self.calculador.calcular_log_probabilidad_multinomial(
                        punto[feature], params['total'], self.alpha
                    )
                elif self.tipo == TipoNaiveBayes.BERNOULLI:
                    params = self.parametros_features[clase][feature]
                    valor_binario = 1 if punto[feature] > 0 else 0
                    if valor_binario == 1:
                        log_prob_feature = self.calculador.calcular_log_probabilidad_bernoulli(
                            params['count_presente'], params['n_muestras'], self.alpha
                        )
                    else:
                        count_ausente = params['n_muestras'] - params['count_presente']
                        log_prob_feature = self.calculador.calcular_log_probabilidad_bernoulli(
                            count_ausente, params['n_muestras'], self.alpha
                        )
                
                log_prob_features += log_prob_feature
            
            # Logaritmo de probabilidad posterior
            log_prob_posterior = log_prob_clase + log_prob_features
            log_probabilidades.append(log_prob_posterior)
        
        # Convertir logaritmos de probabilidades a probabilidades
        # Usar softmax para estabilidad numérica
        max_log_prob = max(log_probabilidades)
        exp_log_probs = [math.exp(log_prob - max_log_prob) for log_prob in log_probabilidades]
        suma_exp = sum(exp_log_probs)
        
        probabilidades = [exp_prob / suma_exp for exp_prob in exp_log_probs]
        
        return probabilidades
    
    def obtener_parametros_modelo(self) -> Dict[str, Any]:
        """Retorna los parámetros del modelo entrenado"""
        return {
            'tipo': self.tipo.value,
            'alpha': self.alpha,
            'clases_unicas': self.clases_unicas.copy(),
            'probabilidades_clases': self.probabilidades_clases.copy(),
            'parametros_features': self.parametros_features.copy()
        }
    
    def imprimir_parametros(self):
        """Imprime los parámetros del modelo de forma legible"""
        print(f"\n=== PARÁMETROS DEL MODELO NAIVE BAYES {self.tipo.value.upper()} ===")
        
        print(f"\nProbabilidades a priori de las clases:")
        for clase, prob in self.probabilidades_clases.items():
            print(f"  P({clase}) = {prob:.4f}")
        
        print(f"\nParámetros de las features por clase:")
        for clase in self.clases_unicas:
            print(f"\n  Clase: {clase}")
            for feature, params in self.parametros_features[clase].items():
                if self.tipo == TipoNaiveBayes.GAUSSIANO:
                    print(f"    Feature {feature}: μ={params['media']:.4f}, σ={params['desv_std']:.4f}")
                elif self.tipo == TipoNaiveBayes.MULTINOMIAL:
                    print(f"    Feature {feature}: total={params['total']}, n_muestras={params['n_muestras']}")
                elif self.tipo == TipoNaiveBayes.BERNOULLI:
                    prob_presente = params['count_presente'] / params['n_muestras']
                    print(f"    Feature {feature}: P(presente)={prob_presente:.4f}")

# Clases especializadas para conveniencia
class ClasificadorGaussianNB(ClasificadorNaiveBayes):
    """Clasificador Naive Bayes Gaussiano para features continuas"""
    
    def __init__(self, alpha: float = 1.0, random_state: Optional[int] = None):
        super().__init__(TipoNaiveBayes.GAUSSIANO, alpha, random_state)

class ClasificadorMultinomialNB(ClasificadorNaiveBayes):
    """Clasificador Naive Bayes Multinomial para features discretas"""
    
    def __init__(self, alpha: float = 1.0, random_state: Optional[int] = None):
        super().__init__(TipoNaiveBayes.MULTINOMIAL, alpha, random_state)

class ClasificadorBernoulliNB(ClasificadorNaiveBayes):
    """Clasificador Naive Bayes Bernoulli para features binarias"""
    
    def __init__(self, alpha: float = 1.0, random_state: Optional[int] = None):
        super().__init__(TipoNaiveBayes.BERNOULLI, alpha, random_state)

# Ejemplo de uso
if __name__ == "__main__":
    print("=== CLASIFICADOR NAIVE BAYES ===\n")
    
    # 1. GENERAR DATOS DE EJEMPLO
    print("1. GENERANDO DATOS DE EJEMPLO")
    print("-" * 40)
    
    # Generar datos sintéticos para diferentes tipos de Naive Bayes
    random.seed(42)
    
    # Datos para Gaussian NB (features continuas)
    X_gaussiano = []
    y_gaussiano = []
    
    # Clase A: distribución normal con media baja
    for _ in range(40):
        x1 = random.gauss(2.0, 1.0)
        x2 = random.gauss(3.0, 1.5)
        X_gaussiano.append([x1, x2])
        y_gaussiano.append("Clase_A")
    
    # Clase B: distribución normal con media alta
    for _ in range(40):
        x1 = random.gauss(8.0, 1.2)
        x2 = random.gauss(7.0, 1.8)
        X_gaussiano.append([x1, x2])
        y_gaussiano.append("Clase_B")
    
    # Datos para Multinomial NB (features discretas - conteos)
    X_multinomial = []
    y_multinomial = []
    
    # Clase A: conteos bajos
    for _ in range(30):
        x1 = random.randint(0, 5)
        x2 = random.randint(0, 3)
        x3 = random.randint(0, 4)
        X_multinomial.append([x1, x2, x3])
        y_multinomial.append("Clase_A")
    
    # Clase B: conteos altos
    for _ in range(30):
        x1 = random.randint(8, 15)
        x2 = random.randint(6, 12)
        x3 = random.randint(7, 14)
        X_multinomial.append([x1, x2, x3])
        y_multinomial.append("Clase_B")
    
    # Datos para Bernoulli NB (features binarias)
    X_bernoulli = []
    y_bernoulli = []
    
    # Clase A: pocas features presentes
    for _ in range(25):
        x1 = random.choice([0, 1]) if random.random() < 0.3 else 0
        x2 = random.choice([0, 1]) if random.random() < 0.2 else 0
        x3 = random.choice([0, 1]) if random.random() < 0.4 else 0
        X_bernoulli.append([x1, x2, x3])
        y_bernoulli.append("Clase_A")
    
    # Clase B: muchas features presentes
    for _ in range(25):
        x1 = random.choice([0, 1]) if random.random() < 0.8 else 0
        x2 = random.choice([0, 1]) if random.random() < 0.7 else 0
        x3 = random.choice([0, 1]) if random.random() < 0.9 else 0
        X_bernoulli.append([x1, x2, x3])
        y_bernoulli.append("Clase_B")
    
    print(f"Datos Gaussianos: {len(X_gaussiano)} muestras, {len(X_gaussiano[0])} features")
    print(f"Datos Multinomiales: {len(X_multinomial)} muestras, {len(X_multinomial[0])} features")
    print(f"Datos Bernoulli: {len(X_bernoulli)} muestras, {len(X_bernoulli[0])} features")
    
    # 2. PROBAR GAUSSIAN NAIVE BAYES
    print(f"\n2. PROBANDO GAUSSIAN NAIVE BAYES")
    print("-" * 50)
    
    # Dividir datos gaussianos
    n_test_gauss = len(X_gaussiano) // 5
    indices_gauss = list(range(len(X_gaussiano)))
    random.shuffle(indices_gauss)
    
    test_indices_gauss = indices_gauss[:n_test_gauss]
    train_indices_gauss = indices_gauss[n_test_gauss:]
    
    X_train_gauss = [X_gaussiano[i] for i in train_indices_gauss]
    y_train_gauss = [y_gaussiano[i] for i in train_indices_gauss]
    X_test_gauss = [X_gaussiano[i] for i in test_indices_gauss]
    y_test_gauss = [y_gaussiano[i] for i in test_indices_gauss]
    
    # Entrenar y evaluar Gaussian NB
    gnb = ClasificadorGaussianNB(alpha=1.0, random_state=42)
    gnb.ajustar(X_train_gauss, y_train_gauss)
    
    y_pred_gauss = gnb.predecir(X_test_gauss)
    correctos_gauss = sum(1 for true, pred in zip(y_test_gauss, y_pred_gauss) if true == pred)
    accuracy_gauss = correctos_gauss / len(y_test_gauss)
    
    print(f"Gaussian NB accuracy: {accuracy_gauss:.4f}")
    gnb.imprimir_parametros()
    
    # 3. PROBAR MULTINOMIAL NAIVE BAYES
    print(f"\n3. PROBANDO MULTINOMIAL NAIVE BAYES")
    print("-" * 50)
    
    # Dividir datos multinomiales
    n_test_mult = len(X_multinomial) // 5
    indices_mult = list(range(len(X_multinomial)))
    random.shuffle(indices_mult)
    
    test_indices_mult = indices_mult[:n_test_mult]
    train_indices_mult = indices_mult[n_test_mult:]
    
    X_train_mult = [X_multinomial[i] for i in train_indices_mult]
    y_train_mult = [y_multinomial[i] for i in train_indices_mult]
    X_test_mult = [X_multinomial[i] for i in test_indices_mult]
    y_test_mult = [y_multinomial[i] for i in test_indices_mult]
    
    # Entrenar y evaluar Multinomial NB
    mnb = ClasificadorMultinomialNB(alpha=1.0, random_state=42)
    mnb.ajustar(X_train_mult, y_train_mult)
    
    y_pred_mult = mnb.predecir(X_test_mult)
    correctos_mult = sum(1 for true, pred in zip(y_test_mult, y_pred_mult) if true == pred)
    accuracy_mult = correctos_mult / len(y_test_mult)
    
    print(f"Multinomial NB accuracy: {accuracy_mult:.4f}")
    mnb.imprimir_parametros()
    
    # 4. PROBAR BERNOULLI NAIVE BAYES
    print(f"\n4. PROBANDO BERNOULLI NAIVE BAYES")
    print("-" * 50)
    
    # Dividir datos bernoulli
    n_test_bern = len(X_bernoulli) // 5
    indices_bern = list(range(len(X_bernoulli)))
    random.shuffle(indices_bern)
    
    test_indices_bern = indices_bern[:n_test_bern]
    train_indices_bern = indices_bern[n_test_bern:]
    
    X_train_bern = [X_bernoulli[i] for i in train_indices_bern]
    y_train_bern = [y_bernoulli[i] for i in train_indices_bern]
    X_test_bern = [X_bernoulli[i] for i in test_indices_bern]
    y_test_bern = [y_bernoulli[i] for i in test_indices_bern]
    
    # Entrenar y evaluar Bernoulli NB
    bnb = ClasificadorBernoulliNB(alpha=1.0, random_state=42)
    bnb.ajustar(X_train_bern, y_train_bern)
    
    y_pred_bern = bnb.predecir(X_test_bern)
    correctos_bern = sum(1 for true, pred in zip(y_test_bern, y_pred_bern) if true == pred)
    accuracy_bern = correctos_bern / len(y_test_bern)
    
    print(f"Bernoulli NB accuracy: {accuracy_bern:.4f}")
    bnb.imprimir_parametros()
    
    # 5. COMPARAR RENDIMIENTO
    print(f"\n5. COMPARANDO RENDIMIENTO")
    print("-" * 40)
    
    print(f"Gaussian NB:     {accuracy_gauss:.4f}")
    print(f"Multinomial NB:  {accuracy_mult:.4f}")
    print(f"Bernoulli NB:    {accuracy_bern:.4f}")
    
    # 6. PREDICCIÓN CON PROBABILIDADES
    print(f"\n6. PREDICCIÓN CON PROBABILIDADES")
    print("-" * 40)
    
    # Ejemplo con Gaussian NB
    punto_ejemplo = [5.0, 4.5]
    probabilidades = gnb.predecir_proba(punto_ejemplo)
    
    print(f"Punto de ejemplo: {punto_ejemplo}")
    print("Probabilidades por clase:")
    for i, clase in enumerate(gnb.clases_unicas):
        print(f"  {clase}: {probabilidades[i]:.4f}")
    
    prediccion = gnb.predecir(punto_ejemplo)
    print(f"Clase predicha: {prediccion}")
    
    print("\n=== NAIVE BAYES COMPLETADO ===")

