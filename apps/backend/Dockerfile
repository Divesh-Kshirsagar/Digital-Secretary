FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Install uv for fast dependency resolution and installation
RUN pip install uv

# Copy only requirements first to leverage Docker cache
COPY pyproject.toml uv.lock ./

# Install dependencies (creates .venv in the container)
RUN uv sync --frozen

# Copy the rest of the application
COPY . .

EXPOSE 8000

# Start Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
