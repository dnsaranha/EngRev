FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends apktool android-sdk-platform-tools && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY pyproject.toml README.md ./
COPY engrev ./engrev
RUN pip install --no-cache-dir ".[analysis,traffic]"
EXPOSE 8000 8080
CMD ["uvicorn", "engrev.web:app", "--host", "0.0.0.0", "--port", "8000"]
