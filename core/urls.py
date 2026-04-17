from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("reset/", views.reset_view, name="reset"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("products/", views.products_view, name="products"),
    path("products/delete/<int:product_id>/", views.delete_product_view, name="delete_product"),
    path("estoque/", views.estoque_view, name="estoque"),
    path("recibos/", views.recibos_view, name="recibos"),
]
