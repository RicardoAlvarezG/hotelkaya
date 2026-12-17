resource "aws_s3_bucket" "terraform_state" {
  #checkov:skip=CKV_AWS_145:Cifrado SSE-S3 AES256 para limitar costos.
  #checkov:skip=CKV_AWS_144:Proyecto academico de una sola region.
  #checkov:skip=CKV_AWS_18:Registro de acceso S3 no incluido en el alcance academico.
  #checkov:skip=CKV2_AWS_62:El estado Terraform no requiere notificaciones de eventos.

  bucket        = "${var.project_name}-tfstate-${var.aws_account_id}-${var.aws_region}"
  force_destroy = false
}

resource "aws_s3_bucket" "ansible" {
  #checkov:skip=CKV_AWS_145:Cifrado SSE-S3 AES256 para limitar costos.
  #checkov:skip=CKV_AWS_144:Proyecto academico de una sola region.
  #checkov:skip=CKV_AWS_18:Registro de acceso S3 no incluido en el alcance academico.
  #checkov:skip=CKV2_AWS_62:Las transferencias temporales no requieren notificaciones.
  #checkov:skip=CKV_AWS_21:Los archivos temporales no deben conservar versiones antiguas.

  bucket        = "${var.project_name}-ansible-${var.aws_account_id}-${var.aws_region}"
  force_destroy = false
}

locals {
  bootstrap_buckets = {
    state   = aws_s3_bucket.terraform_state
    ansible = aws_s3_bucket.ansible
  }
}

resource "aws_s3_bucket_public_access_block" "bootstrap" {
  for_each = local.bootstrap_buckets

  bucket = each.value.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "bootstrap" {
  for_each = local.bootstrap_buckets

  bucket = each.value.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "bootstrap" {
  for_each = local.bootstrap_buckets

  bucket = each.value.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_versioning" "terraform_state" {
  bucket = aws_s3_bucket.terraform_state.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_policy" "secure_transport" {
  for_each = local.bootstrap_buckets

  bucket = each.value.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Sid       = "DenyInsecureTransport"
      Effect    = "Deny"
      Principal = "*"
      Action    = "s3:*"

      Resource = [
        each.value.arn,
        "${each.value.arn}/*"
      ]

      Condition = {
        Bool = {
          "aws:SecureTransport" = "false"
        }
      }
    }]
  })
}

resource "aws_s3_bucket_lifecycle_configuration" "terraform_state" {
  bucket = aws_s3_bucket.terraform_state.id

  depends_on = [aws_s3_bucket_versioning.terraform_state]

  rule {
    id     = "cleanup-old-state-versions"
    status = "Enabled"

    filter {}

    noncurrent_version_expiration {
      noncurrent_days           = 90
      newer_noncurrent_versions = 5
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 1
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "ansible" {
  bucket = aws_s3_bucket.ansible.id

  rule {
    id     = "cleanup-temporary-files"
    status = "Enabled"

    filter {}

    expiration {
      days = 1
    }

    abort_incomplete_multipart_upload {
      days_after_initiation = 1
    }
  }
}