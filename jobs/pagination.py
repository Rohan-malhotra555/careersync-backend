from rest_framework.pagination import CursorPagination # importing the parent class

# Creating our custom pagination class for jobs app, inheriting the features from the 
# CursorPagination class. The CursorPagination class does all the background work of:
# 1. Extracting the cursor variable or query param from the url, decoding it from Base64 to 
# the normal language and then applying it in the sql query.
# 2. Runs the actual SQL query, the one for the first page and then further using cursor values.
# 3. Wraps the entire list of JSON objects into a master dictionary with the next and previous
# URLs with the cursor in the URL, for the frontend to call in future requests.
class JobCursorPagination(CursorPagination):

    # ordering is the variable that tells the parent to use the mentioned field of the table
    # as the master timeline. This field will be used to create the encrypted bookmark/cursor
    # and - in the created_at meaning DESCENDING order.
    ordering = '-created_at'

    # This refers to the default page size (the limit), or the number of records allowed to send 
    # in the response. The url here is /api/jobs/
    page_size = 20

    # DRF Pagination allows the frontend to send custom page size that can override the page_size of 
    # pagination class. So, the url becomes /api/jobs/?page_size=5 . Now the variable page_size from the url
    # is used to set the page_size_query_param, hence, overrides the default page_size and becomes the new limit.
    page_size_query_param = 'page_size'

    # The maximum limit, i.e., the max. number of records/objects, above which the API server allows to send in one page.
    # If the frontend sends ?page_size=100000, the API server doesn't care and ignores the value if it is larger than the max
    # limit and hence, the page_size in this case becomes 50 (LIMIT 50).
    max_page_size = 50