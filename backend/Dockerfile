# 1. Use the official Python base image (slim version)
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 2. Install system dependencies required for Playwright and general build tools
# We perform an update first to ensure package lists are current
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# 3. Copy requirements.txt and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Run playwright install chromium (with system dependencies)
# --with-deps installs the necessary OS libraries for Chromium
RUN playwright install --with-deps chromium

# Copy the rest of the application code
COPY . .

# 5. Expose port 8000
EXPOSE 8000

# 6. Command to run the app with Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
