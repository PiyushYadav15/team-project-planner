import json
from user_base import UserBase
from storage import read_all, write_all, new_id
from common import parse_request, response, now, required, bounded_text, find_by_id


class UserService(UserBase):
    def create_user(self, request: str) -> str:
        data = parse_request(request)
        name = bounded_text(data, "name", 64)
        display_name = bounded_text(data, "display_name", 64)
        users = read_all("users")
        if any(u["name"].casefold() == name.casefold() for u in users):
            raise ValueError("user name must be unique")
        identifier = new_id(users)
        users.append({"id": identifier, "name": name, "display_name": display_name, "creation_time": now()})
        write_all("users", users)
        return response({"id": identifier})

    def list_users(self) -> str:
        return response([{k: u[k] for k in ("name", "display_name", "creation_time")} for u in read_all("users")])

    def describe_user(self, request: str) -> str:
        data = parse_request(request)
        user = find_by_id(read_all("users"), required(data, "id"), "user")
        return response({"name": user["name"], "description": user["display_name"], "creation_time": user["creation_time"]})

    def update_user(self, request: str) -> str:
        data = parse_request(request)
        users = read_all("users")
        user = find_by_id(users, required(data, "id"), "user")
        changes = data.get("user")
        if not isinstance(changes, dict):
            raise ValueError("'user' must be an object")
        if "name" in changes and changes["name"] != user["name"]:
            raise ValueError("user name cannot be updated")
        if "display_name" in changes:
            user["display_name"] = bounded_text(changes, "display_name", 128)
        write_all("users", users)
        return response({})

    def get_user_teams(self, request: str) -> str:
        data = parse_request(request)
        user_id = str(required(data, "id"))
        find_by_id(read_all("users"), user_id, "user")
        teams = read_all("teams")
        return response([{"name": t["name"], "description": t["description"], "creation_time": t["creation_time"]}
                         for t in teams if user_id == str(t["admin"]) or user_id in t.get("users", [])])
