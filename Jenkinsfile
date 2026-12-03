pipeline {
    agent any

    environment {
        IMAGE_NAME = "ministry-portal"
        TAG = "build-${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git rev-parse HEAD'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install -q -r portal/requirements.txt
                    cd portal
                    pytest -q --junitxml=../test-results.xml
                '''
            }
        }

        stage('Build image') {
            steps {
                sh '''
                    cd portal
                    docker build -t ${IMAGE_NAME}:${TAG} .
                    docker image inspect ${IMAGE_NAME}:${TAG} --format '{{.Id}} {{.Architecture}}'
                '''
            }
        }

        stage('Smoke test') {
            steps {
                sh '''
                    docker rm -f ci-smoke || true
                    docker run -d --name ci-smoke -p 127.0.0.1:18090:8000 ${IMAGE_NAME}:${TAG}
                    sleep 3
                    curl -fsS http://127.0.0.1:18090/health
                    docker rm -f ci-smoke
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
        }
    }
}
