# Encoding de Variables Categóricas
# Clase 3: Preprocesamiento de Datos
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa técnicas de encoding de variables categóricas
desde cero, incluyendo One-Hot, Label, Target y Embedding.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass
from collections import Counter, defaultdict
import copy

@dataclass
class MapeoEncoding:
    """Mapeo de valores categóricos a valores numéricos"""
    valor_original: Any
    valor_encoded: Union[int, float, List[float]]
    frecuencia: int
    tipo_encoding: str

class EncoderCategoricas:
    """Clase base para encoding de variables categóricas"""
    
    def __init__(self):
        self.mapeos = {}
        self.columnas_encoded = []
        self.transformaciones_aplicadas = []
    
    def fit(self, datos: List[Dict[str, Any]], columnas_categoricas: List[str]) -> None:
        """Aprende los mapeos de encoding del dataset de entrenamiento"""
        raise NotImplementedError("Subclases deben implementar este método")
    
    def transform(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica el encoding aprendido a nuevos datos"""
        raise NotImplementedError("Subclases deben implementar este método")
    
    def fit_transform(self, datos: List[Dict[str, Any]], 
                     columnas_categoricas: List[str]) -> List[Dict[str, Any]]:
        """Aprende y aplica el encoding en una sola operación"""
        self.fit(datos, columnas_categoricas)
        return self.transform(datos)
    
    def obtener_resumen_encoding(self) -> Dict[str, Any]:
        """Obtiene un resumen del encoding aplicado"""
        return {
            "columnas_encoded": self.columnas_encoded,
            "total_mapeos": len(self.mapeos),
            "transformaciones": self.transformaciones_aplicadas
        }

class LabelEncoder(EncoderCategoricas):
    """Encoder que asigna valores numéricos únicos a cada categoría"""
    
    def __init__(self):
        super().__init__()
        self.mapeos_label = {}
    
    def fit(self, datos: List[Dict[str, Any]], columnas_categoricas: List[str]) -> None:
        """Aprende los mapeos de label encoding"""
        self.mapeos = {}
        self.columnas_encoded = columnas_categoricas
        
        for columna in columnas_categoricas:
            # Obtener todos los valores únicos de la columna
            valores_unicos = set()
            for fila in datos:
                if fila[columna] is not None:
                    valores_unicos.add(fila[columna])
            
            # Crear mapeo ordenado por frecuencia (opcional)
            valores_ordenados = sorted(list(valores_unicos))
            mapeo_columna = {}
            
            for i, valor in enumerate(valores_ordenados):
                mapeo_columna[valor] = i
            
            self.mapeos[columna] = mapeo_columna
            
            print(f"  📝 Label encoding para '{columna}': {len(mapeo_columna)} categorías")
    
    def transform(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica label encoding a los datos"""
        if not self.mapeos:
            print("⚠️ No hay mapeos de encoding. Ejecute fit() primero.")
            return datos
        
        datos_transformados = copy.deepcopy(datos)
        valores_transformados = 0
        
        for columna, mapeo in self.mapeos.items():
            for fila in datos_transformados:
                if fila[columna] is not None:
                    if fila[columna] in mapeo:
                        fila[columna] = mapeo[fila[columna]]
                        valores_transformados += 1
                    else:
                        # Valor no visto en entrenamiento - asignar valor por defecto
                        fila[columna] = -1
                        valores_transformados += 1
        
        self.transformaciones_aplicadas.append({
            "tipo": "label_encoding",
            "valores_transformados": valores_transformados,
            "descripcion": f"Label encoding aplicado a {len(self.mapeos)} columnas"
        })
        
        return datos_transformados

class OneHotEncoder(EncoderCategoricas):
    """Encoder que crea variables binarias para cada categoría"""
    
    def __init__(self, drop_first: bool = False):
        super().__init__()
        self.drop_first = drop_first
        self.columnas_originales = []
    
    def fit(self, datos: List[Dict[str, Any]], columnas_categoricas: List[str]) -> None:
        """Aprende los mapeos de one-hot encoding"""
        self.mapeos = {}
        self.columnas_encoded = []
        self.columnas_originales = columnas_categoricas
        
        for columna in columnas_categoricas:
            # Obtener todos los valores únicos de la columna
            valores_unicos = set()
            for fila in datos:
                if fila[columna] is not None:
                    valores_unicos.add(fila[columna])
            
            valores_ordenados = sorted(list(valores_unicos))
            
            # Crear nombres de columnas para one-hot
            if self.drop_first and len(valores_ordenados) > 1:
                valores_ordenados = valores_ordenados[1:]  # Eliminar primera categoría
            
            mapeo_columna = {}
            for valor in valores_ordenados:
                nombre_columna = f"{columna}_{valor}"
                mapeo_columna[valor] = nombre_columna
                self.columnas_encoded.append(nombre_columna)
            
            self.mapeos[columna] = mapeo_columna
            
            print(f"  🔥 One-hot encoding para '{columna}': {len(mapeo_columna)} columnas")
    
    def transform(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica one-hot encoding a los datos"""
        if not self.mapeos:
            print("⚠️ No hay mapeos de encoding. Ejecute fit() primero.")
            return datos
        
        datos_transformados = []
        valores_transformados = 0
        
        for fila in datos:
            nueva_fila = {}
            
            # Copiar columnas no categóricas
            for columna, valor in fila.items():
                if columna not in self.columnas_originales:
                    nueva_fila[columna] = valor
            
            # Aplicar one-hot encoding
            for columna_original, mapeo in self.mapeos.items():
                valor_original = fila.get(columna_original)
                
                # Inicializar todas las columnas one-hot en 0
                for nombre_columna in mapeo.values():
                    nueva_fila[nombre_columna] = 0
                
                # Activar la columna correspondiente al valor
                if valor_original is not None and valor_original in mapeo:
                    nombre_columna = mapeo[valor_original]
                    nueva_fila[nombre_columna] = 1
                    valores_transformados += 1
                else:
                    # Valor no visto en entrenamiento - todas las columnas en 0
                    valores_transformados += 1
            
            datos_transformados.append(nueva_fila)
        
        self.transformaciones_aplicadas.append({
            "tipo": "one_hot_encoding",
            "valores_transformados": valores_transformados,
            "columnas_creadas": len(self.columnas_encoded),
            "drop_first": self.drop_first,
            "descripcion": f"One-hot encoding aplicado a {len(self.mapeos)} columnas"
        })
        
        return datos_transformados

class TargetEncoder(EncoderCategoricas):
    """Encoder que usa la media del target para codificar categorías"""
    
    def __init__(self, columna_target: str, estrategia: str = "media"):
        super().__init__()
        self.columna_target = columna_target
        self.estrategia = estrategia
        self.mapeos_target = {}
    
    def fit(self, datos: List[Dict[str, Any]], columnas_categoricas: List[str]) -> None:
        """Aprende los mapeos de target encoding"""
        if self.columna_target not in datos[0]:
            raise ValueError(f"Columna target '{self.columna_target}' no encontrada en los datos")
        
        self.mapeos = {}
        self.columnas_encoded = columnas_categoricas
        
        for columna in columnas_categoricas:
            # Calcular estadísticas por categoría
            estadisticas_categoria = defaultdict(list)
            
            for fila in datos:
                categoria = fila[columna]
                target = fila[self.columna_target]
                
                if categoria is not None and target is not None:
                    estadisticas_categoria[categoria].append(target)
            
            # Crear mapeo usando la estrategia especificada
            mapeo_columna = {}
            for categoria, valores in estadisticas_categoria.items():
                if self.estrategia == "media":
                    valor_encoded = sum(valores) / len(valores)
                elif self.estrategia == "mediana":
                    valores_ordenados = sorted(valores)
                    valor_encoded = valores_ordenados[len(valores_ordenados)//2]
                elif self.estrategia == "moda":
                    conteo = Counter(valores)
                    valor_encoded = conteo.most_common(1)[0][0]
                else:
                    valor_encoded = sum(valores) / len(valores)  # Default a media
                
                mapeo_columna[categoria] = valor_encoded
            
            self.mapeos[columna] = mapeo_columna
            
            print(f"  🎯 Target encoding para '{columna}': {len(mapeo_columna)} categorías usando {self.estrategia}")
    
    def transform(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica target encoding a los datos"""
        if not self.mapeos:
            print("⚠️ No hay mapeos de encoding. Ejecute fit() primero.")
            return datos
        
        datos_transformados = copy.deepcopy(datos)
        valores_transformados = 0
        
        for columna, mapeo in self.mapeos.items():
            for fila in datos_transformados:
                if fila[columna] is not None:
                    if fila[columna] in mapeo:
                        fila[columna] = mapeo[fila[columna]]
                        valores_transformados += 1
                    else:
                        # Valor no visto en entrenamiento - usar media global
                        valores_target = [f.get(self.columna_target) for f in datos_transformados if f.get(self.columna_target) is not None]
                        if valores_target:
                            media_global = sum(valores_target) / len(valores_target)
                            fila[columna] = media_global
                        valores_transformados += 1
        
        self.transformaciones_aplicadas.append({
            "tipo": "target_encoding",
            "estrategia": self.estrategia,
            "columna_target": self.columna_target,
            "valores_transformados": valores_transformados,
            "descripcion": f"Target encoding aplicado a {len(self.mapeos)} columnas"
        })
        
        return datos_transformados

class FrequencyEncoder(EncoderCategoricas):
    """Encoder que usa la frecuencia de cada categoría"""
    
    def __init__(self):
        super().__init__()
        self.frecuencias_globales = {}
    
    def fit(self, datos: List[Dict[str, Any]], columnas_categoricas: List[str]) -> None:
        """Aprende las frecuencias de cada categoría"""
        self.mapeos = {}
        self.columnas_encoded = columnas_categoricas
        self.frecuencias_globales = {}
        
        total_filas = len(datos)
        
        for columna in columnas_categoricas:
            # Contar frecuencias
            conteo = Counter()
            for fila in datos:
                categoria = fila[columna]
                if categoria is not None:
                    conteo[categoria] += 1
            
            # Crear mapeo de frecuencias
            mapeo_columna = {}
            for categoria, frecuencia in conteo.items():
                frecuencia_relativa = frecuencia / total_filas
                mapeo_columna[categoria] = frecuencia_relativa
                self.frecuencias_globales[categoria] = frecuencia_relativa
            
            self.mapeos[columna] = mapeo_columna
            
            print(f"  📊 Frequency encoding para '{columna}': {len(mapeo_columna)} categorías")
    
    def transform(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica frequency encoding a los datos"""
        if not self.mapeos:
            print("⚠️ No hay mapeos de encoding. Ejecute fit() primero.")
            return datos
        
        datos_transformados = copy.deepcopy(datos)
        valores_transformados = 0
        
        for columna, mapeo in self.mapeos.items():
            for fila in datos_transformados:
                if fila[columna] is not None:
                    if fila[columna] in mapeo:
                        fila[columna] = mapeo[fila[columna]]
                        valores_transformados += 1
                    else:
                        # Valor no visto en entrenamiento - usar frecuencia mínima
                        if self.frecuencias_globales:
                            frecuencia_minima = min(self.frecuencias_globales.values())
                            fila[columna] = frecuencia_minima
                        valores_transformados += 1
        
        self.transformaciones_aplicadas.append({
            "tipo": "frequency_encoding",
            "valores_transformados": valores_transformados,
            "descripcion": f"Frequency encoding aplicado a {len(self.mapeos)} columnas"
        })
        
        return datos_transformados

class OrdinalEncoder(EncoderCategoricas):
    """Encoder que asigna valores ordinales basándose en un orden específico"""
    
    def __init__(self, orden_categorias: Optional[Dict[str, List[Any]]] = None):
        super().__init__()
        self.orden_categorias = orden_categorias or {}
    
    def fit(self, datos: List[Dict[str, Any]], columnas_categoricas: List[str]) -> None:
        """Aprende los mapeos de ordinal encoding"""
        self.mapeos = {}
        self.columnas_encoded = columnas_categoricas
        
        for columna in columnas_categoricas:
            if columna in self.orden_categorias:
                # Usar orden predefinido
                orden = self.orden_categorias[columna]
                mapeo_columna = {categoria: i for i, categoria in enumerate(orden)}
            else:
                # Usar orden alfabético por defecto
                valores_unicos = set()
                for fila in datos:
                    if fila[columna] is not None:
                        valores_unicos.add(fila[columna])
                
                orden = sorted(list(valores_unicos))
                mapeo_columna = {categoria: i for i, categoria in enumerate(orden)}
            
            self.mapeos[columna] = mapeo_columna
            
            print(f"  🔢 Ordinal encoding para '{columna}': {len(mapeo_columna)} categorías")
    
    def transform(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica ordinal encoding a los datos"""
        if not self.mapeos:
            print("⚠️ No hay mapeos de encoding. Ejecute fit() primero.")
            return datos
        
        datos_transformados = copy.deepcopy(datos)
        valores_transformados = 0
        
        for columna, mapeo in self.mapeos.items():
            for fila in datos_transformados:
                if fila[columna] is not None:
                    if fila[columna] in mapeo:
                        fila[columna] = mapeo[fila[columna]]
                        valores_transformados += 1
                    else:
                        # Valor no visto en entrenamiento - asignar valor máximo + 1
                        if mapeo:
                            max_valor = max(mapeo.values())
                            fila[columna] = max_valor + 1
                        valores_transformados += 1
        
        self.transformaciones_aplicadas.append({
            "tipo": "ordinal_encoding",
            "valores_transformados": valores_transformados,
            "descripcion": f"Ordinal encoding aplicado a {len(self.mapeos)} columnas"
        })
        
        return datos_transformados

class ComparadorEncoders:
    """Clase para comparar diferentes métodos de encoding"""
    
    def __init__(self):
        self.encoders = {}
        self.resultados_comparacion = {}
    
    def agregar_encoder(self, nombre: str, encoder: EncoderCategoricas):
        """Agrega un encoder para comparar"""
        self.encoders[nombre] = encoder
    
    def comparar_encoders(self, datos: List[Dict[str, Any]], 
                         columnas_categoricas: List[str],
                         columna_target: Optional[str] = None) -> Dict[str, Any]:
        """Compara el rendimiento de diferentes encoders"""
        if not self.encoders:
            print("⚠️ No hay encoders para comparar")
            return {}
        
        print(f"🔍 Comparando {len(self.encoders)} encoders...")
        
        resultados = {}
        
        for nombre, encoder in self.encoders.items():
            try:
                # Aplicar encoding
                datos_encoded = encoder.fit_transform(datos, columnas_categoricas)
                
                # Calcular métricas de comparación
                metricas = self._calcular_metricas_comparacion(
                    datos_originales=datos,
                    datos_encoded=datos_encoded,
                    columnas_categoricas=columnas_categoricas,
                    columna_target=columna_target
                )
                
                resultados[nombre] = {
                    "encoder": encoder,
                    "datos_encoded": datos_encoded,
                    "metricas": metricas,
                    "resumen": encoder.obtener_resumen_encoding()
                }
                
                print(f"  ✅ {nombre}: {metricas['complejidad']} columnas, correlación: {metricas['correlacion_promedio']:.3f}")
                
            except Exception as e:
                print(f"  ❌ Error en {nombre}: {str(e)}")
                resultados[nombre] = {"error": str(e)}
        
        self.resultados_comparacion = resultados
        return resultados
    
    def _calcular_metricas_comparacion(self, datos_originales: List[Dict[str, Any]],
                                     datos_encoded: List[Dict[str, Any]],
                                     columnas_categoricas: List[str],
                                     columna_target: Optional[str]) -> Dict[str, Any]:
        """Calcula métricas para comparar encoders"""
        metricas = {}
        
        # Complejidad (número de columnas)
        metricas["complejidad"] = len(datos_encoded[0]) if datos_encoded else 0
        
        # Correlación promedio entre features encoded
        if columna_target and datos_encoded:
            correlaciones = []
            for columna in datos_encoded[0].keys():
                if columna != columna_target:
                    valores = [fila[columna] for fila in datos_encoded if fila[columna] is not None]
                    target_vals = [fila[columna_target] for fila in datos_encoded if fila[columna_target] is not None]
                    
                    if valores and target_vals and len(valores) == len(target_vals):
                        correlacion = self._calcular_correlacion_pearson(valores, target_vals)
                        if correlacion is not None:
                            correlaciones.append(abs(correlacion))
            
            metricas["correlacion_promedio"] = sum(correlaciones) / len(correlaciones) if correlaciones else 0
        else:
            metricas["correlacion_promedio"] = 0
        
        # Información preservada (simplificado)
        metricas["informacion_preservada"] = len(columnas_categoricas) / metricas["complejidad"] if metricas["complejidad"] > 0 else 0
        
        return metricas
    
    def _calcular_correlacion_pearson(self, valores1: List[float], valores2: List[float]) -> Optional[float]:
        """Calcula la correlación de Pearson entre dos listas"""
        if len(valores1) != len(valores2) or len(valores1) < 2:
            return None
        
        n = len(valores1)
        suma_x = sum(valores1)
        suma_y = sum(valores2)
        suma_xy = sum(x * y for x, y in zip(valores1, valores2))
        suma_x2 = sum(x * x for x in valores1)
        suma_y2 = sum(y * y for y in valores2)
        
        numerador = n * suma_xy - suma_x * suma_y
        denominador = math.sqrt((n * suma_x2 - suma_x * suma_x) * (n * suma_y2 - suma_y * suma_y))
        
        if denominador == 0:
            return None
        
        return numerador / denominador
    
    def obtener_mejor_encoder(self, criterio: str = "correlacion") -> Optional[str]:
        """Obtiene el nombre del mejor encoder según el criterio especificado"""
        if not self.resultados_comparacion:
            return None
        
        if criterio == "correlacion":
            mejor_encoder = max(
                self.resultados_comparacion.items(),
                key=lambda x: x[1].get("metricas", {}).get("correlacion_promedio", 0)
                if "metricas" in x[1] else 0
            )
        elif criterio == "complejidad":
            mejor_encoder = min(
                self.resultados_comparacion.items(),
                key=lambda x: x[1].get("metricas", {}).get("complejidad", float('inf'))
                if "metricas" in x[1] else float('inf')
            )
        else:
            return None
        
        return mejor_encoder[0]

if __name__ == "__main__":
    print("🔤 Encoding de Variables Categóricas")
    print("=" * 60)
    
    # Crear dataset de ejemplo
    from fundamentos_preprocesamiento import GeneradorDatasetEjemplo
    
    generador = GeneradorDatasetEjemplo()
    dataset_clientes = generador.generar_dataset_clientes(100)
    
    print(f"📊 Dataset creado: {len(dataset_clientes)} filas")
    
    # Identificar columnas categóricas
    columnas_categoricas = []
    for columna in dataset_clientes[0].keys():
        valores = [fila[columna] for fila in dataset_clientes if fila[columna] is not None]
        if valores and isinstance(valores[0], str):
            columnas_categoricas.append(columna)
    
    print(f"  Columnas categóricas identificadas: {columnas_categoricas}")
    
    # 1. Label Encoding
    print("\n📝 LABEL ENCODING:")
    label_encoder = LabelEncoder()
    clientes_label_encoded = label_encoder.fit_transform(dataset_clientes, columnas_categoricas)
    
    resumen_label = label_encoder.obtener_resumen_encoding()
    print(f"  Resumen: {resumen_label['total_mapeos']} mapeos creados")
    
    # 2. One-Hot Encoding
    print("\n🔥 ONE-HOT ENCODING:")
    onehot_encoder = OneHotEncoder(drop_first=False)
    clientes_onehot_encoded = onehot_encoder.fit_transform(dataset_clientes, columnas_categoricas)
    
    resumen_onehot = onehot_encoder.obtener_resumen_encoding()
    print(f"  Resumen: {resumen_onehot['columnas_encoded']} columnas creadas")
    
    # 3. Target Encoding (usando 'ingresos' como target)
    print("\n🎯 TARGET ENCODING:")
    if 'ingresos' in dataset_clientes[0]:
        target_encoder = TargetEncoder(columna_target='ingresos', estrategia='media')
        clientes_target_encoded = target_encoder.fit_transform(dataset_clientes, columnas_categoricas)
        
        resumen_target = target_encoder.obtener_resumen_encoding()
        print(f"  Resumen: {resumen_target['total_mapeos']} mapeos creados")
    
    # 4. Frequency Encoding
    print("\n📊 FREQUENCY ENCODING:")
    frequency_encoder = FrequencyEncoder()
    clientes_frequency_encoded = frequency_encoder.fit_transform(dataset_clientes, columnas_categoricas)
    
    resumen_frequency = frequency_encoder.obtener_resumen_encoding()
    print(f"  Resumen: {resumen_frequency['total_mapeos']} mapeos creados")
    
    # 5. Ordinal Encoding
    print("\n🔢 ORDINAL ENCODING:")
    orden_educacion = ["Primaria", "Secundaria", "Universidad", "Postgrado"]
    orden_categorias = {"nivel_educacion": orden_educacion}
    
    ordinal_encoder = OrdinalEncoder(orden_categorias=orden_categorias)
    clientes_ordinal_encoded = ordinal_encoder.fit_transform(dataset_clientes, columnas_categoricas)
    
    resumen_ordinal = ordinal_encoder.obtener_resumen_encoding()
    print(f"  Resumen: {resumen_ordinal['total_mapeos']} mapeos creados")
    
    # 6. Comparación de encoders
    print("\n🔍 COMPARACIÓN DE ENCODERS:")
    comparador = ComparadorEncoders()
    
    comparador.agregar_encoder("Label", label_encoder)
    comparador.agregar_encoder("One-Hot", onehot_encoder)
    comparador.agregar_encoder("Frequency", frequency_encoder)
    comparador.agregar_encoder("Ordinal", ordinal_encoder)
    
    if 'ingresos' in dataset_clientes[0]:
        comparador.agregar_encoder("Target", target_encoder)
    
    resultados_comparacion = comparador.comparar_encoders(
        dataset_clientes, 
        columnas_categoricas, 
        columna_target='ingresos' if 'ingresos' in dataset_clientes[0] else None
    )
    
    mejor_por_correlacion = comparador.obtener_mejor_encoder("correlacion")
    print(f"  Mejor encoder por correlación: {mejor_por_correlacion}")
    
    print("\n🎉 ¡Encoding de variables categóricas completado!")
    print("\n📁 Próximos archivos a crear:")
    print("  • feature_engineering.py")
    print("  • pipelines_preprocesamiento.py")
    print("  • ejercicios_practicos.py")

