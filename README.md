# HotelKaya

Sistema web de reservas hoteleras desarrollado como
proyecto académico del curso de Infraestructura como
Código.

## Objetivo

Diseñar, automatizar y desplegar una infraestructura
en AWS mediante herramientas de Infraestructura como
Código, gestión de configuraciones, contenedores e
integración y entrega continua.

## Tecnologías

- Python y Flask
- PostgreSQL
- Gunicorn
- Docker y Docker Compose
- Terraform
- Ansible
- Checkov
- TFLint
- Git y GitHub Actions
- Amazon Web Services (AWS)

## Servicios de AWS

| Servicio | Función |
| --- | --- |
| Amazon VPC | Aislamiento y organización de la red. |
| Amazon EC2 | Ejecución de la aplicación. |
| Amazon RDS | Base de datos PostgreSQL. |
| Amazon ECR | Almacenamiento de imágenes Docker. |
| Amazon S3 | Estado de Terraform y transferencias temporales. |
| AWS IAM | Administración de permisos. |
| AWS Secrets Manager | Gestión de credenciales. |
| AWS Systems Manager | Acceso y administración de EC2. |
| AWS Lambda | Procesamiento de notificaciones. |
| Amazon SNS | Envío de notificaciones y alertas. |
| Amazon SQS | Registro de notificaciones fallidas mediante DLQ. |
| Amazon CloudWatch | Monitoreo, registros y alarmas. |

## Ambientes

La infraestructura utiliza módulos reutilizables
de Terraform para tres ambientes independientes.

| Ambiente | Propósito | CIDR |
| --- | --- | --- |
| DEV | Desarrollo | 10.10.0.0/16 |
| QA | Pruebas | 10.20.0.0/16 |
| PROD | Producción académica | 10.30.0.0/16 |

## Módulos de Terraform

| Módulo | Responsabilidad |
| --- | --- |
| Network | VPC, subredes, rutas y Security Groups. |
| Compute | Instancias EC2 y permisos asociados. |
| Database | PostgreSQL mediante Amazon RDS. |
| Notifications | Lambda, SNS y SQS. |
| Observability | CloudWatch, alarmas y VPC Flow Logs. |

El directorio bootstrap contiene los recursos
compartidos necesarios para gestionar el estado de
Terraform y almacenar imágenes Docker.

## Arquitectura

La aplicación se ejecutará mediante contenedores
Docker en Amazon EC2.

La base de datos PostgreSQL se ubicará en subredes
privadas de Amazon RDS.

El acceso a la aplicación y la administración de la
instancia se realizarán mediante AWS Systems Manager,
sin habilitar acceso SSH público.

## Validaciones

| Herramienta | Resultado |
| --- | --- |
| Terraform Format | Correcto |
| Terraform Validate | Correcto |
| TFLint | Sin incidencias reportadas |
| Checkov | Sin comprobaciones fallidas |
| Pytest | 15 pruebas unitarias aprobadas |

## Notificaciones de reservas

Después de confirmar una reserva en PostgreSQL,
la aplicación solicita una invocación asíncrona
de AWS Lambda mediante Boto3.

Lambda publica la notificación en Amazon SNS.

Las notificaciones se habilitan mediante la variable
NOTIFICATION_FUNCTION_NAME.

En el entorno local permanecen desactivadas para
evitar llamadas a AWS.

Los errores de comunicación con AWS no invalidan
una reserva previamente guardada.

El mecanismo no garantiza la entrega de todas las
notificaciones si falla la solicitud inicial a Lambda.

La entrega real mediante SNS queda pendiente de
verificación durante el despliegue en AWS.

## Seguridad

Las excepciones de seguridad identificadas mediante
Checkov se encuentran documentadas en:

[Excepciones de seguridad](infra/SECURITY-EXCEPTIONS.md)

La infraestructura está diseñada para una demostración
académica temporal utilizando datos sintéticos.

## Automatizacion con Ansible

Ansible permite configurar las instancias EC2 y automatizar
el despliegue de HotelKaya en los ambientes DEV, QA y PROD.

### Caracteristicas

- Ejecucion de Ansible mediante Docker.
- Conexion a EC2 mediante AWS Systems Manager, sin SSH.
- Inventario generado a partir de los outputs de Terraform.
- Instalacion y configuracion de Docker en Ubuntu.
- Descarga de imagenes desde Amazon ECR mediante digest.
- Obtencion de credenciales desde AWS Secrets Manager.
- Conexion cifrada a PostgreSQL con validacion de certificados.
- Inicializacion del esquema de base de datos.
- Administracion del contenedor mediante systemd.
- Envio de registros a Amazon CloudWatch.
- Verificacion del endpoint de salud de la aplicacion.

### Estructura

- `ansible/inventory/`: generacion de inventarios.
- `ansible/playbooks/`: procedimientos de despliegue.
- `ansible/roles/server/`: configuracion del servidor.
- `ansible/roles/deployment/`: despliegue de la aplicacion.
- `ansible/tests/`: pruebas automatizadas.

### Validaciones locales

Se verificaron la construccion de la imagen de Ansible,
la sintaxis del playbook, la generacion de inventarios,
las plantillas de configuracion y las 10 pruebas unitarias.

Las pruebas se ejecutaron sin conexion a AWS.

### Consideraciones de seguridad

Las credenciales de PostgreSQL se recuperan directamente
desde la instancia EC2 y no se almacenan en Git.

Para esta demostracion academica se utilizan las credenciales
administradas de RDS. En un ambiente productivo se recomienda
un usuario de base de datos con privilegios limitados.

La validacion integral del despliegue queda pendiente
hasta el aprovisionamiento de la infraestructura en AWS.

## Estado del proyecto

- [x] Desarrollo de la aplicación web.
- [x] Configuración de PostgreSQL local.
- [x] Contenedorización con Docker.
- [x] Terraform Bootstrap.
- [x] Desarrollo de módulos Terraform.
- [x] Configuración de ambientes DEV, QA y PROD.
- [x] Validaciones estáticas de infraestructura.
- [x] Integración de notificaciones con la aplicación y pruebas simuladas.
- [ ] Automatización mediante Ansible.
- [ ] Implementación de CI/CD con GitHub Actions.
- [ ] Estimación de costos.
- [ ] Despliegue y pruebas en AWS.
- [ ] Destrucción controlada de recursos.

## Autor

Ricardo Alvarez

Ingeniería de Sistemas - UPAO

Curso de Infraestructura como Código.