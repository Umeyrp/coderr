from rest_framework.pagination import PageNumberPagination


class OfferPagination(PageNumberPagination):
    """Paginate offer lists with a default of ten and a cap of one hundred."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100
