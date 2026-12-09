FROM python:3.13.14-slim-bookworm@sha256:67a1e1f215ccda113cfc024e8639049257e88f273898f595b61476d128d387e8
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 SOVEREIGN_DB=/data/sovereign.sqlite3
WORKDIR /app
COPY docs/architecture/linux-cp313.lock /app/dependencies.lock
RUN python -m pip install --disable-pip-version-check --no-cache-dir --require-hashes --only-binary=:all: -r dependencies.lock && python -m pip check
COPY sovereign /app/sovereign
COPY docs/research/fixtures /app/docs/research/fixtures
COPY docs/security/phase-5-results.json /app/docs/security/phase-5-results.json
RUN install -d -m 0700 -o 10001 -g 10001 /data
USER 10001:10001
EXPOSE 8765
CMD ["sh", "-c", "python -m sovereign migrate && exec python -m sovereign serve --container"]
