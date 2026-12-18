output "function_name" {
  description = "Nombre de la funcion Lambda"
  value       = aws_lambda_function.notifier.function_name
}

output "function_arn" {
  description = "ARN de Lambda"
  value       = aws_lambda_function.notifier.arn
}

output "topic_arn" {
  description = "ARN del topic de reservas"
  value       = aws_sns_topic.reservations.arn
}