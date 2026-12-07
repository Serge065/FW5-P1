from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from db import execute
from models.exhibits import create_exhibit
from museum.mixins import DataMixin
from storage import (
    insert_exhibit,
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
    update_exhibit,
)

from .forms import ExhibitForm


def _to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _load_exhibit_data():
    authors = load_authors()
    collections = load_collections()
    conditions = load_conditions()
    exhibits = load_exhibits(authors, collections, conditions)
    return exhibits, authors, collections, conditions


class ExhibitListView(DataMixin, ListView):
    template_name = "exhibits/exhibit_list.html"
    context_object_name = "exhibits"
    title_page = "Экспонаты"

    def get_queryset(self):
        exhibits, authors, collections, conditions = _load_exhibit_data()
        self.authors = authors
        self.collections = collections
        self.conditions = conditions

        self.query = self.request.GET.get("q", "").strip()
        self.selected_author = self.request.GET.get("author", "").strip()
        self.selected_collection = self.request.GET.get(
            "collection", ""
        ).strip()
        self.selected_condition = self.request.GET.get(
            "condition", ""
        ).strip()
        self.selected_available = self.request.GET.get(
            "available", ""
        ).strip()
        self.sort = self.request.GET.get("sort", "name")
        self.filter_error = None

        items = list(exhibits.values())

        if self.query:
            query = self.query.lower()
            items = [
                exhibit for exhibit in items
                if query in exhibit.name.lower()
                or query in exhibit.author.get_full_name().lower()
                or query in exhibit.collection.name.lower()
            ]

        author_id = _to_int(self.selected_author)
        if self.selected_author:
            if author_id is None or author_id not in authors:
                self.filter_error = "Проверьте выбранные значения фильтра."
                items = []
            else:
                items = [
                    exhibit for exhibit in items
                    if exhibit.author.id == author_id
                ]

        collection_id = _to_int(self.selected_collection)
        if self.selected_collection:
            if collection_id is None or collection_id not in collections:
                self.filter_error = "Проверьте выбранные значения фильтра."
                items = []
            else:
                items = [
                    exhibit for exhibit in items
                    if exhibit.collection.id == collection_id
                ]

        condition_id = _to_int(self.selected_condition)
        if self.selected_condition:
            if condition_id is None or condition_id not in conditions:
                self.filter_error = "Проверьте выбранные значения фильтра."
                items = []
            else:
                items = [
                    exhibit for exhibit in items
                    if exhibit.condition.id == condition_id
                ]

        if self.selected_available:
            if self.selected_available not in ("yes", "no"):
                self.filter_error = "Проверьте выбранные значения фильтра."
                items = []
            else:
                expected = self.selected_available == "yes"
                items = [
                    exhibit for exhibit in items
                    if exhibit.is_available is expected
                ]

        if self.sort == "year":
            items.sort(key=lambda exhibit: exhibit.year, reverse=True)
        elif self.sort == "price":
            items.sort(key=lambda exhibit: exhibit.price, reverse=True)
        elif self.sort == "price_asc":
            items.sort(key=lambda exhibit: exhibit.price)
        else:
            self.sort = "name"
            items.sort(key=lambda exhibit: exhibit.name.lower())

        return items

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "authors": sorted(
                self.authors.values(),
                key=lambda author: author.get_full_name().lower(),
            ),
            "collections": list(self.collections.values()),
            "conditions": list(self.conditions.values()),
            "q": self.query,
            "selected_author": self.selected_author,
            "selected_collection": self.selected_collection,
            "selected_condition": self.selected_condition,
            "selected_available": self.selected_available,
            "sort": self.sort,
            "filter_error": self.filter_error,
            "total_exhibits": len(self.object_list),
        })
        return self.get_mixin_context(context)


class ExhibitDetailView(DataMixin, DetailView):
    template_name = "exhibits/exhibit_detail.html"
    context_object_name = "exhibit"
    pk_url_kwarg = "exhibit_id"

    def get_object(self, queryset=None):
        exhibits, _, _, _ = _load_exhibit_data()
        return exhibits.get(self.kwargs["exhibit_id"])

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data(object=self.object)
        status = 404 if self.object is None else 200
        return self.render_to_response(context, status=status)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["exhibit"] = self.object
        title = self.object.name if self.object else "Экспонат не найден"
        return self.get_mixin_context(context, title=title)


class ExhibitCreateView(DataMixin, CreateView):
    template_name = "exhibits/exhibit_form.html"
    form_class = ExhibitForm
    context_object_name = "exhibit"
    title_page = "Добавление экспоната"

    def get_initial(self):
        initial = super().get_initial()
        initial.update({
            "is_available": True,
            "year": date.today().year,
            "price": Decimal("0"),
        })
        return initial

    def form_valid(self, form):
        data = form.cleaned_data
        exhibit = create_exhibit(
            name=data["name"],
            author=data["author"],
            collection=data["collection"],
            condition=data["condition"],
            year=data["year"],
            price=data["price"],
            is_available=data["is_available"],
        )
        exhibit.id = insert_exhibit(exhibit)
        self.object = exhibit
        messages.success(
            self.request,
            f"Экспонат «{exhibit.name}» добавлен.",
        )
        return redirect("exhibits:detail", exhibit_id=exhibit.id)


class ExhibitUpdateView(DataMixin, UpdateView):
    template_name = "exhibits/exhibit_form.html"
    form_class = ExhibitForm
    context_object_name = "exhibit"
    pk_url_kwarg = "exhibit_id"
    title_page = "Редактирование экспоната"

    def get_object(self, queryset=None):
        exhibits, _, _, _ = _load_exhibit_data()
        exhibit = exhibits.get(self.kwargs["exhibit_id"])
        if exhibit is None:
            raise Http404("Экспонат не найден")
        return exhibit

    def get_initial(self):
        exhibit = self.object
        return {
            "name": exhibit.name,
            "author": exhibit.author.id,
            "collection": exhibit.collection.id,
            "condition": exhibit.condition.id,
            "year": exhibit.year,
            "price": exhibit.price,
            "is_available": exhibit.is_available,
        }

    def form_valid(self, form):
        data = form.cleaned_data
        update_exhibit(
            exhibit_id=self.object.id,
            name=data["name"],
            author_id=data["author"].id,
            collection_id=data["collection"].id,
            condition_id=data["condition"].id,
            year=data["year"],
            price=data["price"],
            is_available=data["is_available"],
        )
        messages.success(
            self.request,
            f"Экспонат «{data['name']}» сохранён.",
        )
        return redirect("exhibits:detail", exhibit_id=self.object.id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["exhibit"] = self.object
        return self.get_mixin_context(
            context,
            title=f"Редактирование: {self.object.name}",
        )


class ExhibitSearchView(DataMixin, ListView):
    template_name = "exhibits/exhibit_search.html"
    context_object_name = "exhibits"
    title_page = "Поиск экспонатов"

    def get_queryset(self):
        self.query = self.request.GET.get("q", "").strip()
        if not self.query:
            return []

        sql = """
            SELECT e.id, e.name, e.year, e.price, a.lastname AS author
            FROM exhibits e
            LEFT JOIN authors a ON e.author_id = a.id
            WHERE e.name ILIKE %s
            ORDER BY e.year DESC
        """
        return execute(sql, (f"%{self.query}%",), fetch="all")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.query
        context["total_exhibits"] = len(self.object_list)
        return self.get_mixin_context(context)


class ExhibitStatisticsView(DataMixin, TemplateView):
    template_name = "exhibits/exhibit_statistics.html"
    title_page = "Статистика"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sql = """
            SELECT c.name AS collection_name,
                   COUNT(e.id) AS exhibits_count,
                   COALESCE(SUM(e.price), 0) AS total_price
            FROM collections c
            LEFT JOIN exhibits e ON c.id = e.collection_id
            GROUP BY c.id, c.name
            ORDER BY exhibits_count DESC
        """
        context["statistics"] = execute(sql, fetch="all")
        return self.get_mixin_context(context)
