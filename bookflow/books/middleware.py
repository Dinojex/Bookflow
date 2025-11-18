from .models import UserSettings


class UserSettingsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if hasattr(request, 'user') and request.user.is_authenticated:
            try:
                user_settings = UserSettings.objects.get(user=request.user)

                request.session['user_font_size'] = user_settings.font_size
                request.session['user_font_family'] = user_settings.font_family
                request.session['user_font_weight'] = user_settings.font_weight

            except UserSettings.DoesNotExist:
                UserSettings.objects.create(user=request.user)

        response = self.get_response(request)
        return response
