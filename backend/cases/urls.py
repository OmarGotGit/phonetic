from rest_framework.routers import DefaultRouter

from .views import CaseSessionViewSet, PlacementViewSet

router = DefaultRouter()
router.register("sessions", CaseSessionViewSet)
router.register("placement", PlacementViewSet, basename="placement")

urlpatterns = router.urls
