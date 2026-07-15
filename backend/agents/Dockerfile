FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/
ENV PYTHONPATH=/app

ARG AGENT_MODULE
ENV AGENT_MODULE=${AGENT_MODULE}

CMD python -m ${AGENT_MODULE}
