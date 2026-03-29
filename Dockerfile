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

# Run the python app using uv
CMD ["uv", "run", "python", "-u", "main.py"]
