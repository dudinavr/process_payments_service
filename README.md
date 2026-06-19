# Payment Processing Service

Тестовое задание: сервис обработки платежей с использованием FastAPI, PostgreSQL, RabbitMQ и Outbox Pattern.

## Архитектура

Сервис состоит из следующих компонентов:

* FastAPI API
* PostgreSQL
* RabbitMQ
* Publisher Worker
* Consumer Worker
* Alembic миграции

### Схема работы

```text
POST /payments
        │
        ▼
   payments
        │
        ▼
 outbox_events
        │
        ▼
    Publisher
        │
        ▼
    RabbitMQ
        │
        ▼
    Consumer
        │
        ▼
 PaymentProcessor
        │
        ▼
Webhook notification
```

### Основные возможности

* Создание платежей
* Получение информации о платеже
* Idempotency-Key для обеспечения защиты от дублей
* Outbox Pattern
* RabbitMQ очереди
* Retry логика
* Dead Letter Queue (DLQ)
* Webhook уведомления

# Запуск проекта

## 1. Запуск Docker окружения

```bash
docker compose up --build
```

## Создание платежа

### Request

```http
POST /api/v1/payments
```

Headers:

```http
X-API-Key: secret-api-key
Idempotency-Key: payment-123
```

Body:

```json
{
  "amount": 100,
  "currency": "RUB",
  "description": "Test payment",
  "meta": {
    "order_id": "123"
  },
  "webhook_url": "https://example.com/webhook"
}
```

### Response

```json
{
  "id": 1,
  "status": "pending",
  "amount": "100",
  "currency": "RUB",
  "created_at": "2026-06-19T07:33:50.649499Z"
}
```

---

## Получение платежа

### Request

```http
GET /api/v1/payments/1
```

Headers:

```http
X-API-Key: secret-api-key
```

### Response

```json
{
  "id": 1,
  "status": "succeeded",
  "amount": "100.00",
  "currency": "RUB",
  "created_at": "2026-06-19T07:33:50.649499Z"
}
```

В ответах обоих роутов возвращается минимальное количество информации. Предполагаю, что такого ответа достаточно для понимания, что платеж записан в базу. Остальные данные скрываются в целям безопасности. Однако, при необходимости можно расширить схемы Pydantic, добавив туда нужные поля, поскольку сама функция возвращает объект из БД.

---

# Очереди RabbitMQ

Основная очередь:

```text
payments.new
```

Retry очередь:

```text
payments.retry
```

Dead Letter Queue:

```text
payments.dlq
```

---

# Outbox Pattern

При создании платежа в рамках одной транзакции:

1. Создаётся запись в таблице `payments`
2. Создаётся запись в таблице `outbox_events`

Publisher периодически читает события из `outbox_events` и публикует их в очередь RabbitMQ.

---

# Retry логика

Consumer повторно пытается обработать сообщение в случае ошибки (до 3 попыток).

Уведомление на Webhook отправляется повторно в случае ошибки с экспоненциальной задержкой.

После исчерпания лимита попыток сообщение отправляется в Dead Letter Queue.

---

# Docker Compose

Состав окружения:

* postgres
* rabbitmq
* api
* publisher
* consumer

---
