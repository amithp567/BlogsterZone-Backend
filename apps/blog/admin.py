from django.contrib import admin
from .models import (
    Blog,
    BlogImages
)


admin.site.register(Blog)
admin.site.register(BlogImages)