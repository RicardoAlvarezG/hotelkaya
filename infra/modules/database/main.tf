resource "aws_db_subnet_group" "main" {
  name       = "${var.name}-db-subnets"
  subnet_ids = var.subnet_ids

  tags = {
    Name = "${var.name}-db-subnets"
  }
}

resource "aws_db_parameter_group" "postgres" {
  name   = "${var.name}-postgres16"
  family = "postgres16"

  parameter {
    name         = "rds.force_ssl"
    value        = "1"
    apply_method = "immediate"
  }
}

resource "aws_cloudwatch_log_group" "database" {
  #checkov:skip=CKV_AWS_338:Retencion temporal de 7 dias.
  #checkov:skip=CKV_AWS_158:Cifrado en reposo predeterminado de CloudWatch.

  for_each = toset(["postgresql", "upgrade"])

  name              = "/aws/rds/instance/${var.name}-postgres/${each.value}"
  retention_in_days = 7
}

resource "aws_db_instance" "postgres" {
  #checkov:skip=CKV_AWS_157:Instancia Single-AZ para limitar costos academicos.
  #checkov:skip=CKV_AWS_161:Credenciales administradas por Secrets Manager.
  #checkov:skip=CKV_AWS_293:Eliminacion requerida al finalizar la demostracion.
  #checkov:skip=CKV_AWS_353:Monitoreo mediante metricas y alarmas CloudWatch.
  #checkov:skip=CKV_AWS_118:Monitoreo basico RDS suficiente para el alcance academico.

  identifier     = "${var.name}-postgres"
  engine         = "postgres"
  engine_version = "16"
  instance_class = var.instance_class

  allocated_storage = var.allocated_storage
  storage_type      = "gp3"
  storage_encrypted = true

  db_name  = "hotelkaya"
  username = "hotelkaya_admin"
  port     = 5432

  manage_master_user_password = true

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [var.security_group_id]
  parameter_group_name   = aws_db_parameter_group.postgres.name
  availability_zone      = var.availability_zone

  publicly_accessible = false
  multi_az            = false

  backup_retention_period    = 7
  auto_minor_version_upgrade = true
  copy_tags_to_snapshot      = true

  enabled_cloudwatch_logs_exports = ["postgresql", "upgrade"]

  deletion_protection      = false
  skip_final_snapshot      = true
  delete_automated_backups = true

  depends_on = [
    aws_cloudwatch_log_group.database
  ]

  tags = {
    Name = "${var.name}-postgres"
  }
}