from django.contrib import admin
from .models import Event, Participant, Assignment, ParticipantDeviceAccess


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at', 'is_shuffled']
    list_filter = ['is_shuffled', 'created_at']
    search_fields = ['name']


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ['name', 'event', 'secret_token']
    list_filter = ['event']
    search_fields = ['name']
    readonly_fields = ['secret_token']


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['event', 'giver', 'receiver']
    list_filter = ['event']


@admin.register(ParticipantDeviceAccess)
class ParticipantDeviceAccessAdmin(admin.ModelAdmin):
    list_display = ['participant', 'get_event', 'session_key', 'first_accessed_at', 'last_accessed_at', 'access_count']
    list_filter = ['first_accessed_at', 'last_accessed_at']
    search_fields = ['participant__name', 'participant__event__name']
    readonly_fields = ['participant', 'session_key', 'first_accessed_at', 'last_accessed_at', 'user_agent', 'ip_address', 'access_count']
    actions = ['reset_device_access']

    def get_event(self, obj):
        """Display the event name for easier filtering"""
        return obj.participant.event.name
    get_event.short_description = 'Event'
    get_event.admin_order_field = 'participant__event__name'

    @admin.action(description='Reset device access (allow access from new device)')
    def reset_device_access(self, request, queryset):
        """Delete device access records to allow participants to access from a new device"""
        count = queryset.count()
        queryset.delete()
        self.message_user(
            request,
            f'Successfully reset device access for {count} participant(s). They can now access from a new device.',
            level='success'
        )
