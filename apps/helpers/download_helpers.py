import os
import asyncio

WAIT_TIMEOUT = 40  # seconds
POLL_INTERVAL = 0.5  # seconds


async def wait_for_file(filepath: str, timeout: int = WAIT_TIMEOUT):
    total_waited = 0
    while total_waited < timeout:
        if os.path.exists(filepath):
            return True
        await asyncio.sleep(POLL_INTERVAL)
        total_waited += POLL_INTERVAL
    return False