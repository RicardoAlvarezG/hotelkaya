data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_cloudwatch_log_group" "application" {

  #checkov:skip=CKV_AWS_338:Retencion de 7 dias para infraestructura academica temporal.
  #checkov:skip=CKV_AWS_158:CloudWatch utiliza cifrado en reposo predeterminado.

  name              = "/${var.name}/app"
  retention_in_days = 7
}

resource "aws_instance" "application" {

  #checkov:skip=CKV_AWS_126:Monitoreo basico suficiente para la demostracion.
  #checkov:skip=CKV_AWS_88:IPv4 publica para salida por IGW y SSM, sin reglas de entrada.

  ami                    = data.aws_ssm_parameter.ubuntu.value
  instance_type          = var.instance_type
  subnet_id              = var.subnet_id
  vpc_security_group_ids = [var.security_group_id]

  associate_public_ip_address = true
  iam_instance_profile        = aws_iam_instance_profile.ec2.name

  monitoring = false

  ebs_optimized = true

  credit_specification {
    cpu_credits = "standard"
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.root_volume_size
    encrypted             = true
    delete_on_termination = true
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 2
    instance_metadata_tags      = "disabled"
  }

  depends_on = [
    aws_iam_role_policy_attachment.ssm,
    aws_iam_role_policy.application
  ]

  tags = {
    Name = "${var.name}-app"
  }
}