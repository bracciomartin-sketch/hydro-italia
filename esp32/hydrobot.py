import ujson
import dht
import ds18x20
from machine import SoftI2C, Pin
from relay import Ventilator,Vanne,LED,Pompe
from ds1307 import DS1307
import onewire
class Microgreens():
    def __init__(self):
        
        
        self.espstate = "off" # Peut etre "off" si juste allumé ou "connected" si conencté a l'API

        self.hydromethode = None
        self.espid = None
        self.userid = None
        
        self.initSensorsPins()
        self.initRelaysPins()
        self.initExtra()
        floornames = ["1","2","3"]
        self.initFloors(floornames)
        
    def initSensorsPins(self):
        #Sensors
        self.pin_DHT = 33
        self.pin_DS18 = 25
        self.pin_TDS = 34
        self.pin_pH = 39
        
        self.dhtSensor = dht.DHT11(Pin(self.pin_DHT))
        self.ds18Sensor = ds18x20.DS18X20(onewire.OneWire(Pin(self.pin_DS18)))       
    def initRelaysPins(self):
         ### RELAIS for FLOORS ###
        self.pin_led_floor1 = 32
        self.pin_valve_floor1 = 19
        self.pin_ventilator_floor1 = 18
        self.pin_ventilator_pwm_floor1 = 26
        
        self.pin_led_floor2 = 5
        self.pin_valve_floor2 = 17
        self.pin_ventilator_floor2 = 16
        self.pin_ventilator_pwm_floor2 = 27
        
        self.pin_led_floor3 = 4 
        self.pin_valve_floor3 = 0    
        self.pin_ventilator_floor3 = 2
        self.pin_ventilator_pwm_floor3 = 14
        
        ### RELAIS for ALL ### 
        self.pin_pompe_all = 15
        self.pompe_all = Pompe(self.pin_pompe_all)
    def initExtra(self):
        self.SCL = 22
        self.SDA = 21
        I2C_ADDR = 0x68 
        i2c = SoftI2C(scl=Pin(self.SCL), sda=Pin(self.SDA), freq=100000)
        self.ds13 = DS1307(i2c)
        print(f"Time now {self.ds13.datetime()}")
        
    def initFloors(self,floornames):
        floor1 = FloorMicrogreens(floornames[0], self.pin_valve_floor1, self.pin_ventilator_floor1, self.pin_led_floor1, self.pin_ventilator_pwm_floor1)
        floor2 = FloorMicrogreens(floornames[1], self.pin_valve_floor2 ,self.pin_ventilator_floor2 ,self.pin_led_floor2 ,self.pin_ventilator_pwm_floor2)
        floor3 = FloorMicrogreens(floornames[2], self.pin_valve_floor3 ,self.pin_ventilator_floor3 ,self.pin_led_floor3 ,self.pin_ventilator_pwm_floor3)
        self.floors = [floor1,floor2,floor3]
        #floor1.valvehours = [17,20]
        #floor1.valveminutes = [53,0]
        #floor1.valvetimes = 1 #minutes
        #floor2.valvehours = [17,20]
        #floor2.valveminutes = [53,0]
        #floor2.valvetimes = 3 #minutes
        

    
    def getSensorData(self):
        #Fonction ou on va faire une requete aux capteurs pour obtenir leurs données.
        dictdata = {"airt": 35.5,"airhumi":32.5,"watert":23.2,"ph":6.5,"ec":1.2,"tds":1200}
        
        return(dictdata)
    
    def runFloorCycles(self):
        now = self.ds13.datetime()
        for floor in self.floors:
            if floor.floorstate == "ready":
                floor.verifyStart(now)
                
            elif floor.floorstate == "running":
                floor.verifyEndCycle(now)
            elif floor.floorstate == "pause":
                pass
            elif floor.floorstate == "off":
                pass
    
class FloorMicrogreens():
    def __init__(self,name,pin_valve,pin_ventilator,pin_led,pin_pwm):
        self.name = name
        self.pin_valve = pin_valve
        self.pin_ventilator = pin_ventilator
        self.pin_led = pin_led
        self.pin_pwm = pin_pwm
        self.plantdata = {}
        self.cyclesnames = ["seedling","vegetative", "flowering", "fruiting"] 
        
        self.initFloorRelays()
        #self.plantname
        #self.cyclestart
        #self.starttime
        #self.endcycle
        #self.endtotalcycles
        self.floorstate = "off" # Peut etre "off" quand il n'y a pas encore de plante
                                # Peut etre "ready" si on a déjà les données de la plante
                                #		mais qu'il n'est pas encore temps de commencer
                                # Peut etre "running" si le cycle de la plante tourne
                                # Peut etre "pause" si je cycle tournait et a été mis en pause
        
    def initFloorRelays(self):
        print("INIT FLOOR RELAYS")
        self.relayvalve=Vanne(self.pin_valve)
        self.relayventilator=Ventilator(self.pin_ventilator,self.pin_pwm)
        self.relays = {}
        self.relayled=LED(self.pin_led)
        self.relays["led"] = self.relayled
        self.relays["ventilator"] = self.relayventilator
        self.relays["electro"] = self.relayvalve
    
    def initFloorCycle(self,now):
        #Calculer quand
        self.verifyStart(now)
        self.floorstate = "ready"
    def verifyStart(self,now):
        print("NOW: ",now)
        print("START: ",self.starttime)
        """print("Verify test")
        print(now)
        print(type(now))
        print(type(now[0]))
        
        print(self.starttime)
        print(type(self.starttime))
        
        print(self.endcycle)
        print(type(self.endcycle))"""
        
        nowyear = now[0]
        nowmonth = now[1]
        nowday = now[2]
        nowhour = now[4]
        nowminute = now[5]

        startcycleyear = int(self.starttime[0:4])
        startcyclemonth = int(self.starttime[5:7])
        startcycleday = int(self.starttime[8:10])
        startcyclehour = int(self.starttime[11:13])
        startcycleminute = int(self.starttime[14:16])
        """print("startcycleyear",startcycleyear)
        print("startcyclemonth",startcyclemonth)
        print("startcycleday",startcycleday)
        print("startcyclehour",startcyclehour)
        print("startcycleminute",startcycleminute)"""
        
        if (nowyear == startcycleyear) and (nowmonth == startcyclemonth) and (nowday == startcycleday) and (nowhour == startcyclehour) and (nowminute == startcycleminute):
            print("Its the good time")
            self.floorstate = "running"
        else:
            print("Pas encore le temps de commencer")
        
    def verifyEndCycle(self,now):
        print("NOW: ",now)
        print("END CYCLE: ",self.endcycle)
        nowyear = now[0]
        nowmonth = now[1]
        nowday = now[2]
        nowhour = now[4]
        nowminute = now[5]
        
        """print("END CYCLE")
        print(self.endcycle)
        print(type(self.endcycle))
        print(self.endcycle[0])
        """
        endcycleyear = int(self.endcycle[0:4])
        endcyclemonth = int(self.endcycle[5:7])
        endcycleday = int(self.endcycle[8:10])
        endcyclehour = int(self.endcycle[11:13])
        endcycleminute= int(self.endcycle[14:16])
        
        """print("endcycleyear",endcycleyear)
        print("endcyclemonth",endcyclemonth)
        print("endcycleday",endcycleday)
        print("endcyclehour",endcyclehour)
        print("endcycleminute",endcycleminute)"""
        if (nowyear == endcycleyear) and (nowmonth == endcyclemonth) and (nowday == endcycleday) and (nowhour == endcyclehour) and (nowminute == endcyclehour):
            print("END OF CYCLE NOW")
            if (self.cyclesnames.index(self.cyclestart) + 1) == len(self.cyclesnames):
                print("On est a la fin du cycle")
            else:
                self.changeNextCycle(now)
    def changeNextCycle(self,now):
        position = self.cyclesnames.index(self.cyclestart)
        print("Position",position)
        nowyear = now[0]
        nowmonth = now[1]
        nowday = now[2]
        nowhour = now[4]
        nowminute = now[5]
        
        extradays = self.plantdata[self.cyclesnames[position+1]]["cycle_time"]
        print("EXRA DEAUS",extradays)
        print(self.cyclesnames[position+1])
        #New self.endcycle
        endday = nowday + extradays
        endmonth = nowmonth
        endyear = nowyear
        val = True
        while(val):
            if (endday > 31) and (endmonth in [1,3,5,7,8,10,12]):
                endmonth = endmonth + 1
                endday = endday - 31
            elif (endday > 30) and (endmonth in [4,6,9,11]):
                endmonth = endmonth + 1
                endday = endday - 30
            elif (endday > 28) and (endmonth in [2]):
                endmonth = endmonth + 1
                endday = endday - 28
            else:
                endmonth = endmonth
                val = False
            if (endmonth > 12 ):
                endmonth = 1
                endyear = endyear + 1
            else:
                endyear = endyear
        self.end_time = [endyear,endmonth,endday,nowhour,nowminute]
        print("new end time", self.end_time)
        self.endcycle = f"{self.end_time[0]}-{self.end_time[1]:02}-{self.end_time[2]:02} {self.end_time[3]:02}:{self.end_time[4]:02}:00"
        print('new new end cycle',self.endcycle)
        self.cyclestart = self.cyclesnames[position+1]
        
    def resetHydroCycle(self):
        self.plantdata = {}
        self.floorstate = "off"
        
        
        
if __name__ == "__main__":
    micro = Microgreens()
    micro.floor1