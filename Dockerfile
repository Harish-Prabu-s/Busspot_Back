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
# Use official Python slim image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy requirements first (to leverage Docker cache)
COPY requirements.txt /app/

# Install system dependencies required for mysqlclient and uwsgi
RUN apt-get update && apt-get install -y \
    build-essential \
    default-libmysqlclient-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip to latest version
RUN pip install --upgrade pip

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . /app

# Expose the port your Django app will run on
EXPOSE 8000

# Run Django using Gunicorn (production-ready WSGI server)
CMD ["gunicorn", "busspot.wsgi:application", "--bind", "0.0.0.0:8000"]
