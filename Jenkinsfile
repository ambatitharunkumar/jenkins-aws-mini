// Declarative pipeline. Plugins used are noted next to each feature.
pipeline {
    agent any

    options {
        timestamps()                                   // Timestamper
        ansiColor('xterm')                             // AnsiColor
        timeout(time: 20, unit: 'MINUTES')             // Build Timeout / core
        buildDiscarder(logRotator(numToKeepStr: '10')) // core
        skipDefaultCheckout(true)
    }

    parameters {
        booleanParam(name: 'PUSH_TO_ECR', defaultValue: false, description: 'Push image to AWS ECR')
        string(name: 'AWS_REGION', defaultValue: 'ap-south-1', description: 'AWS region')
        string(name: 'ECR_REPO', defaultValue: 'task-tracker', description: 'ECR repository name')
    }

    environment {
        IMAGE_NAME = 'task-tracker'
        IMAGE_TAG  = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm                           // Git plugin
            }
        }

        stage('Lint & Test') {
            agent {
                docker {                               // Docker Pipeline plugin
                    image 'python:3.11-slim'
                    reuseNode true
                }
            }
            steps {
                sh '''
                    pip install --no-cache-dir -r requirements-dev.txt
                    mkdir -p reports
                    flake8 app tests --max-line-length=100 --exit-zero --format=pylint > reports/flake8.txt
                    python -m pytest tests --junitxml=reports/junit.xml
                '''
            }
            post {
                always {
                    junit 'reports/junit.xml'          // JUnit plugin
                    recordIssues tools: [flake8(pattern: 'reports/flake8.txt')] // Warnings Next Generation
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${IMAGE_TAG} .'
            }
        }

        stage('Push to ECR') {
            when { expression { params.PUSH_TO_ECR } }
            steps {
                // 'aws-creds' = AWS Credentials plugin entry; withAWS = Pipeline: AWS Steps plugin
                withAWS(credentials: 'aws-creds', region: params.AWS_REGION) {
                    script {
                        def accountId = awsIdentity().account
                        def registry  = "${accountId}.dkr.ecr.${params.AWS_REGION}.amazonaws.com"
                        sh """
                            aws ecr describe-repositories --repository-names ${params.ECR_REPO} \
                              || aws ecr create-repository --repository-name ${params.ECR_REPO}
                            aws ecr get-login-password --region ${params.AWS_REGION} \
                              | docker login --username AWS --password-stdin ${registry}
                            docker tag ${IMAGE_NAME}:${IMAGE_TAG} ${registry}/${params.ECR_REPO}:${IMAGE_TAG}
                            docker push ${registry}/${params.ECR_REPO}:${IMAGE_TAG}
                        """
                    }
                }
            }
        }
    }

    post {
        success { echo 'Pipeline succeeded' }
        failure { echo 'Pipeline failed' }
        cleanup { cleanWs() }                          // Workspace Cleanup plugin
    }
}
