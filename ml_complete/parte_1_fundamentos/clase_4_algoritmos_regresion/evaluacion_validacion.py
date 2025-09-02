# Evaluación y Validación de Modelos de Regresión
# Clase 4: Algoritmos de Regresión
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de evaluación y validación desde cero, incluyendo:
- Validación cruzada (K-Fold, Leave-One-Out)
- Curvas de aprendizaje
- Diagnósticos de modelos
- Métricas de evaluación comprehensivas
- Análisis de residuos
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union, Callable
from dataclasses import dataclass
import copy

@dataclass
class ResultadoValidacion:
    """Resultado de validación cruzada"""
    scores_train: List[float]
    scores_val: List[float]
    scores_test: List[float]
    mean_train: float
    mean_val: float
    mean_test: float
    std_train: float
    std_val: float
    std_test: float
    n_folds: int
    fold_indices: List[Tuple[List[int], List[int], List[int]]]

@dataclass
class ResultadoCurvaAprendizaje:
    """Resultado de análisis de curvas de aprendizaje"""
    tamanos_entrenamiento: List[int]
    scores_train: List[float]
    scores_val: List[float]
    errores_train: List[float]
    errores_val: List[float]
    bias: List[float]
    varianza: List[float]

@dataclass
class ResultadoDiagnostico:
    """Resultado de diagnóstico del modelo"""
    residuos: List[float]
    predicciones: List[float]
    valores_reales: List[float]
    r2: float
    mse: float
    mae: float
    rmse: float
    residuos_estandarizados: List[float]
    estadisticos_residuos: Dict[str, float]
    outliers: List[int]
    influencia: List[float]

class ValidacionCruzada:
    """Implementación de validación cruzada desde cero"""
    
    def __init__(self, n_folds: int = 5, random_state: Optional[int] = None):
        """
        Inicializa el validador cruzado
        
        Args:
            n_folds: Número de folds para validación cruzada
            random_state: Semilla para reproducibilidad
        """
        self.n_folds = n_folds
        self.random_state = random_state
        
        if random_state is not None:
            random.seed(random_state)
    
    def dividir_datos(self, X: List[List[float]], y: List[float], 
                      test_size: float = 0.2) -> Tuple[List[List[float]], List[List[float]], 
                                                      List[float], List[float]]:
        """
        Divide los datos en conjuntos de entrenamiento y test
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            test_size: Proporción de datos para test
            
        Returns:
            Tupla con (X_train, X_test, y_train, y_test)
        """
        if len(X) != len(y):
            raise ValueError("X e y deben tener la misma longitud")
        
        n_samples = len(X)
        n_test = int(n_samples * test_size)
        
        # Crear índices y mezclarlos
        indices = list(range(n_samples))
        random.shuffle(indices)
        
        # Dividir índices
        test_indices = indices[:n_test]
        train_indices = indices[n_test:]
        
        # Crear subconjuntos
        X_train = [X[i] for i in train_indices]
        X_test = [X[i] for i in test_indices]
        y_train = [y[i] for i in train_indices]
        y_test = [y[i] for i in test_indices]
        
        return X_train, X_test, y_train, y_test
    
    def crear_folds(self, n_samples: int) -> List[Tuple[List[int], List[int]]]:
        """
        Crea los folds para validación cruzada
        
        Args:
            n_samples: Número total de muestras
            
        Returns:
            Lista de tuplas (indices_train, indices_val)
        """
        indices = list(range(n_samples))
        random.shuffle(indices)
        
        fold_size = n_samples // self.n_folds
        folds = []
        
        for i in range(self.n_folds):
            # Índices de validación
            start_idx = i * fold_size
            end_idx = start_idx + fold_size if i < self.n_folds - 1 else n_samples
            
            val_indices = indices[start_idx:end_idx]
            train_indices = [j for j in indices if j not in val_indices]
            
            folds.append((train_indices, val_indices))
        
        return folds
    
    def validar(self, X: List[List[float]], y: List[float], 
                modelo: Any, test_size: float = 0.2) -> ResultadoValidacion:
        """
        Realiza validación cruzada completa
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            modelo: Modelo a validar (debe tener métodos entrenar y evaluar)
            test_size: Proporción de datos para test
            
        Returns:
            ResultadoValidacion con métricas de validación
        """
        # Dividir datos en train y test
        X_train, X_test, y_train, y_test = self.dividir_datos(X, y, test_size)
        
        # Crear folds para validación cruzada
        folds = self.crear_folds(len(X_train))
        
        scores_train = []
        scores_val = []
        scores_test = []
        fold_indices = []
        
        print(f"Realizando validación cruzada con {self.n_folds} folds...")
        
        for i, (train_indices, val_indices) in enumerate(folds):
            print(f"  Fold {i+1}/{self.n_folds}")
            
            # Crear subconjuntos para este fold
            X_fold_train = [X_train[j] for j in train_indices]
            y_fold_train = [y_train[j] for j in train_indices]
            X_fold_val = [X_train[j] for j in val_indices]
            y_fold_val = [y_train[j] for j in val_indices]
            
            # Entrenar modelo
            modelo.entrenar(X_fold_train, y_fold_train)
            
            # Evaluar en entrenamiento
            resultado_train = modelo.evaluar(X_fold_train, y_fold_train)
            scores_train.append(resultado_train.r2)
            
            # Evaluar en validación
            resultado_val = modelo.evaluar(X_fold_val, y_fold_val)
            scores_val.append(resultado_val.r2)
            
            # Evaluar en test
            resultado_test = modelo.evaluar(X_test, y_test)
            scores_test.append(resultado_test.r2)
            
            # Guardar índices del fold
            fold_indices.append((train_indices, val_indices, list(range(len(X_test))))
        
        # Calcular estadísticas
        mean_train = sum(scores_train) / len(scores_train)
        mean_val = sum(scores_val) / len(scores_val)
        mean_test = sum(scores_test) / len(scores_test)
        
        std_train = math.sqrt(sum((s - mean_train)**2 for s in scores_train) / len(scores_train))
        std_val = math.sqrt(sum((s - mean_val)**2 for s in scores_val) / len(scores_val))
        std_test = math.sqrt(sum((s - mean_test)**2 for s in scores_test) / len(scores_test))
        
        return ResultadoValidacion(
            scores_train=scores_train,
            scores_val=scores_val,
            scores_test=scores_test,
            mean_train=mean_train,
            mean_val=mean_val,
            mean_test=mean_test,
            std_train=std_train,
            std_val=std_val,
            std_test=std_test,
            n_folds=self.n_folds,
            fold_indices=fold_indices
        )

class CurvasAprendizaje:
    """Implementación de análisis de curvas de aprendizaje desde cero"""
    
    def __init__(self, tamanos_muestras: List[int] = None):
        """
        Inicializa el analizador de curvas de aprendizaje
        
        Args:
            tamanos_muestras: Lista de tamaños de muestra a probar
        """
        if tamanos_muestras is None:
            self.tamanos_muestras = [10, 20, 30, 40, 50, 60, 70, 80, 90]
        else:
            self.tamanos_muestras = tamanos_muestras
    
    def analizar_curvas(self, X: List[List[float]], y: List[float], 
                        modelo: Any, n_folds: int = 5) -> ResultadoCurvaAprendizaje:
        """
        Analiza las curvas de aprendizaje
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            modelo: Modelo a analizar
            n_folds: Número de folds para validación
            
        Returns:
            ResultadoCurvaAprendizaje con análisis completo
        """
        scores_train = []
        scores_val = []
        errores_train = []
        errores_val = []
        bias = []
        varianza = []
        
        print("Analizando curvas de aprendizaje...")
        
        for tamano in self.tamanos_muestras:
            print(f"  Tamaño de muestra: {tamano}")
            
            # Dividir datos en train y val
            X_train, X_val, y_train, y_val = self._dividir_aleatorio(X, y, tamano)
            
            # Entrenar modelo
            modelo.entrenar(X_train, y_train)
            
            # Evaluar en entrenamiento
            resultado_train = modelo.evaluar(X_train, y_train)
            scores_train.append(resultado_train.r2)
            errores_train.append(resultado_train.mse)
            
            # Evaluar en validación
            resultado_val = modelo.evaluar(X_val, y_val)
            scores_val.append(resultado_val.r2)
            errores_val.append(resultado_val.mse)
            
            # Calcular bias y varianza
            bias_actual = abs(resultado_train.r2 - resultado_val.r2)
            varianza_actual = resultado_val.mse
            
            bias.append(bias_actual)
            varianza.append(varianza_actual)
        
        return ResultadoCurvaAprendizaje(
            tamanos_entrenamiento=self.tamanos_muestras,
            scores_train=scores_train,
            scores_val=scores_val,
            errores_train=errores_train,
            errores_val=errores_val,
            bias=bias,
            varianza=varianza
        )
    
    def _dividir_aleatorio(self, X: List[List[float]], y: List[float], 
                           tamano: int) -> Tuple[List[List[float]], List[List[float]], 
                                                List[float], List[float]]:
        """Divide los datos de manera aleatoria en dos subconjuntos"""
        indices = list(range(len(X)))
        random.shuffle(indices)
        
        train_indices = indices[:tamano]
        val_indices = indices[tamano:min(tamano * 2, len(X))]
        
        X_train = [X[i] for i in train_indices]
        y_train = [y[i] for i in train_indices]
        X_val = [X[i] for i in val_indices]
        y_val = [y[i] for i in val_indices]
        
        return X_train, X_val, y_train, y_val

class DiagnosticoModelo:
    """Implementación de diagnóstico de modelos desde cero"""
    
    def __init__(self):
        """Inicializa el diagnosticador de modelos"""
        pass
    
    def diagnosticar(self, modelo: Any, X: List[List[float]], y: List[float]) -> ResultadoDiagnostico:
        """
        Realiza diagnóstico completo del modelo
        
        Args:
            modelo: Modelo a diagnosticar
            X: Matriz de features
            y: Variables dependientes
            
        Returns:
            ResultadoDiagnostico con análisis completo
        """
        # Obtener predicciones
        predicciones = modelo.predecir(X)
        
        # Calcular residuos
        residuos = [y[i] - predicciones[i] for i in range(len(y))]
        
        # Calcular métricas básicas
        n = len(y)
        mse = sum(r**2 for r in residuos) / n
        mae = sum(abs(r) for r in residuos) / n
        rmse = math.sqrt(mse)
        
        # Calcular R²
        media_y = sum(y) / n
        ss_tot = sum((y[i] - media_y)**2 for i in range(n))
        ss_res = sum(r**2 for r in residuos)
        
        if ss_tot == 0:
            r2 = 1.0
        else:
            r2 = 1 - (ss_res / ss_tot)
        
        # Residuos estandarizados
        residuos_estandarizados = self._calcular_residuos_estandarizados(residuos)
        
        # Estadísticos de residuos
        estadisticos_residuos = self._calcular_estadisticos_residuos(residuos)
        
        # Detectar outliers
        outliers = self._detectar_outliers(residuos_estandarizados)
        
        # Calcular influencia
        influencia = self._calcular_influencia(X, y, predicciones, residuos)
        
        return ResultadoDiagnostico(
            residuos=residuos,
            predicciones=predicciones,
            valores_reales=y,
            r2=r2,
            mse=mse,
            mae=mae,
            rmse=rmse,
            residuos_estandarizados=residuos_estandarizados,
            estadisticos_residuos=estadisticos_residuos,
            outliers=outliers,
            influencia=influencia
        )
    
    def _calcular_residuos_estandarizados(self, residuos: List[float]) -> List[float]:
        """Calcula los residuos estandarizados"""
        n = len(residuos)
        media = sum(residuos) / n
        varianza = sum((r - media)**2 for r in residuos) / (n - 1)
        desv_est = math.sqrt(varianza)
        
        if desv_est == 0:
            return [0.0] * n
        
        return [(r - media) / desv_est for r in residuos]
    
    def _calcular_estadisticos_residuos(self, residuos: List[float]) -> Dict[str, float]:
        """Calcula estadísticos descriptivos de los residuos"""
        n = len(residuos)
        media = sum(residuos) / n
        varianza = sum((r - media)**2 for r in residuos) / (n - 1)
        desv_est = math.sqrt(varianza)
        
        # Ordenar para calcular percentiles
        residuos_ordenados = sorted(residuos)
        q25 = residuos_ordenados[int(0.25 * n)]
        q75 = residuos_ordenados[int(0.75 * n)]
        
        # Coeficiente de variación
        cv = abs(desv_est / media) if media != 0 else 0.0
        
        # Asimetría (skewness)
        skewness = sum(((r - media) / desv_est)**3 for r in residuos) / n if desv_est > 0 else 0.0
        
        # Curtosis
        kurtosis = sum(((r - media) / desv_est)**4 for r in residuos) / n if desv_est > 0 else 0.0
        
        return {
            'media': media,
            'mediana': residuos_ordenados[n//2],
            'varianza': varianza,
            'desv_est': desv_est,
            'min': min(residuos),
            'max': max(residuos),
            'rango': max(residuos) - min(residuos),
            'q25': q25,
            'q75': q75,
            'iqr': q75 - q25,
            'cv': cv,
            'skewness': skewness,
            'kurtosis': kurtosis
        }
    
    def _detectar_outliers(self, residuos_estandarizados: List[float], 
                           threshold: float = 2.0) -> List[int]:
        """Detecta outliers basándose en residuos estandarizados"""
        outliers = []
        for i, residuo in enumerate(residuos_estandarizados):
            if abs(residuo) > threshold:
                outliers.append(i)
        return outliers
    
    def _calcular_influencia(self, X: List[List[float]], y: List[float], 
                            predicciones: List[float], residuos: List[float]) -> List[float]:
        """Calcula la influencia de cada punto en el modelo"""
        n = len(y)
        influencia = []
        
        for i in range(n):
            # Calcular influencia basada en el residuo y la distancia al centro
            residuo = residuos[i]
            
            # Distancia al centro (simplificada)
            centro = [sum(X[j][k] for j in range(n)) / n for k in range(len(X[0]))]
            distancia = math.sqrt(sum((X[i][k] - centro[k])**2 for k in range(len(X[0]))))
            
            # Influencia = |residuo| * distancia
            influencia.append(abs(residuo) * distancia)
        
        return influencia

class EvaluadorCompleto:
    """Evaluador completo de modelos de regresión"""
    
    def __init__(self, n_folds: int = 5):
        """
        Inicializa el evaluador completo
        
        Args:
            n_folds: Número de folds para validación cruzada
        """
        self.n_folds = n_folds
        self.validacion_cruzada = ValidacionCruzada(n_folds=n_folds)
        self.curvas_aprendizaje = CurvasAprendizaje()
        self.diagnostico = DiagnosticoModelo()
    
    def evaluar_modelo_completo(self, X: List[List[float]], y: List[float], 
                                modelo: Any, nombre_modelo: str = "Modelo") -> Dict[str, Any]:
        """
        Realiza evaluación completa del modelo
        
        Args:
            X: Matriz de features
            y: Variables dependientes
            modelo: Modelo a evaluar
            nombre_modelo: Nombre del modelo para reportes
            
        Returns:
            Diccionario con resultados completos de evaluación
        """
        print(f"=== EVALUACIÓN COMPLETA: {nombre_modelo} ===\n")
        
        # 1. Validación cruzada
        print("1. VALIDACIÓN CRUZADA")
        print("-" * 30)
        resultado_cv = self.validacion_cruzada.validar(X, y, modelo)
        
        print(f"R² Promedio - Entrenamiento: {resultado_cv.mean_train:.4f} ± {resultado_cv.std_train:.4f}")
        print(f"R² Promedio - Validación: {resultado_cv.mean_val:.4f} ± {resultado_cv.std_val:.4f}")
        print(f"R² Promedio - Test: {resultado_cv.mean_test:.4f} ± {resultado_cv.std_test:.4f}")
        
        # 2. Curvas de aprendizaje
        print(f"\n2. CURVAS DE APRENDIZAJE")
        print("-" * 30)
        resultado_curvas = self.curvas_aprendizaje.analizar_curvas(X, y, modelo)
        
        print("Tamaño muestra | R² Train | R² Val | Error Train | Error Val")
        print("-" * 60)
        for i, tamano in enumerate(resultado_curvas.tamanos_entrenamiento):
            print(f"{tamano:13d} | {resultado_curvas.scores_train[i]:8.4f} | "
                  f"{resultado_curvas.scores_val[i]:6.4f} | "
                  f"{resultado_curvas.errores_train[i]:11.4f} | "
                  f"{resultado_curvas.errores_val[i]:8.4f}")
        
        # 3. Diagnóstico del modelo
        print(f"\n3. DIAGNÓSTICO DEL MODELO")
        print("-" * 30)
        
        # Entrenar modelo con todos los datos
        modelo.entrenar(X, y)
        resultado_diagnostico = self.diagnostico.diagnosticar(modelo, X, y)
        
        print(f"R²: {resultado_diagnostico.r2:.4f}")
        print(f"MSE: {resultado_diagnostico.mse:.4f}")
        print(f"MAE: {resultado_diagnostico.mae:.4f}")
        print(f"RMSE: {resultado_diagnostico.rmse:.4f}")
        
        # Estadísticos de residuos
        stats = resultado_diagnostico.estadisticos_residuos
        print(f"\nEstadísticos de Residuos:")
        print(f"  Media: {stats['media']:.4f}")
        print(f"  Mediana: {stats['mediana']:.4f}")
        print(f"  Desv. Est.: {stats['desv_est']:.4f}")
        print(f"  Asimetría: {stats['skewness']:.4f}")
        print(f"  Curtosis: {stats['kurtosis']:.4f}")
        
        # Outliers
        print(f"\nOutliers detectados: {len(resultado_diagnostico.outliers)}")
        if resultado_diagnostico.outliers:
            print(f"  Índices: {resultado_diagnostico.outliers[:10]}{'...' if len(resultado_diagnostico.outliers) > 10 else ''}")
        
        # 4. Análisis de overfitting/underfitting
        print(f"\n4. ANÁLISIS DE OVERFITTING/UNDERFITTING")
        print("-" * 40)
        
        diferencia_cv = resultado_cv.mean_train - resultado_cv.mean_val
        if diferencia_cv > 0.1:
            print("⚠️  POSIBLE OVERFITTING: Diferencia significativa entre train y validación")
        elif diferencia_cv < 0.01:
            print("⚠️  POSIBLE UNDERFITTING: Modelo muy simple")
        else:
            print("✅  Modelo bien balanceado")
        
        # 5. Recomendaciones
        print(f"\n5. RECOMENDACIONES")
        print("-" * 20)
        
        if resultado_cv.mean_val < 0.5:
            print("🔴  El modelo tiene rendimiento bajo. Considerar:")
            print("    - Más features o features más relevantes")
            print("    - Algoritmo más complejo")
            print("    - Más datos de entrenamiento")
        
        if len(resultado_diagnostico.outliers) > len(X) * 0.1:
            print("🟡  Muchos outliers detectados. Considerar:")
            print("    - Limpieza de datos")
            print("    - Robustez del modelo")
            print("    - Transformaciones de features")
        
        if stats['skewness'] > 1 or stats['skewness'] < -1:
            print("🟡  Residuos asimétricos. Considerar:")
            print("    - Transformaciones de la variable objetivo")
            print("    - Métricas robustas")
        
        # Compilar resultados
        resultados_completos = {
            'nombre_modelo': nombre_modelo,
            'validacion_cruzada': resultado_cv,
            'curvas_aprendizaje': resultado_curvas,
            'diagnostico': resultado_diagnostico,
            'resumen': {
                'r2_cv_val': resultado_cv.mean_val,
                'r2_cv_test': resultado_cv.mean_test,
                'overfitting_score': diferencia_cv,
                'n_outliers': len(resultado_diagnostico.outliers),
                'residuos_asimetricos': abs(stats['skewness']) > 1
            }
        }
        
        return resultados_completos

# Ejemplos de uso y demostración
if __name__ == "__main__":
    print("=== EVALUACIÓN Y VALIDACIÓN DE MODELOS ===\n")
    
    # 1. DATOS DE EJEMPLO
    print("1. GENERANDO DATOS DE EJEMPLO")
    print("=" * 40)
    
    # Generar datos sintéticos para regresión
    n_samples = 100
    X_ejemplo = []
    y_ejemplo = []
    
    for i in range(n_samples):
        x1 = random.uniform(0, 10)
        x2 = random.uniform(0, 10)
        x3 = random.uniform(0, 10)
        
        # Relación no lineal con ruido
        y = 2*x1 + 0.5*x2**2 - 0.1*x3 + random.uniform(-1, 1)
        
        X_ejemplo.append([x1, x2, x3])
        y_ejemplo.append(y)
    
    print(f"Dataset generado: {len(X_ejemplo)} muestras, {len(X_ejemplo[0])} features")
    
    # 2. CREAR MODELO SIMPLE (simulamos uno)
    print(f"\n\n2. CREANDO MODELO SIMPLE")
    print("=" * 40)
    
    class ModeloSimple:
        """Modelo simple para demostración"""
        def __init__(self):
            self.coeficientes = [0.0, 0.0, 0.0]
            self.intercepto = 0.0
        
        def entrenar(self, X, y):
            # Entrenamiento simple (OLS)
            n = len(X)
            n_features = len(X[0])
            
            # Calcular medias
            medias_x = [sum(X[i][j] for i in range(n)) / n for j in range(n_features)]
            media_y = sum(y) / n
            
            # Calcular coeficientes
            for j in range(n_features):
                numerador = sum((X[i][j] - medias_x[j]) * (y[i] - media_y) for i in range(n))
                denominador = sum((X[i][j] - medias_x[j])**2 for i in range(n))
                
                if denominador != 0:
                    self.coeficientes[j] = numerador / denominador
                else:
                    self.coeficientes[j] = 0.0
            
            self.intercepto = media_y - sum(self.coeficientes[j] * medias_x[j] for j in range(n_features))
        
        def predecir(self, X):
            predicciones = []
            for muestra in X:
                pred = self.intercepto
                for j, feature in enumerate(muestra):
                    pred += self.coeficientes[j] * feature
                predicciones.append(pred)
            return predicciones
        
        def evaluar(self, X, y):
            predicciones = self.predecir(X)
            residuos = [y[i] - predicciones[i] for i in range(len(y))]
            
            n = len(y)
            mse = sum(r**2 for r in residuos) / n
            mae = sum(abs(r) for r in residuos) / n
            rmse = math.sqrt(mse)
            
            media_y = sum(y) / n
            ss_tot = sum((y[i] - media_y)**2 for i in range(n))
            ss_res = sum(r**2 for r in residuos)
            
            r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0.0
            
            # Crear objeto similar a ResultadoRegresion
            class ResultadoSimple:
                def __init__(self, r2, mse, mae, rmse):
                    self.r2 = r2
                    self.mse = mse
                    self.mae = mae
                    self.rmse = rmse
            
            return ResultadoSimple(r2, mse, mae, rmse)
    
    # 3. EVALUACIÓN COMPLETA
    print(f"\n\n3. EVALUACIÓN COMPLETA DEL MODELO")
    print("=" * 50)
    
    modelo = ModeloSimple()
    evaluador = EvaluadorCompleto(n_folds=5)
    
    resultados = evaluador.evaluar_modelo_completo(X_ejemplo, y_ejemplo, modelo, "Modelo Simple")
    
    # 4. RESUMEN FINAL
    print(f"\n\n4. RESUMEN FINAL")
    print("=" * 30)
    
    resumen = resultados['resumen']
    print(f"R² en validación cruzada: {resumen['r2_cv_val']:.4f}")
    print(f"R² en test: {resumen['r2_cv_test']:.4f}")
    print(f"Score de overfitting: {resumen['overfitting_score']:.4f}")
    print(f"Número de outliers: {resumen['n_outliers']}")
    print(f"Residuos asimétricos: {'Sí' if resumen['residuos_asimetricos'] else 'No'}")
    
    print("\n=== EVALUACIÓN COMPLETADA ===")

