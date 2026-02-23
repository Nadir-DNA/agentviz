# AgentViz Dockerfile
FROM python:3.12-slim as backend

WORKDIR /app

# Install deps
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e ".[dev]"

# Copy backend
COPY api/ api/
COPY core/ core/
COPY systems/ systems/
COPY config/ config/

# Frontend stage  
FROM node:22-alpine as frontend-build
WORKDIR /app
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Final stage
FROM python:3.12-slim
WORKDIR /app

COPY --from=backend /app /app
COPY --from=frontend-build /app/dist /app/frontend/dist

EXPOSE 8765

CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8765"]