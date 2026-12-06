from django.db import models


class SavedEvent(models.Model):
    tm_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    url = models.URLField(max_length=500, blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    venue_id = models.CharField(max_length=64, blank=True)
    venue_name = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city_state = models.CharField(max_length=255, blank=True)
    date = models.CharField(max_length=30, blank=True)
    time = models.CharField(max_length=30, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
