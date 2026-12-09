"""Thin Django layer: every API method is exposed as POST /api/<service>/<method>/.

The body is the JSON request string, the response body is the JSON string
returned by the service. Domain errors become {"error": ...} with a 4xx code.
"""
import json

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .board_service import ProjectBoardService
from .errors import PlannerError
from .team_service import TeamService
from .user_service import UserService

SERVICES = {"users": UserService(), "teams": TeamService(), "boards": ProjectBoardService()}
NO_ARGS = {"list_users", "list_teams"}


@csrf_exempt
@require_http_methods(["POST"])
def call(request, service, method):
    target = SERVICES.get(service)
    if target is None or method.startswith("_") or not callable(getattr(target, method, None)):
        return JsonResponse({"error": "unknown API"}, status=404)
    try:
        body = request.body.decode("utf-8") or "{}"
        result = getattr(target, method)() if method in NO_ARGS else getattr(target, method)(body)
    except PlannerError as e:
        return JsonResponse({"error": str(e)}, status=e.status)
    return HttpResponse(result or "{}", content_type="application/json")
