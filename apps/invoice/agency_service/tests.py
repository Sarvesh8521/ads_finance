class AgencyServiceSyncError(Exception):
    pass


def test_agency_services_id(agency_services):
    agency_service_names = []
    for index, agency_service in enumerate(agency_services):
        check_data = [agency_service["name"], agency_service["type"] ]
        if check_data in agency_service_names:
            raise AgencyServiceSyncError(f'duplicate agency service. check "id": {agency_service["id"]}')
        agency_service_names.append(check_data)
        if agency_service["id"] != index+1:
            print(agency_service)
            raise AgencyServiceSyncError(f'id is not incremental in agency_services list. '
                                         f'check "id": {agency_service["id"]}')

