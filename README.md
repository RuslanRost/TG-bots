# Tourism Bots Monorepo

Монорепо на Python + `aiogram` с пятью Telegram-ботами:

1. `WineBot` - винный туризм
2. `EcoBot` - эко- и фермерский туризм
3. `ActiveBot` - активный и природный туризм
4. `CultureBot` - культурно-познавательный туризм
5. `YogaBot` - мини-сессии релакса и оздоровительный туризм
Общее для всех сервисов:

- один кодовый базис и единая Docker-сборка
- ProxyAPI в OpenAI-compatible режиме для анализа изображений
- встроенные сценарии-примеры, если пользователь не хочет отправлять фото
- отсутствие хранения персональных данных и базы пользователей

## Структура

```text
.
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
└── src/tourism_bots
    ├── app.py
    ├── config.py
    ├── models.py
    ├── profiles.py
    ├── proxy_api.py
    ├── rendering.py
    └── bots
        ├── wine.py
        ├── eco.py
        ├── active.py
        ├── culture.py
        └── yoga.py
```

## Локальный запуск

1. Скопируйте `.env.example` в `.env`
2. Заполните токены ботов и параметры ProxyAPI
3. Создайте виртуальное окружение
4. Установите пакет
5. Запустите нужные сервисы

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
copy .env.example .env
python -m tourism_bots.bots.wine
python -m tourism_bots.bots.eco
python -m tourism_bots.bots.active
python -m tourism_bots.bots.culture
python -m tourism_bots.bots.yoga
```

## Docker

```powershell
copy .env.example .env
docker compose up --build
```

Каждый сервис ожидает свой `TELEGRAM_BOT_TOKEN`, который подставляется из `.env`.

## ProxyAPI

Боты используют ProxyAPI по OpenAI-compatible схеме:

- `PROXYAPI_BASE_URL`
- `PROXYAPI_KEY`
- `PROXYAPI_MODEL`

По документации ProxyAPI для OpenAI-совместимого vision-запроса используется:

```env
PROXYAPI_BASE_URL=https://api.proxyapi.ru/openai/v1
PROXYAPI_MODEL=gpt-4o-mini
```

Клиент вызывает `POST /chat/completions` и передает изображение как `data:` URL. Если ProxyAPI не настроен, боты остаются запускаемыми, но анализ пользовательских фото не выполняется, и пользователю предлагаются встроенные примеры.

Документация:

- https://proxyapi.ru/docs/openai-compatible-api
- https://proxyapi.ru/docs/openai-vision

## Поведение

- `/start` показывает описание и примеры
- `/samples` повторно показывает набор сценариев
- пользователь может отправить фото как обычное изображение или как документ
- распознаются только несенситивные объекты сцены
- результаты возвращаются в виде краткой сегментации, факта, совета и мини-инфографики
