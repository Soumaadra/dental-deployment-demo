FROM python:3.12.8-slim
WORKDIR /app
RUN useradd --uid 10001 --create-home demo && mkdir /data && chown demo:demo /data
COPY --chown=demo:demo app ./app
USER demo
ENV DB_PATH=/data/plans.db PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=5 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health',timeout=2)"
CMD ["python", "-m", "app.main"]
