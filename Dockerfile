FROM python:3.11-slim
WORKDIR /app
COPY inference_gateway ./inference_gateway
EXPOSE 8080
CMD ["python", "-m", "inference_gateway.mock_worker", "--name", "generic-worker", "--port", "8080"]
