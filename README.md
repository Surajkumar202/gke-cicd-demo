# Employee Management — Three-Tier Kubernetes Demo

A learning project with an Nginx frontend, Flask REST API, and PostgreSQL database. Docker Compose is provided for local end-to-end testing; Kubernetes manifests are under `k8s/`.

## Architecture

Browser → Nginx frontend → Flask API → PostgreSQL

Jenkins builds and tests the application, builds container images, pushes them to a registry, and can deploy them to Kubernetes.

## Repository layout

- `frontend/`: static web UI and Nginx reverse-proxy configuration
- `backend/`: Flask API, PostgreSQL model, and tests
- `k8s/`: Kubernetes namespace, configuration, database, API, and frontend resources
- `docker-compose.yml`: local end-to-end environment
- `Jenkinsfile`: CI/CD pipeline

## Run locally with Docker Compose

Requires Docker Engine and the Docker Compose plugin.

```bash
docker compose up --build
```

Open http://localhost:8080. Add and delete employees to verify the full request path. Data is persisted in the named PostgreSQL volume.

To stop:

```bash
docker compose down
```

To remove the local database volume too (destructive):

```bash
docker compose down -v
```

## Run backend tests locally

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

On Windows, activate with `.venv\\Scripts\\activate`.

## Deploy to Kubernetes

1. Create the namespace and database Secret (use your own password; do not commit real secrets):

```bash
kubectl apply -f k8s/namespace.yaml
kubectl -n employee-app create secret generic employee-db-secret \
  --from-literal=POSTGRES_DB=employee_db \
  --from-literal=POSTGRES_USER=employee_user \
  --from-literal=POSTGRES_PASSWORD='REPLACE_WITH_A_STRONG_PASSWORD'
``

2. Build and push images to your registry, then update the image names in the Deployments:

- `k8s/backend-deployment.yaml`
- `k8s/frontend-deployment.yaml`

3. Apply the manifests:

```bash
kubectl apply -f k8s/
kubectl -n employee-app get pods,svc,pvc
``

4. Wait for the pods to become ready, then access the frontend through port-forward:

```bash
kubectl -n employee-app port-forward svc/frontend 8080:80
``

Open http://localhost:8080.

## Jenkins setup

The Jenkinsfile expects these Jenkins credentials:

- `dockerhub-creds`: Username with password/token for the container registry
- `kubeconfig`: Secret file containing a kubeconfig for the target cluster

Set the `IMAGE_PREFIX` build parameter to your registry path, for example `docker.io/your-user/employee`. The pipeline tags both images with the Git commit SHA. The Kubernetes Deployments must use matching image paths. Configure these values and credentials in Jenkins before running the pipeline.

## Learning notes and production hardening

This is an educational baseline, not a production-ready deployment. Before production use, add database migrations, TLS/Ingress, managed secrets, image scanning and signing, resource requests/limits tuned from measurements, NetworkPolicies, PodDisruptionBudgets, backups/restore testing, observability, and a controlled rollout/rollback strategy. For production AWS, a common design is EKS with Amazon RDS for PostgreSQL rather than operating the database StatefulSet yourself.
