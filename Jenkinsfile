pipeline {
    agent any

    parameters {
        string(
            name: 'IMAGE_PREFIX',
            defaultValue: 'docker.io/your-dockerhub-username/employee',
            description: 'Registry image prefix; pipeline appends -backend and -frontend'
        )
    }

    environment {
        NAMESPACE = 'employee-app'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.IMAGE_TAG = sh(
                        script: 'git rev-parse --short HEAD',
                        returnStdout: true
                    ).trim()
                }
            }
        }

        stage('Build Images') {
            steps {
                sh '''
                    docker build -t "$IMAGE_PREFIX-backend:$IMAGE_TAG" ./backend
                    docker build -t "$IMAGE_PREFIX-frontend:$IMAGE_TAG" ./frontend
                '''
            }
        }

        stage('Test Backend') {
            steps {
                sh 'docker run --rm --entrypoint pytest "$IMAGE_PREFIX-backend:$IMAGE_TAG" -q'
            }
        }

        stage('Push Images') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'REGISTRY_USER',
                    passwordVariable: 'REGISTRY_PASSWORD'
                )]) {
                    sh '''
                        echo "$REGISTRY_PASSWORD" | docker login -u "$REGISTRY_USER" --password-stdin
                        docker push "$IMAGE_PREFIX-backend:$IMAGE_TAG"
                        docker push "$IMAGE_PREFIX-frontend:$IMAGE_TAG"
                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([file(
                    credentialsId: 'kubeconfig',
                    variable: 'KUBECONFIG_FILE'
                )]) {
                    sh '''
                        export KUBECONFIG="$KUBECONFIG_FILE"
                        kubectl -n "$NAMESPACE" set image deployment/backend \
                          backend="$IMAGE_PREFIX-backend:$IMAGE_TAG"
                        kubectl -n "$NAMESPACE" set image deployment/frontend \
                          frontend="$IMAGE_PREFIX-frontend:$IMAGE_TAG"
                        kubectl -n "$NAMESPACE" rollout status deployment/backend --timeout=180s
                        kubectl -n "$NAMESPACE" rollout status deployment/frontend --timeout=180s
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker image prune -f || true'
        }
    }
}
