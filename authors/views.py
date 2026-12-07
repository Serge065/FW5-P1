from django.contrib import messages
from django.shortcuts import redirect, render

from storage import (
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
    update_author,
)


def authors(request):
    authors_dict = load_authors()
    context = {"authors": list(authors_dict.values())}
    return render(request, "authors/author_list.html", context)


def author_detail(request, author_id):
    authors_dict = load_authors()
    author = authors_dict.get(author_id)

    if author is None:
        return render(
            request,
            "authors/author_detail.html",
            {"author": None},
            status=404,
        )

    collections = load_collections()
    conditions = load_conditions()
    exhibits_dict = load_exhibits(authors_dict, collections, conditions)

    author_exhibits = [
        ex for ex in exhibits_dict.values()
        if ex.author and ex.author.id == author_id
    ]

    context = {"author": author, "exhibits": author_exhibits}
    return render(request, "authors/author_detail.html", context)


def author_edit(request, author_id):
    authors_dict = load_authors()
    author = authors_dict.get(author_id)

    if author is None:
        return render(
            request,
            "authors/author_edit.html",
            {"author": None},
            status=404,
        )

    errors = {}
    form = {"name": author.name, "lastname": author.lastname}

    if request.method == "POST":
        form = {
            "name": request.POST.get("name", "").strip(),
            "lastname": request.POST.get("lastname", "").strip(),
        }

        if not form["name"]:
            errors["name"] = "Введите имя автора."
        elif len(form["name"]) > 100:
            errors["name"] = "Имя не должно быть длиннее 100 символов."

        if not form["lastname"]:
            errors["lastname"] = "Введите фамилию автора."
        elif len(form["lastname"]) > 100:
            errors["lastname"] = "Фамилия не должна быть длиннее 100 символов."

        if not errors:
            update_author(author.id, form["name"], form["lastname"])
            messages.success(
                request,
                f"Автор «{form['name']} {form['lastname']}» сохранён.",
            )
            return redirect("authors:detail", author_id=author.id)

    context = {"author": author, "form": form, "errors": errors}
    return render(
        request,
        "authors/author_edit.html",
        context,
        status=400 if errors else 200,
    )
