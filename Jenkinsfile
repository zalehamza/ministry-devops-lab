pipeline {
    agent any

    environment {
        IMAGE_NAME = "ministry-portal"
        TAG = "build-${env.BUILD_NUMBER}"
        REGISTRY_IMAGE = "docker.io/zalehamza/ministry-portal"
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

        // Contrôle de sécurité : aucune vulnérabilité HIGH/CRITICAL, sinon rien n'est publié.
        stage('Security scan (Trivy)') {
            steps {
                sh '''
                    trivy image --quiet --format json -o trivy-report.json ${IMAGE_NAME}:${TAG}
                    trivy image --quiet --skip-db-update --severity HIGH,CRITICAL --exit-code 1 ${IMAGE_NAME}:${TAG}
                '''
            }
        }

        // Publication de l'image analysée (même image, pas de reconstruction).
        // Chaque image reçoit un tag nouveau et unique : build-<n° de build>-<commit>.
        // Si le commit porte un tag Git vX.Y.Z, l'image reçoit aussi X.Y.Z.
        // Un tag déjà présent sur Docker Hub n'est jamais réécrit.
        stage('Publish (Docker Hub)') {
            steps {
                script {
                    env.SHORT_SHA = sh(script: 'git rev-parse --short=7 HEAD', returnStdout: true).trim()
                    env.IMAGE_TAG = "build-${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                    env.VERSION = sh(script: "git tag --points-at HEAD | grep -E '^v[0-9]+[.][0-9]+[.][0-9]+\$' | head -1 | sed 's/^v//'", returnStdout: true).trim()
                }
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        for t in ${IMAGE_TAG} ${VERSION}; do
                            if docker buildx imagetools inspect ${REGISTRY_IMAGE}:$t >/dev/null 2>&1; then
                                echo "ERREUR : ${REGISTRY_IMAGE}:$t existe déjà (un tag publié ne se réécrit pas)"
                                docker logout; exit 1
                            fi
                        done
                        for t in ${IMAGE_TAG} ${VERSION}; do
                            docker tag ${IMAGE_NAME}:${TAG} ${REGISTRY_IMAGE}:$t
                            docker push -q ${REGISTRY_IMAGE}:$t
                            echo "publié : ${REGISTRY_IMAGE}:$t"
                        done
                        docker logout
                        docker image inspect ${REGISTRY_IMAGE}:${IMAGE_TAG} --format 'digest : {{index .RepoDigests 0}}'
                    '''
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'trivy-report.json'
        }
    }
}
