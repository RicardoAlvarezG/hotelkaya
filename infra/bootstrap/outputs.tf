output "terraform_state_bucket" {
  description = "Bucket para el estado remoto de Terraform"
  value       = aws_s3_bucket.terraform_state.id
}

output "ansible_transfer_bucket" {
  description = "Bucket para transferencias temporales de Ansible"
  value       = aws_s3_bucket.ansible.id
}

output "ecr_repository_url" {
  description = "URL del repositorio de imagenes Docker"
  value       = aws_ecr_repository.application.repository_url
}