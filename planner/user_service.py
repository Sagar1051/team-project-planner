import json

from user_base import UserBase

from . import storage
from .errors import ConflictError, NotFoundError, ValidationError
from .validation import parse, text

MAX_NAME = 64
MAX_DISPLAY_CREATE = 64
MAX_DISPLAY_UPDATE = 128  # per update_user docstring


def get_user(user_id):
    user = storage.users.get(user_id)
    if user is None:
        raise NotFoundError(f"user '{user_id}' not found")
    return user


class UserService(UserBase):
    def __init__(self):
        # name -> id index keeps the uniqueness check O(1)
        self._by_name = {u["name"]: u["id"] for u in storage.users.values()}

    def create_user(self, request: str) -> str:
        data = parse(request, ["name", "display_name"])
        name = text(data["name"], "name", MAX_NAME)
        display = text(data["display_name"], "display_name", MAX_DISPLAY_CREATE)
        with storage.LOCK:
            if name in self._by_name:
                raise ConflictError(f"user name '{name}' already exists")
            user = {"id": storage.new_id(), "name": name, "display_name": display,
                    "creation_time": storage.now_iso()}
            storage.users.put(user["id"], user)
            self._by_name[name] = user["id"]
        return json.dumps({"id": user["id"]})

    def list_users(self) -> str:
        return json.dumps([
            {"name": u["name"], "display_name": u["display_name"],
             "creation_time": u["creation_time"]}
            for u in storage.users.values()
        ])

    def describe_user(self, request: str) -> str:
        user = get_user(parse(request, ["id"])["id"])
        return json.dumps({"name": user["name"], "description": user["display_name"],
                           "creation_time": user["creation_time"]})

    def update_user(self, request: str) -> str:
        data = parse(request, ["id", "user"])
        changes = parse(data["user"])
        with storage.LOCK:
            user = get_user(data["id"])
            if "name" in changes and changes["name"] != user["name"]:
                raise ValidationError("user name cannot be updated")
            updated = dict(user)
            if "display_name" in changes:
                updated["display_name"] = text(changes["display_name"], "display_name",
                                               MAX_DISPLAY_UPDATE)
            storage.users.put(user["id"], updated)
        return json.dumps({})

    def get_user_teams(self, request: str) -> str:
        user = get_user(parse(request, ["id"])["id"])
        return json.dumps([
            {"name": t["name"], "description": t["description"],
             "creation_time": t["creation_time"]}
            for t in storage.teams.values() if user["id"] in t["members"]
        ])
