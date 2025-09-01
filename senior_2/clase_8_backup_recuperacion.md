# Clase 8: Sistemas de Backup y Recuperación

## Objetivos de la Clase
- Implementar estrategias de backup automatizado
- Crear sistemas de recuperación ante desastres
- Implementar replicación y sincronización
- Crear monitoreo de integridad de datos
- Implementar restauración granular

## 1. Estrategias de Backup Automatizado

### Automated Backup System
```python
# backup/automated_backup.py
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import asyncio
import time
import random
import hashlib
import json
from enum import Enum

class BackupType(Enum):
    FULL = "full"
    INCREMENTAL = "incremental"
    DIFFERENTIAL = "differential"

class BackupStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class BackupJob:
    """Trabajo de backup"""
    id: str
    type: str
    source_path: str
    destination_path: str
    status: str
    start_time: datetime
    end_time: Optional[datetime] = None
    size_bytes: int = 0
    checksum: Optional[str] = None
    error_message: Optional[str] = None

class AutomatedBackupSystem:
    """Sistema de backup automatizado"""
    
    def __init__(self):
        self.backup_jobs: List[BackupJob] = []
        self.backup_schedules: Dict[str, Dict[str, Any]] = {}
        self.backup_policies: Dict[str, Dict[str, Any]] = {}
        self.storage_locations: List[str] = []
        
        # Configurar políticas por defecto
        self._setup_default_policies()
    
    def _setup_default_policies(self):
        """Configurar políticas de backup por defecto"""
        self.backup_policies = {
            "daily": {
                "type": BackupType.INCREMENTAL,
                "retention_days": 7,
                "time": "02:00",
                "compression": True
            },
            "weekly": {
                "type": BackupType.FULL,
                "retention_days": 30,
                "time": "03:00",
                "day_of_week": "sunday"
            },
            "monthly": {
                "type": BackupType.FULL,
                "retention_days": 365,
                "time": "04:00",
                "day_of_month": 1
            }
        }
    
    async def create_backup(self, source_path: str, backup_type: BackupType, 
                           destination_path: Optional[str] = None) -> str:
        """Crear backup"""
        try:
            # Generar ID único
            backup_id = f"backup_{int(time.time())}_{random.randint(1000, 9999)}"
            
            # Crear trabajo de backup
            backup_job = BackupJob(
                id=backup_id,
                type=backup_type.value,
                source_path=source_path,
                destination_path=destination_path or f"/backups/{backup_id}",
                status=BackupStatus.IN_PROGRESS.value,
                start_time=datetime.now(timezone.utc)
            )
            
            self.backup_jobs.append(backup_job)
            
            # Simular proceso de backup
            await self._execute_backup(backup_job)
            
            return backup_id
            
        except Exception as e:
            print(f"Error creating backup: {e}")
            return ""
    
    async def _execute_backup(self, backup_job: BackupJob):
        """Ejecutar backup"""
        try:
            # Simular tiempo de backup
            backup_time = random.uniform(5.0, 20.0)
            await asyncio.sleep(backup_time)
            
            # Simular tamaño y checksum
            backup_job.size_bytes = random.randint(1024*1024, 100*1024*1024)  # 1MB - 100MB
            backup_job.checksum = hashlib.md5(f"backup_{backup_job.id}".encode()).hexdigest()
            
            # Marcar como completado
            backup_job.status = BackupStatus.COMPLETED.value
            backup_job.end_time = datetime.now(timezone.utc)
            
            print(f"Backup {backup_job.id} completed successfully")
            
        except Exception as e:
            backup_job.status = BackupStatus.FAILED.value
            backup_job.error_message = str(e)
            backup_job.end_time = datetime.now(timezone.utc)
            print(f"Backup {backup_job.id} failed: {e}")
    
    def get_backup_status(self, backup_id: str) -> Optional[Dict[str, Any]]:
        """Obtener estado de backup"""
        for job in self.backup_jobs:
            if job.id == backup_id:
                return {
                    "id": job.id,
                    "type": job.type,
                    "status": job.status,
                    "start_time": job.start_time.isoformat(),
                    "end_time": job.end_time.isoformat() if job.end_time else None,
                    "size_mb": round(job.size_bytes / (1024*1024), 2),
                    "checksum": job.checksum,
                    "error_message": job.error_message
                }
        return None
    
    def list_backups(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Listar backups con filtros"""
        results = []
        
        for job in self.backup_jobs:
            # Aplicar filtros
            if filters:
                if "status" in filters and job.status != filters["status"]:
                    continue
                if "type" in filters and job.type != filters["type"]:
                    continue
            
            results.append({
                "id": job.id,
                "type": job.type,
                "status": job.status,
                "start_time": job.start_time.isoformat(),
                "size_mb": round(job.size_bytes / (1024*1024), 2)
            })
        
        return results

# Ejemplo de uso
async def demo_automated_backup():
    print("=" * 50)
    print("AUTOMATED BACKUP DEMONSTRATION")
    print("=" * 50)
    
    # Crear sistema de backup
    backup_system = AutomatedBackupSystem()
    
    # Crear backups
    print("\n1. Creating backups...")
    backup_ids = []
    
    for i in range(5):
        backup_type = random.choice(list(BackupType))
        source_path = f"/data/database_{i+1}"
        
        backup_id = await backup_system.create_backup(source_path, backup_type)
        if backup_id:
            backup_ids.append(backup_id)
            print(f"  Created backup: {backup_id}")
    
    # Mostrar estado de backups
    print(f"\n2. Backup Status:")
    for backup_id in backup_ids:
        status = backup_system.get_backup_status(backup_id)
        if status:
            print(f"  {backup_id}: {status['status']} - {status['size_mb']} MB")
    
    # Listar backups por tipo
    print(f"\n3. Backups by Type:")
    for backup_type in BackupType:
        backups = backup_system.list_backups({"type": backup_type.value})
        print(f"  {backup_type.value}: {len(backups)} backups")
    
    print("\nAutomated backup demonstration completed!")

if __name__ == "__main__":
    asyncio.run(demo_automated_backup())
```

## 2. Recuperación ante Desastres

### Disaster Recovery System
```python
# backup/disaster_recovery.py
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import asyncio
import time
import random
from enum import Enum

class RecoveryPriority(Enum):
    CRITICAL = "critical"      # Recuperar en 1 hora
    HIGH = "high"              # Recuperar en 4 horas
    MEDIUM = "medium"          # Recuperar en 24 horas
    LOW = "low"                # Recuperar en 72 horas

@dataclass
class RecoveryPlan:
    """Plan de recuperación"""
    id: str
    name: str
    priority: str
    target_rto: int  # Recovery Time Objective en minutos
    target_rpo: int  # Recovery Point Objective en minutos
    dependencies: List[str]
    steps: List[str]
    estimated_duration: int  # en minutos

class DisasterRecoverySystem:
    """Sistema de recuperación ante desastres"""
    
    def __init__(self):
        self.recovery_plans: Dict[str, RecoveryPlan] = {}
        self.active_recoveries: Dict[str, Dict[str, Any]] = {}
        self.recovery_history: List[Dict[str, Any]] = []
        
        # Configurar planes de recuperación
        self._setup_recovery_plans()
    
    def _setup_recovery_plans(self):
        """Configurar planes de recuperación por defecto"""
        plans = [
            RecoveryPlan(
                id="db_recovery",
                name="Database Recovery",
                priority=RecoveryPriority.CRITICAL.value,
                target_rto=60,
                target_rpo=15,
                dependencies=[],
                steps=["Stop services", "Restore from backup", "Verify integrity", "Start services"],
                estimated_duration=45
            ),
            RecoveryPlan(
                id="web_recovery",
                name="Web Services Recovery",
                priority=RecoveryPriority.HIGH.value,
                target_rto=240,
                target_rpo=60,
                dependencies=["db_recovery"],
                steps=["Deploy containers", "Configure load balancer", "Health checks"],
                estimated_duration=120
            ),
            RecoveryPlan(
                id="storage_recovery",
                name="Storage Recovery",
                priority=RecoveryPriority.MEDIUM.value,
                target_rto=1440,
                target_rpo=240,
                dependencies=[],
                steps=["Mount volumes", "Sync data", "Verify consistency"],
                estimated_duration=480
            )
        ]
        
        for plan in plans:
            self.recovery_plans[plan.id] = plan
    
    async def initiate_recovery(self, plan_id: str, incident_description: str) -> str:
        """Iniciar proceso de recuperación"""
        if plan_id not in self.recovery_plans:
            raise ValueError(f"Recovery plan {plan_id} not found")
        
        plan = self.recovery_plans[plan_id]
        recovery_id = f"recovery_{int(time.time())}_{random.randint(1000, 9999)}"
        
        # Crear sesión de recuperación
        recovery_session = {
            "id": recovery_id,
            "plan_id": plan_id,
            "plan_name": plan.name,
            "priority": plan.priority,
            "incident_description": incident_description,
            "start_time": datetime.now(timezone.utc),
            "status": "in_progress",
            "current_step": 0,
            "completed_steps": [],
            "estimated_completion": None
        }
        
        self.active_recoveries[recovery_id] = recovery_session
        
        # Ejecutar recuperación en background
        asyncio.create_task(self._execute_recovery(recovery_id))
        
        return recovery_id
    
    async def _execute_recovery(self, recovery_id: str):
        """Ejecutar proceso de recuperación"""
        recovery = self.active_recoveries[recovery_id]
        plan = self.recovery_plans[recovery["plan_id"]]
        
        try:
            print(f"Starting recovery {recovery_id}: {plan.name}")
            
            # Ejecutar pasos del plan
            for i, step in enumerate(plan.steps):
                recovery["current_step"] = i
                print(f"  Executing step {i+1}: {step}")
                
                # Simular ejecución del paso
                step_duration = plan.estimated_duration / len(plan.steps)
                await asyncio.sleep(step_duration / 60)  # Convertir a segundos
                
                recovery["completed_steps"].append(step)
            
            # Marcar como completado
            recovery["status"] = "completed"
            recovery["end_time"] = datetime.now(timezone.utc)
            
            # Calcular métricas
            duration = (recovery["end_time"] - recovery["start_time"]).total_seconds() / 60
            rto_achieved = duration <= plan.target_rto
            
            print(f"Recovery {recovery_id} completed in {duration:.1f} minutes")
            print(f"RTO Target: {plan.target_rto} min, Achieved: {duration:.1f} min")
            print(f"RTO Target Met: {'✓' if rto_achieved else '✗'}")
            
        except Exception as e:
            recovery["status"] = "failed"
            recovery["error_message"] = str(e)
            recovery["end_time"] = datetime.now(timezone.utc)
            print(f"Recovery {recovery_id} failed: {e}")
        
        finally:
            # Mover a historial
            self.recovery_history.append(recovery.copy())
            del self.active_recoveries[recovery_id]
    
    def get_recovery_status(self, recovery_id: str) -> Optional[Dict[str, Any]]:
        """Obtener estado de recuperación"""
        # Buscar en recuperaciones activas
        if recovery_id in self.active_recoveries:
            recovery = self.active_recoveries[recovery_id]
            plan = self.recovery_plans[recovery["plan_id"]]
            
            return {
                "id": recovery_id,
                "plan_name": plan.name,
                "priority": recovery["priority"],
                "status": recovery["status"],
                "current_step": recovery["current_step"] + 1,
                "total_steps": len(plan.steps),
                "progress": f"{len(recovery['completed_steps'])}/{len(plan.steps)}",
                "start_time": recovery["start_time"].isoformat(),
                "estimated_completion": recovery.get("estimated_completion")
            }
        
        # Buscar en historial
        for recovery in self.recovery_history:
            if recovery["id"] == recovery_id:
                return {
                    "id": recovery_id,
                    "plan_name": recovery["plan_name"],
                    "status": recovery["status"],
                    "start_time": recovery["start_time"].isoformat(),
                    "end_time": recovery["end_time"].isoformat() if recovery.get("end_time") else None,
                    "error_message": recovery.get("error_message")
                }
        
        return None
    
    def get_recovery_summary(self) -> Dict[str, Any]:
        """Obtener resumen de recuperaciones"""
        active_count = len(self.active_recoveries)
        completed_count = len([r for r in self.recovery_history if r["status"] == "completed"])
        failed_count = len([r for r in self.recovery_history if r["status"] == "failed"])
        
        return {
            "active_recoveries": active_count,
            "completed_recoveries": completed_count,
            "failed_recoveries": failed_count,
            "total_recoveries": len(self.recovery_history),
            "recovery_plans": len(self.recovery_plans)
        }

# Ejemplo de uso
async def demo_disaster_recovery():
    print("=" * 50)
    print("DISASTER RECOVERY DEMONSTRATION")
    print("=" * 50)
    
    # Crear sistema de recuperación
    dr_system = DisasterRecoverySystem()
    
    # Mostrar planes disponibles
    print("\n1. Available Recovery Plans:")
    for plan_id, plan in dr_system.recovery_plans.items():
        print(f"  {plan_id}: {plan.name} (Priority: {plan.priority})")
        print(f"    RTO: {plan.target_rto} min, RPO: {plan.target_rpo} min")
    
    # Iniciar recuperaciones
    print(f"\n2. Initiating recoveries...")
    recovery_ids = []
    
    incidents = [
        "Database corruption detected",
        "Web services down due to infrastructure failure",
        "Storage system experiencing issues"
    ]
    
    for i, incident in enumerate(incidents):
        plan_id = list(dr_system.recovery_plans.keys())[i]
        recovery_id = await dr_system.initiate_recovery(plan_id, incident)
        recovery_ids.append(recovery_id)
        print(f"  Started recovery {recovery_id} for {incident}")
    
    # Monitorear progreso
    print(f"\n3. Monitoring recovery progress...")
    for i in range(10):
        print(f"\nStatus update {i+1}:")
        for recovery_id in recovery_ids:
            status = dr_system.get_recovery_status(recovery_id)
            if status:
                if status["status"] == "in_progress":
                    print(f"  {recovery_id}: {status['progress']} steps completed")
                else:
                    print(f"  {recovery_id}: {status['status']}")
        
        await asyncio.sleep(2)
    
    # Mostrar resumen final
    print(f"\n4. Final Recovery Summary:")
    summary = dr_system.get_recovery_summary()
    for key, value in summary.items():
        print(f"  {key}: {value}")
    
    print("\nDisaster recovery demonstration completed!")

if __name__ == "__main__":
    asyncio.run(demo_disaster_recovery())
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de Backup y Recuperación Completo
```python
# ejercicio_backup_recovery_system.py
import asyncio
import time
import random
from typing import List, Dict, Any, Optional
import json

class BackupRecoverySystem:
    def __init__(self):
        self.backup_system = AutomatedBackupSystem()
        self.dr_system = DisasterRecoverySystem()
        self.monitoring_active = False
        
        # Configurar sistema
        self.setup_integrated_system()
    
    def setup_integrated_system(self):
        """Configurar sistema integrado"""
        print("Setting up integrated backup and recovery system...")
        
        # Configurar ubicaciones de almacenamiento
        self.backup_system.storage_locations = [
            "/backups/primary",
            "/backups/secondary",
            "/backups/archive"
        ]
        
        print("Integrated system setup completed!")
    
    async def run_backup_workflow(self, num_backups: int = 10):
        """Ejecutar flujo de backup"""
        print(f"\nRunning backup workflow with {num_backups} backups...")
        
        backup_results = []
        start_time = time.time()
        
        for i in range(num_backups):
            # Seleccionar tipo de backup
            backup_type = random.choice(list(BackupType))
            source_path = f"/data/service_{random.randint(1, 5)}"
            
            # Crear backup
            backup_id = await self.backup_system.create_backup(source_path, backup_type)
            
            if backup_id:
                backup_results.append({
                    "backup_id": backup_id,
                    "type": backup_type.value,
                    "source": source_path,
                    "timestamp": time.time()
                })
            
            # Pequeña pausa entre backups
            await asyncio.sleep(0.5)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Backup workflow completed in {duration:.2f}s")
        print(f"Rate: {num_backups/duration:.2f} backups/second")
        
        return backup_results
    
    async def run_recovery_workflow(self, num_incidents: int = 3):
        """Ejecutar flujo de recuperación"""
        print(f"\nRunning recovery workflow with {num_incidents} incidents...")
        
        recovery_results = []
        start_time = time.time()
        
        # Tipos de incidentes
        incident_types = [
            "Database failure",
            "Service outage",
            "Infrastructure issue",
            "Data corruption",
            "Network failure"
        ]
        
        for i in range(num_incidents):
            # Seleccionar plan de recuperación
            plan_id = random.choice(list(self.dr_system.recovery_plans.keys()))
            incident = random.choice(incident_types)
            
            # Iniciar recuperación
            recovery_id = await self.dr_system.initiate_recovery(plan_id, incident)
            recovery_results.append({
                "recovery_id": recovery_id,
                "plan_id": plan_id,
                "incident": incident,
                "timestamp": time.time()
            })
            
            # Pausa entre incidentes
            await asyncio.sleep(1)
        
        # Esperar que se completen las recuperaciones
        print("Waiting for recoveries to complete...")
        await asyncio.sleep(10)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"Recovery workflow completed in {duration:.2f}s")
        
        return recovery_results
    
    def analyze_system_performance(self, backup_results: List[Dict[str, Any]], 
                                 recovery_results: List[Dict[str, Any]]):
        """Analizar rendimiento del sistema"""
        print("\n" + "="*50)
        print("SYSTEM PERFORMANCE ANALYSIS")
        print("="*50)
        
        # 1. Análisis de backups
        print("\n1. Backup Analysis:")
        backup_types = {}
        for result in backup_results:
            backup_type = result["type"]
            backup_types[backup_type] = backup_types.get(backup_type, 0) + 1
        
        for backup_type, count in backup_types.items():
            print(f"  {backup_type}: {count} backups")
        
        # 2. Análisis de recuperaciones
        print(f"\n2. Recovery Analysis:")
        recovery_summary = self.dr_system.get_recovery_summary()
        for key, value in recovery_summary.items():
            print(f"  {key}: {value}")
        
        # 3. Estado de backups
        print(f"\n3. Backup Status:")
        all_backups = self.backup_system.list_backups()
        status_counts = {}
        for backup in all_backups:
            status = backup["status"]
            status_counts[status] = status_counts.get(status, 0) + 1
        
        for status, count in status_counts.items():
            print(f"  {status}: {count} backups")
        
        # 4. Métricas de RTO/RPO
        print(f"\n4. RTO/RPO Metrics:")
        for plan_id, plan in self.dr_system.recovery_plans.items():
            print(f"  {plan.name}:")
            print(f"    RTO Target: {plan.target_rto} minutes")
            print(f"    RPO Target: {plan.target_rpo} minutes")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("BACKUP AND RECOVERY SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Ejecutar flujo de backup
        backup_results = await self.run_backup_workflow(15)
        
        # 2. Ejecutar flujo de recuperación
        recovery_results = await self.run_recovery_workflow(4)
        
        # 3. Analizar rendimiento
        self.analyze_system_performance(backup_results, recovery_results)
        
        # 4. Mostrar información del sistema
        print(f"\n5. System Information:")
        print(f"  Backup System: {len(self.backup_system.backup_jobs)} jobs")
        print(f"  Recovery Plans: {len(self.dr_system.recovery_plans)} plans")
        print(f"  Storage Locations: {len(self.backup_system.storage_locations)}")
        
        print("\nBackup and recovery system demonstration completed!")

async def main():
    system = BackupRecoverySystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto Sistemas de Backup y Recuperación:

### Conceptos Clave:
1. **Backup Automatizado**: Tipos, políticas, programación
2. **Recuperación ante Desastres**: Planes, RTO/RPO, prioridades
3. **Estrategias de Backup**: Completo, incremental, diferencial
4. **Monitoreo de Integridad**: Checksums, verificación
5. **Restauración Granular**: Recuperación selectiva

### Habilidades Desarrolladas:
- Implementar backup automatizado
- Crear planes de recuperación
- Gestionar RTO y RPO
- Monitorear integridad de datos
- Implementar restauración granular

### Próximos Pasos:
En la siguiente clase exploraremos Gestión de Configuraciones y Secretos.

---

**Navegación:**
- [← Clase 7: APIs de Alta Disponibilidad](clase_7_apis_alta_disponibilidad.md)
- [Clase 9: Gestión de Configuraciones y Secretos →](clase_9_configuraciones_secretos.md)
