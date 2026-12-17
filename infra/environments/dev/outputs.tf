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