from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('create/', views.create_event, name='create_event'),
    path('event/<int:event_id>/', views.event_detail, name='event_detail'),
    path('event/<int:event_id>/shuffle/', views.perform_shuffle, name='perform_shuffle'),
    path('event/<int:event_id>/links/', views.event_links, name='event_links'),
    path('reveal/<uuid:token>/', views.reveal_assignment, name='reveal_assignment'),
]
