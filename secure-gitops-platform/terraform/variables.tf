variable "cluster_name" {
  description = "Name of the local kind cluster"
  type        = string
  default     = "secure-gitops"
}

variable "argocd_chart_version" {
  description = "Argo CD Helm chart version"
  type        = string
  default     = "7.7.11"
}

variable "ingress_nginx_chart_version" {
  description = "ingress-nginx Helm chart version"
  type        = string
  default     = "4.11.3"
}
