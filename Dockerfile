FROM python:3.11-alpine3.19


EXPOSE 8000

RUN apk add --no-cache postgresql15-dev gcc musl-dev

WORKDIR /app
COPY requirements.txt /app/

RUN pip install -r /app/requirements.txt

COPY . /app/
RUN chown -R 1000:100 /app
USER 1000:1000

ENTRYPOINT ["./entrypoint.sh"]
