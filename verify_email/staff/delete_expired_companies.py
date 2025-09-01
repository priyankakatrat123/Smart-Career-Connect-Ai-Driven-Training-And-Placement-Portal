from django.core.management.base import BaseCommand
from django.utils import timezone
from training.models import Company

class Command(BaseCommand):
    help = "Deletes companies whose last_date_to_apply has passed."

    def handle(self, *args, **kwargs):
        today = timezone.now().date()  # Assuming last_date_to_apply is a DateField
        expired_companies = Company.objects.filter(last_date_to_apply__lt=today)
        count = expired_companies.count()
        expired_companies.delete()
        self.stdout.write(self.style.SUCCESS(f"Deleted {count} expired companies."))
