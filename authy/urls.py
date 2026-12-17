from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import SignInForm

urlpatterns = [
    path("sign-up/", views.register, name="sign-up"),
    path(
        "sign-in/",
        auth_views.LoginView.as_view(
            template_name="authy/sign-in.html",
            authentication_form=SignInForm,
            redirect_authenticated_user=True,
        ),
        name="sign-in",
    ),
    # Logging out is POST-only since Django 5; the nav renders a small form for it.
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profileedit/", views.EditProfile, name="editprofile"),
    path("profile/<str:username>/", views.UserProfile, name="profile"),
]
