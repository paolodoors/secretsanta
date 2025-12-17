from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.utils import timezone
from .models import Event, Participant, Assignment, ParticipantDeviceAccess
from .utils import shuffle_participants


def get_client_ip(request):
    """Extract client IP from request, handling proxies"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def event_list(request):
    """Display all events"""
    events = Event.objects.all()
    return render(request, 'santa/event_list.html', {'events': events})


def create_event(request):
    """Create a new Secret Santa event"""
    if request.method == 'POST':
        event_name = request.POST.get('event_name', '').strip()
        participant_names = request.POST.get('participants', '').strip()

        if not event_name:
            messages.error(request, 'Event name is required')
            return redirect('event_list')

        if not participant_names:
            messages.error(request, 'At least 2 participants are required')
            return redirect('event_list')

        # Create event
        event = Event.objects.create(name=event_name)

        # Parse and create participants
        names = [name.strip() for name in participant_names.split('\n') if name.strip()]

        if len(names) < 2:
            event.delete()
            messages.error(request, 'At least 2 participants are required')
            return redirect('event_list')

        # Create participants
        for name in names:
            Participant.objects.create(event=event, name=name)

        messages.success(request, f'Event "{event_name}" created with {len(names)} participants')
        return redirect('event_detail', event_id=event.id)

    return redirect('event_list')


def event_detail(request, event_id):
    """Display event details"""
    event = get_object_or_404(Event, id=event_id)
    participants = event.participants.all()
    return render(request, 'santa/event_detail.html', {
        'event': event,
        'participants': participants
    })


def perform_shuffle(request, event_id):
    """Perform the Secret Santa shuffle"""
    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':
        if shuffle_participants(event):
            messages.success(request, 'Shuffle completed successfully!')
        else:
            messages.error(request, 'Shuffle failed. Make sure you have at least 2 participants.')

        return redirect('event_links', event_id=event.id)

    return redirect('event_detail', event_id=event.id)


def event_links(request, event_id):
    """Display secret links for all participants"""
    event = get_object_or_404(Event, id=event_id)

    if not event.is_shuffled:
        messages.warning(request, 'This event has not been shuffled yet')
        return redirect('event_detail', event_id=event.id)

    participants = event.participants.all()
    return render(request, 'santa/event_links.html', {
        'event': event,
        'participants': participants
    })


def reveal_assignment(request, token):
    """Reveal assignment for a participant using their secret token with device-based access control"""
    participant = get_object_or_404(Participant, secret_token=token)

    # Ensure session exists
    if not request.session.session_key:
        request.session.create()

    current_session_key = request.session.session_key

    # Check device access
    try:
        device_access = ParticipantDeviceAccess.objects.get(participant=participant)

        # Validate session - deny if different device
        if device_access.session_key != current_session_key:
            return render(request, 'santa/access_denied.html', {
                'participant': participant,
            }, status=403)

        # Same device - update access stats
        device_access.last_accessed_at = timezone.now()
        device_access.access_count += 1
        device_access.save(update_fields=['last_accessed_at', 'access_count'])

    except ParticipantDeviceAccess.DoesNotExist:
        # First access - create device record
        ParticipantDeviceAccess.objects.create(
            participant=participant,
            session_key=current_session_key,
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            ip_address=get_client_ip(request),
        )

    # Show assignment
    try:
        assignment = Assignment.objects.get(giver=participant)
        return render(request, 'santa/reveal.html', {
            'participant': participant,
            'assignment': assignment
        })
    except Assignment.DoesNotExist:
        return render(request, 'santa/reveal.html', {
            'participant': participant,
            'assignment': None
        })
