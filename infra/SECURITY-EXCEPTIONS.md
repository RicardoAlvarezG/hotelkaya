# Excepciones de seguridad de HotelKaya

## 1. Propósito

Este documento registra las excepciones de seguridad
declaradas en Terraform y evaluadas mediante Checkov.

Las excepciones corresponden al alcance académico del
proyecto, la optimización de costos y el despliegue
temporal de infraestructura en AWS.

No representan una aprobación para utilizar esta
infraestructura en producción real.

## 2. Resultados de validación

Herramienta: Checkov 3.4.15

| Ambiente | Aprobadas | Fallidas | Omitidas |
| --- | ---: | ---: | ---: |
| Bootstrap | 30 | 0 | 10 |
| DEV | 99 | 0 | 26 |
| QA | 99 | 0 | 26 |
| PROD | 99 | 0 | 26 |

Las comprobaciones omitidas no equivalen a
comprobaciones aprobadas.

También se verificaron correctamente el formato de
Terraform, Terraform Validate y TFLint recursivo.

## 3. Excepciones de Bootstrap

| Regla | Justificación |
| --- | --- |
| CKV_AWS_136 | ECR utiliza cifrado AES256 sin una clave KMS personalizada. |
| CKV_AWS_145 | Los buckets S3 utilizan cifrado SSE-S3 con AES256. |
| CKV_AWS_144 | La arquitectura académica utiliza una sola región, sin replicación regional. |
| CKV_AWS_18 | El registro de accesos de S3 queda fuera del alcance académico. |
| CKV2_AWS_62 | Los buckets de estado y transferencia no requieren notificaciones de eventos. |
| CKV_AWS_21 | El bucket de transferencia temporal no conserva versiones antiguas. El bucket de estado mantiene versionado. |

## 4. Módulo Compute

| Regla | Justificación |
| --- | --- |
| CKV_AWS_338 | Retención de registros durante siete días. |
| CKV_AWS_158 | CloudWatch utiliza su cifrado predeterminado, sin clave KMS personalizada. |
| CKV_AWS_126 | Se utiliza monitoreo básico de EC2 para la demostración. |
| CKV_AWS_88 | La instancia utiliza IPv4 pública para conectividad saliente, sin reglas de acceso entrante. La administración se realiza mediante SSM. |

## 5. Módulo Database

| Regla | Justificación |
| --- | --- |
| CKV_AWS_338 | Retención de registros durante siete días. |
| CKV_AWS_158 | Cifrado predeterminado de CloudWatch. |
| CKV_AWS_157 | RDS utiliza Single-AZ para reducir costos. No proporciona alta disponibilidad Multi-AZ. |
| CKV_AWS_161 | Se utiliza autenticación mediante contraseña administrada por Secrets Manager, en lugar de autenticación IAM de base de datos. |
| CKV_AWS_293 | La protección contra eliminación está desactivada para permitir la destrucción controlada al finalizar la demostración. |
| CKV_AWS_353 | Performance Insights no está habilitado; se utilizan métricas y alarmas de CloudWatch. |
| CKV_AWS_118 | Se utiliza monitoreo básico de RDS. |

Controles adicionales:

- Almacenamiento cifrado.
- Base de datos sin acceso público.
- Acceso restringido mediante Security Groups.
- Credenciales administradas por Secrets Manager.
- Conexiones protegidas mediante TLS.
- Uso exclusivo de datos sintéticos durante las pruebas.

## 6. Módulo Network

| Regla | Justificación |
| --- | --- |
| CKV2_AWS_11 | VPC Flow Logs se configura mediante el módulo Observability. |
| CKV2_AWS_5 | Los Security Groups se asocian mediante los módulos Compute y Database. |

Las referencias entre módulos fueron verificadas
estáticamente en DEV, QA y PROD. Las asociaciones
reales deberán comprobarse durante el despliegue.

## 7. Módulo Notifications

| Regla | Justificación |
| --- | --- |
| CKV_AWS_338 | Retención de registros durante siete días. |
| CKV_AWS_158 | Cifrado predeterminado de CloudWatch. |
| CKV_AWS_173 | Las variables de Lambda utilizan cifrado predeterminado y no almacenan secretos. |
| CKV_AWS_272 | La firma de código mediante AWS Signer queda fuera del alcance académico. |
| CKV_AWS_117 | Lambda publica notificaciones en SNS y no necesita acceder a la VPC. |
| CKV_AWS_50 | Se utilizan registros y métricas de CloudWatch en lugar de trazabilidad con X-Ray. |
| CKV_AWS_115 | No se configura concurrencia reservada debido a la cuota registrada de la cuenta AWS. |

El tema SNS de reservas utiliza cifrado mediante
la clave administrada alias/aws/sns.

La política IAM de Lambda restringe la publicación
al tema correspondiente y limita el uso de KMS
mediante condiciones de servicio y contexto.

## 8. Módulo Observability

| Regla | Justificación |
| --- | --- |
| CKV_AWS_338 | Retención temporal de registros durante siete días. |
| CKV_AWS_158 | Cifrado predeterminado de CloudWatch. |
| CKV_AWS_26 | El tema SNS operativo no utiliza cifrado en reposo. Solo transmite alertas técnicas sin información sensible. |

Para cifrar el tema operativo y conservar la
integración con CloudWatch se requiere una clave
KMS administrada por el cliente y su correspondiente
política de permisos.

Este control deberá incorporarse antes de utilizar
la infraestructura en producción real.

## 9. Riesgos residuales y restricciones

- No se garantiza disponibilidad ante fallos de una
  zona de disponibilidad o región.
- La retención de registros es limitada.
- No se utilizan datos personales reales.
- La base de datos puede eliminarse sin una copia
  final, debido al alcance temporal de las pruebas.
- Las notificaciones operativas no tienen cifrado
  en reposo.
- Los resultados estáticos no garantizan el
  funcionamiento ni la seguridad del despliegue real.
- El ambiente denominado PROD corresponde a una
  demostración académica, no a producción comercial.

## 10. Verificación durante el despliegue

Antes de dar por concluido el proyecto se deberá:

- Verificar las asociaciones de red y Security Groups.
- Comprobar las conexiones mediante SSM y TLS.
- Validar el funcionamiento de Lambda y SNS.
- Comprobar los registros, alarmas y VPC Flow Logs.
- Revisar los costos generados.
- Destruir ordenadamente los recursos de laboratorio.

Todas las excepciones deberán reevaluarse si cambia
el alcance del proyecto o se utilizan datos reales.

## 11. Referencias

- Checkov: https://www.checkov.io/
- Documentación de AWS: https://docs.aws.amazon.com/

Fecha de revisión: 18/12/2026.