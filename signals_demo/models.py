from django.db import models


class Order(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'signals_demo'

    def __str__(self):
        return f"Order({self.name})"
