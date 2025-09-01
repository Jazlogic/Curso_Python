# 🎯 Clase 10: Proyecto Integrador - Calculadora Básica

## 🧭 Navegación del Módulo

- **⬅️ Anterior**: [Clase 9: Módulos Básicos](clase_9_modulos.md)
- **🏠 [Volver al Inicio](../../README.md)**
- **📚 [Volver al Módulo](README.md)**

---

## 🎯 Objetivos de la Clase

- Integrar todos los conceptos aprendidos en el módulo
- Desarrollar una calculadora funcional completa
- Aplicar buenas prácticas de programación
- Implementar manejo de errores robusto
- Crear una interfaz de usuario amigable

---

## 📋 Descripción del Proyecto

### **Calculadora Básica con Python**

Desarrollarás una calculadora completa que integre todos los conceptos aprendidos:
- Variables y tipos de datos
- Operadores matemáticos y lógicos
- Estructuras de control
- Colecciones de datos
- Manipulación de strings
- Funciones y scope
- Manejo de errores básico

---

## 🏗️ Estructura del Proyecto

### **1. Funcionalidades Principales**
- Operaciones básicas (suma, resta, multiplicación, división)
- Operaciones avanzadas (potencia, raíz cuadrada, módulo)
- Historial de operaciones
- Validación de entrada del usuario
- Interfaz de línea de comandos

### **2. Características Técnicas**
- Manejo de errores robusto
- Validación de tipos de datos
- Funciones modulares y reutilizables
- Documentación clara del código
- Interfaz intuitiva para el usuario

---

## 💻 Implementación del Proyecto

### **Paso 1: Estructura Base del Programa**

```python
#!/usr/bin/env python3
"""
Calculadora Básica con Python
Proyecto Integrador - Módulo 1: Fundamentos de Python
"""

import math
import sys
from typing import Union, List, Tuple

# Constantes del programa
VERSION = "1.0.0"
AUTOR = "Estudiante Python"
OPERACIONES_DISPONIBLES = {
    '+': 'suma',
    '-': 'resta', 
    '*': 'multiplicación',
    '/': 'división',
    '**': 'potencia',
    'sqrt': 'raíz cuadrada',
    '%': 'módulo',
    '//': 'división entera'
}

class Calculadora:
    """Clase principal de la calculadora."""
    
    def __init__(self):
        """Inicializa la calculadora."""
        self.historial: List[Tuple[str, Union[int, float], Union[int, float], str, Union[int, float]]] = []
        self.resultado_actual: Union[int, float] = 0
        self.nombre = "Calculadora Python"
    
    def mostrar_bienvenida(self):
        """Muestra mensaje de bienvenida."""
        print("=" * 50)
        print(f"🚀 {self.nombre} v{VERSION}")
        print(f"👨‍💻 Desarrollado por: {AUTOR}")
        print("=" * 50)
        print("\nOperaciones disponibles:")
        for simbolo, nombre in OPERACIONES_DISPONIBLES.items():
            print(f"  {simbolo} → {nombre}")
        print("\nComandos especiales:")
        print("  'historial' → Ver historial de operaciones")
        print("  'limpiar' → Limpiar historial")
        print("  'salir' → Salir del programa")
        print("  'ayuda' → Mostrar esta ayuda")
        print("=" * 50)
    
    def obtener_entrada_usuario(self) -> str:
        """Obtiene y valida la entrada del usuario."""
        try:
            entrada = input("\n🔢 Ingresa una operación (ej: 5 + 3): ").strip()
            return entrada
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            sys.exit(0)
        except EOFError:
            print("\n\n👋 ¡Hasta luego!")
            sys.exit(0)
    
    def validar_entrada(self, entrada: str) -> bool:
        """Valida que la entrada sea correcta."""
        if not entrada:
            return False
        
        # Comandos especiales
        comandos_especiales = ['historial', 'limpiar', 'salir', 'ayuda', 'exit', 'quit']
        if entrada.lower() in comandos_especiales:
            return True
        
        # Validar formato de operación
        partes = entrada.split()
        if len(partes) != 3:
            return False
        
        numero1, operador, numero2 = partes
        
        # Validar que los números sean válidos
        try:
            float(numero1)
            float(numero2)
        except ValueError:
            return False
        
        # Validar operador
        if operador not in OPERACIONES_DISPONIBLES:
            return False
        
        return True
    
    def parsear_operacion(self, entrada: str) -> Tuple[Union[int, float], str, Union[int, float]]:
        """Parsea la entrada en componentes de operación."""
        numero1, operador, numero2 = entrada.split()
        return float(numero1), operador, float(numero2)
    
    def realizar_operacion(self, num1: Union[int, float], operador: str, num2: Union[int, float]) -> Union[int, float]:
        """Realiza la operación matemática especificada."""
        try:
            if operador == '+':
                resultado = num1 + num2
            elif operador == '-':
                resultado = num1 - num2
            elif operador == '*':
                resultado = num1 * num2
            elif operador == '/':
                if num2 == 0:
                    raise ValueError("No se puede dividir por cero")
                resultado = num1 / num2
            elif operador == '**':
                resultado = num1 ** num2
            elif operador == 'sqrt':
                if num1 < 0:
                    raise ValueError("No se puede calcular raíz cuadrada de número negativo")
                resultado = math.sqrt(num1)
            elif operador == '%':
                resultado = num1 % num2
            elif operador == '//':
                if num2 == 0:
                    raise ValueError("No se puede dividir por cero")
                resultado = num1 // num2
            else:
                raise ValueError(f"Operador '{operador}' no soportado")
            
            return resultado
            
        except Exception as e:
            print(f"❌ Error en la operación: {e}")
            return None
    
    def agregar_al_historial(self, num1: Union[int, float], operador: str, num2: Union[int, float], resultado: Union[int, float]):
        """Agrega una operación al historial."""
        operacion = (f"{num1} {operador} {num2}", num1, num2, operador, resultado)
        self.historial.append(operacion)
        
        # Mantener solo las últimas 10 operaciones
        if len(self.historial) > 10:
            self.historial.pop(0)
    
    def mostrar_historial(self):
        """Muestra el historial de operaciones."""
        if not self.historial:
            print("📝 No hay operaciones en el historial.")
            return
        
        print("\n📝 Historial de Operaciones:")
        print("-" * 40)
        for i, (operacion, num1, num2, op, resultado) in enumerate(self.historial, 1):
            print(f"{i:2d}. {operacion} = {resultado}")
        print("-" * 40)
    
    def limpiar_historial(self):
        """Limpia el historial de operaciones."""
        self.historial.clear()
        print("🧹 Historial limpiado exitosamente.")
    
    def mostrar_ayuda(self):
        """Muestra la ayuda del programa."""
        self.mostrar_bienvenida()
    
    def procesar_comando_especial(self, comando: str) -> bool:
        """Procesa comandos especiales del usuario."""
        comando = comando.lower()
        
        if comando in ['salir', 'exit', 'quit']:
            print("\n👋 ¡Gracias por usar la calculadora! ¡Hasta luego!")
            return False
        
        elif comando == 'historial':
            self.mostrar_historial()
        
        elif comando == 'limpiar':
            self.limpiar_historial()
        
        elif comando == 'ayuda':
            self.mostrar_ayuda()
        
        return True
    
    def ejecutar(self):
        """Método principal que ejecuta la calculadora."""
        self.mostrar_bienvenida()
        
        while True:
            try:
                # Obtener entrada del usuario
                entrada = self.obtener_entrada_usuario()
                
                # Procesar comandos especiales
                if entrada.lower() in ['historial', 'limpiar', 'salir', 'ayuda', 'exit', 'quit']:
                    if not self.procesar_comando_especial(entrada):
                        break
                    continue
                
                # Validar entrada
                if not self.validar_entrada(entrada):
                    print("❌ Formato incorrecto. Usa: número operador número")
                    print("   Ejemplo: 5 + 3")
                    continue
                
                # Parsear y ejecutar operación
                num1, operador, num2 = self.parsear_operacion(entrada)
                resultado = self.realizar_operacion(num1, operador, num2)
                
                if resultado is not None:
                    # Mostrar resultado
                    print(f"✅ Resultado: {num1} {operador} {num2} = {resultado}")
                    
                    # Agregar al historial
                    self.agregar_al_historial(num1, operador, num2, resultado)
                    
                    # Actualizar resultado actual
                    self.resultado_actual = resultado
                
            except Exception as e:
                print(f"❌ Error inesperado: {e}")
                print("💡 Intenta de nuevo o escribe 'ayuda' para ver las opciones disponibles")

def main():
    """Función principal del programa."""
    try:
        calculadora = Calculadora()
        calculadora.ejecutar()
    except Exception as e:
        print(f"❌ Error crítico: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

---

## 🧪 Ejercicios de Práctica

### **Ejercicio 1: Extender la Calculadora**

Agrega las siguientes funcionalidades:

```python
# Agregar operaciones trigonométricas
def agregar_funciones_trigonometricas(self):
    """Agrega funciones trigonométricas a la calculadora."""
    # Implementar seno, coseno, tangente
    # Agregar conversiones de grados a radianes
    pass

# Agregar operaciones con listas
def calcular_promedio_lista(self, numeros: List[float]) -> float:
    """Calcula el promedio de una lista de números."""
    if not numeros:
        return 0
    return sum(numeros) / len(numeros)

def encontrar_maximo_minimo(self, numeros: List[float]) -> Tuple[float, float]:
    """Encuentra el máximo y mínimo de una lista."""
    if not numeros:
        return None, None
    return max(numeros), min(numeros)
```

### **Ejercicio 2: Sistema de Configuración**

Crea un sistema de configuración para la calculadora:

```python
class ConfiguracionCalculadora:
    """Maneja la configuración de la calculadora."""
    
    def __init__(self):
        self.precision_decimal = 2
        self.mostrar_historial_por_defecto = True
        self.tema = "claro"  # claro, oscuro
        self.idioma = "español"
    
    def cambiar_precision(self, nueva_precision: int):
        """Cambia la precisión decimal de los resultados."""
        if 0 <= nueva_precision <= 10:
            self.precision_decimal = nueva_precision
            print(f"✅ Precisión cambiada a {nueva_precision} decimales")
        else:
            print("❌ La precisión debe estar entre 0 y 10")
    
    def cambiar_tema(self, nuevo_tema: str):
        """Cambia el tema de la interfaz."""
        temas_validos = ["claro", "oscuro"]
        if nuevo_tema.lower() in temas_validos:
            self.tema = nuevo_tema.lower()
            print(f"✅ Tema cambiado a: {self.tema}")
        else:
            print(f"❌ Tema no válido. Temas disponibles: {', '.join(temas_validos)}")
```

### **Ejercicio 3: Validación Avanzada**

Implementa validaciones más robustas:

```python
def validar_numeros_especiales(self, numero: float) -> bool:
    """Valida números especiales como infinito y NaN."""
    import math
    
    if math.isinf(numero):
        print("⚠️  Advertencia: Número infinito detectado")
        return False
    
    if math.isnan(numero):
        print("⚠️  Advertencia: NaN (Not a Number) detectado")
        return False
    
    return True

def validar_rango_operacion(self, num1: float, operador: str, num2: float) -> bool:
    """Valida que los números estén en rangos seguros."""
    LIMITE_MAXIMO = 1e15
    LIMITE_MINIMO = -1e15
    
    if abs(num1) > LIMITE_MAXIMO or abs(num2) > LIMITE_MAXIMO:
        print("⚠️  Advertencia: Números muy grandes pueden causar problemas de precisión")
        return False
    
    if abs(num1) < 1e-15 and abs(num2) < 1e-15:
        print("⚠️  Advertencia: Números muy pequeños pueden causar problemas de precisión")
        return False
    
    return True
```

---

## 🎨 Mejoras de la Interfaz

### **1. Colores en la Terminal**

```python
class ColoresTerminal:
    """Maneja colores para la terminal."""
    
    # Códigos ANSI para colores
    VERDE = '\033[92m'
    ROJO = '\033[91m'
    AMARILLO = '\033[93m'
    AZUL = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    NEGRITA = '\033[1m'
    
    @classmethod
    def texto_verde(cls, texto: str) -> str:
        """Aplica color verde al texto."""
        return f"{cls.VERDE}{texto}{cls.RESET}"
    
    @classmethod
    def texto_rojo(cls, texto: str) -> str:
        """Aplica color rojo al texto."""
        return f"{cls.ROJO}{texto}{cls.RESET}"
    
    @classmethod
    def texto_amarillo(cls, texto: str) -> str:
        """Aplica color amarillo al texto."""
        return f"{cls.AMARILLO}{texto}{cls.RESET}"
    
    @classmethod
    def texto_negrita(cls, texto: str) -> str:
        """Aplica negrita al texto."""
        return f"{cls.NEGRITA}{texto}{cls.RESET}"
```

### **2. Interfaz Mejorada**

```python
def mostrar_resultado_mejorado(self, num1: float, operador: str, num2: float, resultado: float):
    """Muestra el resultado con formato mejorado."""
    colores = ColoresTerminal()
    
    print("\n" + "=" * 50)
    print(f"{colores.texto_negrita('📊 RESULTADO DE LA OPERACIÓN')}")
    print("=" * 50)
    print(f"  {colores.texto_azul('Primer número:')} {num1}")
    print(f"  {colores.texto_azul('Operación:')} {operador}")
    print(f"  {colores.texto_azul('Segundo número:')} {num2}")
    print(f"  {colores.texto_verde('Resultado:')} {resultado}")
    print("=" * 50)
```

---

## 🔧 Funciones de Utilidad

### **1. Formateo de Números**

```python
def formatear_numero(self, numero: float) -> str:
    """Formatea un número para mejor visualización."""
    if numero == int(numero):
        return str(int(numero))
    
    # Redondear a la precisión configurada
    numero_redondeado = round(numero, self.configuracion.precision_decimal)
    
    # Eliminar ceros innecesarios
    if numero_redondeado == int(numero_redondeado):
        return str(int(numero_redondeado))
    
    return str(numero_redondeado)
```

### **2. Conversión de Unidades**

```python
def convertir_unidades(self, valor: float, unidad_origen: str, unidad_destino: str) -> float:
    """Convierte entre diferentes unidades."""
    conversiones = {
        'longitud': {
            'm': 1.0,
            'cm': 0.01,
            'km': 1000.0,
            'pulgadas': 0.0254,
            'pies': 0.3048
        },
        'peso': {
            'kg': 1.0,
            'g': 0.001,
            'lb': 0.453592,
            'oz': 0.0283495
        }
    }
    
    # Implementar lógica de conversión
    pass
```

---

## 📊 Casos de Prueba

### **1. Operaciones Básicas**
```python
def ejecutar_pruebas_basicas():
    """Ejecuta pruebas de operaciones básicas."""
    calculadora = Calculadora()
    
    # Pruebas de suma
    assert calculadora.realizar_operacion(5, '+', 3) == 8
    assert calculadora.realizar_operacion(-5, '+', 3) == -2
    assert calculadora.realizar_operacion(0, '+', 0) == 0
    
    # Pruebas de multiplicación
    assert calculadora.realizar_operacion(5, '*', 3) == 15
    assert calculadora.realizar_operacion(-5, '*', 3) == -15
    assert calculadora.realizar_operacion(0, '*', 5) == 0
    
    print("✅ Todas las pruebas básicas pasaron")

# Ejecutar pruebas
if __name__ == "__main__":
    ejecutar_pruebas_basicas()
```

### **2. Pruebas de Validación**
```python
def ejecutar_pruebas_validacion():
    """Ejecuta pruebas de validación."""
    calculadora = Calculadora()
    
    # Pruebas de entrada válida
    assert calculadora.validar_entrada("5 + 3") == True
    assert calculadora.validar_entrada("10.5 * 2.3") == True
    assert calculadora.validar_entrada("0 / 5") == True
    
    # Pruebas de entrada inválida
    assert calculadora.validar_entrada("5 +") == False
    assert calculadora.validar_entrada("abc + 3") == False
    assert calculadora.validar_entrada("5 @ 3") == False
    
    print("✅ Todas las pruebas de validación pasaron")
```

---

## 🚀 Ejecutar el Proyecto

### **1. Ejecución Directa**
```bash
python clase_10_proyecto.py
```

### **2. Ejecución como Módulo**
```python
from clase_10_proyecto import Calculadora

calculadora = Calculadora()
calculadora.ejecutar()
```

---

## 📈 Métricas de Evaluación

### **Criterios de Evaluación:**
- ✅ **Funcionalidad (40%)**: Todas las operaciones funcionan correctamente
- ✅ **Código (30%)**: Código limpio, bien estructurado y documentado
- ✅ **Interfaz (20%)**: Interfaz intuitiva y fácil de usar
- ✅ **Manejo de Errores (10%)**: Manejo robusto de errores y validaciones

### **Puntos de Bonificación:**
- 🎯 Funciones adicionales (trigonométricas, conversiones)
- 🎯 Interfaz gráfica o web
- 🎯 Sistema de configuración
- 🎯 Tests automatizados
- 🎯 Documentación completa

---

## 🔍 Resumen del Proyecto

### **Lo que has Aprendido:**
- ✅ Integración de todos los conceptos del módulo
- ✅ Desarrollo de aplicaciones completas
- ✅ Manejo de entrada del usuario
- ✅ Validación y manejo de errores
- ✅ Estructura de código profesional
- ✅ Documentación y comentarios

### **Habilidades Desarrolladas:**
- 🔧 Programación orientada a objetos
- 🔧 Manejo de excepciones
- 🔧 Validación de datos
- 🔧 Interfaz de usuario
- 🔧 Estructura de proyectos
- 🔧 Testing básico

---

## 🎉 ¡Felicidades!

Has completado exitosamente el **Módulo 1: Fundamentos de Python** y has desarrollado tu primer proyecto integrador completo. 

### **Próximos Pasos:**
- 🔄 Revisar y mejorar el código
- 🔄 Agregar funcionalidades adicionales
- 🔄 Implementar tests automatizados
- 🔄 Prepararse para el siguiente módulo

---

**¡Excelente trabajo! Eres un programador Python en desarrollo! 🚀🐍**
