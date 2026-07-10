from django.db import models
# The AbstractUser is the default user model of DJ. We are importing it here
# so that we can inherit its fields and mechanisms from it into our custom user class.
from django.contrib.auth.models import AbstractUser

# Create your models here.


class PortalUser(AbstractUser):

    # In DJ, we can assign choices to fields so that when the user provides
    # value for that particular field, they are bound to enter only within the 
    # allowed options. This helps us to mark each user with a role and will 
    # later help us to apply RBAC.

    # Now, the choices requires a tuple with nested tuples inside of it representing 
    # the values that are allowed to enter in this field. There are two values, LHS
    # value is ALL_CAPS as it is a CONSTANT and is used in the database, in the API JSONs, 
    # basically, it's the prime value, being used everywhere. Then why RHS, because its the 
    # human readable form, basically used in the admin panel, DJ renders this RHS value to show 
    # the value of choice field of a particular record of user to the dev. Importantly, in API POST req. JSONs,
    # if the LHS value is not present in the payload or if it is the RHS value that is present, the request is rejected
    # by DJ.

    # Think of it as: (Main value, admin panel display value).
    ROLE_CHOICES = (('EMPLOYER', 'Employer'),
                    ('APPLICANT', 'Applicant'),
                    )
    

    # Here, we are creating a custom new field role which will later help us to impose RBAC.
    # We have used default as APPLICANT, so that even if the default value is used, then the user
    # should get the least priviledges and can't alter, delete or manipulate any jobs that an employer can.
    role = models.CharField(max_length = 20, choices = ROLE_CHOICES, default='APPLICANT')


    def __str__(self):

        return f"{self.username} - {self.role}"
    

