import json

from team_base import TeamBase

from . import storage
from .errors import ConflictError, NotFoundError, ValidationError
from .user_service import get_user
from .validation import parse, text

MAX_NAME = 64
MAX_DESC = 128
MAX_USERS_PER_CALL = 50


def get_team(team_id):
    team = storage.teams.get(team_id)
    if team is None:
        raise NotFoundError(f"team '{team_id}' not found")
    return team


def _user_ids(data):
    users = data.get("users")
    if not isinstance(users, list) or not users:
        raise ValidationError("'users' must be a non-empty list")
    if len(users) > MAX_USERS_PER_CALL:
        raise ValidationError(f"max {MAX_USERS_PER_CALL} users per request")
    return list(dict.fromkeys(users))  # de-duplicate, keep order


class TeamService(TeamBase):
    def __init__(self):
        self._by_name = {t["name"]: t["id"] for t in storage.teams.values()}

    def create_team(self, request: str) -> str:
        data = parse(request, ["name", "description", "admin"])
        name = text(data["name"], "name", MAX_NAME)
        desc = text(data["description"], "description", MAX_DESC, required=False)
        with storage.LOCK:
            get_user(data["admin"])
            if name in self._by_name:
                raise ConflictError(f"team name '{name}' already exists")
            team = {"id": storage.new_id(), "name": name, "description": desc,
                    "admin": data["admin"], "creation_time": storage.now_iso(),
                    "members": [data["admin"]]}  # the admin is always a member
            storage.teams.put(team["id"], team)
            self._by_name[name] = team["id"]
        return json.dumps({"id": team["id"]})

    @staticmethod
    def _view(t):
        return {"name": t["name"], "description": t["description"],
                "creation_time": t["creation_time"], "admin": t["admin"]}

    def list_teams(self) -> str:
        return json.dumps([self._view(t) for t in storage.teams.values()])

    def describe_team(self, request: str) -> str:
        return json.dumps(self._view(get_team(parse(request, ["id"])["id"])))

    def update_team(self, request: str) -> str:
        data = parse(request, ["id", "team"])
        changes = parse(data["team"])
        with storage.LOCK:
            team = get_team(data["id"])
            updated = dict(team)
            if "name" in changes:
                name = text(changes["name"], "name", MAX_NAME)
                if name != team["name"] and name in self._by_name:
                    raise ConflictError(f"team name '{name}' already exists")
                updated["name"] = name
            if "description" in changes:
                updated["description"] = text(changes["description"], "description",
                                              MAX_DESC, required=False)
            if "admin" in changes:
                get_user(changes["admin"])
                updated["admin"] = changes["admin"]
                if changes["admin"] not in updated["members"]:
                    updated["members"] = updated["members"] + [changes["admin"]]
            storage.teams.put(team["id"], updated)
            if updated["name"] != team["name"]:
                del self._by_name[team["name"]]
                self._by_name[updated["name"]] = team["id"]
        return json.dumps({})

    def add_users_to_team(self, request: str):
        data = parse(request, ["id"])
        ids = _user_ids(data)
        with storage.LOCK:
            team = get_team(data["id"])
            for uid in ids:
                get_user(uid)  # validate everyone before changing anything
            members = list(team["members"])
            members += [u for u in ids if u not in members]
            storage.teams.put(team["id"], {**team, "members": members})
        return json.dumps({})

    def remove_users_from_team(self, request: str):
        data = parse(request, ["id"])
        ids = set(_user_ids(data))
        with storage.LOCK:
            team = get_team(data["id"])
            if team["admin"] in ids:
                raise ValidationError("the team admin cannot be removed; change the admin first")
            members = [u for u in team["members"] if u not in ids]
            storage.teams.put(team["id"], {**team, "members": members})
        return json.dumps({})

    def list_team_users(self, request: str):
        team = get_team(parse(request, ["id"])["id"])
        result = []
        for uid in team["members"]:
            u = storage.users.get(uid)
            result.append({"id": u["id"], "name": u["name"], "display_name": u["display_name"]})
        return json.dumps(result)
