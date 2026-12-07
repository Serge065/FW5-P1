from django import forms

from museum.forms import BootstrapForm


class AuthorForm(BootstrapForm):
    name = forms.CharField(
        label="Имя",
        max_length=100,
        error_messages={
            "required": "Введите имя автора.",
            "max_length": "Имя не должно быть длиннее 100 символов.",
        },
    )
    lastname = forms.CharField(
        label="Фамилия",
        max_length=100,
        error_messages={
            "required": "Введите фамилию автора.",
            "max_length": "Фамилия не должна быть длиннее 100 символов.",
        },
    )
