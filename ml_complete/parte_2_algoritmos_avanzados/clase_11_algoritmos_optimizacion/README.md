# Clase 11: Algoritmos de Optimización Avanzados

## Descripción General

Esta clase profundiza en algoritmos de optimización avanzados para machine learning, cubriendo desde optimización convexa hasta técnicas no convexas y algoritmos especializados. Los estudiantes aprenderán a implementar y aplicar estos algoritmos para resolver problemas complejos de optimización.

## Objetivos de Aprendizaje

- **Comprender fundamentos de optimización convexa y no convexa**
- **Implementar algoritmos de optimización avanzados desde cero**
- **Aplicar técnicas de optimización a problemas de ML complejos**
- **Optimizar hiperparámetros usando algoritmos sofisticados**
- **Resolver problemas de optimización restringida**
- **Implementar algoritmos de optimización distribuida**

## Contenido Detallado

### 1. Fundamentos de Optimización
- **Problemas convexos vs no convexos**
- **Condiciones de optimalidad (KKT)**
- **Teoría de dualidad**
- **Análisis de convergencia**

### 2. Algoritmos de Optimización Convexa
- **Métodos de punto interior**
- **Programación cuadrática secuencial (SQP)**
- **Métodos de barrera**
- **Optimización semidefinida**

### 3. Algoritmos de Optimización No Convexa
- **Simulated Annealing**
- **Algoritmos genéticos avanzados**
- **Optimización bayesiana**
- **Búsqueda de patrones**

### 4. Optimización de Hiperparámetros
- **Grid Search y Random Search**
- **Bayesian Optimization**
- **Hyperband y BOHB**
- **Optuna y Optuna**

### 5. Optimización Restringida
- **Métodos de penalización**
- **Métodos de barrera**
- **Métodos de multiplicadores de Lagrange**
- **Optimización con restricciones de igualdad/desigualdad**

### 6. Optimización Distribuida
- **Algoritmos paralelos**
- **Optimización federada**
- **Consenso distribuido**
- **Sincronización asíncrona**

## Estructura de Archivos

```
clase_11_algoritmos_optimizacion/
├── README.md                           # Este archivo
├── fundamentos_optimizacion.py         # Conceptos básicos y teoría
├── optimizacion_convexa.py             # Algoritmos para problemas convexos
├── optimizacion_no_convexa.py          # Algoritmos para problemas no convexos
├── optimizacion_hiperparametros.py     # Técnicas de tuning de hiperparámetros
├── optimizacion_restringida.py         # Algoritmos con restricciones
├── optimizacion_distribuida.py         # Algoritmos paralelos y distribuidos
├── aplicaciones_optimizacion.py        # Casos de uso reales
├── ejercicios_practicos_11_1.py        # Ejercicios 1-10: Fundamentos y Convexa
├── ejercicios_practicos_11_2.py        # Ejercicios 11-20: No Convexa y Hiperparámetros
├── ejercicios_practicos_11_3.py        # Ejercicios 21-30: Restringida y Distribuida
├── ejercicios_practicos_completos.py   # Gestor principal para ejecutar todos los ejercicios
└── datasets/                           # Datos para ejercicios
    ├── datos_optimizacion.csv          # Datos para problemas de optimización
    ├── datos_restricciones.csv         # Datos con restricciones
    └── datos_distribuidos.csv          # Datos para optimización distribuida
```

## Ejercicios Prácticos (30 Ejercicios Completos)

### Parte 1: Fundamentos y Optimización Convexa (Ejercicios 1-10)
1. **Análisis de convexidad** - Identificar problemas convexos vs no convexos
2. **Condiciones KKT** - Implementar verificador de condiciones de optimalidad
3. **Dualidad** - Calcular problemas duales y gaps de dualidad
4. **Método de punto interior** - Implementar algoritmo básico
5. **Programación cuadrática** - Resolver problemas QP
6. **Métodos de barrera** - Implementar penalización logarítmica
7. **Análisis de convergencia** - Estudiar tasas de convergencia
8. **Optimización semidefinida** - Problemas SDP básicos
9. **Comparación de métodos** - Evaluar rendimiento de algoritmos convexos
10. **Aplicaciones convexas** - Problemas de ML con restricciones convexas

### Parte 2: Optimización No Convexa y Hiperparámetros (Ejercicios 11-20)
11. **Simulated Annealing** - Implementar algoritmo de recocido simulado
12. **Algoritmos genéticos** - Operadores de cruce y mutación avanzados
13. **Optimización bayesiana** - Gaussian Processes para optimización
14. **Búsqueda de patrones** - Algoritmo Hooke-Jeeves
15. **Grid Search inteligente** - Búsqueda adaptativa en grilla
16. **Random Search** - Estrategias de muestreo inteligente
17. **Bayesian Optimization** - Implementación completa
18. **Hyperband** - Algoritmo de asignación de recursos
19. **BOHB** - Combinación de BO y Hyperband
20. **Comparación de métodos** - Evaluar técnicas de hiperparámetros

### Parte 3: Optimización Restringida y Distribuida (Ejercicios 21-30)
21. **Métodos de penalización** - Penalización cuadrática y exacta
22. **Métodos de barrera** - Barreras logarítmicas y exponenciales
23. **Multiplicadores de Lagrange** - Método de aumentación
24. **Restricciones de igualdad** - Métodos de proyección
25. **Restricciones de desigualdad** - Métodos de activación
26. **Optimización paralela** - Algoritmos sincrónicos
27. **Optimización asíncrona** - Métodos de consenso
28. **Optimización federada** - Aprendizaje distribuido
29. **Sincronización** - Protocolos de coordinación
30. **Aplicaciones completas** - Problemas reales de optimización

## Casos de Uso del Mundo Real

### 1. Optimización de Portafolios
- **Problema**: Maximizar retorno con restricciones de riesgo
- **Solución**: Programación cuadrática con restricciones
- **Métricas**: Sharpe ratio, VaR, retorno esperado

### 2. Tuning de Hiperparámetros
- **Problema**: Optimizar arquitectura de redes neuronales
- **Solución**: Bayesian Optimization + Hyperband
- **Métricas**: Accuracy, tiempo de entrenamiento, recursos

### 3. Optimización de Recursos
- **Problema**: Asignar recursos computacionales
- **Solución**: Optimización distribuida con restricciones
- **Métricas**: Eficiencia, latencia, throughput

### 4. Aprendizaje Federado
- **Problema**: Entrenar modelos en datos distribuidos
- **Solución**: Optimización federada asíncrona
- **Métricas**: Convergencia, comunicación, privacidad

## Datasets Incluidos

### 1. Datos de Optimización (`datos_optimizacion.csv`)
- **Propósito**: Problemas de optimización general
- **Características**: 100 muestras, 10 features
- **Objetivo**: Función objetivo a minimizar

### 2. Datos con Restricciones (`datos_restricciones.csv`)
- **Propósito**: Problemas de optimización restringida
- **Características**: 80 muestras, 8 features
- **Restricciones**: 5 restricciones de desigualdad

### 3. Datos Distribuidos (`datos_distribuidos.csv`)
- **Propósito**: Optimización distribuida
- **Características**: 120 muestras, 12 features
- **Particiones**: 4 particiones para simular nodos

## Resultados Esperados

Al completar esta clase, los estudiantes serán capaces de:

- **Implementar algoritmos de optimización avanzados** desde cero
- **Resolver problemas convexos y no convexos** complejos
- **Optimizar hiperparámetros** usando técnicas sofisticadas
- **Manejar restricciones** en problemas de optimización
- **Implementar optimización distribuida** para ML a gran escala
- **Aplicar conocimientos** a problemas reales de optimización
- **Completar 30 ejercicios prácticos** cubriendo todos los conceptos
- **Dominar técnicas avanzadas** de optimización matemática
- **Prepararse para investigación** en optimización de ML

## Navegación

### Navegación hacia adelante:
- **Siguiente clase**: [Clase 12: Aprendizaje Semi-Supervisado](../clase_12_aprendizaje_semi_supervisado/README.md)
- **Siguiente parte**: [Parte 3: Deep Learning](../../parte_3_deep_learning/README.md)

### Navegación hacia atrás:
- **Clase anterior**: [Clase 10: Redes Neuronales Básicas](../clase_10_redes_neuronales_basicas/README.md)
- **Parte anterior**: [Parte 1: Fundamentos del Machine Learning](../../parte_1_fundamentos/README.md)

### Navegación principal:
- **Volver al inicio**: [Módulo Extra: Machine Learning Completo](../../README.md)

## Requisitos Previos

- **Clase 1**: Matemáticas y Estadística para ML
- **Clase 2**: Introducción a Machine Learning
- **Clase 10**: Redes Neuronales Básicas
- **Conocimientos de cálculo** y álgebra lineal
- **Experiencia con algoritmos** de optimización básicos

## Tiempo Estimado

- **Teoría**: 3-4 horas
- **Implementación**: 5-7 horas
- **Ejercicios prácticos**: 7-9 horas (30 ejercicios completos)
- **Total**: 15-20 horas

---

**Nota**: Esta clase es fundamental para investigadores y profesionales que necesitan resolver problemas de optimización complejos en machine learning. Se requiere un sólido fundamento matemático.

