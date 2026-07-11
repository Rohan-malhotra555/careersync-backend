from rest_framework import viewsets # importing the viewsets to use the ModelViewSet
# from rest_framework.permissions import IsAuthenticatedOrReadOnly # importing the specific permission
# Earlier we imported the above mentioned IsAuthenticatedOrReadOnly, but now we are importing 
# the custom permissions class we created
from .permissions import IsEmployerOwnerOrReadOnly 
from .models import Job 
from .serializers import JobSerializer


# Create your views here.

# ModelViewSet is a pre-written class in DJ that provides us with the built-in CRUD operations.
# Instead of re-writing the same lines for get(), post()...., we just need to pass it
# the data scope, that is the part of the database it can work upon. 
# Secondly, the serializer, that is the translator from python object to python dictionary and vice versa.
# Thirdly the permission classes, which are the bouncers standing between the request from the internet and 
# the jobviewset actions.
class JobViewSet(viewsets.ModelViewSet):

    # Defining the scope of data in the DB that the viewset is allowed to touch.
    # here, it can work on all the records.
    queryset = Job.objects.all()

    # configuring the serializer.
    serializer_class = JobSerializer
    
    # Setting the permission class to IsAuthenticatedOrReadOnly.
    # This permission basically means, either the request should have the method
    # 'GET', then no validation of JWT is required (for guests users). But if the
    # request is having verb as an unsafe method, then the JWT is checked and if True, only
    # then the database is touched else Unauthorized or Forbidden code is returned.
    # permission_classes = [IsAuthenticatedOrReadOnly] # The old permissions class config

    # The new permissions configuration with custom class we wrote
    permission_classes = [IsEmployerOwnerOrReadOnly]

    # Whenever Router creates URLs, it will use primary key (that is, integer id) of the DB to pass to the respective action.
    # And, the action will use this pk in its DB queries to search for the record, like job.objects.get(pk=...)
    # Now, we already created slug field to prevent this from happening. So, we use the lookup_field in our viewset.
    # lookup_field makes the Router to create URLs with the mentioned field (here slug) like /api/jobs/software-engg-f4k5
    # and the actions will change their database queries to something like job.objects.get(slug=...). So, the router waits for and passes the 
    # string to the action which is then used to query the DB.
    lookup_field = 'slug'

    # Now, we know that the database requires a value for employer field for each record mandatorily.
    # But, we have explicitly blocked the client to send the value for this field. So, in order to avoid
    # voilent crashes, we need to take the responsibility of giving the DB the required value.
    # But another problem is, in APIView, we planned to give the value by serializer.save(employer=request.user)
    # But here, the code of .create() action is hidden deep inside the source code of DRF. So, instead of re-writing
    # the logic for .create(), we override one of its hidden step, that is perform_create().
    # This method is responsible for the database final save and by default, has only one line, serializer.save()
    # So, instead of writing the entire logic, we just intercept the final data here, and set the employer as the user 
    # object obtained by the request.user
    
    def perform_create(self, serializer):

        serializer.save(employer = self.request.user)
    


