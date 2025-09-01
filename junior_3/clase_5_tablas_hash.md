# Clase 5: Tablas Hash

## Objetivos de la Clase
- Comprender el funcionamiento de las tablas hash
- Implementar funciones hash personalizadas
- Resolver colisiones usando diferentes estrategias
- Analizar el rendimiento de las tablas hash

## Contenido Teórico

### ¿Qué son las Tablas Hash?
Una tabla hash es una estructura de datos que permite acceso rápido a los elementos mediante una función hash que convierte la clave en un índice del array.

**Características principales:**
- Acceso O(1) en el caso promedio
- Almacenamiento de pares clave-valor
- Uso de funciones hash para distribuir elementos

### Funciones Hash
Una función hash debe ser:
- **Determinística**: misma entrada siempre produce misma salida
- **Uniforme**: distribuir elementos uniformemente
- **Eficiente**: cálculo rápido
- **Resistente a colisiones**: minimizar colisiones

### Resolución de Colisiones
Cuando dos claves producen el mismo hash, se produce una colisión. Existen varias estrategias:

1. **Encadenamiento**: cada bucket contiene una lista de elementos
2. **Direccionamiento abierto**: buscar el siguiente bucket disponible
3. **Doble hash**: usar una segunda función hash

## Implementación Práctica

### Tabla Hash Básica con Encadenamiento

```python
class NodoHash:
    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.siguiente = None

class TablaHash:
    def __init__(self, capacidad=10):
        self.capacidad = capacidad
        self.tabla = [None] * capacidad
        self.tamano = 0
    
    def _hash(self, clave):
        """Función hash simple usando el módulo"""
        if isinstance(clave, str):
            # Hash para strings
            hash_valor = 0
            for char in clave:
                hash_valor = (hash_valor * 31 + ord(char)) % self.capacidad
            return hash_valor
        else:
            # Hash para números
            return hash(clave) % self.capacidad
    
    def insertar(self, clave, valor):
        """Insertar un par clave-valor"""
        indice = self._hash(clave)
        
        # Si el bucket está vacío
        if self.tabla[indice] is None:
            self.tabla[indice] = NodoHash(clave, valor)
            self.tamano += 1
            return
        
        # Buscar si la clave ya existe
        actual = self.tabla[indice]
        while actual:
            if actual.clave == clave:
                actual.valor = valor  # Actualizar valor
                return
            if actual.siguiente is None:
                break
            actual = actual.siguiente
        
        # Agregar nuevo nodo al final de la cadena
        actual.siguiente = NodoHash(clave, valor)
        self.tamano += 1
    
    def obtener(self, clave):
        """Obtener valor por clave"""
        indice = self._hash(clave)
        actual = self.tabla[indice]
        
        while actual:
            if actual.clave == clave:
                return actual.valor
            actual = actual.siguiente
        
        return None  # Clave no encontrada
    
    def eliminar(self, clave):
        """Eliminar un par clave-valor"""
        indice = self._hash(clave)
        
        if self.tabla[indice] is None:
            return False
        
        # Si es el primer nodo
        if self.tabla[indice].clave == clave:
            self.tabla[indice] = self.tabla[indice].siguiente
            self.tamano -= 1
            return True
        
        # Buscar en la cadena
        actual = self.tabla[indice]
        while actual.siguiente:
            if actual.siguiente.clave == clave:
                actual.siguiente = actual.siguiente.siguiente
                self.tamano -= 1
                return True
            actual = actual.siguiente
        
        return False
    
    def __len__(self):
        return self.tamano
    
    def __contains__(self, clave):
        return self.obtener(clave) is not None
    
    def mostrar_estado(self):
        """Mostrar el estado actual de la tabla"""
        print(f"Capacidad: {self.capacidad}, Elementos: {self.tamano}")
        for i, bucket in enumerate(self.tabla):
            if bucket:
                print(f"Bucket {i}: ", end="")
                actual = bucket
                while actual:
                    print(f"({actual.clave}: {actual.valor})", end=" -> ")
                    actual = actual.siguiente
                print("None")
            else:
                print(f"Bucket {i}: Vacío")
```

### Tabla Hash con Direccionamiento Abierto

```python
class TablaHashAbierta:
    def __init__(self, capacidad=10):
        self.capacidad = capacidad
        self.tabla = [None] * capacidad
        self.tamano = 0
        self.claves = [None] * capacidad
    
    def _hash(self, clave):
        """Función hash principal"""
        if isinstance(clave, str):
            hash_valor = 0
            for char in clave:
                hash_valor = (hash_valor * 31 + ord(char)) % self.capacidad
            return hash_valor
        else:
            return hash(clave) % self.capacidad
    
    def _hash2(self, clave):
        """Función hash secundaria para doble hash"""
        return 1 + (hash(clave) % (self.capacidad - 1))
    
    def _buscar_siguiente(self, indice_inicial, clave):
        """Buscar el siguiente bucket disponible usando doble hash"""
        i = 0
        while i < self.capacidad:
            indice = (indice_inicial + i * self._hash2(clave)) % self.capacidad
            if self.tabla[indice] is None or self.claves[indice] == clave:
                return indice
            i += 1
        return None
    
    def insertar(self, clave, valor):
        """Insertar usando direccionamiento abierto"""
        if self.tamano >= self.capacidad:
            raise ValueError("Tabla hash llena")
        
        indice = self._hash(clave)
        indice_final = self._buscar_siguiente(indice, clave)
        
        if indice_final is None:
            raise ValueError("No se puede insertar")
        
        # Si la clave ya existe, actualizar
        if self.claves[indice_final] == clave:
            self.tabla[indice_final] = valor
        else:
            # Insertar nuevo elemento
            self.tabla[indice_final] = valor
            self.claves[indice_final] = clave
            self.tamano += 1
    
    def obtener(self, clave):
        """Obtener valor por clave"""
        indice = self._hash(clave)
        indice_final = self._buscar_siguiente(indice, clave)
        
        if indice_final is not None and self.claves[indice_final] == clave:
            return self.tabla[indice_final]
        return None
    
    def eliminar(self, clave):
        """Eliminar elemento (marcar como eliminado)"""
        indice = self._hash(clave)
        indice_final = self._buscar_siguiente(indice, clave)
        
        if indice_final is not None and self.claves[indice_final] == clave:
            self.tabla[indice_final] = None
            self.claves[indice_final] = None
            self.tamano -= 1
            return True
        return False
```

### Diccionario Personalizado con Tabla Hash

```python
class MiDiccionario:
    def __init__(self):
        self.tabla = TablaHash()
    
    def __setitem__(self, clave, valor):
        self.tabla.insertar(clave, valor)
    
    def __getitem__(self, clave):
        valor = self.tabla.obtener(clave)
        if valor is None:
            raise KeyError(f"Clave '{clave}' no encontrada")
        return valor
    
    def __delitem__(self, clave):
        if not self.tabla.eliminar(clave):
            raise KeyError(f"Clave '{clave}' no encontrada")
    
    def __contains__(self, clave):
        return clave in self.tabla
    
    def __len__(self):
        return len(self.tabla)
    
    def get(self, clave, valor_por_defecto=None):
        """Obtener valor con valor por defecto"""
        valor = self.tabla.obtener(clave)
        return valor if valor is not None else valor_por_defecto
    
    def keys(self):
        """Obtener todas las claves"""
        claves = []
        for bucket in self.tabla.tabla:
            actual = bucket
            while actual:
                claves.append(actual.clave)
                actual = actual.siguiente
        return claves
    
    def values(self):
        """Obtener todos los valores"""
        valores = []
        for bucket in self.tabla.tabla:
            actual = bucket
            while actual:
                valores.append(actual.valor)
                actual = actual.siguiente
        return valores
    
    def items(self):
        """Obtener todos los pares clave-valor"""
        items = []
        for bucket in self.tabla.tabla:
            actual = bucket
            while actual:
                items.append((actual.clave, actual.valor))
                actual = actual.siguiente
        return items
```

## Ejercicios Prácticos

### Ejercicio 1: Sistema de Cache con Tabla Hash
Implementa un sistema de cache que almacene resultados de funciones costosas:

```python
class Cache:
    def __init__(self, capacidad_maxima=100):
        self.tabla = TablaHash(capacidad_maxima)
        self.capacidad_maxima = capacidad_maxima
        self.orden_acceso = []  # Para implementar LRU
    
    def obtener(self, clave):
        valor = self.tabla.obtener(clave)
        if valor is not None:
            # Mover al final (más reciente)
            if clave in self.orden_acceso:
                self.orden_acceso.remove(clave)
            self.orden_acceso.append(clave)
        return valor
    
    def insertar(self, clave, valor):
        # Si está lleno, eliminar el menos usado
        if len(self.tabla) >= self.capacidad_maxima and clave not in self.tabla:
            clave_lru = self.orden_acceso.pop(0)
            self.tabla.eliminar(clave_lru)
        
        self.tabla.insertar(clave, valor)
        if clave not in self.orden_acceso:
            self.orden_acceso.append(clave)
    
    def limpiar(self):
        self.tabla = TablaHash(self.capacidad_maxima)
        self.orden_acceso.clear()

# Función decorator para cache
def cachear(funcion):
    cache = Cache()
    
    def wrapper(*args, **kwargs):
        clave = str(args) + str(sorted(kwargs.items()))
        resultado = cache.obtener(clave)
        if resultado is None:
            resultado = funcion(*args, **kwargs)
            cache.insertar(clave, resultado)
        return resultado
    
    return wrapper

# Ejemplo de uso
@cachear
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
```

### Ejercicio 2: Contador de Frecuencias
Implementa un contador que mantenga la frecuencia de elementos:

```python
class ContadorFrecuencias:
    def __init__(self):
        self.tabla = TablaHash()
    
    def contar(self, elemento):
        """Incrementar contador de un elemento"""
        frecuencia_actual = self.tabla.obtener(elemento) or 0
        self.tabla.insertar(elemento, frecuencia_actual + 1)
    
    def obtener_frecuencia(self, elemento):
        """Obtener frecuencia de un elemento"""
        return self.tabla.obtener(elemento) or 0
    
    def elementos_mas_frecuentes(self, n=5):
        """Obtener los n elementos más frecuentes"""
        items = self.tabla.items()
        # Ordenar por frecuencia descendente
        items_ordenados = sorted(items, key=lambda x: x[1], reverse=True)
        return items_ordenados[:n]
    
    def total_elementos(self):
        """Total de elementos contados"""
        return sum(self.tabla.values())

# Ejemplo de uso
contador = ContadorFrecuencias()
texto = "hola mundo hola python mundo hola"
for palabra in texto.split():
    contador.contar(palabra)

print("Frecuencias:", contador.tabla.items())
print("Más frecuentes:", contador.elementos_mas_frecuentes(3))
```

### Ejercicio 3: Tabla Hash con Factor de Carga
Implementa una tabla hash que se redimensione automáticamente:

```python
class TablaHashDinamica:
    def __init__(self, capacidad_inicial=10, factor_carga_maximo=0.75):
        self.capacidad = capacidad_inicial
        self.factor_carga_maximo = factor_carga_maximo
        self.tabla = TablaHash(capacidad_inicial)
    
    def _factor_carga(self):
        """Calcular factor de carga actual"""
        return len(self.tabla) / self.capacidad
    
    def _redimensionar(self):
        """Redimensionar la tabla cuando se excede el factor de carga"""
        if self._factor_carga() > self.factor_carga_maximo:
            # Crear nueva tabla con doble capacidad
            nueva_capacidad = self.capacidad * 2
            nueva_tabla = TablaHash(nueva_capacidad)
            
            # Reinsertar todos los elementos
            for bucket in self.tabla.tabla:
                actual = bucket
                while actual:
                    nueva_tabla.insertar(actual.clave, actual.valor)
                    actual = actual.siguiente
            
            self.tabla = nueva_tabla
            self.capacidad = nueva_capacidad
            print(f"Tabla redimensionada a {nueva_capacidad}")
    
    def insertar(self, clave, valor):
        self.tabla.insertar(clave, valor)
        self._redimensionar()
    
    def obtener(self, clave):
        return self.tabla.obtener(clave)
    
    def eliminar(self, clave):
        return self.tabla.eliminar(clave)
    
    def __len__(self):
        return len(self.tabla)
    
    def estadisticas(self):
        """Mostrar estadísticas de la tabla"""
        return {
            'capacidad': self.capacidad,
            'elementos': len(self.tabla),
            'factor_carga': self._factor_carga(),
            'factor_carga_maximo': self.factor_carga_maximo
        }
```

## Análisis de Rendimiento

### Complejidad Temporal
- **Inserción**: O(1) promedio, O(n) en el peor caso
- **Búsqueda**: O(1) promedio, O(n) en el peor caso
- **Eliminación**: O(1) promedio, O(n) en el peor caso

### Factores que Afectan el Rendimiento
1. **Factor de carga**: relación entre elementos y capacidad
2. **Calidad de la función hash**: distribución uniforme
3. **Estrategia de resolución de colisiones**
4. **Tamaño de la tabla**

### Optimizaciones
- **Redimensionamiento dinámico**: mantener factor de carga bajo
- **Función hash criptográfica**: para mejor distribución
- **Buckets de tamaño fijo**: para mejor localidad de cache
- **Hashing perfecto**: para conjuntos estáticos

## Proyecto Integrador: Sistema de Gestión de Usuarios

Crea un sistema que gestione usuarios con diferentes tipos de cuentas:

```python
class Usuario:
    def __init__(self, id_usuario, nombre, email, tipo="normal"):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.email = email
        self.tipo = tipo
        self.fecha_registro = datetime.now()
        self.activo = True
    
    def __str__(self):
        return f"Usuario({self.id_usuario}: {self.nombre})"

class GestorUsuarios:
    def __init__(self):
        self.usuarios_por_id = TablaHashDinamica()
        self.usuarios_por_email = TablaHashDinamica()
        self.usuarios_por_tipo = TablaHashDinamica()
    
    def registrar_usuario(self, usuario):
        """Registrar un nuevo usuario"""
        # Verificar que el email no exista
        if self.usuarios_por_email.obtener(usuario.email):
            raise ValueError(f"Email {usuario.email} ya registrado")
        
        # Insertar en todas las tablas
        self.usuarios_por_id.insertar(usuario.id_usuario, usuario)
        self.usuarios_por_email.insertar(usuario.email, usuario)
        
        # Agregar a la lista de usuarios por tipo
        usuarios_tipo = self.usuarios_por_tipo.obtener(usuario.tipo) or []
        usuarios_tipo.append(usuario)
        self.usuarios_por_tipo.insertar(usuario.tipo, usuarios_tipo)
    
    def buscar_por_id(self, id_usuario):
        """Buscar usuario por ID"""
        return self.usuarios_por_id.obtener(id_usuario)
    
    def buscar_por_email(self, email):
        """Buscar usuario por email"""
        return self.usuarios_por_email.obtener(email)
    
    def usuarios_por_tipo(self, tipo):
        """Obtener todos los usuarios de un tipo"""
        return self.usuarios_por_tipo.obtener(tipo) or []
    
    def eliminar_usuario(self, id_usuario):
        """Eliminar usuario del sistema"""
        usuario = self.buscar_por_id(id_usuario)
        if usuario:
            # Eliminar de todas las tablas
            self.usuarios_por_id.eliminar(id_usuario)
            self.usuarios_por_email.eliminar(usuario.email)
            
            # Actualizar lista por tipo
            usuarios_tipo = self.usuarios_por_tipo.obtener(usuario.tipo) or []
            if usuario in usuarios_tipo:
                usuarios_tipo.remove(usuario)
                self.usuarios_por_tipo.insertar(usuario.tipo, usuarios_tipo)
            
            return True
        return False
    
    def estadisticas(self):
        """Estadísticas del sistema"""
        return {
            'total_usuarios': len(self.usuarios_por_id),
            'usuarios_por_tipo': {
                tipo: len(usuarios) 
                for tipo, usuarios in self.usuarios_por_tipo.items()
            },
            'tabla_hash_estadisticas': self.usuarios_por_id.estadisticas()
        }
```

## Resumen de la Clase

En esta clase has aprendido:

✅ **Conceptos fundamentales** de las tablas hash y funciones hash
✅ **Implementación de tablas hash** con encadenamiento y direccionamiento abierto
✅ **Resolución de colisiones** usando diferentes estrategias
✅ **Diccionarios personalizados** basados en tablas hash
✅ **Análisis de rendimiento** y optimizaciones
✅ **Aplicaciones prácticas** como cache, contadores y gestores

## Próxima Clase

En la **Clase 6: Algoritmos de Búsqueda**, aprenderás:
- Búsqueda lineal y binaria
- Búsqueda en árboles y grafos
- Algoritmos de búsqueda heurística
- Optimización de búsquedas

---

**Navegación del Curso:**
- [← Clase 4: Grafos](clase_4_grafos.md)
- [Clase 6: Algoritmos de Búsqueda →](clase_6_algoritmos_busqueda.md)
- [Volver al README del Módulo 3](README.md)
- [Volver al Índice Completo](../../INDICE_COMPLETO.md)
