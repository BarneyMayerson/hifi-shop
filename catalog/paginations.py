from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class CatalogPagination(PageNumberPagination):
    """
    Custom pagination class that matches the Swagger spec for /api/catalog.
    Returns:
        {
          "items": [...],
          "currentPage": 1,
          "lastPage": 5
        }
    """

    page_size = 20
    page_size_query_param = "limit"
    max_page_size = 100
    page_query_param = "currentPage"

    def paginate_queryset(self, queryset, request, view=None):
        """Override to return empty list instead of 404 for invalid pages."""
        try:
            return super().paginate_queryset(queryset, request, view)
        except Exception:
            self.page = None

            return []

    # def get_paginated_response(self, data):
    #     return Response(
    #         {
    #             "items": data,
    #             "currentPage": self.page.number,
    #             "lastPage": self.page.paginator.num_pages,
    #         }
    #     )

    def get_paginated_response(self, data):
        if self.page is None:
            current_page = int(self.request.query_params.get(self.page_query_param, 1))
            last_page = 1
        else:
            current_page = self.page.number
            last_page = self.page.paginator.num_pages

        return Response(
            {
                "items": data,
                "currentPage": current_page,
                "lastPage": last_page,
            }
        )

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "properties": {
                "items": schema,
                "currentPage": {"type": "integer", "example": 1},
                "lastPage": {"type": "integer", "example": 5},
            },
        }


class SalesPagination(PageNumberPagination):
    """Custom pagination for sales endpoint."""

    page_size = 10
    page_size_query_param = "limit"
    max_page_size = 50
    page_query_param = "currentPage"

    def get_paginated_response(self, data):
        return Response(
            {
                "items": data,
                "currentPage": self.page.number,
                "lastPage": self.page.paginator.num_pages,
            }
        )
