output "kubeconfig_path" {
  description = "Kubeconfig written by kind"
  value       = kind_cluster.this.kubeconfig_path
}

output "argocd_password_command" {
  description = "PowerShell command to read the initial Argo CD admin password"
  value       = "kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | % { [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($_)) }"
}
