import uuid
from django.db import models
from django.utils import timezone


class Event(models.Model):
    """Represents a Secret Santa event/shuffle"""
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(default=timezone.now)
    is_shuffled = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']


class Participant(models.Model):
    """Represents a participant in a Secret Santa event"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='participants')
    name = models.CharField(max_length=200)
    secret_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    def __str__(self):
        return f"{self.name} ({self.event.name})"

    class Meta:
        unique_together = ['event', 'name']
        ordering = ['name']


class Assignment(models.Model):
    """Represents who gives to whom in a Secret Santa event"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='assignments')
    giver = models.OneToOneField(
        Participant,
        on_delete=models.CASCADE,
        related_name='giving_to'
    )
    receiver = models.ForeignKey(
        Participant,
        on_delete=models.CASCADE,
        related_name='receiving_from'
    )

    def __str__(self):
        return f"{self.giver.name} → {self.receiver.name}"

    class Meta:
        unique_together = ['event', 'giver']


class ParticipantDeviceAccess(models.Model):
    """Tracks which device (session) first accessed a participant's secret link"""
    participant = models.OneToOneField(
        Participant,
        on_delete=models.CASCADE,
        related_name='device_access'
    )
    session_key = models.CharField(max_length=40)
    first_accessed_at = models.DateTimeField(auto_now_add=True)
    last_accessed_at = models.DateTimeField(auto_now=True)
    user_agent = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    access_count = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.participant.name} - Device Access"

    class Meta:
        verbose_name = "Participant Device Access"
        verbose_name_plural = "Participant Device Accesses"
