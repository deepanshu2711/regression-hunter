from abc import ABC, abstractmethod


class ApplicationRunner(ABC):

    @abstractmethod
    def start(self) -> bool:
        pass

    @abstractmethod
    def stop(self):
        pass

    @abstractmethod
    def health_check(self):
        pass
