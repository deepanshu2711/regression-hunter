#NOTE: this define what every sandbox provider must implement
from abc import ABC, abstractmethod


class Sandbox(ABC):

    @abstractmethod
    def create(self):
        pass

    @abstractmethod
    def clone_repo(self):
        pass

    @abstractmethod
    def checkout(self):
        pass

    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def destroy(self):
        pass
