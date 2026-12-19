FROM python:3.13-alpine3.23

EXPOSE 8000
WORKDIR /app

RUN apk add --no-cache postgresql16-dev gcc musl-dev

COPY requirements.txt /app/

RUN pip install -r /app/requirements.txt

COPY . /app/

ENTRYPOINT ["./entrypoint.sh"]
