ARG REGISTRY
ARG IMAGE
FROM public.ecr.aws/f5d0h3e1/python-base-image:embedding-python3.10
ARG GIT_TOKEN
ENV GIT_TOKEN=${GIT_TOKEN}
LABEL maintainer = "binod.adhikari.treeleaf@gmail.com"
LABEL description="IRIS API Service"
LABEL version="1.0"
LABEL vendor="Treeleaf"


ARG GRPC_HEALTH_PROBE_VERSION=v0.3.2
ENV GRPC_HEALTH_PROBE_VERSION=$GRPC_HEALTH_PROBE_VERSION

RUN wget -qO/bin/grpc_health_probe https://github.com/grpc-ecosystem/grpc-health-probe/releases/download/${GRPC_HEALTH_PROBE_VERSION}/grpc_health_probe-linux-amd64 && \
    chmod +x /bin/grpc_health_probe

WORKDIR /app
RUN mkdir -p /data
COPY . /app

RUN cd /app && pip install --upgrade pip && pip install packaging==23.2 && pip install -r requirements.txt
RUN pip install numpy==1.24.3
ENV APP_ARGS=" --config config.ini --logging logging.ini"
ENV PYTHONPATH=/app

EXPOSE 9080
CMD "python" "faceenhancer/main.py" $APP_ARGS
