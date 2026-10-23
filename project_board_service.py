from pathlib import Path
from project_board_base import ProjectBoardBase
from storage import read_all, write_all, new_id, ROOT
from common import parse_request, response, now, required, bounded_text, find_by_id


class ProjectBoardService(ProjectBoardBase):
    def create_board(self, request: str):
        data = parse_request(request)
        name = bounded_text(data, "name", 64)
        description = bounded_text(data, "description", 128)
        team_id = str(required(data, "team_id"))
        find_by_id(read_all("teams"), team_id, "team")
        boards = read_all("boards")
        if any(b["team_id"] == team_id and b["name"].casefold() == name.casefold() for b in boards):
            raise ValueError("board name must be unique for a team")
        identifier = new_id(boards)
        boards.append({"id": identifier, "name": name, "description": description, "team_id": team_id,
                       "creation_time": data.get("creation_time") or now(), "status": "OPEN", "end_time": None})
        write_all("boards", boards)
        return response({"id": identifier})

    def close_board(self, request: str) -> str:
        data = parse_request(request)
        boards = read_all("boards")
        board = find_by_id(boards, required(data, "id"), "board")
        tasks = [t for t in read_all("tasks") if t["board_id"] == board["id"]]
        if any(t["status"] != "COMPLETE" for t in tasks):
            raise ValueError("board can only be closed when all tasks are COMPLETE")
        if board["status"] == "CLOSED":
            raise ValueError("board is already closed")
        board["status"] = "CLOSED"
        board["end_time"] = now()
        write_all("boards", boards)
        return response({})

    def add_task(self, request: str) -> str:
        data = parse_request(request)
        # The supplied base method omits board_id from its example. It is required here
        # because a task must belong to a specific board.
        board_id = str(required(data, "board_id"))
        title = bounded_text(data, "title", 64)
        description = bounded_text(data, "description", 128)
        user_id = str(required(data, "user_id"))
        boards = read_all("boards")
        board = find_by_id(boards, board_id, "board")
        if board["status"] != "OPEN":
            raise ValueError("can only add tasks to an OPEN board")
        find_by_id(read_all("users"), user_id, "user")
        teams = read_all("teams")
        team = find_by_id(teams, board["team_id"], "team")
        if user_id not in team["users"]:
            raise ValueError("task assignee must be a member of the board's team")
        tasks = read_all("tasks")
        if any(t["board_id"] == board_id and t["title"].casefold() == title.casefold() for t in tasks):
            raise ValueError("task title must be unique for a board")
        identifier = new_id(tasks)
        tasks.append({"id": identifier, "board_id": board_id, "title": title, "description": description,
                      "user_id": user_id, "creation_time": data.get("creation_time") or now(), "status": "OPEN"})
        write_all("tasks", tasks)
        return response({"id": identifier})

    def update_task_status(self, request: str):
        data = parse_request(request)
        status = required(data, "status")
        if status not in {"OPEN", "IN_PROGRESS", "COMPLETE"}:
            raise ValueError("status must be OPEN, IN_PROGRESS, or COMPLETE")
        tasks = read_all("tasks")
        task = find_by_id(tasks, required(data, "id"), "task")
        board = find_by_id(read_all("boards"), task["board_id"], "board")
        if board["status"] != "OPEN":
            raise ValueError("tasks on a CLOSED board cannot be updated")
        task["status"] = status
        write_all("tasks", tasks)
        return response({})

    def list_boards(self, request: str) -> str:
        data = parse_request(request)
        team_id = str(required(data, "id"))
        find_by_id(read_all("teams"), team_id, "team")
        return response([{"id": b["id"], "name": b["name"]} for b in read_all("boards")
                         if b["team_id"] == team_id and b["status"] == "OPEN"])

    def export_board(self, request: str) -> str:
        data = parse_request(request)
        board = find_by_id(read_all("boards"), required(data, "id"), "board")
        tasks = [t for t in read_all("tasks") if t["board_id"] == board["id"]]
        users = {u["id"]: u for u in read_all("users")}
        lines = ["=" * 72, f"PROJECT BOARD: {board['name']}", "=" * 72,
                 f"Description : {board['description']}", f"Status      : {board['status']}",
                 f"Created     : {board['creation_time']}", f"Ended       : {board['end_time'] or 'Not closed'}",
                 "", f"TASKS ({len(tasks)})", "-" * 72]
        if not tasks:
            lines.append("No tasks have been added to this board.")
        for index, task in enumerate(tasks, start=1):
            assignee = users.get(task["user_id"], {}).get("display_name", "Unknown user")
            lines.append(f"{index}. {task['title']} [{task['status']}]")
            lines.extend([f"   Assigned to: {assignee}", f"   Created: {task['creation_time']}", f"   Description: {task['description']}", ""])
        lines.append("=" * 72)
        out_dir = ROOT / "out"
        out_dir.mkdir(parents=True, exist_ok=True)
        filename = f"board_{board['id']}.txt"
        (out_dir / filename).write_text("\n".join(lines), encoding="utf-8")
        return response({"out_file": filename})
