FROM python:3.12-slim
RUN pip install --no-cache-dir evennia==6.1.0
ENV DATA_DIR=/data GAME_FILES=/game_files
COPY docker/start.sh /usr/local/bin/start-warehouse
RUN chmod +x /usr/local/bin/start-warehouse
CMD ["start-warehouse"]
