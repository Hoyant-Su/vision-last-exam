FROM python:3.11-slim

RUN pip install --no-cache-dir \
    numpy \
    pillow \
    scipy

WORKDIR /workspace
COPY assets/sky_plates /workspace/sky_plates
COPY assets/fields.json /workspace/fields.json

CMD ["sleep", "infinity"]
