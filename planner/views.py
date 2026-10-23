import json
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from user_service import UserService
from team_service import TeamService
from project_board_service import ProjectBoardService

SERVICES = {"users": UserService(), "teams": TeamService(), "boards": ProjectBoardService()}

@csrf_exempt
def api_dispatch(request, module, method):
    if request.method not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
        return JsonResponse({"error": "method not allowed"}, status=405)
    if module not in SERVICES:
        return JsonResponse({"error": "unknown module"}, status=404)
    service = SERVICES[module]
    if not hasattr(service, method) or method.startswith("_"):
        return JsonResponse({"error": "unknown API method"}, status=404)
    target = getattr(service, method)
    try:
        if method == "list_users" or method == "list_teams":
            result = target()
        else:
            raw = request.body.decode("utf-8") or "{}"
            # Base interfaces accept JSON strings; pass the original JSON text through.
            result = target(raw)
        parsed = json.loads(result) if isinstance(result, str) else result
        return JsonResponse(parsed, safe=not isinstance(parsed, list))
    except (ValueError, TypeError) as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    except Exception:
        return JsonResponse({"error": "internal server error"}, status=500)
