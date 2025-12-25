from django.middleware.csrf import CsrfViewMiddleware


class CsrfExemptMiddleware(CsrfViewMiddleware):
    EXEMPT_PATHS = ["/api/accounts/login/", "/api/accounts/register/", "/api/enrollments/create/"]

    def process_view(self, request, callback, callback_args, callback_kwargs):
        if request.path in self.EXEMPT_PATHS:
            return None
        return super().process_view(request, callback, callback_args, callback_kwargs)
