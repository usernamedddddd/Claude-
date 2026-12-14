FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml ./
COPY dropship ./dropship
COPY samples ./samples
RUN pip install --no-cache-dir . && useradd -m app && mkdir /data && chown app /data
USER app
ENV DROPSHIP_DB=/data/dropship.db
EXPOSE 8000
CMD ["dropship", "serve", "--host", "0.0.0.0", "--port", "8000"]
