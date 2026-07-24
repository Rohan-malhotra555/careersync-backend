from rest_framework import permissions # The permissions library is the Master security file for DRF.


# Here, we are creating our own custom permissions class by inheriting the blank template from the 
# BasePermission class. The BasePermission class is a blank template where both the methods, has_permission
# and has_object_permission, return True by default. So, we inherit from the BasePermission class so that we can
# override both of these classes (The blank slate) with our own custom logic.
class IsEmployerOwnerOrReadOnly(permissions.BasePermission):

    # This is the method that checks Authorization at the Request Level. It has the method (the http verb) and the user
    # that comes along with the request, as request.user and request.method
    # It runs on EVERY REQUEST, whether it is meant for collection URL or details URL.
    # Its job is to check if the request is a safe method (verb), then pass the request to the viewset.
    # And if it is an unsafe method request, then check the conditions, if True pass, else return False.
    # Takes in three arguements, self, which is the specific instance of this custom perm. class that is currently
    # being operated on. Second, the request, which is the request object that holds the user, method and other things.
    # Third is the view, which is passed even if not used sometimes because of the strict python syntax and logic.
    # The view is sometimes used to write highly specific rules, like view.action == 'create'
    def has_permission(self, request, view):

        # Checking if the method of request is in (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True # If yes, then return True, basically showing all the jobs from the DB.

        # If the request has an unsafe method, then we return True only if:
        # 1. There exists a user (request.user is checked because sometimes, request.user can be None)
        # 2. The user is validated. Means, SimpleJWT has checked the signature and attached a valid user from the DB.
        # 3. The role of this user is EMPLOYER, preventing applicatants and guests from creating jobs.
        return bool(
            request.user and 
            request.user.is_authenticated and
            request.user.role == 'EMPLOYER'
        )
    
    # This method checks Authorization at the specific object/database row level. It runs only for the requests that are 
    # pointed or routed at details URL. It takes in all the arguements as has_permission PLUS and the specific object fetched
    # by the viewset from the DB based on the slug.
    def has_object_permission(self, request, view, obj):

        # Similar to the has_permissions, this checks if the request's method is safe. If yes, return True and allows the details 
        # of the specific job to be shown.
        if request.method in permissions.SAFE_METHODS:
            return True

        # If it's an unsafe method (verb), then it checks if the user who is trying to perform the action of DELETE/PUT/PATCH is the 
        # same user who created that particular job. 
        return obj.employer == request.user
