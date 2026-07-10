from rest_framework import serializers
from .models import Job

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
