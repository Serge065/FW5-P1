from django import forms

from museum.forms import BootstrapForm
from storage import collection_name_exists


class CollectionForm(BootstrapForm):
    name = forms.CharField(
        label="Название",
        max_length=150,
        error_messages={
            "required": "Введите название коллекции.",
            "max_length": "Название не должно быть длиннее 150 символов.",
        },
    )
    description = forms.CharField(
        label="Описание",
        required=False,
        widget=forms.Textarea(attrs={"rows": 4}),
    )

    def __init__(self, *args, exclude_id=None, **kwargs):
        self.exclude_id = exclude_id
        super().__init__(*args, **kwargs)

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if collection_name_exists(name, exclude_id=self.exclude_id):
            raise forms.ValidationError(
                "Коллекция с таким названием уже существует."
            )
        return name
