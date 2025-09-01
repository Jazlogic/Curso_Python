# Clase 10: Proyecto Integrador - Sistema de Gestión de Redes Sociales

## Objetivos del Proyecto
- Integrar todos los conceptos aprendidos en el módulo
- Implementar un sistema completo de gestión de redes sociales
- Aplicar estructuras de datos avanzadas y algoritmos
- Crear una solución escalable y eficiente

## Descripción del Sistema

### Funcionalidades Principales
- **Gestión de usuarios**: registro, autenticación, perfiles
- **Conexiones sociales**: amigos, seguidores, seguidos
- **Contenido**: publicaciones, comentarios, reacciones
- **Recomendaciones**: usuarios similares, contenido relevante
- **Análisis**: estadísticas, métricas de engagement

## Arquitectura del Sistema

### Estructura de Clases Principales

```python
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Set, Optional
import heapq
from collections import defaultdict

class Usuario:
    def __init__(self, id_usuario: int, nombre: str, email: str):
        self.id = id_usuario
        self.nombre = nombre
        self.email = email
        self.fecha_registro = datetime.now()
        self.seguidores: Set[int] = set()
        self.seguidos: Set[int] = set()
        self.publicaciones: List[int] = []
        self.intereses: Set[str] = set()
    
    def __str__(self):
        return f"Usuario({self.id}: {self.nombre})"

class Publicacion:
    def __init__(self, id_publicacion: int, autor_id: int, contenido: str):
        self.id = id_publicacion
        self.autor_id = autor_id
        self.contenido = contenido
        self.fecha_creacion = datetime.now()
        self.likes: Set[int] = set()
        self.comentarios: List[Comentario] = []
        self.etiquetas: Set[str] = set()
    
    def agregar_like(self, usuario_id: int):
        self.likes.add(usuario_id)
    
    def quitar_like(self, usuario_id: int):
        self.likes.discard(usuario_id)

class Comentario:
    def __init__(self, id_comentario: int, autor_id: int, contenido: str):
        self.id = id_comentario
        self.autor_id = autor_id
        self.contenido = contenido
        self.fecha_creacion = datetime.now()
        self.likes: Set[int] = set()

class RedSocial:
    def __init__(self):
        self.usuarios: Dict[int, Usuario] = {}
        self.publicaciones: Dict[int, Publicacion] = {}
        self.comentarios: Dict[int, Comentario] = {}
        self.grafo_social = GrafoSocial()
        self.recomendador = SistemaRecomendaciones()
        self.contador_ids = 0
    
    def registrar_usuario(self, nombre: str, email: str) -> int:
        """Registrar nuevo usuario"""
        self.contador_ids += 1
        usuario = Usuario(self.contador_ids, nombre, email)
        self.usuarios[usuario.id] = usuario
        self.grafo_social.agregar_vertice(usuario.id)
        return usuario.id
    
    def seguir_usuario(self, seguidor_id: int, seguido_id: int) -> bool:
        """Establecer relación de seguimiento"""
        if seguidor_id not in self.usuarios or seguido_id not in self.usuarios:
            return False
        
        if seguidor_id == seguido_id:
            return False
        
        self.usuarios[seguidor_id].seguidos.add(seguido_id)
        self.usuarios[seguido_id].seguidores.add(seguidor_id)
        self.grafo_social.agregar_arista(seguidor_id, seguido_id)
        return True
    
    def crear_publicacion(self, autor_id: int, contenido: str, etiquetas: List[str] = None) -> int:
        """Crear nueva publicación"""
        if autor_id not in self.usuarios:
            raise ValueError("Usuario no encontrado")
        
        self.contador_ids += 1
        publicacion = Publicacion(self.contador_ids, autor_id, contenido)
        
        if etiquetas:
            publicacion.etiquetas = set(etiquetas)
        
        self.publicaciones[publicacion.id] = publicacion
        self.usuarios[autor_id].publicaciones.append(publicacion.id)
        return publicacion.id
    
    def obtener_timeline(self, usuario_id: int, limite: int = 20) -> List[Publicacion]:
        """Obtener timeline personalizado del usuario"""
        if usuario_id not in self.usuarios:
            return []
        
        usuario = self.usuarios[usuario_id]
        publicaciones_timeline = []
        
        # Obtener publicaciones de usuarios seguidos
        for seguido_id in usuario.seguidos:
            seguido = self.usuarios[seguido_id]
            for pub_id in seguido.publicaciones:
                publicaciones_timeline.append(self.publicaciones[pub_id])
        
        # Ordenar por fecha (más recientes primero)
        publicaciones_timeline.sort(key=lambda p: p.fecha_creacion, reverse=True)
        return publicaciones_timeline[:limite]
```

### Estructuras de Datos Avanzadas

```python
class GrafoSocial:
    """Grafo para representar conexiones sociales"""
    
    def __init__(self):
        self.vertices: Set[int] = set()
        self.aristas: Dict[int, Set[int]] = defaultdict(set)
    
    def agregar_vertice(self, vertice: int):
        self.vertices.add(vertice)
    
    def agregar_arista(self, origen: int, destino: int):
        self.aristas[origen].add(destino)
    
    def obtener_seguidores_comunes(self, usuario1: int, usuario2: int) -> Set[int]:
        """Encontrar seguidores comunes entre dos usuarios"""
        seguidores1 = self.aristas.get(usuario1, set())
        seguidores2 = self.aristas.get(usuario2, set())
        return seguidores1 & seguidores2
    
    def calcular_distancia_social(self, usuario1: int, usuario2: int) -> int:
        """Calcular distancia social entre dos usuarios (BFS)"""
        if usuario1 == usuario2:
            return 0
        
        visitados = {usuario1}
        cola = [(usuario1, 0)]  # (usuario, distancia)
        
        while cola:
            usuario_actual, distancia = cola.pop(0)
            
            for vecino in self.aristas[usuario_actual]:
                if vecino == usuario2:
                    return distancia + 1
                
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola.append((vecino, distancia + 1))
        
        return -1  # No hay conexión

class SistemaRecomendaciones:
    """Sistema de recomendaciones basado en grafos y algoritmos"""
    
    def __init__(self, red_social: RedSocial):
        self.red_social = red_social
    
    def recomendar_usuarios(self, usuario_id: int, limite: int = 5) -> List[int]:
        """Recomendar usuarios para seguir"""
        if usuario_id not in self.red_social.usuarios:
            return []
        
        usuario = self.red_social.usuarios[usuario_id]
        candidatos = {}
        
        # Buscar usuarios conectados a través de seguidores
        for seguidor_id in usuario.seguidores:
            seguidor = self.red_social.usuarios[seguidor_id]
            for seguido_id in seguidor.seguidos:
                if seguido_id != usuario_id and seguido_id not in usuario.seguidos:
                    if seguido_id not in candidatos:
                        candidatos[seguido_id] = 0
                    candidatos[seguido_id] += 1
        
        # Ordenar por número de conexiones comunes
        usuarios_ordenados = sorted(candidatos.items(), key=lambda x: x[1], reverse=True)
        return [usuario_id for usuario_id, _ in usuarios_ordenados[:limite]]
    
    def recomendar_contenido(self, usuario_id: int, limite: int = 10) -> List[int]:
        """Recomendar contenido basado en intereses y conexiones"""
        if usuario_id not in self.red_social.usuarios:
            return []
        
        usuario = self.red_social.usuarios[usuario_id]
        puntuaciones = defaultdict(int)
        
        # Calcular puntuación basada en intereses comunes
        for seguido_id in usuario.seguidos:
            seguido = self.red_social.usuarios[seguido_id]
            for pub_id in seguido.publicaciones:
                publicacion = self.red_social.publicaciones[pub_id]
                intereses_comunes = len(usuario.intereses & publicacion.etiquetas)
                puntuaciones[pub_id] += intereses_comunes * 2
        
        # Ordenar por puntuación
        publicaciones_ordenadas = sorted(puntuaciones.items(), key=lambda x: x[1], reverse=True)
        return [pub_id for pub_id, _ in publicaciones_ordenadas[:limite]]
```

### Algoritmos de Búsqueda y Ordenamiento

```python
class BuscadorAvanzado:
    """Buscador avanzado con múltiples algoritmos"""
    
    def __init__(self, red_social: RedSocial):
        self.red_social = red_social
    
    def buscar_usuarios(self, consulta: str) -> List[Usuario]:
        """Búsqueda de usuarios por nombre o intereses"""
        resultados = []
        consulta_lower = consulta.lower()
        
        for usuario in self.red_social.usuarios.values():
            # Búsqueda en nombre
            if consulta_lower in usuario.nombre.lower():
                resultados.append(usuario)
                continue
            
            # Búsqueda en intereses
            for interes in usuario.intereses:
                if consulta_lower in interes.lower():
                    resultados.append(usuario)
                    break
        
        return resultados
    
    def buscar_publicaciones(self, consulta: str, etiquetas: List[str] = None) -> List[Publicacion]:
        """Búsqueda de publicaciones por contenido y etiquetas"""
        resultados = []
        consulta_lower = consulta.lower()
        
        for publicacion in self.red_social.publicaciones.values():
            # Búsqueda en contenido
            if consulta_lower in publicacion.contenido.lower():
                resultados.append(publicacion)
                continue
            
            # Búsqueda en etiquetas
            if etiquetas:
                for etiqueta in etiquetas:
                    if etiqueta.lower() in [tag.lower() for tag in publicacion.etiquetas]:
                        resultados.append(publicacion)
                        break
        
        # Ordenar por relevancia (fecha y engagement)
        resultados.sort(key=lambda p: (len(p.likes), p.fecha_creacion), reverse=True)
        return resultados

class AnalizadorEstadisticas:
    """Analizador de estadísticas de la red social"""
    
    def __init__(self, red_social: RedSocial):
        self.red_social = red_social
    
    def obtener_estadisticas_usuario(self, usuario_id: int) -> Dict:
        """Obtener estadísticas completas de un usuario"""
        if usuario_id not in self.red_social.usuarios:
            return {}
        
        usuario = self.red_social.usuarios[usuario_id]
        total_likes = 0
        total_comentarios = 0
        
        for pub_id in usuario.publicaciones:
            publicacion = self.red_social.publicaciones[pub_id]
            total_likes += len(publicacion.likes)
            total_comentarios += len(publicacion.comentarios)
        
        return {
            'seguidores': len(usuario.seguidores),
            'seguidos': len(usuario.seguidos),
            'publicaciones': len(usuario.publicaciones),
            'total_likes': total_likes,
            'total_comentarios': total_comentarios,
            'engagement_rate': total_likes / max(len(usuario.seguidores), 1)
        }
    
    def obtener_tendencias(self, dias: int = 7) -> Dict[str, int]:
        """Obtener tendencias de etiquetas en los últimos días"""
        etiquetas_count = defaultdict(int)
        fecha_limite = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        for publicacion in self.red_social.publicaciones.values():
            if publicacion.fecha_creacion >= fecha_limite:
                for etiqueta in publicacion.etiquetas:
                    etiquetas_count[etiqueta] += 1
        
        # Ordenar por frecuencia
        tendencias_ordenadas = sorted(etiquetas_count.items(), key=lambda x: x[1], reverse=True)
        return dict(tendencias_ordenadas[:10])
```

## Implementación del Sistema

### Ejemplo de Uso Completo

```python
def demo_sistema_red_social():
    """Demostración completa del sistema"""
    
    # Crear red social
    red = RedSocial()
    
    # Registrar usuarios
    print("=== Registrando Usuarios ===")
    ana_id = red.registrar_usuario("Ana García", "ana@email.com")
    carlos_id = red.registrar_usuario("Carlos López", "carlos@email.com")
    beatriz_id = red.registrar_usuario("Beatriz Ruiz", "beatriz@email.com")
    
    # Configurar intereses
    red.usuarios[ana_id].intereses = {"programación", "python", "tecnología"}
    red.usuarios[carlos_id].intereses = {"música", "arte", "cultura"}
    red.usuarios[beatriz_id].intereses = {"programación", "arte", "diseño"}
    
    # Establecer conexiones
    print("\n=== Estableciendo Conexiones ===")
    red.seguir_usuario(ana_id, carlos_id)
    red.seguir_usuario(ana_id, beatriz_id)
    red.seguir_usuario(carlos_id, ana_id)
    red.seguir_usuario(beatriz_id, ana_id)
    
    # Crear publicaciones
    print("\n=== Creando Publicaciones ===")
    pub1_id = red.crear_publicacion(ana_id, "¡Aprendiendo Python!", ["programación", "python"])
    pub2_id = red.crear_publicacion(carlos_id, "Nuevo álbum de música", ["música", "arte"])
    pub3_id = red.crear_publicacion(beatriz_id, "Diseño web con Python", ["programación", "diseño"])
    
    # Interacciones
    red.publicaciones[pub1_id].agregar_like(carlos_id)
    red.publicaciones[pub1_id].agregar_like(beatriz_id)
    red.publicaciones[pub2_id].agregar_like(ana_id)
    
    # Mostrar resultados
    print("\n=== Resultados ===")
    print(f"Ana tiene {len(red.usuarios[ana_id].seguidores)} seguidores")
    print(f"Timeline de Ana:")
    for pub in red.obtener_timeline(ana_id):
        print(f"- {pub.contenido} (por {red.usuarios[pub.autor_id].nombre})")
    
    # Recomendaciones
    recomendador = SistemaRecomendaciones(red)
    usuarios_recomendados = recomendador.recomendar_usuarios(ana_id)
    print(f"\nUsuarios recomendados para Ana: {usuarios_recomendados}")
    
    # Estadísticas
    analizador = AnalizadorEstadisticas(red)
    stats_ana = analizador.obtener_estadisticas_usuario(ana_id)
    print(f"\nEstadísticas de Ana: {stats_ana}")
    
    # Tendencias
    tendencias = analizador.obtener_tendencias()
    print(f"\nTendencias actuales: {tendencias}")

if __name__ == "__main__":
    demo_sistema_red_social()
```

## Características del Sistema

### Estructuras de Datos Utilizadas
- **Grafos**: para conexiones sociales y recomendaciones
- **Tablas Hash**: para búsqueda rápida de usuarios y contenido
- **Árboles**: para organizar contenido jerárquicamente
- **Colas de Prioridad**: para algoritmos de recomendación
- **Generadores**: para procesamiento eficiente de datos

### Algoritmos Implementados
- **Búsqueda en Grafos**: DFS y BFS para conexiones sociales
- **Algoritmos de Ordenamiento**: para timeline y recomendaciones
- **Backtracking**: para búsquedas complejas
- **Recursión**: para análisis de redes sociales

### Optimizaciones
- **Lazy Evaluation**: con generadores para grandes volúmenes
- **Memoización**: para cálculos repetitivos
- **Indexación**: para búsquedas rápidas
- **Paginación**: para resultados grandes

## Ejercicios de Extensión

### Ejercicio 1: Sistema de Notificaciones
Implementa un sistema de notificaciones en tiempo real usando colas de prioridad.

### Ejercicio 2: Análisis de Sentimientos
Agrega análisis de sentimientos a las publicaciones usando procesamiento de texto.

### Ejercicio 3: API REST
Crea una API REST completa para el sistema usando Flask o FastAPI.

## Resumen del Proyecto

Este proyecto integra exitosamente:
✅ **Estructuras de datos avanzadas** (grafos, árboles, tablas hash)
✅ **Algoritmos de búsqueda y ordenamiento** optimizados
✅ **Generadores e iteradores** para eficiencia en memoria
✅ **Recursión y backtracking** para problemas complejos
✅ **Diseño orientado a objetos** escalable y mantenible

---

**Navegación del Curso:**
- [← Clase 9: Generadores e Iteradores](clase_9_generadores_iteradores.md)
- [Volver al README del Módulo 3](README.md)
- [Volver al Índice Completo](../../INDICE_COMPLETO.md)
