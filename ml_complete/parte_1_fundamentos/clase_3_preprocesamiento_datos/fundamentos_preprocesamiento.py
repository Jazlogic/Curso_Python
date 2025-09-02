# Fundamentos del Preprocesamiento de Datos
# Clase 3: Preprocesamiento de Datos
# Parte 1: Fundamentos del Machine Learning

"""
Este archivo implementa los fundamentos del preprocesamiento de datos
desde cero, incluyendo conceptos básicos, pipeline y estructura fundamental.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional, Union, Callable
from dataclasses import dataclass
from enum import Enum
from abc import ABC, abstractmethod
import copy

class TipoDato(Enum):
    """Tipos de datos que podemos encontrar en datasets"""
    NUMERICO_CONTINUO = "numerico_continuo"
    NUMERICO_DISCRETO = "numerico_discreto"
    CATEGORICO_NOMINAL = "categorico_nominal"
    CATEGORICO_ORDINAL = "categorico_ordinal"
    TEXTO = "texto"
    FECHA = "fecha"
    BOOLEANO = "booleano"

class CalidadDato(Enum):
    """Niveles de calidad de los datos"""
    EXCELENTE = "excelente"
    BUENA = "buena"
    REGULAR = "regular"
    MALA = "mala"
    CRITICA = "critica"

@dataclass
class MetadatoColumna:
    """Metadatos de una columna del dataset"""
    nombre: str
    tipo: TipoDato
    valores_unicos: int
    valores_faltantes: int
    porcentaje_faltantes: float
    calidad: CalidadDato
    rango_min: Optional[float] = None
    rango_max: Optional[float] = None
    valores_posibles: Optional[List[Any]] = None

class ConceptosPreprocesamiento:
    """Explicación de los conceptos fundamentales del preprocesamiento"""
    
    def __init__(self):
        self.conceptos = {
            "preprocesamiento": "Conjunto de técnicas para preparar datos crudos para ML",
            "calidad_datos": "Medida de la confiabilidad y utilidad de los datos",
            "consistencia": "Uniformidad en formato y estructura de los datos",
            "completitud": "Porcentaje de datos no faltantes en el dataset",
            "precisión": "Exactitud y corrección de los valores",
            "validez": "Cumplimiento de restricciones y reglas de negocio"
        }
    
    def explicar_concepto(self, concepto: str) -> str:
        """Explica un concepto específico del preprocesamiento"""
        return self.conceptos.get(concepto, "Concepto no encontrado")
    
    def listar_conceptos(self) -> List[str]:
        """Lista todos los conceptos disponibles"""
        return list(self.conceptos.keys())
    
    def importancia_preprocesamiento(self) -> Dict[str, str]:
        """Explica por qué es importante el preprocesamiento"""
        return {
            "calidad_modelo": "Mejora significativamente el rendimiento del modelo",
            "generalizacion": "Ayuda a que el modelo generalice mejor a nuevos datos",
            "estabilidad": "Reduce la variabilidad en las predicciones",
            "interpretabilidad": "Facilita la comprensión de los resultados",
            "eficiencia": "Optimiza el tiempo de entrenamiento y predicción"
        }

class PipelinePreprocesamiento:
    """Pipeline básico de preprocesamiento de datos"""
    
    def __init__(self):
        self.pasos = []
        self.datos_originales = None
        self.datos_procesados = None
        self.transformaciones = {}
    
    def agregar_paso(self, nombre: str, funcion: Callable, **kwargs):
        """Agrega un paso al pipeline"""
        self.pasos.append({
            "nombre": nombre,
            "funcion": funcion,
            "parametros": kwargs
        })
    
    def ejecutar_pipeline(self, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Ejecuta todo el pipeline de preprocesamiento"""
        self.datos_originales = copy.deepcopy(datos)
        self.datos_procesados = copy.deepcopy(datos)
        
        print(f"🚀 Iniciando pipeline con {len(self.pasos)} pasos...")
        
        for i, paso in enumerate(self.pasos):
            print(f"  📋 Paso {i+1}: {paso['nombre']}")
            
            try:
                self.datos_procesados = paso['funcion'](
                    self.datos_procesados, 
                    **paso['parametros']
                )
                
                # Guardar la transformación aplicada
                self.transformaciones[paso['nombre']] = {
                    "paso": i + 1,
                    "parametros": paso['parametros'],
                    "filas_antes": len(self.datos_originales),
                    "filas_despues": len(self.datos_procesados)
                }
                
                print(f"    ✅ Completado: {len(self.datos_procesados)} filas")
                
            except Exception as e:
                print(f"    ❌ Error en paso {i+1}: {str(e)}")
                return self.datos_originales
        
        print(f"🎉 Pipeline completado exitosamente!")
        return self.datos_procesados
    
    def obtener_resumen(self) -> Dict[str, Any]:
        """Obtiene un resumen del pipeline ejecutado"""
        if not self.transformaciones:
            return {"estado": "Pipeline no ejecutado"}
        
        return {
            "estado": "Pipeline ejecutado",
            "pasos_totales": len(self.pasos),
            "pasos_completados": len(self.transformaciones),
            "datos_originales": len(self.datos_originales) if self.datos_originales else 0,
            "datos_finales": len(self.datos_procesados) if self.datos_procesados else 0,
            "transformaciones": self.transformaciones
        }

class ValidadorDatos:
    """Valida la calidad y consistencia de los datos"""
    
    def __init__(self):
        self.reglas_validacion = {}
        self.errores_encontrados = []
    
    def agregar_regla(self, columna: str, regla: Callable, mensaje_error: str):
        """Agrega una regla de validación para una columna"""
        if columna not in self.reglas_validacion:
            self.reglas_validacion[columna] = []
        
        self.reglas_validacion[columna].append({
            "regla": regla,
            "mensaje": mensaje_error
        })
    
    def validar_dataset(self, datos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Valida todo el dataset según las reglas definidas"""
        self.errores_encontrados = []
        total_errores = 0
        
        print(f"🔍 Validando dataset con {len(datos)} filas...")
        
        for i, fila in enumerate(datos):
            errores_fila = self._validar_fila(fila, i)
            total_errores += len(errores_fila)
            self.errores_encontrados.extend(errores_fila)
        
        resultado = {
            "total_filas": len(datos),
            "total_errores": total_errores,
            "porcentaje_error": (total_errores / (len(datos) * len(self.reglas_validacion))) * 100 if self.reglas_validacion else 0,
            "errores_por_columna": self._agrupar_errores_por_columna(),
            "estado": "Valido" if total_errores == 0 else "Con errores"
        }
        
        print(f"  📊 Resultado: {resultado['estado']} ({total_errores} errores)")
        return resultado
    
    def _validar_fila(self, fila: Dict[str, Any], indice_fila: int) -> List[Dict[str, Any]]:
        """Valida una fila específica del dataset"""
        errores = []
        
        for columna, reglas in self.reglas_validacion.items():
            if columna in fila:
                valor = fila[columna]
                
                for regla_info in reglas:
                    try:
                        if not regla_info["regla"](valor):
                            errores.append({
                                "fila": indice_fila,
                                "columna": columna,
                                "valor": valor,
                                "mensaje": regla_info["mensaje"]
                            })
                    except Exception as e:
                        errores.append({
                            "fila": indice_fila,
                            "columna": columna,
                            "valor": valor,
                            "mensaje": f"Error en validación: {str(e)}"
                        })
            else:
                errores.append({
                    "fila": indice_fila,
                    "columna": columna,
                    "valor": None,
                    "mensaje": "Columna no encontrada"
                })
        
        return errores
    
    def _agrupar_errores_por_columna(self) -> Dict[str, int]:
        """Agrupa los errores por columna"""
        conteo = {}
        for error in self.errores_encontrados:
            columna = error["columna"]
            conteo[columna] = conteo.get(columna, 0) + 1
        return conteo

class GeneradorDatasetEjemplo:
    """Genera datasets de ejemplo para practicar preprocesamiento"""
    
    def __init__(self):
        self.nombres = ["Ana", "Carlos", "María", "Luis", "Sofia", "Juan", "Elena", "Pedro"]
        self.ciudades = ["Madrid", "Barcelona", "Valencia", "Sevilla", "Bilbao", "Málaga"]
        self.departamentos = ["Ventas", "IT", "RRHH", "Marketing", "Finanzas", "Operaciones"]
    
    def generar_dataset_ventas(self, num_filas: int = 100) -> List[Dict[str, Any]]:
        """Genera un dataset de ventas con problemas típicos"""
        dataset = []
        
        for i in range(num_filas):
            # Generar datos con problemas típicos
            venta = {
                "id_venta": i + 1,
                "vendedor": random.choice(self.nombres),
                "ciudad": random.choice(self.ciudades),
                "departamento": random.choice(self.departamentos),
                "monto": round(random.uniform(100, 5000), 2),
                "fecha": f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
                "metodo_pago": random.choice(["Efectivo", "Tarjeta", "Transferencia", ""]),  # Valor faltante
                "comision": round(random.uniform(0.05, 0.15), 3)
            }
            
            # Agregar algunos problemas típicos
            if random.random() < 0.1:  # 10% de valores faltantes
                venta["monto"] = None
            
            if random.random() < 0.05:  # 5% de valores extremos
                venta["monto"] = random.uniform(10000, 100000)
            
            if random.random() < 0.08:  # 8% de inconsistencias
                venta["ciudad"] = "Ciudad_Desconocida"
            
            dataset.append(venta)
        
        return dataset
    
    def generar_dataset_clientes(self, num_filas: int = 50) -> List[Dict[str, Any]]:
        """Genera un dataset de clientes con variables categóricas"""
        dataset = []
        
        for i in range(num_filas):
            cliente = {
                "id_cliente": f"CLI_{i+1:03d}",
                "nombre": random.choice(self.nombres),
                "edad": random.randint(18, 80),
                "genero": random.choice(["M", "F", "O", ""]),  # Valor faltante
                "nivel_educacion": random.choice(["Primaria", "Secundaria", "Universidad", "Postgrado"]),
                "ingresos": random.randint(20000, 150000),
                "activo": random.choice([True, False, None]),  # Valor faltante
                "fecha_registro": f"202{random.randint(0, 4)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
            }
            
            # Agregar problemas típicos
            if random.random() < 0.15:  # 15% de valores faltantes
                cliente["edad"] = None
            
            if random.random() < 0.12:  # 12% de valores extremos
                cliente["ingresos"] = random.randint(500000, 2000000)
            
            dataset.append(cliente)
        
        return dataset

# Funciones de utilidad para preprocesamiento
def detectar_tipo_dato(valor: Any) -> TipoDato:
    """Detecta automáticamente el tipo de dato de un valor"""
    if valor is None:
        return TipoDato.TEXTO  # Por defecto
    
    if isinstance(valor, bool):
        return TipoDato.BOOLEANO
    elif isinstance(valor, (int, float)):
        if isinstance(valor, int) or valor.is_integer():
            return TipoDato.NUMERICO_DISCRETO
        else:
            return TipoDato.NUMERICO_CONTINUO
    elif isinstance(valor, str):
        # Intentar detectar fecha
        if len(valor) == 10 and valor.count("-") == 2:
            try:
                int(valor.split("-")[0]), int(valor.split("-")[1]), int(valor.split("-")[2])
                return TipoDato.FECHA
            except:
                pass
        return TipoDato.TEXTO
    else:
        return TipoDato.TEXTO

def calcular_estadisticas_columna(valores: List[Any]) -> Dict[str, Any]:
    """Calcula estadísticas básicas de una columna"""
    valores_validos = [v for v in valores if v is not None]
    
    if not valores_validos:
        return {
            "total": len(valores),
            "validos": 0,
            "faltantes": len(valores),
            "porcentaje_faltantes": 100.0
        }
    
    stats = {
        "total": len(valores),
        "validos": len(valores_validos),
        "faltantes": len(valores) - len(valores_validos),
        "porcentaje_faltantes": ((len(valores) - len(valores_validos) / len(valores)) * 100)
    }
    
    # Estadísticas específicas por tipo
    tipo = detectar_tipo_dato(valores_validos[0])
    
    if tipo in [TipoDato.NUMERICO_CONTINUO, TipoDato.NUMERICO_DISCRETO]:
        numericos = [float(v) for v in valores_validos if isinstance(v, (int, float))]
        if numericos:
            stats.update({
                "min": min(numericos),
                "max": max(numericos),
                "promedio": sum(numericos) / len(numericos),
                "mediana": sorted(numericos)[len(numericos)//2]
            })
    
    elif tipo == TipoDato.CATEGORICO_NOMINAL:
        conteo = {}
        for valor in valores_validos:
            conteo[valor] = conteo.get(valor, 0) + 1
        stats["valores_unicos"] = len(conteo)
        stats["moda"] = max(conteo.items(), key=lambda x: x[1])[0] if conteo else None
    
    return stats

if __name__ == "__main__":
    print("🔬 Fundamentos del Preprocesamiento de Datos")
    print("=" * 60)
    
    # 1. Conceptos básicos
    print("\n📚 CONCEPTOS FUNDAMENTALES:")
    conceptos = ConceptosPreprocesamiento()
    for concepto in conceptos.listar_conceptos():
        print(f"  • {concepto}: {conceptos.explicar_concepto(concepto)}")
    
    print("\n🎯 IMPORTANCIA DEL PREPROCESAMIENTO:")
    importancia = conceptos.importancia_preprocesamiento()
    for aspecto, descripcion in importancia.items():
        print(f"  • {aspecto}: {descripcion}")
    
    # 2. Pipeline básico
    print("\n🔄 PIPELINE DE PREPROCESAMIENTO:")
    pipeline = PipelinePreprocesamiento()
    
    # Agregar pasos de ejemplo
    pipeline.agregar_paso("Limpieza básica", lambda x: x, descripcion="Paso de limpieza")
    pipeline.agregar_paso("Validación", lambda x: x, descripcion="Paso de validación")
    
    print(f"  Pipeline creado con {len(pipeline.pasos)} pasos")
    
    # 3. Validador de datos
    print("\n✅ VALIDADOR DE DATOS:")
    validador = ValidadorDatos()
    
    # Agregar reglas de ejemplo
    validador.agregar_regla("edad", lambda x: x is None or (isinstance(x, int) and 0 <= x <= 120), 
                           "Edad debe estar entre 0 y 120")
    validador.agregar_regla("monto", lambda x: x is None or (isinstance(x, (int, float)) and x >= 0), 
                           "Monto debe ser positivo")
    
    print(f"  Validador configurado con {len(validador.reglas_validacion)} reglas")
    
    # 4. Generador de datasets
    print("\n📊 GENERADOR DE DATASETS:")
    generador = GeneradorDatasetEjemplo()
    
    dataset_ventas = generador.generar_dataset_ventas(10)
    dataset_clientes = generador.generar_dataset_clientes(5)
    
    print(f"  Dataset de ventas: {len(dataset_ventas)} filas")
    print(f"  Dataset de clientes: {len(dataset_clientes)} filas")
    
    # 5. Análisis de tipos de datos
    print("\n🔍 ANÁLISIS DE TIPOS DE DATOS:")
    if dataset_ventas:
        primera_fila = dataset_ventas[0]
        for columna, valor in primera_fila.items():
            tipo = detectar_tipo_dato(valor)
            print(f"  • {columna}: {valor} → {tipo.value}")
    
    # 6. Estadísticas de columnas
    print("\n📈 ESTADÍSTICAS DE COLUMNAS:")
    if dataset_ventas:
        for columna in dataset_ventas[0].keys():
            valores = [fila[columna] for fila in dataset_ventas]
            stats = calcular_estadisticas_columna(valores)
            print(f"  • {columna}: {stats['validos']} válidos, {stats['faltantes']} faltantes")
    
    print("\n🎉 ¡Fundamentos del preprocesamiento completados!")
    print("\n📁 Próximos archivos a crear:")
    print("  • limpieza_exploracion.py")
    print("  • transformacion_features.py")
    print("  • encoding_categoricas.py")
    print("  • feature_engineering.py")
    print("  • pipelines_preprocesamiento.py")
    print("  • ejercicios_practicos.py")

