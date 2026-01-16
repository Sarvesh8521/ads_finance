class RoleSyncError(Exception):
    pass


def test_roles_id(roles):
    role_names = []
    for index, role in enumerate(roles):
        if role["name"] in role_names:
            raise RoleSyncError(f'duplicate permission. check "id": {role["id"]}')
        role_names.append(role["name"])
        if role["id"] != index+1:
            print(role)
            raise RoleSyncError(f'id is not incremental in roles list. check "id": {role["id"]}')

