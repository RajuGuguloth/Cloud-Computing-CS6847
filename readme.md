# Performance Analysis of Docker Swarm vs. Kubernetes

## Table of Contents
- [Prerequisites](#1-prerequisites)
- [Initial Setup](#2-initial-setup)
- [Building and Publishing the Docker Image](#3-building-and-publishing-the-docker-image)
- [Azure Network Configuration](#4-azure-network-configuration)
- [Experiment 1: Docker Swarm](#5-experiment-1-docker-swarm)
- [Experiment 2: Kubernetes](#6-experiment-2-kubernetes)
- [Running the Load Test Client](#7-running-the-load-test-client)

## 1. Prerequisites
- Microsoft Azure account
- Azure Linux VM with Docker + K3s
- SSH key pair
- Docker Hub account
- Python 3 + pip

## 2. Initial Setup
chmod 400 /path/to/your/cs6847-1_key.pem
ssh -i /path/to/your/cs6847-1_key.pem azureuser@4.213.198.89

## 3. Building and Publishing the Docker Image
docker build -t reverser-app .
docker login
docker tag reverser-app rajnaik26/reverser-app:latest
docker push rajnaik26/reverser-app:latest

## 4. Azure Network Configuration
- Add inbound port rules in Azure Portal
- Open ports (e.g., 5001 for Swarm, NodePort for K8s)

## 5. Experiment 1: Docker Swarm
docker swarm init
docker service create \
  --name reverser-service \
  --replicas 1 \
  --publish published=5001,target=5001 \
  rajnaik26/reverser-app:latest
docker service update --replicas 5 reverser-service

## 6. Experiment 2: Kubernetes
deployment.yaml
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: reverser-app-deployment
spec:
  replicas: 1
  selector:
    matchLabels:
      app: reverser-app
  template:
    metadata:
      labels:
        app: reverser-app
    spec:
      containers:
      - name: reverser-container
        image: rajnaik26/reverser-app:latest
        ports:
        - containerPort: 5001
        resources:
          requests:
            cpu: "100m"
          limits:
            cpu: "200m"
---
kubectl apply -f deployment.yaml
kubectl get deployment,pod,service

hpa.yaml
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: reverser-app-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: reverser-app-deployment
  minReplicas: 1
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
---
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl apply -f hpa.yaml
kubectl get hpa -w

## 7. Running the Load Test Client
python client.py \
  --roll_number <your_roll_number> \
  --platform <dockerswarm|kubernetes> \
  --rps <requests_per_second> \
  --dir <output_directory> \
  --duration <seconds>

python client.py --roll_number cs24m036 --platform dockerswarm --rps 10 --dir WithoutAutoScaling
