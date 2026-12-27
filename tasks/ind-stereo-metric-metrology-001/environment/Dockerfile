FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    numpy \
    pillow \
    opencv-python-headless \
    scipy

WORKDIR /workspace
COPY assets/stereo_pairs /workspace/stereo_pairs
COPY assets/scenes.json /workspace/scenes.json

CMD ["sleep", "infinity"]
