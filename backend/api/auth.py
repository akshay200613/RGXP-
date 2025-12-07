import base64
from django.http import JsonResponse
from django.contrib.auth import authenticate

def basic_auth_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if 'HTTP_AUTHORIZATION' in request.META:
            auth = request.META['HTTP_AUTHORIZATION'].split()
            if len(auth) == 2 and auth[0].lower() == "basic":
                try:
                    username, password = base64.b64decode(auth[1]).decode('utf-8').split(':')
                    user = authenticate(username=username, password=password)
                    if user is not None and user.is_active:
                        request.user = user
                        return view_func(request, *args, **kwargs)
                except Exception:
                    pass
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=401)
    return _wrapped_view
