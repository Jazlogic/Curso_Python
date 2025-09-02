"""
Clase 11: Algoritmos de Optimización Avanzados - Optimización No Convexa
=========================================================================

Este archivo implementa algoritmos de optimización para problemas no convexos,
incluyendo Simulated Annealing, algoritmos genéticos y optimización bayesiana.

Autor: Curso de Machine Learning Completo
"""

import numpy as np
from typing import List, Tuple, Dict, Any, Callable
from dataclasses import dataclass
from fundamentos_optimizacion import ProblemaOptimizacion, ResultadoOptimizacion
import random

@dataclass
class ConfiguracionSimulatedAnnealing:
    """Configuración para Simulated Annealing."""
    temperatura_inicial: float = 100.0
    temperatura_final: float = 0.1
    factor_enfriamiento: float = 0.95
    iteraciones_por_temperatura: int = 10
    max_iteraciones: int = 1000

class SimulatedAnnealing:
    """Implementación del algoritmo Simulated Annealing."""
    
    def __init__(self, config: ConfiguracionSimulatedAnnealing):
        self.config = config
        self.historial = {'x': [], 'f': [], 'temperatura': [], 'aceptaciones': []}
    
    def optimizar(self, problema: ProblemaOptimizacion, x0: np.ndarray) -> ResultadoOptimizacion:
        """Optimizar usando Simulated Annealing."""
        import time
        inicio = time.time()
        
        x_actual = x0.copy()
        f_actual = problema.funcion_objetivo(x_actual)
        
        x_mejor = x_actual.copy()
        f_mejor = f_actual
        
        temperatura = self.config.temperatura_inicial
        iteracion_total = 0
        aceptaciones = 0
        
        while temperatura > self.config.temperatura_final and iteracion_total < self.config.max_iteraciones:
            for _ in range(self.config.iteraciones_por_temperatura):
                # Generar vecino
                x_vecino = self._generar_vecino(x_actual)
                f_vecino = problema.funcion_objetivo(x_vecino)
                
                # Calcular diferencia de energía
                delta_e = f_vecino - f_actual
                
                # Criterio de aceptación
                if delta_e < 0 or random.random() < np.exp(-delta_e / temperatura):
                    x_actual = x_vecino
                    f_actual = f_vecino
                    aceptaciones += 1
                    
                    # Actualizar mejor solución
                    if f_actual < f_mejor:
                        x_mejor = x_actual.copy()
                        f_mejor = f_actual
                
                # Guardar historial
                self.historial['x'].append(x_actual.copy())
                self.historial['f'].append(f_actual)
                self.historial['temperatura'].append(temperatura)
                self.historial['aceptaciones'].append(aceptaciones)
                
                iteracion_total += 1
            
            # Enfriar
            temperatura *= self.config.factor_enfriamiento
        
        tiempo_total = time.time() - inicio
        
        return ResultadoOptimizacion(
            optimo=x_mejor,
            valor_optimo=f_mejor,
            convergio=iteracion_total < self.config.max_iteraciones,
            iteraciones=iteracion_total,
            tiempo_ejecucion=tiempo_total,
            historial=self.historial
        )
    
    def _generar_vecino(self, x: np.ndarray) -> np.ndarray:
        """Generar vecino usando distribución normal."""
        ruido = np.random.normal(0, 0.1, x.shape)
        return x + ruido

@dataclass
class ConfiguracionAlgoritmoGenetico:
    """Configuración para algoritmo genético."""
    tamano_poblacion: int = 50
    probabilidad_cruce: float = 0.8
    probabilidad_mutacion: float = 0.1
    max_generaciones: int = 100
    elite_size: int = 5

class AlgoritmoGenetico:
    """Implementación de algoritmo genético para optimización."""
    
    def __init__(self, config: ConfiguracionAlgoritmoGenetico):
        self.config = config
        self.historial = {'mejor_fitness': [], 'promedio_fitness': [], 'diversidad': []}
    
    def optimizar(self, problema: ProblemaOptimizacion, 
                  dominio: List[Tuple[float, float]]) -> ResultadoOptimizacion:
        """Optimizar usando algoritmo genético."""
        import time
        inicio = time.time()
        
        # Inicializar población
        poblacion = self._inicializar_poblacion(dominio)
        
        for generacion in range(self.config.max_generaciones):
            # Evaluar fitness
            fitness = [self._calcular_fitness(problema, individuo) for individuo in poblacion]
            
            # Guardar historial
            mejor_fitness = max(fitness)
            promedio_fitness = np.mean(fitness)
            diversidad = self._calcular_diversidad(poblacion)
            
            self.historial['mejor_fitness'].append(mejor_fitness)
            self.historial['promedio_fitness'].append(promedio_fitness)
            self.historial['diversidad'].append(diversidad)
            
            # Selección
            poblacion = self._seleccion(poblacion, fitness)
            
            # Cruce
            poblacion = self._cruce(poblacion)
            
            # Mutación
            poblacion = self._mutacion(poblacion, dominio)
            
            # Verificar convergencia
            if diversidad < 0.01:
                break
        
        # Encontrar mejor individuo
        fitness_final = [self._calcular_fitness(problema, individuo) for individuo in poblacion]
        mejor_idx = np.argmax(fitness_final)
        x_optimo = poblacion[mejor_idx]
        
        tiempo_total = time.time() - inicio
        
        return ResultadoOptimizacion(
            optimo=x_optimo,
            valor_optimo=problema.funcion_objetivo(x_optimo),
            convergio=generacion < self.config.max_generaciones - 1,
            iteraciones=generacion + 1,
            tiempo_ejecucion=tiempo_total,
            historial=self.historial
        )
    
    def _inicializar_poblacion(self, dominio: List[Tuple[float, float]]) -> List[np.ndarray]:
        """Inicializar población aleatoria."""
        poblacion = []
        for _ in range(self.config.tamano_poblacion):
            individuo = np.array([
                random.uniform(dom[0], dom[1]) for dom in dominio
            ])
            poblacion.append(individuo)
        return poblacion
    
    def _calcular_fitness(self, problema: ProblemaOptimizacion, individuo: np.ndarray) -> float:
        """Calcular fitness (mayor es mejor)."""
        # Convertir problema de minimización a maximización
        return -problema.funcion_objetivo(individuo)
    
    def _seleccion(self, poblacion: List[np.ndarray], 
                   fitness: List[float]) -> List[np.ndarray]:
        """Selección por torneo."""
        nueva_poblacion = []
        
        # Elitismo: mantener mejores individuos
        indices_elite = np.argsort(fitness)[-self.config.elite_size:]
        for idx in indices_elite:
            nueva_poblacion.append(poblacion[idx].copy())
        
        # Selección por torneo para el resto
        while len(nueva_poblacion) < self.config.tamano_poblacion:
            # Torneo de 3 individuos
            candidatos = random.sample(range(len(poblacion)), 3)
            ganador = max(candidatos, key=lambda i: fitness[i])
            nueva_poblacion.append(poblacion[ganador].copy())
        
        return nueva_poblacion
    
    def _cruce(self, poblacion: List[np.ndarray]) -> List[np.ndarray]:
        """Operador de cruce."""
        nueva_poblacion = []
        
        for i in range(0, len(poblacion), 2):
            if i + 1 < len(poblacion) and random.random() < self.config.probabilidad_cruce:
                # Cruce uniforme
                hijo1, hijo2 = self._cruce_uniforme(poblacion[i], poblacion[i + 1])
                nueva_poblacion.extend([hijo1, hijo2])
            else:
                nueva_poblacion.extend([poblacion[i].copy(), poblacion[i + 1].copy()])
        
        return nueva_poblacion
    
    def _cruce_uniforme(self, padre1: np.ndarray, padre2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Cruce uniforme entre dos padres."""
        mascara = np.random.random(len(padre1)) < 0.5
        
        hijo1 = np.where(mascara, padre1, padre2)
        hijo2 = np.where(mascara, padre2, padre1)
        
        return hijo1, hijo2
    
    def _mutacion(self, poblacion: List[np.ndarray], 
                  dominio: List[Tuple[float, float]]) -> List[np.ndarray]:
        """Operador de mutación."""
        for individuo in poblacion:
            if random.random() < self.config.probabilidad_mutacion:
                # Mutación gaussiana
                idx = random.randint(0, len(individuo) - 1)
                ruido = np.random.normal(0, 0.1)
                individuo[idx] += ruido
                
                # Mantener dentro del dominio
                individuo[idx] = np.clip(individuo[idx], dominio[idx][0], dominio[idx][1])
        
        return poblacion
    
    def _calcular_diversidad(self, poblacion: List[np.ndarray]) -> float:
        """Calcular diversidad de la población."""
        if len(poblacion) < 2:
            return 0.0
        
        centroide = np.mean(poblacion, axis=0)
        distancias = [np.linalg.norm(individuo - centroide) for individuo in poblacion]
        return np.mean(distancias)

class OptimizacionBayesiana:
    """Implementación básica de optimización bayesiana."""
    
    def __init__(self, n_inicial: int = 5, n_iteraciones: int = 20):
        self.n_inicial = n_inicial
        self.n_iteraciones = n_iteraciones
        self.X_observado = []
        self.y_observado = []
        self.historial = {'x': [], 'y': [], 'acquisicion': []}
    
    def optimizar(self, problema: ProblemaOptimizacion, 
                  dominio: List[Tuple[float, float]]) -> ResultadoOptimizacion:
        """Optimizar usando optimización bayesiana."""
        import time
        inicio = time.time()
        
        # Muestreo inicial aleatorio
        for _ in range(self.n_inicial):
            x = np.array([random.uniform(dom[0], dom[1]) for dom in dominio])
            y = problema.funcion_objetivo(x)
            
            self.X_observado.append(x)
            self.y_observado.append(y)
            
            self.historial['x'].append(x.copy())
            self.historial['y'].append(y)
        
        # Iteraciones de optimización bayesiana
        for iteracion in range(self.n_iteraciones):
            # Encontrar siguiente punto usando función de adquisición
            x_next = self._seleccionar_siguiente_punto(dominio)
            y_next = problema.funcion_objetivo(x_next)
            
            # Actualizar observaciones
            self.X_observado.append(x_next)
            self.y_observado.append(y_next)
            
            self.historial['x'].append(x_next.copy())
            self.historial['y'].append(y_next)
        
        # Encontrar mejor punto
        mejor_idx = np.argmin(self.y_observado)
        x_optimo = self.X_observado[mejor_idx]
        y_optimo = self.y_observado[mejor_idx]
        
        tiempo_total = time.time() - inicio
        
        return ResultadoOptimizacion(
            optimo=x_optimo,
            valor_optimo=y_optimo,
            convergio=True,
            iteraciones=self.n_inicial + self.n_iteraciones,
            tiempo_ejecucion=tiempo_total,
            historial=self.historial
        )
    
    def _seleccionar_siguiente_punto(self, dominio: List[Tuple[float, float]]) -> np.ndarray:
        """Seleccionar siguiente punto usando función de adquisición UCB."""
        # Generar candidatos
        n_candidatos = 100
        candidatos = []
        
        for _ in range(n_candidatos):
            x = np.array([random.uniform(dom[0], dom[1]) for dom in dominio])
            candidatos.append(x)
        
        # Calcular función de adquisición UCB
        valores_acquisicion = []
        for x in candidatos:
            # UCB simple: μ(x) + κ * σ(x)
            # En implementación real se usaría un modelo gaussiano
            mu = self._prediccion_media(x)
            sigma = self._prediccion_incertidumbre(x)
            ucb = mu + 2.0 * sigma  # κ = 2.0
            valores_acquisicion.append(ucb)
        
        # Seleccionar punto con mayor UCB
        mejor_idx = np.argmax(valores_acquisicion)
        return candidatos[mejor_idx]
    
    def _prediccion_media(self, x: np.ndarray) -> float:
        """Predicción de media (simplificada)."""
        if not self.X_observado:
            return 0.0
        
        # Predicción simple basada en vecinos más cercanos
        distancias = [np.linalg.norm(x - x_obs) for x_obs in self.X_observado]
        pesos = 1.0 / (np.array(distancias) + 1e-8)
        pesos = pesos / np.sum(pesos)
        
        return np.sum(pesos * np.array(self.y_observado))
    
    def _prediccion_incertidumbre(self, x: np.ndarray) -> float:
        """Predicción de incertidumbre (simplificada)."""
        if not self.X_observado:
            return 1.0
        
        # Incertidumbre basada en distancia al punto más cercano
        distancias = [np.linalg.norm(x - x_obs) for x_obs in self.X_observado]
        distancia_min = min(distancias)
        
        return np.exp(-distancia_min)  # Decaimiento exponencial

class BusquedaPatrones:
    """Implementación del algoritmo Hooke-Jeeves de búsqueda de patrones."""
    
    def __init__(self, paso_inicial: float = 1.0, factor_reduccion: float = 0.5, 
                 tolerancia: float = 1e-6, max_iteraciones: int = 100):
        self.paso_inicial = paso_inicial
        self.factor_reduccion = factor_reduccion
        self.tolerancia = tolerancia
        self.max_iteraciones = max_iteraciones
        self.historial = {'x': [], 'f': [], 'paso': []}
    
    def optimizar(self, problema: ProblemaOptimizacion, x0: np.ndarray) -> ResultadoOptimizacion:
        """Optimizar usando búsqueda de patrones."""
        import time
        inicio = time.time()
        
        x = x0.copy()
        paso = self.paso_inicial
        
        for iteracion in range(self.max_iteraciones):
            # Guardar estado
            self.historial['x'].append(x.copy())
            self.historial['f'].append(problema.funcion_objetivo(x))
            self.historial['paso'].append(paso)
            
            # Búsqueda exploratoria
            x_nuevo = self._busqueda_exploratoria(problema, x, paso)
            
            # Búsqueda de patrones
            if np.linalg.norm(x_nuevo - x) > self.tolerancia:
                x_patron = 2 * x_nuevo - x
                x_patron = self._busqueda_exploratoria(problema, x_patron, paso)
                
                # Actualizar si hay mejora
                if problema.funcion_objetivo(x_patron) < problema.funcion_objetivo(x_nuevo):
                    x = x_patron
                else:
                    x = x_nuevo
            else:
                x = x_nuevo
            
            # Reducir paso si no hay mejora
            if np.linalg.norm(x_nuevo - x) < self.tolerancia:
                paso *= self.factor_reduccion
            
            # Verificar convergencia
            if paso < self.tolerancia:
                break
        
        tiempo_total = time.time() - inicio
        
        return ResultadoOptimizacion(
            optimo=x,
            valor_optimo=problema.funcion_objetivo(x),
            convergio=iteracion < self.max_iteraciones - 1,
            iteraciones=iteracion + 1,
            tiempo_ejecucion=tiempo_total,
            historial=self.historial
        )
    
    def _busqueda_exploratoria(self, problema: ProblemaOptimizacion, 
                              x: np.ndarray, paso: float) -> np.ndarray:
        """Búsqueda exploratoria en direcciones coordenadas."""
        x_actual = x.copy()
        f_actual = problema.funcion_objetivo(x_actual)
        
        for i in range(len(x)):
            # Probar dirección positiva
            x_pos = x_actual.copy()
            x_pos[i] += paso
            f_pos = problema.funcion_objetivo(x_pos)
            
            # Probar dirección negativa
            x_neg = x_actual.copy()
            x_neg[i] -= paso
            f_neg = problema.funcion_objetivo(x_neg)
            
            # Seleccionar mejor dirección
            if f_pos < f_actual:
                x_actual = x_pos
                f_actual = f_pos
            elif f_neg < f_actual:
                x_actual = x_neg
                f_actual = f_neg
        
        return x_actual

# Ejemplo de uso
if __name__ == "__main__":
    print("=== OPTIMIZACIÓN NO CONVEXA ===")
    
    # Función de ejemplo no convexa: Rastrigin
    def funcion_rastrigin(x):
        A = 10
        n = len(x)
        return A * n + sum(x**2 - A * np.cos(2 * np.pi * x))
    
    problema = ProblemaOptimizacion(
        funcion_objetivo=funcion_rastrigin,
        variables=['x1', 'x2']
    )
    
    x0 = np.array([2.0, 2.0])
    dominio = [(-5.12, 5.12), (-5.12, 5.12)]
    
    # Simulated Annealing
    config_sa = ConfiguracionSimulatedAnnealing()
    sa = SimulatedAnnealing(config_sa)
    resultado_sa = sa.optimizar(problema, x0)
    print(f"Simulated Annealing - Óptimo: {resultado_sa.optimo}")
    print(f"Valor óptimo: {resultado_sa.valor_optimo:.6f}")
    
    # Algoritmo Genético
    config_ga = ConfiguracionAlgoritmoGenetico()
    ga = AlgoritmoGenetico(config_ga)
    resultado_ga = ga.optimizar(problema, dominio)
    print(f"\nAlgoritmo Genético - Óptimo: {resultado_ga.optimo}")
    print(f"Valor óptimo: {resultado_ga.valor_optimo:.6f}")
    
    # Optimización Bayesiana
    bo = OptimizacionBayesiana()
    resultado_bo = bo.optimizar(problema, dominio)
    print(f"\nOptimización Bayesiana - Óptimo: {resultado_bo.optimo}")
    print(f"Valor óptimo: {resultado_bo.valor_optimo:.6f}")
    
    # Búsqueda de Patrones
    hj = BusquedaPatrones()
    resultado_hj = hj.optimizar(problema, x0)
    print(f"\nHooke-Jeeves - Óptimo: {resultado_hj.optimo}")
    print(f"Valor óptimo: {resultado_hj.valor_optimo:.6f}")
    
    print("\n✅ Optimización no convexa implementada exitosamente!")

