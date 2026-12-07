import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "museum.settings")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from django.test.utils import setup_test_environment  # noqa: E402

setup_test_environment()

from models.authors import create_author  # noqa: E402
from models.collections import create_collection  # noqa: E402
from models.conditions import DEFAULT_CONDITIONS  # noqa: E402
from models.exhibits import create_exhibit  # noqa: E402
from storage import (  # noqa: E402
    insert_author,
    insert_collection,
    insert_exhibit,
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
)

client = Client(SERVER_NAME="localhost")


def _seed_exhibits(count=5):
    author = create_author("Иван", "Шишкин")
    author.id = insert_author(author)

    collection = create_collection("Живопись", "Полотна")
    collection.id = insert_collection(collection)

    condition = DEFAULT_CONDITIONS[1]
    exhibit_ids = []
    for index in range(count):
        exhibit = create_exhibit(
            f"Экспонат {index}",
            author,
            collection,
            condition,
            2000 + index,
            100 + index,
            True,
        )
        exhibit.id = insert_exhibit(exhibit)
        exhibit_ids.append(exhibit.id)

    return author, collection, exhibit_ids


def test_home_page_uses_template_view(db_conn):
    response = client.get("/")
    assert response.status_code == 200
    assert "Музейный каталог" in response.content.decode()


def test_exhibit_list_pagination_and_filters(db_conn):
    author, _, _ = _seed_exhibits(5)

    response = client.get(
        f"/exhibits/?author={author.id}&sort=year&page=2"
    )
    html = response.content.decode()

    assert response.status_code == 200
    assert response.context["is_paginated"] is True
    assert response.context["page_obj"].number == 2
    assert len(response.context["exhibits"]) == 2
    assert "author=" in html
    assert "sort=year" in html
    assert "page=1" in html


def test_exhibit_detail_view_and_404(db_conn):
    _, _, exhibit_ids = _seed_exhibits(1)

    response = client.get(f"/exhibits/{exhibit_ids[0]}/")
    assert response.status_code == 200
    assert response.context["exhibit"].id == exhibit_ids[0]

    response = client.get("/exhibits/999999/")
    assert response.status_code == 404


def test_author_create_and_update(db_conn):
    response = client.post(
        "/authors/create/",
        {"name": "Иван", "lastname": "Крамской"},
    )
    assert response.status_code == 302

    author = [
        item for item in load_authors().values()
        if item.lastname == "Крамской"
    ][0]
    assert author.name == "Иван"

    response = client.post(
        f"/authors/{author.id}/edit/",
        {"name": "Иван", "lastname": "Шишкин"},
    )
    assert response.status_code == 302
    assert load_authors()[author.id].lastname == "Шишкин"


def test_collection_create_and_unique_update(db_conn):
    first = create_collection("Живопись")
    first.id = insert_collection(first)

    second = create_collection("Скульптура")
    second.id = insert_collection(second)

    response = client.post(
        f"/collections/{second.id}/edit/",
        {"name": "Живопись", "description": ""},
    )
    html = response.content.decode()
    assert response.status_code == 200
    assert "уже существует" in html
    assert load_collections()[second.id].name == "Скульптура"

    response = client.post(
        "/collections/create/",
        {"name": "Графика", "description": "Рисунки"},
    )
    assert response.status_code == 302
    assert any(
        collection.name == "Графика"
        for collection in load_collections().values()
    )


def test_exhibit_create_and_update(db_conn):
    author, collection, _ = _seed_exhibits(0)

    response = client.post(
        "/exhibits/create/",
        {
            "name": "Новый экспонат",
            "author": str(author.id),
            "collection": str(collection.id),
            "condition": "1",
            "year": "2010",
            "price": "1500,50",
            "is_available": "on",
        },
    )
    assert response.status_code == 302

    exhibits = load_exhibits(
        load_authors(),
        load_collections(),
        load_conditions(),
    )
    exhibit = [
        item for item in exhibits.values()
        if item.name == "Новый экспонат"
    ][0]
    assert str(exhibit.price) == "1500.50"
    assert exhibit.is_available is True

    response = client.post(
        f"/exhibits/{exhibit.id}/edit/",
        {
            "name": "Изменённый экспонат",
            "author": str(author.id),
            "collection": str(collection.id),
            "condition": "3",
            "year": "1990",
            "price": "99.90",
        },
    )
    assert response.status_code == 302
    updated = load_exhibits(
        load_authors(),
        load_collections(),
        load_conditions(),
    )[exhibit.id]
    assert updated.name == "Изменённый экспонат"
    assert updated.year == 1990
    assert updated.condition.id == 3
    assert updated.is_available is False


def test_exhibit_form_validation(db_conn):
    response = client.post(
        "/exhibits/create/",
        {
            "name": "",
            "author": "",
            "collection": "",
            "condition": "",
            "year": "2999",
            "price": "-1",
        },
    )
    html = response.content.decode()

    assert response.status_code == 200
    assert "Введите название экспоната." in html
    assert "Выберите автора из списка." in html
    assert "Год не может быть больше" in html
    assert "Стоимость не может быть отрицательной." in html
    assert load_exhibits(
        load_authors(),
        load_collections(),
        load_conditions(),
    ) == {}
