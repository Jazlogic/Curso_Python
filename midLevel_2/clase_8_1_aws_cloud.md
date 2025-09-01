# Clase 8.1: Cloud Computing - AWS

## Objetivos de la Clase
- Configurar servicios AWS (EC2, S3, RDS, Lambda)
- Implementar aplicaciones serverless
- Gestionar recursos en la nube
- Automatizar despliegues en AWS

## 1. AWS SDK para Python (boto3)

### Configuración Básica
```python
# aws_config.py
import boto3
from botocore.exceptions import ClientError
import json

class AWSManager:
    def __init__(self, region_name='us-west-2'):
        self.region_name = region_name
        self.ec2 = boto3.client('ec2', region_name=region_name)
        self.s3 = boto3.client('s3', region_name=region_name)
        self.rds = boto3.client('rds', region_name=region_name)
        self.lambda_client = boto3.client('lambda', region_name=region_name)
        self.iam = boto3.client('iam', region_name=region_name)
    
    def list_instances(self):
        """Listar instancias EC2"""
        try:
            response = self.ec2.describe_instances()
            instances = []
            
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    instances.append({
                        'id': instance['InstanceId'],
                        'type': instance['InstanceType'],
                        'state': instance['State']['Name'],
                        'public_ip': instance.get('PublicIpAddress'),
                        'private_ip': instance.get('PrivateIpAddress')
                    })
            
            return instances
        except ClientError as e:
            print(f"Error listing instances: {e}")
            return []
    
    def create_instance(self, image_id, instance_type, key_name, security_group_ids):
        """Crear instancia EC2"""
        try:
            response = self.ec2.run_instances(
                ImageId=image_id,
                InstanceType=instance_type,
                KeyName=key_name,
                SecurityGroupIds=security_group_ids,
                MinCount=1,
                MaxCount=1
            )
            
            instance_id = response['Instances'][0]['InstanceId']
            print(f"Instance created: {instance_id}")
            return instance_id
            
        except ClientError as e:
            print(f"Error creating instance: {e}")
            return None
    
    def terminate_instance(self, instance_id):
        """Terminar instancia EC2"""
        try:
            response = self.ec2.terminate_instances(InstanceIds=[instance_id])
            print(f"Instance {instance_id} terminated")
            return True
        except ClientError as e:
            print(f"Error terminating instance: {e}")
            return False

# Uso básico
aws_manager = AWSManager()

# Listar instancias
instances = aws_manager.list_instances()
for instance in instances:
    print(f"Instance {instance['id']}: {instance['state']} - {instance['public_ip']}")
```

## 2. Amazon S3 - Almacenamiento de Objetos

### Gestión de Buckets y Objetos
```python
# s3_manager.py
import boto3
from botocore.exceptions import ClientError
import os

class S3Manager:
    def __init__(self, region_name='us-west-2'):
        self.s3 = boto3.client('s3', region_name=region_name)
    
    def create_bucket(self, bucket_name, region=None):
        """Crear bucket S3"""
        try:
            if region is None:
                region = self.s3.meta.region_name
            
            if region == 'us-east-1':
                response = self.s3.create_bucket(Bucket=bucket_name)
            else:
                response = self.s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': region}
                )
            
            print(f"Bucket {bucket_name} created successfully")
            return True
        except ClientError as e:
            print(f"Error creating bucket: {e}")
            return False
    
    def upload_file(self, file_path, bucket_name, object_name=None):
        """Subir archivo a S3"""
        if object_name is None:
            object_name = os.path.basename(file_path)
        
        try:
            self.s3.upload_file(file_path, bucket_name, object_name)
            print(f"File {file_path} uploaded to {bucket_name}/{object_name}")
            return True
        except ClientError as e:
            print(f"Error uploading file: {e}")
            return False
    
    def download_file(self, bucket_name, object_name, file_path):
        """Descargar archivo de S3"""
        try:
            self.s3.download_file(bucket_name, object_name, file_path)
            print(f"File {object_name} downloaded to {file_path}")
            return True
        except ClientError as e:
            print(f"Error downloading file: {e}")
            return False
    
    def list_objects(self, bucket_name, prefix=''):
        """Listar objetos en bucket"""
        try:
            response = self.s3.list_objects_v2(
                Bucket=bucket_name,
                Prefix=prefix
            )
            
            objects = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    objects.append({
                        'key': obj['Key'],
                        'size': obj['Size'],
                        'last_modified': obj['LastModified']
                    })
            
            return objects
        except ClientError as e:
            print(f"Error listing objects: {e}")
            return []
    
    def delete_object(self, bucket_name, object_name):
        """Eliminar objeto de S3"""
        try:
            self.s3.delete_object(Bucket=bucket_name, Key=object_name)
            print(f"Object {object_name} deleted from {bucket_name}")
            return True
        except ClientError as e:
            print(f"Error deleting object: {e}")
            return False
    
    def generate_presigned_url(self, bucket_name, object_name, expiration=3600):
        """Generar URL presignada"""
        try:
            url = self.s3.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket_name, 'Key': object_name},
                ExpiresIn=expiration
            )
            return url
        except ClientError as e:
            print(f"Error generating presigned URL: {e}")
            return None

# Uso de S3
s3_manager = S3Manager()

# Crear bucket
s3_manager.create_bucket('mi-bucket-python-app')

# Subir archivo
s3_manager.upload_file('app.py', 'mi-bucket-python-app', 'src/app.py')

# Listar objetos
objects = s3_manager.list_objects('mi-bucket-python-app')
for obj in objects:
    print(f"Object: {obj['key']} - Size: {obj['size']} bytes")

# Generar URL presignada
url = s3_manager.generate_presigned_url('mi-bucket-python-app', 'src/app.py')
print(f"Presigned URL: {url}")
```

## 3. Amazon RDS - Base de Datos Relacional

### Gestión de Instancias RDS
```python
# rds_manager.py
import boto3
from botocore.exceptions import ClientError
import time

class RDSManager:
    def __init__(self, region_name='us-west-2'):
        self.rds = boto3.client('rds', region_name=region_name)
    
    def create_db_instance(self, db_instance_identifier, db_name, 
                          master_username, master_password, db_instance_class='db.t3.micro'):
        """Crear instancia RDS"""
        try:
            response = self.rds.create_db_instance(
                DBInstanceIdentifier=db_instance_identifier,
                DBName=db_name,
                DBInstanceClass=db_instance_class,
                Engine='postgres',
                MasterUsername=master_username,
                MasterUserPassword=master_password,
                AllocatedStorage=20,
                StorageType='gp2',
                BackupRetentionPeriod=7,
                MultiAZ=False,
                PubliclyAccessible=False,
                VpcSecurityGroupIds=['sg-xxxxxxxxx'],  # Reemplazar con tu Security Group
                DBSubnetGroupName='default'  # Reemplazar con tu Subnet Group
            )
            
            print(f"DB instance {db_instance_identifier} creation started")
            return db_instance_identifier
            
        except ClientError as e:
            print(f"Error creating DB instance: {e}")
            return None
    
    def wait_for_db_available(self, db_instance_identifier, timeout=600):
        """Esperar a que la instancia esté disponible"""
        print(f"Waiting for DB instance {db_instance_identifier} to be available...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = self.rds.describe_db_instances(
                    DBInstanceIdentifier=db_instance_identifier
                )
                
                status = response['DBInstances'][0]['DBInstanceStatus']
                if status == 'available':
                    endpoint = response['DBInstances'][0]['Endpoint']['Address']
                    port = response['DBInstances'][0]['Endpoint']['Port']
                    print(f"DB instance is available at {endpoint}:{port}")
                    return endpoint, port
                elif status == 'failed':
                    print("DB instance creation failed")
                    return None, None
                
                time.sleep(30)
                
            except ClientError as e:
                print(f"Error checking DB instance status: {e}")
                time.sleep(30)
        
        print("Timeout waiting for DB instance")
        return None, None
    
    def list_db_instances(self):
        """Listar instancias RDS"""
        try:
            response = self.rds.describe_db_instances()
            
            instances = []
            for instance in response['DBInstances']:
                instances.append({
                    'identifier': instance['DBInstanceIdentifier'],
                    'engine': instance['Engine'],
                    'status': instance['DBInstanceStatus'],
                    'endpoint': instance.get('Endpoint', {}).get('Address'),
                    'port': instance.get('Endpoint', {}).get('Port'),
                    'instance_class': instance['DBInstanceClass']
                })
            
            return instances
        except ClientError as e:
            print(f"Error listing DB instances: {e}")
            return []
    
    def delete_db_instance(self, db_instance_identifier, skip_final_snapshot=True):
        """Eliminar instancia RDS"""
        try:
            response = self.rds.delete_db_instance(
                DBInstanceIdentifier=db_instance_identifier,
                SkipFinalSnapshot=skip_final_snapshot
            )
            
            print(f"DB instance {db_instance_identifier} deletion started")
            return True
        except ClientError as e:
            print(f"Error deleting DB instance: {e}")
            return False
    
    def create_db_snapshot(self, db_instance_identifier, snapshot_identifier):
        """Crear snapshot de la base de datos"""
        try:
            response = self.rds.create_db_snapshot(
                DBSnapshotIdentifier=snapshot_identifier,
                DBInstanceIdentifier=db_instance_identifier
            )
            
            print(f"DB snapshot {snapshot_identifier} creation started")
            return True
        except ClientError as e:
            print(f"Error creating DB snapshot: {e}")
            return False

# Uso de RDS
rds_manager = RDSManager()

# Crear instancia RDS
db_identifier = 'python-app-db'
db_name = 'pythonapp'
master_username = 'admin'
master_password = 'SecurePassword123!'

instance_id = rds_manager.create_db_instance(
    db_identifier, db_name, master_username, master_password
)

if instance_id:
    # Esperar a que esté disponible
    endpoint, port = rds_manager.wait_for_db_available(db_identifier)
    
    if endpoint:
        print(f"Database connection string: postgresql://{master_username}:{master_password}@{endpoint}:{port}/{db_name}")

# Listar instancias
instances = rds_manager.list_db_instances()
for instance in instances:
    print(f"DB: {instance['identifier']} - {instance['status']} - {instance['endpoint']}")
```

## 4. AWS Lambda - Funciones Serverless

### Creación y Gestión de Funciones Lambda
```python
# lambda_manager.py
import boto3
import json
import zipfile
import os
from botocore.exceptions import ClientError

class LambdaManager:
    def __init__(self, region_name='us-west-2'):
        self.lambda_client = boto3.client('lambda', region_name=region_name)
        self.iam = boto3.client('iam', region_name=region_name)
    
    def create_lambda_function(self, function_name, runtime, handler, 
                              role_arn, zip_file_path, description=''):
        """Crear función Lambda"""
        try:
            with open(zip_file_path, 'rb') as zip_file:
                response = self.lambda_client.create_function(
                    FunctionName=function_name,
                    Runtime=runtime,
                    Role=role_arn,
                    Handler=handler,
                    Code={'ZipFile': zip_file.read()},
                    Description=description,
                    Timeout=30,
                    MemorySize=128
                )
            
            print(f"Lambda function {function_name} created successfully")
            return response['FunctionArn']
        except ClientError as e:
            print(f"Error creating Lambda function: {e}")
            return None
    
    def create_deployment_package(self, source_dir, output_file):
        """Crear paquete de despliegue ZIP"""
        try:
            with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(source_dir):
                    for file in files:
                        if file.endswith('.py') or file.endswith('.json'):
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, source_dir)
                            zipf.write(file_path, arcname)
            
            print(f"Deployment package created: {output_file}")
            return True
        except Exception as e:
            print(f"Error creating deployment package: {e}")
            return False
    
    def invoke_function(self, function_name, payload=None):
        """Invocar función Lambda"""
        try:
            if payload is None:
                payload = {}
            
            response = self.lambda_client.invoke(
                FunctionName=function_name,
                InvocationType='RequestResponse',
                Payload=json.dumps(payload)
            )
            
            result = json.loads(response['Payload'].read())
            return result
        except ClientError as e:
            print(f"Error invoking Lambda function: {e}")
            return None
    
    def update_function_code(self, function_name, zip_file_path):
        """Actualizar código de función Lambda"""
        try:
            with open(zip_file_path, 'rb') as zip_file:
                response = self.lambda_client.update_function_code(
                    FunctionName=function_name,
                    ZipFile=zip_file.read()
                )
            
            print(f"Lambda function {function_name} code updated")
            return True
        except ClientError as e:
            print(f"Error updating Lambda function code: {e}")
            return False
    
    def list_functions(self):
        """Listar funciones Lambda"""
        try:
            response = self.lambda_client.list_functions()
            
            functions = []
            for function in response['Functions']:
                functions.append({
                    'name': function['FunctionName'],
                    'runtime': function['Runtime'],
                    'handler': function['Handler'],
                    'description': function.get('Description', ''),
                    'arn': function['FunctionArn']
                })
            
            return functions
        except ClientError as e:
            print(f"Error listing Lambda functions: {e}")
            return []
    
    def delete_function(self, function_name):
        """Eliminar función Lambda"""
        try:
            self.lambda_client.delete_function(FunctionName=function_name)
            print(f"Lambda function {function_name} deleted")
            return True
        except ClientError as e:
            print(f"Error deleting Lambda function: {e}")
            return False

# Ejemplo de función Lambda
def create_sample_lambda_function():
    """Crear función Lambda de ejemplo"""
    
    # Código de la función Lambda
    lambda_code = '''
import json
import boto3

def lambda_handler(event, context):
    """Función Lambda de ejemplo"""
    
    # Procesar el evento
    name = event.get('name', 'World')
    message = f"Hello, {name}!"
    
    # Log del evento
    print(f"Event: {json.dumps(event)}")
    
    # Respuesta
    response = {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json'
        },
        'body': json.dumps({
            'message': message,
            'timestamp': context.get_remaining_time_in_millis()
        })
    }
    
    return response
'''
    
    # Crear directorio temporal
    os.makedirs('lambda_function', exist_ok=True)
    
    # Escribir código
    with open('lambda_function/lambda_function.py', 'w') as f:
        f.write(lambda_code)
    
    # Crear paquete de despliegue
    lambda_manager = LambdaManager()
    lambda_manager.create_deployment_package('lambda_function', 'lambda_function.zip')
    
    # Crear función (requiere rol IAM configurado)
    # function_arn = lambda_manager.create_lambda_function(
    #     'hello-world-function',
    #     'python3.9',
    #     'lambda_function.lambda_handler',
    #     'arn:aws:iam::123456789012:role/lambda-execution-role',
    #     'lambda_function.zip',
    #     'Función Lambda de ejemplo'
    # )
    
    # Limpiar archivos temporales
    import shutil
    shutil.rmtree('lambda_function')
    os.remove('lambda_function.zip')

# Uso de Lambda
lambda_manager = LambdaManager()

# Listar funciones
functions = lambda_manager.list_functions()
for function in functions:
    print(f"Function: {function['name']} - Runtime: {function['runtime']}")

# Crear función de ejemplo
create_sample_lambda_function()
```

## Ejercicios Prácticos

### Ejercicio 1: Aplicación Web en EC2
```python
# ec2_web_app.py
import boto3
import time
from botocore.exceptions import ClientError

class EC2WebApp:
    def __init__(self, region_name='us-west-2'):
        self.ec2 = boto3.client('ec2', region_name=region_name)
        self.ec2_resource = boto3.resource('ec2', region_name=region_name)
    
    def create_web_server(self, key_name, security_group_id):
        """Crear servidor web en EC2"""
        
        # User data script para configurar el servidor
        user_data = '''#!/bin/bash
yum update -y
yum install -y httpd
systemctl start httpd
systemctl enable httpd

# Crear página web simple
cat > /var/www/html/index.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <title>Python Web App</title>
</head>
<body>
    <h1>¡Hola desde AWS EC2!</h1>
    <p>Esta es una aplicación web desplegada con Python y boto3.</p>
</body>
</html>
EOF
'''
        
        try:
            # Crear instancia
            response = self.ec2.run_instances(
                ImageId='ami-0c02fb55956c7d316',  # Amazon Linux 2 AMI
                InstanceType='t2.micro',
                KeyName=key_name,
                SecurityGroupIds=[security_group_id],
                UserData=user_data,
                MinCount=1,
                MaxCount=1,
                TagSpecifications=[
                    {
                        'ResourceType': 'instance',
                        'Tags': [
                            {'Key': 'Name', 'Value': 'Python-Web-App'},
                            {'Key': 'Environment', 'Value': 'Production'}
                        ]
                    }
                ]
            )
            
            instance_id = response['Instances'][0]['InstanceId']
            print(f"Web server instance created: {instance_id}")
            
            # Esperar a que esté ejecutándose
            waiter = self.ec2.get_waiter('instance_running')
            waiter.wait(InstanceIds=[instance_id])
            
            # Obtener IP pública
            response = self.ec2.describe_instances(InstanceIds=[instance_id])
            public_ip = response['Reservations'][0]['Instances'][0]['PublicIpAddress']
            
            print(f"Web server is running at: http://{public_ip}")
            return instance_id, public_ip
            
        except ClientError as e:
            print(f"Error creating web server: {e}")
            return None, None
    
    def create_security_group(self, group_name, description):
        """Crear security group para web server"""
        try:
            response = self.ec2.create_security_group(
                GroupName=group_name,
                Description=description
            )
            
            security_group_id = response['GroupId']
            
            # Agregar reglas para HTTP y SSH
            self.ec2.authorize_security_group_ingress(
                GroupId=security_group_id,
                IpPermissions=[
                    {
                        'IpProtocol': 'tcp',
                        'FromPort': 80,
                        'ToPort': 80,
                        'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                    },
                    {
                        'IpProtocol': 'tcp',
                        'FromPort': 22,
                        'ToPort': 22,
                        'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                    }
                ]
            )
            
            print(f"Security group created: {security_group_id}")
            return security_group_id
            
        except ClientError as e:
            print(f"Error creating security group: {e}")
            return None

# Uso de la aplicación web
web_app = EC2WebApp()

# Crear security group
sg_id = web_app.create_security_group('web-server-sg', 'Security group for web server')

if sg_id:
    # Crear servidor web
    instance_id, public_ip = web_app.create_web_server('my-key-pair', sg_id)
    
    if instance_id:
        print(f"Web application deployed successfully!")
        print(f"Instance ID: {instance_id}")
        print(f"Public IP: {public_ip}")
        print(f"Access your web app at: http://{public_ip}")
```

### Ejercicio 2: Backup Automático a S3
```python
# s3_backup_manager.py
import boto3
import os
import zipfile
from datetime import datetime
from botocore.exceptions import ClientError

class S3BackupManager:
    def __init__(self, region_name='us-west-2'):
        self.s3 = boto3.client('s3', region_name=region_name)
    
    def create_backup(self, source_path, bucket_name, backup_prefix='backups'):
        """Crear backup de directorio y subirlo a S3"""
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
            
            # Subir a S3
            s3_key = f"{backup_prefix}/{backup_filename}"
            self.s3.upload_file(zip_path, bucket_name, s3_key)
            
            # Limpiar archivo temporal
            os.remove(zip_path)
            
            print(f"Backup created: s3://{bucket_name}/{s3_key}")
            return s3_key
            
        except Exception as e:
            print(f"Error creating backup: {e}")
            return None
    
    def list_backups(self, bucket_name, backup_prefix='backups'):
        """Listar backups disponibles"""
        try:
            response = self.s3.list_objects_v2(
                Bucket=bucket_name,
                Prefix=backup_prefix
            )
            
            backups = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    backups.append({
                        'key': obj['Key'],
                        'size': obj['Size'],
                        'last_modified': obj['LastModified']
                    })
            
            return sorted(backups, key=lambda x: x['last_modified'], reverse=True)
            
        except ClientError as e:
            print(f"Error listing backups: {e}")
            return []
    
    def restore_backup(self, bucket_name, backup_key, restore_path):
        """Restaurar backup desde S3"""
        try:
            # Descargar backup
            zip_path = f"/tmp/{os.path.basename(backup_key)}"
            self.s3.download_file(bucket_name, backup_key, zip_path)
            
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
    
    def cleanup_old_backups(self, bucket_name, backup_prefix='backups', keep_days=30):
        """Limpiar backups antiguos"""
        try:
            from datetime import timedelta
            
            cutoff_date = datetime.now() - timedelta(days=keep_days)
            backups = self.list_backups(bucket_name, backup_prefix)
            
            deleted_count = 0
            for backup in backups:
                if backup['last_modified'].replace(tzinfo=None) < cutoff_date:
                    self.s3.delete_object(Bucket=bucket_name, Key=backup['key'])
                    print(f"Deleted old backup: {backup['key']}")
                    deleted_count += 1
            
            print(f"Cleaned up {deleted_count} old backups")
            return deleted_count
            
        except Exception as e:
            print(f"Error cleaning up backups: {e}")
            return 0

# Uso del backup manager
backup_manager = S3BackupManager()

# Crear backup
backup_key = backup_manager.create_backup('/path/to/your/app', 'my-backup-bucket')

# Listar backups
backups = backup_manager.list_backups('my-backup-bucket')
for backup in backups[:5]:  # Mostrar los 5 más recientes
    print(f"Backup: {backup['key']} - Size: {backup['size']} bytes - Date: {backup['last_modified']}")

# Restaurar backup
if backups:
    latest_backup = backups[0]
    backup_manager.restore_backup('my-backup-bucket', latest_backup['key'], '/path/to/restore')

# Limpiar backups antiguos
backup_manager.cleanup_old_backups('my-backup-bucket', keep_days=7)
```

## Resumen de la Clase

En esta primera parte de la clase hemos cubierto los fundamentos de AWS Cloud Computing:

### Conceptos Clave:
1. **AWS SDK (boto3)**: Configuración y uso básico
2. **Amazon EC2**: Gestión de instancias virtuales
3. **Amazon S3**: Almacenamiento de objetos
4. **Amazon RDS**: Bases de datos relacionales
5. **AWS Lambda**: Funciones serverless

### Habilidades Desarrolladas:
- Configurar y usar boto3 para AWS
- Gestionar instancias EC2
- Trabajar con buckets y objetos en S3
- Crear y gestionar instancias RDS
- Desarrollar funciones Lambda
- Implementar aplicaciones web en la nube
- Crear sistemas de backup automático

### Próximos Pasos:
En la siguiente parte exploraremos Google Cloud Platform y Azure.

---

**Navegación:**
- [← Clase 7: Microservicios](clase_7_microservicios.md)
- [Clase 8.2: Google Cloud Platform →](clase_8_2_google_cloud.md)
- [← Volver al README del Módulo 5](README.md)
