variable "name" {
  description = "Prefijo de recursos"
  type        = string
}

variable "subnet_ids" {
  description = "Subredes privadas de la base de datos"
  type        = list(string)
}

variable "security_group_id" {
  description = "Security Group de PostgreSQL"
  type        = string
}

variable "availability_zone" {
  description = "Zona principal de la base de datos"
  type        = string
}

variable "instance_class" {
  description = "Clase de instancia RDS"
  type        = string
}

variable "allocated_storage" {
  description = "Almacenamiento inicial en GiB"
  type        = number
}