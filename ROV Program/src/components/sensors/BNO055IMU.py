try:
    from adafruit_blinka.microcontroller.generic_linux.i2c import I2C
except ImportError:
    from pc_wrappers.simulator_adafruit_blinka import I2C

try:
    import board
except ImportError:
    print("[BNO055IMU] Simulator board active")
    import pc_wrappers.simulator_board as board

try:    
    import busio
except ImportError:
    print("[BNO055IMU] Simulator busio active")
    import pc_wrappers.simulator_busio as busio

try:
    import adafruit_bno055
except ImportError:
    print("[BNO055IMU] Simulator adafruit_bno055 active")
    import pc_wrappers.simulator_adafruit_bno055 as adafruit_bno055

from components.sensors.IMUData import IMUData
from components.sensors.IMU import IMU

#Represents the BNO055 IMU sensor from Adafruit
#url:https://www.adafruit.com/product/2472
class BNO055IMU(IMU):
    __sensor = None #The IMU sensor

    def __init__(self):
        print("[BNO055IMU] INITIALIZING IMU SENSOR")
        #Attempts to connect to the IMU: modified 11/11/23
        try:

            # You cannot override the gpio pins for SDA and SCL like this. Use the defaults
            # The defaults are physical pins 3 (SDA) and 5 (SCL)
            #board.SDA = 0
            #board.SCL = 1
            i2c = busio.I2C(board.SCL,board.SDA)

            print("[BNO055IMU] SCANNING FOR I2C ID's WOAH")
            theMap = map(str, i2c.scan())
            print("[BNO055IMU] DONE SCANNING FOR I2C ID's WOAH")

            #DEBUGGING: Test for what devices are registering on the I2C bus
            # REMOVE WHEN NOT NEEDED
            print(f"[BNO055IMU] I2C Device ID's found: {', '.join(theMap)}")
            
            #i2c = board.I2C()
            #^ formally I2C(0, mode=I2C.MASTER, baudrate=1000000), but this doesn't work since
            #the libraries got updated
            self.__sensor = adafruit_bno055.BNO055_I2C(i2c)
            self._isConnected = True
        except ValueError:
            self._isConnected = False
            print("[BNO055IMU] ValueError: Failed to Detect IMU sensor")       
        except OSError:
            self._isConnected = False
            print("[BNO055IMU] OSError: Failed to Detect IMU sensor")
        except RuntimeError:
            self._isConnected = False
            print("[BNO055IMU] RuntimeError: Failed to Detect IMU sensor")
           

    #Gets all of the data from the IMU sensor
    def getSensorData(self) -> IMUData:
        #Skips data collection if the sensor is not connected
        if not self._isConnected:
            return None

        acc = self.__sensor.acceleration
        magentic = self.__sensor.magnetic
        gyro = self.__sensor.gyro
        linAcc = self.__sensor.linear_acceleration
        gravAcc = self.__sensor.gravity
        euler = self.__sensor.euler
        quaternion = self.__sensor.quaternion

        #All of the IMU data
        data = {
            "acc_x": acc[0],
            "acc_y": acc[1],
            "acc_z": acc[2],
            "magentic_x": magentic[0],
            "magentic_y": magentic[1],
            "magentic_z": magentic[2],
            "gyro_x": gyro[0],
            "gyro_y": gyro[1],
            "gyro_z": gyro[2],
            "linAcc_x": linAcc[0],
            "linAcc_y": linAcc[1],
            "linAcc_z": linAcc[2],
            "gravAcc_x": gravAcc[0],
            "gravAcc_y": gravAcc[1],
            "gravAcc_z": gravAcc[2],
            "heading": euler[0],
            "roll": euler[1],
            "pitch": euler[2],
            "quaternion_x": quaternion[0],
            "quaternion_y": quaternion[1],
            "quaternion_z": quaternion[2],
            "quaternion_z": quaternion[3],
        };

        return IMUData(data)

    #Gets the temperature of the IMU sensor
    def getTemperature(self) -> float:
        return self.__sensor.temperature()
