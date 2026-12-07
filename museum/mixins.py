class DataMixin:
    """Общие настройки классовых представлений музея."""

    # Заголовок страницы по умолчанию.
    title_page = None

    # Количество записей на странице для ListView.
    paginate_by = 3

    # Дополнительные статические данные для шаблона.
    extra_context = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.extra_context = dict(self.extra_context or {})
        if self.title_page:
            self.extra_context.setdefault("title", self.title_page)

    def get_mixin_context(self, context, **kwargs):
        """Дополняет контекст заголовком и общими данными."""
        if self.title_page:
            context.setdefault("title", self.title_page)
        context.update(self.extra_context)
        context.update(kwargs)
        return context
