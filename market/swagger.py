from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema


def image_upload_schema(field_name, multiple=False):
    parameter = openapi.Parameter(
        field_name,
        openapi.IN_FORM,
        type=openapi.TYPE_ARRAY if multiple else openapi.TYPE_FILE,
        items=openapi.Items(type=openapi.TYPE_FILE) if multiple else None,
        collection_format='multi' if multiple else None,
        required=False,
    )

    return swagger_auto_schema(
        consumes=['multipart/form-data'],
        manual_parameters=[parameter],
    )