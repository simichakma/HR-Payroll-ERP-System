from django.urls import path
from . import views

urlpatterns = [

    path('add-employee-organization/', views.add_employee_organization, name='add_employee_organization'),
    path('load-organization/', views.load_organization, name='load_organization'),
    path('save-employee-organization/', views.save_employee_organization, name='save_employee_organization'),
    path('update-employee-organization/', views.update_employee_organization, name='update_employee_organization'),
    path('remove-organization/', views.remove_organization, name='remove_organization'),
    path('load-division-combo/', views.load_division_combo, name='load_division_combo'),


]