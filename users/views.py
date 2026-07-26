from django.shortcuts import render
from rest_framework.views import APIView # importing the APIView
from rest_framework.response import Response # importing the reponse
from rest_framework import status # importing status to send status codes
from .serializers import PortalUserSerializer, UserProfileSerializer # importing our custom user serializers.
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated


# -—————————————————————————————————————————————
#          USER REGISTRATION VIEWSET
# ——————————————————————————————————————————————

# View plays the role of a traffic controller and a direct communicator depending
# on the http method. So, in POST, PUT, PATCH... verbs, view takes the data, converts it to
# python dictionary and hands it over to the serializer object. Now, from here the serializer checks
# whether the data is valid, matches things, checks for choics with the model and everything,
# once assured, converts the dictionary to Python Object and writes it permanently to the DB.
# If its a GET request, the view itself talks to the DB and gets the python object and 
# hands it to the serializer, takes back the python dictionary, converts it to JSON and sends back to the client.
# In delete too, it just orders the db to delete a record as per the request, no serializer involved.
# Along with routing to the correct method, APIView does three other important things:
# 1. It receives the python dictionary from DRF before it reaches the method code, which can be accessed using request.data 
# and is given to the serializer.
# 2. It checks who the user is using JWT auth tokens.
# 3. It also checks if the user has the required permissions to perform the task they are trying to do. For instance
# , based on the role field.

# the RegisterUserView is a class because DRF instantiates a new ViewObject for every request. So, 
# that is why the view is a class based view. More importantly, we can only inherit from APIView class
# if we are using a CBV, hence all features of APIView can be used only in CBVs.

class RegisterUserView(APIView):

    # All the POST request at the register endpoint will be redirected to this method.
    def post(self, request):

        # We instantiate a new serializer object and pass the python dictionary given by the 
        # APIView (and attached to the request.)
        serializer = PortalUserSerializer(data=request.data)

        # Checking if the JSON data that came and got converted to dictionary is having any error or 
        # problem, like usrename already existing, or password or email formatting issue.
        if serializer.is_valid():

            # If serializer found no issue, it converts the dictionary to Python Object 
            # and writes it permanently to the database.
            # The save method cleverly redirects requests between create and update. If the 
            # request only contains request.data, it understands that this will be a POST request, and redirects it to
            # the create() method. But if the request has an object instance plus the data, it redirects it to update 
            # method() inside the serializer.
            serializer.save()

            # Very important Industry standard best practice: Whenever a new post request is fulfilled, 
            # we should return the newly created data to the client back, because:
            # A. it is freshly created, whole object (not same as request.data, which has partial data), 
            # , containing the id, name and even the fields that aren't entered by user (not the ones which are not exposed.)
            # B. The client may require to show the profile page, say, so they will need the ID of the object created. So to avoid
            # any new complex search query, we already hand this over to them with the full object, along with the status code.
            # So, this dictionary will go to the view, which again turns it into JSON format.
            
            # serializer.instance → model object (User)
            # serializer.data → Python dictionary
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        # If any problem is there with the inbound JSON data, serializer doesn't touch the DB.
        # And sends in detail errors in a dictionary and list combo format.
        # Example: {'username': ['Enter a username'], 'emai':['Enter a valid email']}. Also, list is used as there can be multiple 
        # errors per field.
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# -—————————————————————————————————————————————
#            EDIT PROFILE VIEWSET
# ——————————————————————————————————————————————

# Creating a new viewset for the edit profile feature. This is because, we cannot use the user 
# registration viewset as it doesn't validate the user's JWT, and hence, cannot identify which user
# is trying to update the user profile.
class UserProfileView(generics.RetrieveUpdateAPIView):

    # We are not giving the queryset here because this viewset's actions, which are the retrieve, update and 
    # partial_update, only requires the specific logged in user's DB record to show or edit that. Hence, we do it
    # below and don't require the entire database or any queryset.

    # Passing our new custom edit profile serializer.
    serializer_class = UserProfileSerializer

    # The user needs to be authenticated for both viewing and updating their profiles.
    permission_classes = [IsAuthenticated]

    # Now, whenever retrieve, or update or partial_update receive any request to perform actions, they require the 
    # specific model object to perform the requested action on. Now, to fetch that record, they go to a method named get_object().
    # By default, the url to fetch the profile (and as required by the viewset and its actions) inovlves the ID in the end of the url.
    # Like /api/users/profile/5/. Now, get_object() takes this id as pk=5, searches the DB, fetches the record and gives it to the action.
    # But, putting this id in the url creates two problems: IDOR and friction in the frontend. So, to avoid this, we override the get_object()
    # method. By writing the below part, the url can be written statically, meaning, the backend has to the heavy lifting and frontend doesn't need
    # to remember the id. So, as soon as JWT verifies the user, it attaches the user object to request as request.user
    # And hence, instead of focusing on the url, the id and the queryset, the get_object() simply passes this request.user object which is the actual
    # database record/model object representing the logged in user.
    def get_object(self):

        return self.request.user # returning the current logged in user entire object.
    