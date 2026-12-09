"""Plain-text rendering of a board (kept separate from business logic)."""

WIDTH = 64
ICON = {"OPEN": "[ ]", "IN_PROGRESS": "[~]", "COMPLETE": "[x]"}
TITLE = {"OPEN": "TO DO", "IN_PROGRESS": "IN PROGRESS", "COMPLETE": "DONE"}


def _bar(done, total, size=30):
    filled = round(size * done / total) if total else 0
    pct = round(100 * done / total) if total else 0
    return f"[{'#' * filled}{'.' * (size - filled)}] {pct}% ({done}/{total})"


def _wrap(text, indent):
    words, lines, line = text.split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 + len(indent) > WIDTH - 2:
            lines.append(indent + line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        lines.append(indent + line)
    return lines


def render_board(board, team, tasks, users):
    done = sum(t["status"] == "COMPLETE" for t in tasks)
    out = ["+" + "=" * WIDTH + "+",
           "| " + f"BOARD: {board['name']}".ljust(WIDTH - 2) + " |",
           "+" + "=" * WIDTH + "+",
           f"Team       : {team['name']}",
           f"Status     : {board['status']}",
           f"Created    : {board['creation_time']}"]
    if board["end_time"]:
        out.append(f"Closed     : {board['end_time']}")
    if board["description"]:
        out.append("About      :")
        out += _wrap(board["description"], "  ")
    out += ["", f"Progress   : {_bar(done, len(tasks))}", ""]

    if not tasks:
        out.append("(no tasks yet)")
    for status in ("OPEN", "IN_PROGRESS", "COMPLETE"):
        group = [t for t in tasks if t["status"] == status]
        out.append(f"--- {TITLE[status]} ({len(group)}) " + "-" * (WIDTH - len(TITLE[status]) - 10))
        for t in group:
            u = users.get(t["user_id"])
            who = u["display_name"] if u else "unassigned"
            out.append(f" {ICON[status]} {t['title']}  (@{who})")
            if t["description"]:
                out += _wrap(t["description"], "     ")
            out.append(f"     created {t['creation_time']}")
        if not group:
            out.append("     -")
        out.append("")
    return "\n".join(out) + "\n"
