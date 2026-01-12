FROM python:3.13.11-slim
ARG USER=appuser
ARG USERHOME=/home/$USER
ARG APP=/app
ARG SRCDIR=$APP/src

ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=UTC \
    DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PATH=$USERHOME/.local/bin:$PATH \
    PYTHONPATH=$SRCDIR

RUN useradd --system --user-group --home $USERHOME -s /bin/bash $USER && \
    mkdir $USERHOME && chown -R $USER $USERHOME && \
    mkdir -p $SRCDIR && chown -R $USER $SRCDIR

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    tini

USER $USER

RUN pip3 install ipykernel ipywidgets
COPY requirements.txt $APP/requirements.txt
RUN pip3 install --no-cache-dir -r $APP/requirements.txt

COPY src $APP/src
WORKDIR $APP/src
EXPOSE 8000
ENTRYPOINT ["/usr/bin/tini", "--", "chainlit", "run", "main.py", "-w", "--host", "0.0.0.0"]
