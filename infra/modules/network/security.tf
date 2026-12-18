resource "aws_security_group" "application" {
  #checkov:skip=CKV2_AWS_5:Security Group asociado a EC2 mediante module.compute.

  name        = "${var.name}-app-sg"
  description = "Acceso de salida para la aplicacion"
  vpc_id      = aws_vpc.main.id
}

resource "aws_security_group" "database" {
  #checkov:skip=CKV2_AWS_5:Security Group asociado a RDS mediante module.database.

  name        = "${var.name}-db-sg"
  description = "Acceso privado a PostgreSQL"
  vpc_id      = aws_vpc.main.id
}

resource "aws_vpc_security_group_egress_rule" "app_https" {
  security_group_id = aws_security_group.application.id
  description       = "Servicios AWS y repositorios HTTPS"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
}

resource "aws_vpc_security_group_egress_rule" "app_http" {
  security_group_id = aws_security_group.application.id
  description       = "Repositorios de paquetes Ubuntu"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "tcp"
  from_port         = 80
  to_port           = 80
}

resource "aws_vpc_security_group_egress_rule" "app_database" {
  security_group_id            = aws_security_group.application.id
  referenced_security_group_id = aws_security_group.database.id
  description                  = "Conexion a PostgreSQL"
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}

resource "aws_vpc_security_group_ingress_rule" "database_application" {
  security_group_id            = aws_security_group.database.id
  referenced_security_group_id = aws_security_group.application.id
  description                  = "PostgreSQL desde la aplicacion"
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}