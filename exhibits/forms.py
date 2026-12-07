from datetime import date
from decimal import Decimal

from django import forms

from museum.forms import BootstrapForm, CommaDecimalField
from storage import load_authors, load_collections, load_conditions


class ExhibitForm(BootstrapForm):
    name = forms.CharField(
        label="Название",
        max_length=200,
        error_messages={
            "required": "Введите название экспоната.",
            "max_length": "Название не должно быть длиннее 200 символов.",
        },
    )
    author = forms.TypedChoiceField(
        label="Автор",
        coerce=int,
        choices=(),
        error_messages={
            "required": "Выберите автора из списка.",
            "invalid_choice": "Выберите автора из списка.",
        },
    )
    collection = forms.TypedChoiceField(
        label="Коллекция",
        coerce=int,
        choices=(),
        error_messages={
            "required": "Выберите коллекцию из списка.",
            "invalid_choice": "Выберите коллекцию из списка.",
        },
    )
    condition = forms.TypedChoiceField(
        label="Состояние",
        coerce=int,
        choices=(),
        error_messages={
            "required": "Выберите состояние из списка.",
            "invalid_choice": "Выберите состояние из списка.",
        },
    )
    year = forms.IntegerField(
        label="Год создания",
        min_value=0,
        max_value=date.today().year,
        error_messages={
            "required": "Введите год создания.",
            "invalid": "Год должен быть целым числом.",
            "min_value": "Год не может быть отрицательным.",
            "max_value": (
                f"Год не может быть больше {date.today().year}."
            ),
        },
    )
    price = CommaDecimalField(
        label="Стоимость, руб.",
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0"),
        max_value=Decimal("9999999999.99"),
        error_messages={
            "required": "Введите стоимость экспоната.",
            "invalid": "Стоимость должна быть числом.",
            "max_digits": "Слишком много цифр в стоимости.",
            "max_decimal_places": "Не более двух знаков после запятой.",
            "max_value": "Стоимость не должна превышать 9 999 999 999.99.",
            "min_value": "Стоимость не может быть отрицательной.",
        },
    )
    is_available = forms.BooleanField(
        label="Доступен для выставки",
        required=False,
        initial=True,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.authors = load_authors()
        self.collections = load_collections()
        self.conditions = load_conditions()

        self.fields["author"].choices = [
            (author_id, author.get_full_name())
            for author_id, author in self.authors.items()
        ]
        self.fields["collection"].choices = [
            (collection_id, collection.name)
            for collection_id, collection in self.collections.items()
        ]
        self.fields["condition"].choices = [
            (condition_id, condition.label)
            for condition_id, condition in self.conditions.items()
        ]

    def clean(self):
        cleaned_data = super().clean()

        lookups = (
            ("author", self.authors, "автора"),
            ("collection", self.collections, "коллекцию"),
            ("condition", self.conditions, "состояние"),
        )
        for field_name, objects, label in lookups:
            object_id = cleaned_data.get(field_name)
            if object_id is None:
                continue
            obj = objects.get(object_id)
            if obj is None:
                self.add_error(
                    field_name,
                    f"Выберите {label} из списка.",
                )
            else:
                cleaned_data[field_name] = obj

        return cleaned_data
