# Kubernetes / Rancher

1) Create secrets:
kubectl create secret generic weather-secrets \
  --from-literal=OPENWEATHER_API_KEY=xxx \
  --from-literal=GRPC_API_KEY=yyy

2) Apply:
kubectl apply -f k8s/mongo.yaml
kubectl apply -f k8s/weather.yaml
kubectl apply -f k8s/ui.yaml
