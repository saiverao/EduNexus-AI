FROM python:3.14-slim
WORKDIR /app
COPY requirements-lock.txt .
RUN pip install --no-cache-dir -r requirements-lock.txt
COPY . .
RUN python -m ml.train_model && useradd --create-home edunexus && mkdir -p /app/instance && chown -R edunexus:edunexus /app
USER edunexus
ENV APP_ENV=production PORT=5000
EXPOSE 5000
CMD ["python", "-m", "scripts.serve"]
