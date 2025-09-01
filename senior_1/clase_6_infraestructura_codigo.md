# Clase 6: Infraestructura como Código

## Objetivos de la Clase
- Implementar Terraform para infraestructura
- Crear playbooks de Ansible
- Implementar Kubernetes Operators
- Diseñar GitOps con ArgoCD
- Crear infraestructura declarativa

## 1. Terraform Implementation

### Terraform Configuration
```hcl
# infrastructure/terraform/main.tf
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 4.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# VPC Configuration
resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "${var.project_name}-vpc"
    Environment = var.environment
  }
}

# Subnets
resource "aws_subnet" "public" {
  count             = length(var.public_subnets)
  vpc_id            = aws_vpc.main.id
  cidr_block        = var.public_subnets[count.index]
  availability_zone = var.availability_zones[count.index]

  tags = {
    Name = "${var.project_name}-public-${count.index + 1}"
    Environment = var.environment
  }
}

resource "aws_subnet" "private" {
  count             = length(var.private_subnets)
  vpc_id            = aws_vpc.main.id
  cidr_block        = var.private_subnets[count.index]
  availability_zone = var.availability_zones[count.index]

  tags = {
    Name = "${var.project_name}-private-${count.index + 1}"
    Environment = var.environment
  }
}

# EKS Cluster
resource "aws_eks_cluster" "main" {
  name     = "${var.project_name}-cluster"
  role_arn = aws_iam_role.eks_cluster.arn
  version  = var.kubernetes_version

  vpc_config {
    subnet_ids              = aws_subnet.private[*].id
    endpoint_private_access = true
    endpoint_public_access  = true
  }

  depends_on = [
    aws_iam_role_policy_attachment.eks_cluster_policy
  ]

  tags = {
    Name = "${var.project_name}-cluster"
    Environment = var.environment
  }
}

# EKS Node Group
resource "aws_eks_node_group" "main" {
  cluster_name    = aws_eks_cluster.main.name
  node_group_name = "${var.project_name}-node-group"
  node_role_arn   = aws_iam_role.eks_nodes.arn
  subnet_ids      = aws_subnet.private[*].id
  instance_types  = var.node_instance_types

  scaling_config {
    desired_size = var.node_desired_size
    max_size     = var.node_max_size
    min_size     = var.node_min_size
  }

  depends_on = [
    aws_iam_role_policy_attachment.eks_worker_node_policy,
    aws_iam_role_policy_attachment.eks_cni_policy,
    aws_iam_role_policy_attachment.ec2_container_registry_read_only
  ]

  tags = {
    Name = "${var.project_name}-node-group"
    Environment = var.environment
  }
}

# RDS Database
resource "aws_db_instance" "main" {
  identifier           = "${var.project_name}-db"
  engine               = "postgres"
  engine_version       = "13.7"
  instance_class       = var.db_instance_class
  allocated_storage    = var.db_allocated_storage
  storage_type         = "gp2"
  storage_encrypted    = true
  username             = var.db_username
  password             = var.db_password
  skip_final_snapshot  = true
  db_subnet_group_name = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]

  tags = {
    Name = "${var.project_name}-database"
    Environment = var.environment
  }
}

# Security Groups
resource "aws_security_group" "eks" {
  name_prefix = "${var.project_name}-eks-"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-eks-sg"
    Environment = var.environment
  }
}

resource "aws_security_group" "rds" {
  name_prefix = "${var.project_name}-rds-"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.eks.id]
  }

  tags = {
    Name = "${var.project_name}-rds-sg"
    Environment = var.environment
  }
}
```

## 2. Ansible Playbooks

### Ansible Configuration
```yaml
# infrastructure/ansible/playbooks/main.yml
---
- name: Configure Application Servers
  hosts: app_servers
  become: yes
  vars:
    app_name: "python-app"
    app_port: 8000
    python_version: "3.9"
    
  tasks:
    - name: Update package cache
      apt:
        update_cache: yes
        cache_valid_time: 3600
      
    - name: Install required packages
      apt:
        name:
          - python{{ python_version }}
          - python{{ python_version }}-pip
          - python{{ python_version }}-venv
          - nginx
          - supervisor
          - git
        state: present
        
    - name: Create application directory
      file:
        path: /opt/{{ app_name }}
        state: directory
        owner: www-data
        group: www-data
        mode: '0755'
        
    - name: Clone application repository
      git:
        repo: "{{ git_repository }}"
        dest: /opt/{{ app_name }}
        version: "{{ git_branch }}"
        
    - name: Create Python virtual environment
      command: python{{ python_version }} -m venv /opt/{{ app_name }}/venv
      args:
        creates: /opt/{{ app_name }}/venv
        
    - name: Install Python dependencies
      pip:
        requirements: /opt/{{ app_name }}/requirements.txt
        virtualenv: /opt/{{ app_name }}/venv
        
    - name: Configure Nginx
      template:
        src: nginx.conf.j2
        dest: /etc/nginx/sites-available/{{ app_name }}
        owner: root
        group: root
        mode: '0644'
      notify: restart nginx
      
    - name: Enable Nginx site
      file:
        src: /etc/nginx/sites-available/{{ app_name }}
        dest: /etc/nginx/sites-enabled/{{ app_name }}
        state: link
      notify: restart nginx
      
    - name: Configure Supervisor
      template:
        src: supervisor.conf.j2
        dest: /etc/supervisor/conf.d/{{ app_name }}.conf
        owner: root
        group: root
        mode: '0644'
      notify: restart supervisor
      
    - name: Start application
      supervisorctl:
        name: "{{ app_name }}"
        state: present
        config_file: /etc/supervisor/supervisord.conf

- name: Configure Database Servers
  hosts: db_servers
  become: yes
  vars:
    db_name: "app_database"
    db_user: "app_user"
    
  tasks:
    - name: Install PostgreSQL
      apt:
        name:
          - postgresql
          - postgresql-contrib
          - python3-psycopg2
        state: present
        
    - name: Start PostgreSQL service
      service:
        name: postgresql
        state: started
        enabled: yes
        
    - name: Create database
      postgresql_db:
        name: "{{ db_name }}"
        state: present
        
    - name: Create database user
      postgresql_user:
        db: "{{ db_name }}"
        name: "{{ db_user }}"
        password: "{{ db_password }}"
        priv: "ALL"
        state: present
        
    - name: Configure PostgreSQL
      template:
        src: postgresql.conf.j2
        dest: /etc/postgresql/13/main/postgresql.conf
        owner: postgres
        group: postgres
        mode: '0644'
      notify: restart postgresql

- name: Configure Load Balancer
  hosts: lb_servers
  become: yes
  vars:
    app_name: "python-app"
    
  tasks:
    - name: Install HAProxy
      apt:
        name: haproxy
        state: present
        
    - name: Configure HAProxy
      template:
        src: haproxy.cfg.j2
        dest: /etc/haproxy/haproxy.cfg
        owner: root
        group: root
        mode: '0644'
      notify: restart haproxy
```

## 3. Kubernetes Operators

### Custom Resource Definition
```yaml
# infrastructure/kubernetes/crds/application.yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: applications.example.com
spec:
  group: example.com
  names:
    kind: Application
    listKind: ApplicationList
    plural: applications
    singular: application
  scope: Namespaced
  versions:
  - name: v1
    served: true
    storage: true
    schema:
      openAPIV3Schema:
        type: object
        properties:
          spec:
            type: object
            properties:
              name:
                type: string
              image:
                type: string
              replicas:
                type: integer
                minimum: 1
              port:
                type: integer
              environment:
                type: array
                items:
                  type: object
                  properties:
                    name:
                      type: string
                    value:
                      type: string
            required:
            - name
            - image
            - port
```

### Python Operator
```python
# infrastructure/kubernetes/operators/application_operator.py
from kubernetes import client, config, watch
from kubernetes.client.rest import ApiException
import logging
import time

class ApplicationOperator:
    def __init__(self):
        config.load_incluster_config()
        self.v1 = client.CoreV1Api()
        self.apps_v1 = client.AppsV1Api()
        self.extensions_v1 = client.ExtensionsV1beta1Api()
        self.logger = logging.getLogger(__name__)
    
    def create_deployment(self, name, namespace, spec):
        """Crear deployment para la aplicación"""
        deployment = client.V1Deployment(
            metadata=client.V1ObjectMeta(name=name),
            spec=client.V1DeploymentSpec(
                replicas=spec.get('replicas', 1),
                selector=client.V1LabelSelector(
                    match_labels={"app": name}
                ),
                template=client.V1PodTemplateSpec(
                    metadata=client.V1ObjectMeta(
                        labels={"app": name}
                    ),
                    spec=client.V1PodSpec(
                        containers=[
                            client.V1Container(
                                name=name,
                                image=spec['image'],
                                ports=[
                                    client.V1ContainerPort(
                                        container_port=spec['port']
                                    )
                                ],
                                env=self._create_env_vars(spec.get('environment', []))
                            )
                        ]
                    )
                )
            )
        )
        
        try:
            self.apps_v1.create_namespaced_deployment(
                namespace=namespace,
                body=deployment
            )
            self.logger.info(f"Created deployment {name} in namespace {namespace}")
        except ApiException as e:
            self.logger.error(f"Error creating deployment: {e}")
    
    def create_service(self, name, namespace, spec):
        """Crear service para la aplicación"""
        service = client.V1Service(
            metadata=client.V1ObjectMeta(name=name),
            spec=client.V1ServiceSpec(
                selector={"app": name},
                ports=[
                    client.V1ServicePort(
                        port=spec['port'],
                        target_port=spec['port']
                    )
                ],
                type="ClusterIP"
            )
        )
        
        try:
            self.v1.create_namespaced_service(
                namespace=namespace,
                body=service
            )
            self.logger.info(f"Created service {name} in namespace {namespace}")
        except ApiException as e:
            self.logger.error(f"Error creating service: {e}")
    
    def create_ingress(self, name, namespace, spec):
        """Crear ingress para la aplicación"""
        ingress = client.ExtensionsV1beta1Ingress(
            metadata=client.V1ObjectMeta(
                name=name,
                annotations={
                    "kubernetes.io/ingress.class": "nginx"
                }
            ),
            spec=client.ExtensionsV1beta1IngressSpec(
                rules=[
                    client.ExtensionsV1beta1IngressRule(
                        host=f"{name}.example.com",
                        http=client.ExtensionsV1beta1HTTPIngressRuleValue(
                            paths=[
                                client.ExtensionsV1beta1HTTPIngressPath(
                                    path="/",
                                    backend=client.ExtensionsV1beta1IngressBackend(
                                        service_name=name,
                                        service_port=spec['port']
                                    )
                                )
                            ]
                        )
                    )
                ]
            )
        )
        
        try:
            self.extensions_v1.create_namespaced_ingress(
                namespace=namespace,
                body=ingress
            )
            self.logger.info(f"Created ingress {name} in namespace {namespace}")
        except ApiException as e:
            self.logger.error(f"Error creating ingress: {e}")
    
    def _create_env_vars(self, env_list):
        """Crear variables de entorno"""
        env_vars = []
        for env in env_list:
            env_vars.append(
                client.V1EnvVar(
                    name=env['name'],
                    value=env['value']
                )
            )
        return env_vars
    
    def watch_applications(self):
        """Observar cambios en recursos Application"""
        custom_objects_api = client.CustomObjectsApi()
        
        while True:
            try:
                w = watch.Watch()
                for event in w.stream(
                    custom_objects_api.list_namespaced_custom_object,
                    group="example.com",
                    version="v1",
                    namespace="default",
                    plural="applications"
                ):
                    obj = event['object']
                    event_type = event['type']
                    name = obj['metadata']['name']
                    namespace = obj['metadata']['namespace']
                    spec = obj['spec']
                    
                    self.logger.info(f"Event {event_type} for application {name}")
                    
                    if event_type == 'ADDED':
                        self.create_deployment(name, namespace, spec)
                        self.create_service(name, namespace, spec)
                        self.create_ingress(name, namespace, spec)
                    elif event_type == 'MODIFIED':
                        # Actualizar recursos existentes
                        pass
                    elif event_type == 'DELETED':
                        # Eliminar recursos
                        pass
                        
            except Exception as e:
                self.logger.error(f"Error watching applications: {e}")
                time.sleep(5)

if __name__ == "__main__":
    operator = ApplicationOperator()
    operator.watch_applications()
```

## 4. GitOps con ArgoCD

### ArgoCD Application
```yaml
# infrastructure/gitops/argocd/application.yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: python-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/your-org/python-app
    targetRevision: HEAD
    path: k8s
  destination:
    server: https://kubernetes.default.svc
    namespace: production
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
    - CreateNamespace=true
    - PrunePropagationPolicy=foreground
    - PruneLast=true
  revisionHistoryLimit: 10
```

### Kubernetes Manifests
```yaml
# infrastructure/gitops/manifests/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: python-app
  namespace: production
  labels:
    app: python-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: python-app
  template:
    metadata:
      labels:
        app: python-app
    spec:
      containers:
      - name: python-app
        image: your-registry/python-app:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: redis-url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: python-app-service
  namespace: production
spec:
  selector:
    app: python-app
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: python-app-ingress
  namespace: production
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - app.example.com
    secretName: app-tls
  rules:
  - host: app.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: python-app-service
            port:
              number: 80
```

## 5. Ejercicios Prácticos

### Ejercicio 1: Terraform Infrastructure
```hcl
# ejercicio_terraform/main.tf
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 4.0"
    }
  }
}

provider "aws" {
  region = "us-west-2"
}

# Variables
variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "python-app"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}

# VPC
resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
  
  tags = {
    Name = "${var.project_name}-vpc"
    Environment = var.environment
  }
}

# Internet Gateway
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
  
  tags = {
    Name = "${var.project_name}-igw"
  }
}

# Public Subnet
resource "aws_subnet" "public" {
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.1.0/24"
  availability_zone = "us-west-2a"
  
  tags = {
    Name = "${var.project_name}-public"
  }
}

# Route Table
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
  
  tags = {
    Name = "${var.project_name}-public-rt"
  }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

# Security Group
resource "aws_security_group" "app" {
  name_prefix = "${var.project_name}-app-"
  vpc_id      = aws_vpc.main.id
  
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  tags = {
    Name = "${var.project_name}-app-sg"
  }
}

# EC2 Instance
resource "aws_instance" "app" {
  ami           = "ami-0c02fb55956c7d316"
  instance_type = "t3.micro"
  subnet_id     = aws_subnet.public.id
  
  vpc_security_group_ids = [aws_security_group.app.id]
  key_name               = "your-key-pair"
  
  user_data = <<-EOF
              #!/bin/bash
              yum update -y
              yum install -y python3 python3-pip git
              pip3 install flask gunicorn
              git clone https://github.com/your-org/python-app.git
              cd python-app
              python3 app.py
              EOF
  
  tags = {
    Name = "${var.project_name}-instance"
    Environment = var.environment
  }
}

# Outputs
output "instance_public_ip" {
  value = aws_instance.app.public_ip
}

output "vpc_id" {
  value = aws_vpc.main.id
}
```

### Ejercicio 2: Ansible Playbook
```yaml
# ejercicio_ansible/playbook.yml
---
- name: Deploy Python Application
  hosts: all
  become: yes
  vars:
    app_name: "python-app"
    app_port: 8000
    git_repo: "https://github.com/your-org/python-app.git"
    
  tasks:
    - name: Update system packages
      apt:
        update_cache: yes
        upgrade: yes
        
    - name: Install required packages
      apt:
        name:
          - python3
          - python3-pip
          - python3-venv
          - nginx
          - git
          - supervisor
        state: present
        
    - name: Create application user
      user:
        name: "{{ app_name }}"
        system: yes
        shell: /bin/bash
        home: "/opt/{{ app_name }}"
        
    - name: Create application directory
      file:
        path: "/opt/{{ app_name }}"
        state: directory
        owner: "{{ app_name }}"
        group: "{{ app_name }}"
        mode: '0755'
        
    - name: Clone application repository
      git:
        repo: "{{ git_repo }}"
        dest: "/opt/{{ app_name }}"
        version: main
        accept_hostkey: yes
        
    - name: Create virtual environment
      command: python3 -m venv /opt/{{ app_name }}/venv
      args:
        creates: /opt/{{ app_name }}/venv
        
    - name: Install Python dependencies
      pip:
        requirements: /opt/{{ app_name }}/requirements.txt
        virtualenv: /opt/{{ app_name }}/venv
        virtualenv_command: python3 -m venv
        
    - name: Configure Nginx
      template:
        src: nginx.conf.j2
        dest: /etc/nginx/sites-available/{{ app_name }}
        owner: root
        group: root
        mode: '0644'
      notify: restart nginx
      
    - name: Enable Nginx site
      file:
        src: /etc/nginx/sites-available/{{ app_name }}
        dest: /etc/nginx/sites-enabled/{{ app_name }}
        state: link
      notify: restart nginx
      
    - name: Configure Supervisor
      template:
        src: supervisor.conf.j2
        dest: /etc/supervisor/conf.d/{{ app_name }}.conf
        owner: root
        group: root
        mode: '0644'
      notify: restart supervisor
      
    - name: Start application
      supervisorctl:
        name: "{{ app_name }}"
        state: present
        config_file: /etc/supervisor/supervisord.conf
        
  handlers:
    - name: restart nginx
      service:
        name: nginx
        state: restarted
        
    - name: restart supervisor
      service:
        name: supervisor
        state: restarted
```

## Resumen de la Clase

En esta clase hemos cubierto Infraestructura como Código:

### Conceptos Clave:
1. **Terraform**: Infraestructura declarativa en la nube
2. **Ansible**: Automatización de configuración
3. **Kubernetes Operators**: Extensión de Kubernetes
4. **GitOps**: Gestión de infraestructura con Git
5. **ArgoCD**: Implementación continua con GitOps

### Habilidades Desarrolladas:
- Implementar infraestructura con Terraform
- Crear playbooks de Ansible
- Desarrollar Kubernetes Operators
- Configurar GitOps con ArgoCD
- Automatizar despliegues de infraestructura

### Próximos Pasos:
En la siguiente clase exploraremos Monitoreo y Observabilidad.

---

**Navegación:**
- [← Clase 5: Procesamiento de Datos en Tiempo Real](clase_5_procesamiento_tiempo_real.md)
- [Clase 7: Monitoreo y Observabilidad →](clase_7_monitoreo_observabilidad.md)
