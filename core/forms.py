from django import forms
from django.contrib.auth.models import User

from .models import Product


class LoginForm(forms.Form):
    identifier = forms.CharField(label="Usuário ou Email", max_length=150, widget=forms.TextInput(attrs={"placeholder": "Usuário ou Email"}))
    password = forms.CharField(label="Senha", widget=forms.PasswordInput(attrs={"placeholder": "Senha"}))


class RegisterForm(forms.Form):
    username = forms.CharField(label="Usuário", max_length=150, widget=forms.TextInput(attrs={"placeholder": "Usuário"}))
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={"placeholder": "Email"}))
    password1 = forms.CharField(label="Senha", widget=forms.PasswordInput(attrs={"placeholder": "Senha"}))
    password2 = forms.CharField(label="Confirmar senha", widget=forms.PasswordInput(attrs={"placeholder": "Confirmar senha"}))

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Usuário já cadastrado.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email já cadastrado.")
        return email.lower()

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "As senhas não coincidem.")

        if password1 and len(password1) < 8:
            self.add_error("password1", "A senha deve ter no mínimo 8 caracteres.")

        return cleaned_data


class ResetPasswordForm(forms.Form):
    email = forms.EmailField(label="Email cadastrado", widget=forms.EmailInput(attrs={"placeholder": "Email"}))


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name_produto", "tipo_produto", "categoria_produto", "estoque_minimo", "observacao_produto"]
        widgets = {
            "name_produto": forms.TextInput(attrs={"placeholder": "Nome do produto"}),
            "tipo_produto": forms.TextInput(attrs={"placeholder": "Tipo"}),
            "categoria_produto": forms.TextInput(attrs={"placeholder": "Categoria"}),
            "estoque_minimo": forms.NumberInput(attrs={"min": 0}),
            "observacao_produto": forms.Textarea(attrs={"rows": 3, "placeholder": "Observação"}),
        }
        labels = {
            "name_produto": "Nome do produto",
            "tipo_produto": "Tipo",
            "categoria_produto": "Categoria",
            "estoque_minimo": "Estoque mínimo",
            "observacao_produto": "Observação",
        }


class StockMovementForm(forms.Form):
    ACTION_CHOICES = [
        ("entrada", "Entrada"),
        ("saida", "Saída"),
    ]

    product = forms.ModelChoiceField(queryset=Product.objects.none(), label="Produto")
    quantidade = forms.IntegerField(min_value=1, label="Quantidade", initial=1)
    recebedor = forms.CharField(required=False, label="Recebedor (saída)", widget=forms.TextInput(attrs={"placeholder": "Recebedor"}))
    observacao = forms.CharField(required=False, label="Observação", widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Observação"}))
    action = forms.ChoiceField(choices=ACTION_CHOICES, widget=forms.HiddenInput(), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.order_by("name_produto")

    def clean(self):
        cleaned_data = super().clean()
        action = cleaned_data.get("action")
        recebedor = cleaned_data.get("recebedor")

        if action == "saida" and not recebedor:
            self.add_error("recebedor", "Informe o recebedor para saída.")

        return cleaned_data
