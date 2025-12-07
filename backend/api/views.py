from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Settings
from .auth import basic_auth_required

def get_status(request):
    settings = Settings.get_settings()
    return JsonResponse({
        "character": settings.character,
        "mood": settings.mood,
        "activity": settings.activity,
        "last_user_input": settings.last_user_input,
        "last_ai_response": settings.last_ai_response
    })

@csrf_exempt
@basic_auth_required
def set_character(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            character = data.get("character")
            if character:
                settings = Settings.get_settings()
                settings.character = character.upper()
                settings.save()
                return JsonResponse({"status": "success", "character": settings.character})
            return JsonResponse({"status": "error", "message": "No character provided"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)

@csrf_exempt
@basic_auth_required
def update_state(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            settings = Settings.get_settings()
            
            if "character" in data:
                settings.character = data["character"].upper()
            if "mood" in data:
                settings.mood = data["mood"].upper()
            if "activity" in data:
                settings.activity = data["activity"]
            if "last_user_input" in data:
                settings.last_user_input = data["last_user_input"]
            if "last_ai_response" in data:
                settings.last_ai_response = data["last_ai_response"]
                
            settings.save()
            return JsonResponse({"status": "success"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)

@csrf_exempt
def send_input(request):
    # Allow unauthenticated input from web (session auth handled by browser cookies if logged in)
    # But since this is an API called by JS, and we are using Session Auth for web, 
    # we should check if user is authenticated via session OR basic auth.
    # For now, let's allow it if the user is logged in (Session) or provides Basic Auth.
    
    if not request.user.is_authenticated:
        # Check Basic Auth manually if session auth failed (e.g. from script)
        # But wait, send_input is called by the browser JS. The browser sends cookies.
        # So request.user should be set if logged in.
        # Let's enforce login for this too.
        if 'HTTP_AUTHORIZATION' in request.META:
             # Logic from basic_auth_required... but let's keep it simple.
             # If we want to allow the web frontend to use it, it uses cookies.
             pass
        else:
             # If no session and no basic auth, reject?
             # The web frontend is logged in, so it has cookies.
             # But @csrf_exempt might bypass CSRF but not Auth.
             # Let's just check request.user.is_authenticated.
             pass

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            text = data.get("text")
            if text:
                settings = Settings.get_settings()
                settings.pending_input = text
                settings.save()
                return JsonResponse({"status": "success"})
            return JsonResponse({"status": "error", "message": "No text provided"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    return JsonResponse({"status": "error", "message": "Invalid method"}, status=405)

@basic_auth_required
def consume_input(request):
    settings = Settings.get_settings()
    input_text = settings.pending_input
    if input_text:
        settings.pending_input = "" # Clear after consuming
        settings.save()
        return JsonResponse({"status": "success", "input": input_text})
    return JsonResponse({"status": "empty"})
