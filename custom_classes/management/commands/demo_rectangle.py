from django.core.management.base import BaseCommand
from custom_classes.rectangle import Rectangle


class Command(BaseCommand):
    help = 'Demonstrates the iterable Rectangle class'

    def handle(self, *args, **kwargs):
        self.stdout.write("\n=== Rectangle Class Demo ===\n")
        rect = Rectangle(length=10, width=5)
        self.stdout.write(f"Created: Rectangle(length={rect.length}, width={rect.width})\n")
        self.stdout.write("Iterating:\n")
        for item in rect:
            self.stdout.write(f"  {item}\n")
        self.stdout.write("\nDone.\n")
