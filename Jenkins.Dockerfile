FROM owasp/dependency-check:12.2.2 AS dependency_check
FROM jenkins/jenkins:lts-jdk21
USER root
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-venv \
    && rm -rf /var/lib/apt/lists/*
COPY --from=dependency_check /usr/share/dependency-check /opt/dependency-check
USER jenkins
RUN jenkins-plugin-cli --plugins workflow-aggregator git sonar
