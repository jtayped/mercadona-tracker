from django.contrib import admin
from django.urls import path
from api import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/products/', views.get_products),
    path('api/products/<str:product_id>/', views.get_product),
]
