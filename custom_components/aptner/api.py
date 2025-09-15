import aiohttp
import asyncio
from datetime import datetime, timedelta

class AptnerAPI:
    def __init__(self, session: aiohttp.ClientSession, base_url: str, login: dict):
        self._session = session
        self._base_url = base_url
        self._headers = { "Content-Type": "application/json" }
        self._login = login
        self._auth_running = False
        self._auth_cond = asyncio.Condition()

    async def _auth(self):
        async with self._auth_cond:
            if self._auth_running:
                await self._auth_cond.wait()
                return
            self._auth_running = True
        try:
            self._headers.pop("Authorization", None)
            async with self._session.post(
                f"{self._base_url}/auth/token", json=self._login
            ) as resp:
                resp.raise_for_status()
                data = await resp.json()
                self._headers["Authorization"] = f"Bearer {data['accessToken']}"
        finally:
            async with self._auth_cond:
                self._auth_running = False
                self._auth_cond.notify_all()

    async def request(self, method: str, url: str, data: dict = None):
        kwargs = { "headers": self._headers }
        if method in ("POST", "PUT") and data:
            kwargs["json"] = data
        async with self._session.request(method, f"{self._base_url}{url}", **kwargs) as resp:
            if resp.status == 401 and url != "/auth/token":
                await self._auth()
                return await self.request(method, url, data)
            resp.raise_for_status()
            try:
                return await resp.json()
            except:
                return None
