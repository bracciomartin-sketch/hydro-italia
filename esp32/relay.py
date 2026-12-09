from machine import Pin, PWM
import asyncio
import time

class HydroRelay(object):
    def __init__(self,PIN):
        self.pin = PIN
        self.relay = Pin(self.pin,Pin.OUT,Pin.PULL_DOWN)
        self.relay.value(1)
        #print("HYDRORELAY PIN STATE:",self.relay.value())
        
        #self.state = False
        print("Init Relay pin:", self.pin)

    def relayOn(self):
        self.relay.value(0)
        self.state = True
        print("Relay",self.relay,"ON.")
    def relayOff(self):
        self.relay.value(1)
        self.state = False
        print("Relay OFF.")
   
    def relayToggle(self):
        # Toggle the relay on and off
        print("Relay toggle")
        self.relay.value(not self.relay.value())
                
    def relayTimer(self,timer): #In seconds 
        self.relayToggle()
        time.sleep(timer)
        self.relayToggle()
        
        
class Ventilator(HydroRelay):
    def __init__(self,PIN,PWM_PIN):
        super().__init__(PIN)
        self.pwm_pin = PWM_PIN
        self.pwm = PWM(self.pwm_pin)
        self.pwm.freq(10000)
    def PWMVentilatorOn(self,value):
        self.relay.value(0)
        # Duty Cycle entre 0 et 1023
        self.pwm.duty(value)
        #print("Set ventilator on")
        
    def PWMVentilatorOff(self):
        self.relay.value(1)
        self.pwm.duty(0)
        
class Vanne(HydroRelay):
    def __init__(self,PIN):
        super().__init__(PIN)
        #print("Init Vanne")
    
   
class LED(HydroRelay):
    def __init__(self,PIN):
        super().__init__(PIN)
        #print("Init LED")
        
class Pompe(HydroRelay):
    def __init__(self,PIN):
        super().__init__(PIN)
        #print("Init Pompe")
"""
 self.pin_led_floor1 = 32
        self.pin_led_floor2 = 5
        self.pin_led_floor3 = 4
        
        self.pin_valve_floor1 = 19
        self.pin_valve_floor2 = 17
        self.pin_valve_floor3 = 0

        self.pin_ventilator_floor1 = 18
        self.pin_ventilator_pwm_floor1 = 26
        self.pin_ventilator_floor2 = 16
        self.pin_ventilator_pwm_floor2 = 27
        self.pin_ventilator_floor3 = 2
        self.pin_ventilator_pwm_floor3 = 14

"""
if __name__ == "__main__":
    pin_led_floor1 = 4
    ledrel = LED(pin_led_floor1)
    
    print(ledrel.relay.value())
    ledrel.relayOn()
    time.sleep(1)
    print(ledrel.relay.value())
    ledrel.relayOff()
    print(ledrel.relay.value())
    
