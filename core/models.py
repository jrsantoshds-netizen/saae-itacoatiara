from django.db import models


class Product(models.Model):
    name_produto = models.CharField(max_length=255)
    tipo_produto = models.CharField(max_length=150)
    categoria_produto = models.CharField(max_length=150)
    observacao_produto = models.TextField(blank=True, null=True)
    estoque_minimo = models.PositiveIntegerField(default=0)
    data_cadastro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name_produto


class Movement(models.Model):
    PRODUCT_TYPES = [
        ("entrada", "Entrada"),
        ("saida", "Saída"),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="movements")
    tipo = models.CharField(max_length=10, choices=PRODUCT_TYPES)
    quantidade = models.PositiveIntegerField()
    observacao = models.TextField(blank=True, null=True)
    usuario = models.CharField(max_length=150)
    data_mov = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name_produto} - {self.tipo} - {self.quantidade}"


class Recibo(models.Model):
    numero_recibo = models.CharField(max_length=100)
    produto = models.CharField(max_length=255)
    quantidade = models.PositiveIntegerField()
    usuario = models.CharField(max_length=150)
    recebedor = models.CharField(max_length=255)
    observacao = models.TextField(blank=True, null=True)
    data = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.numero_recibo
