FROM python:3.11-slim

RUN pip install --no-cache-dir \
    numpy \
    pillow \
    scipy

WORKDIR /workspace
COPY assets/images /workspace/images
COPY assets/manifest.json /workspace/manifest.json

CMD ["sleep", "infinity"]
