# Step-by-step setup (Windows + VS Code)

Total time: about 2–3 hours the first time. Do the parts in order and take screenshots
as you go (marked 📸) – you will use them in the README and in interviews.

---

## Part 0 – Install the tools (≈30 min)

Open **PowerShell as Administrator** and run:

```powershell
winget install -e --id Docker.DockerDesktop
winget install -e --id Hashicorp.Terraform
winget install -e --id Kubernetes.kubectl
winget install -e --id Kubernetes.kind
winget install -e --id Helm.Helm
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
```

Restart the computer, start **Docker Desktop** and wait until it says "Engine running".
Check everything in a new terminal:

```powershell
docker version; terraform -version; kubectl version --client; kind version; helm version
```

In VS Code, install the extensions **HashiCorp Terraform**, **Kubernetes** and **YAML**.

---

## Part 1 – Put the project on GitHub (≈15 min)

1. On github.com create a **public** repository named `secure-gitops-platform` (no README).
2. Unzip the project, open the folder in VS Code, and in the terminal:

```powershell
git init -b main
git add .
git commit -m "Initial secure GitOps platform"
git remote add origin https://github.com/Jesna-Sunny/secure-gitops-platform.git
git push -u origin main
```

---

## Part 2 – Run the app locally (≈10 min)

```powershell
cd app
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest -q                      # 2 passed
uvicorn main:app --reload      # open http://127.0.0.1:8000/info and /docs
cd ..
```

---

## Part 3 – CI pipeline with Trivy (≈20 min)

1. Make a small change in `app/main.py` (e.g. the `version` default) and push it.
2. On GitHub, open the **Actions** tab and watch the `ci` workflow: test → build → **Trivy scan** → push → GitOps commit. 📸
3. The pipeline pushes the image to `ghcr.io/jesna-sunny/secure-gitops-demo`. On GitHub go to
   your profile → **Packages** → `secure-gitops-demo` → **Package settings** → set visibility to **Public**
   (so your cluster can pull it without credentials).
4. Pull the bot's commit locally: `git pull` – `k8s/kustomization.yaml` now has the new image tag.

**Try the security gate:** change the first line of `app/Dockerfile` to an old image such as
`FROM python:3.8-slim-buster`, push, and watch Trivy **fail** the build with a list of CVEs. 📸
Then change it back. This is your "vulnerability management" demo.

---

## Part 4 – Create the cluster with Terraform (≈15 min)

```powershell
cd terraform
terraform init
terraform plan          # read what will be created  📸
terraform apply -auto-approve
cd ..
kubectl get nodes
kubectl get pods -A     # wait until argocd and ingress-nginx pods are Running
```

---

## Part 5 – GitOps with Argo CD (≈20 min)

```powershell
kubectl apply -f argocd/application.yaml
```

Open the Argo CD UI:

```powershell
kubectl -n argocd port-forward svc/argocd-server 8080:443
```

Go to https://localhost:8080 (accept the certificate warning). User: `admin`. Password:

```powershell
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | % { [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($_)) }
```

You should see `demo-api` **Synced** and **Healthy**. 📸

Test through the ingress (API gateway):

```powershell
curl http://demo.localtest.me/info
```

(`*.localtest.me` always points to 127.0.0.1, so no hosts-file change is needed.)

**Try GitOps:**
- Change `replicas: 2` to `3` in `k8s/deployment.yaml`, commit and push. Within ~3 minutes Argo CD scales the app without any kubectl command. 📸
- Run `kubectl -n demo scale deploy demo-api --replicas=1` by hand – Argo CD's **self-heal** puts it back to the Git value. 📸

---

## Part 6 – Check the network policies (≈10 min)

```powershell
# From a pod in another namespace – should time out (blocked by default-deny):
kubectl run probe --rm -it --image=curlimages/curl --restart=Never -- curl -m 5 http://demo-api.demo/healthz

# Through the ingress – works:
curl http://demo.localtest.me/healthz
```

📸 Screenshot both results.

> If the first command still succeeds, your kind version's default network plugin is not
> enforcing policies. Recreate the cluster with Calico: set `disable_default_cni = true`
> under `networking` in `terraform/main.tf` and install Calico
> (`kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.29.1/manifests/calico.yaml`).

---

## Part 7 – Finish the README (≈15 min)

Add your screenshots to a `docs/img/` folder and link them in the README under a
"Screenshots" heading. Commit and push.

## Clean up

```powershell
cd terraform; terraform destroy -auto-approve
```

---

## What to say in an interview (2 minutes)

1. "I provision the cluster and platform components with **Terraform**, so the whole environment is reproducible."
2. "Deployments are **GitOps**: CI never touches the cluster; it updates the image tag in Git and **Argo CD** syncs it, with self-heal and prune."
3. "Security is automated in the pipeline: **Trivy** blocks images with HIGH/CRITICAL CVEs and scans the Terraform and manifests for misconfigurations."
4. "At runtime I use least privilege: **default-deny NetworkPolicies**, the ingress as an **API gateway** with rate limiting, and restricted pod security (non-root, read-only filesystem, no capabilities)."
5. "Next I would add image signing with cosign and send logs to Splunk."

Only claim what you actually ran – be ready to show the Actions log and the Argo CD screen.
