locals {
  name = "${var.project_name}-${var.environment}"
}

module "network" {
  source = "../../modules/network"

  name     = local.name
  vpc_cidr = var.vpc_cidr
}

module "database" {
  source = "../../modules/database"

  name              = local.name
  subnet_ids        = module.network.database_subnet_ids
  security_group_id = module.network.database_security_group_id
  availability_zone = module.network.primary_az
  instance_class    = var.db_instance_class
  allocated_storage = var.db_allocated_storage
}