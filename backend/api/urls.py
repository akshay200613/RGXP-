from django.urls import path
from . import views

urlpatterns = [
    path('status', views.get_status, name='get_status'),
    path('character', views.set_character, name='set_character'),
    path('update_state', views.update_state, name='update_state'),
    path('send_input', views.send_input, name='send_input'),
    path('consume_input', views.consume_input, name='consume_input'),
]
