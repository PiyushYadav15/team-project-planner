from team_base import TeamBase
from storage import read_all, write_all, new_id
from common import parse_request, response, now, required, bounded_text, find_by_id


class TeamService(TeamBase):
    def create_team(self, request: str) -> str:
        data = parse_request(request)
        name = bounded_text(data, "name", 64)
        description = bounded_text(data, "description", 128)
        admin = str(required(data, "admin"))
        find_by_id(read_all("users"), admin, "user")
        teams = read_all("teams")
        if any(t["name"].casefold() == name.casefold() for t in teams):
            raise ValueError("team name must be unique")
        identifier = new_id(teams)
        teams.append({"id": identifier, "name": name, "description": description, "admin": admin,
                      "creation_time": now(), "users": [admin]})
        write_all("teams", teams)
        return response({"id": identifier})

    def list_teams(self) -> str:
        return response([{k: t[k] for k in ("name", "description", "creation_time", "admin")} for t in read_all("teams")])

    def describe_team(self, request: str) -> str:
        data = parse_request(request)
        team = find_by_id(read_all("teams"), required(data, "id"), "team")
        return response({k: team[k] for k in ("name", "description", "creation_time", "admin")})

    def update_team(self, request: str) -> str:
        data = parse_request(request)
        teams = read_all("teams")
        team = find_by_id(teams, required(data, "id"), "team")
        changes = data.get("team")
        if not isinstance(changes, dict):
            raise ValueError("'team' must be an object")
        name = bounded_text(changes, "name", 64) if "name" in changes else team["name"]
        description = bounded_text(changes, "description", 128) if "description" in changes else team["description"]
        admin = str(changes["admin"]) if "admin" in changes else team["admin"]
        if any(t["id"] != team["id"] and t["name"].casefold() == name.casefold() for t in teams):
            raise ValueError("team name must be unique")
        find_by_id(read_all("users"), admin, "user")
        team.update({"name": name, "description": description, "admin": admin})
        if admin not in team["users"]:
            team["users"].append(admin)
        write_all("teams", teams)
        return response({})

    def add_users_to_team(self, request: str):
        data = parse_request(request)
        teams = read_all("teams")
        team = find_by_id(teams, required(data, "id"), "team")
        users = data.get("users")
        if not isinstance(users, list) or len(users) > 50:
            raise ValueError("'users' must be a list containing at most 50 user ids")
        all_users = read_all("users")
        for user_id in users:
            find_by_id(all_users, user_id, "user")
        combined = list(dict.fromkeys(team["users"] + [str(uid) for uid in users]))
        if len(combined) > 50:
            raise ValueError("a team cannot contain more than 50 users")
        team["users"] = combined
        write_all("teams", teams)
        return response({})

    def remove_users_from_team(self, request: str):
        data = parse_request(request)
        teams = read_all("teams")
        team = find_by_id(teams, required(data, "id"), "team")
        users = data.get("users")
        if not isinstance(users, list) or len(users) > 50:
            raise ValueError("'users' must be a list containing at most 50 user ids")
        remove_ids = {str(uid) for uid in users}
        if team["admin"] in remove_ids:
            raise ValueError("the team admin cannot be removed; assign another admin first")
        team["users"] = [uid for uid in team["users"] if uid not in remove_ids]
        write_all("teams", teams)
        return response({})

    def list_team_users(self, request: str):
        data = parse_request(request)
        team = find_by_id(read_all("teams"), required(data, "id"), "team")
        all_users = read_all("users")
        result = []
        for user_id in team["users"]:
            user = find_by_id(all_users, user_id, "user")
            result.append({"id": user["id"], "name": user["name"], "display_name": user["display_name"]})
        return response(result)
