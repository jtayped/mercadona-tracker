from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from src.db import SessionLocal
from src.models import Product

def get_products(request):
    with SessionLocal() as session:
        # Get 10 products
        products = session.query(Product).limit(10).all()
        data = [{
            "id": p.id,
            "name": p.name,
            "is_pack": p.is_pack,
            "alcohol_by_volume": p.alcohol_by_volume,
            "iva": p.iva
        } for p in products]
    return JsonResponse(data, safe=False)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/products/', get_products),
]
