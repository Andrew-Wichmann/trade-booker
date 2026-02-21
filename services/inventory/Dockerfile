FROM python:3.13-slim

WORKDIR /service

COPY ./services/inventory/requirements.txt .
COPY ./contracts ./contracts
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install ./contracts

COPY ./services/inventory/app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
