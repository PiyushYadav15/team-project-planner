# Team Project Planner API

A small Django-backed API for managing users, teams, project boards, and tasks. The supplied `UserBase`, `TeamBase`, and `ProjectBoardBase` interfaces are implemented by `UserService`, `TeamService`, and `ProjectBoardService`.

## Design choices

- **JSON file persistence:** the brief explicitly asks for local file storage in `db/`, so each collection is stored as a JSON list. Writes use a temporary file and atomic replacement to reduce the chance of partially written data.
- **Service classes:** validation and use-case logic live in concrete classes extending the supplied base classes. Django views provide a thin HTTP layer.
- **IDs:** IDs are simple numeric strings, generated uniquely within each collection. This is readable for a small assessment and can be replaced with UUIDs if desired.
- **Timestamps:** timestamps are generated in UTC ISO-8601 format when the caller does not supply a creation time.
- **Errors:** invalid JSON, missing fields, unknown IDs, and violated constraints raise `ValueError` from service methods; the Django layer returns HTTP 400 with an error message.
- **Assumption for tasks:** the provided `add_task` example does not include `board_id`, although the API must know which board owns the task. This implementation requires `board_id` in the request. It also requires the assignee to be a member of that board's team.
- **Team membership:** the team admin is automatically a member and cannot be removed until another admin is assigned.

## Requirements

Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

The app creates JSON data files under `db/` when first used. Exported board reports are written under `out/`.

## API usage

All endpoints use JSON request bodies (except the two list-all endpoints). Generic route pattern:

`POST /api/<module>/<method>/`

Examples:

- `POST /api/users/create_user/` body: `{"name":"piyush","display_name":"Piyush Yadav"}`
- `GET /api/users/list_users/`
- `POST /api/teams/create_team/` body: `{"name":"Team A","description":"First team","admin":"1"}`
- `POST /api/boards/create_board/` body: `{"name":"Sprint Board","description":"Tasks for sprint 1","team_id":"1"}`
- `POST /api/boards/add_task/` body: `{"board_id":"1","title":"Build API","description":"Implement endpoints","user_id":"1"}`

Available methods are the public methods defined in the three base classes. Call `list_users` and `list_teams` without a body. Other methods take JSON objects matching their base-class docstrings.

## Submission notes

The `db/` directory is intentionally empty in the submission. Runtime data is generated locally and should not be included in the final ZIP. The `out/` folder is for generated board exports.
