# VetCare — Информационная система ветеринарной клиники

Веб-приложение на языке Python для автоматизации работы ветеринарной клиники: онлайн-запись на приём, ведение электронной медицинской карты питомца (ЭМКП), учёт графика вакцинации и врачебных назначений.

Проект выполняется в рамках практической работы по специальности **09.02.07 «Информационные системы и программирование»** (группа **ИСП 431**, студент **Ундун С. А.**).

**Текущий статус:** `Релиз v1.0.0 + Full-Stack Web UI & SQLite` — подключены веб-интерфейс (**FastAPI + Jinja2 + CSS/JS**), постоянная база данных **SQLiteStorage**, загрузка `.env`, защита от записи в прошлое, улучшенный ролевой CLI (`--db`, выбор `1..N`), материалы защиты (День 15) и отчёт независимой экспертизы (День 16). Все **90 автотестов** и линтер `Ruff` (`0` замечаний) проходят в CI.

---

## Решаемая проблема и цели разработки

### Проблема
Во многих небольших и средних ветеринарных клиниках запись клиентов ведётся в бумажных журналах или таблицах Excel, а история болезней и прививок хранится разрозненно. Это приводит к накладкам в расписании врачей, потере информации о прошлых назначениях и пропуску сроков ревакцинации.

### Цели разработки
- Объединить запись на приём, ведение электронных карт питомцев и календарь прививок в едином веб-интерфейсе.
- Исключить двойное бронирование временных слотов за счёт серверной валидации расписания.
- Обеспечить прозрачный и безопасный доступ к медицинским данным с разграничением прав (RBAC).

---

## Основные возможности

- Регистрация владельцев, аутентификация и ролевой доступ (`RBAC`) для 4 категорий пользователей.
- Ведение электронной медицинской карты питомца (кличка, вид, порода, вес, аллергии, история визитов).
- Онлайн-запись на приём с отображением только свободных слотов выбранного врача.
- Управление записями в регистратуре: подтверждение, перенос на другой слот и отмена.
- Оформление врачом протокола приёма, клинического диагноза и листа назначений.
- Журнал вакцинации с автоматическим расчётом плановой даты следующей прививки и подсветкой сроков.
- Поиск и фильтрация карт питомцев и расписания по врачу, дате и статусу.

---

## Используемые технологии

- **Язык программирования:** Python 3.12+ (`StrEnum`, `dataclasses`, `sqlite3`)
- **Веб-фреймворк:** FastAPI + Uvicorn + Jinja2
- **База данных:** Встроенный потокобезопасный `SQLiteStorage` (`sqlite3`, сохранение в `vetcare.db`)
- **Фронтенд:** HTML5, адаптивный CSS3, клиентский JavaScript (`/api/slots`)
- **Безопасность:** `PBKDF2-HMAC-SHA256` (`100 000` итераций) со случайной солью, `HttpOnly` cookie-сессии
- **Тестирование и качество:** `pytest`, `pytest-cov`, `httpx` (`TestClient`), `ruff`

---

## Роли пользователей

| Роль | Назначение |
| :--- | :--- |
| **Администратор** | Настройка графиков врачей, ведение справочников услуг и вакцин, подтверждение/перенос/отмена записей |
| **Ветеринарный врач** | Просмотр рабочего расписания, заполнение протоколов осмотра, назначений и сведений о прививках |
| **Владелец питомца** | Управление карточками своих питомцев, онлайн-запись, отмена своих визитов, просмотр назначений и прививок |
| **Гость** | Просмотр перечня услуг, списка специалистов, режима работы клиники и регистрация в системе |

---

## Документация проекта

- **Пользовательская и установочная документация (День 14):**
  - [Руководство пользователя (`docs/USER_GUIDE.md`)](docs/USER_GUIDE.md)
  - [Инструкция по установке и настройке (`docs/INSTALLATION_GUIDE.md`)](docs/INSTALLATION_GUIDE.md)
  - [Диагностика и устранение ошибок (`docs/TROUBLESHOOTING.md`)](docs/TROUBLESHOOTING.md)
- [Стандарты кодирования (`CODING_STANDARDS.md`)](docs/CODING_STANDARDS.md)
- **Инспекция кода и рефакторинг Дня 11:**
  - [Чек-лист инспекции (`CODE_REVIEW_CHECKLIST.md` — 30 пунктов)](docs/CODE_REVIEW_CHECKLIST.md)
  - [Отчёт об инспекции и статическом анализе (`CODE_REVIEW_REPORT.md`)](docs/CODE_REVIEW_REPORT.md)
  - [Отчёт о рефакторинге (`REFACTORING_REPORT.md`)](docs/REFACTORING_REPORT.md)
- **Управление версиями и релиз v1.0.0 (День 13):**
  - [Регламент ветвления Git Flow (`docs/GIT_WORKFLOW.md`)](docs/GIT_WORKFLOW.md)
  - [История изменений (`CHANGELOG.md`)](CHANGELOG.md)
  - [Примечания к релизу и локальный запуск (`docs/RELEASE_NOTES.md`)](docs/RELEASE_NOTES.md)
- **Оценка качества ПО по метрикам Дня 12 (`docs/metrics/`):**
  - [План метрик (`METRICS_PLAN.md` — 12 метрик)](docs/metrics/METRICS_PLAN.md)
  - [Метрики кода и сложность (`CODE_METRICS.md`)](docs/metrics/CODE_METRICS.md)
  - [Отчёт о производительности (`PERFORMANCE_REPORT.md`)](docs/metrics/PERFORMANCE_REPORT.md)
  - [Оценка UX (`UX_REPORT.md`)](docs/metrics/UX_REPORT.md)
  - [Сводная оценка качества (`QUALITY_ASSESSMENT.md`)](docs/metrics/QUALITY_ASSESSMENT.md)
- [Спецификация требований (FR и NFR)](docs/requirements.md)
- [Диаграмма вариантов использования (Use Case) и сценарии](docs/use-case.md)
- [UML-диаграмма Use Case (PNG)](docs/use-case-diagram.png)
- **Тестовая документация Дней 8–10 (`docs/testing/`):**
  - [Стратегия тестирования (`TEST_STRATEGY.md`)](docs/testing/TEST_STRATEGY.md)
  - [Тестовые сценарии (`TEST_SCENARIOS.md` — 12 сценариев)](docs/testing/TEST_SCENARIOS.md)
  - [Тест-кейсы (`TEST_CASES.md` — 18 кейсов)](docs/testing/TEST_CASES.md)
  - [Матрица трассируемости и покрытие (`TRACEABILITY_MATRIX.md`)](docs/testing/TRACEABILITY_MATRIX.md)
  - [Отчёт о выполнении ручного тестирования (`TEST_EXECUTION_REPORT.md`)](docs/testing/TEST_EXECUTION_REPORT.md)
  - [Журнал баг-репортов и классификация (`BUG_REPORTS.md` — 5 дефектов)](docs/testing/BUG_REPORTS.md)
  - [Отчёт по модульному тестированию (`UNIT_TEST_REPORT.md`)](docs/testing/UNIT_TEST_REPORT.md)
  - [Отчёт по покрытию кода и CI (`COVERAGE_REPORT.md`)](docs/testing/COVERAGE_REPORT.md)
  - Скриншоты тестирования и GitHub Actions: `docs/testing/screenshots/`
- [Конфигурация CI GitHub Actions (`.github/workflows/tests.yml`)](.github/workflows/tests.yml)
- **Материалы защиты проекта (`presentation/` — День 15):**
  - [Презентация защиты проекта (`Project_Presentation.pptx` — 15 слайдов)](presentation/Project_Presentation.pptx)
  - [Текст выступления по слайдам (`Speech.docx` — ~8 мин 40 сек)](presentation/Speech.docx)
  - [Подготовка к вопросам комиссии (`Defense_Questions.docx` — 18 вопросов)](presentation/Defense_Questions.docx)
- **Комплект диаграмм Дня 3 (`docs/diagrams/`):**
  - UML: [class.png](docs/diagrams/class.png), [component.png](docs/diagrams/component.png), [deployment.png](docs/diagrams/deployment.png), [activity.png](docs/diagrams/activity.png), [state-machine.png](docs/diagrams/state-machine.png), [communication.png](docs/diagrams/communication.png)
  - IDEF0: [idef0-a-0.png](docs/diagrams/idef0-a-0.png), [idef0-a0.png](docs/diagrams/idef0-a0.png)
  - DFD: [dfd-level-0.png](docs/diagrams/dfd-level-0.png), [dfd-level-1.png](docs/diagrams/dfd-level-1.png)

---

## Структура проекта

```text
vetcare-clinic/
├── config/                         # Конфигурация приложения
│   ├── .env.example                # Шаблон переменных окружения
│   └── settings.py                 # Загрузчик настроек AppConfig
├── docs/                           # Проектная документация и диаграммы
│   ├── assets/                     # Графические материалы для отчётов
│   ├── diagrams/                   # Диаграммы (UML, IDEF0, DFD) и скриншоты отчётов
│   ├── metrics/                    # Метрики качества, производительности и UX (День 12)
│   ├── testing/                    # Тестовая документация, баг-репорты и скриншоты (Дни 8–9)
│   ├── CODING_STANDARDS.md         # Стандарты кодирования проекта
│   ├── GIT_WORKFLOW.md             # Регламент ветвления Git Flow
│   ├── INSTALLATION_GUIDE.md       # Инструкция по установке и запуску (День 14)
│   ├── RELEASE_NOTES.md            # Примечания к релизу v1.0.0
│   ├── TROUBLESHOOTING.md          # Справочник диагностики и устранения ошибок (День 14)
│   ├── USER_GUIDE.md               # Руководство пользователя с 5 скриншотами (День 14)
│   ├── requirements.md             # Функциональные (FR) и нефункциональные (NFR) требования
│   ├── use-case.md                 # Сценарии вариантов использования
│   └── use-case-diagram.png        # UML-диаграмма Use Case
├── scripts/                        # Вспомогательные скрипты (диаграммы и генерация отчётов)
├── presentation/                   # Материалы публичной защиты проекта (День 15)
│   ├── Project_Presentation.pptx   # Презентация из 15 слайдов (16:9)
│   ├── Speech.docx                 # Текст выступления с таймингом по слайдам
│   └── Defense_Questions.docx      # 18 вопросов комиссии с ответами
├── src/                            # Исходный код веб-приложения
│   └── vetcare/
│       ├── domain/                 # Доменные сущности, статусы, validators.py и exceptions.py
│       ├── infrastructure/         # Логирование (logger.py, SensitiveDataFilter, close_logging)
│       ├── modules/                # Программные модули бизнес-логики
│       │   ├── auth/               # Модуль аутентификации и RBAC
│       │   ├── emkp/               # Модуль ЭМКП, осмотров и прививок
│       │   └── schedule/           # Модуль расписания и записи на приём
│       ├── models/                 # ORM-модели базы данных
│       ├── schemas/                # Схемы валидации данных
│       ├── routers/                # Веб-маршруты FastAPI (public, auth, pets, appointments, admin)
│       ├── services/               # Слой интеграции
│       ├── templates/              # HTML-шаблоны Jinja2 (9 страниц UI)
│       ├── static/                 # CSS-стили и клиентский JS
│       ├── web/                    # Фабрика FastAPI, cookie-сессии и стартовые демо-данные
│       ├── database.py               # Постоянное хранилище SQLiteStorage (пользователи, ЭМКП, визиты, прививки)
│       ├── app.py                  # Фасад интеграции VetCareApp (DI + Session Context + SQLite)
│       └── main.py                 # Единая точка входа (--web / --demo / --interactive [--db])
├── tests/                          # Автоматические и модульные тесты (pytest)
├── .dockerignore                   # Исключения для сборки Docker-образа
├── .gitignore
├── CHANGELOG.md                    # Журнал изменений релиза v1.0.0
├── Dockerfile                      # Контейнерный запуск веб-приложения (uvicorn / FastAPI)
├── LICENSE
├── pyproject.toml
├── render.yaml                     # Blueprint-конфигурация бесплатного хостинга на Render
├── requirements.txt
└── README.md
```

---

## Дорожная карта разработки

- [x] **День 1:** Концепция проекта, анализ предметной области, роли, MVP и настройка Git.
- [x] **День 2:** Формализация FR/NFR, диаграмма Use Case, сценарии и структура проекта.
- [x] **День 3:** Комплексное проектирование (UML: классы, компоненты, развёртывание, деятельность, состояния, кооперация; IDEF0 A-0/A0; DFD 0/1).
- [x] **День 4:** Стандарты кодирования (`CODING_STANDARDS.md`), организация модульной структуры, реализация и проверка модулей (`auth`, `emkp`, `schedule`).
- [x] **День 5:** Доработка модулей, фасад `VetCareApp`, единая точка входа `main.py`, интеграционное тестирование (5+ сценариев).
- [x] **День 6:** Отладка в `pdb`, устранение ошибок (`BUG-001`–`BUG-004`), логирование в `application.log` и регрессионное тестирование (`22 passed`).
- [x] **День 7:** Иерархия исключений (`VetCareError`, `StorageError`, `BusinessRuleError`), централизованная валидация (`validators.py`), `finally` очистка ресурсов и обновление UML-диаграмм (`31 passed`).
- [x] **День 8:** Стратегия тестирования, 12 тестовых сценариев, 18 тест-кейсов, методы тест-дизайна, матрица трассируемости и оценка покрытия требований (`83.3%`).
- [x] **День 9:** Проведение ручного тестирования (`18/18` кейсов, `8/8` негативных проверок), баг-репорты (`BUG-001`–`BUG-005`), исправления в `fix/manual-testing` и повторный прогон (`38 passed`).
- [x] **День 10:** Настройка автоматического тестирования (`pytest` + `pytest-cov`), `30` новых unit-тестов (`69/69 passed`), анализ покрытия (`87.9%` statements, `71.1%` branches, `90.2%` functions) и CI в GitHub Actions (проверен на успех и падение).
- [x] **День 11:** Инспекция исходного кода (чек-лист 30 пунктов), статический анализ `Ruff` (`63 -> 0` замечаний), рефакторинг (`Extract Method`, удаление дубликатов, константы, `StrEnum`) и проверка (`70/70 passed`).
- [x] **День 12:** Оценка качества ПО по 12 метрикам (AST/Маккейб, тестирование, 5 замеров производительности, UX CLI) и повышение покрытия `AuthService` до `100%` (`89%` по проекту, `73/73 passed`).
- [x] **День 13:** Стратегия ветвления Git Flow (`GIT_WORKFLOW.md`), функциональные ветки, Pull Request `#1`, разрешение конфликта слияния, `CHANGELOG.md`, тег и GitHub Release `v1.0.0` (`75/75 passed`).
- [x] **День 14:** Пользовательская документация (`USER_GUIDE.md`), инструкция по установке (`INSTALLATION_GUIDE.md`), диагностика ошибок (`TROUBLESHOOTING.md`), обновление `README.md` и проверка в чистой среде (`76/76 passed`).
- [x] **День 15:** Презентация защиты (`Project_Presentation.pptx`, 15 слайдов), текст выступления (`Speech.docx`), 18 вопросов комиссии (`Defense_Questions.docx`), сценарий демонстрации, репетиция и финальная проверка (`77/77 passed`).
- [x] **День 16 и доработка Full-Stack:** Веб-интерфейс FastAPI + Jinja2 (`--web`), постоянная БД `SQLiteStorage`, чтение `.env`, запрет записи в прошлое, строгая валидация email, ролевой CLI (`--db`, выбор `1..N`), отчёт экспертизы `practice/day16/Expert_Report.docx` (`90/90 passed`).

---

## Системные требования

- **ОС:** Windows 10/11, Ubuntu 22.04+, или macOS 13+
- **Python:** `3.12` или выше
- **Ресурсы:** 2-ядерный CPU, от 512 МБ ОЗУ, от 100 МБ на диске, права на запись `application.log`
- **Подробности:** см. [Инструкцию по установке (`docs/INSTALLATION_GUIDE.md`)](docs/INSTALLATION_GUIDE.md) и [Руководство пользователя (`docs/USER_GUIDE.md`)](docs/USER_GUIDE.md)

---

## Быстрый запуск (Веб-интерфейс и CLI, v1.0.0)

```bash
python src/vetcare/main.py --web                               # Веб-интерфейс (http://127.0.0.1:8000)
python src/vetcare/main.py --version                           # Вывод версии: VetCare 1.0.0
python -m ruff check src tests config                       # Статический анализ (0 замечаний)
python src/vetcare/main.py                                    # Сквозной прогон 5 сценариев (--demo)
python src/vetcare/main.py --interactive --db                  # Консольное меню с сохранением в vetcare.db
python -m pytest -v --cov=src/vetcare --cov-branch            # Все 90 тестов + отчёт о покрытии
```

**Демо-аккаунты веб-интерфейса (`--web`):**
- **Владелец питомца:** `petrov@vetcare.ru` / `owner123`
- **Ветеринарный врач:** `sokolov@vetcare.ru` / `vetpass123`
- **Администратор:** `admin@vetcare.ru` / `admin123`

---

## Облачный деплой и Docker

Проект готов к публикации в облаке (порт автоматически подхватывается из переменной окружения `PORT`, поддерживается `0.0.0.0`):

- **Render (бесплатный 24/7 хостинг через Blueprint):**
  1. Откройте [dashboard.render.com](https://dashboard.render.com) → **New +** → **Blueprint** и выберите репозиторий `sp44rtacus/vetcare-clinic`.
  2. Render автоматически прочитает `render.yaml`, установит зависимости и запустит `python src/vetcare/main.py --web --host 0.0.0.0`.
- **Docker:**
  ```bash
  docker build -t vetcare-clinic .
  docker run -p 8000:8000 vetcare-clinic
  ```
