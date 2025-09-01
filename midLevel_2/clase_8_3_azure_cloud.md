# Clase 8.3: Cloud Computing - Microsoft Azure

## Objetivos de la Clase
- Configurar servicios Azure (Virtual Machines, Blob Storage, SQL Database, Functions)
- Implementar aplicaciones serverless en Azure
- Gestionar recursos en Azure
- Automatizar despliegues en Azure

## 1. Azure SDK para Python

### Configuración Básica
```python
# azure_config.py
from azure.identity import DefaultAzureCredential
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.sql import SqlManagementClient
from azure.mgmt.resource import ResourceManagementClient
import os

class AzureManager:
    def __init__(self, subscription_id):
        self.subscription_id = subscription_id
        self.credential = DefaultAzureCredential()
        
        self.compute_client = ComputeManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
        
        self.storage_client = StorageManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
        
        self.sql_client = SqlManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
        
        self.resource_client = ResourceManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
    
    def list_virtual_machines(self, resource_group_name):
        """Listar máquinas virtuales"""
        try:
            vms = []
            for vm in self.compute_client.virtual_machines.list(resource_group_name):
                vms.append({
                    'name': vm.name,
                    'location': vm.location,
                    'vm_size': vm.hardware_profile.vm_size,
                    'provisioning_state': vm.provisioning_state
                })
            return vms
        except Exception as e:
            print(f"Error listing VMs: {e}")
            return []
    
    def create_virtual_machine(self, resource_group_name, vm_name, location='eastus'):
        """Crear máquina virtual"""
        try:
            # Configurar la VM
            vm_parameters = {
                'location': location,
                'hardware_profile': {
                    'vm_size': 'Standard_B1s'
                },
                'storage_profile': {
                    'image_reference': {
                        'publisher': 'Canonical',
                        'offer': 'UbuntuServer',
                        'sku': '18.04-LTS',
                        'version': 'latest'
                    }
                },
                'network_profile': {
                    'network_interfaces': []
                }
            }
            
            poller = self.compute_client.virtual_machines.begin_create_or_update(
                resource_group_name, vm_name, vm_parameters
            )
            vm = poller.result()
            
            print(f"VM {vm_name} created successfully")
            return vm
        except Exception as e:
            print(f"Error creating VM: {e}")
            return None

# Uso básico
azure_manager = AzureManager('your-subscription-id')

# Listar VMs
vms = azure_manager.list_virtual_machines('my-resource-group')
for vm in vms:
    print(f"VM {vm['name']}: {vm['vm_size']} - {vm['provisioning_state']}")
```

## 2. Azure Blob Storage

### Gestión de Contenedores y Blobs
```python
# azure_storage_manager.py
from azure.storage.blob import BlobServiceClient, BlobClient, ContainerClient
from azure.identity import DefaultAzureCredential
import os

class AzureStorageManager:
    def __init__(self, account_name):
        self.account_name = account_name
        self.account_url = f"https://{account_name}.blob.core.windows.net"
        self.credential = DefaultAzureCredential()
        self.blob_service_client = BlobServiceClient(
            account_url=self.account_url,
            credential=self.credential
        )
    
    def create_container(self, container_name):
        """Crear contenedor"""
        try:
            container_client = self.blob_service_client.get_container_client(container_name)
            container_client.create_container()
            print(f"Container {container_name} created successfully")
            return True
        except Exception as e:
            print(f"Error creating container: {e}")
            return False
    
    def upload_file(self, container_name, file_path, blob_name=None):
        """Subir archivo a Blob Storage"""
        if blob_name is None:
            blob_name = os.path.basename(file_path)
        
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=container_name, blob=blob_name
            )
            
            with open(file_path, "rb") as data:
                blob_client.upload_blob(data)
            
            print(f"File {file_path} uploaded to {container_name}/{blob_name}")
            return True
        except Exception as e:
            print(f"Error uploading file: {e}")
            return False
    
    def download_file(self, container_name, blob_name, file_path):
        """Descargar archivo de Blob Storage"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=container_name, blob=blob_name
            )
            
            with open(file_path, "wb") as download_file:
                download_file.write(blob_client.download_blob().readall())
            
            print(f"File {blob_name} downloaded to {file_path}")
            return True
        except Exception as e:
            print(f"Error downloading file: {e}")
            return False
    
    def list_blobs(self, container_name):
        """Listar blobs en contenedor"""
        try:
            container_client = self.blob_service_client.get_container_client(container_name)
            blobs = []
            
            for blob in container_client.list_blobs():
                blobs.append({
                    'name': blob.name,
                    'size': blob.size,
                    'last_modified': blob.last_modified
                })
            
            return blobs
        except Exception as e:
            print(f"Error listing blobs: {e}")
            return []
    
    def delete_blob(self, container_name, blob_name):
        """Eliminar blob"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=container_name, blob=blob_name
            )
            blob_client.delete_blob()
            print(f"Blob {blob_name} deleted from {container_name}")
            return True
        except Exception as e:
            print(f"Error deleting blob: {e}")
            return False
    
    def generate_sas_url(self, container_name, blob_name, expiry_hours=1):
        """Generar URL con SAS"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=container_name, blob=blob_name
            )
            
            sas_url = blob_client.generate_sas(
                permission="read",
                expiry=datetime.utcnow() + timedelta(hours=expiry_hours)
            )
            return sas_url
        except Exception as e:
            print(f"Error generating SAS URL: {e}")
            return None

# Uso de Azure Storage
storage_manager = AzureStorageManager('mystorageaccount')

# Crear contenedor
storage_manager.create_container('my-container')

# Subir archivo
storage_manager.upload_file('my-container', 'app.py', 'src/app.py')

# Listar blobs
blobs = storage_manager.list_blobs('my-container')
for blob in blobs:
    print(f"Blob: {blob['name']} - Size: {blob['size']} bytes")

# Generar URL SAS
sas_url = storage_manager.generate_sas_url('my-container', 'src/app.py')
print(f"SAS URL: {sas_url}")
```

## 3. Azure SQL Database

### Gestión de Bases de Datos
```python
# azure_sql_manager.py
from azure.mgmt.sql import SqlManagementClient
from azure.identity import DefaultAzureCredential
import pyodbc
import time

class AzureSQLManager:
    def __init__(self, subscription_id):
        self.subscription_id = subscription_id
        self.credential = DefaultAzureCredential()
        self.sql_client = SqlManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
    
    def create_server(self, resource_group_name, server_name, location='eastus',
                     admin_username='admin', admin_password='SecurePassword123!'):
        """Crear servidor SQL"""
        try:
            server_parameters = {
                'location': location,
                'administrator_login': admin_username,
                'administrator_login_password': admin_password,
                'version': '12.0'
            }
            
            poller = self.sql_client.servers.begin_create_or_update(
                resource_group_name, server_name, server_parameters
            )
            server = poller.result()
            
            print(f"SQL Server {server_name} created successfully")
            return server
        except Exception as e:
            print(f"Error creating SQL server: {e}")
            return None
    
    def create_database(self, resource_group_name, server_name, database_name,
                       location='eastus'):
        """Crear base de datos"""
        try:
            database_parameters = {
                'location': location,
                'sku': {
                    'name': 'Basic',
                    'tier': 'Basic'
                }
            }
            
            poller = self.sql_client.databases.begin_create_or_update(
                resource_group_name, server_name, database_name, database_parameters
            )
            database = poller.result()
            
            print(f"Database {database_name} created successfully")
            return database
        except Exception as e:
            print(f"Error creating database: {e}")
            return None
    
    def get_connection_string(self, server_name, database_name, username, password):
        """Obtener cadena de conexión"""
        return f"Driver={{ODBC Driver 17 for SQL Server}};Server={server_name}.database.windows.net,1433;Database={database_name};Uid={username};Pwd={password};Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;"
    
    def execute_query(self, connection_string, query):
        """Ejecutar consulta SQL"""
        try:
            conn = pyodbc.connect(connection_string)
            cursor = conn.cursor()
            cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                results = cursor.fetchall()
                return results
            else:
                conn.commit()
                return True
        except Exception as e:
            print(f"Error executing query: {e}")
            return None
        finally:
            if 'conn' in locals():
                conn.close()
    
    def list_databases(self, resource_group_name, server_name):
        """Listar bases de datos"""
        try:
            databases = []
            for db in self.sql_client.databases.list_by_server(resource_group_name, server_name):
                databases.append({
                    'name': db.name,
                    'location': db.location,
                    'status': db.status
                })
            return databases
        except Exception as e:
            print(f"Error listing databases: {e}")
            return []

# Uso de Azure SQL
sql_manager = AzureSQLManager('your-subscription-id')

# Crear servidor
server = sql_manager.create_server('my-resource-group', 'my-sql-server')

# Crear base de datos
database = sql_manager.create_database('my-resource-group', 'my-sql-server', 'mydatabase')

# Obtener cadena de conexión
connection_string = sql_manager.get_connection_string(
    'my-sql-server', 'mydatabase', 'admin', 'SecurePassword123!'
)

# Ejecutar consulta
create_table_query = '''
CREATE TABLE Users (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    Username NVARCHAR(50) NOT NULL,
    Email NVARCHAR(100) NOT NULL,
    CreatedAt DATETIME2 DEFAULT GETDATE()
)
'''

sql_manager.execute_query(connection_string, create_table_query)

# Insertar datos
insert_query = '''
INSERT INTO Users (Username, Email) VALUES ('john_doe', 'john@example.com')
'''

sql_manager.execute_query(connection_string, insert_query)

# Consultar datos
select_query = "SELECT * FROM Users"
results = sql_manager.execute_query(connection_string, select_query)
for row in results:
    print(f"User: {row[1]} - Email: {row[2]}")

# Listar bases de datos
databases = sql_manager.list_databases('my-resource-group', 'my-sql-server')
for db in databases:
    print(f"Database: {db['name']} - Status: {db['status']}")
```

## 4. Azure Functions

### Creación y Gestión de Funciones
```python
# azure_functions_manager.py
from azure.mgmt.web import WebSiteManagementClient
from azure.identity import DefaultAzureCredential
import zipfile
import os

class AzureFunctionsManager:
    def __init__(self, subscription_id):
        self.subscription_id = subscription_id
        self.credential = DefaultAzureCredential()
        self.web_client = WebSiteManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
    
    def create_function_app(self, resource_group_name, app_name, location='eastus'):
        """Crear Function App"""
        try:
            app_settings = {
                'FUNCTIONS_WORKER_RUNTIME': 'python',
                'FUNCTIONS_EXTENSION_VERSION': '~4'
            }
            
            site_config = {
                'python_version': '3.9',
                'app_settings': [
                    {'name': k, 'value': v} for k, v in app_settings.items()
                ]
            }
            
            app_parameters = {
                'location': location,
                'kind': 'functionapp',
                'site_config': site_config
            }
            
            poller = self.web_client.web_apps.begin_create_or_update(
                resource_group_name, app_name, app_parameters
            )
            app = poller.result()
            
            print(f"Function App {app_name} created successfully")
            return app
        except Exception as e:
            print(f"Error creating Function App: {e}")
            return None
    
    def create_deployment_package(self, function_code, function_name):
        """Crear paquete de despliegue"""
        try:
            # Crear estructura de directorios
            os.makedirs(f'function_{function_name}', exist_ok=True)
            
            # Escribir código de la función
            with open(f'function_{function_name}/function.json', 'w') as f:
                f.write('''{
    "scriptFile": "main.py",
    "bindings": [
        {
            "authLevel": "anonymous",
            "type": "httpTrigger",
            "direction": "in",
            "name": "req",
            "methods": ["get", "post"]
        },
        {
            "type": "http",
            "direction": "out",
            "name": "$return"
        }
    ]
}''')
            
            with open(f'function_{function_name}/main.py', 'w') as f:
                f.write(function_code)
            
            # Crear archivo ZIP
            zip_path = f'{function_name}.zip'
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(f'function_{function_name}'):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, f'function_{function_name}')
                        zipf.write(file_path, arcname)
            
            print(f"Deployment package created: {zip_path}")
            return zip_path
        except Exception as e:
            print(f"Error creating deployment package: {e}")
            return None
    
    def deploy_function(self, resource_group_name, app_name, function_name, zip_path):
        """Desplegar función"""
        try:
            with open(zip_path, 'rb') as zip_file:
                self.web_client.web_apps.create_function(
                    resource_group_name, app_name, function_name, zip_file.read()
                )
            
            print(f"Function {function_name} deployed successfully")
            return True
        except Exception as e:
            print(f"Error deploying function: {e}")
            return False

# Ejemplo de función de Azure Functions
def create_sample_function():
    """Crear función de Azure Functions de ejemplo"""
    
    function_code = '''
import azure.functions as func
import json
import datetime

def main(req: func.HttpRequest) -> func.HttpResponse:
    """Función de Azure Functions de ejemplo"""
    
    # Obtener parámetros de la petición
    try:
        req_body = req.get_json()
        name = req_body.get('name', 'World')
    except ValueError:
        name = req.params.get('name', 'World')
    
    # Respuesta
    response_data = {
        'message': f'Hello, {name}!',
        'timestamp': datetime.datetime.utcnow().isoformat()
    }
    
    return func.HttpResponse(
        json.dumps(response_data),
        mimetype='application/json'
    )
'''
    
    # Crear paquete de despliegue
    functions_manager = AzureFunctionsManager('your-subscription-id')
    
    zip_path = functions_manager.create_deployment_package(function_code, 'hello-world')
    
    if zip_path:
        # Desplegar función
        # functions_manager.deploy_function('my-resource-group', 'my-function-app', 'hello-world', zip_path)
        
        # Limpiar archivos temporales
        import shutil
        shutil.rmtree('function_hello-world')
        os.remove(zip_path)

# Uso de Azure Functions
functions_manager = AzureFunctionsManager('your-subscription-id')

# Crear Function App
# app = functions_manager.create_function_app('my-resource-group', 'my-function-app')

# Crear función de ejemplo
create_sample_function()
```

## 5. Azure Resource Manager

### Gestión de Recursos
```python
# azure_resource_manager.py
from azure.mgmt.resource import ResourceManagementClient
from azure.identity import DefaultAzureCredential
import json

class AzureResourceManager:
    def __init__(self, subscription_id):
        self.subscription_id = subscription_id
        self.credential = DefaultAzureCredential()
        self.resource_client = ResourceManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
    
    def create_resource_group(self, group_name, location='eastus'):
        """Crear grupo de recursos"""
        try:
            resource_group_params = {'location': location}
            poller = self.resource_client.resource_groups.begin_create_or_update(
                group_name, resource_group_params
            )
            resource_group = poller.result()
            
            print(f"Resource group {group_name} created successfully")
            return resource_group
        except Exception as e:
            print(f"Error creating resource group: {e}")
            return None
    
    def list_resource_groups(self):
        """Listar grupos de recursos"""
        try:
            groups = []
            for group in self.resource_client.resource_groups.list():
                groups.append({
                    'name': group.name,
                    'location': group.location,
                    'tags': group.tags
                })
            return groups
        except Exception as e:
            print(f"Error listing resource groups: {e}")
            return []
    
    def deploy_template(self, resource_group_name, template_path, parameters=None):
        """Desplegar plantilla ARM"""
        try:
            with open(template_path, 'r') as template_file:
                template = json.load(template_file)
            
            if parameters is None:
                parameters = {}
            
            poller = self.resource_client.deployments.begin_create_or_update(
                resource_group_name,
                'deployment-' + str(int(time.time())),
                {
                    'properties': {
                        'template': template,
                        'parameters': parameters,
                        'mode': 'Incremental'
                    }
                }
            )
            
            deployment = poller.result()
            print(f"Template deployed successfully")
            return deployment
        except Exception as e:
            print(f"Error deploying template: {e}")
            return None
    
    def list_resources(self, resource_group_name):
        """Listar recursos en grupo"""
        try:
            resources = []
            for resource in self.resource_client.resources.list_by_resource_group(resource_group_name):
                resources.append({
                    'name': resource.name,
                    'type': resource.type,
                    'location': resource.location,
                    'id': resource.id
                })
            return resources
        except Exception as e:
            print(f"Error listing resources: {e}")
            return []

# Uso del Resource Manager
resource_manager = AzureResourceManager('your-subscription-id')

# Crear grupo de recursos
resource_group = resource_manager.create_resource_group('my-python-app-group')

# Listar grupos de recursos
groups = resource_manager.list_resource_groups()
for group in groups:
    print(f"Resource Group: {group['name']} - Location: {group['location']}")

# Listar recursos
resources = resource_manager.list_resources('my-python-app-group')
for resource in resources:
    print(f"Resource: {resource['name']} - Type: {resource['type']}")
```

## Ejercicios Prácticos

### Ejercicio 1: Aplicación Web en Azure VM
```python
# azure_web_app.py
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.network import NetworkManagementClient
from azure.identity import DefaultAzureCredential
import time

class AzureWebApp:
    def __init__(self, subscription_id):
        self.subscription_id = subscription_id
        self.credential = DefaultAzureCredential()
        self.compute_client = ComputeManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
        self.network_client = NetworkManagementClient(
            credential=self.credential,
            subscription_id=subscription_id
        )
    
    def create_web_server(self, resource_group_name, vm_name, location='eastus'):
        """Crear servidor web en Azure VM"""
        
        # Script de configuración
        custom_script = '''#!/bin/bash
# Actualizar sistema
apt-get update
apt-get install -y apache2

# Habilitar Apache
systemctl start apache2
systemctl enable apache2

# Crear página web
cat > /var/www/html/index.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <title>Python Web App - Azure</title>
</head>
<body>
    <h1>¡Hola desde Microsoft Azure!</h1>
    <p>Esta es una aplicación web desplegada con Python y Azure.</p>
    <p>Timestamp: $(date)</p>
</body>
</html>
EOF
'''
        
        try:
            # Configurar la VM
            vm_parameters = {
                'location': location,
                'hardware_profile': {
                    'vm_size': 'Standard_B1s'
                },
                'storage_profile': {
                    'image_reference': {
                        'publisher': 'Canonical',
                        'offer': 'UbuntuServer',
                        'sku': '18.04-LTS',
                        'version': 'latest'
                    }
                },
                'os_profile': {
                    'computer_name': vm_name,
                    'admin_username': 'azureuser',
                    'admin_password': 'SecurePassword123!',
                    'custom_data': custom_script
                },
                'network_profile': {
                    'network_interfaces': []
                }
            }
            
            poller = self.compute_client.virtual_machines.begin_create_or_update(
                resource_group_name, vm_name, vm_parameters
            )
            vm = poller.result()
            
            print(f"Web server VM {vm_name} created successfully")
            return vm
        except Exception as e:
            print(f"Error creating web server: {e}")
            return None

# Uso de la aplicación web
web_app = AzureWebApp('your-subscription-id')

# Crear servidor web
vm = web_app.create_web_server('my-resource-group', 'python-web-app')

if vm:
    print(f"Web application deployed successfully!")
    print(f"VM Name: {vm.name}")
    print(f"Location: {vm.location}")
    print(f"VM Size: {vm.hardware_profile.vm_size}")
```

### Ejercicio 2: Sistema de Backup con Blob Storage
```python
# azure_backup_system.py
from azure.storage.blob import BlobServiceClient
from azure.identity import DefaultAzureCredential
import zipfile
import os
from datetime import datetime

class AzureBackupSystem:
    def __init__(self, account_name):
        self.account_name = account_name
        self.account_url = f"https://{account_name}.blob.core.windows.net"
        self.credential = DefaultAzureCredential()
        self.blob_service_client = BlobServiceClient(
            account_url=self.account_url,
            credential=self.credential
        )
    
    def create_backup(self, source_path, container_name, backup_prefix='backups'):
        """Crear backup y subirlo a Blob Storage"""
        try:
            # Crear nombre de archivo con timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"backup_{timestamp}.zip"
            
            # Crear archivo ZIP
            zip_path = f"/tmp/{backup_filename}"
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(source_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, source_path)
                        zipf.write(file_path, arcname)
            
            # Subir a Blob Storage
            blob_name = f"{backup_prefix}/{backup_filename}"
            blob_client = self.blob_service_client.get_blob_client(
                container=container_name, blob=blob_name
            )
            
            with open(zip_path, "rb") as data:
                blob_client.upload_blob(data)
            
            # Limpiar archivo temporal
            os.remove(zip_path)
            
            print(f"Backup created: {container_name}/{blob_name}")
            return blob_name
            
        except Exception as e:
            print(f"Error creating backup: {e}")
            return None
    
    def list_backups(self, container_name, backup_prefix='backups'):
        """Listar backups disponibles"""
        try:
            container_client = self.blob_service_client.get_container_client(container_name)
            backups = []
            
            for blob in container_client.list_blobs(name_starts_with=backup_prefix):
                backups.append({
                    'name': blob.name,
                    'size': blob.size,
                    'last_modified': blob.last_modified
                })
            
            return sorted(backups, key=lambda x: x['last_modified'], reverse=True)
            
        except Exception as e:
            print(f"Error listing backups: {e}")
            return []
    
    def restore_backup(self, container_name, backup_name, restore_path):
        """Restaurar backup desde Blob Storage"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=container_name, blob=backup_name
            )
            
            # Descargar backup
            zip_path = f"/tmp/{os.path.basename(backup_name)}"
            with open(zip_path, "wb") as download_file:
                download_file.write(blob_client.download_blob().readall())
            
            # Extraer backup
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(restore_path)
            
            # Limpiar archivo temporal
            os.remove(zip_path)
            
            print(f"Backup restored to: {restore_path}")
            return True
            
        except Exception as e:
            print(f"Error restoring backup: {e}")
            return False

# Uso del sistema de backup
backup_system = AzureBackupSystem('mystorageaccount')

# Crear backup
backup_name = backup_system.create_backup('/path/to/your/app', 'my-backup-container')

# Listar backups
backups = backup_system.list_backups('my-backup-container')
for backup in backups[:5]:  # Mostrar los 5 más recientes
    print(f"Backup: {backup['name']} - Size: {backup['size']} bytes - Date: {backup['last_modified']}")

# Restaurar backup
if backups:
    latest_backup = backups[0]
    backup_system.restore_backup('my-backup-container', latest_backup['name'], '/path/to/restore')
```

## Resumen de la Clase

En esta tercera parte de la clase hemos cubierto los fundamentos de Microsoft Azure:

### Conceptos Clave:
1. **Azure SDK**: Configuración y uso básico
2. **Virtual Machines**: Gestión de máquinas virtuales
3. **Blob Storage**: Almacenamiento de objetos
4. **SQL Database**: Bases de datos relacionales
5. **Functions**: Funciones serverless
6. **Resource Manager**: Gestión de recursos

### Habilidades Desarrolladas:
- Configurar y usar Azure SDK
- Gestionar máquinas virtuales
- Trabajar con contenedores y blobs en Storage
- Crear y gestionar bases de datos SQL
- Desarrollar funciones de Azure Functions
- Gestionar recursos con Resource Manager
- Implementar aplicaciones web en Azure
- Crear sistemas de backup con Blob Storage

### Próximos Pasos:
En la siguiente clase exploraremos Machine Learning Básico.

---

**Navegación:**
- [← Clase 8.2: Google Cloud Platform](clase_8_2_google_cloud.md)
- [Clase 9: Machine Learning Básico →](clase_9_machine_learning_basico.md)
- [← Volver al README del Módulo 5](README.md)
