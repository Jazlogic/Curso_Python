# Fundamentos de Ensemble Learning
# Clase 8: Ensemble Methods y Boosting
# Parte 2: Algoritmos Avanzados

from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple, Callable
import random
import math

class TipoEnsemble(Enum):
    """Tipos de métodos ensemble"""
    BAGGING = "bagging"
    BOOSTING = "boosting"
    STACKING = "stacking"
    BLENDING = "blending"
    VOTING = "voting"

class TipoDiversidad(Enum):
    """Tipos de diversidad en ensembles"""
    DIVERSIDAD_ENTRENAMIENTO = "diversidad_entrenamiento"
    DIVERSIDAD_FEATURES = "diversidad_features"
    DIVERSIDAD_PARAMETROS = "diversidad_parametros"
    DIVERSIDAD_ALGORITMOS = "diversidad_algoritmos"

@dataclass
class ModeloBase:
    """Representa un modelo base en el ensemble"""
    nombre: str
    modelo: Any
    peso: float = 1.0
    rendimiento: float = 0.0
    diversidad: float = 0.0

@dataclass
class ResultadoEnsemble:
    """Resultado de la predicción del ensemble"""
    prediccion: Any
    confianza: float
    contribuciones: List[float]
    modelo_ganador: str

class ConceptosEnsemble:
    """Explicaciones de conceptos fundamentales de ensemble learning"""
    
    @staticmethod
    def explicar_ensemble_learning():
        """Explica qué es ensemble learning"""
        return """
        ENSEMBLE LEARNING:
        
        Ensemble Learning es una técnica que combina múltiples modelos de Machine Learning
        para mejorar el rendimiento general. En lugar de usar un solo modelo, se entrenan
        varios modelos y se combinan sus predicciones.
        
        Principios fundamentales:
        1. Diversidad: Los modelos deben ser diferentes entre sí
        2. Independencia: Los errores de los modelos no deben estar correlacionados
        3. Combinación inteligente: Las predicciones se combinan de manera óptima
        
        Ventajas:
        - Mayor precisión y robustez
        - Reducción del overfitting
        - Mejor generalización
        - Estabilidad en las predicciones
        
        Desventajas:
        - Mayor complejidad computacional
        - Dificultad de interpretación
        - Necesidad de más datos de entrenamiento
        """
    
    @staticmethod
    def explicar_tipos_diversidad():
        """Explica los tipos de diversidad"""
        return """
        TIPOS DE DIVERSIDAD:
        
        1. DIVERSIDAD DE ENTRENAMIENTO:
           - Bootstrap sampling (Bagging)
           - Cross-validation folds
           - Diferentes subconjuntos de datos
        
        2. DIVERSIDAD DE FEATURES:
           - Selección aleatoria de características
           - Proyecciones aleatorias
           - Diferentes transformaciones
        
        3. DIVERSIDAD DE PARÁMETROS:
           - Diferentes valores de hiperparámetros
           - Inicializaciones aleatorias
           - Regularización variable
        
        4. DIVERSIDAD DE ALGORITMOS:
           - Diferentes tipos de modelos
           - Diferentes funciones de pérdida
           - Diferentes optimizadores
        """
    
    @staticmethod
    def explicar_combinacion_modelos():
        """Explica cómo se combinan los modelos"""
        return """
        COMBINACIÓN DE MODELOS:
        
        1. VOTACIÓN MAYORITARIA (Clasificación):
           - Cada modelo vota por una clase
           - Se selecciona la clase más votada
           - Puede ser simple o ponderada
        
        2. PROMEDIO (Regresión):
           - Se calcula la media de las predicciones
           - Puede ser simple o ponderada
           - Útil para reducir la varianza
        
        3. STACKING:
           - Se usa un meta-learner
           - Aprende a combinar las predicciones
           - Requiere validación cruzada
        
        4. BLENDING:
           - División simple train/validation
           - Meta-learner más simple
           - Menos overfitting que stacking
        """

class GeneradorDiversidad:
    """Genera diversidad en los modelos del ensemble"""
    
    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        random.seed(random_state)
    
    def bootstrap_sampling(self, X: List, y: List, n_samples: int = None) -> Tuple[List, List]:
        """
        Genera muestras bootstrap (con reemplazo)
        
        Args:
            X: Features de entrenamiento
            y: Labels de entrenamiento
            n_samples: Número de muestras (por defecto igual al original)
        
        Returns:
            X_bootstrap, y_bootstrap: Muestras bootstrap
        """
        if n_samples is None:
            n_samples = len(X)
        
        indices = [random.randint(0, len(X) - 1) for _ in range(n_samples)]
        X_bootstrap = [X[i] for i in indices]
        y_bootstrap = [y[i] for i in indices]
        
        return X_bootstrap, y_bootstrap
    
    def feature_sampling(self, n_features: int, n_selected: int) -> List[int]:
        """
        Selecciona un subconjunto aleatorio de features
        
        Args:
            n_features: Número total de features
            n_selected: Número de features a seleccionar
        
        Returns:
            Lista de índices de features seleccionadas
        """
        if n_selected > n_features:
            n_selected = n_features
        
        return random.sample(range(n_features), n_selected)
    
    def parameter_perturbation(self, base_params: Dict, perturbation_factor: float = 0.1) -> Dict:
        """
        Perturba los parámetros base para crear diversidad
        
        Args:
            base_params: Parámetros base del modelo
            perturbation_factor: Factor de perturbación (0-1)
        
        Returns:
            Parámetros perturbados
        """
        perturbed_params = {}
        
        for key, value in base_params.items():
            if isinstance(value, (int, float)):
                # Perturba valores numéricos
                perturbation = value * perturbation_factor * (random.random() - 0.5)
                perturbed_params[key] = value + perturbation
            else:
                # Mantiene valores no numéricos
                perturbed_params[key] = value
        
        return perturbed_params

class EvaluadorDiversidad:
    """Evalúa la diversidad entre modelos del ensemble"""
    
    @staticmethod
    def calcular_diversidad_predicciones(predicciones: List[List]) -> float:
        """
        Calcula la diversidad basada en las predicciones
        
        Args:
            predicciones: Lista de predicciones de cada modelo
        
        Returns:
            Score de diversidad (0-1, donde 1 es máxima diversidad)
        """
        n_modelos = len(predicciones)
        if n_modelos < 2:
            return 0.0
        
        # Calcula la correlación promedio entre predicciones
        correlaciones = []
        
        for i in range(n_modelos):
            for j in range(i + 1, n_modelos):
                corr = EvaluadorDiversidad._correlacion_pearson(predicciones[i], predicciones[j])
                correlaciones.append(abs(corr))
        
        # Diversidad = 1 - correlación promedio
        diversidad = 1.0 - (sum(correlaciones) / len(correlaciones))
        return max(0.0, min(1.0, diversidad))
    
    @staticmethod
    def calcular_diversidad_errores(errores: List[List]) -> float:
        """
        Calcula la diversidad basada en los errores
        
        Args:
            errores: Lista de errores de cada modelo
        
        Returns:
            Score de diversidad basado en errores
        """
        n_modelos = len(errores)
        if n_modelos < 2:
            return 0.0
        
        # Calcula la correlación entre errores
        correlaciones = []
        
        for i in range(n_modelos):
            for j in range(i + 1, n_modelos):
                corr = EvaluadorDiversidad._correlacion_pearson(errores[i], errores[j])
                correlaciones.append(abs(corr))
        
        # Diversidad = 1 - correlación promedio de errores
        diversidad = 1.0 - (sum(correlaciones) / len(correlaciones))
        return max(0.0, min(1.0, diversidad))
    
    @staticmethod
    def _correlacion_pearson(x: List[float], y: List[float]) -> float:
        """Calcula la correlación de Pearson entre dos listas"""
        if len(x) != len(y) or len(x) == 0:
            return 0.0
        
        n = len(x)
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        sum_y2 = sum(y[i] ** 2 for i in range(n))
        
        numerador = n * sum_xy - sum_x * sum_y
        denominador = math.sqrt((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2))
        
        if denominador == 0:
            return 0.0
        
        return numerador / denominador

class CombinadorModelos:
    """Combina las predicciones de múltiples modelos"""
    
    @staticmethod
    def votacion_mayoritaria(predicciones: List[List], pesos: List[float] = None) -> List:
        """
        Combina predicciones usando votación mayoritaria
        
        Args:
            predicciones: Lista de predicciones de cada modelo
            pesos: Pesos de cada modelo (opcional)
        
        Returns:
            Predicciones combinadas
        """
        if not predicciones:
            return []
        
        n_muestras = len(predicciones[0])
        predicciones_finales = []
        
        for i in range(n_muestras):
            # Cuenta votos para cada clase
            votos = {}
            
            for j, pred_modelo in enumerate(predicciones):
                clase = pred_modelo[i]
                peso = pesos[j] if pesos else 1.0
                
                if clase in votos:
                    votos[clase] += peso
                else:
                    votos[clase] = peso
            
            # Selecciona la clase con más votos
            clase_ganadora = max(votos.items(), key=lambda x: x[1])[0]
            predicciones_finales.append(clase_ganadora)
        
        return predicciones_finales
    
    @staticmethod
    def promedio_ponderado(predicciones: List[List], pesos: List[float] = None) -> List[float]:
        """
        Combina predicciones usando promedio ponderado
        
        Args:
            predicciones: Lista de predicciones de cada modelo
            pesos: Pesos de cada modelo (opcional)
        
        Returns:
            Predicciones combinadas
        """
        if not predicciones:
            return []
        
        if pesos is None:
            pesos = [1.0] * len(predicciones)
        
        # Normaliza pesos
        suma_pesos = sum(pesos)
        pesos_normalizados = [p / suma_pesos for p in pesos]
        
        n_muestras = len(predicciones[0])
        predicciones_finales = []
        
        for i in range(n_muestras):
            # Calcula promedio ponderado
            suma_ponderada = 0.0
            
            for j, pred_modelo in enumerate(predicciones):
                suma_ponderada += pred_modelo[i] * pesos_normalizados[j]
            
            predicciones_finales.append(suma_ponderada)
        
        return predicciones_finales
    
    @staticmethod
    def stacking_simple(predicciones: List[List], meta_learner: Callable) -> List:
        """
        Combina predicciones usando stacking simple
        
        Args:
            predicciones: Lista de predicciones de cada modelo
            meta_learner: Función que combina las predicciones
        
        Returns:
            Predicciones combinadas
        """
        if not predicciones:
            return []
        
        # Transpone las predicciones para el meta-learner
        X_meta = list(zip(*predicciones))
        
        # Aplica el meta-learner
        predicciones_finales = meta_learner(X_meta)
        
        return predicciones_finales

class AnalizadorEnsemble:
    """Analiza el comportamiento y rendimiento del ensemble"""
    
    def __init__(self):
        self.historial_modelos = []
        self.historial_rendimiento = []
        self.historial_diversidad = []
    
    def agregar_modelo(self, modelo: ModeloBase):
        """Agrega un modelo al historial"""
        self.historial_modelos.append(modelo)
    
    def registrar_rendimiento(self, rendimiento: float, diversidad: float):
        """Registra el rendimiento y diversidad del ensemble"""
        self.historial_rendimiento.append(rendimiento)
        self.historial_diversidad.append(diversidad)
    
    def analizar_evolucion(self) -> Dict[str, List[float]]:
        """Analiza la evolución del ensemble"""
        return {
            'rendimiento': self.historial_rendimiento,
            'diversidad': self.historial_diversidad,
            'n_modelos': list(range(1, len(self.historial_rendimiento) + 1))
        }
    
    def encontrar_mejor_ensemble(self) -> int:
        """Encuentra el número óptimo de modelos"""
        if not self.historial_rendimiento:
            return 0
        
        # Busca el punto donde el rendimiento se estabiliza
        mejor_rendimiento = max(self.historial_rendimiento)
        mejor_indice = self.historial_rendimiento.index(mejor_rendimiento)
        
        return mejor_indice + 1
    
    def generar_reporte(self) -> str:
        """Genera un reporte del análisis del ensemble"""
        if not self.historial_rendimiento:
            return "No hay datos para generar reporte"
        
        reporte = "REPORTE DE ANÁLISIS DEL ENSEMBLE\n"
        reporte += "=" * 40 + "\n\n"
        
        # Estadísticas generales
        reporte += f"Número total de modelos: {len(self.historial_modelos)}\n"
        reporte += f"Mejor rendimiento: {max(self.historial_rendimiento):.4f}\n"
        reporte += f"Rendimiento promedio: {sum(self.historial_rendimiento) / len(self.historial_rendimiento):.4f}\n"
        reporte += f"Diversidad promedio: {sum(self.historial_diversidad) / len(self.historial_diversidad):.4f}\n"
        
        # Análisis de evolución
        mejor_n = self.encontrar_mejor_ensemble()
        reporte += f"Número óptimo de modelos: {mejor_n}\n"
        
        # Recomendaciones
        reporte += "\nRECOMENDACIONES:\n"
        if max(self.historial_diversidad) < 0.3:
            reporte += "- La diversidad del ensemble es baja. Considera usar diferentes algoritmos.\n"
        
        if len(self.historial_rendimiento) > 1:
            ultimo_rendimiento = self.historial_rendimiento[-1]
            penultimo_rendimiento = self.historial_rendimiento[-2]
            
            if ultimo_rendimiento < penultimo_rendimiento:
                reporte += "- El rendimiento está disminuyendo. Considera detener el ensemble.\n"
            elif ultimo_rendimiento - penultimo_rendimiento < 0.01:
                reporte += "- El rendimiento se está estabilizando. Considera detener el ensemble.\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== FUNDAMENTOS DE ENSEMBLE LEARNING ===\n")
    
    # Explicar conceptos
    conceptos = ConceptosEnsemble()
    print(conceptos.explicar_ensemble_learning())
    print(conceptos.explicar_tipos_diversidad())
    print(conceptos.explicar_combinacion_modelos())
    
    # Ejemplo de generación de diversidad
    generador = GeneradorDiversidad(random_state=42)
    
    # Datos de ejemplo
    X_ejemplo = [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]]
    y_ejemplo = [0, 1, 0, 1, 0]
    
    # Bootstrap sampling
    X_boot, y_boot = generador.bootstrap_sampling(X_ejemplo, y_ejemplo, n_samples=3)
    print(f"\nBootstrap sampling: {X_boot}")
    
    # Feature sampling
    features_seleccionadas = generador.feature_sampling(n_features=10, n_selected=5)
    print(f"Features seleccionadas: {features_seleccionadas}")
    
    # Evaluación de diversidad
    evaluador = EvaluadorDiversidad()
    
    # Predicciones de ejemplo
    pred1 = [0, 1, 0, 1, 0]
    pred2 = [0, 1, 1, 1, 0]
    pred3 = [1, 1, 0, 0, 1]
    
    diversidad = evaluador.calcular_diversidad_predicciones([pred1, pred2, pred3])
    print(f"Diversidad del ensemble: {diversidad:.4f}")
    
    # Combinación de modelos
    combinador = CombinadorModelos()
    
    # Votación mayoritaria
    votos = combinador.votacion_mayoritaria([pred1, pred2, pred3])
    print(f"Votación mayoritaria: {votos}")
    
    # Análisis del ensemble
    analizador = AnalizadorEnsemble()
    
    # Simular algunos modelos
    for i in range(5):
        modelo = ModeloBase(
            nombre=f"Modelo_{i}",
            modelo=None,
            peso=1.0,
            rendimiento=0.7 + i * 0.05,
            diversidad=0.3 + i * 0.1
        )
        analizador.agregar_modelo(modelo)
        analizador.registrar_rendimiento(modelo.rendimiento, modelo.diversidad)
    
    print("\n" + analizador.generar_reporte())

