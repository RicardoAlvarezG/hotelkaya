variable "project_name" {
  description = "Nombre del proyecto"
  type        = string
  default     = "hotelkaya"
}

variable "environment" {
  description = "Ambiente de despliegue"
  type        = string

  validation {
    condition     = contains(["dev", "qa", "prod"], var.environment)
    error_message = "El ambiente debe ser dev, qa o prod."
  }
}

variable "aws_region" {
  description = "Region de AWS"
  type        = string
  default     = "us-east-1"
}

variable "aws_account_id" {
  description = "Identificador de la cuenta AWS autorizada"
  type        = string
}

variable "vpc_cidr" {
  description = "Bloque CIDR del ambiente"
  type        = string
}

variable "db_instance_class" {
  description = "Clase de instancia RDS"
  type        = string
}

variable "db_allocated_storage" {
  description = "Almacenamiento RDS en GiB"
  type        = number
}

variable "ec2_instance_type" {
  description = "Tipo de instancia EC2"
  type        = string
}

variable "ec2_root_volume_size" {
  description = "Capacidad del disco de EC2"
  type        = number
}

variable "notification_email" {
  description = "Correo de prueba para las notificaciones"
  type        = string
  sensitive   = true
}

variable "availability_zones" {
  description = "Zonas de disponibilidad del ambiente"
  type        = list(string)
}