output "vpc_id" {
  description = "Identificador de la VPC"
  value       = module.network.vpc_id
}

output "public_subnet_id" {
  description = "Subred publica del ambiente"
  value       = module.network.public_subnet_id
}

output "database_subnet_ids" {
  description = "Subredes privadas de la base de datos"
  value       = module.network.database_subnet_ids
}

output "instance_id" {
  description = "Identificador EC2 para Session Manager"
  value       = module.compute.instance_id
}

output "db_host" {
  description = "Servidor PostgreSQL"
  value       = module.database.address
}

output "db_port" {
  description = "Puerto PostgreSQL"
  value       = module.database.port
}

output "db_name" {
  description = "Base de datos"
  value       = module.database.database_name
}

output "db_secret_arn" {
  description = "Referencia al secreto de PostgreSQL"
  value       = module.database.secret_arn
}

output "app_log_group" {
  description = "Grupo CloudWatch de la aplicacion"
  value       = module.compute.log_group_name
}

output "notification_function_name" {
  description = "Funcion Lambda para notificar reservas"
  value       = module.notifications.function_name
}

output "reservation_topic_arn" {
  description = "Topic SNS de reservas"
  value       = module.notifications.topic_arn
}

output "cloudwatch_alarms" {
  description = "Alarmas operativas"
  value       = module.observability.alarm_names
}

output "operational_topic_arn" {
  description = "Topic SNS para alertas operativas"
  value       = module.observability.operational_topic_arn
}