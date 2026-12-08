# WE LOOK LeadFinder — MVP 0.1

Локальный прототип для поиска компаний во Вьетнаме и сбора **публично опубликованных** контактов.

## Что умеет первая версия

- Формирует поисковые запросы по категориям и городам.
- Запускает `gosom/google-maps-scraper` через Docker.
- Сохраняет исходный CSV Google Maps.
- Нормализует записи и удаляет очевидные дубликаты.
- Посещает официальный сайт компании (если он указан) и ищет публичные ссылки на Facebook, Instagram, Zalo и WhatsApp.
- Формирует Excel с компаниями, каналами связи и URL источников.

**Важно:** наличие ссылки `wa.me` или номера телефона само по себе не подтверждает, что номер зарегистрирован в WhatsApp. MVP фиксирует только найденную публичную ссылку. Аналогично для Zalo. Не выполняется вход в соцсети, обход авторизации, сбор закрытых профилей или автоматическая рассылка.

## Требования

- Windows 10/11, macOS или Linux
- Python 3.11+
- Docker Desktop (запущен)
- Интернет

## Быстрый запуск (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m welook_leadfinder --city "Da Lat" --categories "hotels,motorbike rental,restaurants" --depth 1
```

Для macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m welook_leadfinder --city "Da Lat" --categories "hotels,motorbike rental,restaurants" --depth 1
```

Результаты появятся в `data/output/`.

## Несколько городов

```powershell
python -m welook_leadfinder --cities "Da Lat,Nha Trang,Da Nang,Ho Chi Minh City,Hanoi" --categories "hotels,motorbike rental,restaurants" --depth 1
```

## Что собирается

| Поле | Источник |
|---|---|
| Название, категория, адрес, телефон, сайт | Google Maps Scraper |
| Facebook, Instagram, Zalo, WhatsApp | Публичные ссылки на официальном сайте компании |
| Источник карточки | URL Google Maps |
| Источник соцссылки | URL страницы сайта, на которой обнаружена ссылка |

Пустое поле означает, что источник не предоставил значение или оно не было обнаружено. Это не означает, что у бизнеса такого канала нет.

## Ограничения MVP

1. Google Maps не является полным реестром компаний; выдача зависит от запросов, языка, региона и ограничений источника.
2. Поиск соцсетей в этой версии ограничен ссылками, опубликованными на сайте компании. Поиск по всему Facebook/Instagram/Zalo не выполняется.
3. Zalo и WhatsApp требуют особенно аккуратной верификации. Не генерируем ссылку WhatsApp из телефонного номера автоматически.
4. Соблюдайте применимые законы, условия источников и правила платформ. Используйте данные для уместного делового контакта, учитывайте просьбы не связываться повторно.
5. Перед широким запуском проверьте актуальные условия использования Google Maps и применимость выбранного способа сбора.

## Структура

```text
src/welook_leadfinder/
  __init__.py
  __main__.py
  cli.py
  scraper.py
  normalize.py
  enrich.py
  export.py
config/
  cities.txt
  categories.txt
data/
  input/
  output/
```

## Следующие версии

- v0.2: отдельный поиск публичных страниц по поисковым системам с сохранением URL-доказательств.
- v0.3: PostgreSQL, интерфейс и статусы CRM.
- v0.4: ручная проверка контактов и отчёт качества по городам/категориям.

## Лицензирование

Этот прототип — самостоятельный код. `gosom/google-maps-scraper` является отдельным внешним проектом; проверьте его актуальную лицензию и условия использования перед развёртыванием.
