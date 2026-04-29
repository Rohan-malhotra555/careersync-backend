from django.urls import path # Importing path
from . import views # importing all the views

# list of all the url patterns that match to their respective views.
urlpatterns = [

    # path is used to route the specific urls to secific views.
    # since we are using CBVs, we have to convert the view to FBV using .as_view() because
    # urls.py file was meant to match routes to functions, not classes.
    path('register/', views.RegisterUserView.as_view(), name="register"),

]