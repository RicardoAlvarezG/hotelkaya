output "vpc_id" {
  description = "Identificador de la VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_id" {
  description = "Identificador de la subred publica"
  value       = aws_subnet.public.id

  depends_on = [
    aws_route.internet,
    aws_route_table_association.public
  ]
}

output "database_subnet_ids" {
  description = "Identificadores de las subredes privadas"
  value = [
    aws_subnet.database["a"].id,
    aws_subnet.database["b"].id
  ]

  depends_on = [
    aws_route_table_association.database
  ]
}

output "primary_az" {
  description = "Zona de disponibilidad principal"
  value       = local.azs[0]
}

output "application_security_group_id" {
  description = "Security Group de la aplicacion"
  value       = aws_security_group.application.id
}

output "database_security_group_id" {
  description = "Security Group de PostgreSQL"
  value       = aws_security_group.database.id
}