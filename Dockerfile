# PyTorch base image with CUDA — avoids reinstalling a multi-GB torch wheel
FROM pytorch/pytorch:2.4.0-cuda12.4-cudnn9-runtime

# System deps:
#   libsndfile1  → soundfile / sf.read
#   ffmpeg       → librosa audio decoding
#   build-essential → any C extensions in pip packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsndfile1 \
    ffmpeg \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies first (layer-cached unless requirements change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY translator.py .

# Streamlit config — disable browser launch and CORS in container
RUN mkdir -p /root/.streamlit && printf '\
[server]\n\
headless = true\n\
port = 8501\n\
enableCORS = false\n\
enableXsrfProtection = false\n' > /root/.streamlit/config.toml

EXPOSE 8501

CMD ["streamlit", "run", "translator.py"]
