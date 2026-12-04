FROM owasp/dependency-check:12.2.2 AS dependency_check
FROM ghcr.io/zaproxy/zaproxy:stable@sha256:9624669db72f54d86c4b46a7064518bd9bf79d8c61a4c31befa9923489f328af AS zap
FROM jenkins/jenkins:lts-jdk21
USER root
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-venv \
    && rm -rf /var/lib/apt/lists/*
COPY --from=dependency_check /usr/share/dependency-check /opt/dependency-check
COPY --from=zap /zap/ /opt/zap/
USER jenkins
RUN jenkins-plugin-cli --plugins workflow-aggregator git sonar
