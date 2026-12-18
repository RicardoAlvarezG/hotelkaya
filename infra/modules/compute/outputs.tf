output "instance_id" {
  description = "Identificador de EC2"
  value       = aws_instance.application.id
}

output "private_ip" {
  description = "Direccion privada de EC2"
  value       = aws_instance.application.private_ip
}

output "role_name" {
  description = "Nombre del rol IAM de EC2"
  value       = aws_iam_role.ec2.name
}

output "log_group_name" {
  description = "Grupo de logs de la aplicacion"
  value       = aws_cloudwatch_log_group.application.name
}