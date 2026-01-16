import re
from fastapi import Request, HTTPException, Depends
from typing import List, Union
from apps.user.admin.permission.route_permissions_lookup import ROUTE_PERMISSIONS_LOOKUP


def normalize_path(path: str) -> str:
    return re.sub(r"{[^/]+}", "{param}", path.strip("/"))


class PermissionCheck:
    async def __call__(self, request: Request):
        route_pattern = normalize_path(request.scope["route"].path)
        lookup = request.app.state.route_permissions_lookup
        permissions = lookup.get(route_pattern)

        if not permissions:
            raise HTTPException(status_code=403, detail="Permission Denied")
        if isinstance(permissions, str):
            permissions = [permissions]

        user = request.state.user
        user_permissions = user["permissions"]
        for perm in permissions:
            if isinstance(perm, str):
                if perm not in user_permissions:
                    raise HTTPException(status_code=403, detail="Permission denied")
            if isinstance(perm, List):
                if not any(p in user_permissions for p in perm):
                    raise HTTPException(status_code=403, detail="Permission denied")

