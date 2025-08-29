from django.contrib import admin
from .models import Post, Category, Tag, Comment
from .models import LegalPage
from .models import SupportRequest

admin.site.register(LegalPage)
admin.site.register(Category)
admin.site.register(Comment)
admin.site.register(Tag)
admin.site.register(Post)
admin.site.register(SupportRequest)