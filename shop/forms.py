from django import forms

from .models import Contact


class StyledFormMixin:
    """Adds the shared ``input`` class so every field picks up the design system."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            css = "textarea" if isinstance(widget, forms.Textarea) else "input"
            widget.attrs.setdefault("class", css)
            widget.attrs.setdefault("id", f"id_{name}")


class ContactForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["name", "email", "phone", "desc"]
        labels = {"desc": "Message", "phone": "Phone (optional)"}
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Jane Doe", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"placeholder": "98XXXXXXXX", "autocomplete": "tel"}),
            "desc": forms.Textarea(attrs={"rows": 5, "placeholder": "How can we help?"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"] = forms.EmailField(
            max_length=500, widget=self.Meta.widgets["email"]
        )
        self.fields["email"].widget.attrs["class"] = "input"
        self.fields["phone"].required = False


class CheckoutForm(StyledFormMixin, forms.Form):
    items_json = forms.CharField(widget=forms.HiddenInput)
    name = forms.CharField(max_length=90, widget=forms.TextInput(attrs={"autocomplete": "name"}))
    email = forms.EmailField(max_length=111, widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    phone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={"autocomplete": "tel"}))
    address1 = forms.CharField(
        label="Address", max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Street and house number", "autocomplete": "address-line1"}),
    )
    address2 = forms.CharField(
        label="Apartment, suite, etc. (optional)", max_length=30, required=False,
        widget=forms.TextInput(attrs={"autocomplete": "address-line2"}),
    )
    city = forms.CharField(max_length=111, widget=forms.TextInput(attrs={"autocomplete": "address-level2"}))
    state = forms.CharField(
        label="State / Province", max_length=111,
        widget=forms.TextInput(attrs={"autocomplete": "address-level1"}),
    )
    zip_code = forms.CharField(
        label="Postal code", max_length=20,
        widget=forms.TextInput(attrs={"autocomplete": "postal-code"}),
    )


class TrackerForm(StyledFormMixin, forms.Form):
    order_id = forms.IntegerField(
        label="Order number", min_value=1,
        widget=forms.NumberInput(attrs={"placeholder": "e.g. 1024", "inputmode": "numeric"}),
    )
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "you@example.com"}))
