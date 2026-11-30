# Jenkins + AWS Mini Project: Task Tracker API

A tiny Flask API used to learn Jenkins pipelines and plugins.

Flow: GitHub -> Jenkins -> lint/test -> Docker build -> (optional) push to AWS ECR.

## Run Jenkins locally
    docker compose up -d --build
    docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
Open http://localhost:8080

## Run the app locally
    pip install -r requirements-dev.txt
    python -m pytest tests
    python -m app.app
