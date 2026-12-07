from django import forms


class BootstrapForm(forms.Form):
    """Базовая форма с классами Bootstrap для полей."""

    def __init__(self, *args, instance=None, **kwargs):
        # instance принимается для совместимости с CreateView/UpdateView,
        # хотя формы музея не являются ModelForm.
        self.instance = instance
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css_class = "form-check-input"
            elif isinstance(widget, forms.Select):
                css_class = "form-select"
            else:
                css_class = "form-control"

            current = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{css_class} {current}".strip()


class CommaDecimalField(forms.DecimalField):
    """DecimalField, принимающий запятую в качестве разделителя."""

    def to_python(self, value):
        if isinstance(value, str):
            value = value.strip().replace(",", ".")
        return super().to_python(value)
