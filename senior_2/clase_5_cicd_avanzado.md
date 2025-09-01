# Clase 5: CI/CD Avanzado

## Objetivos de la Clase
- Implementar pipelines de CI/CD multi-etapa
- Crear despliegue continuo con rollback automático
- Implementar testing automatizado avanzado
- Crear gestión de secretos y configuraciones
- Implementar monitoreo de despliegues

## 1. Pipelines de CI/CD Multi-Etapa

### Advanced CI/CD Pipeline
```python
# cicd/advanced_pipeline.py
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import asyncio
import json
import uuid
import time
from enum import Enum
import subprocess
import os

class PipelineStage(Enum):
    BUILD = "build"
    TEST = "test"
    SECURITY_SCAN = "security_scan"
    DEPLOY_STAGING = "deploy_staging"
    INTEGRATION_TEST = "integration_test"
    DEPLOY_PRODUCTION = "deploy_production"
    MONITORING = "monitoring"

class StageStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"

@dataclass
class PipelineConfig:
    pipeline_id: str
    name: str
    stages: List[PipelineStage]
    parallel_stages: List[List[PipelineStage]]
    timeout_minutes: int
    auto_rollback: bool
    notification_channels: List[str]

@dataclass
class StageResult:
    stage: PipelineStage
    status: StageStatus
    start_time: datetime
    end_time: Optional[datetime]
    duration_seconds: Optional[float]
    logs: List[str]
    artifacts: Dict[str, Any]
    error_message: Optional[str]

class AdvancedCICDPipeline:
    """Pipeline de CI/CD avanzado"""
    
    def __init__(self, config: PipelineConfig):
        self.config = config
        self.current_run_id = None
        self.stage_results: Dict[PipelineStage, StageResult] = {}
        self.pipeline_status = StageStatus.PENDING
        self.start_time = None
        self.end_time = None
        self.rollback_triggered = False
        
        # Configurar callbacks para cada etapa
        self.stage_handlers: Dict[PipelineStage, Callable] = {
            PipelineStage.BUILD: self._run_build_stage,
            PipelineStage.TEST: self._run_test_stage,
            PipelineStage.SECURITY_SCAN: self._run_security_scan,
            PipelineStage.DEPLOY_STAGING: self._run_deploy_staging,
            PipelineStage.INTEGRATION_TEST: self._run_integration_test,
            PipelineStage.DEPLOY_PRODUCTION: self._run_deploy_production,
            PipelineStage.MONITORING: self._run_monitoring_stage
        }
    
    async def execute_pipeline(self) -> bool:
        """Ejecutar pipeline completo"""
        try:
            self.current_run_id = str(uuid.uuid4())
            self.start_time = datetime.utcnow()
            self.pipeline_status = StageStatus.RUNNING
            
            print(f"Starting pipeline execution: {self.config.name}")
            print(f"Run ID: {self.current_run_id}")
            
            # Ejecutar etapas secuenciales
            for stage in self.config.stages:
                if not await self._execute_stage(stage):
                    await self._handle_pipeline_failure(stage)
                    return False
            
            # Ejecutar etapas paralelas si existen
            if self.config.parallel_stages:
                await self._execute_parallel_stages()
            
            # Pipeline completado exitosamente
            self.pipeline_status = StageStatus.SUCCESS
            self.end_time = datetime.utcnow()
            
            print(f"Pipeline completed successfully in {self._get_duration():.2f} seconds")
            return True
            
        except Exception as e:
            print(f"Pipeline execution failed: {e}")
            await self._handle_pipeline_failure(None, str(e))
            return False
    
    async def _execute_stage(self, stage: PipelineStage) -> bool:
        """Ejecutar una etapa específica"""
        print(f"\nExecuting stage: {stage.value}")
        
        # Crear resultado de etapa
        stage_result = StageResult(
            stage=stage,
            status=StageStatus.RUNNING,
            start_time=datetime.utcnow(),
            end_time=None,
            duration_seconds=None,
            logs=[],
            artifacts={},
            error_message=None
        )
        
        self.stage_results[stage] = stage_result
        
        try:
            # Ejecutar etapa
            if stage in self.stage_handlers:
                success = await self.stage_handlers[stage]()
                if success:
                    stage_result.status = StageStatus.SUCCESS
                    stage_result.logs.append(f"Stage {stage.value} completed successfully")
                else:
                    stage_result.status = StageStatus.FAILED
                    stage_result.error_message = f"Stage {stage.value} failed"
                    return False
            else:
                stage_result.status = StageStatus.SKIPPED
                stage_result.logs.append(f"No handler for stage {stage.value}")
            
            # Calcular duración
            stage_result.end_time = datetime.utcnow()
            stage_result.duration_seconds = (stage_result.end_time - stage_result.start_time).total_seconds()
            
            print(f"Stage {stage.value} completed with status: {stage_result.status.value}")
            return stage_result.status == StageStatus.SUCCESS
            
        except Exception as e:
            stage_result.status = StageStatus.FAILED
            stage_result.error_message = str(e)
            stage_result.end_time = datetime.utcnow()
            stage_result.duration_seconds = (stage_result.end_time - stage_result.start_time).total_seconds()
            
            print(f"Stage {stage.value} failed with error: {e}")
            return False
    
    async def _execute_parallel_stages(self):
        """Ejecutar etapas en paralelo"""
        print("\nExecuting parallel stages...")
        
        parallel_tasks = []
        for stage_group in self.config.parallel_stages:
            group_tasks = []
            for stage in stage_group:
                task = asyncio.create_task(self._execute_stage(stage))
                group_tasks.append(task)
            
            # Esperar que todas las etapas del grupo se completen
            results = await asyncio.gather(*group_tasks, return_exceptions=True)
            
            # Verificar resultados
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    print(f"Parallel stage {stage_group[i].value} failed: {result}")
                    await self._handle_pipeline_failure(stage_group[i], str(result))
                    return False
                elif not result:
                    print(f"Parallel stage {stage_group[i].value} failed")
                    await self._handle_pipeline_failure(stage_group[i])
                    return False
    
    async def _run_build_stage(self) -> bool:
        """Ejecutar etapa de build"""
        try:
            # Simular build
            await asyncio.sleep(2)
            
            # Generar artefactos
            artifacts = {
                "docker_image": f"app:{self.current_run_id[:8]}",
                "build_timestamp": datetime.utcnow().isoformat(),
                "build_number": self.current_run_id[:8]
            }
            
            self.stage_results[PipelineStage.BUILD].artifacts = artifacts
            self.stage_results[PipelineStage.BUILD].logs.append("Build completed successfully")
            
            return True
            
        except Exception as e:
            self.stage_results[PipelineStage.BUILD].error_message = str(e)
            return False
    
    async def _run_test_stage(self) -> bool:
        """Ejecutar etapa de testing"""
        try:
            # Simular ejecución de tests
            await asyncio.sleep(3)
            
            # Simular resultados de tests
            test_results = {
                "unit_tests": {"total": 150, "passed": 148, "failed": 2},
                "integration_tests": {"total": 45, "passed": 45, "failed": 0},
                "coverage": 87.5
            }
            
            self.stage_results[PipelineStage.TEST].artifacts = test_results
            self.stage_results[PipelineStage.TEST].logs.append("Tests completed successfully")
            
            # Simular fallo ocasional
            if test_results["unit_tests"]["failed"] > 0:
                self.stage_results[PipelineStage.TEST].logs.append("Some unit tests failed")
                return False
            
            return True
            
        except Exception as e:
            self.stage_results[PipelineStage.TEST].error_message = str(e)
            return False
    
    async def _run_security_scan(self) -> bool:
        """Ejecutar escaneo de seguridad"""
        try:
            # Simular escaneo de seguridad
            await asyncio.sleep(1)
            
            # Simular resultados de seguridad
            security_results = {
                "vulnerabilities": {"critical": 0, "high": 1, "medium": 3, "low": 5},
                "dependencies": {"total": 45, "vulnerable": 2},
                "compliance": "PASSED"
            }
            
            self.stage_results[PipelineStage.SECURITY_SCAN].artifacts = security_results
            self.stage_results[PipelineStage.SECURITY_SCAN].logs.append("Security scan completed")
            
            # Fallar si hay vulnerabilidades críticas
            if security_results["vulnerabilities"]["critical"] > 0:
                self.stage_results[PipelineStage.SECURITY_SCAN].logs.append("Critical vulnerabilities found")
                return False
            
            return True
            
        except Exception as e:
            self.stage_results[PipelineStage.SECURITY_SCAN].error_message = str(e)
            return False
    
    async def _run_deploy_staging(self) -> bool:
        """Desplegar en staging"""
        try:
            # Simular despliegue en staging
            await asyncio.sleep(2)
            
            deploy_results = {
                "environment": "staging",
                "url": "https://staging.example.com",
                "deployment_id": str(uuid.uuid4()),
                "status": "deployed"
            }
            
            self.stage_results[PipelineStage.DEPLOY_STAGING].artifacts = deploy_results
            self.stage_results[PipelineStage.DEPLOY_STAGING].logs.append("Staging deployment successful")
            
            return True
            
        except Exception as e:
            self.stage_results[PipelineStage.DEPLOY_STAGING].error_message = str(e)
            return False
    
    async def _run_integration_test(self) -> bool:
        """Ejecutar tests de integración"""
        try:
            # Simular tests de integración
            await asyncio.sleep(2)
            
            integration_results = {
                "api_tests": {"total": 25, "passed": 25, "failed": 0},
                "e2e_tests": {"total": 12, "passed": 12, "failed": 0},
                "performance_tests": {"response_time_avg": 245, "throughput": 1000}
            }
            
            self.stage_results[PipelineStage.INTEGRATION_TEST].artifacts = integration_results
            self.stage_results[PipelineStage.INTEGRATION_TEST].logs.append("Integration tests passed")
            
            return True
            
        except Exception as e:
            self.stage_results[PipelineStage.INTEGRATION_TEST].error_message = str(e)
            return False
    
    async def _run_deploy_production(self) -> bool:
        """Desplegar en producción"""
        try:
            # Simular despliegue en producción
            await asyncio.sleep(3)
            
            deploy_results = {
                "environment": "production",
                "url": "https://app.example.com",
                "deployment_id": str(uuid.uuid4()),
                "status": "deployed",
                "rollback_available": True
            }
            
            self.stage_results[PipelineStage.DEPLOY_PRODUCTION].artifacts = deploy_results
            self.stage_results[PipelineStage.DEPLOY_PRODUCTION].logs.append("Production deployment successful")
            
            return True
            
        except Exception as e:
            self.stage_results[PipelineStage.DEPLOY_PRODUCTION].error_message = str(e)
            return False
    
    async def _run_monitoring_stage(self) -> bool:
        """Ejecutar monitoreo post-despliegue"""
        try:
            # Simular monitoreo
            await asyncio.sleep(2)
            
            monitoring_results = {
                "health_check": "PASSED",
                "metrics": {"cpu": 45.2, "memory": 67.8, "response_time": 180},
                "alerts": 0,
                "status": "healthy"
            }
            
            self.stage_results[PipelineStage.MONITORING].artifacts = monitoring_results
            self.stage_results[PipelineStage.MONITORING].logs.append("Monitoring completed - system healthy")
            
            return True
            
        except Exception as e:
            self.stage_results[PipelineStage.MONITORING].error_message = str(e)
            return False
    
    async def _handle_pipeline_failure(self, failed_stage: Optional[PipelineStage], error_message: str = None):
        """Manejar fallo del pipeline"""
        self.pipeline_status = StageStatus.FAILED
        self.end_time = datetime.utcnow()
        
        print(f"\nPipeline failed at stage: {failed_stage.value if failed_stage else 'Unknown'}")
        
        if error_message:
            print(f"Error: {error_message}")
        
        # Trigger rollback si está habilitado
        if self.config.auto_rollback and not self.rollback_triggered:
            await self._trigger_rollback()
    
    async def _trigger_rollback(self):
        """Trigger rollback automático"""
        print("Triggering automatic rollback...")
        self.rollback_triggered = True
        
        # Simular rollback
        await asyncio.sleep(2)
        print("Rollback completed successfully")
    
    def _get_duration(self) -> float:
        """Obtener duración total del pipeline"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0
    
    def get_pipeline_summary(self) -> Dict[str, Any]:
        """Obtener resumen del pipeline"""
        return {
            "pipeline_id": self.config.pipeline_id,
            "run_id": self.current_run_id,
            "name": self.config.name,
            "status": self.pipeline_status.value,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self._get_duration(),
            "stages": {
                stage.value: {
                    "status": result.status.value,
                    "duration_seconds": result.duration_seconds,
                    "error_message": result.error_message
                }
                for stage, result in self.stage_results.items()
            },
            "rollback_triggered": self.rollback_triggered
        }

# Ejemplo de uso
async def demo_advanced_pipeline():
    print("=" * 50)
    print("ADVANCED CI/CD PIPELINE DEMONSTRATION")
    print("=" * 50)
    
    # Configurar pipeline
    config = PipelineConfig(
        pipeline_id="pipeline_001",
        name="Production Deployment Pipeline",
        stages=[
            PipelineStage.BUILD,
            PipelineStage.TEST,
            PipelineStage.SECURITY_SCAN,
            PipelineStage.DEPLOY_STAGING,
            PipelineStage.INTEGRATION_TEST,
            PipelineStage.DEPLOY_PRODUCTION,
            PipelineStage.MONITORING
        ],
        parallel_stages=[
            [PipelineStage.SECURITY_SCAN, PipelineStage.TEST]  # Ejecutar en paralelo
        ],
        timeout_minutes=30,
        auto_rollback=True,
        notification_channels=["slack", "email"]
    )
    
    # Crear y ejecutar pipeline
    pipeline = AdvancedCICDPipeline(config)
    success = await pipeline.execute_pipeline()
    
    # Mostrar resumen
    print("\n" + "="*50)
    print("PIPELINE SUMMARY")
    print("="*50)
    
    summary = pipeline.get_pipeline_summary()
    print(json.dumps(summary, indent=2, default=str))
    
    if success:
        print("\nPipeline executed successfully!")
    else:
        print("\nPipeline failed!")

if __name__ == "__main__":
    asyncio.run(demo_advanced_pipeline())
```

## 2. Despliegue Continuo con Rollback Automático

### Continuous Deployment with Auto-Rollback
```python
# cicd/continuous_deployment.py
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import asyncio
import json
import uuid
import time
from enum import Enum

class DeploymentStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    ROLLING_BACK = "rolling_back"
    ROLLBACK_SUCCESS = "rollback_success"
    ROLLBACK_FAILED = "rollback_failed"

class Environment(Enum):
    STAGING = "staging"
    PRODUCTION = "production"
    CANARY = "canary"

@dataclass
class DeploymentConfig:
    deployment_id: str
    environment: Environment
    version: str
    image_tag: str
    replicas: int
    health_check_url: str
    health_check_timeout: int
    max_rollback_time: int
    canary_percentage: Optional[float] = None

@dataclass
class DeploymentResult:
    deployment_id: str
    environment: Environment
    status: DeploymentStatus
    start_time: datetime
    end_time: Optional[datetime]
    health_check_results: List[Dict[str, Any]]
    rollback_triggered: bool
    rollback_reason: Optional[str]
    metrics: Dict[str, Any]

class ContinuousDeployment:
    """Sistema de despliegue continuo con rollback automático"""
    
    def __init__(self):
        self.deployments: Dict[str, DeploymentResult] = {}
        self.environment_status: Dict[Environment, str] = {}
        self.rollback_history: List[Dict[str, Any]] = []
        self.health_check_interval = 10  # segundos
        self.max_health_check_failures = 3
        
    async def deploy(self, config: DeploymentConfig) -> bool:
        """Ejecutar despliegue"""
        try:
            print(f"Starting deployment {config.deployment_id} to {config.environment.value}")
            
            # Crear resultado de despliegue
            deployment_result = DeploymentResult(
                deployment_id=config.deployment_id,
                environment=config.environment,
                status=DeploymentStatus.IN_PROGRESS,
                start_time=datetime.utcnow(),
                end_time=None,
                health_check_results=[],
                rollback_triggered=False,
                rollback_reason=None,
                metrics={}
            )
            
            self.deployments[config.deployment_id] = deployment_result
            
            # Ejecutar despliegue
            if config.environment == Environment.CANARY:
                success = await self._deploy_canary(config)
            else:
                success = await self._deploy_full(config)
            
            if success:
                # Iniciar monitoreo de salud
                asyncio.create_task(self._monitor_deployment_health(config))
                
                deployment_result.status = DeploymentStatus.SUCCESS
                deployment_result.end_time = datetime.utcnow()
                
                print(f"Deployment {config.deployment_id} completed successfully")
                return True
            else:
                deployment_result.status = DeploymentStatus.FAILED
                deployment_result.end_time = datetime.utcnow()
                
                print(f"Deployment {config.deployment_id} failed")
                return False
                
        except Exception as e:
            print(f"Deployment error: {e}")
            if config.deployment_id in self.deployments:
                self.deployments[config.deployment_id].status = DeploymentStatus.FAILED
                self.deployments[config.deployment_id].end_time = datetime.utcnow()
            return False
    
    async def _deploy_full(self, config: DeploymentConfig) -> bool:
        """Desplegar versión completa"""
        try:
            # Simular despliegue
            await asyncio.sleep(3)
            
            # Simular verificación de despliegue
            deployment_success = True  # Simular éxito/fallo aleatorio
            if not deployment_success:
                return False
            
            # Actualizar estado del entorno
            self.environment_status[config.environment] = config.version
            
            return True
            
        except Exception as e:
            print(f"Full deployment error: {e}")
            return False
    
    async def _deploy_canary(self, config: DeploymentConfig) -> bool:
        """Desplegar versión canary"""
        try:
            print(f"Deploying canary version {config.version} with {config.canary_percentage}% traffic")
            
            # Simular despliegue canary
            await asyncio.sleep(2)
            
            # Simular verificación de canary
            canary_success = True  # Simular éxito/fallo aleatorio
            if not canary_success:
                return False
            
            # Actualizar estado del entorno
            self.environment_status[config.environment] = f"canary_{config.version}"
            
            return True
            
        except Exception as e:
            print(f"Canary deployment error: {e}")
            return False
    
    async def _monitor_deployment_health(self, config: DeploymentConfig):
        """Monitorear salud del despliegue"""
        print(f"Starting health monitoring for deployment {config.deployment_id}")
        
        consecutive_failures = 0
        health_check_count = 0
        
        while True:
            try:
                # Simular health check
                health_result = await self._perform_health_check(config)
                health_check_count += 1
                
                # Almacenar resultado
                self.deployments[config.deployment_id].health_check_results.append(health_result)
                
                if health_result["status"] == "healthy":
                    consecutive_failures = 0
                    print(f"Health check {health_check_count}: HEALTHY")
                else:
                    consecutive_failures += 1
                    print(f"Health check {health_check_count}: UNHEALTHY (failure {consecutive_failures})")
                    
                    # Trigger rollback si hay demasiados fallos consecutivos
                    if consecutive_failures >= self.max_health_check_failures:
                        print(f"Triggering rollback due to {consecutive_failures} consecutive health check failures")
                        await self._trigger_rollback(config, "Health check failures")
                        break
                
                # Esperar hasta el siguiente health check
                await asyncio.sleep(self.health_check_interval)
                
            except Exception as e:
                print(f"Health monitoring error: {e}")
                consecutive_failures += 1
                
                if consecutive_failures >= self.max_health_check_failures:
                    await self._trigger_rollback(config, "Health monitoring error")
                    break
                
                await asyncio.sleep(self.health_check_interval)
    
    async def _perform_health_check(self, config: DeploymentConfig) -> Dict[str, Any]:
        """Realizar health check"""
        try:
            # Simular health check
            await asyncio.sleep(0.5)
            
            # Simular resultados de health check
            import random
            is_healthy = random.random() > 0.1  # 90% de probabilidad de estar saludable
            
            if is_healthy:
                return {
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "healthy",
                    "response_time": random.uniform(50, 200),
                    "status_code": 200,
                    "details": "All systems operational"
                }
            else:
                return {
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "unhealthy",
                    "response_time": random.uniform(500, 2000),
                    "status_code": 500,
                    "details": "Service degradation detected"
                }
                
        except Exception as e:
            return {
                "timestamp": datetime.utcnow().isoformat(),
                "status": "error",
                "response_time": None,
                "status_code": None,
                "details": str(e)
            }
    
    async def _trigger_rollback(self, config: DeploymentConfig, reason: str):
        """Trigger rollback automático"""
        try:
            print(f"Starting rollback for deployment {config.deployment_id}")
            
            deployment_result = self.deployments[config.deployment_id]
            deployment_result.status = DeploymentStatus.ROLLING_BACK
            deployment_result.rollback_triggered = True
            deployment_result.rollback_reason = reason
            
            # Simular rollback
            await asyncio.sleep(2)
            
            # Verificar rollback
            rollback_success = True  # Simular éxito/fallo aleatorio
            
            if rollback_success:
                deployment_result.status = DeploymentStatus.ROLLBACK_SUCCESS
                print(f"Rollback completed successfully for deployment {config.deployment_id}")
            else:
                deployment_result.status = DeploymentStatus.ROLLBACK_FAILED
                print(f"Rollback failed for deployment {config.deployment_id}")
            
            # Registrar en historial
            rollback_record = {
                "deployment_id": config.deployment_id,
                "environment": config.environment.value,
                "reason": reason,
                "timestamp": datetime.utcnow().isoformat(),
                "success": rollback_success
            }
            self.rollback_history.append(rollback_record)
            
        except Exception as e:
            print(f"Rollback error: {e}")
            deployment_result.status = DeploymentStatus.ROLLBACK_FAILED
    
    def get_deployment_status(self, deployment_id: str) -> Optional[DeploymentResult]:
        """Obtener estado de un despliegue"""
        return self.deployments.get(deployment_id)
    
    def get_environment_status(self, environment: Environment) -> str:
        """Obtener estado de un entorno"""
        return self.environment_status.get(environment, "unknown")
    
    def get_rollback_history(self) -> List[Dict[str, Any]]:
        """Obtener historial de rollbacks"""
        return self.rollback_history
    
    def get_deployment_summary(self) -> Dict[str, Any]:
        """Obtener resumen de todos los despliegues"""
        total_deployments = len(self.deployments)
        successful_deployments = sum(1 for d in self.deployments.values() if d.status == DeploymentStatus.SUCCESS)
        failed_deployments = sum(1 for d in self.deployments.values() if d.status == DeploymentStatus.FAILED)
        rollback_count = sum(1 for d in self.deployments.values() if d.rollback_triggered)
        
        return {
            "total_deployments": total_deployments,
            "successful_deployments": successful_deployments,
            "failed_deployments": failed_deployments,
            "rollback_count": rollback_count,
            "success_rate": (successful_deployments / total_deployments * 100) if total_deployments > 0 else 0,
            "environments": {
                env.value: status for env, status in self.environment_status.items()
            }
        }

# Ejemplo de uso
async def demo_continuous_deployment():
    print("=" * 50)
    print("CONTINUOUS DEPLOYMENT DEMONSTRATION")
    print("=" * 50)
    
    # Crear sistema de despliegue continuo
    cd_system = ContinuousDeployment()
    
    # Configurar despliegues
    staging_config = DeploymentConfig(
        deployment_id="deploy_staging_001",
        environment=Environment.STAGING,
        version="v1.2.3",
        image_tag="app:v1.2.3",
        replicas=2,
        health_check_url="https://staging.example.com/health",
        health_check_timeout=30,
        max_rollback_time=300
    )
    
    production_config = DeploymentConfig(
        deployment_id="deploy_production_001",
        environment=Environment.PRODUCTION,
        version="v1.2.3",
        image_tag="app:v1.2.3",
        replicas=5,
        health_check_url="https://app.example.com/health",
        health_check_timeout=30,
        max_rollback_time=300
    )
    
    canary_config = DeploymentConfig(
        deployment_id="deploy_canary_001",
        environment=Environment.CANARY,
        version="v1.2.4",
        image_tag="app:v1.2.4",
        replicas=1,
        health_check_url="https://canary.example.com/health",
        health_check_timeout=30,
        max_rollback_time=300,
        canary_percentage=10.0
    )
    
    # Ejecutar despliegues
    print("\n1. Deploying to staging...")
    staging_success = await cd_system.deploy(staging_config)
    
    print("\n2. Deploying to production...")
    production_success = await cd_system.deploy(production_config)
    
    print("\n3. Deploying canary version...")
    canary_success = await cd_system.deploy(canary_config)
    
    # Esperar un poco para ver el monitoreo en acción
    print("\n4. Monitoring deployments...")
    await asyncio.sleep(10)
    
    # Mostrar resumen
    print("\n" + "="*50)
    print("DEPLOYMENT SUMMARY")
    print("="*50)
    
    summary = cd_system.get_deployment_summary()
    print(json.dumps(summary, indent=2, default=str))
    
    # Mostrar historial de rollbacks
    rollback_history = cd_system.get_rollback_history()
    if rollback_history:
        print(f"\nRollback History: {json.dumps(rollback_history, indent=2, default=str)}")
    else:
        print("\nNo rollbacks triggered")

if __name__ == "__main__":
    asyncio.run(demo_continuous_deployment())
```

## 3. Ejercicios Prácticos

### Ejercicio 1: Sistema de CI/CD Avanzado Completo
```python
# ejercicio_advanced_cicd_system.py
import asyncio
import time
import random
from typing import List, Dict, Any
import json

class AdvancedCICDSystem:
    def __init__(self):
        self.pipeline = None
        self.deployment_system = ContinuousDeployment()
        
        # Configurar sistema
        self.setup_cicd_system()
    
    def setup_cicd_system(self):
        """Configurar sistema de CI/CD avanzado"""
        print("Setting up advanced CI/CD system...")
        
        # Configurar pipeline
        pipeline_config = PipelineConfig(
            pipeline_id="enterprise_pipeline_001",
            name="Enterprise Production Pipeline",
            stages=[
                PipelineStage.BUILD,
                PipelineStage.TEST,
                PipelineStage.SECURITY_SCAN,
                PipelineStage.DEPLOY_STAGING,
                PipelineStage.INTEGRATION_TEST,
                PipelineStage.DEPLOY_PRODUCTION,
                PipelineStage.MONITORING
            ],
            parallel_stages=[
                [PipelineStage.SECURITY_SCAN, PipelineStage.TEST]
            ],
            timeout_minutes=45,
            auto_rollback=True,
            notification_channels=["slack", "email", "pagerduty"]
        )
        
        self.pipeline = AdvancedCICDPipeline(pipeline_config)
        print("CI/CD system setup completed!")
    
    async def run_complete_workflow(self, num_iterations: int = 3):
        """Ejecutar flujo completo de CI/CD"""
        print(f"\nRunning complete CI/CD workflow for {num_iterations} iterations...")
        
        workflow_results = []
        
        for i in range(num_iterations):
            print(f"\n--- Iteration {i + 1}/{num_iterations} ---")
            
            # 1. Ejecutar pipeline
            print("1. Executing CI/CD pipeline...")
            pipeline_success = await self.pipeline.execute_pipeline()
            
            if pipeline_success:
                # 2. Desplegar en staging
                print("2. Deploying to staging...")
                staging_config = DeploymentConfig(
                    deployment_id=f"staging_deploy_{i+1}",
                    environment=Environment.STAGING,
                    version=f"v1.{i+1}.0",
                    image_tag=f"app:v1.{i+1}.0",
                    replicas=2,
                    health_check_url="https://staging.example.com/health",
                    health_check_timeout=30,
                    max_rollback_time=300
                )
                
                staging_success = await self.deployment_system.deploy(staging_config)
                
                if staging_success:
                    # 3. Desplegar en producción
                    print("3. Deploying to production...")
                    production_config = DeploymentConfig(
                        deployment_id=f"production_deploy_{i+1}",
                        environment=Environment.PRODUCTION,
                        version=f"v1.{i+1}.0",
                        image_tag=f"app:v1.{i+1}.0",
                        replicas=5,
                        health_check_url="https://app.example.com/health",
                        health_check_timeout=30,
                        max_rollback_time=300
                    )
                    
                    production_success = await self.deployment_system.deploy(production_config)
                    
                    # 4. Desplegar canary
                    print("4. Deploying canary version...")
                    canary_config = DeploymentConfig(
                        deployment_id=f"canary_deploy_{i+1}",
                        environment=Environment.CANARY,
                        version=f"v1.{i+2}.0",
                        image_tag=f"app:v1.{i+2}.0",
                        replicas=1,
                        health_check_url="https://canary.example.com/health",
                        health_check_timeout=30,
                        max_rollback_time=300,
                        canary_percentage=5.0
                    )
                    
                    canary_success = await self.deployment_system.deploy(canary_config)
                    
                    # Registrar resultados
                    workflow_results.append({
                        "iteration": i + 1,
                        "pipeline_success": pipeline_success,
                        "staging_success": staging_success,
                        "production_success": production_success,
                        "canary_success": canary_success,
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    
                    # Esperar entre iteraciones
                    if i < num_iterations - 1:
                        print("Waiting between iterations...")
                        await asyncio.sleep(5)
                else:
                    print("Staging deployment failed, skipping production deployment")
            else:
                print("Pipeline failed, skipping deployments")
        
        return workflow_results
    
    def analyze_workflow_performance(self, workflow_results: List[Dict[str, Any]]):
        """Analizar rendimiento del workflow"""
        print("\n" + "="*50)
        print("WORKFLOW PERFORMANCE ANALYSIS")
        print("="*50)
        
        if not workflow_results:
            print("No workflow results to analyze")
            return
        
        # 1. Análisis de éxito general
        total_iterations = len(workflow_results)
        successful_pipelines = sum(1 for r in workflow_results if r["pipeline_success"])
        successful_staging = sum(1 for r in workflow_results if r["staging_success"])
        successful_production = sum(1 for r in workflow_results if r["production_success"])
        successful_canary = sum(1 for r in workflow_results if r["canary_success"])
        
        print(f"\n1. Success Rates:")
        print(f"  Pipeline: {successful_pipelines}/{total_iterations} ({successful_pipelines/total_iterations*100:.1f}%)")
        print(f"  Staging: {successful_staging}/{total_iterations} ({successful_staging/total_iterations*100:.1f}%)")
        print(f"  Production: {successful_production}/{total_iterations} ({successful_production/total_iterations*100:.1f}%)")
        print(f"  Canary: {successful_canary}/{total_iterations} ({successful_canary/total_iterations*100:.1f}%)")
        
        # 2. Análisis de pipeline
        if self.pipeline:
            pipeline_summary = self.pipeline.get_pipeline_summary()
            print(f"\n2. Pipeline Summary:")
            print(f"  Status: {pipeline_summary['status']}")
            print(f"  Duration: {pipeline_summary['duration_seconds']:.2f}s")
            print(f"  Rollback Triggered: {pipeline_summary['rollback_triggered']}")
        
        # 3. Análisis de despliegues
        deployment_summary = self.deployment_system.get_deployment_summary()
        print(f"\n3. Deployment Summary:")
        print(f"  Total Deployments: {deployment_summary['total_deployments']}")
        print(f"  Success Rate: {deployment_summary['success_rate']:.1f}%")
        print(f"  Rollback Count: {deployment_summary['rollback_count']}")
        
        # 4. Estado de entornos
        print(f"\n4. Environment Status:")
        for env, status in deployment_summary['environments'].items():
            print(f"  {env}: {status}")
        
        # 5. Historial de rollbacks
        rollback_history = self.deployment_system.get_rollback_history()
        if rollback_history:
            print(f"\n5. Rollback History:")
            for rollback in rollback_history:
                print(f"  {rollback['deployment_id']}: {rollback['reason']} ({rollback['success']})")
        else:
            print(f"\n5. Rollback History: No rollbacks triggered")
    
    async def run_demo(self):
        """Ejecutar demostración completa"""
        print("="*50)
        print("ADVANCED CI/CD SYSTEM DEMONSTRATION")
        print("="*50)
        
        # 1. Ejecutar workflow completo
        workflow_results = await self.run_complete_workflow(2)
        
        # 2. Analizar rendimiento
        self.analyze_workflow_performance(workflow_results)
        
        # 3. Mostrar información del sistema
        print("\n6. System Information:")
        print(f"  Pipeline Name: {self.pipeline.config.name}")
        print(f"  Pipeline ID: {self.pipeline.config.pipeline_id}")
        print(f"  Auto Rollback: {self.pipeline.config.auto_rollback}")
        print(f"  Notification Channels: {', '.join(self.pipeline.config.notification_channels)}")
        
        print("\nAdvanced CI/CD system demonstration completed!")

async def main():
    system = AdvancedCICDSystem()
    await system.run_demo()

if __name__ == "__main__":
    asyncio.run(main())
```

## Resumen de la Clase

En esta clase hemos cubierto CI/CD Avanzado:

### Conceptos Clave:
1. **Pipelines Multi-Etapa**: Secuenciales y paralelas
2. **Despliegue Continuo**: Automatizado con rollback
3. **Testing Automatizado**: Unit, integration, security
4. **Monitoreo de Salud**: Health checks y alertas
5. **Rollback Automático**: Recuperación ante fallos

### Habilidades Desarrolladas:
- Implementar pipelines complejos
- Gestionar despliegues continuos
- Configurar rollback automático
- Monitorear salud de aplicaciones
- Analizar rendimiento de CI/CD

### Próximos Pasos:
En la siguiente clase exploraremos Logging y Auditoría Empresarial.

---

**Navegación:**
- [← Clase 4: Sistemas de Caché Avanzados](clase_4_sistemas_cache_avanzados.md)
- [Clase 6: Logging y Auditoría Empresarial →](clase_6_logging_auditoria_empresarial.md)
