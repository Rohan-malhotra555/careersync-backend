"""
URL configuration for careersync_core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

# importing the TokenObtainPairView for generating the access and refresh token, and TokenRefreshView
# to generate the new access tokens.

# V.Important: The server is able to generate a new access token every time even though the header, payload
# SECRET KEY remain the same because it used iat and exp, which the issued_at time and expiration time. These 
# are UNIX timestamps (seconds) that vary always for each token. Hence, a new access token everytime.
from rest_framework_simplejwt.views import (
    
    TokenObtainPairView,
    TokenRefreshView,
)

from django.conf.urls.static import static 
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),

    # This means that all the api calls made with url including /api/users/... will be redirected
    # to the urls.py file of users app. include() basically hands of the routing to the mentioned file.
    path('api/users/', include('users.urls')),

    # simpleJWT provides us with built-in, ready to use views for login. We just need to point URLs to these
    # views.
    # The TokenObtainPairView takes in username and password in a POST request payload. It then checks them 
    # for validity, meaning, checks the DB for username and password. 
    # If valid, it then generates and returns an Access token and a Refresh Token in JSON.
    path('api/token/', TokenObtainPairView.as_view(), name="token_obtain_pair"),

    # The TokenRefreshView takes in the Refresh token given by the TOPV, and generates and returns a fresh, new
    # 5 mintue access token in JSON.
    path('api/token/refresh/', TokenRefreshView.as_view(), name="token_refresh"),

    # For the jobs app, we are defining the endpoint to be just 'api/'. So, any request basically that doesn't have 
    # a specific endpoint, means without any specific resource at the end of the url, will be redirected to the job/urls.py
    path('api/', include('jobs.urls')),
]


# This line is the main switch that converts DJ from just running python code to serve media files as well but only 
# in the DEVELOPMENT MODE, when the DEBUG variable is True.
# So, if settings.DEBUG means, if we are in the development mode, enter this block.
if settings.DEBUG:

    # Add to this urls.py file's urlpatterns list, the below new URL.
    # Add this new URL, but this is not a standard path object mapping end-point to a specific 
    # view function. Instead, it's a static url, meaning, it is meant to serve files instead of running code.
    # Whenever a URL starts with MEDIA_URL ('/media/'), go to the specified ROOT folder, grab the file and serve it
    # to the client. This whole process is done by the DJ server (in dev mode)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
        
        