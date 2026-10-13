# Безопасность

- Credentials только в server env / secret manager.
- SSRF: allow-list хостов, запрет credentials в URL, только http(s).
- Rate limiting на `/run`.
- Ограничение размера ответа.
- Валидация параметров по allow-list демо-объектов.
- Маскирование секретов в API-представлении.
- В production нет скрытого mock fallback (`ALLOW_MOCK_MODE=false`).
- Секреты не логируются аналитикой.
