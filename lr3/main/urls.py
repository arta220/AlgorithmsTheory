from django.urls import path
from . import views
urlpatterns = [
    path('', views.get_page, name='home'),
    path('add', views.add_record),
    path('delete', views.delete_record),
    path('update', views.update_record)
]
