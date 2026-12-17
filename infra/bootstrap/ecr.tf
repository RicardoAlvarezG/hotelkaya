resource "aws_ecr_repository" "application" {
  #checkov:skip=CKV_AWS_136:Cifrado AES256 sin costos adicionales de KMS.
  name                 = "${var.project_name}/app"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false

  encryption_configuration {
    encryption_type = "AES256"
  }

  image_scanning_configuration {
    scan_on_push = true
  }
}

resource "aws_ecr_lifecycle_policy" "application" {
  repository = aws_ecr_repository.application.name

  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Eliminar imagenes sin etiqueta antiguas"

      selection = {
        tagStatus   = "untagged"
        countType   = "sinceImagePushed"
        countUnit   = "days"
        countNumber = 7
      }

      action = {
        type = "expire"
      }
    }]
  })
}