FROM python:3.11-slim

# Install dependencies
RUN apt-get update && apt-get install -y \
    wget curl unzip fonts-liberation libappindicator3-1 \
    libasound2 libatk-bridge2.0-0 libgtk-3-0 libnss3 libxss1 libxtst6 xdg-utils

COPY requirements.txt .
RUN pip install -r requirements.txt && playwright install

COPY . /app
WORKDIR /app

CMD ["python", "main.py"]

