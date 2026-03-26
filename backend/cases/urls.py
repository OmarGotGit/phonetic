from rest_framework.routers import DefaultRouter

from .views import CaseSessionViewSet

router = DefaultRouter()
router.register("sessions", CaseSessionViewSet)

urlpatterns = router.urls
