locals {
  name = "${var.project_name}-${var.environment}"
}

module "network" {
  source = "../../modules/network"

  name               = local.name
  vpc_cidr           = var.vpc_cidr
  availability_zones = var.availability_zones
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

module "compute" {
  source = "../../modules/compute"

  name               = local.name
  subnet_id          = module.network.public_subnet_id
  security_group_id  = module.network.application_security_group_id
  instance_type      = var.ec2_instance_type
  root_volume_size   = var.ec2_root_volume_size
  db_secret_arn      = module.database.secret_arn
  ecr_repository_arn = "arn:aws:ecr:${var.aws_region}:${var.aws_account_id}:repository/${var.project_name}/app"
}

module "notifications" {
  source = "../../modules/notifications"

  name               = local.name
  environment        = var.environment
  aws_region         = var.aws_region
  aws_account_id     = var.aws_account_id
  notification_email = var.notification_email
}

resource "aws_iam_role_policy" "invoke_notifier" {
  name = "${local.name}-invoke-notifier"
  role = module.compute.role_name

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect   = "Allow"
      Action   = "lambda:InvokeFunction"
      Resource = module.notifications.function_arn
    }]
  })
}

module "observability" {
  source = "../../modules/observability"

  name                 = local.name
  aws_region           = var.aws_region
  aws_account_id       = var.aws_account_id
  notification_email   = var.notification_email
  instance_id          = module.compute.instance_id
  db_identifier        = module.database.identifier
  lambda_function_name = module.notifications.function_name
  vpc_id               = module.network.vpc_id
}