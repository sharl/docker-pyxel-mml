FROM python:slim

ENV TZ=Asia/Tokyo
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get -y dist-upgrade && \
    apt-get install -y libsdl2-dev ffmpeg && \
    apt-get clean
COPY requirements.txt .
RUN pip install --upgrade -r requirements.txt --break-system-packages --root-user-action=ignore

RUN useradd -m mml

WORKDIR /home/mml
USER mml
COPY app.py /home/mml

ENTRYPOINT ["python", "app.py"]
