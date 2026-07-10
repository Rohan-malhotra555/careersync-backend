from django.db import models
from django.conf import settings # importing the settings to get the current user model.
import uuid # importing the Universally Unique Identifier tool
from django.utils.text import slugify


# Create your models here.

# This model will be used by employers to create jobs and applicants to apply to jobs.
class Job(models.Model):

    # .CharField for title because it is going to be short.
    title = models.CharField(max_length=255)

    # Description requires a big area for entering the text para. So, TextField.
    description = models.TextField()

    location = models.CharField(max_length=255)

    # Salary will be decimal field, as it can be like 8.25 lpa.
    salary = models.DecimalField(max_digits=9, decimal_places=2)

    # This is a foriegn key. Meaning, each job will have only one employer(user), but
    # each employer can create many jobs. So, many to one relation. And we define FK relation
    # on the many side, so doing it here in the job model. on_delete=models.CASCADE means
    # if the respective employer gets deleted from the DB, then all of their created jobs will also
    # be deleted. To prevent orphan records. And related_name is used in order to access jobs from the 
    # user record. Like user.jobs.all()
    employer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name = 'jobs')

    # auto_now_add = True will automatically assign the current time when the particular job
    # will be created.
    created_at = models.DateTimeField(auto_now_add = True)

    # A slug is simply a text string in a particular format that is describes a page in human readable form.
    # Here, we are creating a slug field, each slug should be unique and can be blank(actually, this field will not be 
    # shown in the frontend), but it is NOT Null in the db, because it essentially requires a value, that we will give it.
    slug = models.SlugField(max_length=255, unique=True, blank=True)


    def __str__(self):

        return self.title   
    

    # We are overriding the model's save method. Simply, it says that whenever save is run, 
    # come here first, apply the modifications and then call the parent to do the heavylifting
    # of saving the record to the DB.
    def save(self, *args, **kwargs):
        # 1. Check if the slug is empty. We only want to generate a slug 
        # the FIRST time the job is created. If an employer edits the job 
        # description later, we don't want the URL to suddenly change and break.
        if not self.slug:
            # 2. Generate the base slug from the title
            base_slug = slugify(self.title)
            # 3. Generate a random 8-character string using Uiversally Unique Identifier (UUID)
            random_string = str(uuid.uuid4())[:8]
            # 4. Glue them together, now the slug will be readable and unique too.
            self.slug = f"{base_slug}-{random_string}"
            
        # 5. Hand off to the vault with the safety nets attached
        # so this is basically calling the parent, models.Model to complete the actual, original save 
        # to the database.
        super().save(*args, **kwargs)