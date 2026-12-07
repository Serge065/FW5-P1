from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('homepage.urls')),
    path('exhibits/', include('exhibits.urls')),
    path('authors/', include('authors.urls')),
    path('collections/', include('colections.urls')),

    # REST API
    path('api/', include('api.urls')),

    # OpenAPI / Swagger
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

handler404 = 'homepage.views.page_not_found'

admin.site.site_header = "Администрирование музейного каталога"
admin.site.site_title = "Музейный каталог"
admin.site.index_title = "Управление данными музея"
