FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Install postgres client dependencies and build tools if necessary
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency files first
COPY pyproject.toml uv.lock ./

# Install packages using uv
RUN uv sync --frozen

# Remove build deps after install to keep image clean
RUN apt-get purge -y --auto-remove gcc

# Copy the rest of the application
COPY . .

EXPOSE 8000

# Default to run Django server. For the scraper, we'll override this in docker-compose.yml
CMD ["uv", "run", "python", "manage.py", "runserver", "0.0.0.0:8000"]
