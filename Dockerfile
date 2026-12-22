# Étape 1 : installation des dépendances (même Python 3.11 que l'image finale)
FROM python:3.11-slim-bookworm AS builder
COPY app/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --target=/deps -r /tmp/requirements.txt

# Étape 2 : image finale sans shell ni pip, utilisateur non root
FROM gcr.io/distroless/python3-debian12:nonroot
WORKDIR /srv
COPY --from=builder /deps /deps
COPY app/app.py .
ENV PYTHONPATH=/deps
# Déclaré en fin de fichier : un nouveau SHA ne casse pas le cache des couches au-dessus
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}
EXPOSE 8080
ENTRYPOINT ["/usr/bin/python3", "-m", "gunicorn", "--bind=0.0.0.0:8080", "app:app"]
