from django.contrib import messages
from django.shortcuts import redirect, render

from storage import (
    collection_name_exists,
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
    update_collection,
)


def collections(request):
    colls = load_collections()
    context = {"collections": list(colls.values())}
    return render(request, "collections/collection_list.html", context)


def collection_detail(request, collection_id):
    colls = load_collections()
    collection = colls.get(collection_id)

    if collection is None:
        return render(
            request,
            "collections/collection_detail.html",
            {"collection": None},
            status=404,
        )

    authors_dict = load_authors()
    conditions = load_conditions()
    exhibits_dict = load_exhibits(authors_dict, colls, conditions)

    collection_exhibits = [
        ex for ex in exhibits_dict.values()
        if ex.collection and ex.collection.id == collection_id
    ]

    context = {"collection": collection, "exhibits": collection_exhibits}
    return render(request, "collections/collection_detail.html", context)


def collection_edit(request, collection_id):
    colls = load_collections()
    collection = colls.get(collection_id)

    if collection is None:
        return render(
            request,
            "collections/collection_edit.html",
            {"collection": None},
            status=404,
        )

    errors = {}
    form = {
        "name": collection.name,
        "description": collection.description or "",
    }

    if request.method == "POST":
        form = {
            "name": request.POST.get("name", "").strip(),
            "description": request.POST.get("description", "").strip(),
        }

        if not form["name"]:
            errors["name"] = "Введите название коллекции."
        elif len(form["name"]) > 150:
            errors["name"] = "Название не должно быть длиннее 150 символов."
        elif collection_name_exists(form["name"], exclude_id=collection.id):
            errors["name"] = "Коллекция с таким названием уже существует."

        if not errors:
            update_collection(
                collection.id,
                form["name"],
                form["description"],
            )
            messages.success(
                request,
                f"Коллекция «{form['name']}» сохранена.",
            )
            return redirect("collections:detail", collection_id=collection.id)

    context = {"collection": collection, "form": form, "errors": errors}
    return render(
        request,
        "collections/collection_edit.html",
        context,
        status=400 if errors else 200,
    )
