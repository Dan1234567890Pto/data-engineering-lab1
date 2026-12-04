FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt /tmp/requirements.txt
RUN echo "nameserver 8.8.8.8" > /etc/resolv.conf && pip install --no-cache-dir -r /tmp/requirements.txt
CMD ["tail", "-f", "/dev/null"]