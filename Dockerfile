# A&E Appetite Guide Generator - Docker Image
# Includes Django + Typst CLI + All Dependencies

FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Set work directory
WORKDIR /app

# Install system dependencies including Typst
RUN apt-get update && apt-get install -y \
    # Build essentials
    gcc \
    g++ \
    make \
    # Typst dependencies
    curl \
    ca-certificates \
    xz-utils \
    # Cleanup
    && rm -rf /var/lib/apt/lists/*

# Install Typst CLI from official GitHub releases
RUN curl -fsSL https://github.com/typst/typst/releases/download/v0.11.1/typst-x86_64-unknown-linux-musl.tar.xz \
    -o typst.tar.xz \
    && tar -xf typst.tar.xz \
    && mv typst-x86_64-unknown-linux-musl/typst /usr/local/bin/ \
    && rm -rf typst.tar.xz typst-x86_64-unknown-linux-musl \
    && chmod +x /usr/local/bin/typst

# Verify Typst installation
RUN typst --version

# Copy requirements file
COPY requirements.txt /app/

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy project files
COPY . /app/

# Create media directories
RUN mkdir -p /app/media/quotes /app/media/applications /app/media/ae_guides

# Collect static files (will be done at runtime)
# RUN python manage.py collectstatic --noinput

# Expose port
EXPOSE 8000

# Run migrations and start server
CMD python manage.py migrate && \
    python manage.py runserver 0.0.0.0:8000
