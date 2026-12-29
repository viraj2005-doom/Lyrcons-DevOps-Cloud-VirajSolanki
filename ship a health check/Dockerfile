FROM python:3.12-slim
WORKDIR /app
COPY app.py check.py ./
ARG VERSION=1.0.0
ENV APP_VERSION=$VERSION \
    APP_HOST=0.0.0.0 \
    APP_PORT=8000

USER 10001
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s --retries=3 \
    CMD python check.py http://127.0.0.1:8000/health "$APP_VERSION"

# 9. Start the application
CMD ["python", "app.py"] 
