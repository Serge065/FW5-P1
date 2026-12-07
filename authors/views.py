from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    UpdateView,
)

from models.authors import create_author
from museum.mixins import DataMixin
from storage import (
    insert_author,
    load_authors,
    load_collections,
    load_conditions,
    load_exhibits,
    update_author,
)

from .forms import AuthorForm


class AuthorListView(DataMixin, ListView):
    template_name = "authors/author_list.html"
    context_object_name = "authors"
    title_page = "Авторы"

    def get_queryset(self):
        self.query = self.request.GET.get("q", "").strip()
        authors = list(load_authors().values())
        if self.query:
            query = self.query.lower()
            authors = [
                author for author in authors
                if query in author.name.lower()
                or query in author.lastname.lower()
            ]
        return authors

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["q"] = self.query
        context["total_authors"] = len(self.object_list)
        return self.get_mixin_context(context)


class AuthorDetailView(DataMixin, DetailView):
    template_name = "authors/author_detail.html"
    context_object_name = "author"
    pk_url_kwarg = "author_id"

    def get_object(self, queryset=None):
        self.authors = load_authors()
        return self.authors.get(self.kwargs["author_id"])

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data(object=self.object)
        status = 404 if self.object is None else 200
        return self.render_to_response(context, status=status)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["author"] = self.object

        if self.object is None:
            context["exhibits"] = []
            return self.get_mixin_context(
                context,
                title="Автор не найден",
            )

        collections = load_collections()
        conditions = load_conditions()
        exhibits_dict = load_exhibits(
            self.authors,
            collections,
            conditions,
        )
        context["exhibits"] = [
            exhibit for exhibit in exhibits_dict.values()
            if exhibit.author and exhibit.author.id == self.object.id
        ]
        return self.get_mixin_context(
            context,
            title=self.object.get_full_name(),
        )


class AuthorCreateView(DataMixin, CreateView):
    template_name = "authors/author_form.html"
    form_class = AuthorForm
    context_object_name = "author"
    title_page = "Добавление автора"

    def form_valid(self, form):
        data = form.cleaned_data
        author = create_author(data["name"], data["lastname"])
        author.id = insert_author(author)
        self.object = author
        messages.success(
            self.request,
            f"Автор «{author.get_full_name()}» добавлен.",
        )
        return redirect("authors:detail", author_id=author.id)


class AuthorUpdateView(DataMixin, UpdateView):
    template_name = "authors/author_form.html"
    form_class = AuthorForm
    context_object_name = "author"
    pk_url_kwarg = "author_id"
    title_page = "Редактирование автора"

    def get_object(self, queryset=None):
        author = load_authors().get(self.kwargs["author_id"])
        if author is None:
            raise Http404("Автор не найден")
        return author

    def get_initial(self):
        return {
            "name": self.object.name,
            "lastname": self.object.lastname,
        }

    def form_valid(self, form):
        data = form.cleaned_data
        update_author(
            self.object.id,
            data["name"],
            data["lastname"],
        )
        messages.success(
            self.request,
            f"Автор «{data['name']} {data['lastname']}» сохранён.",
        )
        return redirect("authors:detail", author_id=self.object.id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["author"] = self.object
        return self.get_mixin_context(
            context,
            title=f"Редактирование: {self.object.get_full_name()}",
        )
