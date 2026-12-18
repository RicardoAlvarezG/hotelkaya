variable "name" {
  description = "Prefijo de recursos"
  type        = string
}

variable "environment" {
  description = "Ambiente de despliegue"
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
  description = "Correo receptor de notificaciones"
  type        = string
  sensitive   = true
}