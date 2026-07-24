from rest_framework import serializers # importing serializers from DRF.
from django.contrib.auth import get_user_model # importing the current active user model.



# -—————————————————————————————————————————————
#          USER REGISTRATION SERIALIZER
# ——————————————————————————————————————————————

# The outer class is used to create the serializer class and mainly to inherit
# from the .ModelSerializer class.
# .ModelSerializer: This is a serializer class that provides three things to us
# which we can directly use in our serializers, preventing code repetition and promoting
# DRY principle. 
# 1. Provides the translation from Python Object to python dictionary and vice versa.
# 2. Provides the validation of data using .is_valid() during POST or PUT requests.
# 3. Provides with the create() and update() methods, to create new records 
# and alter existing records.

# So simply speaking, serializer is the middleman between the main middleman, the API
# and the database. It converts the python objects into python dictionary when data is outbound.
# And, it converts the data back from dictionary to Python objects when data is inbound.
# More to understand, the serializer below is doing the above two lines for the
# PortalUser Model. It will convert the specified fields data as per the flow of data, in or out.
class PortalUserSerializer(serializers.ModelSerializer):

    # The inner class is used to do the configuration.
    class Meta:

        # We set the model as current User Model to avoide hardcoding the name 
        # This prevents code breakage in future if we change the user model.
        model = get_user_model()

        # Fields define the fields of the model we have given which needs to be 
        # translated back n forth. 
        # We don't give '__all__' in user model because user model also contains 
        # the password field which shouldn't be touched and passed to the outside world.

        # The serializer will expose only these fields to the outside world, that is, 
        # the clients can perform CRUD only on these fields. If a field which is not 
        # exposed is mentioned in the request, it is rejected, i.e., dropped silently.
        # For instance, is_staff will be dropped in a POST request, and its original value will not
        # be touched in the database.

        # I added the password field at the end. This is because on entering the password in the JSON
        # payload without having it here in fields list, makes DJ ignore it while writing to the database.
        # Thus leaving the password field empty for the user. So, we are exposing the password now.
        fields = ['id', 'username', 'email', 'role', 'password']


        # But if we expose the password, will it not be sent back in the Response to the client? It will.
        # To avoid this, we make it write only. So that, it can only take values, means, it can written into the
        # DB, values can be assigned to it, BUT CANNOT BE READ BACK. DJ will strip the password field when the object 
        # is returned(OUTBOUND).
        extra_kwargs = {
            
            'password' : { 'write_only' : True }
            
            }
        

    # Now, the password is getting saved, but, it is NOT SECURE, i.e., IT IS NOT HASHED.
    # ModelSerializer just takes the strings you give it and without any hashing, stores them in the db as plaintext.
    # To hash it, we override the create method. Instead of using the normal .save() method to
    # finally write the user to the DB, we use create_user() method. It takes the value of password
    # from the dictionary, hashes it using PBKDF2 algo., and then saves the entire user object to the DB.
    def create(self, validated_data):

        # validated data is the pristine dictionary created by the serializer after
        # the .is_valid() check. It is created after all the routine checks and measures taken
        # by the serializer, over the dirty dictionary, request.data, that might contain illegal data.
        user = get_user_model().objects.create_user(**validated_data)

        # the method create_user() automatically runs the .save() method to save the object to the db.
        # we just return it back to the serializer so that it can create serializer.data to send the complete
        # pristine dictionary back to the view.
        return user


# -—————————————————————————————————————————————
#          EDIT PROFILE SERIALIZER
# ——————————————————————————————————————————————

# Creating a edit profile serializer. It is important to note that we can (and should) create multiple
# serializers for one single DB table/python model. So, here we are creating another serializer for the custom user 
# table. We are doing that because the above user registration serializer exposes critical fields like role and password.
# Which, we don't want to expose again, once we have taken its value. Now, this serializer will strictly expose only the 
# name and profile picture fields, nothing else.
class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:

        model = get_user_model()

        # Only exposing the name and profile_picture fields.
        # This serializer will accpet and return values for only these. If a user sends a value to change their role from 
        # applicant to employer, this serializer will completely ignore and drop it.
        fields = ['username', 'first_name', 'last_name', 'profile_picture']

