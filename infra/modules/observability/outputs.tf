output "operational_topic_arn" {
  description = "ARN del topic de alertas operativas"
  value       = aws_sns_topic.operational.arn
}

output "alarm_names" {
  description = "Nombres de las alarmas CloudWatch"
  value = [
    for alarm in aws_cloudwatch_metric_alarm.main : alarm.alarm_name
  ]
}