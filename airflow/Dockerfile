FROM python:3.11-slim

RUN apt-get update && apt-get install -y git && \
    pip install --no-cache-dir \
    dbt-core==1.9.* \
    dbt-postgres==1.9.*

WORKDIR /usr/app