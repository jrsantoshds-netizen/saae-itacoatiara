from django.contrib import admin

from .models import Movement, Product, Recibo


admin.site.register(Product)
admin.site.register(Movement)
admin.site.register(Recibo)
