from signals.PinMode import PinMode
from signals.PWMSignal import PWMSignal

from components.rotation.Servo import Servo
from components.controllers.Controller import Controller

class MG996RServo(Servo):
    #TODO: Find the PWM pulse values for __MAX_ROTATION and __MIN_ROTATION and put them in below:
    __MAX_ROTATION:int = 2000       #The PWM pulse width of the maximum rotation
    __MIN_ROTATION:int = 1000       #The PWM pulse width of the minimum rotation
    __pwmSignal:PWMSignal = None    #The PWM signal used to control the servo

    #Creates the servo
    def __init__(self, controller:Controller, pinNum:int):
        super().__init__()

        self.__pwmSignal = PWMSignal(controller, pinNum, PinMode.PIN_OUT)
        self._updateAngle()
        
    #Performs the angle update using the PWM interface
    def _updateAngle(self) -> None:
        angle = self._angle

        #Update the angle
        pulseWidth = self.__convertAngleToPulseWidth(angle)
        self.__pwmSignal.setPulseWidth(pulseWidth)

    def __convertAngleToPulseWidth(self, angle:int) -> int:
        pulseWidth = self.__MIN_ROTATION + angle * (self.__MAX_ROTATION - self.__MIN_ROTATION)/self._maxAngle

        return pulseWidth