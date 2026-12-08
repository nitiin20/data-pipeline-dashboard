# Start from an official small Python image
FROM python:3.12-slim

# All following commands run inside /app in the container
WORKDIR /app

# Don't write .pyc files; show print() output immediately in logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/tmp

# Install packages first (Docker caches this layer, so rebuilds are faster)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code and data
COPY etl/ etl/
COPY api/ api/
COPY frontend/ frontend/
COPY data/ data/

# Run as a non-root user (more secure; OpenShift requires non-root)
USER 1001

EXPOSE 8080

# Default command: start the API with gunicorn on port 8080
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "api.app:app"]
