from django.urls import path
from . import views

urlpatterns = [

    path('add-employee-designation/',views.add_employee_designation,name='add_employee_designation'),
    path('load-designation/', views.load_designation, name='load_designation'),
    path('save-employee-designation/', views.save_employee_designation, name='save_employee_designation'),
    path('update-employee-designation/', views.update_employee_designation, name='update_employee_designation'),
    path('remove-designation/', views.remove_designation, name='remove_designation'),

    path('load-designation-combo/', views.load_designation_combo, name='load_designation_combo'),


]