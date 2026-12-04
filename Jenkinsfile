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

        // Publication de l'image analysée (même image, pas de reconstruction) :
        //   - toujours : tag du commit, sha-<7 caractères>
        //   - si le commit porte un tag Git vX.Y.Z : aussi X.Y.Z (jamais réécrit)
        stage('Publish (Docker Hub)') {
            steps {
                script {
                    env.SHORT_SHA = sh(script: 'git rev-parse --short=7 HEAD', returnStdout: true).trim()
                    env.VERSION = sh(script: "git tag --points-at HEAD | grep -E '^v[0-9]+[.][0-9]+[.][0-9]+\$' | head -1 | sed 's/^v//'", returnStdout: true).trim()
                }
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        docker tag ${IMAGE_NAME}:${TAG} ${REGISTRY_IMAGE}:sha-${SHORT_SHA}
                        docker push -q ${REGISTRY_IMAGE}:sha-${SHORT_SHA}
                        if [ -n "${VERSION}" ]; then
                            if docker buildx imagetools inspect ${REGISTRY_IMAGE}:${VERSION} >/dev/null 2>&1; then
                                echo "ERREUR : ${REGISTRY_IMAGE}:${VERSION} existe déjà (une version publiée ne se réécrit pas)"
                                docker logout; exit 1
                            fi
                            docker tag ${IMAGE_NAME}:${TAG} ${REGISTRY_IMAGE}:${VERSION}
                            docker push -q ${REGISTRY_IMAGE}:${VERSION}
                        fi
                        docker logout
                        docker image inspect ${REGISTRY_IMAGE}:sha-${SHORT_SHA} --format 'publié : {{join .RepoTags ", "}} | {{index .RepoDigests 0}}'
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
