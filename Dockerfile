FROM python:3.11-slim

LABEL maintainer="Renasource <contact@renasource.jo>"
LABEL description="SBOM Validator for Jordan Regulatory Framework"

WORKDIR /app

# Install system dependencies for weasyprint (PDF generation)
RUN apt-get update && apt-get install -y \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libharfbuzz-subset0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY sbom_validator/ ./sbom_validator/
COPY setup.py .
COPY README.md .
COPY LICENSE .

# Install the package
RUN pip install -e .

# Create directory for SBOM files
WORKDIR /sboms

ENTRYPOINT ["sbom-validate"]
CMD ["--help"]
