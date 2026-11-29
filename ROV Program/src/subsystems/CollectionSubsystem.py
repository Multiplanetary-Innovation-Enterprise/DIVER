from subsystems.Subsystem import Subsystem

from components.rotation.MG996RServo import *
from components.controllers.Controller import Controller

#Represents the subsystem for collecting water samples
class CollectionSubsystem(Subsystem):
    __left_servo:Servo = None   #The servo for the left sample collector
    __right_servo:Servo = None #The servo for the right sample collector

    def __init__(self, controller:Controller, config):
        super().__init__(controller, config)

        #Gets the GPIO pins for the servos
        leftServoPin = int(config['Collection']['LeftServoPin'])
        rightServoPin = int(config['Collection']['RightServoPin'])

        #Creates 2 servos, 1 for the left water sample collector and 1 for the right water sample collector
        self.__left_servo = MG996RServo(controller, leftServoPin)
        self.__right_servo = MG996RServo(controller, rightServoPin)

    #Sets the angle of the left servo
    def setLeftAngle(self, angle:float) -> None:
        self.__left_servo.setAngle(angle)

    #Sets the angle of the left servo
    def setRightAngle(self, angle:float) -> None:
        self.__right_servo.setAngle(angle)

    #Sets the angle for both the left and right servos
    def setBothAngle(self, angle:float) -> None:
        self.setLeftAngle(angle)
        self.setRightAngle(angle)

    #Gets the current angle of the left servo
    def getLeftAngle(self) -> int:
        return self.__left_servo.getAngle(None)

    #Gets the current angle of the left servo
    def getRightAngle(self) -> int:
        return self.__right_servo.getAngle(None)

    #Gets the servo on the right water collector
    def getRightServo(self) -> Servo:
        return self.__right_servo

    #Gets the servo on the left water collector
    def getLeftServo(self) -> Servo:
        return self.__left_servo

    def shutdown(self) -> None:
        pass