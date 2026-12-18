resource "aws_sns_topic" "reservations" {
  name              = "${var.name}-reservations"
  kms_master_key_id = "alias/aws/sns"
}

resource "aws_sns_topic_subscription" "email" {
  topic_arn = aws_sns_topic.reservations.arn
  protocol  = "email"
  endpoint  = var.notification_email
}

resource "aws_cloudwatch_log_group" "lambda" {
  #checkov:skip=CKV_AWS_338:Retencion temporal de 7 dias.
  #checkov:skip=CKV_AWS_158:Cifrado predeterminado de CloudWatch.

  name              = "/aws/lambda/${var.name}-reservation-notifier"
  retention_in_days = 7
}

resource "aws_sqs_queue" "failed_notifications" {
  name                      = "${var.name}-failed-notifications"
  message_retention_seconds = 86400
  sqs_managed_sse_enabled   = true
}

data "archive_file" "lambda" {
  type        = "zip"
  source_file = "${path.module}/lambda/handler.py"
  output_path = "${path.root}/.terraform/${var.name}-notifier.zip"
}

resource "aws_lambda_function" "notifier" {
  #checkov:skip=CKV_AWS_173:Variables cifradas por defecto, sin secretos.
  #checkov:skip=CKV_AWS_272:AWS Signer fuera del alcance academico.
  #checkov:skip=CKV_AWS_117:Lambda publica en SNS sin acceder a la VPC.
  #checkov:skip=CKV_AWS_50:Monitoreo mediante logs y metricas CloudWatch.
  #checkov:skip=CKV_AWS_115:La cuenta dispone de 10 ejecuciones concurrentes sin reservar.

  function_name = "${var.name}-reservation-notifier"
  role          = aws_iam_role.lambda.arn

  runtime          = "python3.13"
  handler          = "handler.lambda_handler"
  filename         = data.archive_file.lambda.output_path
  source_code_hash = data.archive_file.lambda.output_base64sha256

  timeout     = 10
  memory_size = 128

  environment {
    variables = {
      TOPIC_ARN   = aws_sns_topic.reservations.arn
      ENVIRONMENT = var.environment
    }
  }

  dead_letter_config {
    target_arn = aws_sqs_queue.failed_notifications.arn
  }

  depends_on = [
    aws_iam_role_policy.lambda
  ]
}

resource "aws_lambda_function_event_invoke_config" "notifier" {
  function_name                = aws_lambda_function.notifier.function_name
  maximum_retry_attempts       = 1
  maximum_event_age_in_seconds = 3600
}