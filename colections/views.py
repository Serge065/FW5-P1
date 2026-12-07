from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    UpdateView,
)

from models.collections import create_collection
from museum.mixins import DataMixin
from storage import (
    insert_collection,
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
    update_collection,
)

from .forms import CollectionForm


class CollectionListView(DataMixin, ListView):
    template_name = "collections/collection_list.html"
    context_object_name = "collections"
    title_page = "Коллекции"

    def get_queryset(self):
        self.query = self.request.GET.get("q", "").strip()
        collections = list(load_collections().values())
        if self.query:
            query = self.query.lower()
            collections = [
                collection for collection in collections
                if query in collection.name.lower()
                or query in (collection.description or "").lower()
            ]
        return collections

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["q"] = self.query
        context["total_collections"] = len(self.object_list)
        return self.get_mixin_context(context)


class CollectionDetailView(DataMixin, DetailView):
    template_name = "collections/collection_detail.html"
    context_object_name = "collection"
    pk_url_kwarg = "collection_id"

    def get_object(self, queryset=None):
        self.collections = load_collections()
        return self.collections.get(self.kwargs["collection_id"])

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data(object=self.object)
        status = 404 if self.object is None else 200
        return self.render_to_response(context, status=status)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["collection"] = self.object

        if self.object is None:
            context["exhibits"] = []
            return self.get_mixin_context(
                context,
                title="Коллекция не найдена",
            )

        authors = load_authors()
        conditions = load_conditions()
        exhibits_dict = load_exhibits(
            authors,
            self.collections,
            conditions,
        )
        context["exhibits"] = [
            exhibit for exhibit in exhibits_dict.values()
            if exhibit.collection and exhibit.collection.id == self.object.id
        ]
        return self.get_mixin_context(
            context,
            title=self.object.name,
        )


class CollectionCreateView(DataMixin, CreateView):
    template_name = "collections/collection_form.html"
    form_class = CollectionForm
    context_object_name = "collection"
    title_page = "Добавление коллекции"

    def form_valid(self, form):
        data = form.cleaned_data
        collection = create_collection(
            data["name"],
            data["description"],
        )
        collection.id = insert_collection(collection)
        self.object = collection
        messages.success(
            self.request,
            f"Коллекция «{collection.name}» добавлена.",
        )
        return redirect(
            "collections:detail",
            collection_id=collection.id,
        )


class CollectionUpdateView(DataMixin, UpdateView):
    template_name = "collections/collection_form.html"
    form_class = CollectionForm
    context_object_name = "collection"
    pk_url_kwarg = "collection_id"
    title_page = "Редактирование коллекции"

    def get_object(self, queryset=None):
        collection = load_collections().get(self.kwargs["collection_id"])
        if collection is None:
            raise Http404("Коллекция не найдена")
        return collection

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["exclude_id"] = self.object.id
        return kwargs

    def get_initial(self):
        return {
            "name": self.object.name,
            "description": self.object.description or "",
        }

    def form_valid(self, form):
        data = form.cleaned_data
        update_collection(
            self.object.id,
            data["name"],
            data["description"],
        )
        messages.success(
            self.request,
            f"Коллекция «{data['name']}» сохранена.",
        )
        return redirect(
            "collections:detail",
            collection_id=self.object.id,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["collection"] = self.object
        return self.get_mixin_context(
            context,
            title=f"Редактирование: {self.object.name}",
        )
