from django.contrib import admin
from .models import Category, Order, Product

admin.site.register([Category, Order, Product])
