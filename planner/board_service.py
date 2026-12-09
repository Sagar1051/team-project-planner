import json

from project_board_base import ProjectBoardBase

from . import storage
from .errors import ConflictError, NotFoundError, ValidationError
from .export import render_board
from .team_service import get_team
from .user_service import get_user
from .validation import parse, text

MAX_NAME = 64
MAX_DESC = 128
STATUSES = ("OPEN", "IN_PROGRESS", "COMPLETE")


def get_board(board_id):
    board = storage.boards.get(board_id)
    if board is None:
        raise NotFoundError(f"board '{board_id}' not found")
    return board


def get_task(task_id):
    task = storage.tasks.get(task_id)
    if task is None:
        raise NotFoundError(f"task '{task_id}' not found")
    return task


class ProjectBoardService(ProjectBoardBase):
    def __init__(self):
        # (team_id, board name) -> board id ; keeps uniqueness check O(1)
        self._board_names = {(b["team_id"], b["name"]): b["id"] for b in storage.boards.values()}

    def create_board(self, request: str):
        data = parse(request, ["name", "team_id"])
        name = text(data["name"], "name", MAX_NAME)
        desc = text(data.get("description", ""), "description", MAX_DESC, required=False)
        with storage.LOCK:
            get_team(data["team_id"])
            if (data["team_id"], name) in self._board_names:
                raise ConflictError(f"board '{name}' already exists for this team")
            board = {"id": storage.new_id(), "name": name, "description": desc,
                     "team_id": data["team_id"], "status": "OPEN",
                     "creation_time": data.get("creation_time") or storage.now_iso(),
                     "end_time": None, "task_ids": []}
            storage.boards.put(board["id"], board)
            self._board_names[(board["team_id"], name)] = board["id"]
        return json.dumps({"id": board["id"]})

    def close_board(self, request: str) -> str:
        data = parse(request, ["id"])
        with storage.LOCK:
            board = get_board(data["id"])
            if board["status"] == "CLOSED":
                raise ConflictError("board is already closed")
            pending = [t for t in map(storage.tasks.get, board["task_ids"])
                       if t["status"] != "COMPLETE"]
            if pending:
                raise ConflictError(f"{len(pending)} task(s) are not COMPLETE")
            storage.boards.put(board["id"], {**board, "status": "CLOSED",
                                             "end_time": storage.now_iso()})
        return json.dumps({})

    def add_task(self, request: str) -> str:
        # NOTE: the docstring omits it, but a task needs to know its board.
        data = parse(request, ["board_id", "title", "user_id"])
        title = text(data["title"], "title", MAX_NAME)
        desc = text(data.get("description", ""), "description", MAX_DESC, required=False)
        with storage.LOCK:
            board = get_board(data["board_id"])
            if board["status"] != "OPEN":
                raise ConflictError("tasks can only be added to an OPEN board")
            get_user(data["user_id"])
            if any(storage.tasks.get(t)["title"] == title for t in board["task_ids"]):
                raise ConflictError(f"task '{title}' already exists on this board")
            task = {"id": storage.new_id(), "board_id": board["id"], "title": title,
                    "description": desc, "user_id": data["user_id"], "status": "OPEN",
                    "creation_time": data.get("creation_time") or storage.now_iso()}
            storage.tasks.put(task["id"], task)
            storage.boards.put(board["id"], {**board, "task_ids": board["task_ids"] + [task["id"]]})
        return json.dumps({"id": task["id"]})

    def update_task_status(self, request: str):
        data = parse(request, ["id", "status"])
        if data["status"] not in STATUSES:
            raise ValidationError(f"status must be one of {', '.join(STATUSES)}")
        with storage.LOCK:
            task = get_task(data["id"])
            if get_board(task["board_id"])["status"] == "CLOSED":
                raise ConflictError("cannot change tasks of a CLOSED board")
            storage.tasks.put(task["id"], {**task, "status": data["status"]})
        return json.dumps({})

    def list_boards(self, request: str) -> str:
        team = get_team(parse(request, ["id"])["id"])
        return json.dumps([{"id": b["id"], "name": b["name"]}
                           for b in storage.boards.values()
                           if b["team_id"] == team["id"] and b["status"] == "OPEN"])

    def export_board(self, request: str) -> str:
        board = get_board(parse(request, ["id"])["id"])
        team = get_team(board["team_id"])
        tasks = [storage.tasks.get(t) for t in board["task_ids"]]
        users = {t["user_id"]: storage.users.get(t["user_id"]) for t in tasks}
        storage.OUT_DIR.mkdir(parents=True, exist_ok=True)
        file_name = f"board_{board['id']}.txt"
        (storage.OUT_DIR / file_name).write_text(
            render_board(board, team, tasks, users), encoding="utf-8")
        return json.dumps({"out_file": file_name})
