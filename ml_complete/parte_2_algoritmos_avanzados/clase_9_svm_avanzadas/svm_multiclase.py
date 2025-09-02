# SVM Multiclase Implementación
# Clase 9: Support Vector Machines Avanzadas
# Parte 2: Algoritmos Avanzados

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import random
import time

@dataclass
class ConfiguracionMulticlase:
    """Configuración para SVM multiclase"""
    estrategia: str = "ovo"  # "ovo" (One-vs-One) o "ova" (One-vs-All)
    kernel_func: str = "rbf"  # Tipo de kernel
    C: float = 1.0           # Parámetro de regularización
    gamma: float = 1.0       # Parámetro del kernel
    degree: int = 3          # Grado para kernel polinomial
    coef0: float = 0.0      # Término constante
    max_iter: int = 1000     # Máximo número de iteraciones
    tol: float = 1e-3        # Tolerancia para convergencia

@dataclass
class ResultadoClasificacion:
    """Resultado de clasificación multiclase"""
    prediccion: int
    probabilidades: List[float]
    scores_decision: List[float]
    confianza: float

class SVMClasificadorBinario:
    """Clasificador SVM binario simplificado para usar en multiclase"""
    
    def __init__(self, C: float = 1.0, gamma: float = 1.0, max_iter: int = 1000, tol: float = 1e-3):
        self.C = C
        self.gamma = gamma
        self.max_iter = max_iter
        self.tol = tol
        self.alphas = []
        self.support_vectors = []
        self.support_vector_labels = []
        self.b = 0.0
        self.kernel_cache = {}
        
    def kernel_rbf(self, x1: List[float], x2: List[float]) -> float:
        """Kernel RBF"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        distancia_cuadrada = sum((x1[i] - x2[i]) ** 2 for i in range(len(x1)))
        return math.exp(-self.gamma * distancia_cuadrada)
    
    def kernel_polinomial(self, x1: List[float], x2: List[float]) -> float:
        """Kernel polinomial"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        producto_punto = sum(x1[i] * x2[i] for i in range(len(x1)))
        return (self.gamma * producto_punto + 0.0) ** 3
    
    def kernel_lineal(self, x1: List[float], x2: List[float]) -> float:
        """Kernel lineal"""
        if len(x1) != len(x2):
            raise ValueError("Los vectores deben tener la misma dimensión")
        
        return sum(x1[i] * x2[i] for i in range(len(x1)))
    
    def calcular_kernel(self, x1: List[float], x2: List[float], tipo: str = "rbf") -> float:
        """Calcula el kernel según el tipo especificado"""
        if tipo == "rbf":
            return self.kernel_rbf(x1, x2)
        elif tipo == "polinomial":
            return self.kernel_polinomial(x1, x2)
        elif tipo == "lineal":
            return self.kernel_lineal(x1, x2)
        else:
            raise ValueError(f"Tipo de kernel no válido: {tipo}")
    
    def entrenar(self, X: List[List[float]], y: List[int], tipo_kernel: str = "rbf") -> None:
        """Entrena el clasificador SVM binario"""
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        n_muestras = len(X)
        self.alphas = [0.0] * n_muestras
        self.b = 0.0
        
        # Algoritmo SMO simplificado
        num_cambios = 0
        examine_all = True
        
        while (num_cambios > 0 or examine_all) and num_cambios < self.max_iter:
            num_cambios = 0
            
            if examine_all:
                # Examina todos los ejemplos
                for i in range(n_muestras):
                    if self._examinar_ejemplo(i, X, y, tipo_kernel):
                        num_cambios += 1
                examine_all = False
            else:
                # Examina solo ejemplos no acotados
                for i in range(n_muestras):
                    if 0 < self.alphas[i] < self.C:
                        if self._examinar_ejemplo(i, X, y, tipo_kernel):
                            num_cambios += 1
                
                if num_cambios == 0:
                    examine_all = True
        
        # Guarda vectores de soporte
        self.support_vectors = []
        self.support_vector_labels = []
        
        for i in range(n_muestras):
            if self.alphas[i] > self.tol:
                self.support_vectors.append(X[i])
                self.support_vector_labels.append(y[i])
    
    def _examinar_ejemplo(self, i: int, X: List[List[float]], y: List[int], tipo_kernel: str) -> bool:
        """Examina un ejemplo para posible optimización"""
        Ei = self._calcular_error(i, X, y, tipo_kernel)
        yi = y[i]
        alpha_i = self.alphas[i]
        
        # Verifica condiciones KKT
        r = Ei * yi
        
        if (r < -self.tol and alpha_i < self.C) or (r > self.tol and alpha_i > 0):
            # Busca segundo ejemplo para optimizar
            j = self._seleccionar_segundo_ejemplo(i, X, y, tipo_kernel, Ei)
            if j != -1:
                return self._optimizar_par(i, j, X, y, tipo_kernel)
        
        return False
    
    def _calcular_error(self, i: int, X: List[List[float]], y: List[int], tipo_kernel: str) -> float:
        """Calcula el error para un ejemplo"""
        prediccion = 0.0
        for j in range(len(X)):
            if self.alphas[j] > 0:
                k_ij = self.calcular_kernel(X[i], X[j], tipo_kernel)
                prediccion += self.alphas[j] * y[j] * k_ij
        
        prediccion += self.b
        return prediccion - y[i]
    
    def _seleccionar_segundo_ejemplo(self, i: int, X: List[List[float]], y: List[int], 
                                   tipo_kernel: str, Ei: float) -> int:
        """Selecciona el segundo ejemplo para optimización"""
        n_muestras = len(X)
        Ej = 0.0
        max_delta = 0.0
        j_optimo = -1
        
        for j in range(n_muestras):
            if j != i and self.alphas[j] > 0 and self.alphas[j] < self.C:
                Ej = self._calcular_error(j, X, y, tipo_kernel)
                delta = abs(Ei - Ej)
                
                if delta > max_delta:
                    max_delta = delta
                    j_optimo = j
        
        if j_optimo == -1:
            # Si no encuentra uno bueno, toma uno aleatorio
            for j in range(n_muestras):
                if j != i:
                    j_optimo = j
                    break
        
        return j_optimo
    
    def _optimizar_par(self, i: int, j: int, X: List[List[float]], y: List[int], tipo_kernel: str) -> bool:
        """Optimiza el par de variables alfa"""
        if i == j:
            return False
        
        # Calcula límites para alfa_j
        yi = y[i]
        yj = y[j]
        alpha_i_old = self.alphas[i]
        alpha_j_old = self.alphas[j]
        
        if yi != yj:
            L = max(0, alpha_j_old - alpha_i_old)
            H = min(self.C, self.C + alpha_j_old - alpha_i_old)
        else:
            L = max(0, alpha_i_old + alpha_j_old - self.C)
            H = min(self.C, alpha_i_old + alpha_j_old)
        
        if L == H:
            return False
        
        # Calcula eta (segunda derivada)
        k_ii = self.calcular_kernel(X[i], X[i], tipo_kernel)
        k_jj = self.calcular_kernel(X[j], X[j], tipo_kernel)
        k_ij = self.calcular_kernel(X[i], X[j], tipo_kernel)
        eta = k_ii + k_jj - 2 * k_ij
        
        if eta <= 0:
            return False
        
        # Calcula nuevo alfa_j
        Ei = self._calcular_error(i, X, y, tipo_kernel)
        Ej = self._calcular_error(j, X, y, tipo_kernel)
        
        alpha_j_new = alpha_j_old + yj * (Ei - Ej) / eta
        alpha_j_new = max(L, min(H, alpha_j_new))
        
        if abs(alpha_j_new - alpha_j_old) < self.tol:
            return False
        
        # Calcula nuevo alfa_i
        alpha_i_new = alpha_i_old + yi * yj * (alpha_j_old - alpha_j_new)
        
        # Actualiza alfas
        self.alphas[i] = alpha_i_new
        self.alphas[j] = alpha_j_new
        
        # Actualiza b
        b1 = self.b - Ei - yi * (alpha_i_new - alpha_i_old) * k_ii - yj * (alpha_j_new - alpha_j_old) * k_ij
        b2 = self.b - Ej - yi * (alpha_i_new - alpha_i_old) * k_ij - yj * (alpha_j_new - alpha_j_old) * k_jj
        
        if 0 < alpha_i_new < self.C:
            self.b = b1
        elif 0 < alpha_j_new < self.C:
            self.b = b2
        else:
            self.b = (b1 + b2) / 2
        
        return True
    
    def predecir(self, x: List[float], tipo_kernel: str = "rbf") -> int:
        """Predice la clase de un ejemplo"""
        decision = 0.0
        
        for i in range(len(self.support_vectors)):
            k_ix = self.calcular_kernel(self.support_vectors[i], x, tipo_kernel)
            decision += self.alphas[i] * self.support_vector_labels[i] * k_ix
        
        decision += self.b
        return 1 if decision > 0 else -1
    
    def predecir_score(self, x: List[float], tipo_kernel: str = "rbf") -> float:
        """Predice el score de decisión"""
        decision = 0.0
        
        for i in range(len(self.support_vectors)):
            k_ix = self.calcular_kernel(self.support_vectors[i], x, tipo_kernel)
            decision += self.alphas[i] * self.support_vector_labels[i] * k_ix
        
        decision += self.b
        return decision

class SVMOneVsOne:
    """Implementación de SVM One-vs-One para multiclase"""
    
    def __init__(self, config: ConfiguracionMulticlase):
        self.config = config
        self.clasificadores = {}
        self.clases = []
        self.n_clases = 0
        
    def entrenar(self, X: List[List[float]], y: List[int]) -> None:
        """Entrena el clasificador multiclase One-vs-One"""
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        # Obtiene clases únicas
        self.clases = sorted(list(set(y)))
        self.n_clases = len(self.clases)
        
        if self.n_clases < 2:
            raise ValueError("Se necesitan al menos 2 clases")
        
        print(f"Entrenando SVM One-vs-One para {self.n_clases} clases...")
        
        # Crea clasificadores para cada par de clases
        for i in range(self.n_clases):
            for j in range(i + 1, self.n_clases):
                clase1 = self.clases[i]
                clase2 = self.clases[j]
                
                print(f"  Entrenando clasificador: {clase1} vs {clase2}")
                
                # Filtra datos para este par de clases
                X_par = []
                y_par = []
                
                for k in range(len(X)):
                    if y[k] in [clase1, clase2]:
                        X_par.append(X[k])
                        # Convierte a etiquetas binarias
                        y_binario = 1 if y[k] == clase1 else -1
                        y_par.append(y_binario)
                
                # Entrena clasificador binario
                clasificador = SVMClasificadorBinario(
                    C=self.config.C,
                    gamma=self.config.gamma,
                    max_iter=self.config.max_iter,
                    tol=self.config.tol
                )
                
                clasificador.entrenar(X_par, y_par, self.config.kernel_func)
                
                # Guarda clasificador
                clave = (clase1, clase2)
                self.clasificadores[clave] = clasificador
        
        print(f"✓ Entrenamiento completado. {len(self.clasificadores)} clasificadores creados.")
    
    def predecir(self, x: List[float]) -> int:
        """Predice la clase usando votación"""
        votos = {clase: 0 for clase in self.clases}
        
        # Obtiene predicciones de todos los clasificadores
        for (clase1, clase2), clasificador in self.clasificadores.items():
            prediccion = clasificador.predecir(x, self.config.kernel_func)
            
            if prediccion == 1:
                votos[clase1] += 1
            else:
                votos[clase2] += 1
        
        # Retorna la clase con más votos
        return max(votos.items(), key=lambda x: x[1])[0]
    
    def predecir_proba(self, x: List[float]) -> List[float]:
        """Predice probabilidades usando scores de decisión"""
        scores = {clase: 0.0 for clase in self.clases}
        
        # Acumula scores de decisión
        for (clase1, clase2), clasificador in self.clasificadores.items():
            score = clasificador.predecir_score(x, self.config.kernel_func)
            
            # Normaliza score a [0, 1]
            proba = 1 / (1 + math.exp(-score))
            
            scores[clase1] += proba
            scores[clase2] += (1 - proba)
        
        # Normaliza por número de clasificadores
        n_clasificadores = len(self.clasificadores)
        probabilidades = []
        
        for clase in self.clases:
            proba_normalizada = scores[clase] / n_clasificadores
            probabilidades.append(proba_normalizada)
        
        return probabilidades

class SVMOneVsAll:
    """Implementación de SVM One-vs-All para multiclase"""
    
    def __init__(self, config: ConfiguracionMulticlase):
        self.config = config
        self.clasificadores = {}
        self.clases = []
        self.n_clases = 0
        
    def entrenar(self, X: List[List[float]], y: List[int]) -> None:
        """Entrena el clasificador multiclase One-vs-All"""
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        # Obtiene clases únicas
        self.clases = sorted(list(set(y)))
        self.n_clases = len(self.clases)
        
        if self.n_clases < 2:
            raise ValueError("Se necesitan al menos 2 clases")
        
        print(f"Entrenando SVM One-vs-All para {self.n_clases} clases...")
        
        # Crea clasificador para cada clase
        for i, clase in enumerate(self.clases):
            print(f"  Entrenando clasificador para clase {clase} (vs resto)")
            
            # Convierte a problema binario: clase actual vs resto
            y_binario = []
            for label in y:
                y_binario.append(1 if label == clase else -1)
            
            # Entrena clasificador binario
            clasificador = SVMClasificadorBinario(
                C=self.config.C,
                gamma=self.config.gamma,
                max_iter=self.config.max_iter,
                tol=self.config.tol
            )
            
            clasificador.entrenar(X, y_binario, self.config.kernel_func)
            
            # Guarda clasificador
            self.clasificadores[clase] = clasificador
        
        print(f"✓ Entrenamiento completado. {len(self.clasificadores)} clasificadores creados.")
    
    def predecir(self, x: List[float]) -> int:
        """Predice la clase usando el score más alto"""
        mejor_clase = self.clases[0]
        mejor_score = float('-inf')
        
        for clase, clasificador in self.clasificadores.items():
            score = clasificador.predecir_score(x, self.config.kernel_func)
            
            if score > mejor_score:
                mejor_score = score
                mejor_clase = clase
        
        return mejor_clase
    
    def predecir_proba(self, x: List[float]) -> List[float]:
        """Predice probabilidades usando scores de decisión"""
        scores = []
        
        # Obtiene scores de todos los clasificadores
        for clase in self.clases:
            clasificador = self.clasificadores[clase]
            score = clasificador.predecir_score(x, self.config.kernel_func)
            scores.append(score)
        
        # Convierte scores a probabilidades usando softmax
        max_score = max(scores)
        exp_scores = [math.exp(score - max_score) for score in scores]
        suma_exp = sum(exp_scores)
        
        probabilidades = [exp_score / suma_exp for exp_score in exp_scores]
        return probabilidades

class SVMMulticlase:
    """Clase principal para SVM multiclase"""
    
    def __init__(self, config: ConfiguracionMulticlase):
        self.config = config
        self.clasificador = None
        
    def entrenar(self, X: List[List[float]], y: List[int]) -> None:
        """Entrena el clasificador multiclase"""
        if self.config.estrategia == "ovo":
            self.clasificador = SVMOneVsOne(self.config)
        elif self.config.estrategia == "ova":
            self.clasificador = SVMOneVsAll(self.config)
        else:
            raise ValueError(f"Estrategia no válida: {self.config.estrategia}")
        
        self.clasificador.entrenar(X, y)
    
    def predecir(self, X: List[List[float]]) -> List[int]:
        """Predice clases para múltiples ejemplos"""
        if self.clasificador is None:
            raise ValueError("El clasificador debe ser entrenado primero")
        
        predicciones = []
        for x in X:
            pred = self.clasificador.predecir(x)
            predicciones.append(pred)
        
        return predicciones
    
    def predecir_proba(self, X: List[List[float]]) -> List[List[float]]:
        """Predice probabilidades para múltiples ejemplos"""
        if self.clasificador is None:
            raise ValueError("El clasificador debe ser entrenado primero")
        
        probabilidades = []
        for x in X:
            proba = self.clasificador.predecir_proba(x)
            probabilidades.append(proba)
        
        return probabilidades
    
    def predecir_single(self, x: List[float]) -> ResultadoClasificacion:
        """Predice clase y probabilidades para un solo ejemplo"""
        if self.clasificador is None:
            raise ValueError("El clasificador debe ser entrenado primero")
        
        prediccion = self.clasificador.predecir(x)
        probabilidades = self.clasificador.predecir_proba(x)
        
        # Calcula confianza basada en la probabilidad máxima
        confianza = max(probabilidades) if probabilidades else 0.0
        
        # Calcula scores de decisión (aproximación)
        scores_decision = []
        if hasattr(self.clasificador, 'clasificadores'):
            for clase in self.clasificador.clases:
                if clase in self.clasificador.clasificadores:
                    clasificador = self.clasificador.clasificadores[clase]
                    score = clasificador.predecir_score(x, self.config.kernel_func)
                    scores_decision.append(score)
                else:
                    scores_decision.append(0.0)
        
        return ResultadoClasificacion(
            prediccion=prediccion,
            probabilidades=probabilidades,
            scores_decision=scores_decision,
            confianza=confianza
        )

class EvaluadorMulticlase:
    """Evalúa clasificadores multiclase"""
    
    def __init__(self):
        pass
    
    def calcular_accuracy(self, y_verdadero: List[int], y_prediccion: List[int]) -> float:
        """Calcula la precisión general"""
        if len(y_verdadero) != len(y_prediccion):
            raise ValueError("Los vectores deben tener la misma longitud")
        
        correctos = sum(1 for i in range(len(y_verdadero)) if y_verdadero[i] == y_prediccion[i])
        return correctos / len(y_verdadero)
    
    def calcular_matriz_confusion(self, y_verdadero: List[int], y_prediccion: List[int]) -> Dict[int, Dict[int, int]]:
        """Calcula la matriz de confusión"""
        if len(y_verdadero) != len(y_prediccion):
            raise ValueError("Los vectores deben tener la misma longitud")
        
        clases = sorted(list(set(y_verdadero + y_prediccion)))
        matriz = {clase: {clase: 0 for clase in clases} for clase in clases}
        
        for i in range(len(y_verdadero)):
            verdadero = y_verdadero[i]
            predicho = y_prediccion[i]
            matriz[verdadero][predicho] += 1
        
        return matriz
    
    def calcular_metricas_por_clase(self, y_verdadero: List[int], y_prediccion: List[int]) -> Dict[int, Dict[str, float]]:
        """Calcula métricas para cada clase"""
        matriz = self.calcular_matriz_confusion(y_verdadero, y_prediccion)
        clases = sorted(list(matriz.keys()))
        metricas = {}
        
        for clase in clases:
            tp = matriz[clase][clase]  # True Positives
            fp = sum(matriz[otra_clase][clase] for otra_clase in clases if otra_clase != clase)  # False Positives
            fn = sum(matriz[clase][otra_clase] for otra_clase in clases if otra_clase != clase)  # False Negatives
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
            
            metricas[clase] = {
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'support': tp + fn
            }
        
        return metricas
    
    def generar_reporte_clasificacion(self, y_verdadero: List[int], y_prediccion: List[int]) -> str:
        """Genera un reporte completo de clasificación"""
        accuracy = self.calcular_accuracy(y_verdadero, y_prediccion)
        matriz = self.calcular_matriz_confusion(y_verdadero, y_prediccion)
        metricas_clase = self.calcular_metricas_por_clase(y_verdadero, y_prediccion)
        
        reporte = "=== REPORTE DE CLASIFICACIÓN MULTICLASE ===\n\n"
        reporte += f"Precisión General: {accuracy:.4f}\n\n"
        
        # Matriz de confusión
        reporte += "MATRIZ DE CONFUSIÓN:\n"
        clases = sorted(list(matriz.keys()))
        
        # Encabezado
        reporte += f"{'':<8}"
        for clase in clases:
            reporte += f"{clase:<8}"
        reporte += "\n"
        
        # Filas
        for clase_verdadera in clases:
            reporte += f"{clase_verdadera:<8}"
            for clase_predicha in clases:
                reporte += f"{matriz[clase_verdadera][clase_predicha]:<8}"
            reporte += "\n"
        
        reporte += "\n" + "="*50 + "\n\n"
        
        # Métricas por clase
        reporte += "MÉTRICAS POR CLASE:\n"
        reporte += f"{'Clase':<8} {'Precision':<12} {'Recall':<10} {'F1-Score':<12} {'Support':<10}\n"
        reporte += "-" * 60 + "\n"
        
        for clase in clases:
            metricas = metricas_clase[clase]
            reporte += f"{clase:<8} {metricas['precision']:<12.4f} {metricas['recall']:<10.4f} "
            reporte += f"{metricas['f1_score']:<12.4f} {metricas['support']:<10}\n"
        
        return reporte

# Ejemplo de uso
if __name__ == "__main__":
    print("=== SVM MULTICLASE IMPLEMENTACIÓN ===\n")
    
    # Datos de ejemplo multiclase
    X = [
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6],
        [6, 7], [7, 8], [8, 9], [9, 10], [10, 11],
        [11, 12], [12, 13], [13, 14], [14, 15], [15, 16]
    ]
    y = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2]
    
    print("1. CONFIGURACIÓN Y ENTRENAMIENTO:")
    
    # Configuración para SVM multiclase
    config = ConfiguracionMulticlase(
        estrategia="ovo",      # One-vs-One
        kernel_func="rbf",     # Kernel RBF
        C=1.0,                 # Parámetro de regularización
        gamma=0.1,             # Parámetro del kernel
        max_iter=100,          # Máximo iteraciones
        tol=1e-3               # Tolerancia
    )
    
    # Crea y entrena clasificador
    svm_multiclase = SVMMulticlase(config)
    svm_multiclase.entrenar(X, y)
    
    print("\n" + "="*60)
    
    print("\n2. PREDICCIÓN Y EVALUACIÓN:")
    
    # Predice clases
    predicciones = svm_multiclase.predecir(X)
    print(f"Predicciones: {predicciones}")
    
    # Predice probabilidades
    probabilidades = svm_multiclase.predecir_proba(X)
    print(f"Probabilidades (primer ejemplo): {probabilidades[0]}")
    
    # Predice ejemplo individual
    ejemplo = [2.5, 3.5]
    resultado = svm_multiclase.predecir_single(ejemplo)
    print(f"Ejemplo {ejemplo}: Clase {resultado.prediccion}, Confianza: {resultado.confianza:.4f}")
    
    print("\n" + "="*60)
    
    print("\n3. EVALUACIÓN DEL MODELO:")
    
    # Evaluador
    evaluador = EvaluadorMulticlase()
    
    # Calcula métricas
    accuracy = evaluador.calcular_accuracy(y, predicciones)
    print(f"Accuracy: {accuracy:.4f}")
    
    # Genera reporte completo
    reporte = evaluador.generar_reporte_clasificacion(y, predicciones)
    print(reporte)
    
    print("\n" + "="*60)
    
    print("\n4. COMPARACIÓN DE ESTRATEGIAS:")
    
    # Prueba One-vs-All
    config_ova = ConfiguracionMulticlase(estrategia="ova", kernel_func="rbf", gamma=0.1)
    svm_ova = SVMMulticlase(config_ova)
    svm_ova.entrenar(X, y)
    
    predicciones_ova = svm_ova.predecir(X)
    accuracy_ova = evaluador.calcular_accuracy(y, predicciones_ova)
    
    print(f"One-vs-One Accuracy: {accuracy:.4f}")
    print(f"One-vs-All Accuracy: {accuracy_ova:.4f}")
    
    print("\n" + "="*60)
    print("✓ SVM Multiclase implementado exitosamente")
    print("✓ Estrategias One-vs-One y One-vs-All implementadas")
    print("✓ Clasificador binario SVM implementado")
    print("✓ Evaluación multiclase implementada")
    print("✓ Comparación de estrategias completada")

