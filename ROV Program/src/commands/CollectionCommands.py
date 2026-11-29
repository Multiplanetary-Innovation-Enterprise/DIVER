from commands.Command import Command
from subsystems.CollectionSubsystem import CollectionSubsystem

class CollectionCommand(Command):
    __collSystem:CollectionSubsystem = None #The ROV's water sample collection system

    def __init__(self, collSystem:CollectionSubsystem):
        self.__collSystem = collSystem

    #Whether or not the command can be repeated back to back
    def isRepeatable(self) -> bool:
        return False

#The command for opening the left sample
class OpenLeftSampleCommand(CollectionCommand):
    def execute(self) -> None:
        self.__collSystem.setLeftAngle(135.0)

    @staticmethod
    def getActionCode() -> int:
        return 19


#The command for opening the right sample
class OpenRightSampleCommand(CollectionCommand):
    def execute(self) -> None:
        self.__collSystem.setRightAngle(135.0)

    @staticmethod
    def getActionCode() -> int:
        return 20

#The command for closing the left sample
class CloseLeftSampleCommand(CollectionCommand):
    def execute(self) -> None:
        self.__collSystem.setLeftAngle(45.0)

    @staticmethod
    def getActionCode() -> int:
        return 21

#The command for closing the right sample
class CloseRightSampleCommand(CollectionCommand):
    def execute(self) -> None:
        self.__collSystem.setRightAngle(45.0)

    @staticmethod
    def getActionCode() -> int:
        return 22