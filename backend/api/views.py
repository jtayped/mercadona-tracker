from django.http import JsonResponse
from src.db import SessionLocal
from src.models import Product, PriceHistory

def get_products(request):
    # Cursor pagination based on string 'id'
    cursor = request.GET.get('cursor')
    limit = int(request.GET.get('limit', 20))
    
    with SessionLocal() as session:
        query = session.query(Product).order_by(Product.id.asc())
        
        if cursor:
            query = query.filter(Product.id > cursor)
            
        products = query.limit(limit).all()
        
        data = []
        for p in products:
            data.append({
                "id": p.id,
                "name": p.name,
                "is_pack": p.is_pack,
                "alcohol_by_volume": p.alcohol_by_volume,
                "iva": p.iva,
                "description": p.description,
                "thumbnail": p.thumbnail
            })
            
        next_cursor = None
        if len(products) == limit:
            next_cursor = products[-1].id
            
    return JsonResponse({"data": data, "next_cursor": next_cursor}, safe=False)

def get_product(request, product_id):
    with SessionLocal() as session:
        product = session.query(Product).filter(Product.id == str(product_id)).first()
        if not product:
            return JsonResponse({"error": "Product not found"}, status=404)
            
        # Get price history sorted chronologically
        history_records = session.query(PriceHistory)\
            .filter(PriceHistory.product_id == str(product_id))\
            .order_by(PriceHistory.timestamp.asc())\
            .all()
            
        # Compression logic: keep if record is first, last, or if price changes
        compressed_history = []
        last_yielded = None
        
        for i, record in enumerate(history_records):
            is_first = i == 0
            is_last = i == len(history_records) - 1
            
            # Check if any crucial price point changed
            has_changed = False
            if last_yielded:
                if (record.unit_price != last_yielded.unit_price or
                    record.is_discounted != last_yielded.is_discounted or 
                    record.bulk_price != last_yielded.bulk_price):
                    has_changed = True
                    
            if is_first or is_last or has_changed:
                compressed_history.append({
                    "timestamp": record.timestamp.isoformat(),
                    "unit_price": record.unit_price,
                    "previous_price": record.previous_price,
                    "bulk_price": record.bulk_price,
                    "is_discounted": record.is_discounted,
                    "weight": record.weight,
                    "warehouse_origin": record.warehouse_origin
                })
                last_yielded = record
                
        product_data = {
            "id": product.id,
            "name": product.name,
            "is_pack": product.is_pack,
            "alcohol_by_volume": product.alcohol_by_volume,
            "iva": product.iva,
            "description": product.description,
            "thumbnail": product.thumbnail
        }
        
    return JsonResponse({
        "product": product_data,
        "history": compressed_history
    })
