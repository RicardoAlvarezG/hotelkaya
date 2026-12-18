variable "name" {
  description = "Prefijo de los recursos"
  type        = string
}

variable "subnet_id" {
  description = "Subred publica para EC2"
  type        = string
}

variable "security_group_id" {
  description = "Security Group de la aplicacion"
  type        = string
}

variable "instance_type" {
  description = "Tipo de instancia EC2"
  type        = string
}

variable "root_volume_size" {
  description = "Capacidad del disco EBS en GiB"
  type        = number
}

variable "db_secret_arn" {
  description = "ARN del secreto de PostgreSQL"
  type        = string
}

variable "ecr_repository_arn" {
  description = "ARN del repositorio ECR"
  type        = string
}