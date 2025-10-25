from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime

# ------------------------
# PROFILE MODEL
# ------------------------
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    
    # Personal Info
    name = models.CharField(max_length=100, null=False, blank=False, default="Unknown")
    age = models.IntegerField(null=False, blank=False, default=0)
    
    # Cycle Info
    cycle_length = models.IntegerField(null=False, blank=False, default=28)
    last_period_start = models.DateField(null=False, blank=False, default=timezone.now)
    regularity = models.CharField(max_length=50, null=False, blank=False, default="Unknown")
    average_flow = models.CharField(max_length=50, null=False, blank=False, default="Medium")
    birth_control = models.CharField(max_length=100, null=False, blank=False, default="Unknown")
    
    # Goals & Notes
    goals = models.TextField(blank=True, null=True, default="")
    notes = models.TextField(blank=True, null=True, default="")
    
    # Reminders
    pill_reminder_time = models.TimeField(null=False, blank=False, default=datetime.time(8, 0))
    period_reminder_days_before = models.IntegerField(null=False, blank=False, default=1)

    def __str__(self):
        return self.name or (self.user.username if self.user else "Unknown User")


# ------------------------
# CYCLE MODEL
# ------------------------
class Cycle(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(default=timezone.now)
    length = models.IntegerField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.start_date and self.end_date:
            self.length = (self.end_date - self.start_date).days
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username}'s cycle starting {self.start_date}"


# ------------------------
# FLOW DAY MODEL
# ------------------------
class FlowDay(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False)
    cycle = models.ForeignKey('Cycle', on_delete=models.CASCADE, null=True, blank=True)
    date = models.DateField(default=timezone.now)
    intensity = models.CharField(
        max_length=10,
        choices=[('light', 'Light'), ('medium', 'Medium'), ('heavy', 'Heavy')],
        default='medium'
    )

    def __str__(self):
        return f"{self.user.username} - {self.date} ({self.intensity})"


# ------------------------
# SYMPTOM MODEL
# ------------------------
class Symptom(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    mood = models.CharField(max_length=30, default="Neutral")
    cramps = models.BooleanField(default=False)
    notes = models.TextField(blank=True, null=True, default="")

    def __str__(self):
        return f"{self.date} - {self.mood}"


# ------------------------
# CRAVING MODEL
# ------------------------
class Craving(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    craving_type = models.CharField(max_length=100, default="Unknown")
    notes = models.TextField(blank=True, null=True, default="")

    def __str__(self):
        return f"{self.craving_type} - {self.date}"


# ------------------------
# DIARY ENTRY MODEL
# ------------------------
class DiaryEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200, default="Untitled")
    content = models.TextField(default="")
    mood = models.CharField(max_length=100, blank=True, null=True, default="")
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.username}"


# ------------------------
# SELF-CARE ENTRY MODEL
# ------------------------
class SelfCareEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    sleep_hours = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    water_litres = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    steps = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, null=True, default="")

    def __str__(self):
        return f"{self.user.username} ({self.date}) - {self.sleep_hours}h sleep"


# ------------------------
# GOODBYE NOTE MODEL
# ------------------------
class GoodbyeNote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField(default="Goodbye!")

    def __str__(self):
        return f"{self.user.username}'s Goodbye Note"
