import sys
import socket
import configparser
from tkinter import *
import os.path
import paramiko
import socket
import time

from ROVConnections.SocketWriter import SocketWriter
from ROVConnections.SocketReader import SocketReader
from ROVConnections.SocketConnection import SocketConnection
from ROVConnections.PubListener import PubListener
from ROVConnections.SubWriter import SubWriter

from ROVMessaging.MessageChannel import *
from ROVMessaging.MessageType import *
from ROVMessaging.Message import *
from ROVMessaging.Subscriber import *
from ROVMessaging.SystemStatus import *

from inputs.KeyboardInput import KeyboardInput
from inputs.ControllerInput import ControllerInput
from loggers.DataLogger import DataLogger
from gui.UI import UI
from pathlib import Path

#Represents the ROV Client program
class ClientApp(Subscriber):
    __window = UI()
    __config = None                                #The config data
    __serverConnection:SocketConnection = None     #The connection to the ROV
    __dataLogger:DataLogger = None                 #The sensor data logger
    __pubListener:PubListener = None               #Listens for messages from the ROV program
    __isRunning:bool = False                       #Whether or not the program is running
    __outgoingMessageChannel:MessageChannel = None #The message channel for sending messages to the ROV program
    __controllerInput:ControllerInput = None       #The xbox controller
    __subWriter:SubWriter = None                   #Sends messages to the ROV

    #The setup used for initializing all of the resources that will be needed
    def __setup(self) -> None:
        #Get the absolute path to the directory containing ROVApp.py
        thisDir = Path(__file__).resolve().parent

        #Checks for which config path to use
        #The default is up one directory for development
        configPath = thisDir.parent / 'config.ini'

        # Checks if the config file was not found. It is in
        # the same folder when packaged as an exe file
        if not os.path.isfile(configPath):
            configPath = thisDir / 'config.ini'

        #Opens the config file
        self.__config = configparser.ConfigParser()
        self.__config.read(configPath)

        # Connection info for connecting to the ROV
        if self.__config.getboolean('ROV_CONNECTION', 'FakeHardware'):
            host = self.__config['ROV_CONNECTION']['FakeHost']
            print("Using Fake Host")
        else:
            host = self.__config['ROV_CONNECTION']['Host']

        port = self.__config.getint('ROV_CONNECTION', 'Port')

        print("PORT: " + str(port) + " Host: " + str(host))
        self.__window.addLog("PORT: " + str(port) + " Host: " + str(host))
        #The connection to the ROV
        #host="192.168.10.100"
        self.__serverConnection = SocketConnection(host=host, port=port)

        self.__window.Window.protocol("WM_DELETE_WINDOW", self.onclosewindow)
        #Attempts to connect to the ROV
        print("Connecting to ROV...")
        try:
            self.__serverConnection.connect()
            print("Successfully Connected to ROV")
        
        #UI testing
        except:
            #os.system('pause')
            
            print("Could not connect to ROV, starting anyway...")
            self.__window.startMainLoop()
            return
            #sys.exit()

        #The sending and receiving message channels
        incomingMessageChannel = MessageChannel()
        self.__outgoingMessageChannel = MessageChannel()

        #Sets up ability to send messages to the ROV
        socketWriter = SocketWriter(self.__serverConnection)
        self.__subWriter = SubWriter(socketWriter)

        #Sets up the abilty to recieve messages from the ROV
        socketReader = SocketReader(self.__serverConnection)
        self.__pubListener = PubListener(socketReader, incomingMessageChannel)


        incomingMessageChannel.subscribe(MessageType.SENSOR_DATA, self.__window)
        incomingMessageChannel.subscribe(MessageType.VISION_DATA, self.__window)

        #The input method that utilizes a keyboard
        keyboardInput = KeyboardInput(self.__outgoingMessageChannel)

        #Sets up the xbox controller
        self.__controllerInput = ControllerInput(self.__outgoingMessageChannel)
        self.__controllerInput.listen()

        #Start listening for messages from the ROV
        self.__pubListener.listen()

        #Sets up the data logger and creates a new log file
        self.__dataLogger = DataLogger()
        self.__dataLogger.openFile(thisDir.parent.parent / 'logs' / 'data' / 'data_log')

        #Sets up the GUI window

        #TODO: Create a frame to show the camera feed and sets it to be the current one

        #Allows the client to send action and system status messages to the ROV
        self.__outgoingMessageChannel.subscribe(MessageType.ACTION, self.__subWriter)
        self.__outgoingMessageChannel.subscribe(MessageType.SYSTEM_STATUS, self.__subWriter)

        #Allows the client to recieve sensor data from the ROV
        incomingMessageChannel.subscribe(MessageType.SENSOR_DATA, self.__dataLogger)

        #Listens for any system status changes from either this program or the ROV
        incomingMessageChannel.subscribe(MessageType.SYSTEM_STATUS, self)


    #Starts the ROV client if it is not already running
    def start(self) -> None:
        if not self.__isRunning:
            self.__isRunning = True

            self.__run()

    #The main loop for the program
    def __run(self) -> None:
        self.__setup()

        # while self.__isRunning:
        self.__window.startMainLoop()

        self.__cleanup()

    def onclosewindow(self):
        self.__window.close()
        self.stop()

    #Tells the ROV client to stop running
    def stop(self) -> None:
        self.__isRunning = False

    #Used to close resources as part of the shutdown process
    def __cleanup(self) -> None:
        #UI testing
        try:
            self.__window.addLog("Shutting down...")

            self.pyrunning = False

            #Stops the xbox controller listener thread
            self.__controllerInput.stop()

            self.__window.addLog("send shutdown mssage")

            #Tells the server that it is shutting down
            message = Message(MessageType.SYSTEM_STATUS, SystemStatus.SHUT_DOWN)
            self.__outgoingMessageChannel.broadcast(message)

            self.__subWriter.stop()

            #Sends EOF to the server, so that its socket reader stops blocking
            self.__serverConnection.shutdown(socket.SHUT_WR)

            #Waits for pub listener to stop blocking (occurs once the server sends EOF
            #by shutting down its side of the socekt)
            self.__pubListener.stop()

            #Finally closes the socket, since the server is disconnected
            self.__serverConnection.close()

            #Closes the data log file
            self.__dataLogger.close()
        except:
            pass
    #Listens for system status updates
    def recieveMessage(self, message:Message) -> None:
        #Checks if the message is a shutdown message
        if (message.getType()     == MessageType.SYSTEM_STATUS and
            message.getContents() == SystemStatus.SHUT_DOWN):

            self.stop()
    
    #starts the python program on the ROV
    def startpipython(self):
        print("SSHing into ROV...")
        self.sshClient = paramiko.SSHClient()
        self.sshClient.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.sshClient.connect(socket.gethostbyname("raspberrypi"),port=22,username="pi",password="Mine21")
        self.session = self.sshClient.invoke_shell()
        self.session.send("cd Programs/ROV/src ; python3 ROVLauncher.py ; bash\n")
        #stdin,stdout,stderr = self.sshClient.exec_command('cd Programs/ROV/src ; python3 ROVLauncher.py')
        #for line in stdout.read().splitlines():
        #    print(line.decode())
        #for line in stderr.read().splitlines():
        #    print(line)
        print("Successfully started python on ROV")
    
    #closes the python program on the ROV
    def closepipython(self):
        self.session.send("sudo shutdown -h now")
        self.sshClient.close()
        print("Successfully shut down python on ROV")

        
