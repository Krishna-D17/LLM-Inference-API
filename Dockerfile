FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

# Install normal packages first
RUN pip install --no-cache-dir -r requirements.txt

# Install torch separately from CPU index
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# Pre-download model
RUN python -c "from transformers import pipeline; pipeline('text2text-generation', model='google/flan-t5-small')"

COPY app/ .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]