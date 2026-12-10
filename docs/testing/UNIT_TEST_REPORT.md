# Отчёт по модульному автоматизированному тестированию (`UNIT_TEST_REPORT.md`)

**Проект:** Информационная система ветеринарной клиники **VetCare**  
**Стек и тестовый инструмент:** Python 3.12.10, `pytest 9.2.0` + `pytest-cov 7.1.0` (аналог `Vitest` для стека Python)  
**Файл с модульными тестами:** `tests/test_unit_day10.py`  
**Дата проведения:** 11.12.2026 (по графику практики: 03.12.2026)

---

## 1. Обоснование выбора инструмента тестирования

По ТЗ основным инструментом является **Vitest** (для проектов на JavaScript/TypeScript). Поскольку проект **VetCare** реализован на **Python 3.12**, переписывать его на JS не требуется; в качестве прямого функционального аналога в экосистеме Python выбран **`pytest` + `pytest-cov` (`coverage.py`)**:

| Критерий | Vitest (JS / TS) | `pytest` + `pytest-cov` (Python) |
| :--- | :--- | :--- |
| Описание проверок | `describe()`, `test()`, `it()` | Функции `test_*()` и фикстуры |
| Проверки и исключения | `expect(...).toBe()`, `.toThrow()` | `assert ...`, `pytest.raises(ValidationError)` |
| Табличные тесты | `it.each(...)` | `@pytest.mark.parametrize(...)` |
| Анализ покрытия | `@vitest/coverage-v8` (`--coverage`) | `pytest-cov` / `coverage.py` (`--cov --cov-branch`) |

---

## 2. Функции проекта, выбранные для автоматизации

| ID | Функция / метод и модуль | Назначение | Причина автоматизации |
| :--- | :--- | :--- | :--- |
| `UT-F1` | `validate_email_address()` (`domain/validators.py`) | Нормализация и проверка формата e-mail | Критичный входной фильтр регистрации; строгий regex-паттерн |
| `UT-F2` | `validate_phone_number()` (`domain/validators.py`) | Валидация формата и числа цифр (`7..15`) | Чёткие граничные условия и допустимые спецсимволы |
| `UT-F3` | `validate_number_range()` (`domain/validators.py`) | Проверка диапазона, `bool`, `NaN`, `Inf` | Высокий риск краевых ошибок (веса животных 0.01..200 кг) |
| `UT-F4` | `hash_password()`, `verify_password()` (`modules/auth/security.py`) | Хэширование PBKDF2-HMAC-SHA256 с солью и сверка | Критически важная функция безопасности (NFR-02) |
| `UT-F5` | `generate_daily_slots()`, `is_valid_slot()` (`modules/schedule/slots.py`) | Расчёт сетки слотов (`09:00..20:00`, шаг 30 мин) | Алгоритм расчёта интервалов и границ смен врачей |
| `UT-F6` | `calculate_next_due_date()`, `get_vaccination_status()` (`modules/emkp/validation.py`) | Дата ревакцинации (`+365` дней) и статус (`ok`/`soon`/`overdue`) | Календарные вычисления с порогом предупреждения (`14` дней) |
| `UT-F7` | `sanitize_log_text()` (`infrastructure/logger.py`) | Маскировка паролей, токенов и 32+ hex-строк | Гарантия отсутствия утечек секретов в `application.log` |

---

## 3. Результаты выполнения модульных тестов (`tests/test_unit_day10.py`)

Все **13 тестовых функций** (30 параметризованных тестовых прогонов) выполнены автоматически командой `python -m pytest tests/test_unit_day10.py -v` за `1.68s`:

| ID теста | Проверяемая функция и суть проверки | Ожидаемый результат | Фактический результат | Статус |
| :--- | :--- | :--- | :--- | :---: |
| `UT-01` | `validate_email_address`: нормализация регистра и пробелов (2 кейса) | Нормализованный e-mail | Совпадает с эталоном | **Passed** |
| `UT-02` | `validate_email_address`: пустые и некорректные строки (5 кейсов) | Исключение `ValidationError` | Выброшено `ValidationError` | **Passed** |
| `UT-03` | `validate_phone_number`: границы 7 и 15 цифр (3 кейса) | Валидный очищенный номер | Возвращён номер | **Passed** |
| `UT-04` | `validate_phone_number`: 6 цифр, 16 цифр, буквы (3 кейса) | Исключение `ValidationError` | Выброшено `ValidationError` | **Passed** |
| `UT-05` | `validate_number_range`: `0.01`, `200.0` и `0.0`/`200.01`/`NaN`/`Inf`/`bool` | Границы приняты, прочие отклонены | Приняты/отклонены верно | **Passed** |
| `UT-06` | `hash_password` + `verify_password`: уникальная соль и сверка пароля | Разные соли, `True` / `False` | `True` для верного, `False` для неверного | **Passed** |
| `UT-07` | `hash_password`: пароль `< 6` символов, пробелы, не-строка | Исключение `ValidationError` | Выброшено `ValidationError` | **Passed** |
| `UT-08` | `generate_daily_slots`: число слотов за смену `09:00..20:00` | `22` слота (`09:00`..`19:30`) | `22` слота | **Passed** |
| `UT-09` | `generate_daily_slots`: неверные часы или шаг `<= 0` | Исключение `ValidationError` | Выброшено `ValidationError` | **Passed** |
| `UT-10` | `is_valid_slot`: границы `09:00`, `19:30` и `08:30`/`20:00`/`14:15`/секунды | `True` (2) / `False` (4) | `True` / `False` | **Passed** |
| `UT-11` | `calculate_next_due_date`: `+365`, `+30` с `birth_date` и интервал `0` | `2027-12-01` / `ValidationError` | Точные даты / `ValidationError` | **Passed** |
| `UT-12` | `get_vaccination_status`: пороги `ok`, `soon` (<=14 дн.), `overdue` (4 кейса) | `ok`, `soon`, `soon`, `overdue` | Совпадает на 100% | **Passed** |
| `UT-13` | `sanitize_log_text`: маскировка `password=`, `token:`, 32-char hex | `3` замены `***REDACTED***` | Пароль и токены скрыты | **Passed** |

**Общий итог всего набора тестов проекта:** `69 passed` (модульные Дня 10 + модульные Дня 4 + интеграционные Дня 5 + отладка Дня 6 + исключения Дня 7 + багфиксы Дня 9 + проверка структуры).
