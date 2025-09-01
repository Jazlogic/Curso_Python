# Clase 9: Testing Avanzado

## Descripción

El testing avanzado es fundamental para crear aplicaciones robustas y mantenibles. En esta clase aprenderás técnicas avanzadas de testing usando pytest, mocks, stubs, y testing de performance.

## Objetivos

- Comprender testing avanzado con pytest
- Implementar mocks y stubs
- Testear excepciones y casos edge
- Realizar testing de performance
- Aplicar testing en casos prácticos

## Contenido Teórico

### 1. Testing con pytest

Framework moderno para testing en Python:

```python
import pytest
from unittest.mock import Mock, patch, MagicMock

class Calculadora:
    def sumar(self, a, b):
        return a + b
    
    def dividir(self, a, b):
        if b == 0:
            raise ValueError("División por cero")
        return a / b
    
    def obtener_resultado_externo(self, operacion):
        # Simular llamada a servicio externo
        import requests
        response = requests.get(f"https://api.ejemplo.com/calc/{operacion}")
        return response.json()['resultado']

# Tests básicos
def test_suma():
    calc = Calculadora()
    assert calc.sumar(2, 3) == 5
    assert calc.sumar(-1, 1) == 0

def test_division():
    calc = Calculadora()
    assert calc.dividir(10, 2) == 5
    assert calc.dividir(5, 2) == 2.5

def test_division_por_cero():
    calc = Calculadora()
    with pytest.raises(ValueError, match="División por cero"):
        calc.dividir(10, 0)

# Tests con parámetros
@pytest.mark.parametrize("a,b,esperado", [
    (1, 1, 2),
    (0, 0, 0),
    (-1, 1, 0),
    (100, 200, 300)
])
def test_suma_parametrizada(a, b, esperado):
    calc = Calculadora()
    assert calc.sumar(a, b) == esperado

# Tests con fixtures
@pytest.fixture
def calculadora():
    return Calculadora()

@pytest.fixture
def calculadora_mock():
    calc = Calculadora()
    calc.sumar = Mock(return_value=42)
    return calc

def test_con_fixture(calculadora):
    assert calculadora.sumar(20, 22) == 42

def test_con_mock(calculadora_mock):
    assert calculadora_mock.sumar(1, 1) == 42
    calculadora_mock.sumar.assert_called_once_with(1, 1)
```

### 2. Mocks y Stubs

Simular dependencias externas:

```python
from unittest.mock import Mock, patch, MagicMock

class ServicioExterno:
    def obtener_datos(self, id):
        # Simular servicio externo
        pass

class UsuarioService:
    def __init__(self, servicio_externo):
        self.servicio_externo = servicio_externo
    
    def obtener_usuario(self, id):
        datos = self.servicio_externo.obtener_datos(id)
        if datos:
            return {"id": id, "nombre": datos.get("nombre", "Desconocido")}
        return None

# Test con mock
def test_obtener_usuario_con_mock():
    # Crear mock del servicio externo
    mock_servicio = Mock()
    mock_servicio.obtener_datos.return_value = {"nombre": "Juan"}
    
    # Crear servicio con mock
    usuario_service = UsuarioService(mock_servicio)
    
    # Ejecutar test
    resultado = usuario_service.obtener_usuario(1)
    
    # Verificar resultado
    assert resultado == {"id": 1, "nombre": "Juan"}
    
    # Verificar que se llamó el método
    mock_servicio.obtener_datos.assert_called_once_with(1)

# Test con patch
@patch('requests.get')
def test_obtener_resultado_externo(mock_get):
    # Configurar mock
    mock_response = Mock()
    mock_response.json.return_value = {"resultado": 42}
    mock_get.return_value = mock_response
    
    # Ejecutar test
    calc = Calculadora()
    resultado = calc.obtener_resultado_externo("suma")
    
    # Verificar
    assert resultado == 42
    mock_get.assert_called_once_with("https://api.ejemplo.com/calc/suma")

# Test con MagicMock
def test_magic_mock():
    mock = MagicMock()
    mock.metodo_magico()
    mock.otro_metodo.return_value = "resultado"
    
    # MagicMock permite cualquier llamada
    assert mock.metodo_magico.called
    assert mock.otro_metodo() == "resultado"
```

### 3. Testing de Excepciones

Verificar manejo correcto de errores:

```python
class ValidadorUsuario:
    def validar_edad(self, edad):
        if not isinstance(edad, int):
            raise TypeError("La edad debe ser un entero")
        if edad < 0:
            raise ValueError("La edad no puede ser negativa")
        if edad > 150:
            raise ValueError("La edad no puede ser mayor a 150")
        return True
    
    def validar_email(self, email):
        if not email or '@' not in email:
            raise ValueError("Email inválido")
        return True

# Tests de excepciones
def test_validar_edad_tipo_invalido():
    validador = ValidadorUsuario()
    with pytest.raises(TypeError, match="La edad debe ser un entero"):
        validador.validar_edad("25")

def test_validar_edad_negativa():
    validador = ValidadorUsuario()
    with pytest.raises(ValueError, match="La edad no puede ser negativa"):
        validador.validar_edad(-5)

def test_validar_edad_muy_alta():
    validador = ValidadorUsuario()
    with pytest.raises(ValueError, match="La edad no puede ser mayor a 150"):
        validador.validar_edad(200)

def test_validar_edad_valida():
    validador = ValidadorUsuario()
    assert validador.validar_edad(25) == True

def test_validar_email_invalido():
    validador = ValidadorUsuario()
    with pytest.raises(ValueError, match="Email inválido"):
        validador.validar_email("")
    
    with pytest.raises(ValueError, match="Email inválido"):
        validador.validar_email("email_sin_arroba")

def test_validar_email_valido():
    validador = ValidadorUsuario()
    assert validador.validar_email("usuario@ejemplo.com") == True
```

### 4. Testing de Performance

Medir rendimiento del código:

```python
import time
import pytest
from functools import wraps

def medir_tiempo(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        inicio = time.time()
        resultado = func(*args, **kwargs)
        tiempo = time.time() - inicio
        print(f"{func.__name__} tomó {tiempo:.6f} segundos")
        return resultado
    return wrapper

class AlgoritmoLento:
    @medir_tiempo
    def fibonacci_recursivo(self, n):
        if n <= 1:
            return n
        return self.fibonacci_recursivo(n-1) + self.fibonacci_recursivo(n-2)
    
    @medir_tiempo
    def fibonacci_iterativo(self, n):
        if n <= 1:
            return n
        
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        return b

# Tests de performance
@pytest.mark.slow
def test_fibonacci_performance():
    algo = AlgoritmoLento()
    
    # Test con número pequeño
    inicio = time.time()
    resultado1 = algo.fibonacci_recursivo(10)
    tiempo1 = time.time() - inicio
    
    inicio = time.time()
    resultado2 = algo.fibonacci_iterativo(10)
    tiempo2 = time.time() - inicio
    
    # Verificar que ambos dan el mismo resultado
    assert resultado1 == resultado2 == 55
    
    # Verificar que el iterativo es más rápido
    assert tiempo2 < tiempo1

# Test con timeout
@pytest.mark.timeout(5)  # 5 segundos máximo
def test_fibonacci_timeout():
    algo = AlgoritmoLento()
    # Este test debería fallar por timeout
    resultado = algo.fibonacci_recursivo(35)
    assert resultado > 0
```

## Ejercicios Prácticos

### Ejercicio 1: Testing de Sistema de Usuarios

Implementa tests completos para un sistema de usuarios:

```python
class Usuario:
    def __init__(self, id, nombre, email, edad):
        self.id = id
        self.nombre = nombre
        self.email = email
        self.edad = edad
        self.activo = True
    
    def activar(self):
        self.activo = True
    
    def desactivar(self):
        self.activo = False
    
    def es_mayor_de_edad(self):
        return self.edad >= 18

class UsuarioRepository:
    def __init__(self):
        self.usuarios = {}
    
    def guardar(self, usuario):
        self.usuarios[usuario.id] = usuario
        return usuario
    
    def obtener(self, id):
        return self.usuarios.get(id)
    
    def listar(self):
        return list(self.usuarios.values())
    
    def eliminar(self, id):
        if id in self.usuarios:
            del self.usuarios[id]
            return True
        return False

class UsuarioService:
    def __init__(self, repository):
        self.repository = repository
    
    def crear_usuario(self, nombre, email, edad):
        if edad < 0:
            raise ValueError("La edad no puede ser negativa")
        
        if '@' not in email:
            raise ValueError("Email inválido")
        
        usuario = Usuario(len(self.repository.listar()) + 1, nombre, email, edad)
        return self.repository.guardar(usuario)
    
    def obtener_usuario(self, id):
        usuario = self.repository.obtener(id)
        if not usuario:
            raise ValueError(f"Usuario con ID {id} no encontrado")
        return usuario
    
    def activar_usuario(self, id):
        usuario = self.obtener_usuario(id)
        usuario.activar()
        return usuario

# Tests del sistema
class TestUsuario:
    def test_crear_usuario(self):
        usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
        assert usuario.nombre == "Juan"
        assert usuario.email == "juan@ejemplo.com"
        assert usuario.edad == 25
        assert usuario.activo == True
    
    def test_activar_desactivar(self):
        usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
        usuario.desactivar()
        assert usuario.activo == False
        
        usuario.activar()
        assert usuario.activo == True
    
    def test_es_mayor_de_edad(self):
        usuario_joven = Usuario(1, "Juan", "juan@ejemplo.com", 16)
        usuario_adulto = Usuario(2, "Ana", "ana@ejemplo.com", 25)
        
        assert not usuario_joven.es_mayor_de_edad()
        assert usuario_adulto.es_mayor_de_edad()

class TestUsuarioRepository:
    def test_guardar_y_obtener(self):
        repo = UsuarioRepository()
        usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
        
        repo.guardar(usuario)
        usuario_obtenido = repo.obtener(1)
        
        assert usuario_obtenido == usuario
    
    def test_listar_usuarios(self):
        repo = UsuarioRepository()
        usuario1 = Usuario(1, "Juan", "juan@ejemplo.com", 25)
        usuario2 = Usuario(2, "Ana", "ana@ejemplo.com", 30)
        
        repo.guardar(usuario1)
        repo.guardar(usuario2)
        
        usuarios = repo.listar()
        assert len(usuarios) == 2
        assert usuario1 in usuarios
        assert usuario2 in usuarios
    
    def test_eliminar_usuario(self):
        repo = UsuarioRepository()
        usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
        
        repo.guardar(usuario)
        assert repo.eliminar(1) == True
        assert repo.obtener(1) is None

class TestUsuarioService:
    def test_crear_usuario_valido(self):
        repo = UsuarioRepository()
        service = UsuarioService(repo)
        
        usuario = service.crear_usuario("Juan", "juan@ejemplo.com", 25)
        
        assert usuario.nombre == "Juan"
        assert usuario.email == "juan@ejemplo.com"
        assert usuario.edad == 25
    
    def test_crear_usuario_edad_invalida(self):
        repo = UsuarioRepository()
        service = UsuarioService(repo)
        
        with pytest.raises(ValueError, match="La edad no puede ser negativa"):
            service.crear_usuario("Juan", "juan@ejemplo.com", -5)
    
    def test_crear_usuario_email_invalido(self):
        repo = UsuarioRepository()
        service = UsuarioService(repo)
        
        with pytest.raises(ValueError, match="Email inválido"):
            service.crear_usuario("Juan", "email_invalido", 25)
    
    def test_obtener_usuario_existente(self):
        repo = UsuarioRepository()
        service = UsuarioService(repo)
        
        usuario_creado = service.crear_usuario("Juan", "juan@ejemplo.com", 25)
        usuario_obtenido = service.obtener_usuario(usuario_creado.id)
        
        assert usuario_obtenido == usuario_creado
    
    def test_obtener_usuario_inexistente(self):
        repo = UsuarioRepository()
        service = UsuarioService(repo)
        
        with pytest.raises(ValueError, match="Usuario con ID 999 no encontrado"):
            service.obtener_usuario(999)
    
    def test_activar_usuario(self):
        repo = UsuarioRepository()
        service = UsuarioService(repo)
        
        usuario = service.crear_usuario("Juan", "juan@ejemplo.com", 25)
        usuario.desactivar()
        
        usuario_activado = service.activar_usuario(usuario.id)
        assert usuario_activado.activo == True
```

### Ejercicio 2: Testing con Mocks

Implementa tests usando mocks para servicios externos:

```python
from unittest.mock import Mock, patch, MagicMock

class ServicioEmail:
    def enviar_email(self, destinatario, asunto, contenido):
        # Simular envío de email
        pass

class ServicioNotificacion:
    def enviar_notificacion(self, usuario_id, mensaje):
        # Simular envío de notificación
        pass

class UsuarioNotificacionService:
    def __init__(self, servicio_email, servicio_notificacion):
        self.servicio_email = servicio_email
        self.servicio_notificacion = servicio_notificacion
    
    def notificar_nuevo_usuario(self, usuario):
        # Enviar email de bienvenida
        self.servicio_email.enviar_email(
            usuario.email,
            "Bienvenido",
            f"Hola {usuario.nombre}, bienvenido a nuestra plataforma!"
        )
        
        # Enviar notificación push
        self.servicio_notificacion.enviar_notificacion(
            usuario.id,
            "Tu cuenta ha sido creada exitosamente"
        )
        
        return True

# Tests con mocks
def test_notificar_nuevo_usuario():
    # Crear mocks
    mock_email = Mock()
    mock_notificacion = Mock()
    
    # Crear servicio con mocks
    service = UsuarioNotificacionService(mock_email, mock_notificacion)
    
    # Crear usuario de prueba
    usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
    
    # Ejecutar método
    resultado = service.notificar_nuevo_usuario(usuario)
    
    # Verificar resultado
    assert resultado == True
    
    # Verificar que se llamaron los servicios
    mock_email.enviar_email.assert_called_once_with(
        "juan@ejemplo.com",
        "Bienvenido",
        "Hola Juan, bienvenido a nuestra plataforma!"
    )
    
    mock_notificacion.enviar_notificacion.assert_called_once_with(
        1,
        "Tu cuenta ha sido creada exitosamente"
    )

# Test con patch
@patch('requests.post')
def test_llamada_api_externa(mock_post):
    # Configurar mock
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"success": True, "id": 123}
    mock_post.return_value = mock_response
    
    # Simular llamada a API
    import requests
    response = requests.post("https://api.ejemplo.com/usuarios", 
                           json={"nombre": "Juan"})
    
    # Verificar
    assert response.status_code == 200
    assert response.json()["success"] == True
    assert response.json()["id"] == 123
    
    # Verificar que se llamó con los parámetros correctos
    mock_post.assert_called_once_with(
        "https://api.ejemplo.com/usuarios",
        json={"nombre": "Juan"}
    )

# Test con MagicMock
def test_magic_mock_avanzado():
    mock = MagicMock()
    
    # Configurar comportamiento
    mock.metodo_encadenado.return_value = mock
    mock.otro_metodo.return_value = "resultado"
    
    # Llamadas encadenadas
    resultado = mock.metodo_encadenado().otro_metodo()
    
    # Verificar
    assert resultado == "resultado"
    assert mock.metodo_encadenado.called
    assert mock.metodo_encadenado().otro_metodo.called
```

### Ejercicio 3: Testing de Performance

Implementa tests para medir rendimiento:

```python
import time
import pytest
from functools import wraps

def benchmark(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        inicio = time.time()
        resultado = func(*args, **kwargs)
        tiempo = time.time() - inicio
        print(f"⏱️ {func.__name__} tomó {tiempo:.6f} segundos")
        return resultado, tiempo
    return wrapper

class AlgoritmoOptimizado:
    @benchmark
    def busqueda_lineal(self, lista, elemento):
        for i, item in enumerate(lista):
            if item == elemento:
                return i
        return -1
    
    @benchmark
    def busqueda_binaria(self, lista, elemento):
        izquierda, derecha = 0, len(lista) - 1
        
        while izquierda <= derecha:
            medio = (izquierda + derecha) // 2
            if lista[medio] == elemento:
                return medio
            elif lista[medio] < elemento:
                izquierda = medio + 1
            else:
                derecha = medio - 1
        
        return -1

# Tests de performance
def test_comparacion_algoritmos():
    algo = AlgoritmoOptimizado()
    
    # Crear lista ordenada para búsqueda binaria
    lista_ordenada = list(range(1000000))
    elemento_buscar = 500000
    
    # Medir búsqueda lineal
    _, tiempo_lineal = algo.busqueda_lineal(lista_ordenada, elemento_buscar)
    
    # Medir búsqueda binaria
    _, tiempo_binaria = algo.busqueda_binaria(lista_ordenada, elemento_buscar)
    
    # Verificar que ambos encuentran el elemento
    assert algo.busqueda_lineal(lista_ordenada, elemento_buscar)[0] == elemento_buscar
    assert algo.busqueda_binaria(lista_ordenada, elemento_buscar)[0] == elemento_buscar
    
    # Verificar que la binaria es más rápida
    assert tiempo_binaria < tiempo_lineal
    
    print(f"🚀 Búsqueda binaria es {tiempo_lineal/tiempo_binaria:.1f}x más rápida")

# Test con timeout
@pytest.mark.timeout(10)
def test_algoritmo_lento():
    algo = AlgoritmoOptimizado()
    
    # Lista muy grande para forzar timeout
    lista_grande = list(range(10000000))
    elemento = 5000000
    
    # Este test debería fallar por timeout
    resultado = algo.busqueda_lineal(lista_grande, elemento)
    assert resultado == elemento

# Test de memoria
def test_uso_memoria():
    import sys
    import tracemalloc
    
    # Iniciar medición de memoria
    tracemalloc.start()
    
    # Crear estructura de datos grande
    lista_grande = [i for i in range(100000)]
    
    # Obtener estadísticas de memoria
    memoria_actual, memoria_pico = tracemalloc.get_traced_memory()
    
    # Detener medición
    tracemalloc.stop()
    
    print(f"📊 Memoria actual: {memoria_actual / 1024:.2f} KB")
    print(f"📊 Memoria pico: {memoria_pico / 1024:.2f} KB")
    
    # Verificar que la lista se creó correctamente
    assert len(lista_grande) == 100000
    assert lista_grande[0] == 0
    assert lista_grande[-1] == 99999
```

## Proyecto Práctico: Sistema de Testing Completo

Crea un sistema de testing que integre todas las técnicas:

```python
import pytest
from unittest.mock import Mock, patch, MagicMock
import time

class SistemaTesting:
    def __init__(self):
        self.tests_ejecutados = 0
        self.tests_exitosos = 0
        self.tests_fallidos = 0
        self.tiempo_total = 0
    
    def ejecutar_test(self, test_func, *args, **kwargs):
        """Ejecutar un test y registrar resultados"""
        self.tests_ejecutados += 1
        inicio = time.time()
        
        try:
            resultado = test_func(*args, **kwargs)
            self.tests_exitosos += 1
            estado = "✅ EXITOSO"
        except Exception as e:
            self.tests_fallidos += 1
            estado = f"❌ FALLIDO: {e}"
            resultado = None
        
        tiempo = time.time() - inicio
        self.tiempo_total += tiempo
        
        print(f"{estado} - {test_func.__name__} ({tiempo:.4f}s)")
        return resultado
    
    def generar_reporte(self):
        """Generar reporte de testing"""
        print(f"\n📊 REPORTE DE TESTING")
        print(f"=" * 40)
        print(f"Tests ejecutados: {self.tests_ejecutados}")
        print(f"Tests exitosos: {self.tests_exitosos}")
        print(f"Tests fallidos: {self.tests_fallidos}")
        print(f"Tiempo total: {self.tiempo_total:.4f}s")
        
        if self.tests_ejecutados > 0:
            tasa_exito = (self.tests_exitosos / self.tests_ejecutados) * 100
            print(f"Tasa de éxito: {tasa_exito:.1f}%")

# Crear instancia del sistema
sistema_testing = SistemaTesting()

# Definir tests
def test_calculadora_suma():
    calc = Calculadora()
    assert calc.sumar(2, 3) == 5

def test_calculadora_division():
    calc = Calculadora()
    assert calc.dividir(10, 2) == 5

def test_calculadora_division_por_cero():
    calc = Calculadora()
    with pytest.raises(ValueError):
        calc.dividir(10, 0)

def test_usuario_creacion():
    usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
    assert usuario.nombre == "Juan"
    assert usuario.activo == True

def test_usuario_activacion():
    usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
    usuario.desactivar()
    assert usuario.activo == False
    
    usuario.activar()
    assert usuario.activo == True

def test_repository_operaciones():
    repo = UsuarioRepository()
    usuario = Usuario(1, "Juan", "juan@ejemplo.com", 25)
    
    # Guardar
    repo.guardar(usuario)
    assert repo.obtener(1) == usuario
    
    # Listar
    usuarios = repo.listar()
    assert len(usuarios) == 1
    assert usuario in usuarios
    
    # Eliminar
    assert repo.eliminar(1) == True
    assert repo.obtener(1) is None

def test_service_validaciones():
    repo = UsuarioRepository()
    service = UsuarioService(repo)
    
    # Test email inválido
    with pytest.raises(ValueError):
        service.crear_usuario("Juan", "email_invalido", 25)
    
    # Test edad negativa
    with pytest.raises(ValueError):
        service.crear_usuario("Juan", "juan@ejemplo.com", -5)

# Ejecutar todos los tests
print("🚀 Ejecutando tests...")
print("-" * 50)

tests = [
    test_calculadora_suma,
    test_calculadora_division,
    test_calculadora_division_por_cero,
    test_usuario_creacion,
    test_usuario_activacion,
    test_repository_operaciones,
    test_service_validaciones
]

for test in tests:
    sistema_testing.ejecutar_test(test)

# Generar reporte final
sistema_testing.generar_reporte()
```

## Resumen

En esta clase hemos explorado:

1. **Testing con pytest** y sus características avanzadas
2. **Mocks y stubs** para simular dependencias externas
3. **Testing de excepciones** para verificar manejo de errores
4. **Testing de performance** para medir rendimiento
5. **Sistema de testing completo** que integra todas las técnicas

El testing avanzado es crucial para crear aplicaciones robustas. En la siguiente clase exploraremos el Proyecto Integrador del módulo.

## Navegación

- **Anterior**: [Clase 8: Metaprogramación](clase_8_metaprogramacion.md)
- **Siguiente**: [Clase 10: Proyecto Integrador](clase_10_proyecto.md)
- **Inicio del Módulo**: [README del Módulo 4](README.md)
- **Inicio del Curso**: [README Principal](../README.md)
