FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV POETRY_VERSION=2.1.3
ENV PYTHONPATH=/app

# Set the working directory
WORKDIR /app

RUN apt-get update && apt-get install -y libpq-dev gcc && apt-get clean

# Install Poetry
RUN pip install "poetry==$POETRY_VERSION"

# Copy only requirements to cache them in docker layer
COPY . /app/

# Project initialization
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

RUN chmod +x /app/start.sh /app/prestart.sh

# Run the application
CMD ["./start.sh"]