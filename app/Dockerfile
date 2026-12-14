# Образ сервиса readings: только стандартная библиотека, непривилегированный пользователь
FROM python:3.12-alpine
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    APP_PORT=8124 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
LABEL org.bstu.course="RSIOT" \
      org.bstu.variant="44" \
      org.bstu.slug="230263-v44"
WORKDIR /app
COPY app.py .
USER 10001:10001
EXPOSE 8124
CMD ["python", "app.py"]
