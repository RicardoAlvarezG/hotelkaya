variable "name" {
  description = "Prefijo de los recursos del ambiente"
  type        = string
}

variable "vpc_cidr" {
  description = "Bloque CIDR IPv4 de la VPC"
  type        = string

  validation {
    condition     = can(cidrnetmask(var.vpc_cidr)) && endswith(var.vpc_cidr, "/16")
    error_message = "La VPC debe utilizar un bloque CIDR IPv4 /16."
  }
}

variable "availability_zones" {
  description = "Dos zonas de disponibilidad fijas"
  type        = list(string)

  validation {
    condition     = length(var.availability_zones) == 2 && length(distinct(var.availability_zones)) == 2
    error_message = "Se requieren dos zonas de disponibilidad diferentes."
  }
}