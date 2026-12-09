# syntax=docker/dockerfile:1

# Image de base figée à la version de patch : un rebuild dans 6 mois donne la
# même chose. (Étape suivante possible : figer aussi le digest
# python:3.12.16-slim-trixie@sha256:..., immuable même si le tag est republié.)
ARG PYTHON_IMAGE=python:3.12.16-slim-trixie

# ---------------------------------------------------------------------------
# Étape 1 : "builder" -- installe les dépendances dans un virtualenv.
# ---------------------------------------------------------------------------
FROM ${PYTHON_IMAGE} AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# On copie requirements.txt SEUL avant le code : tant qu'il ne change pas,
# Docker réutilise cette couche en cache et ne réinstalle rien quand on ne
# modifie que le code.
COPY requirements.txt .
RUN pip install --require-virtualenv -r requirements.txt

# ---------------------------------------------------------------------------
# Étape 2 : image finale -- uniquement le venv et le code.
# pip, le cache, les fichiers temporaires du builder ne sont pas embarqués.
# ---------------------------------------------------------------------------
FROM ${PYTHON_IMAGE} AS runtime

# PYTHONUNBUFFERED : les logs partent immédiatement sur stdout au lieu
#   d'attendre qu'un tampon se remplisse (sinon `docker logs` semble muet).
# PYTHONDONTWRITEBYTECODE : pas de fichiers .pyc écrits à l'exécution
#   (le code est en lecture seule pour l'utilisateur applicatif).
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/opt/venv/bin:$PATH" \
    PORT=8000

# Utilisateur dédié, sans shell ni home, avec un UID numérique fixe.
# Numérique, car Kubernetes (securityContext.runAsNonRoot) ne peut vérifier
# qu'un UID, pas un nom.
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

COPY --from=builder /opt/venv /opt/venv
WORKDIR /srv
# Les fichiers appartiennent à root : l'utilisateur app peut les lire mais pas
# les modifier. Une faille dans l'application ne peut pas réécrire le code.
COPY playlist_api ./playlist_api

USER 10001:10001
EXPOSE 8000

# Forme "exec" (tableau JSON), pas forme shell : python est le PID 1 et
# reçoit directement SIGTERM. En forme shell, c'est /bin/sh qui le recevrait
# et ne le transmettrait pas : arrêt brutal par SIGKILL après le délai.
CMD ["python", "-m", "playlist_api"]
