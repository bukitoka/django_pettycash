from django import forms


class BootstrapFormMixin(forms.BaseForm):
    """Add Bootstrap 5 classes to every widget, including the invalid state."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.Select):
                css = "form-select"
            elif isinstance(widget, forms.FileInput):
                css = "custom-file-input"
            else:
                css = "form-control specialform"
            if self.is_bound and name in self.errors:
                css += " is-invalid"
            widget.attrs["class"] = css


class RupiahField(forms.IntegerField):
    """Whole rupiah amount that accepts thousands separators, e.g. "1.500.000"."""

    widget = forms.TextInput

    def widget_attrs(self, widget):
        return {"inputmode": "numeric", "data-rupiah": "", "autocomplete": "off"}

    def prepare_value(self, value):
        if isinstance(value, int):
            return f"{value:,}".replace(",", ".")
        return value

    def to_python(self, value):
        if isinstance(value, str):
            value = value.replace(".", "").replace(" ", "")
        return super().to_python(value)
