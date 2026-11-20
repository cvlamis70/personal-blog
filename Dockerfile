# ---- Stage 1: build the React (TypeScript) front-end ----
FROM node:22-alpine AS frontend

WORKDIR /django-blog/frontend

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
# Vite writes the bundle to ../static/frontend (i.e. /django-blog/static/frontend)
RUN npm run build


# ---- Stage 2: Django application (unchanged) ----
FROM python:latest

# prevent python from writting .pyc files
ENV PYTHONDONTWRITEBYTECODE=1
# ensure python output is sent directly to the terminal without buffering
ENV PYTHONUNBUFFERED=1

WORKDIR /django-blog

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

# add the compiled front-end bundle from stage 1
COPY --from=frontend /django-blog/static/frontend ./static/frontend

COPY entrypoint.sh /entrypoint.sh

# Ensure correct line endings for entrypoint.sh
RUN apt-get update && apt-get install -y dos2unix && dos2unix /entrypoint.sh

RUN chmod +x /entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
