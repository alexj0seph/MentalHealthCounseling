from django.utils import timezone

from django.utils.deprecation import MiddlewareMixin

from .models import Appointment, Notify


class NotifyMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated and request.user.type == "counselor":
            self.check(request)

    def check(self, request):
        appointments = Appointment.objects.filter(counselor=request.user)

        now = timezone.now()
        for a in appointments:
            if a.date < now:
                Notify.objects.get_or_create(
                    counselor=request.user,
                    text=f"Recommended follow up session for {a.student}",
                )

        is_unseen = Notify.objects.filter(seen=False, counselor=request.user).exists()

        request.notify = is_unseen
