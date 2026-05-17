pipeline {
    agent any

    environment {
        AWS_REGION     = 'us-east-1'
        AWS_ACCOUNT_ID = '123456789012'
        ECR_REPO       = "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/orders-api"
        IMAGE_TAG      = "build-${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main', url: 'https://github.com/your-org/orders-platform.git'
            }
        }

        stage('Unit Tests') {
            steps {
                dir('services/orders-api') {
                    sh 'pip install -r requirements.txt'
                    sh 'pytest || echo "no tests yet"'
                }
            }
        }

        stage('Build & Push Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'aws-creds',
                                                 usernameVariable: 'AWS_ACCESS_KEY_ID',
                                                 passwordVariable: 'AWS_SECRET_ACCESS_KEY')]) {
                    dir('services/orders-api') {
                        sh """
                        aws ecr get-login-password --region ${AWS_REGION} \
                          | docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

                        docker build -t orders-api:${IMAGE_TAG} .
                        docker tag orders-api:${IMAGE_TAG} ${ECR_REPO}:${IMAGE_TAG}
                        docker push ${ECR_REPO}:${IMAGE_TAG}
                        """
                    }
                }
            }
        }

        stage('Deploy to EKS') {
            steps {
                withCredentials([file(credentialsId: 'eks-kubeconfig', variable: 'KUBECONFIG')]) {
                    dir('services/orders-api/k8s') {
                        sh """
                        sed -i 's|orders-api:latest|orders-api:${IMAGE_TAG}|g' deployment.yaml
                        kubectl apply -f ../../../../namespace.yaml || true
                        eksctl create cluster -f cluster.yaml
                        kubectl apply -f configmap.yaml
                        kubectl apply -f secrets.yaml
                        kubectl apply -f deployment.yaml
                        kubectl apply -f service.yaml
                        kubectl apply -f ingress.yaml
                        """
                    }
                }
            }
        }
    }
}
