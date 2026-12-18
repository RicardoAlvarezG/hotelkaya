variable "name" {
  description = "Prefijo de recursos"
  type        = string
}

variable "aws_region" {
  description = "Region AWS"
  type        = string
}

variable "aws_account_id" {
  description = "Cuenta AWS autorizada"
  type        = string
}

variable "notification_email" {
  description = "Correo receptor de alertas"
  type        = string
  sensitive   = true
}

variable "instance_id" {
  description = "Identificador de EC2"
  type        = string
}

variable "db_identifier" {
  description = "Identificador de RDS"
  type        = string
}

variable "lambda_function_name" {
  description = "Nombre de Lambda"
  type        = string
}

variable "vpc_id" {
  description = "Identificador de la VPC"
  type        = string
}