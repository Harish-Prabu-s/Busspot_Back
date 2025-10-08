FROM library/python:3.12-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y \
        --no-install-recommends \
        build-essential \
        python3-dev \
        ca-certificates \
        curl \
        default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

RUN python manage.py makemigrations
RUN python manage.py migrate

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
USER nobody