FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt /tmp/requirements.txt
COPY wheels /tmp/wheels
RUN pip install --no-cache-dir --no-index --find-links=/tmp/wheels -r /tmp/requirements.txt
ENTRYPOINT ["dbt"]