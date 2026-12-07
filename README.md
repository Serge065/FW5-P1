# Музейный каталог

Веб-приложение для учёта экспонатов музея: авторы, коллекции, состояния сохранности и стоимость экспонатов.

Проект развивается поэтапно: консольная версия дополнена веб-интерфейсом на Django и переведена на систему шаблонов Django (ПР6).

---

## 1. Назначение проекта

«Музейный каталог» — учебное приложение, позволяющее:

- хранить сведения об авторах, коллекциях, состояниях сохранности и экспонатах;
- просматривать экспонаты, авторов и коллекции через веб-интерфейс;
- фильтровать, искать и сортировать данные;
- создавать и редактировать записи через веб-формы;
- получать сводную информацию по стоимости.

Проект развивается поэтапно: от консольного приложения на Python и PostgreSQL к веб-приложению на Django с шаблонным слоем представления и классовыми представлениями (CBV).

---

## 2. Используемые технологии

- Python 3.12
- Django 5.2
- Class-Based Views: `TemplateView`, `ListView`, `DetailView`, `CreateView`, `UpdateView`
- Django Template Language (DTL)
- `django.forms` (обычные формы, без `ModelForm`)
- HTML5, CSS3, JavaScript
- Bootstrap 5 (CDN)
- PostgreSQL 16 (через `psycopg` и собственный модуль `db.py`)
- Docker / Docker Compose
- pytest, flake8
- Git

---

## 3. Предметная область

Основные сущности:

- **Author** — идентификатор, имя, фамилия;
- **Collection** — идентификатор, название, описание;
- **Condition** — идентификатор, код, название, признаки «требует реставрации» / «требует проверки»;
- **Exhibit** — идентификатор, название, автор, коллекция, состояние, год создания, стоимость, доступность.

Для предметной области реализованы собственные Python-классы в каталоге `models/`.

Данные хранятся в PostgreSQL. Доступ к БД реализован через модуль `db.py` (низкоуровневые запросы `psycopg`) и модуль `storage.py` (функции загрузки, вставки и обновления).

> Django ORM в веб-представлениях не используется: они работают с предметными классами через `storage.py`. Для валидации и отображения форм применяется `django.forms` (обычные `forms.Form`, не `ModelForm`). Схема БД создаётся скриптом `sql/schema.sql` при инициализации контейнера PostgreSQL.

---

## 4. Структура проекта

```
museum/
├── authors/
│   ├── templates/authors/
│   │   ├── author_list.html
│   │   ├── author_detail.html
│   │   ├── author_form.html
│   │   └── includes/author_card.html
│   ├── forms.py
│   ├── urls.py
│   └── views.py
├── colections/                 # Python-пакет (одна «l»)
│   ├── templates/collections/
│   │   ├── collection_list.html
│   │   ├── collection_detail.html
│   │   ├── collection_form.html
│   │   └── includes/collection_card.html
│   ├── forms.py
│   ├── urls.py                 # app_name = "collections"
│   └── views.py
├── exhibits/
│   ├── templates/exhibits/
│   │   ├── exhibit_list.html
│   │   ├── exhibit_detail.html
│   │   ├── exhibit_form.html
│   │   ├── exhibit_search.html
│   │   ├── exhibit_statistics.html
│   │   └── includes/exhibit_card.html
│   ├── forms.py
│   ├── urls.py
│   └── views.py
├── homepage/
│   ├── static/homepage/
│   │   ├── css/style.css
│   │   ├── js/main.js
│   │   └── img/logo.png
│   ├── templates/homepage/
│   │   ├── index.html
│   │   └── 404.html
│   ├── urls.py
│   └── views.py
├── templates/
│   ├── base.html
│   └── includes/
│       ├── navigation.html
│       ├── form_field.html
│       └── pagination.html
├── models/
│   ├── authors.py
│   ├── collections.py
│   ├── conditions.py
│   └── exhibits.py
├── museum/
│   ├── settings.py
│   ├── urls.py
│   ├── mixins.py               # DataMixin для классовых представлений
│   ├── forms.py                # BootstrapForm и CommaDecimalField
│   ├── asgi.py
│   └── wsgi.py
├── tests/
│   ├── conftest.py
│   ├── test_authors.py
│   ├── test_collections.py
│   ├── test_conditions.py
│   ├── test_exhibits.py
│   ├── test_storage_updates.py
│   └── test_web_cbv.py
├── db.py
├── storage.py
├── main.py                     # консольная версия
├── utils.py
├── sql/
│   ├── schema.sql
│   └── queries.sql
├── Dockerfile
├── docker-compose.yml
├── manage.py
├── requirements.txt
└── README.md
```

---

## 5. Веб-интерфейс

Веб-часть приложения реализована на Django. Основные страницы:

- `/` — главная;
- `/exhibits/` — список экспонатов с поиском, фильтрами, сортировкой и постраничным выводом;
- `/exhibits/create/` — добавление экспоната;
- `/exhibits/<id>/` — карточка экспоната;
- `/exhibits/<id>/edit/` — редактирование экспоната;
- `/exhibits/search/` — отдельная страница поиска экспонатов;
- `/exhibits/statistics/` — статистика по коллекциям;
- `/authors/` — список авторов с поиском и постраничным выводом;
- `/authors/create/` — добавление автора;
- `/authors/<id>/` — карточка автора с перечнем его экспонатов;
- `/authors/<id>/edit/` — редактирование автора;
- `/collections/` — список коллекций с поиском и постраничным выводом;
- `/collections/create/` — добавление коллекции;
- `/collections/<id>/` — карточка коллекции с перечнем экспонатов;
- `/collections/<id>/edit/` — редактирование коллекции;
- 404 — собственная страница «не найдено».

Списки реализованы через `ListView` и выводятся по 3 записи на страницу. Навигация использует тег `{% querystring %}`, поэтому при переходе между страницами сохраняются поисковый запрос, выбранные фильтры и сортировка. Фильтрация списка экспонатов выполняется по названию/автору/коллекции, автору, коллекции, состоянию и доступности.

На страницах списков и в карточках есть кнопки «Редактировать», а на страницах списков — кнопка добавления. Формы открываются с текущими значениями полей. После сохранения выполняется перенаправление на карточку объекта, а вверху страницы выводится сообщение об успехе. Некорректные значения (пустое название, недопустимый год или стоимость, повторяющееся название коллекции) показываются под соответствующими полями, и введённые данные не теряются.

Все основные страницы реализованы на классовых представлениях: `TemplateView`, `ListView`, `DetailView`, `CreateView` и `UpdateView`. Общие настройки (заголовок, размер страницы, дополнительный контекст) вынесены в примесь `DataMixin`.

Для формирования HTML используется система шаблонов Django. Формирование HTML непосредственно в Python-коде веб-представлений **не используется**: функция `page()` из предыдущей практики удалена.

Представления подготавливают данные и передают их в шаблоны через контекст.

---

## 6. Django Template Language

### 6.1. Базовый шаблон

Общий каркас страниц: `templates/base.html`.

Содержит:

- `<head>`, подключение Bootstrap и собственного CSS;
- подключение навигации через `{% include "includes/navigation.html" %}`;
- `<title>` формируется из переменной `title`, которую передаёт `DataMixin`, с fallback «Музейный каталог»;
- блок `{% block content %}` для содержимого страницы;
- вывод сообщений `django.contrib.messages`;
- подключение собственного JavaScript.

Дочерние шаблоны используют наследование и больше не переопределяют заголовок вкладки:

```django
{% extends "base.html" %}

{% block content %}
    ...
{% endblock %}
```

### 6.2. Включаемые шаблоны

Повторяющиеся фрагменты вынесены в отдельные шаблоны:

- `templates/includes/navigation.html` — общая навигация;
- `templates/includes/form_field.html` — поле формы с подписью и ошибками;
- `templates/includes/pagination.html` — блок навигации по страницам;
- `exhibits/templates/exhibits/includes/exhibit_card.html` — карточка экспоната;
- `authors/templates/authors/includes/author_card.html` — карточка автора;
- `collections/templates/collections/includes/collection_card.html` — карточка коллекции.

Подключение:

```django
{% include "exhibits/includes/exhibit_card.html" %}
```

### 6.3. Контекст

Представления передают данные в шаблоны через контекст. В классовых представлениях стандартный контекст формирует `ListView`/`DetailView`, а дополнительные данные добавляются в `get_context_data()`.

Пример для списка экспонатов:

```python
class ExhibitListView(DataMixin, ListView):
    template_name = "exhibits/exhibit_list.html"
    context_object_name = "exhibits"
    title_page = "Экспонаты"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_exhibits"] = len(self.object_list)
        return self.get_mixin_context(context)
```

В шаблоне данные доступны по имени переменной:

```django
{% for exhibit in exhibits %}
    ...
{% endfor %}
```

Аналогично передаются `authors`, `collections`, `author`, `collection`, `exhibit`, `page_obj`, `is_paginated`, `title` и параметры фильтрации.

### 6.4. Циклы и условия

Циклы:

```django
{% for exhibit in exhibits %}
    ...
{% empty %}
    <p>Экспонаты не найдены.</p>
{% endfor %}
```

Условия используются:

- для проверки наличия объекта (`{% if author %}`, `{% if exhibit %}`, `{% if collection %}`);
- для отображения доступности экспоната;
- для отображения описания коллекции только при его наличии.

Пример:

```django
{% if exhibit.is_available %}
    <span class="badge bg-success">доступен</span>
{% else %}
    <span class="badge bg-danger">недоступен</span>
{% endif %}
```

### 6.5. Фильтры шаблонов

В шаблонах используются стандартные фильтры DTL:

- `{{ exhibits|length }}` — количество элементов;
- `{{ author.get_full_name|default:"Без имени" }}` — значение по умолчанию;
- `{{ collection.description|default:"—" }}` — значение по умолчанию для описания.

Фильтры применяются для представления данных и не содержат бизнес-логики.

### 6.6. Именованные URL и пространства имён

В каждом приложении задано `app_name`, маршруты имеют имена `list`, `detail`, `create` и `edit`.

Ссылки в шаблонах формируются через тег `{% url %}`:

```django
{% url 'homepage:index' %}
{% url 'exhibits:list' %}
{% url 'exhibits:create' %}
{% url 'exhibits:detail' exhibit.id %}
{% url 'exhibits:edit' exhibit.id %}
{% url 'authors:list' %}
{% url 'authors:create' %}
{% url 'authors:detail' author.id %}
{% url 'authors:edit' author.id %}
{% url 'collections:list' %}
{% url 'collections:create' %}
{% url 'collections:detail' collection.id %}
{% url 'collections:edit' collection.id %}
```

Жёстко заданные адреса в шаблонах не используются.

### 6.7. Классовые представления и формы

Основные страницы переведены на CBV:

| Представление | Базовый класс | Назначение |
|---|---|---|
| `HomePageView` | `TemplateView` | главная страница |
| `ExhibitListView`, `AuthorListView`, `CollectionListView` | `ListView` | списки с фильтрами и пагинацией |
| `ExhibitDetailView`, `AuthorDetailView`, `CollectionDetailView` | `DetailView` | карточки объектов |
| `ExhibitCreateView`, `AuthorCreateView`, `CollectionCreateView` | `CreateView` | добавление записей |
| `ExhibitUpdateView`, `AuthorUpdateView`, `CollectionUpdateView` | `UpdateView` | редактирование записей |
| `ExhibitSearchView` | `ListView` | результаты поиска экспонатов |
| `ExhibitStatisticsView` | `TemplateView` | статистика по коллекциям |

Особенности реализации:

- в `DetailView` переопределён `get_object()`: объект загружается из `storage.py`, а не через Django ORM; при отсутствии объекта возвращается статус 404;
- в `CreateView`/`UpdateView` используется обычная форма `django.forms.Form` (`form_class`), а `form_valid()` вызывает `insert_*`/`update_*` из `storage.py` и выполняет редирект на карточку;
- в `UpdateView` переопределён `get_initial()`, поэтому форма открывается с текущими значениями; для коллекции передаётся `exclude_id`, чтобы её собственное название не считалось дубликатом;
- размер страницы, заголовок и дополнительный контекст задаются в `DataMixin` (`museum/mixins.py`), который стоит первым в списке наследования;
- `ListView` автоматически передаёт в шаблон `page_obj`, `paginator` и `is_paginated`; блок навигации вынесен в `templates/includes/pagination.html`;
- тег `{% querystring %}` сохраняет `q`, `author`, `collection`, `condition`, `available` и `sort` при переходе между страницами.

Формы вынесены в `authors/forms.py`, `colections/forms.py` и `exhibits/forms.py`. Базовый класс `BootstrapForm` в `museum/forms.py` добавляет Bootstrap-классы полям, а `CommaDecimalField` принимает стоимость с запятой. Проверяются:

- обязательность и длина названия/имени;
- уникальность названия коллекции без учёта регистра (с исключением текущей записи при редактировании);
- год создания — от 0 до текущего года;
- стоимость — неотрицательное число не больше 9 999 999 999.99;
- автор, коллекция и состояние должны существовать в базе (выбор из выпадающих списков).

Все формы содержат `{% csrf_token %}`. Ошибки выводятся под соответствующими полями, введённые значения сохраняются. После успешного сохранения выводится сообщение через `django.contrib.messages`. Сообщения хранятся в cookie (`MESSAGE_STORAGE = CookieStorage`), чтобы не зависеть от таблицы `django_session`, которая не создаётся скриптом `sql/schema.sql`.

Для предметной области музея не используется назначение владельца записи и отмена бронирования: в музее нет пользователей-владельцев и статуса брони, поэтому эти бизнес-правила из демонстрационного проекта Roomly заменены проверкой связей «автор — коллекция — состояние» и доступности экспоната.

---

## 7. Статические файлы

Статические файлы приложения `homepage`:

```
homepage/static/homepage/
├── css/style.css
├── js/main.js
└── img/logo.png
```

В `base.html` подключены:

- `{% load static %}` в начале файла;
- CSS: `{% static 'homepage/css/style.css' %}`;
- изображение: `{% static 'homepage/img/logo.png' %}`;
- JavaScript: `{% static 'homepage/js/main.js' %}`.

Собственный CSS оформляет карточки экспонатов, авторов и коллекций, логотип и навигацию. JavaScript используется для отображения текущего года в подвале страницы.

---

## 8. Хранение данных

Данные хранятся в PostgreSQL.

Схема БД и начальные данные (состояния) создаются скриптом `schema.sql` при первичной инициализации контейнера `db`.

Доступ к данным:

- `db.py` — подключение к PostgreSQL (`psycopg`) и функция `execute(...)`;
- `storage.py` — функции загрузки, вставки и обновления: `load_authors`, `insert_author`, `update_author`, `load_collections`, `insert_collection`, `update_collection`, `collection_name_exists`, `load_conditions`, `load_exhibits`, `insert_exhibit`, `update_exhibit`.

Django ORM на текущем этапе не используется, веб-представления работают с предметными объектами через `storage.py`.

---

## 9. Основные модули

- `db.py` — подключение к PostgreSQL, обёртка над `psycopg`.
- `storage.py` — загрузка и сохранение предметных объектов в БД.
- `models/` — классы предметной области: `Author`, `Collection`, `Condition`, `Exhibit`.
- `museum/mixins.py` — `DataMixin` с общими настройками CBV.
- `museum/forms.py` — базовые классы форм (`BootstrapForm`, `CommaDecimalField`).
- `authors/forms.py`, `colections/forms.py`, `exhibits/forms.py` — формы валидации.
- `main.py` — консольный интерфейс (сохранён как предыдущая реализация).
- `utils.py` — вспомогательные функции ввода для консольного интерфейса.
- `exhibits/views.py` — классовые представления экспонатов, поиска и статистики.
- `authors/views.py` — классовые представления авторов.
- `colections/views.py` — классовые представления коллекций.
- `homepage/views.py` — `HomePageView` и обработчик 404.

---

## 10. Тестирование

Тесты предметной области находятся в каталоге `tests/`:

- `test_authors.py`
- `test_collections.py`
- `test_conditions.py`
- `test_exhibits.py`
- `test_storage_updates.py`
- `test_web_cbv.py`

Покрывают вставку, загрузку и обновление данных, поиск, фильтрацию, сортировку, ограничения БД, вычисление суммарной стоимости, а также классовые представления: пагинацию, сохранение фильтров, карточки, создание и редактирование записей, валидацию форм и 404.

Запуск:

```bash
pytest -v
```

Тесты используют отдельную тестовую БД `museum_test_db`, которая создаётся и удаляется автоматически (fixtures в `tests/conftest.py`).

---

## 11. Проверка качества кода

```bash
flake8 . --extend-exclude=venv
```

Дополнительно:

```bash
python manage.py check
```

---

## 12. Запуск проекта

### Через Docker Compose

```bash
docker compose up --build
```

Веб-интерфейс: http://localhost:8000/

Проверить логи:

```bash
docker compose logs -f
```

Остановить:

```bash
docker compose down
```

⚠️ Если нужно пересоздать БД с нуля (применится `schema.sql` заново):

```bash
docker compose down -v
docker compose up --build
```

### Локально (без Docker)

1. Создать и активировать виртуальное окружение:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate       # Windows
   source .venv/bin/activate    # Linux/macOS
   ```

2. Установить зависимости:

   ```bash
   pip install -r requirements.txt
   ```

3. Настроить переменные окружения (`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`) — в `.env`.

4. Запустить сервер:

   ```bash
   python manage.py runserver
   ```

---


## 13. Текущее состояние проекта (после ПР13)

Реализовано:

- предметные классы `Author`, `Collection`, `Condition`, `Exhibit`;
- хранение данных в PostgreSQL;
- консольный интерфейс (`main.py`);
- Django-проект с приложениями `homepage`, `exhibits`, `authors`, `colections`;
- Django Template Language:
  - базовый шаблон `base.html`;
  - наследование `{% extends %}` и блоки `{% block %}`;
  - включаемые шаблоны `{% include %}`;
  - передача данных через контекст;
  - циклы `{% for %}` и обработка `{% empty %}`;
  - условия `{% if %}`;
  - фильтры `|length`, `|default`;
- именованные URL и пространства имён;
- собственные статические файлы: CSS, JavaScript, изображение;
- собственное оформление карточек и навигации;
- собственная страница 404;
- классовые представления:
  - `TemplateView` для главной страницы и статистики;
  - `ListView` для списков, поиска и пагинации;
  - `DetailView` для карточек;
  - `CreateView` и `UpdateView` для форм;
- постраничный вывод по 3 записи с сохранением параметров фильтрации через `{% querystring %}`;
- поиск, фильтрация и сортировка экспонатов;
- формы `django.forms` с серверной валидацией, CSRF-защитой и выводом ошибок;
- добавление и редактирование экспонатов, авторов и коллекций через веб-формы;
- сообщения об успешном сохранении;
- примесь `DataMixin` для общих заголовков, пагинации и контекста;
- тесты предметной области и веб-представлений (`pytest`);
- проверка стиля кода (`flake8`).

Не реализовано на текущем этапе:

- Django ORM в веб-представлениях (используются SQL-запросы через `storage.py`);
- удаление объектов через веб-интерфейс;
- аутентификация и разграничение доступа.
