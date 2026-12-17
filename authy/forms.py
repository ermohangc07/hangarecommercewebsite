from django import forms
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from authy.models import Profile
from shop.forms import StyledFormMixin


class SignInForm(StyledFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Your username", "autocomplete": "username"}
        )
        self.fields["password"].widget.attrs.update(
            {"placeholder": "••••••••", "autocomplete": "current-password"}
        )


class UserRegisterForm(StyledFormMixin, UserCreationForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email"})
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Choose a username", "autocomplete": "username"}
        )
        self.fields["username"].help_text = ""
        self.fields["password1"].help_text = "At least 8 characters, not too common."
        self.fields["password2"].help_text = ""
        for name in ("password1", "password2"):
            self.fields[name].widget.attrs["autocomplete"] = "new-password"

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class EditProfileForm(StyledFormMixin, forms.ModelForm):
    image = forms.ImageField(
        label="Profile photo", required=False, widget=forms.FileInput(attrs={"accept": "image/*"})
    )
    url = forms.URLField(label="Website", required=False, assume_scheme="https")

    class Meta:
        model = Profile
        fields = ["image", "first_name", "last_name", "bio", "url", "location"]
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "bio": forms.Textarea(attrs={"rows": 3, "placeholder": "A line about yourself"}),
            "location": forms.TextInput(attrs={"placeholder": "City, Country"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if settings.DEMO_MODE:
            # The live demo has no writable disk for uploads.
            del self.fields["image"]
        else:
            self.fields["image"].widget.attrs["class"] = "input file-input"
        self.fields["url"].widget.attrs.update({"class": "input", "placeholder": "https://"})
