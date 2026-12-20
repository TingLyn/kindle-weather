FROM python:3.12-slim
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir pillow
WORKDIR /app
COPY render.py .
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh && mkdir -p public
EXPOSE 8080
CMD ["./entrypoint.sh"]
