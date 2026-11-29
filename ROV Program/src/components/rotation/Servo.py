from abc import ABC, abstractmethod

from components.rotation.Motor import Motor

#Represents a generic servo motor
class Servo(ABC):
    _angle:float = 0      #The angle that the servo is curently at
    _minAngle:float = 0   #The minimum angle in degrees
    _maxAngle:float = 180 #The maximum angle in degrees

    def __init__(self):
        self._angle = 0
        

    #Sets the angle of the servo
    def setAngle(self, angle:float) -> None:
        self._angle = self.__boundAngle(angle)

        self._updateAngle()

    #Keeps the angle in the range [minAngle,maxAngle]
    def __boundAngle(self, angle:float) -> float:
        if angle > self._maxAngle:
            angle = self._maxAngle
        elif angle < self._minAngle:
            angle = self._minAngle

        return angle

    #Performs the actual angle update, since servos can have different
    #hardware interfaces
    @abstractmethod
    def _updateAngle(self) -> None:
        pass

    #Gets the angle that the servo is at
    def getAngle(self) -> float:
        return self._angle

    #Sets the minium angle that the servo can move to
    def setMinAngle(self, angle:float) -> None:
        self._minAngle = angle

    #Gets the minium angle that the servo can move to
    def getMinAngle(self) -> float:
        return self._minAngle

    #Sets the maximum angle that the servo can move to
    def setMaxAngle(self, angle:float) -> None:
        self._maxAngle = angle

    #Gets the maxiumum angle that the servo can move to
    def getMaxAngle(self) -> float:
        return self._maxAngle
