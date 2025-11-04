import json
from decimal import Decimal
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from .models import Product, WishlistItem
from django.views.decorators.http import require_http_methods
from django.db import transaction
from .models import Product, WishlistItem, Notification
from django.views.decorators.csrf import csrf_exempt



def home(request):
    return render(request, 'wishlist/home.html')

@require_http_methods(["GET"])
def get_wishlist(request):
    items = (
        WishlistItem.objects
        .select_related('product')
        .order_by('-created_at')
    )
    data = [{
        'name': it.product.name,
        'price': str(it.product.price),
        'link': it.product.link,
        'user_email': it.user_email,
    } for it in items]
    return JsonResponse(data, safe=False)

@require_http_methods(["POST"])
def add_to_wishlist(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
        name = data['name'].strip()
        price = Decimal(str(data['price']))
        link  = data.get('link') or None
        email = data['email'].strip().lower()

        product, created = Product.objects.get_or_create(
            name=name,
            defaults={'price': price, 'link': link}
        )
        # If product exists, allow link update
        if not created and link and product.link != link:
            product.link = link
            product.save(update_fields=['link'])

        item, created_item = WishlistItem.objects.get_or_create(
            product=product, user_email=email
        )
        # initialize last_notified_price on first add
        if created_item and item.last_notified_price is None:
            item.last_notified_price = product.price
            item.save(update_fields=['last_notified_price'])

        return JsonResponse({'ok': True})
    except Exception as e:
        print("❌ Error adding to wishlist:", e)
        return HttpResponseBadRequest(str(e))


@require_http_methods(["POST"])
def update_product_price(request):
    """For demo: change a product's price to simulate a drop."""
    try:
        data = json.loads(request.body.decode('utf-8'))
        name = data['name'].strip()
        new_price = Decimal(str(data['price']))
        product = Product.objects.get(name=name)
        product.price = new_price
        product.save(update_fields=['price'])
        return JsonResponse({'ok': True, 'new_price': str(new_price)})
    except Product.DoesNotExist:
        return HttpResponseBadRequest("Product not found")
    except Exception as e:
        return HttpResponseBadRequest(str(e))

@require_http_methods(["POST"])
def consume_notifications(request):
    """
    Return unread notifications (latest first) and mark them as read.
    The frontend will show these as toast popups.
    """
    try:
        with transaction.atomic():
            notifs = list(
                Notification.objects
                .filter(is_read=False)
                .order_by('-created_at')
                .select_related('product')[:20]
            )
            ids = [n.id for n in notifs]
            data = [{
                'id': n.id,
                'product': n.product.name,
                'message': n.message,
                'email': n.user_email,
                'created_at': n.created_at.strftime("%d %b %Y, %I:%M %p"),
            } for n in notifs]

            if ids:
                Notification.objects.filter(id__in=ids).update(is_read=True)

        return JsonResponse(data, safe=False)
    except Exception as e:
        return HttpResponseBadRequest(str(e))
    

@require_http_methods(["DELETE"])
@csrf_exempt  # optional if CSRF fails for DELETE (frontend already uses CSRF)
def delete_wishlist_item(request, product_name):
    """
    Delete a wishlist item by product name and user email.
    """
    try:
        email = request.GET.get('email')
        if not email:
            return HttpResponseBadRequest("Missing email.")

        item = WishlistItem.objects.filter(
            product__name=product_name, user_email=email
        ).first()

        if not item:
            return HttpResponseBadRequest("Item not found in wishlist.")

        item.delete()
        return JsonResponse({'ok': True, 'message': 'Item deleted successfully.'})
    except Exception as e:
        print("❌ Error deleting item:", e)
        return HttpResponseBadRequest(str(e))


