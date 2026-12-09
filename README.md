# Team Project Planner

Django-based API for users, teams, boards and tasks. Persistence is plain JSON files in `db/`.

## Run
```
pip install -r requirements.txt
python manage.py runserver
```
Every API method is `POST /api/<service>/<method>/` with the JSON request string as body
(`service` = `users | teams | boards`, `method` = the method name, e.g. `POST /api/boards/create_board/`).
Errors return `{"error": "..."}` with 400 (invalid input), 404 (unknown id) or 409 (duplicate / state conflict).

## Structure
| File | Role |
|---|---|
| `user_base.py`, `team_base.py`, `project_board_base.py` | Abstract interfaces |
| `planner/user_service.py`, `team_service.py`, `board_service.py` | Concrete implementations |
| `planner/storage.py` | JSON persistence (load once, atomic write-through) |
| `planner/validation.py`, `errors.py` | Shared input checks and exceptions |
| `planner/export.py` | Text rendering for `export_board` (written to `out/`) |
| `planner/views.py`, `config/` | Thin Django HTTP layer |

## Design choices
* **Django as a thin transport only.** The statement asks for file persistence and JSON-string APIs, so
  I skipped the ORM; services hold the logic and are testable without Django.
* **Performance:** data is loaded into memory once, so lookups are O(1); uniqueness checks use in-memory
  name indexes; each write is atomic (temp file + `os.replace`). A single lock makes check-then-write safe.
* **Validation before mutation:** e.g. `add_users_to_team` validates every user before changing anything.

## Assumptions
* `team_base.py` was not in the provided files, so I reconstructed the team interface from the problem
  statement (create/list/describe/update team, add/remove/list users). Swap in the real file if you have it.
* `add_task` needs a `board_id` (missing from its docstring).
* Team admin is automatically a member and cannot be removed until another admin is set.
* Unique names are case-sensitive and whitespace-trimmed.
* `update_user` allows display name up to 128 chars (per its docstring); `create_user` allows 64.
* Tasks can be assigned to any existing user; they need not be on the team.
* Closed boards are read-only (no new tasks, no status changes). Closing an already closed board is a conflict.
* `list_boards` returns only OPEN boards. `creation_time` uses the request value if given, else now (UTC).
