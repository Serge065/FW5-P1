from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.shortcuts import redirect, render

from db import execute
from storage import (
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
    update_exhibit,
)


def _parse_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _exhibit_form_data(exhibit):
    return {
        "name": exhibit.name,
        "author_id": str(exhibit.author.id) if exhibit.author else "",
        "collection_id": str(exhibit.collection.id) if exhibit.collection else "",
        "condition_id": str(exhibit.condition.id) if exhibit.condition else "",
        "year": str(exhibit.year),
        "price": str(exhibit.price),
        "is_available": exhibit.is_available,
    }


def exhibits(request):
    authors = load_authors()
    collections = load_collections()
    conditions = load_conditions()
    exhibits_dict = load_exhibits(authors, collections, conditions)

    context = {
        "exhibits": list(exhibits_dict.values()),
    }
    return render(request, "exhibits/exhibit_list.html", context)

def exhibit_detail(request, exhibit_id):
    authors = load_authors()
    collections = load_collections()
    conditions = load_conditions()
    exhibits_dict = load_exhibits(authors, collections, conditions)

    exhibit = exhibits_dict.get(exhibit_id)

    context = {"exhibit": exhibit}
    return render(
        request,
        "exhibits/exhibit_detail.html",
        context,
        status=404 if exhibit is None else 200,
    )


def exhibit_edit(request, exhibit_id):
    authors = load_authors()
    collections = load_collections()
    conditions = load_conditions()
    exhibits_dict = load_exhibits(authors, collections, conditions)
    exhibit = exhibits_dict.get(exhibit_id)

    if exhibit is None:
        return render(
            request,
            "exhibits/exhibit_edit.html",
            {"exhibit": None},
            status=404,
        )

    current_year = date.today().year
    errors = {}
    form = _exhibit_form_data(exhibit)

    if request.method == "POST":
        form = {
            "name": request.POST.get("name", "").strip(),
            "author_id": request.POST.get("author_id", "").strip(),
            "collection_id": request.POST.get("collection_id", "").strip(),
            "condition_id": request.POST.get("condition_id", "").strip(),
            "year": request.POST.get("year", "").strip(),
            "price": request.POST.get("price", "").strip().replace(",", "."),
            "is_available": request.POST.get("is_available") == "on",
        }

        if not form["name"]:
            errors["name"] = "Введите название экспоната."
        elif len(form["name"]) > 200:
            errors["name"] = "Название не должно быть длиннее 200 символов."

        author = authors.get(_parse_int(form["author_id"]))
        if author is None:
            errors["author_id"] = "Выберите автора из списка."

        collection = collections.get(_parse_int(form["collection_id"]))
        if collection is None:
            errors["collection_id"] = "Выберите коллекцию из списка."

        condition = conditions.get(_parse_int(form["condition_id"]))
        if condition is None:
            errors["condition_id"] = "Выберите состояние из списка."

        year = _parse_int(form["year"])
        if year is None or year < 0 or year > current_year:
            errors["year"] = (
                f"Год должен быть целым числом от 0 до {current_year}."
            )

        price = None
        try:
            price = Decimal(form["price"])
            if (
                not price.is_finite()
                or price < 0
                or price >= Decimal("10000000000")
            ):
                raise InvalidOperation
            price = price.quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            price = None
            errors["price"] = (
                "Стоимость должна быть неотрицательным числом "
                "не больше 10 000 000 000."
            )

        if not errors:
            update_exhibit(
                exhibit_id=exhibit.id,
                name=form["name"],
                author_id=author.id,
                collection_id=collection.id,
                condition_id=condition.id,
                year=year,
                price=price,
                is_available=form["is_available"],
            )
            messages.success(
                request,
                f"Экспонат «{form['name']}» сохранён.",
            )
            return redirect("exhibits:detail", exhibit_id=exhibit.id)

    context = {
        "exhibit": exhibit,
        "form": form,
        "errors": errors,
        "authors": list(authors.values()),
        "collections": list(collections.values()),
        "conditions": list(conditions.values()),
        "current_year": current_year,
    }
    return render(
        request,
        "exhibits/exhibit_edit.html",
        context,
        status=400 if errors else 200,
    )


def exhibit_search(request):
    query = request.GET.get("q", "").strip()
    results = []
    
    if query:
        sql = """
            SELECT e.id, e.name, e.year, e.price, a.lastname AS author
            FROM exhibits e
            LEFT JOIN authors a ON e.author_id = a.id
            WHERE e.name ILIKE %s
            ORDER BY e.year DESC
        """
        results = execute(sql, (f"%{query}%",), fetch="all")
        
    return render(request, "exhibits/exhibit_search.html", {
        "query": query,
        "exhibits": results
    })

def exhibits_statistics(request):
    sql = """
        SELECT c.name AS collection_name, 
               COUNT(e.id) AS exhibits_count,
               COALESCE(SUM(e.price), 0) AS total_price
        FROM collections c
        LEFT JOIN exhibits e ON c.id = e.collection_id
        GROUP BY c.id, c.name
        ORDER BY exhibits_count DESC
    """
    stats = execute(sql, fetch="all")
    
    return render(request, "exhibits/exhibit_statistics.html", {
        "statistics": stats
    })