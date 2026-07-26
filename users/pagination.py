from rest_framework.pagination import CursorPagination


class UserCursorPagination(CursorPagination):

    # date_joined is the equivalent of created_at. Since the defualt user model (abstract user) doesn't have
    # a dedicated created_at field and since, we also didn't create a created_at field, we can simply use the 
    # date_joined field as the anchor in descending order, its the same as created_at field.
    ordering = '-date_joined'

    page_size = 20

    page_size_query_param = 'page_size'

    max_page_size = 50

