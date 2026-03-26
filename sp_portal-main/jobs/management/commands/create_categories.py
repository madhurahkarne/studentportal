from django.core.management.base import BaseCommand
from jobs.models import JobCategory
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Create 15 job categories'

    def handle(self, *args, **kwargs):
        categories = [
            "Information Technology", "Marketing", "Finance", "Human Resources",
            "Sales", "Design", "Data Science", "Engineering", "Healthcare",
            "Education", "Consulting", "Operations", "Customer Service",
            "Legal", "Manufacturing"
        ]
        for name in categories:
            slug = slugify(name)
            obj, created = JobCategory.objects.get_or_create(name=name, slug=slug)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created: {name}'))
            else:
                self.stdout.write(f'Already exists: {name}')