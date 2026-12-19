# Перечень изменений (CHANGES)

## Добавленные файлы
- `flaskr/subscriptions.py` — Blueprint и логика подписок, отписок, валидации и выборки ленты.
- `flaskr/templates/subscriptions/feed.html` — шаблон страницы персональной ленты.
- `tests/test_subscriptions.py` — набор автоматизированных тестов pytest.
- `README.md`, `TASK.md`, `BASELINE.md`, `TESTING.md`, `docs/CHANGES.md`, `test-data/sample-subscriptions.json` — документация и тестовые наборы.

## Измененные файлы
- `flaskr/schema.sql` — добавлена таблица `subscriptions` с составным ключом и ограничением `CHECK (subscriber_id != author_id)`.
- `flaskr/__init__.py` — зарегистрирован Blueprint `subscriptions`.
- `flaskr/blog.py` — в контекст главной страницы передается множество `subscribed_ids`.
- `flaskr/templates/base.html` — добавлена ссылка «Моя лента» в навигационное меню.
- `flaskr/templates/blog/index.html` — добавлены кнопки «Подписаться» и «Отписаться» рядом с именем автора.
