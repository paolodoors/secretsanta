# Secret Santa (Secret Santa) App

A Django web application for managing Secret Santa gift exchanges with support for multiple simultaneous events.

## Features

- Create multiple Secret Santa events
- Add participants to each event
- Smart shuffle algorithm that ensures:
  - No one is matched to themselves
  - No mutual pairs (if A gives to B, B won't give to A)
- Generate unique secret links for each participant
- Each participant can privately view their gift recipient

## Installation

1. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run migrations:
```bash
python3 manage.py migrate
```

4. Create a superuser for admin access:
```bash
python3 manage.py createsuperuser
```

5. Start the development server:
```bash
python3 manage.py runserver 9999
```

6. Visit http://127.0.0.1:9999/ in your browser

## Usage

1. **Create an Event**: On the homepage, enter an event name and list of participants (one per line)

2. **Shuffle Participants**: Once the event is created, click "Shuffle Participants" to generate assignments

3. **Share Secret Links**: After shuffling, you'll see a list of unique links for each participant. Share these links privately with each person.

4. **View Assignment**: Each participant can click their unique link to see who they're giving a gift to

## Admin Panel

Access the Django admin panel at http://127.0.0.1:9999/admin/ to view and manage:
- Events
- Participants
- Assignments

## How the Shuffle Algorithm Works

The algorithm creates a circular assignment pattern:
- Participants are randomly shuffled
- Each person gives to the next person in the shuffled list
- The last person gives to the first person

This ensures:
- **No self-assignments**: You can't give to yourself
- **No mutual pairs**: If A→B, then B cannot→A (B points to someone else in the circle)

For example, with participants [Alice, Bob, Charlie, Diana], a shuffle might create:
```
Alice → Charlie → Bob → Diana → Alice
```

## Project Structure

```
secretsanta/
├── secretsanta_project/  # Project settings
├── santa/                   # Main app
│   ├── models.py           # Event, Participant, Assignment models
│   ├── views.py            # View functions
│   ├── utils.py            # Shuffle algorithm
│   ├── urls.py             # URL routing
│   ├── admin.py            # Admin configuration
│   └── templates/          # HTML templates
├── manage.py
└── requirements.txt
```

## Security Notes

- Secret links use UUIDs for security
- Keep the secret links private - anyone with a link can view that assignment
- For production use, configure SECRET_KEY, DEBUG, and ALLOWED_HOSTS in settings.py
