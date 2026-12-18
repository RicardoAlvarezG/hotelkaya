output "address" {
  description = "Direccion privada de PostgreSQL"
  value       = aws_db_instance.postgres.address
}

output "port" {
  description = "Puerto de PostgreSQL"
  value       = aws_db_instance.postgres.port
}

output "database_name" {
  description = "Nombre de la base de datos"
  value       = aws_db_instance.postgres.db_name
}

output "secret_arn" {
  description = "ARN del secreto administrado por RDS"
  value       = aws_db_instance.postgres.master_user_secret[0].secret_arn
}

output "identifier" {
  description = "Identificador de la instancia RDS"
  value       = aws_db_instance.postgres.identifier
}