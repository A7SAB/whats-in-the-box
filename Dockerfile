# Pin these to digests in production if you need fully repeatable builds.
ARG PYTHON_IMAGE=python:3.13-slim-trixie
FROM ${PYTHON_IMAGE} AS packages
COPY requirements.txt /tmp/requirements.txt
# Hashes in the lock file make pip refuse anything that was tampered with.
RUN python -m venv /venv && /venv/bin/pip install --no-cache-dir --require-hashes --only-binary :all: -r /tmp/requirements.txt \
 && /venv/bin/pip uninstall --yes --quiet pip

FROM ${PYTHON_IMAGE}
# pg_dump, pg_restore and psql: Debian 13 ships version 17, the same as the db service.
# Pango and HarfBuzz lay out the text in PDF reports and labels; DejaVu covers scripts
# that the bundled fonts lack.
RUN apt-get update \
 && apt-get install -y --no-install-recommends postgresql-client libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fonts-dejavu-core \
 && rm -rf /var/lib/apt/lists/*
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app \
 && install -d -o app -g app -m 0750 /data/media /data/backups
COPY --from=packages /venv /venv
COPY src /app
COPY licenses /licenses
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    MEDIA_ROOT=/data/media BACKUP_ROOT=/data/backups STATIC_ROOT=/srv/static
WORKDIR /app
# Nothing is installed while the application runs, so pip only adds packages to keep patched.
RUN /usr/local/bin/python -m pip uninstall --yes --quiet --root-user-action=ignore pip \
 && rm -rf /usr/local/lib/python3*/ensurepip /usr/local/bin/pip* /root/.cache \
 && ! /usr/local/bin/python -c "import pip" 2>/dev/null && ! /venv/bin/python -c "import pip" 2>/dev/null
# Throwaway values: collectstatic needs settings to load, not real secrets.
RUN MEDIA_ROOT=/tmp/build DJANGO_SECRET_KEY=build FIELD_ENCRYPTION_KEY=build DB_PASSWORD=build python manage.py collectstatic --noinput -v 0 \
 && rm -rf /tmp/build \
 && python -m compileall -q /app \
 && chmod -R a+rX /app /srv/static /licenses
USER app
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--config", "/app/config/gunicorn.py"]
