import random
import string

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, ProductForm, RegisterForm, ResetPasswordForm, StockMovementForm
from .models import Movement, Product, Recibo


def generate_random_password(length=10):
    characters = string.ascii_letters + string.digits + "!@#$%"
    return "".join(random.choice(characters) for _ in range(length))


def get_estoque(product):
    entrada = product.movements.filter(tipo="entrada").aggregate(total=Sum("quantidade"))["total"] or 0
    saida = product.movements.filter(tipo="saida").aggregate(total=Sum("quantidade"))["total"] or 0
    return entrada - saida


def index(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return redirect("login")


def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        identifier = form.cleaned_data["identifier"].strip()
        password = form.cleaned_data["password"]
        user = None

        if "@" in identifier:
            user = User.objects.filter(email__iexact=identifier).first()
        else:
            user = User.objects.filter(username__iexact=identifier).first()

        if user is not None:
            user = authenticate(request, username=user.username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Login realizado com sucesso.")
            return redirect("dashboard")

        messages.error(request, "Usuário/Email ou senha incorretos.")

    return render(request, "login.html", {"form": form})


def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        User.objects.create_user(
            username=form.cleaned_data["username"],
            email=form.cleaned_data["email"],
            password=form.cleaned_data["password1"],
        )
        messages.success(request, "Cadastro realizado com sucesso!")
        return redirect("login")

    return render(request, "register.html", {"form": form})


def reset_view(request):
    form = ResetPasswordForm(request.POST or None)
    new_password = None
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            messages.error(request, "Email não encontrado.")
        else:
            new_password = generate_random_password()
            user.set_password(new_password)
            user.save()
            messages.success(request, "Senha redefinida com sucesso. Use a nova senha abaixo e altere-a depois.")

    return render(request, "reset_password.html", {"form": form, "new_password": new_password})


def logout_view(request):
    logout(request)
    messages.info(request, "Você saiu da sessão.")
    return redirect("login")


@login_required
def dashboard(request):
    products_count = Product.objects.count()
    movements_count = Movement.objects.count()
    users_count = User.objects.count()
    return render(
        request,
        "dashboard.html",
        {
            "products_count": products_count,
            "movements_count": movements_count,
            "users_count": users_count,
        },
    )


@login_required
def products_view(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Produto cadastrado com sucesso.")
        return redirect("products")

    products_list = Product.objects.order_by("id")
    return render(request, "products.html", {"products": products_list, "form": form})


@login_required
def delete_product_view(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, pk=product_id)
        product.delete()
        messages.success(request, "Produto excluído com sucesso.")
    return redirect("products")


@login_required
def estoque_view(request):
    form = StockMovementForm(request.POST or None)
    current_stock = 0

    if request.method == "POST":
        if form.is_valid():
            action = form.cleaned_data["action"]
            selected_product = form.cleaned_data["product"]
            quantidade = form.cleaned_data["quantidade"]
            recebedor = form.cleaned_data["recebedor"]
            observacao = form.cleaned_data["observacao"]
            current_stock = get_estoque(selected_product)

            if action == "entrada":
                Movement.objects.create(
                    product=selected_product,
                    tipo="entrada",
                    quantidade=quantidade,
                    observacao=observacao,
                    usuario=request.user.username,
                )
                messages.success(request, "Entrada registrada com sucesso.")
                return redirect("estoque")

            if action == "saida":
                if quantidade > current_stock:
                    messages.error(request, "Estoque insuficiente.")
                else:
                    Movement.objects.create(
                        product=selected_product,
                        tipo="saida",
                        quantidade=quantidade,
                        observacao=observacao,
                        usuario=request.user.username,
                    )
                    numero_recibo = f"REC-{random.randint(100000, 999999)}"
                    Recibo.objects.create(
                        numero_recibo=numero_recibo,
                        produto=selected_product.name_produto,
                        quantidade=quantidade,
                        usuario=request.user.username,
                        recebedor=recebedor,
                        observacao=observacao,
                    )
                    messages.success(request, f"Saída registrada e recibo {numero_recibo} criado.")
                    return redirect("estoque")
        else:
            selected_product = form.cleaned_data.get("product") if form.is_bound else None
            if selected_product:
                current_stock = get_estoque(selected_product)
    else:
        if form.fields["product"].queryset.exists():
            selected_product = form.fields["product"].queryset.first()
            current_stock = get_estoque(selected_product)

    return render(
        request,
        "estoque.html",
        {
            "form": form,
            "current_stock": current_stock,
        },
    )


@login_required
def recibos_view(request):
    recibos_list = Recibo.objects.order_by("-data")
    return render(request, "recibos.html", {"recibos": recibos_list})
