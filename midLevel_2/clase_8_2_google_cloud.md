# Clase 8.2: Cloud Computing - Google Cloud Platform

## Objetivos de la Clase
- Configurar servicios GCP (Compute Engine, Cloud Storage, Cloud SQL, Cloud Functions)
- Implementar aplicaciones serverless en GCP
- Gestionar recursos en Google Cloud
- Automatizar despliegues en GCP

## 1. Google Cloud SDK para Python

### Configuración Básica
```python
# gcp_config.py
from google.cloud import compute_v1
from google.cloud import storage
from google.cloud import sql_v1
from google.cloud import functions_v1
from google.cloud import pubsub_v1
import os

class GCPManager:
    def __init__(self, project_id):
        self.project_id = project_id
        self.compute_client = compute_v1.InstancesClient()
        self.storage_client = storage.Client(project=project_id)
        self.sql_client = sql_v1.CloudSqlInstancesClient()
        self.functions_client = functions_v1.CloudFunctionsServiceClient()
    
    def list_instances(self, zone='us-central1-a'):
        """Listar instancias de Compute Engine"""
        try:
            request = compute_v1.ListInstancesRequest(
                project=self.project_id,
                zone=zone
            )
            
            instances = []
            for instance in self.compute_client.list(request=request):
                instances.append({
                    'name': instance.name,
                    'machine_type': instance.machine_type.split('/')[-1],
                    'status': instance.status,
                    'external_ip': instance.network_interfaces[0].access_configs[0].nat_i_p if instance.network_interfaces and instance.network_interfaces[0].access_configs else None,
                    'internal_ip': instance.network_interfaces[0].network_i_p if instance.network_interfaces else None
                })
            
            return instances
        except Exception as e:
            print(f"Error listing instances: {e}")
            return []
    
    def create_instance(self, instance_name, machine_type, zone='us-central1-a', 
                       image_family='debian-11', image_project='debian-cloud'):
        """Crear instancia de Compute Engine"""
        try:
            # Configurar la imagen
            image_response = self.compute_client.get(
                project=image_project,
                image=image_family
            )
            
            # Configurar la instancia
            instance = compute_v1.Instance()
            instance.name = instance_name
            instance.machine_type = f"zones/{zone}/machineTypes/{machine_type}"
            
            # Configurar el disco
            disk = compute_v1.AttachedDisk()
            disk.auto_delete = True
            disk.boot = True
            disk.size_gb = 10
            disk.type_ = "PERSISTENT"
            disk.source = f"projects/{self.project_id}/zones/{zone}/disks/{instance_name}"
            
            # Configurar la interfaz de red
            network_interface = compute_v1.NetworkInterface()
            network_interface.name = "global/networks/default"
            access_config = compute_v1.AccessConfig()
            access_config.name = "External NAT"
            access_config.type_ = compute_v1.AccessConfig.Type.ONE_TO_ONE_NAT
            network_interface.access_configs = [access_config]
            
            instance.network_interfaces = [network_interface]
            instance.disks = [disk]
            
            # Crear la instancia
            request = compute_v1.InsertInstanceRequest(
                project=self.project_id,
                zone=zone,
                instance_resource=instance
            )
            
            operation = self.compute_client.insert(request=request)
            print(f"Instance {instance_name} creation started")
            return operation.name
            
        except Exception as e:
            print(f"Error creating instance: {e}")
            return None
    
    def delete_instance(self, instance_name, zone='us-central1-a'):
        """Eliminar instancia de Compute Engine"""
        try:
            request = compute_v1.DeleteInstanceRequest(
                project=self.project_id,
                zone=zone,
                instance=instance_name
            )
            
            operation = self.compute_client.delete(request=request)
            print(f"Instance {instance_name} deletion started")
            return True
        except Exception as e:
            print(f"Error deleting instance: {e}")
            return False

# Uso básico
gcp_manager = GCPManager('your-project-id')

# Listar instancias
instances = gcp_manager.list_instances()
for instance in instances:
    print(f"Instance {instance['name']}: {instance['status']} - {instance['external_ip']}")
```

## 2. Google Cloud Storage

### Gestión de Buckets y Objetos
```python
# gcs_manager.py
from google.cloud import storage
from google.cloud.exceptions import NotFound
import os

class GCSManager:
    def __init__(self, project_id):
        self.storage_client = storage.Client(project=project_id)
    
    def create_bucket(self, bucket_name, location='US'):
        """Crear bucket en Cloud Storage"""
        try:
            bucket = self.storage_client.create_bucket(bucket_name, location=location)
            print(f"Bucket {bucket_name} created successfully")
            return bucket
        except Exception as e:
            print(f"Error creating bucket: {e}")
            return None
    
    def upload_file(self, bucket_name, source_file_name, destination_blob_name=None):
        """Subir archivo a Cloud Storage"""
        if destination_blob_name is None:
            destination_blob_name = os.path.basename(source_file_name)
        
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(destination_blob_name)
            
            blob.upload_from_filename(source_file_name)
            print(f"File {source_file_name} uploaded to {bucket_name}/{destination_blob_name}")
            return True
        except Exception as e:
            print(f"Error uploading file: {e}")
            return False
    
    def download_file(self, bucket_name, source_blob_name, destination_file_name):
        """Descargar archivo de Cloud Storage"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(source_blob_name)
            
            blob.download_to_filename(destination_file_name)
            print(f"File {source_blob_name} downloaded to {destination_file_name}")
            return True
        except Exception as e:
            print(f"Error downloading file: {e}")
            return False
    
    def list_blobs(self, bucket_name, prefix=''):
        """Listar objetos en bucket"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blobs = bucket.list_blobs(prefix=prefix)
            
            objects = []
            for blob in blobs:
                objects.append({
                    'name': blob.name,
                    'size': blob.size,
                    'updated': blob.updated,
                    'content_type': blob.content_type
                })
            
            return objects
        except Exception as e:
            print(f"Error listing blobs: {e}")
            return []
    
    def delete_blob(self, bucket_name, blob_name):
        """Eliminar objeto de Cloud Storage"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(blob_name)
            
            blob.delete()
            print(f"Blob {blob_name} deleted from {bucket_name}")
            return True
        except Exception as e:
            print(f"Error deleting blob: {e}")
            return False
    
    def generate_signed_url(self, bucket_name, blob_name, expiration=3600):
        """Generar URL firmada"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(blob_name)
            
            url = blob.generate_signed_url(
                version="v4",
                expiration=expiration,
                method="GET"
            )
            return url
        except Exception as e:
            print(f"Error generating signed URL: {e}")
            return None
    
    def make_blob_public(self, bucket_name, blob_name):
        """Hacer objeto público"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(blob_name)
            
            blob.make_public()
            print(f"Blob {blob_name} is now public")
            return blob.public_url
        except Exception as e:
            print(f"Error making blob public: {e}")
            return None

# Uso de Cloud Storage
gcs_manager = GCSManager('your-project-id')

# Crear bucket
gcs_manager.create_bucket('mi-bucket-python-app')

# Subir archivo
gcs_manager.upload_file('app.py', 'mi-bucket-python-app', 'src/app.py')

# Listar objetos
objects = gcs_manager.list_blobs('mi-bucket-python-app')
for obj in objects:
    print(f"Object: {obj['name']} - Size: {obj['size']} bytes")

# Generar URL firmada
url = gcs_manager.generate_signed_url('mi-bucket-python-app', 'src/app.py')
print(f"Signed URL: {url}")

# Hacer objeto público
public_url = gcs_manager.make_blob_public('mi-bucket-python-app', 'src/app.py')
print(f"Public URL: {public_url}")
```

## 3. Google Cloud SQL

### Gestión de Instancias de Base de Datos
```python
# gcp_sql_manager.py
from google.cloud import sql_v1
import time

class GCPSQLManager:
    def __init__(self, project_id):
        self.project_id = project_id
        self.sql_client = sql_v1.CloudSqlInstancesClient()
    
    def create_instance(self, instance_name, database_version='POSTGRES_13', 
                       machine_type='db-f1-micro', region='us-central1'):
        """Crear instancia de Cloud SQL"""
        try:
            # Configurar la instancia
            instance = sql_v1.DatabaseInstance()
            instance.name = instance_name
            instance.database_version = database_version
            instance.region = region
            
            # Configurar el tipo de máquina
            instance.settings.tier = machine_type
            
            # Configurar el almacenamiento
            instance.settings.data_disk_size_gb = 10
            instance.settings.data_disk_type = "PD_SSD"
            
            # Configurar la red
            instance.settings.ip_configuration.ipv4_enabled = True
            instance.settings.ip_configuration.require_ssl = False
            
            # Crear la instancia
            request = sql_v1.CreateInstanceRequest(
                parent=f"projects/{self.project_id}",
                instance_id=instance_name,
                instance=instance
            )
            
            operation = self.sql_client.create(request=request)
            print(f"SQL instance {instance_name} creation started")
            return operation.name
            
        except Exception as e:
            print(f"Error creating SQL instance: {e}")
            return None
    
    def wait_for_instance_ready(self, instance_name, timeout=600):
        """Esperar a que la instancia esté lista"""
        print(f"Waiting for SQL instance {instance_name} to be ready...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                request = sql_v1.GetInstanceRequest(
                    name=f"projects/{self.project_id}/instances/{instance_name}"
                )
                
                instance = self.sql_client.get(request=request)
                
                if instance.state == sql_v1.DatabaseInstance.State.RUNNABLE:
                    print(f"SQL instance is ready")
                    return instance
                elif instance.state == sql_v1.DatabaseInstance.State.FAILED:
                    print("SQL instance creation failed")
                    return None
                
                time.sleep(30)
                
            except Exception as e:
                print(f"Error checking SQL instance status: {e}")
                time.sleep(30)
        
        print("Timeout waiting for SQL instance")
        return None
    
    def list_instances(self):
        """Listar instancias de Cloud SQL"""
        try:
            request = sql_v1.ListInstancesRequest(
                parent=f"projects/{self.project_id}"
            )
            
            instances = []
            for instance in self.sql_client.list(request=request):
                instances.append({
                    'name': instance.name,
                    'database_version': instance.database_version,
                    'state': instance.state.name,
                    'region': instance.region,
                    'connection_name': instance.connection_name
                })
            
            return instances
        except Exception as e:
            print(f"Error listing SQL instances: {e}")
            return []
    
    def delete_instance(self, instance_name):
        """Eliminar instancia de Cloud SQL"""
        try:
            request = sql_v1.DeleteInstanceRequest(
                name=f"projects/{self.project_id}/instances/{instance_name}"
            )
            
            operation = self.sql_client.delete(request=request)
            print(f"SQL instance {instance_name} deletion started")
            return True
        except Exception as e:
            print(f"Error deleting SQL instance: {e}")
            return False
    
    def create_database(self, instance_name, database_name):
        """Crear base de datos"""
        try:
            database = sql_v1.Database()
            database.name = database_name
            
            request = sql_v1.CreateDatabaseRequest(
                parent=f"projects/{self.project_id}/instances/{instance_name}",
                database=database
            )
            
            operation = self.sql_client.create_database(request=request)
            print(f"Database {database_name} creation started")
            return True
        except Exception as e:
            print(f"Error creating database: {e}")
            return False

# Uso de Cloud SQL
sql_manager = GCPSQLManager('your-project-id')

# Crear instancia
instance_name = 'python-app-db'
operation_name = sql_manager.create_instance(instance_name)

if operation_name:
    # Esperar a que esté lista
    instance = sql_manager.wait_for_instance_ready(instance_name)
    
    if instance:
        print(f"Database connection name: {instance.connection_name}")

# Listar instancias
instances = sql_manager.list_instances()
for instance in instances:
    print(f"SQL Instance: {instance['name']} - {instance['state']} - {instance['region']}")

# Crear base de datos
sql_manager.create_database(instance_name, 'pythonapp')
```

## 4. Google Cloud Functions

### Creación y Gestión de Funciones
```python
# gcp_functions_manager.py
from google.cloud import functions_v1
import zipfile
import os

class GCPFunctionsManager:
    def __init__(self, project_id, region='us-central1'):
        self.project_id = project_id
        self.region = region
        self.functions_client = functions_v1.CloudFunctionsServiceClient()
    
    def create_function(self, function_name, runtime, entry_point, source_dir, 
                       trigger_type='http', description=''):
        """Crear función de Cloud Functions"""
        try:
            # Crear paquete de despliegue
            zip_path = self._create_deployment_package(source_dir)
            
            # Configurar la función
            function = functions_v1.CloudFunction()
            function.name = f"projects/{self.project_id}/locations/{self.region}/functions/{function_name}"
            function.description = description
            function.runtime = runtime
            function.entry_point = entry_point
            
            # Configurar el trigger HTTP
            if trigger_type == 'http':
                function.https_trigger = functions_v1.HttpsTrigger()
            
            # Configurar el código fuente
            with open(zip_path, 'rb') as zip_file:
                function.source_archive_url = f"gs://{self.project_id}-functions/{function_name}.zip"
                
                # Subir el archivo ZIP a Cloud Storage
                self._upload_to_gcs(zip_path, f"{self.project_id}-functions", f"{function_name}.zip")
            
            # Crear la función
            request = functions_v1.CreateFunctionRequest(
                parent=f"projects/{self.project_id}/locations/{self.region}",
                function_id=function_name,
                function=function
            )
            
            operation = self.functions_client.create_function(request=request)
            print(f"Cloud Function {function_name} creation started")
            
            # Limpiar archivo temporal
            os.remove(zip_path)
            
            return operation.name
            
        except Exception as e:
            print(f"Error creating Cloud Function: {e}")
            return None
    
    def _create_deployment_package(self, source_dir):
        """Crear paquete de despliegue ZIP"""
        zip_path = f"/tmp/function_{int(time.time())}.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(source_dir):
                for file in files:
                    if file.endswith('.py') or file.endswith('.json'):
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, source_dir)
                        zipf.write(file_path, arcname)
        
        return zip_path
    
    def _upload_to_gcs(self, file_path, bucket_name, blob_name):
        """Subir archivo a Cloud Storage"""
        from google.cloud import storage
        
        storage_client = storage.Client(project=self.project_id)
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        
        blob.upload_from_filename(file_path)
    
    def list_functions(self):
        """Listar funciones de Cloud Functions"""
        try:
            request = functions_v1.ListFunctionsRequest(
                parent=f"projects/{self.project_id}/locations/{self.region}"
            )
            
            functions = []
            for function in self.functions_client.list_functions(request=request):
                functions.append({
                    'name': function.name,
                    'runtime': function.runtime,
                    'entry_point': function.entry_point,
                    'description': function.description,
                    'status': function.status.name
                })
            
            return functions
        except Exception as e:
            print(f"Error listing Cloud Functions: {e}")
            return []
    
    def delete_function(self, function_name):
        """Eliminar función de Cloud Functions"""
        try:
            request = functions_v1.DeleteFunctionRequest(
                name=f"projects/{self.project_id}/locations/{self.region}/functions/{function_name}"
            )
            
            operation = self.functions_client.delete_function(request=request)
            print(f"Cloud Function {function_name} deletion started")
            return True
        except Exception as e:
            print(f"Error deleting Cloud Function: {e}")
            return False

# Ejemplo de función de Cloud Functions
def create_sample_function():
    """Crear función de Cloud Functions de ejemplo"""
    
    # Código de la función
    function_code = '''
import functions_framework
import json

@functions_framework.http
def hello_world(request):
    """Función de Cloud Functions de ejemplo"""
    
    # Obtener parámetros de la petición
    request_json = request.get_json(silent=True)
    request_args = request.args
    
    if request_json and 'name' in request_json:
        name = request_json['name']
    elif request_args and 'name' in request_args:
        name = request_args['name']
    else:
        name = 'World'
    
    # Respuesta
    response = {
        'message': f'Hello, {name}!',
        'timestamp': time.time()
    }
    
    return json.dumps(response), 200, {'Content-Type': 'application/json'}
'''
    
    # Crear directorio temporal
    os.makedirs('cloud_function', exist_ok=True)
    
    # Escribir código
    with open('cloud_function/main.py', 'w') as f:
        f.write(function_code)
    
    # Crear requirements.txt
    requirements = '''
functions-framework==3.*
'''
    
    with open('cloud_function/requirements.txt', 'w') as f:
        f.write(requirements)
    
    # Crear función
    functions_manager = GCPFunctionsManager('your-project-id')
    
    # function_operation = functions_manager.create_function(
    #     'hello-world-function',
    #     'python39',
    #     'hello_world',
    #     'cloud_function',
    #     'http',
    #     'Función de Cloud Functions de ejemplo'
    # )
    
    # Limpiar archivos temporales
    import shutil
    shutil.rmtree('cloud_function')

# Uso de Cloud Functions
functions_manager = GCPFunctionsManager('your-project-id')

# Listar funciones
functions = functions_manager.list_functions()
for function in functions:
    print(f"Function: {function['name']} - Runtime: {function['runtime']}")

# Crear función de ejemplo
create_sample_function()
```

## 5. Google Cloud Pub/Sub

### Mensajería Asíncrona
```python
# gcp_pubsub_manager.py
from google.cloud import pubsub_v1
import json
import time

class GCPPubSubManager:
    def __init__(self, project_id):
        self.project_id = project_id
        self.publisher = pubsub_v1.PublisherClient()
        self.subscriber = pubsub_v1.SubscriberClient()
    
    def create_topic(self, topic_name):
        """Crear topic en Pub/Sub"""
        try:
            topic_path = self.publisher.topic_path(self.project_id, topic_name)
            topic = self.publisher.create_topic(name=topic_path)
            print(f"Topic {topic_name} created successfully")
            return topic
        except Exception as e:
            print(f"Error creating topic: {e}")
            return None
    
    def create_subscription(self, topic_name, subscription_name):
        """Crear suscripción en Pub/Sub"""
        try:
            topic_path = self.publisher.topic_path(self.project_id, topic_name)
            subscription_path = self.subscriber.subscription_path(self.project_id, subscription_name)
            
            subscription = self.subscriber.create_subscription(
                name=subscription_path,
                topic=topic_path
            )
            print(f"Subscription {subscription_name} created successfully")
            return subscription
        except Exception as e:
            print(f"Error creating subscription: {e}")
            return None
    
    def publish_message(self, topic_name, message_data, attributes=None):
        """Publicar mensaje en topic"""
        try:
            topic_path = self.publisher.topic_path(self.project_id, topic_name)
            
            if isinstance(message_data, dict):
                message_data = json.dumps(message_data)
            
            if isinstance(message_data, str):
                message_data = message_data.encode('utf-8')
            
            future = self.publisher.publish(
                topic_path,
                data=message_data,
                **attributes or {}
            )
            
            message_id = future.result()
            print(f"Message {message_id} published to {topic_name}")
            return message_id
        except Exception as e:
            print(f"Error publishing message: {e}")
            return None
    
    def subscribe_messages(self, subscription_name, callback, timeout=60):
        """Suscribirse a mensajes"""
        try:
            subscription_path = self.subscriber.subscription_path(self.project_id, subscription_name)
            
            def message_callback(message):
                try:
                    data = message.data.decode('utf-8')
                    print(f"Received message: {data}")
                    
                    # Procesar el mensaje
                    callback(data, message.attributes)
                    
                    # Confirmar el mensaje
                    message.ack()
                except Exception as e:
                    print(f"Error processing message: {e}")
                    message.nack()
            
            streaming_pull_future = self.subscriber.subscribe(
                subscription_path,
                callback=message_callback
            )
            
            print(f"Listening for messages on {subscription_name}")
            
            try:
                streaming_pull_future.result(timeout=timeout)
            except Exception as e:
                streaming_pull_future.cancel()
                print(f"Subscription cancelled: {e}")
                
        except Exception as e:
            print(f"Error subscribing to messages: {e}")
    
    def list_topics(self):
        """Listar topics"""
        try:
            project_path = f"projects/{self.project_id}"
            topics = []
            
            for topic in self.publisher.list_topics(request={"project": project_path}):
                topics.append({
                    'name': topic.name,
                    'message_storage_policy': topic.message_storage_policy
                })
            
            return topics
        except Exception as e:
            print(f"Error listing topics: {e}")
            return []
    
    def list_subscriptions(self):
        """Listar suscripciones"""
        try:
            project_path = f"projects/{self.project_id}"
            subscriptions = []
            
            for subscription in self.subscriber.list_subscriptions(request={"project": project_path}):
                subscriptions.append({
                    'name': subscription.name,
                    'topic': subscription.topic,
                    'ack_deadline_seconds': subscription.ack_deadline_seconds
                })
            
            return subscriptions
        except Exception as e:
            print(f"Error listing subscriptions: {e}")
            return []

# Uso de Pub/Sub
pubsub_manager = GCPPubSubManager('your-project-id')

# Crear topic
topic_name = 'user-events'
pubsub_manager.create_topic(topic_name)

# Crear suscripción
subscription_name = 'user-events-subscription'
pubsub_manager.create_subscription(topic_name, subscription_name)

# Publicar mensaje
message_data = {
    'user_id': 123,
    'event': 'user_registered',
    'timestamp': time.time()
}

message_id = pubsub_manager.publish_message(topic_name, message_data)
print(f"Message published with ID: {message_id}")

# Definir callback para procesar mensajes
def process_message(data, attributes):
    """Procesar mensaje recibido"""
    print(f"Processing message: {data}")
    print(f"Attributes: {attributes}")
    
    # Aquí iría la lógica de procesamiento
    # Por ejemplo, guardar en base de datos, enviar email, etc.

# Suscribirse a mensajes
pubsub_manager.subscribe_messages(subscription_name, process_message, timeout=30)

# Listar topics y suscripciones
topics = pubsub_manager.list_topics()
for topic in topics:
    print(f"Topic: {topic['name']}")

subscriptions = pubsub_manager.list_subscriptions()
for subscription in subscriptions:
    print(f"Subscription: {subscription['name']} -> {subscription['topic']}")
```

## Ejercicios Prácticos

### Ejercicio 1: Aplicación Web en Compute Engine
```python
# gcp_web_app.py
from google.cloud import compute_v1
import time

class GCPWebApp:
    def __init__(self, project_id):
        self.project_id = project_id
        self.compute_client = compute_v1.InstancesClient()
    
    def create_web_server(self, instance_name, zone='us-central1-a'):
        """Crear servidor web en Compute Engine"""
        
        # Script de inicio para configurar el servidor
        startup_script = '''#!/bin/bash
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
    <title>Python Web App - GCP</title>
</head>
<body>
    <h1>¡Hola desde Google Cloud Platform!</h1>
    <p>Esta es una aplicación web desplegada con Python y Google Cloud.</p>
    <p>Timestamp: $(date)</p>
</body>
</html>
EOF

# Configurar firewall
gcloud compute firewall-rules create allow-http \
    --allow tcp:80 \
    --source-ranges 0.0.0.0/0 \
    --target-tags http-server \
    --description "Allow HTTP traffic"
'''
        
        try:
            # Configurar la instancia
            instance = compute_v1.Instance()
            instance.name = instance_name
            instance.machine_type = f"zones/{zone}/machineTypes/e2-micro"
            
            # Configurar el disco
            disk = compute_v1.AttachedDisk()
            disk.auto_delete = True
            disk.boot = True
            disk.size_gb = 10
            disk.type_ = "PERSISTENT"
            disk.source = f"projects/{self.project_id}/zones/{zone}/disks/{instance_name}"
            
            # Configurar la interfaz de red
            network_interface = compute_v1.NetworkInterface()
            network_interface.name = "global/networks/default"
            access_config = compute_v1.AccessConfig()
            access_config.name = "External NAT"
            access_config.type_ = compute_v1.AccessConfig.Type.ONE_TO_ONE_NAT
            network_interface.access_configs = [access_config]
            
            # Configurar metadatos
            instance.metadata.items = [
                compute_v1.Items(key="startup-script", value=startup_script)
            ]
            
            # Configurar tags
            instance.tags.items = ["http-server"]
            
            instance.network_interfaces = [network_interface]
            instance.disks = [disk]
            
            # Crear la instancia
            request = compute_v1.InsertInstanceRequest(
                project=self.project_id,
                zone=zone,
                instance_resource=instance
            )
            
            operation = self.compute_client.insert(request=request)
            print(f"Web server instance {instance_name} creation started")
            
            # Esperar a que esté ejecutándose
            self._wait_for_instance_running(instance_name, zone)
            
            # Obtener IP externa
            external_ip = self._get_instance_external_ip(instance_name, zone)
            
            if external_ip:
                print(f"Web server is running at: http://{external_ip}")
                return instance_name, external_ip
            
            return instance_name, None
            
        except Exception as e:
            print(f"Error creating web server: {e}")
            return None, None
    
    def _wait_for_instance_running(self, instance_name, zone, timeout=300):
        """Esperar a que la instancia esté ejecutándose"""
        print(f"Waiting for instance {instance_name} to be running...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                request = compute_v1.GetInstanceRequest(
                    project=self.project_id,
                    zone=zone,
                    instance=instance_name
                )
                
                instance = self.compute_client.get(request=request)
                
                if instance.status == compute_v1.Instance.Status.RUNNING:
                    print(f"Instance {instance_name} is running")
                    return True
                elif instance.status == compute_v1.Instance.Status.TERMINATED:
                    print(f"Instance {instance_name} terminated")
                    return False
                
                time.sleep(10)
                
            except Exception as e:
                print(f"Error checking instance status: {e}")
                time.sleep(10)
        
        print("Timeout waiting for instance")
        return False
    
    def _get_instance_external_ip(self, instance_name, zone):
        """Obtener IP externa de la instancia"""
        try:
            request = compute_v1.GetInstanceRequest(
                project=self.project_id,
                zone=zone,
                instance=instance_name
            )
            
            instance = self.compute_client.get(request=request)
            
            if instance.network_interfaces and instance.network_interfaces[0].access_configs:
                return instance.network_interfaces[0].access_configs[0].nat_i_p
            
            return None
        except Exception as e:
            print(f"Error getting external IP: {e}")
            return None

# Uso de la aplicación web
web_app = GCPWebApp('your-project-id')

# Crear servidor web
instance_name = 'python-web-app'
instance_id, external_ip = web_app.create_web_server(instance_name)

if instance_id and external_ip:
    print(f"Web application deployed successfully!")
    print(f"Instance ID: {instance_id}")
    print(f"External IP: {external_ip}")
    print(f"Access your web app at: http://{external_ip}")
```

### Ejercicio 2: Sistema de Notificaciones con Pub/Sub
```python
# gcp_notification_system.py
from google.cloud import pubsub_v1
from google.cloud import functions_v1
import json
import time

class GCPNotificationSystem:
    def __init__(self, project_id):
        self.project_id = project_id
        self.publisher = pubsub_v1.PublisherClient()
        self.subscriber = pubsub_v1.SubscriberClient()
    
    def setup_notification_system(self):
        """Configurar sistema de notificaciones"""
        
        # Crear topics para diferentes tipos de eventos
        topics = ['user-events', 'system-events', 'error-events']
        
        for topic_name in topics:
            self.publisher.create_topic(
                name=self.publisher.topic_path(self.project_id, topic_name)
            )
            print(f"Topic {topic_name} created")
        
        # Crear suscripciones
        subscriptions = [
            ('user-events', 'user-notifications'),
            ('system-events', 'system-monitoring'),
            ('error-events', 'error-alerts')
        ]
        
        for topic_name, subscription_name in subscriptions:
            topic_path = self.publisher.topic_path(self.project_id, topic_name)
            subscription_path = self.subscriber.subscription_path(self.project_id, subscription_name)
            
            self.subscriber.create_subscription(
                name=subscription_path,
                topic=topic_path
            )
            print(f"Subscription {subscription_name} created for {topic_name}")
    
    def send_user_notification(self, user_id, event_type, data):
        """Enviar notificación de usuario"""
        message_data = {
            'user_id': user_id,
            'event_type': event_type,
            'data': data,
            'timestamp': time.time()
        }
        
        topic_path = self.publisher.topic_path(self.project_id, 'user-events')
        future = self.publisher.publish(
            topic_path,
            json.dumps(message_data).encode('utf-8')
        )
        
        message_id = future.result()
        print(f"User notification sent: {message_id}")
        return message_id
    
    def send_system_notification(self, component, status, message):
        """Enviar notificación del sistema"""
        message_data = {
            'component': component,
            'status': status,
            'message': message,
            'timestamp': time.time()
        }
        
        topic_path = self.publisher.topic_path(self.project_id, 'system-events')
        future = self.publisher.publish(
            topic_path,
            json.dumps(message_data).encode('utf-8')
        )
        
        message_id = future.result()
        print(f"System notification sent: {message_id}")
        return message_id
    
    def send_error_notification(self, error_type, error_message, stack_trace=None):
        """Enviar notificación de error"""
        message_data = {
            'error_type': error_type,
            'error_message': error_message,
            'stack_trace': stack_trace,
            'timestamp': time.time()
        }
        
        topic_path = self.publisher.topic_path(self.project_id, 'error-events')
        future = self.publisher.publish(
            topic_path,
            json.dumps(message_data).encode('utf-8')
        )
        
        message_id = future.result()
        print(f"Error notification sent: {message_id}")
        return message_id
    
    def start_notification_processor(self, subscription_name, processor_func):
        """Iniciar procesador de notificaciones"""
        subscription_path = self.subscriber.subscription_path(self.project_id, subscription_name)
        
        def callback(message):
            try:
                data = json.loads(message.data.decode('utf-8'))
                print(f"Processing notification: {data}")
                
                # Procesar la notificación
                processor_func(data)
                
                # Confirmar el mensaje
                message.ack()
            except Exception as e:
                print(f"Error processing notification: {e}")
                message.nack()
        
        streaming_pull_future = self.subscriber.subscribe(
            subscription_path,
            callback=callback
        )
        
        print(f"Notification processor started for {subscription_name}")
        return streaming_pull_future

# Uso del sistema de notificaciones
notification_system = GCPNotificationSystem('your-project-id')

# Configurar sistema
notification_system.setup_notification_system()

# Enviar notificaciones de ejemplo
notification_system.send_user_notification(
    user_id=123,
    event_type='user_registered',
    data={'email': 'user@example.com', 'plan': 'premium'}
)

notification_system.send_system_notification(
    component='database',
    status='healthy',
    message='Database connection restored'
)

notification_system.send_error_notification(
    error_type='DatabaseConnectionError',
    error_message='Failed to connect to database',
    stack_trace='Traceback (most recent call last):...'
)

# Definir procesadores de notificaciones
def user_notification_processor(data):
    """Procesar notificaciones de usuario"""
    print(f"Processing user event: {data['event_type']} for user {data['user_id']}")
    # Aquí iría la lógica específica para cada tipo de evento

def system_notification_processor(data):
    """Procesar notificaciones del sistema"""
    print(f"Processing system event: {data['component']} - {data['status']}")
    # Aquí iría la lógica de monitoreo del sistema

def error_notification_processor(data):
    """Procesar notificaciones de error"""
    print(f"Processing error: {data['error_type']} - {data['error_message']}")
    # Aquí iría la lógica de alertas y logging

# Iniciar procesadores
user_processor = notification_system.start_notification_processor(
    'user-notifications', user_notification_processor
)

system_processor = notification_system.start_notification_processor(
    'system-monitoring', system_notification_processor
)

error_processor = notification_system.start_notification_processor(
    'error-alerts', error_notification_processor
)

# Mantener los procesadores ejecutándose
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping notification processors...")
    user_processor.cancel()
    system_processor.cancel()
    error_processor.cancel()
```

## Resumen de la Clase

En esta segunda parte de la clase hemos cubierto los fundamentos de Google Cloud Platform:

### Conceptos Clave:
1. **Google Cloud SDK**: Configuración y uso básico
2. **Compute Engine**: Gestión de instancias virtuales
3. **Cloud Storage**: Almacenamiento de objetos
4. **Cloud SQL**: Bases de datos relacionales
5. **Cloud Functions**: Funciones serverless
6. **Pub/Sub**: Mensajería asíncrona

### Habilidades Desarrolladas:
- Configurar y usar Google Cloud SDK
- Gestionar instancias de Compute Engine
- Trabajar con buckets y objetos en Cloud Storage
- Crear y gestionar instancias de Cloud SQL
- Desarrollar funciones de Cloud Functions
- Implementar sistemas de mensajería con Pub/Sub
- Crear aplicaciones web en GCP
- Implementar sistemas de notificaciones

### Próximos Pasos:
En la siguiente parte exploraremos Microsoft Azure.

---

**Navegación:**
- [← Clase 8.1: AWS Cloud](clase_8_1_aws_cloud.md)
- [Clase 8.3: Microsoft Azure →](clase_8_3_azure_cloud.md)
- [← Volver al README del Módulo 5](README.md)
