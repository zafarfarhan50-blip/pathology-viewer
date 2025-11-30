FROM python:3.11-slim

# Install required system libs for pyvips + openslide
RUN apt-get update && apt-get install -y --no-install-recommends \
    libvips \
    libtiff6 \
    libjpeg62 \
    libopenjp2-7 \
    openslide-tools \
    libopenslide-dev \
    libglib2.0-0 \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

ENV PORT=8080
EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]

