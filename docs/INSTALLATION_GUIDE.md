# Инструкция по установке и настройке VetCare (`INSTALLATION_GUIDE.md`)

**Программный продукт:** Информационная система ветеринарной клиники **VetCare**  
**Актуальная версия:** `v1.0.0`  

Настоящая инструкция описывает пошаговый порядок развёртывания, настройки и проверки работоспособности **VetCare** на новом рабочем месте без дополнительных пояснений разработчика.

---

## 1. Системные требования и требуемые компоненты

| Компонент | Минимальные требования |
| :--- | :--- |
| **Операционная система** | Windows 10/11 (64-bit), Ubuntu 22.04+, или macOS 13+ |
| **Процессор и ОЗУ** | 2-ядерный CPU, от 512 МБ свободной оперативной памяти |
| **Свободное место на диске** | От 100 МБ (с учётом виртуального окружения и зависимостей) |
| **Интерпретатор языка** | **Python 3.12+** *(обязательно, т.к. используются `StrEnum` и `datetime.UTC`)* |
| **Система контроля версий** | **Git** (`>= 2.30`) для клонирования и обновления репозитория |
| **Права в ФС** | Права на чтение/запись в рабочем каталоге для создания `application.log` |

### Основные зависимости из `requirements.txt`
- Веб-стек (для дальнейшего расширения веб-слоя): `fastapi>=0.115.0`, `uvicorn>=0.32.0`, `sqlalchemy>=2.0.35`, `jinja2>=3.1.4`, `python-multipart>=0.0.12`, `passlib[bcrypt]>=1.7.4`, `httpx>=0.27.0`
- Инструменты тестирования, качества и генерации отчётов: `pytest>=8.3.0`, `pytest-cov>=6.0.0`, `ruff>=0.9.0`, `python-docx>=1.1.2`

*(Базовый консольный режим ядра `--demo` / `--interactive` работает даже на чистом Python 3.12+ без внешних библиотек; установка `requirements.txt` обязательна для запуска автотестов, анализатора и дальнейшего веб-сервера).*

---

## 2. Получение исходного кода

Откройте терминал (PowerShell на Windows или bash на Linux/macOS) и выполните:

```bash
git clone https://github.com/sp44rtacus/vetcare-clinic.git
cd vetcare-clinic
git checkout v1.0.0
```

*(Опционально: для работы с самой свежей веткой разработки вместо тега `v1.0.0` выполните `git checkout main`).*

---

## 3. Создание виртуального окружения и установка зависимостей

### На Windows (PowerShell):
```powershell
python --version                     # Убедитесь, что версия >= 3.12
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### На Linux / macOS:
```bash
python3 --version                    # Убедитесь, что версия >= 3.12
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## 4. Настройка конфигурации и ресурсов (БД и журнал)

Параметры приложения задаются через переменные окружения (шаблон лежит в `config/.env.example`, загрузчик — `config/settings.py`):

1. Скопируйте шаблон конфигурации в корень проекта (при необходимости переопределить настройки):
   ```powershell
   Copy-Item config\.env.example .env
   ```
2. Основные переменные окружения:
   - `VETCARE_APP_NAME=VetCare` — название системы;
   - `VETCARE_ENV=development` — среда запуска (`development` / `production`);
   - `VETCARE_WORK_START_HOUR=9`, `VETCARE_WORK_END_HOUR=20`, `VETCARE_SLOT_MINUTES=30` — расписание приёмов;
   - `VETCARE_PBKDF2_ITERATIONS=100000` — стойкость хэширования паролей;
   - `VETCARE_SESSION_TTL_MINUTES=120` — время жизни сессии в минутах;
   - `VETCARE_DB_PATH=vetcare.db` — целевой путь к SQLite БД (для будущего ORM-слоя);
   - `VETCARE_LOG_FILE=application.log`, `VETCARE_LOG_LEVEL=DEBUG` — путь и уровень журнала событий.

**Примечание по базе данных и `.env`:** загрузчик `config/settings.py` автоматически читает пары `KEY=VALUE` из локального `.env` (или `config/.env`) с приоритетом системных переменных окружения. Веб-интерфейс (`--web`) и консольный режим `--interactive --db` сохраняют данные в файл **SQLite** (`VETCARE_DB_PATH=vetcare.db`), а прогоны `--demo` и базовый `--interactive` работают в изолированном in-memory режиме. Файл `application.log` создаётся автоматически при первом запуске.

---

## 5. Запуск приложения и проверка успешности установки

Выполните три команды из корневой папки `vetcare-clinic` (при активном `.venv`):

```bash
python src/vetcare/main.py --version       # Ожидается: VetCare 1.0.0
python src/vetcare/main.py --demo          # Ожидается: 5/5 сценариев ПРОЙДЕН
python -m pytest -q                        # Ожидается: 85+ passed (0 failed)
```

Для запуска **веб-интерфейса** (FastAPI + Jinja2 + SQLite) или консольного меню выполните:
```bash
python src/vetcare/main.py --web               # Веб-портал на http://127.0.0.1:8000
python src/vetcare/main.py --interactive --db  # Консольное меню с сохранением в vetcare.db
```

Если `--version` вывел `VetCare 1.0.0`, `--demo` завершился кодом `0`, а тесты `pytest` прошли без ошибок — установка выполнена полностью успешно.

---

## 6. Обновление и удаление приложения

### Обновление до новой версии
```bash
git fetch origin
git checkout main
git pull origin main
pip install -r requirements.txt --upgrade
python -m pytest -q
```

### Удаление приложения
1. Деактивируйте виртуальное окружение: `deactivate`.
2. Удалите каталог проекта `vetcare-clinic` целиком (включая `.venv/` и локальный журнал `application.log`). Приложение не вносит записей в системный реестр Windows и не оставляет фоновых служб.
