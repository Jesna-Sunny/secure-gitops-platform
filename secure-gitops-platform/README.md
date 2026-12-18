# Secure GitOps Platform on Kubernetes

A small, end-to-end DevSecOps platform: infrastructure as code, GitOps continuous delivery,
automated security scanning and network hardening for a containerised API.

```
 developer push ──► GitHub Actions ──► tests ──► build image ──► Trivy scan (image + IaC)
                                                                     │  fails on HIGH/CRITICAL
                                                                     ▼
                                       push to GHCR ──► commit new tag to k8s/ (desired state)
                                                                     │
 Terraform ──► kind cluster + ingress-nginx + Argo CD                ▼
                                          Argo CD watches Git ──► syncs cluster automatically
                                                                     │
                       client ──► NGINX Ingress (API gateway, rate limit) ──► demo-api pods
                                     NetworkPolicy: default-deny, only ingress → app:8000
```

## What it demonstrates

| Area | Implementation |
|---|---|
| Infrastructure as Code | **Terraform** provisions a Kubernetes cluster (kind) and installs ingress-nginx and Argo CD with Helm |
| GitOps | **Argo CD** syncs `k8s/` from Git automatically (auto-prune, self-heal); CI changes the image tag in Git, never the cluster directly |
| CI/CD | **GitHub Actions**: pytest → Docker build → scan → push to GHCR → GitOps commit |
| Vulnerability management | **Trivy** scans the container image and fails the build on HIGH/CRITICAL CVEs |
| Security automation | **Trivy config** scans Terraform and Kubernetes manifests for misconfigurations on every push |
| Network security | **NetworkPolicy** default-deny; only the ingress controller may reach the app port |
| API gateway | **NGINX Ingress** with rate limiting in front of the service |
| Workload hardening | Non-root container, read-only root filesystem, all capabilities dropped, seccomp, `restricted` Pod Security Standard, resource limits, health probes |

## Repository layout

```
app/                FastAPI service, tests and Dockerfile
k8s/                Kubernetes manifests (Kustomize) – the desired state Argo CD syncs
argocd/             Argo CD Application definition
terraform/          Cluster + ingress-nginx + Argo CD as code
.github/workflows/  CI pipeline with Trivy scanning and GitOps tag update
docs/               Step-by-step setup guide (Windows)
```

## Quick start

See [docs/SETUP-WINDOWS.md](docs/SETUP-WINDOWS.md) for the full guide. In short:

```powershell
cd terraform; terraform init; terraform apply -auto-approve; cd ..
kubectl apply -f argocd/application.yaml
curl http://demo.localtest.me/info
```

## Design notes

- **Git is the single source of truth.** Nobody runs `kubectl apply` for the app; a merged commit is a deployment, and `git revert` is a rollback.
- **Shift-left security.** Vulnerable images and insecure manifests are blocked in CI before they can reach the cluster.
- **Least privilege at every layer:** network (default-deny), pod (restricted PSS, non-root, no capabilities) and pipeline (scoped `GITHUB_TOKEN` permissions).
- **Relevance to vehicle and factory software:** the same pattern (signed/scanned artefacts, declarative releases, automatic drift correction, audited rollbacks) supports controlled software releases to many sites.

## Possible next steps

- Sign images with cosign and verify signatures with an admission policy (Kyverno)
- Send cluster and app logs to Splunk or Grafana Loki for observability
- Run the same Terraform against a managed cluster (AKS/EKS) or Red Hat OpenShift
