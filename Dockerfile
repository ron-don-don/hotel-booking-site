FROM python:3.12-slim
WORKDIR /app
COPY ./service/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /app/requirements.txt
COPY . .

CMD alembic upgrade head && python3 -m service.main