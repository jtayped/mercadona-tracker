from datetime import datetime
import logging
from src.db import SessionLocal
from src.models import Product, PriceHistory

# We try to import Mercadona, handle gracefully if the package fails to load
try:
    from mercapy import Mercadona
except ImportError:
    logging.error("mercapy is not installed or available.")
    # For testing, you can mock Mercadona or ignore
    Mercadona = None

logger = logging.getLogger(__name__)

WAREHOUSES_TO_TRACK = ['mad1', 'bcn1', 'vlc1', 'svq1', 'alc1']

def fetch_product_value(prod, possible_attrs, default=None):
    for attr in possible_attrs:
        if hasattr(prod, attr):
            return getattr(prod, attr)
    return default

def scrape_daily_catalog(test_mode=False):
    logger.info("Starting daily catalog scrape...")
    
    seen_product_ids = set()
    timestamp = datetime.utcnow()
    
    # How many items to process if in test_mode to avoid hour-long execution
    test_limit = 10 if test_mode else None
    items_processed = 0

    with SessionLocal() as session:
        for warehouse_code in WAREHOUSES_TO_TRACK:
            logger.info(f"Targeting warehouse: {warehouse_code}")
            
            try:
                mercadona = Mercadona(warehouse_code)
                categories = mercadona.get_categories()
            except Exception as e:
                logger.error(f"Failed to fetch categories for {warehouse_code}: {e}")
                continue
                
            for category in categories:
                # Get the products list from the category depending on mercapy spec
                # Typically it exposes a nested structure or a .products property
                products_list = category.products if hasattr(category, "products") else []
                
                for prod in products_list:
                    # Some products might not have an intuitive ID, handle missing
                    p_id = fetch_product_value(prod, ["id"], None)
                    if not p_id:
                        continue
                        
                    p_id = str(p_id)
                        
                    if p_id in seen_product_ids:
                        continue
                        
                    # Extract best thumbnail from photos if generic thumbnail is missing
                    photos = fetch_product_value(prod, ["photos"], [])
                    extracted_thumb = fetch_product_value(prod, ["thumbnail"], None)
                    if not extracted_thumb and photos and len(photos) > 0:
                        try:
                            # Typically URL or file_name is present
                            photo = photos[0]
                            extracted_thumb = getattr(photo, 'regular', getattr(photo, 'url', getattr(photo, 'file_name', None)))
                        except:
                            pass
                        
                    # Build SQL Model
                    # We use merge to automatically INSERT or UPDATE the static metadata
                    db_product = Product(
                        id=p_id,
                        name=fetch_product_value(prod, ["name", "legal_name", "display_name"], "Unknown"),
                        is_pack=fetch_product_value(prod, ["is_pack"], False),
                        alcohol_by_volume=str(fetch_product_value(prod, ["alcohol_by_volume", "abv"], "")),
                        iva=float(fetch_product_value(prod, ["iva"], 0.0) or 0.0),
                        description=fetch_product_value(prod, ["description", "details"], ""),
                        thumbnail=str(extracted_thumb) if extracted_thumb else None
                    )
                    
                    try:
                        session.merge(db_product)
                        
                        # Now push the time series data
                        db_history = PriceHistory(
                            product_id=p_id,
                            timestamp=timestamp,
                            unit_price=fetch_product_value(prod, ["unit_price"], None),
                            previous_price=fetch_product_value(prod, ["previous_price", "previos_price"], None),
                            bulk_price=fetch_product_value(prod, ["bulk_price"], None),
                            weight=str(fetch_product_value(prod, ["weight"], "")),
                            is_discounted=fetch_product_value(prod, ["is_discounted"], False),
                            warehouse_origin=warehouse_code
                        )
                        session.add(db_history)
                        seen_product_ids.add(p_id)
                        items_processed += 1
                        
                        # Break early if test_mode
                        if test_limit and items_processed >= test_limit:
                            logger.info("Test mode item limit reached. Breaking.")
                            break
                            
                    except Exception as handle_err:
                        logger.error(f"Error handling product {p_id}: {handle_err}")
                
                # Check test_limit at category level to break fully out safely
                if test_limit and items_processed >= test_limit:
                    break
                    
            if test_limit and items_processed >= test_limit:
                break
                
        # Commit the transaction safely once complete
        # Or you could session.commit() sporadically if memory is an issue
        try:
            session.commit()
            logger.info(f"Successfully processed {len(seen_product_ids)} unique products.")
        except Exception as commit_err:
            logger.error(f"Failed to commit database transaction: {commit_err}")
            session.rollback()
