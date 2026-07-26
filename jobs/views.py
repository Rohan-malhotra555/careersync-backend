from rest_framework import viewsets # importing the viewsets to use the ModelViewSet
# from rest_framework.permissions import IsAuthenticatedOrReadOnly # importing the specific permission
# Earlier we imported the above mentioned IsAuthenticatedOrReadOnly, but now we are importing 
# the custom permissions class we created
from .permissions import IsEmployerOwnerOrReadOnly
from rest_framework.permissions import IsAuthenticated
from .models import Job, Application 
from .serializers import JobSerializer, ApplicationSerializer
from django.db import IntegrityError
from rest_framework.exceptions import ValidationError
from .pagination import JobCursorPagination


# Create your views here.

# -----------------------------------------
#            JOB VIEWSET
# -----------------------------------------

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

    # Here, we are using the custom Cursor Pagination class for the jobs app.
    pagination_class = JobCursorPagination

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
    


# -----------------------------------------
#           APPLICATION VIEWSET
# -----------------------------------------

# This is the viewset for the Application model.
class ApplicationViewSet(viewsets.ModelViewSet):

    # Configuring the serializer class and the permissions.
    serializer_class = ApplicationSerializer

    # Here, we are using IsAuthenticated which means, the user should be authenticated for all the requests, whether its
    # a SAFE METHOD or an UNSAFE METHOD, they need to get their JWT verified each n every time.
    permission_classes = [IsAuthenticated]

    # This is very important here. Now, before get_queryset(self) method, we need to know that whenever a request comes up to the 
    # viewset, it doesn't directly jump to the queryset variable to lookup for the data scope. It first goes to the def_queryset()
    # method. The get_queryset() method is the main worker here, which by default, passes whatever is given in the queryset variable
    # as the database scope for this viewset. Now, we cannot hardcode the ENTIRE queryset or the database scope here, because of two situations.
    # 1. an applicant can view all other applicants' applications and their data.
    # 2. an employer can see the applications submitted to their competitors' jobs.
    # To avoid this, we overrid the get_queryset(self) method, with our custom logic to prevent these data privacy breaches.
    def get_queryset(self):

        user = self.request.user

        # Here, firstly we check, if the requesting user's role is an applicant, we only pass those applications for the jobs that they 
        # have applied.
        if user.role == 'APPLICANT':

            return Application.objects.filter(applicant=user)
        
        # Similarly, we check if the requesting user is an employer, then we send them only those applications that have been submitted for the 
        # jobs that they have created.
        # Also, here we are using the dunder grappling hook, i.e., the __ (double underscore) technique. This simply means, swing from the current table
        # to the table that is connected via this mentioned foreign key (the first field name before __) and then check for the mentioned field (the filed after __).
        elif user.role == 'EMPLOYER':

            return Application.objects.filter(job__employer=user)
        
        # Else, if the role is not in any of the two options, we return nothing, but safely, to avoid crashing the server.
        else:

            return Application.objects.none()

    # Reusing the JobCursorPagination class here becuase the application table also has the created_at field, hence it will work fine. The pagination class does not care
    # about data, its just a math engine slicing up the data accordingly.
    pagination_class = JobCursorPagination
        
    
    # Last but not least. We have to provide the applicant by ourselves because the DB needs it mandatorily but we are not accepting
    # it's value from the outside world. It's set to be read only. So, just like we did above in the Job viewset, we are overriding the 
    # perform_create method and passing the applicant to be the requesting user just before the request hits the database.
    def perform_create(self, serializer):

        # We have used a try except block here because without this, the server was giving a 500 internal server error instead of a 400 bad request.
        # So basically, the thing is that whenever a request comes in, it is first validated by the Serializer. But in our case, we hid the applicant 
        # field from the user for anti-forgery purposes. Now, the serializer didn't even know who the applicant is before we saved it manually into 
        # the database by the serializer.save() command. So, Postgresql received the SQL query and found that is a duplicate request. So, it raised an 
        # ugly IntegrityError. This went straight to the View which didn't know what to do, hence caused the server crash.

        # Now, to tackle this, we are using the try and except block, which works as follows.
        # 1. The main (but dangerous) code goes into the try block. Now, if it executes correctly, Bingo! But if not, then the IntegrityError (here) is
        # generated and thrown into the air. It looks for a corresponding except block, which it found in the form of except IntegrityError:
        # Then comes raise ValidationError, which simply means, if you found a floating integrity error, 'raise' an error intentionally which here is the ValidationError, 
        # a special tool that is used to be the 'Translator'. On triggering the ValidationError, DRF catches it, before it reaches the top and crashes the server. It recognizes it and does
        # two things: 1. Package it into clean JSON and 2. Stamp a 400 Bad Request status code onto it. 
        try:

            serializer.save(applicant=self.request.user)

        except IntegrityError:

            raise ValidationError({"detail":"you already applied for this job."})