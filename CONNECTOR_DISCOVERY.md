# Paperform Connector — Discovery & API Specification

**Vendor:** Paperform  
**Catalog URL:** https://paperform.co  
**API Base URL:** `https://api.paperform.co/v1`  
**Authentication:** API Key (Bearer Token)

## Core Entities & Endpoints
формы (/forms), отправленные ответы (/forms/{id}/submissions), товары и прайсы, вебхуки

## Verified Read Operation
- **Эндпоинт проверки:** `GET /v1/forms`
- **Метод:** GET
- **Ожидаемый ответ:** HTTP 200 OK со структурой метаданных сущности.

## Rate Limits & Pagination
- Стандартная курсорная или offset/limit пагинация вендора.
- Обработка HTTP 429 Too Many Requests с экспоненциальным backoff.
- Защита от тайм-аутов: ограничение на сетевые запросы 15-30 секунд.
