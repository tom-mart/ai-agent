from django.db import models
from django.contrib.auth.models import User

class WeightMeasurement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weight_measurements')
    weight = models.DecimalField(max_digits=5, decimal_places=2, help_text="Weight in kg")
    measured_at = models.DateField(help_text="Date of measurement")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-measured_at']
        unique_together = ['user', 'measured_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.weight}kg on {self.measured_at}"