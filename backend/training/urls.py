from rest_framework.routers import DefaultRouter

from .views import MinimalPairViewSet, SessionViewSet

router = DefaultRouter()
router.register("minimal-pairs", MinimalPairViewSet)
router.register("sessions", SessionViewSet)

urlpatterns = router.urls
