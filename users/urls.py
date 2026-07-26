from django.urls import path # Importing path
from . import views # importing all the views

# list of all the url patterns that match to their respective views.
urlpatterns = [

    # ALWAYS PUT A TRAILING SLASH BUT DROP ANY LEADING SLASH.

    # There might be a question regarding why didn't we use DEFAULT ROUTER for the users app.
    # Meaning, we chose the manual 'path' objects and not the Default Router to generate our urls.
    # The reason for this choice is that DEFAULT ROUTER WORKS ONLY FOR MODEL VIEWSETS and NOT FOR 
    # GENERICS.APIVIEWS OR NORMAL APIVIEWS.
    # This is because Default Router reduces the manual work of writing these urls
    # path('users/', UserViewSet.as_view({'get': 'list', 'post': 'create'}))
    # path('users/<int:pk>/', UserViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}))
    # So, in the modelviewset, there are complete 5-6 list of actions available. But
    # in the the generics api views or normal apiviews, there are highly specific and only 1,2 or 3 
    # http verb methods available. Hence, it cannot generate URLs for them.

    # path is used to route the specific urls to specific views.
    # since we are using CBVs, we have to convert the view to FBV using .as_view() because
    # urls.py file was meant to match routes to functions, not classes.
    path('register/', views.RegisterUserView.as_view(), name="register"),

    # Although, a standard details view requires a dynamic url like /api/users/profile/<int:pk>/
    # But as discussed, now we don't need to use a dynamic url to access the profile and the related
    # user object in the viewset. Static url does the work as the processing takes place in the backend.
    path('me/', views.UserProfileView.as_view(), name="user-profile"),


]