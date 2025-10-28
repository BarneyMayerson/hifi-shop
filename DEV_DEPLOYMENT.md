# Инструкция по развертыванию проекта для локальной разработки

## Предварительные требования
- Python 3.11 или выше
- Установленный Poetry
- Git

## Шаги развертывания

### 1. Клонирование репозитория
```bash
git clone https://gitlab.skillbox.ru/ivan_vasilev_6/python_django_diploma.git
cd python-django-diploma
```

### 2. Установка зависимостей через Poetry
```bash
poetry install --no-root
```

### 3. Применение миграций
```bash
poetry run python manage.py migrate
```

### 4. Создание суперпользователя
```bash
poetry run python manage.py createsuperuser
```
Следуйте инструкциям в терминале для ввода username, email и пароля.
После успешного создания суперпользователя укажите для него имя и фамилию через административный раздел проекта. Это обязательно, если вы будете оформлять заказ от имени этого пользователя.

### 5. Заполнение базы демо-данными
```bash
poetry run python manage.py seed_catalog
```

### 6. Копирование медиа-файлов
```bash
cp -r demo-media/* media/
```

### 7. Запуск сервера разработки
```bash
poetry run python manage.py runserver
```

## Проверка установки

После выполнения всех шагов проект будет доступен по адресу:  
**http://127.0.0.1:8000**

Для доступа к админ-панели перейдите по:  
**http://127.0.0.1:8000/admin**
