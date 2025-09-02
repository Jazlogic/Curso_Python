# Optimización de Hiperparámetros para SVM
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import random
import time
import copy

@dataclass
class ConfiguracionHiperparametros:
    """Configuración para optimización de hiperparámetros"""
    metodo_optimizacion: str = "grid_search"  # "grid_search", "random_search", "bayesian", "genetic"
    parametros_optimizar: List[str] = None    # Lista de parámetros a optimizar
    rango_busqueda: Dict[str, List] = None   # Rangos de búsqueda para cada parámetro
    n_iteraciones: int = 100                 # Número de iteraciones
    cv_folds: int = 3                        # Folds para validación cruzada
    metricas_evaluacion: List[str] = None    # Métricas a optimizar
    random_state: int = 42                   # Semilla aleatoria

@dataclass
class ResultadoOptimizacion:
    """Resultado de la optimización de hiperparámetros"""
    mejor_configuracion: Dict[str, Any]
    mejor_score: float
    historial_optimizacion: List[Dict[str, Any]]
    tiempo_optimizacion: float
    n_evaluaciones: int
    convergencia: bool
    estadisticas: Dict[str, Any]

class OptimizadorGridSearch:
    """Optimización por búsqueda en cuadrícula"""
    
    def __init__(self, config: ConfiguracionHiperparametros):
        self.config = config
        self.rango_busqueda = config.rango_busqueda or {}
        self.cv_folds = config.cv_folds
        self.metricas_evaluacion = config.metricas_evaluacion or ['accuracy']
        
    def generar_combinaciones(self) -> List[Dict[str, Any]]:
        """Genera todas las combinaciones de hiperparámetros"""
        parametros = list(self.rango_busqueda.keys())
        if not parametros:
            return []
        
        # Genera todas las combinaciones
        combinaciones = [{}]
        
        for param in parametros:
            nuevas_combinaciones = []
            valores = self.rango_busqueda[param]
            
            for combinacion in combinaciones:
                for valor in valores:
                    nueva_combinacion = combinacion.copy()
                    nueva_combinacion[param] = valor
                    nuevas_combinaciones.append(nueva_combinacion)
            
            combinaciones = nuevas_combinaciones
        
        return combinaciones
    
    def optimizar(self, X: List[List[float]], y: List[int], 
                  funcion_evaluacion: Callable) -> ResultadoOptimizacion:
        """Realiza optimización por grid search"""
        tiempo_inicio = time.time()
        
        print(f"Optimizando hiperparámetros con Grid Search...")
        print(f"  Parámetros: {list(self.rango_busqueda.keys())}")
        
        # Genera todas las combinaciones
        combinaciones = self.generar_combinaciones()
        print(f"  Total de combinaciones: {len(combinaciones)}")
        
        mejor_score = float('-inf')
        mejor_configuracion = {}
        historial = []
        
        # Evalúa cada combinación
        for i, config in enumerate(combinaciones):
            print(f"  Evaluando combinación {i + 1}/{len(combinaciones)}: {config}")
            
            try:
                # Evalúa la configuración
                score = self._evaluar_configuracion(X, y, config, funcion_evaluacion)
                
                # Guarda en historial
                resultado_evaluacion = {
                    'iteracion': i + 1,
                    'configuracion': config.copy(),
                    'score': score,
                    'tiempo_evaluacion': 0.0  # Simplificado
                }
                historial.append(resultado_evaluacion)
                
                # Actualiza mejor configuración
                if score > mejor_score:
                    mejor_score = score
                    mejor_configuracion = config.copy()
                    print(f"    ✓ Nuevo mejor score: {score:.4f}")
                
            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue
        
        tiempo_optimizacion = time.time() - tiempo_inicio
        
        # Calcula estadísticas
        scores = [r['score'] for r in historial if 'score' in r]
        estadisticas = {
            'score_promedio': sum(scores) / len(scores) if scores else 0.0,
            'score_std': math.sqrt(sum((s - sum(scores)/len(scores))**2 for s in scores) / len(scores) if scores else 0.0,
            'score_min': min(scores) if scores else 0.0,
            'score_max': max(scores) if scores else 0.0
        }
        
        resultado = ResultadoOptimizacion(
            mejor_configuracion=mejor_configuracion,
            mejor_score=mejor_score,
            historial_optimizacion=historial,
            tiempo_optimizacion=tiempo_optimizacion,
            n_evaluaciones=len(combinaciones),
            convergencia=True,
            estadisticas=estadisticas
        )
        
        return resultado
    
    def _evaluar_configuracion(self, X: List[List[float]], y: List[int], 
                              config: Dict[str, Any], funcion_evaluacion: Callable) -> float:
        """Evalúa una configuración específica usando validación cruzada"""
        scores_cv = []
        
        # Validación cruzada simple
        n_muestras = len(X)
        fold_size = n_muestras // self.cv_folds
        
        for fold in range(self.cv_folds):
            # Divide datos en train/validation
            inicio_val = fold * fold_size
            fin_val = inicio_val + fold_size if fold < self.cv_folds - 1 else n_muestras
            
            X_val = X[inicio_val:fin_val]
            y_val = y[inicio_val:fin_val]
            
            X_train = X[:inicio_val] + X[fin_val:]
            y_train = y[:inicio_val] + y[fin_val:]
            
            # Evalúa con la configuración
            score = funcion_evaluacion(X_train, y_train, X_val, y_val, config)
            scores_cv.append(score)
        
        # Retorna el score promedio
        return sum(scores_cv) / len(scores_cv)

class OptimizadorRandomSearch:
    """Optimización por búsqueda aleatoria"""
    
    def __init__(self, config: ConfiguracionHiperparametros):
        self.config = config
        self.rango_busqueda = config.rango_busqueda or {}
        self.n_iteraciones = config.n_iteraciones
        self.cv_folds = config.cv_folds
        self.metricas_evaluacion = config.metricas_evaluacion or ['accuracy']
        self.random_state = config.random_state
        random.seed(self.random_state)
        
    def generar_configuracion_aleatoria(self) -> Dict[str, Any]:
        """Genera una configuración aleatoria de hiperparámetros"""
        config = {}
        
        for param, valores in self.rango_busqueda.items():
            if isinstance(valores, list):
                config[param] = random.choice(valores)
            elif isinstance(valores, tuple) and len(valores) == 2:
                # Rango continuo
                if isinstance(valores[0], int):
                    config[param] = random.randint(valores[0], valores[1])
                else:
                    config[param] = random.uniform(valores[0], valores[1])
        
        return config
    
    def optimizar(self, X: List[List[float]], y: List[int], 
                  funcion_evaluacion: Callable) -> ResultadoOptimizacion:
        """Realiza optimización por random search"""
        tiempo_inicio = time.time()
        
        print(f"Optimizando hiperparámetros con Random Search...")
        print(f"  Iteraciones: {self.n_iteraciones}")
        print(f"  Parámetros: {list(self.rango_busqueda.keys())}")
        
        mejor_score = float('-inf')
        mejor_configuracion = {}
        historial = []
        
        # Evalúa configuraciones aleatorias
        for i in range(self.n_iteraciones):
            # Genera configuración aleatoria
            config = self.generar_configuracion_aleatoria()
            
            print(f"  Iteración {i + 1}/{self.n_iteraciones}: {config}")
            
            try:
                # Evalúa la configuración
                score = self._evaluar_configuracion(X, y, config, funcion_evaluacion)
                
                # Guarda en historial
                resultado_evaluacion = {
                    'iteracion': i + 1,
                    'configuracion': config.copy(),
                    'score': score,
                    'tiempo_evaluacion': 0.0
                }
                historial.append(resultado_evaluacion)
                
                # Actualiza mejor configuración
                if score > mejor_score:
                    mejor_score = score
                    mejor_configuracion = config.copy()
                    print(f"    ✓ Nuevo mejor score: {score:.4f}")
                
            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue
        
        tiempo_optimizacion = time.time() - tiempo_inicio
        
        # Calcula estadísticas
        scores = [r['score'] for r in historial if 'score' in r]
        estadisticas = {
            'score_promedio': sum(scores) / len(scores) if scores else 0.0,
            'score_std': math.sqrt(sum((s - sum(scores)/len(scores))**2 for s in scores) / len(scores) if scores else 0.0,
            'score_min': min(scores) if scores else 0.0,
            'score_max': max(scores) if scores else 0.0
        }
        
        resultado = ResultadoOptimizacion(
            mejor_configuracion=mejor_configuracion,
            mejor_score=mejor_score,
            historial_optimizacion=historial,
            tiempo_optimizacion=tiempo_optimizacion,
            n_evaluaciones=self.n_iteraciones,
            convergencia=True,
            estadisticas=estadisticas
        )
        
        return resultado
    
    def _evaluar_configuracion(self, X: List[List[float]], y: List[int], 
                              config: Dict[str, Any], funcion_evaluacion: Callable) -> float:
        """Evalúa una configuración específica usando validación cruzada"""
        scores_cv = []
        
        # Validación cruzada simple
        n_muestras = len(X)
        fold_size = n_muestras // self.cv_folds
        
        for fold in range(self.cv_folds):
            # Divide datos en train/validation
            inicio_val = fold * fold_size
            fin_val = inicio_val + fold_size if fold < self.cv_folds - 1 else n_muestras
            
            X_val = X[inicio_val:fin_val]
            y_val = y[inicio_val:fin_val]
            
            X_train = X[:inicio_val] + X[fin_val:]
            y_train = y[:inicio_val] + y[fin_val:]
            
            # Evalúa con la configuración
            score = funcion_evaluacion(X_train, y_train, X_val, y_val, config)
            scores_cv.append(score)
        
        # Retorna el score promedio
        return sum(scores_cv) / len(scores_cv)

class OptimizadorBayesiano:
    """Optimización bayesiana usando modelo de probabilidad"""
    
    def __init__(self, config: ConfiguracionHiperparametros):
        self.config = config
        self.rango_busqueda = config.rango_busqueda or {}
        self.n_iteraciones = config.n_iteraciones
        self.cv_folds = config.cv_folds
        self.metricas_evaluacion = config.metricas_evaluacion or ['accuracy']
        self.random_state = config.random_state
        random.seed(self.random_state)
        
        # Modelo de probabilidad simple (Gaussian Process simplificado)
        self.historial_scores = []
        self.historial_configs = []
        
    def optimizar(self, X: List[List[float]], y: List[int], 
                  funcion_evaluacion: Callable) -> ResultadoOptimizacion:
        """Realiza optimización bayesiana"""
        tiempo_inicio = time.time()
        
        print(f"Optimizando hiperparámetros con Optimización Bayesiana...")
        print(f"  Iteraciones: {self.n_iteraciones}")
        print(f"  Parámetros: {list(self.rango_busqueda.keys())}")
        
        mejor_score = float('-inf')
        mejor_configuracion = {}
        historial = []
        
        # Primera iteración: configuración aleatoria
        config_inicial = self._generar_configuracion_aleatoria()
        score_inicial = self._evaluar_configuracion(X, y, config_inicial, funcion_evaluacion)
        
        self.historial_configs.append(config_inicial)
        self.historial_scores.append(score_inicial)
        
        historial.append({
            'iteracion': 1,
            'configuracion': config_inicial.copy(),
            'score': score_inicial,
            'metodo': 'aleatorio'
        })
        
        if score_inicial > mejor_score:
            mejor_score = score_inicial
            mejor_configuracion = config_inicial.copy()
        
        # Iteraciones posteriores: optimización bayesiana
        for i in range(1, self.n_iteraciones):
            # Genera siguiente configuración usando el modelo
            siguiente_config = self._generar_siguiente_configuracion()
            
            print(f"  Iteración {i + 1}/{self.n_iteraciones}: {siguiente_config}")
            
            try:
                # Evalúa la configuración
                score = self._evaluar_configuracion(X, y, siguiente_config, funcion_evaluacion)
                
                # Actualiza historial
                self.historial_configs.append(siguiente_config)
                self.historial_scores.append(score)
                
                resultado_evaluacion = {
                    'iteracion': i + 1,
                    'configuracion': siguiente_config.copy(),
                    'score': score,
                    'metodo': 'bayesiano'
                }
                historial.append(resultado_evaluacion)
                
                # Actualiza mejor configuración
                if score > mejor_score:
                    mejor_score = score
                    mejor_configuracion = siguiente_config.copy()
                    print(f"    ✓ Nuevo mejor score: {score:.4f}")
                
            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue
        
        tiempo_optimizacion = time.time() - tiempo_inicio
        
        # Calcula estadísticas
        scores = [r['score'] for r in historial if 'score' in r]
        estadisticas = {
            'score_promedio': sum(scores) / len(scores) if scores else 0.0,
            'score_std': math.sqrt(sum((s - sum(scores)/len(scores))**2 for s in scores) / len(scores) if scores else 0.0,
            'score_min': min(scores) if scores else 0.0,
            'score_max': max(scores) if scores else 0.0,
            'mejora_relativa': (mejor_score - scores[0]) / abs(scores[0]) if scores and scores[0] != 0 else 0.0
        }
        
        resultado = ResultadoOptimizacion(
            mejor_configuracion=mejor_configuracion,
            mejor_score=mejor_score,
            historial_optimizacion=historial,
            tiempo_optimizacion=tiempo_optimizacion,
            n_evaluaciones=self.n_iteraciones,
            convergencia=True,
            estadisticas=estadisticas
        )
        
        return resultado
    
    def _generar_configuracion_aleatoria(self) -> Dict[str, Any]:
        """Genera una configuración aleatoria inicial"""
        config = {}
        
        for param, valores in self.rango_busqueda.items():
            if isinstance(valores, list):
                config[param] = random.choice(valores)
            elif isinstance(valores, tuple) and len(valores) == 2:
                if isinstance(valores[0], int):
                    config[param] = random.randint(valores[0], valores[1])
                else:
                    config[param] = random.uniform(valores[0], valores[1])
        
        return config
    
    def _generar_siguiente_configuracion(self) -> Dict[str, Any]:
        """Genera la siguiente configuración usando el modelo bayesiano"""
        if len(self.historial_scores) < 2:
            return self._generar_configuracion_aleatoria()
        
        # Modelo simple: explora cerca de las mejores configuraciones
        mejor_idx = self.historial_scores.index(max(self.historial_scores))
        mejor_config = self.historial_configs[mejor_idx]
        
        # Genera variaciones de la mejor configuración
        nueva_config = {}
        for param, valor in mejor_config.items():
            if param in self.rango_busqueda:
                valores = self.rango_busqueda[param]
                
                if isinstance(valores, list):
                    # Para parámetros discretos, explora valores cercanos
                    idx_actual = valores.index(valor)
                    idx_nuevo = max(0, min(len(valores) - 1, idx_actual + random.choice([-1, 0, 1])))
                    nueva_config[param] = valores[idx_nuevo]
                elif isinstance(valores, tuple) and len(valores) == 2:
                    # Para parámetros continuos, explora cerca del valor actual
                    rango = valores[1] - valores[0]
                    perturbacion = rango * 0.1 * random.uniform(-1, 1)
                    nuevo_valor = valor + perturbacion
                    nuevo_valor = max(valores[0], min(valores[1], nuevo_valor))
                    
                    if isinstance(valores[0], int):
                        nueva_config[param] = int(nuevo_valor)
                    else:
                        nueva_config[param] = nuevo_valor
                else:
                    nueva_config[param] = valor
            else:
                nueva_config[param] = valor
        
        return nueva_config
    
    def _evaluar_configuracion(self, X: List[List[float]], y: List[int], 
                              config: Dict[str, Any], funcion_evaluacion: Callable) -> float:
        """Evalúa una configuración específica usando validación cruzada"""
        scores_cv = []
        
        # Validación cruzada simple
        n_muestras = len(X)
        fold_size = n_muestras // self.cv_folds
        
        for fold in range(self.cv_folds):
            # Divide datos en train/validation
            inicio_val = fold * fold_size
            fin_val = inicio_val + fold_size if fold < self.cv_folds - 1 else n_muestras
            
            X_val = X[inicio_val:fin_val]
            y_val = y[inicio_val:fin_val]
            
            X_train = X[:inicio_val] + X[fin_val:]
            y_train = y[:inicio_val] + y[fin_val:]
            
            # Evalúa con la configuración
            score = funcion_evaluacion(X_train, y_train, X_val, y_val, config)
            scores_cv.append(score)
        
        # Retorna el score promedio
        return sum(scores_cv) / len(scores_cv)

class OptimizadorGenetico:
    """Optimización genética de hiperparámetros"""
    
    def __init__(self, config: ConfiguracionHiperparametros):
        self.config = config
        self.rango_busqueda = config.rango_busqueda or {}
        self.n_iteraciones = config.n_iteraciones
        self.cv_folds = config.cv_folds
        self.metricas_evaluacion = config.metricas_evaluacion or ['accuracy']
        self.random_state = config.random_state
        random.seed(self.random_state)
        
        # Parámetros del algoritmo genético
        self.tamano_poblacion = 10
        self.probabilidad_mutacion = 0.1
        self.probabilidad_cruce = 0.8
        
    def optimizar(self, X: List[List[float]], y: List[int], 
                  funcion_evaluacion: Callable) -> ResultadoOptimizacion:
        """Realiza optimización genética"""
        tiempo_inicio = time.time()
        
        print(f"Optimizando hiperparámetros con Algoritmo Genético...")
        print(f"  Generaciones: {self.n_iteraciones}")
        print(f"  Tamaño población: {self.tamano_poblacion}")
        print(f"  Parámetros: {list(self.rango_busqueda.keys())}")
        
        # Inicializa población
        poblacion = self._inicializar_poblacion()
        historial = []
        mejor_score_global = float('-inf')
        mejor_configuracion_global = {}
        
        # Evolución de la población
        for generacion in range(self.n_iteraciones):
            print(f"  Generación {generacion + 1}/{self.n_iteraciones}")
            
            # Evalúa población actual
            fitness_poblacion = []
            for individuo in poblacion:
                try:
                    score = self._evaluar_configuracion(X, y, individuo, funcion_evaluacion)
                    fitness_poblacion.append((individuo, score))
                    
                    # Actualiza mejor global
                    if score > mejor_score_global:
                        mejor_score_global = score
                        mejor_configuracion_global = individuo.copy()
                        print(f"    ✓ Nuevo mejor score: {score:.4f}")
                        
                except Exception as e:
                    print(f"    ✗ Error evaluando individuo: {e}")
                    fitness_poblacion.append((individuo, float('-inf')))
            
            # Guarda mejor individuo de la generación
            mejor_individuo_gen = max(fitness_poblacion, key=lambda x: x[1])
            historial.append({
                'generacion': generacion + 1,
                'mejor_configuracion': mejor_individuo_gen[0].copy(),
                'mejor_score': mejor_individuo_gen[1],
                'score_promedio': sum(f[1] for f in fitness_poblacion) / len(fitness_poblacion)
            })
            
            # Selecciona padres para la siguiente generación
            padres = self._seleccionar_padres(fitness_poblacion)
            
            # Genera nueva población
            nueva_poblacion = []
            for _ in range(self.tamano_poblacion):
                if random.random() < self.probabilidad_cruce and len(padres) >= 2:
                    # Cruce
                    padre1, padre2 = random.sample(padres, 2)
                    hijo = self._cruzar_individuos(padre1, padre2)
                else:
                    # Clonación
                    hijo = random.choice(padres).copy()
                
                # Mutación
                if random.random() < self.probabilidad_mutacion:
                    hijo = self._mutar_individuo(hijo)
                
                nueva_poblacion.append(hijo)
            
            poblacion = nueva_poblacion
        
        tiempo_optimizacion = time.time() - tiempo_inicio
        
        # Calcula estadísticas
        scores = [h['mejor_score'] for h in historial]
        estadisticas = {
            'score_promedio': sum(scores) / len(scores) if scores else 0.0,
            'score_std': math.sqrt(sum((s - sum(scores)/len(scores))**2 for s in scores) / len(scores) if scores else 0.0,
            'score_min': min(scores) if scores else 0.0,
            'score_max': max(scores) if scores else 0.0,
            'mejora_evolucion': (mejor_score_global - scores[0]) / abs(scores[0]) if scores and scores[0] != 0 else 0.0
        }
        
        resultado = ResultadoOptimizacion(
            mejor_configuracion=mejor_configuracion_global,
            mejor_score=mejor_score_global,
            historial_optimizacion=historial,
            tiempo_optimizacion=tiempo_optimizacion,
            n_evaluaciones=self.n_iteraciones * self.tamano_poblacion,
            convergencia=True,
            estadisticas=estadisticas
        )
        
        return resultado
    
    def _inicializar_poblacion(self) -> List[Dict[str, Any]]:
        """Inicializa la población con configuraciones aleatorias"""
        poblacion = []
        
        for _ in range(self.tamano_poblacion):
            individuo = {}
            for param, valores in self.rango_busqueda.items():
                if isinstance(valores, list):
                    individuo[param] = random.choice(valores)
                elif isinstance(valores, tuple) and len(valores) == 2:
                    if isinstance(valores[0], int):
                        individuo[param] = random.randint(valores[0], valores[1])
                    else:
                        individuo[param] = random.uniform(valores[0], valores[1])
            
            poblacion.append(individuo)
        
        return poblacion
    
    def _seleccionar_padres(self, fitness_poblacion: List[Tuple[Dict, float]]) -> List[Dict[str, Any]]:
        """Selecciona padres usando selección por torneo"""
        padres = []
        
        for _ in range(self.tamano_poblacion):
            # Selección por torneo
            torneo = random.sample(fitness_poblacion, 3)
            ganador = max(torneo, key=lambda x: x[1])
            padres.append(ganador[0])
        
        return padres
    
    def _cruzar_individuos(self, padre1: Dict[str, Any], padre2: Dict[str, Any]) -> Dict[str, Any]:
        """Cruza dos individuos para crear un hijo"""
        hijo = {}
        
        for param in self.rango_busqueda.keys():
            if random.random() < 0.5:
                hijo[param] = padre1[param]
            else:
                hijo[param] = padre2[param]
        
        return hijo
    
    def _mutar_individuo(self, individuo: Dict[str, Any]) -> Dict[str, Any]:
        """Muta un individuo"""
        individuo_mutado = individuo.copy()
        
        for param, valores in self.rango_busqueda.items():
            if random.random() < 0.3:  # 30% de probabilidad de mutar cada parámetro
                if isinstance(valores, list):
                    individuo_mutado[param] = random.choice(valores)
                elif isinstance(valores, tuple) and len(valores) == 2:
                    if isinstance(valores[0], int):
                        individuo_mutado[param] = random.randint(valores[0], valores[1])
                    else:
                        individuo_mutado[param] = random.uniform(valores[0], valores[1])
        
        return individuo_mutado
    
    def _evaluar_configuracion(self, X: List[List[float]], y: List[int], 
                              config: Dict[str, Any], funcion_evaluacion: Callable) -> float:
        """Evalúa una configuración específica usando validación cruzada"""
        scores_cv = []
        
        # Validación cruzada simple
        n_muestras = len(X)
        fold_size = n_muestras // self.cv_folds
        
        for fold in range(self.cv_folds):
            # Divide datos en train/validation
            inicio_val = fold * fold_size
            fin_val = inicio_val + fold_size if fold < self.cv_folds - 1 else n_muestras
            
            X_val = X[inicio_val:fin_val]
            y_val = y[inicio_val:fin_val]
            
            X_train = X[:inicio_val] + X[fin_val:]
            y_train = y[:inicio_val] + y[fin_val:]
            
            # Evalúa con la configuración
            score = funcion_evaluacion(X_train, y_train, X_val, y_val, config)
            scores_cv.append(score)
        
        # Retorna el score promedio
        return sum(scores_cv) / len(scores_cv)

class FuncionEvaluacionSVM:
    """Función de evaluación para SVM"""
    
    def __init__(self):
        pass
    
    def evaluar_svm(self, X_train: List[List[float]], y_train: List[int], 
                    X_val: List[List[float]], y_val: List[int], 
                    config: Dict[str, Any]) -> float:
        """Evalúa una configuración de SVM"""
        try:
            # Crea SVM con la configuración
            from svm_multiclase import SVMClasificadorBinario
            
            svm = SVMClasificadorBinario(
                C=config.get('C', 1.0),
                gamma=config.get('gamma', 1.0),
                max_iter=100,  # Reducido para optimización
                tol=1e-3
            )
            
            # Entrena
            svm.entrenar(X_train, y_train, config.get('kernel_func', 'rbf'))
            
            # Predice
            predicciones = []
            for x in X_val:
                pred = svm.predecir(x, config.get('kernel_func', 'rbf'))
                predicciones.append(pred)
            
            # Calcula accuracy
            correctos = sum(1 for i in range(len(y_val)) if predicciones[i] == y_val[i])
            accuracy = correctos / len(y_val)
            
            return accuracy
            
        except Exception as e:
            print(f"Error evaluando SVM: {e}")
            return 0.0

class ComparadorOptimizadores:
    """Compara diferentes métodos de optimización"""
    
    def __init__(self):
        pass
    
    def comparar_optimizadores(self, X: List[List[float]], y: List[int]) -> Dict[str, ResultadoOptimizacion]:
        """Compara diferentes métodos de optimización"""
        resultados = {}
        
        # Configuración de rangos de búsqueda
        rango_busqueda = {
            'C': [0.1, 1.0, 10.0],
            'gamma': [0.01, 0.1, 1.0],
            'kernel_func': ['rbf', 'lineal', 'polinomial']
        }
        
        # Configuraciones de optimizadores
        configuraciones = [
            ("Grid Search", ConfiguracionHiperparametros(
                metodo_optimizacion="grid_search",
                rango_busqueda=rango_busqueda,
                cv_folds=3
            )),
            ("Random Search", ConfiguracionHiperparametros(
                metodo_optimizacion="random_search",
                rango_busqueda=rango_busqueda,
                n_iteraciones=20,
                cv_folds=3
            )),
            ("Optimización Bayesiana", ConfiguracionHiperparametros(
                metodo_optimizacion="bayesian",
                rango_busqueda=rango_busqueda,
                n_iteraciones=20,
                cv_folds=3
            )),
            ("Algoritmo Genético", ConfiguracionHiperparametros(
                metodo_optimizacion="genetic",
                rango_busqueda=rango_busqueda,
                n_iteraciones=10,
                cv_folds=3
            ))
        ]
        
        print(f"Comparando {len(configuraciones)} métodos de optimización...")
        
        # Función de evaluación
        evaluador = FuncionEvaluacionSVM()
        
        for nombre, config in configuraciones:
            print(f"\n  Evaluando: {nombre}")
            
            try:
                if config.metodo_optimizacion == "grid_search":
                    optimizador = OptimizadorGridSearch(config)
                elif config.metodo_optimizacion == "random_search":
                    optimizador = OptimizadorRandomSearch(config)
                elif config.metodo_optimizacion == "bayesian":
                    optimizador = OptimizadorBayesiano(config)
                elif config.metodo_optimizacion == "genetic":
                    optimizador = OptimizadorGenetico(config)
                else:
                    continue
                
                resultado = optimizador.optimizar(X, y, evaluador.evaluar_svm)
                resultados[nombre] = resultado
                
                print(f"    ✓ Optimizado en {resultado.tiempo_optimizacion:.4f}s")
                print(f"    ✓ Mejor score: {resultado.mejor_score:.4f}")
                print(f"    ✓ Evaluaciones: {resultado.n_evaluaciones}")
                
            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue
        
        return resultados
    
    def generar_reporte_comparacion(self, resultados: Dict[str, ResultadoOptimizacion]) -> str:
        """Genera un reporte de comparación de optimizadores"""
        if not resultados:
            return "No hay resultados para comparar"
        
        reporte = "=== REPORTE DE COMPARACIÓN DE OPTIMIZADORES ===\n\n"
        
        # Tabla de resultados
        reporte += "RESULTADOS POR OPTIMIZADOR:\n"
        reporte += "-" * 120 + "\n"
        reporte += f"{'Optimizador':<20} {'Mejor Score':<15} {'Tiempo (s)':<12} "
        reporte += f"{'Evaluaciones':<15} {'Convergencia':<12} {'Mejor Config':<30}\n"
        reporte += "-" * 120 + "\n"
        
        for nombre, resultado in resultados.items():
            # Formatea mejor configuración
            config_str = ", ".join([f"{k}={v}" for k, v in resultado.mejor_configuracion.items()])
            if len(config_str) > 28:
                config_str = config_str[:25] + "..."
            
            reporte += f"{nombre:<20} {resultado.mejor_score:<15.4f} {resultado.tiempo_optimizacion:<12.4f} "
            reporte += f"{resultado.n_evaluaciones:<15} {str(resultado.convergencia):<12} {config_str:<30}\n"
        
        reporte += "\n" + "="*120 + "\n\n"
        
        # Análisis de rendimiento
        reporte += "ANÁLISIS DE RENDIMIENTO:\n"
        
        # Mejor score
        mejor_score = max(resultados.items(), key=lambda x: x[1].mejor_score)
        reporte += f"- Mejor score: {mejor_score[0]} ({mejor_score[1].mejor_score:.4f})\n"
        
        # Más rápido
        mas_rapido = min(resultados.items(), key=lambda x: x[1].tiempo_optimizacion)
        reporte += f"- Más rápido: {mas_rapido[0]} ({mas_rapido[1].tiempo_optimizacion:.4f}s)\n"
        
        # Más eficiente (score por evaluación)
        eficiencia = {}
        for nombre, resultado in resultados.items():
            if resultado.n_evaluaciones > 0:
                eficiencia[nombre] = resultado.mejor_score / resultado.n_evaluaciones
        
        if eficiencia:
            mas_eficiente = max(eficiencia.items(), key=lambda x: x[1])
            reporte += f"- Más eficiente: {mas_eficiente[0]} ({mas_eficiente[1]:.6f} score/eval)\n"
        
        # Análisis de convergencia
        convergencias = sum(1 for r in resultados.values() if r.convergencia)
        reporte += f"- Optimizadores que convergieron: {convergencias}/{len(resultados)}\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== OPTIMIZACIÓN DE HIPERPARÁMETROS IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo
    X = [
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
        [6, 7], [7, 8], [8, 9], [9, 10], [10, 11],
        [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]
    ]
    y = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1, 1, 1, 1, 1, 1]
    
    print("1. COMPARACIÓN DE MÉTODOS DE OPTIMIZACIÓN:")
    
    # Comparador
    comparador = ComparadorOptimizadores()
    resultados = comparador.comparar_optimizadores(X, y)
    
    print("\n" + "="*80)
    
    print("\n2. REPORTE DE COMPARACIÓN:")
    
    # Genera reporte
    reporte = comparador.generar_reporte_comparacion(resultados)
    print(reporte)
    
    print("\n" + "="*80)
    
    print("\n3. ANÁLISIS DETALLADO DEL MEJOR OPTIMIZADOR:")
    
    # Selecciona el mejor optimizador por score
    mejor_optimizador = max(resultados.items(), key=lambda x: x[1].mejor_score)
    nombre, resultado = mejor_optimizador
    
    print(f"Mejor optimizador: {nombre}")
    print(f"Mejor configuración: {resultado.mejor_configuracion}")
    print(f"Mejor score: {resultado.mejor_score:.4f}")
    print(f"Tiempo de optimización: {resultado.tiempo_optimizacion:.4f}s")
    print(f"Número de evaluaciones: {resultado.n_evaluaciones}")
    
    # Muestra estadísticas
    print(f"\nEstadísticas:")
    for key, value in resultado.estadisticas.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")
    
    print("\n" + "="*80)
    print("✓ Optimización de hiperparámetros implementada exitosamente")
    print("✓ Grid Search implementado")
    print("✓ Random Search implementado")
    print("✓ Optimización Bayesiana implementada")
    print("✓ Algoritmo Genético implementado")
    print("✓ Comparación de métodos completada")
    print("✓ Reportes de análisis generados")

