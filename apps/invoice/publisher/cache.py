import json
from server.redis_connections import redis_client


AGENCY_ESTIMATE_KEY = "agency_services:estimate"
AGENCY_RO_KEY = "agency_services:ro"


async def set_agency_services_cache(estimate_data: list[dict], ro_data: list[dict]):
    await redis_client.set(AGENCY_ESTIMATE_KEY, json.dumps(estimate_data))
    await redis_client.set(AGENCY_RO_KEY, json.dumps(ro_data))