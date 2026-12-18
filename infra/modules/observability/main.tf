resource "aws_sns_topic" "operational" {
  #checkov:skip=CKV_AWS_26:Alertas tecnicas sin datos personales; se evita una clave KMS personalizada.
  name = "${var.name}-operational-alerts"
}

resource "aws_sns_topic_subscription" "email" {
  topic_arn = aws_sns_topic.operational.arn
  protocol  = "email"
  endpoint  = var.notification_email
}

resource "aws_sns_topic_policy" "operational" {
  arn = aws_sns_topic.operational.arn

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "OwnerAccess"
        Effect = "Allow"

        Principal = {
          AWS = "arn:aws:iam::${var.aws_account_id}:root"
        }

        Action = [
          "sns:GetTopicAttributes",
          "sns:SetTopicAttributes",
          "sns:AddPermission",
          "sns:RemovePermission",
          "sns:DeleteTopic",
          "sns:Subscribe",
          "sns:ListSubscriptionsByTopic",
          "sns:Publish"
        ]

        Resource = aws_sns_topic.operational.arn
      },
      {
        Sid    = "CloudWatchPublish"
        Effect = "Allow"

        Principal = {
          Service = "cloudwatch.amazonaws.com"
        }

        Action   = "sns:Publish"
        Resource = aws_sns_topic.operational.arn

        Condition = {
          StringEquals = {
            "aws:SourceAccount" = var.aws_account_id
          }

          ArnLike = {
            "aws:SourceArn" = "arn:aws:cloudwatch:${var.aws_region}:${var.aws_account_id}:alarm:${var.name}-*"
          }
        }
      }
    ]
  })
}

locals {
  alarms = {
    ec2-cpu = {
      description        = "Uso elevado de CPU en EC2"
      namespace          = "AWS/EC2"
      metric             = "CPUUtilization"
      statistic          = "Average"
      threshold          = 80
      period             = 300
      evaluation_periods = 2
      missing_data       = "missing"

      dimensions = {
        InstanceId = var.instance_id
      }
    }

    ec2-status = {
      description        = "Fallo de comprobacion de estado EC2"
      namespace          = "AWS/EC2"
      metric             = "StatusCheckFailed"
      statistic          = "Maximum"
      threshold          = 1
      period             = 60
      evaluation_periods = 2
      missing_data       = "missing"

      dimensions = {
        InstanceId = var.instance_id
      }
    }

    rds-cpu = {
      description        = "Uso elevado de CPU en RDS"
      namespace          = "AWS/RDS"
      metric             = "CPUUtilization"
      statistic          = "Average"
      threshold          = 80
      period             = 60
      evaluation_periods = 2
      missing_data       = "missing"

      dimensions = {
        DBInstanceIdentifier = var.db_identifier
      }
    }

    lambda-errors = {
      description        = "Errores en Lambda"
      namespace          = "AWS/Lambda"
      metric             = "Errors"
      statistic          = "Sum"
      threshold          = 1
      period             = 60
      evaluation_periods = 1
      missing_data       = "notBreaching"

      dimensions = {
        FunctionName = var.lambda_function_name
      }
    }
  }
}

resource "aws_cloudwatch_metric_alarm" "main" {
  for_each = local.alarms

  alarm_name          = "${var.name}-${each.key}"
  alarm_description   = each.value.description
  namespace           = each.value.namespace
  metric_name         = each.value.metric
  statistic           = each.value.statistic
  threshold           = each.value.threshold
  period              = each.value.period
  evaluation_periods  = each.value.evaluation_periods
  comparison_operator = "GreaterThanOrEqualToThreshold"

  dimensions         = each.value.dimensions
  treat_missing_data = each.value.missing_data

  alarm_actions = [aws_sns_topic.operational.arn]

  depends_on = [
    aws_sns_topic_policy.operational
  ]
}