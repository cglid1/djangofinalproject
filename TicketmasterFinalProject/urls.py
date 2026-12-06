from django.urls import path

from . import views

urlpatterns = [
    path("", views.search, name="search"),
    path("venue/<str:venue_id>/", views.venue_info, name="venue_info"),
    path("save/", views.save_event, name="save_event"),
    path("saved/", views.saved, name="saved"),
    path("saved/<int:pk>/edit/", views.edit_event, name="edit_event"),
    path("saved/<int:pk>/delete/", views.delete_event, name="delete_event"),
]
