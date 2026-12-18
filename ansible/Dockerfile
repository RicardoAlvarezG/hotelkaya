FROM python:3.13-slim

ARG SESSION_MANAGER_VERSION=1.2.896.0

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       ca-certificates \
       curl \
       gnupg \
       gpgv \
    && rm -rf /var/lib/apt/lists/*

COPY session-manager-plugin.asc /tmp/ssm-key.asc

RUN set -eux; \
    url="https://s3.amazonaws.com/session-manager-downloads/plugin/${SESSION_MANAGER_VERSION}/ubuntu_64bit/session-manager-plugin.deb"; \
    curl --fail --silent --show-error --location \
        "$url" -o /tmp/ssm.deb; \
    curl --fail --silent --show-error --location \
        "${url}.sig" -o /tmp/ssm.deb.sig; \
    gpg --batch --show-keys --with-colons /tmp/ssm-key.asc \
        | grep -F "7959637124CE093AD501D47A2C4D4AFF6F6757EE"; \
    gpg --batch --dearmor \
        --output /tmp/ssm-keyring.gpg /tmp/ssm-key.asc; \
    gpgv --keyring /tmp/ssm-keyring.gpg \
        /tmp/ssm.deb.sig /tmp/ssm.deb; \
    dpkg -i /tmp/ssm.deb; \
    test "$(session-manager-plugin --version)" = "$SESSION_MANAGER_VERSION"; \
    rm -f /tmp/ssm.deb /tmp/ssm.deb.sig \
        /tmp/ssm-key.asc /tmp/ssm-keyring.gpg

COPY requirements.txt /tmp/requirements.txt
COPY requirements.yml /tmp/requirements.yml

RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && ansible-galaxy collection install \
       -r /tmp/requirements.yml \
       -p /usr/share/ansible/collections

RUN groupadd --gid 10001 ansible \
    && useradd --uid 10001 --gid 10001 \
       --create-home --shell /bin/bash ansible

WORKDIR /workspace

USER ansible

CMD ["ansible", "--version"]