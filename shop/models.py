from django.db import models


class Station(models.Model):
    station_code = models.CharField(max_length=20, unique=True)
    station_name = models.CharField(max_length=200)

    address = models.TextField()
    phone = models.CharField(max_length=20)

    email = models.EmailField(max_length=254, null=True, blank=True)

    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)

    capacity = models.IntegerField(default=10)
    daily_capacity = models.IntegerField(default=50)

    working_hours = models.CharField(max_length=50, null=True, blank=True)

    open_time = models.TimeField(null=True, blank=True)
    close_time = models.TimeField(null=True, blank=True)

    status = models.CharField(max_length=20, default="active")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "stations"

    def __str__(self):
        return f"{self.station_code} - {self.station_name}"