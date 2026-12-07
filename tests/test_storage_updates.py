from models.authors import create_author
from models.collections import create_collection
from models.conditions import DEFAULT_CONDITIONS
from models.exhibits import create_exhibit
from storage import (
    collection_name_exists,
    insert_author,
    insert_collection,
    insert_exhibit,
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
    update_author,
    update_collection,
    update_exhibit,
)


def _seed_exhibit():
    author = create_author("Иван", "Шишкин")
    author.id = insert_author(author)
    collection = create_collection("Живопись", "Полотна")
    collection.id = insert_collection(collection)
    condition = DEFAULT_CONDITIONS[1]
    exhibit = create_exhibit(
        "Утро в сосновом лесу",
        author,
        collection,
        condition,
        1889,
        1000.0,
        True,
    )
    exhibit.id = insert_exhibit(exhibit)
    return author, collection, condition, exhibit


def test_update_author(db_conn):
    author = create_author("Иван", "Шишкин")
    author.id = insert_author(author)

    update_author(author.id, "Иван", "Крамской")

    updated = load_authors()[author.id]
    assert updated.name == "Иван"
    assert updated.lastname == "Крамской"


def test_update_collection(db_conn):
    collection = create_collection("Живопись", "Старое описание")
    collection.id = insert_collection(collection)

    update_collection(
        collection.id,
        "Живопись XIX века",
        "Новое описание",
    )

    updated = load_collections()[collection.id]
    assert updated.name == "Живопись XIX века"
    assert updated.description == "Новое описание"


def test_collection_name_exists_is_case_insensitive(db_conn):
    collection = create_collection("Живопись")
    collection.id = insert_collection(collection)

    assert collection_name_exists("живопись") is True
    assert collection_name_exists("живопись", exclude_id=collection.id) is False
    assert collection_name_exists("Скульптура") is False


def test_update_exhibit(db_conn):
    _author, collection, _condition, exhibit = _seed_exhibit()
    new_author = create_author("Василий", "Перов")
    new_author.id = insert_author(new_author)

    update_exhibit(
        exhibit_id=exhibit.id,
        name="Охотники на привале",
        author_id=new_author.id,
        collection_id=collection.id,
        condition_id=4,
        year=1871,
        price=2500000.50,
        is_available=False,
    )

    authors = load_authors()
    exhibits = load_exhibits(authors, load_collections(), load_conditions())
    updated = exhibits[exhibit.id]
    assert updated.name == "Охотники на привале"
    assert updated.author.id == new_author.id
    assert updated.condition.id == 4
    assert updated.year == 1871
    assert float(updated.price) == 2500000.50
    assert updated.is_available is False
