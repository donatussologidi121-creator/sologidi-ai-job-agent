from abc import ABC, abstractmethod


class JobSourceAdapter(ABC):
    name: str

    @abstractmethod
    async def search(self, query: str, country: str) -> list[dict]:
        raise NotImplementedError
