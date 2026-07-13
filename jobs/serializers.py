from rest_framework import serializers
from .models import Job, Application


# -----------------------------------------
#            JOB SERIALIZER
# -----------------------------------------


# This is the serializer for the Job model. It is going to convert the incoming python
# dictionaries data into the Python Objects and vice versa for outbound data.
class JobSerializer(serializers.ModelSerializer):

    # Here, in the Meta class, we do the configurations.
    class Meta:

        # Defining the model to be serialized as Job.
        model = Job

        # Setting fields to all. This is because we want to expose all the fields.
        # There is no confidential field here like passwords and everything is required to be
        # exposed (given to the frontend in GET requests).
        fields = '__all__'

        # This list below is a list of all the fields that we want to make read only. So, basically,
        # during the GET requests, all the fields will be exposed, meaning, there data will be sent to the client.
        # But, in POST, PUT and other payload requests, these below fields will not accept any values. They
        # are read only, meaning their values will be set by the backend itself. Even if client sends value for these,
        # it will be dropped and ignored.
        # This is done to prevent the Insecure Direct Object Reference(IDOR) vulnerability. It means, a user tried to
        # personate another user by sending their (the other user's) id or unique data.
        read_only_fields = ['employer', 'slug', 'created_at']


# -----------------------------------------
#          APPLICATION SERIALIZER
# -----------------------------------------

# This is the application serializer. It will translate the incoming and outgoing data of the 
# application model into python objects and python dictionaries respectively.
class ApplicationSerializer(serializers.ModelSerializer):

    # The Meta class is the configuration dictionary. 
    class Meta:

        model = Application

        # In this serializer, we are exposing all the fields, including id, applicant, job, status and created_at
        fields = '__all__'

        # VERY IMPORTANT: It is very important to lock down the serializer, basically meaning, we are restricting three fields,
        # applicant, status and created_at, strictly to be READ ONLY FIELDS. This means, these fields will be exposed to the internet and 
        # their data can be read at requests, but their values cannot be written explicitly by the outside world. 
        # 1. applicant: we don't want the applicant to enter themselves as the applicant (or pretend to be someone else) , the server will do 
        # it by itself (prevents forgery).
        # 2. status: it's important to not accept it's value because otherwise, the applicant can hire themselves, which breaks the purpose.
        # 3. created_at: this is an automatic field, so no need to take it's value from the client.
        read_only_fields = ['applicant', 'status', 'created_at']


