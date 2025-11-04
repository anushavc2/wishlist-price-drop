from decimal import Decimal
from django.core.management.base import BaseCommand
from wishlist.models import WishlistItem, Notification

class Command(BaseCommand):
    help = "Check for price drops and save notifications"

    def handle(self, *args, **options):
        count_notified = 0
        for item in WishlistItem.objects.select_related('product'):
            product = item.product

            # Check for price drop
            if item.last_notified_price and Decimal(product.price) < Decimal(item.last_notified_price):
                # Create notification message
                message = (
                    f"Price drop alert! {product.name} dropped from ₹{item.last_notified_price} to ₹{product.price}."
                )

                # Save a notification in the DB
                Notification.objects.create(
                    user_email=item.user_email,
                    product=product,
                    message=message,
                )

                # Print confirmation in console
                self.stdout.write(
                    self.style.SUCCESS(f"🔔 {message} (User: {item.user_email})")
                )

                # Update last_notified_price so we don't notify again
                item.last_notified_price = product.price
                item.save(update_fields=['last_notified_price'])
                count_notified += 1

            # Initialize if not set
            if item.last_notified_price is None:
                item.last_notified_price = product.price
                item.save(update_fields=['last_notified_price'])

        self.stdout.write(
            self.style.NOTICE(f"✔️ Done. Notifications created: {count_notified}")
        )
