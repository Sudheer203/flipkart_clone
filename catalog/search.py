"""Product search backed by Elasticsearch, with automatic PostgreSQL fallback."""
import logging

from django.conf import settings
from django.db.models import Q

from .models import Product

logger = logging.getLogger(__name__)
INDEX = "products"

_client = None


def get_client():
    """Return a live Elasticsearch client, or None if the server is unreachable."""
    global _client
    try:
        from elasticsearch import Elasticsearch

        if _client is None:
            _client = Elasticsearch(settings.ELASTICSEARCH_URL, request_timeout=2)
        if _client.ping():
            return _client
    except Exception as exc:  # library missing / server down
        logger.warning("Elasticsearch unavailable: %s", exc)
    return None


def _doc(product):
    return {
        "name": product.name,
        "description": product.description,
        "category": product.category.name,
        "price": float(product.price),
        "is_active": product.is_active,
    }


def ensure_index(es):
    if not es.indices.exists(index=INDEX):
        es.indices.create(
            index=INDEX,
            mappings={
                "properties": {
                    "name": {"type": "text"},
                    "description": {"type": "text"},
                    "category": {"type": "text"},
                    "price": {"type": "float"},
                    "is_active": {"type": "boolean"},
                }
            },
        )


def index_product(product):
    es = get_client()
    if es:
        try:
            ensure_index(es)
            es.index(index=INDEX, id=product.pk, document=_doc(product))
        except Exception as exc:
            logger.warning("Could not index product %s: %s", product.pk, exc)


def delete_product(pk):
    es = get_client()
    if es:
        try:
            es.delete(index=INDEX, id=pk, ignore_unavailable=True)
        except Exception as exc:
            logger.warning("Could not delete product %s from index: %s", pk, exc)


def reindex_all():
    es = get_client()
    if not es:
        return 0
    ensure_index(es)
    count = 0
    for product in Product.objects.select_related("category"):
        es.index(index=INDEX, id=product.pk, document=_doc(product))
        count += 1
    es.indices.refresh(index=INDEX)
    return count


def search_products(query):
    """Return a Product queryset matching `query` (relevance-ordered via Elasticsearch if available)."""
    base = Product.objects.filter(is_active=True).select_related("category")
    es = get_client()
    if es:
        try:
            res = es.search(
                index=INDEX,
                size=100,
                query={
                    "bool": {
                        "must": {
                            "multi_match": {
                                "query": query,
                                "fields": ["name^3", "category^2", "description"],
                                "fuzziness": "AUTO",
                            }
                        },
                        "filter": [{"term": {"is_active": True}}],
                    }
                },
            )
            ids = [int(h["_id"]) for h in res["hits"]["hits"]]
            products = {p.pk: p for p in base.filter(pk__in=ids)}
            return [products[i] for i in ids if i in products]
        except Exception as exc:
            logger.warning("Elasticsearch search failed, using DB fallback: %s", exc)
    return base.filter(
        Q(name__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query)
    )
