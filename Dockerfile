# Container for Render (render.yaml) or Hugging Face Spaces; works on any Docker host.
FROM python:3.13-slim

# Spaces run the container as user 1000
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH PYTHONUNBUFFERED=1
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user . .

EXPOSE 7860
# Render passes the port in $PORT; 7860 is the Hugging Face default.
# One worker keeps uploaded files in one process; threads handle concurrent visitors.
CMD ["sh", "-c", "gunicorn app:server --bind 0.0.0.0:${PORT:-7860} --workers 1 --threads 8 --timeout 180"]
