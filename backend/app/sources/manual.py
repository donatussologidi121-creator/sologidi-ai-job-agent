from app.sources.base import JobSourceAdapter


class ManualSource(JobSourceAdapter):
    name = "manual"

    async def search(self, query: str, country: str) -> list[dict]:
        return []
