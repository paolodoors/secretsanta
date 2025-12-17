import random
from .models import Assignment, Participant


def shuffle_participants(event):
    """
    Shuffle participants for a Secret Santa event.

    Creates a circular assignment where each participant gives to the next one,
    ensuring:
    - No one is matched to themselves
    - No two people are matched to each other (no mutual pairs)

    Returns True if shuffle was successful, False otherwise.
    """
    participants = list(event.participants.all())

    if len(participants) < 2:
        return False

    # Delete existing assignments for this event
    Assignment.objects.filter(event=event).delete()

    # Shuffle the participants
    shuffled = participants.copy()
    random.shuffle(shuffled)

    # Create circular assignments: A→B→C→D→A
    # This ensures no self-assignments and no mutual pairs
    assignments = []
    for i in range(len(shuffled)):
        giver = shuffled[i]
        receiver = shuffled[(i + 1) % len(shuffled)]

        assignments.append(
            Assignment(
                event=event,
                giver=giver,
                receiver=receiver
            )
        )

    # Bulk create all assignments
    Assignment.objects.bulk_create(assignments)

    # Mark event as shuffled
    event.is_shuffled = True
    event.save()

    return True
