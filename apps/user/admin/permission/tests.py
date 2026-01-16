from fastapi import FastAPI
from fastapi.routing import APIRoute
import json
from pathlib import Path
from os import makedirs
import logging
from apps.user.admin.permission.services import PermissionCheck, normalize_path
from server.settings import DOCKER_MODE


makedirs("apps/user/admin/permission/sync/", exist_ok=True)
PERMISSIONS_FILE = "apps/user/admin/permission/sync/permissions.json"
logger = logging.getLogger("uvicorn")


class PermissionSyncError(Exception):
    pass


def test_permissions_id(permissions):
    code_names = []
    test_passed = True
    for index, perm in enumerate(permissions):
        if perm["code_name"] == "create_record":
            print("# Records")
        if perm["code_name"] == "create_user":
            print("# admin_rights - User, Advertiser, Publisher")
        i = index + 1
        print( '{'+ f'"id": {i}, "code_name": "{perm["code_name"]}", "description": "{perm["description"]}"'+ '},')
        try:
            if perm["code_name"] in code_names:
                raise PermissionSyncError(f'duplicate permission. check "id": {perm["id"]}')
            code_names.append(perm["code_name"])
            if ',' in perm["code_name"]:
                raise PermissionSyncError(f'comma not allowed in code_name. check "id": {perm["id"]}')
            if perm["id"] != index+1:
                raise PermissionSyncError(f'id is not incremental in permissions list. check "id": {perm["id"]}')
        except PermissionSyncError:
            test_passed = False
    if test_passed:
        print('Termission Test Passed')
    else:
        raise PermissionSyncError


def test_permissions_sync(permissions, check_sync_file=True):
    if Path(PERMISSIONS_FILE).exists() and check_sync_file:
        with open(PERMISSIONS_FILE, "r") as file:
            from_json = json.load(file)
        if len(from_json) > len(permissions):
            raise PermissionSyncError("length mismatch between sync-file and py-file")
        for i in range(len(from_json)):
            if from_json[i]['code_name'] != permissions[i]['code_name']:
                raise PermissionSyncError("Permission code_name has been modified from "
                                          f"'{from_json[i]['code_name']}' to '{permissions[i]['code_name']}'.")

        if not DOCKER_MODE and len(permissions) > len(from_json):
            with open(PERMISSIONS_FILE, "w") as file:
                json.dump(permissions, file, indent=4)
    else:
        with open(PERMISSIONS_FILE, "w") as file:
            json.dump(permissions, file, indent=4)
        print(f"Created {PERMISSIONS_FILE} from permissions.py.")


class PermissionLookUpError(Exception):
    pass


def test_route_permissions_lookup(normalized_lookup, app: FastAPI):
    missing_permissions = []
    for route in app.routes:
        if isinstance(route, APIRoute):
            route_path = normalize_path(route.path)
            # has_permission_dep = any(dep.dependency == permission_required for dep in route.dependencies)
            has_permission_dep = any(isinstance(dep.dependency, PermissionCheck) for dep in route.dependencies)
            if has_permission_dep and route_path not in normalized_lookup:
                missing_permissions.append(route.path)

    if missing_permissions:
        logger.error("Missing permissions in ROUTE_PERMISSIONS_LOOKUP for routes:")
        for path in missing_permissions:
            logger.error(f"  - {path}")
        raise PermissionLookUpError("Startup Failed: Some permission-protected routes are not in "
                                    "ROUTE_PERMISSIONS_LOOKUP")
    logger.info("All permission-protected routes validated successfully.")
