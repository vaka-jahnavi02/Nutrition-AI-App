# -----------------------------
# Base Image
# -----------------------------
    FROM python:3.10-slim

    # -----------------------------
    # Set working directory
    # -----------------------------
    WORKDIR /app
    
    # -----------------------------
    # Install system dependencies
    # -----------------------------
    RUN apt-get update && apt-get install -y \
        build-essential \
        curl \
        && rm -rf /var/lib/apt/lists/*
    
    # -----------------------------
    # Copy project files
    # -----------------------------
    COPY . .
    
    # -----------------------------
    # Install Python dependencies
    # -----------------------------
    RUN pip install --no-cache-dir --upgrade pip && \
        pip install --no-cache-dir -r requirements.txt
    
    # -----------------------------
    # Expose ports
    # -----------------------------
    EXPOSE 8000
    EXPOSE 8501
    
    # -----------------------------
    # Start both backend + frontend
    # -----------------------------
    CMD ["sh", "-c", "uvicorn api:app --host 0.0.0.0 --port 8000 & while ! curl -s http://localhost:8000 > /dev/null; do sleep 2; done && streamlit run front.py --server.port 8501 --server.address 0.0.0.0"]