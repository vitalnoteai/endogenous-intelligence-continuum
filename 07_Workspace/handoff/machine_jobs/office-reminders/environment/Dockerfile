FROM python:3.12-slim
WORKDIR /app
COPY office.py state.json /srv/
COPY start.sh /srv/start.sh
RUN chmod +x /srv/start.sh
ENTRYPOINT ["/srv/start.sh"]
