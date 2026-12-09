# main.py -- put your code here!

from umqtt.simple import MQTTClient
from hydrobot import Microgreens
import time 
import network
import ujson

import socket
import ure


# Wi-Fi credentials and MQTT settings live in config.py, which is NOT committed.
# Copy config.example.py to config.py and fill in your own values.
from config import WIFI_SSID, WIFI_PASSWORD, ESP_NAME, BROKER_ADDR, BROKER_PORT, KEEP_ALIVE

WIFI_TIMEOUT = 60
ESP_STATE = "OFF"



def connect_wifi(ssid, password):
    sta_if = network.WLAN(network.STA_IF)
    sta_if.active(True)
    sta_if.disconnect()
    time.sleep(0.5)
    for attempt in range(10):
        print(f"Connecting to Wi-Fi (attempt {attempt + 1})")
        sta_if.connect(ssid, password)
        for i in range(20):
            if sta_if.isconnected():
                print("Connected to Wi-Fi!")
                return sta_if
            time.sleep(1)

    print("Failed to connect to Wi-Fi after 10 attempts.")
    return None
def connect_mqtt(ESP_NAME,BROKER_ADDR,BROKER_PORT,KEEP_ALIVE):
    mqttbufclient = MQTTClient(client_id=ESP_NAME,server=BROKER_ADDR,port=BROKER_PORT,keepalive = KEEP_ALIVE)
    mqttbufclient.set_callback(onMessage)
    mqttbufclient.connect()
    return(mqttbufclient)
#*** MQTT part
def onMessage(topic,message):
    print(f"Received message on topic {topic}: {message.decode('utf-8')}")
    
    topicstr = topic.decode('utf-8')
    topicsteps = topicstr.split("/")   
    msgstr = message.decode('utf-8')
    data = ujson.loads(message)
    
    if hydroclient.espstate == "off":
        #ESP_NAME/command/connection "action":"new"
        #ESP_NAME/command/connection "action":"init"
        if topicsteps[0] == ESP_NAME:
            if topicsteps[1] == "command":
                if topicsteps[2] == "connection":
                    if data["action"] == "new":
                        hydroclient.hydromethode = data["hydromethode"]
                        hydroclient.espid = data["espid"]
                        hydroclient.userid = data["userid"]                      
                        #Il faut envoyer ACK
                        dictdata = {"action":"new","message": "OK"}
                        jsondata = ujson.dumps(dictdata)
                        mqttclient.publish(ESP_NAME + "/response/connection",jsondata)
                    elif data["action"] == "init":
                        if data["message"] == "OK":
                            subscribeStandBy()                          
                            dictdata = {"action":"init","message": "OK"}  
                            jsondata = ujson.dumps(dictdata)
                            mqttclient.publish(ESP_NAME + "/response/connection",jsondata)
                            
    elif hydroclient.espstate == "connected":
        #ESP_NAME/command/system "action":"start"
        #ESP_NAME/command/system "action":"reset"
        #ESP_NAME/command/system "action":"disconnect"
        #ESP_NAME/command/relay "action":"toggle"
        #ESP_NAME/command/relay "action":"on"
        #ESP_NAME/command/relay "action":"off"
        if topicsteps[0] == ESP_NAME:
            if topicsteps[1] == "command":
                if topicsteps[2] == "system":
                    if data["floorlevel"] in ["1","2","3"]:
                        floor = hydroclient.floors[int(data["floorlevel"])-1]
                        if data["action"] == "plant":                                                        
                              
                                floor.plantname = data["plant"]                            
                                floor.cyclestart = data["cyclestart"]
                                floor.plantdata = data["plantdata"] #Est également un dict
                                floor.starttime = data["starttime"]
                                floor.endcycle = data["endcycle"]
                                floor.endtotalcycles = data["endtotalcycles"]
                                floor.floorstate = "ready"
                                print("Got the data")                              
                        elif data["action"] == "start":
                            print("TIME TO START THE MACHINE")
                            pass
                        elif data["action"] == "pause":
                            if floor.floorstate == "running" or floor.floorstate == "ready":
                                print("TIME TO PAUSE THE MACHINE")
                                floor.floorstate = "pause"
                                dictdata = {}
                                jsondata = ujson.dumps(dictdata)
                                mqttclient.publish(ESP_NAME + "/command/response",)
                            pass
                        elif data["action"] == "reset":
                            if floor.floorstate == "pause":
                                print("TIME TO RESET THE MACHINE")
                                
                                floor.resetHydroCycle()
                                #Arreter le cycle, remetter tout a zero pret pour recevoir un nouveau NEW de webapp

                elif topicsteps[2] == "relay":
                    if data["floorlevel"] in ["1","2","3"]:
                        floor = hydroclient.floors[int(data["floorlevel"])-1]
                        if floor.floorstate == ("off" or "pause"):
                            if data["action"] == "toggle":
                                print("RELATS:",floor.relays)
                                floor.relays[data["relay"]].relayToggle()
                                
                            elif data["action"] == "on":
                                floor.relays[data["relay"]].relayOn()
                                print("On")
                            elif data["action"] == "off":
                                floor.relays[data["relay"]].relayOff()
                                print("Off")
    elif hydroclient.espstate == "standby":
        #ESP_NAME/command/system "action":"restart"
        #ESP_NAME/command/system "action":"reset"
        #ESP_NAME/command/system "action":"disconnect"
        if data['floorlevel'] in ["1","2","3"]:            
            if data["action"] == "restart":
                hydroclient.espstate = "running"
                #Arreter le cycle, remetter tout a zero pret pour recevoir un nouveau NEW de webapp
                unsubscribeAll()
            elif data["action"] == "reset":
                #Arreter le cycle, remetter tout a zero pret pour recevoir un nouveau NEW de webapp
                resetHydroCycle()
            elif data["action"] == "disconnect":
                #Arreter le cycle, remetter tout a zero pret pour recevoir un nouveau NEW de webapp
                disconnectHydroCycle()
    
    elif hydroclient.espstate == "running":
        #ESP_NAME/command/system "action":"pause"
        if data["action"] == "pause":
            pauseHydroCycle()
            

        

    """if topicsteps[0] == ESP_NAME:
        if topicsteps[1] == "command":
            if topicsteps[2] == "system":
                if data["action"] == "new":
                    hydroclient.hydromethode = data["hydromethode"]
                    hydroclient.espid = data["espid"]
                    hydroclient.userid = data["userid"]
                    
                    #Il faut envoyer ACK
                    dictdata = {"action":"new","message": "OK"}
                    jsondata = ujson.dumps(dictdata)
                    print("Data jsonified", jsondata)
                    mqttclient.publish(ESP_NAME + "/response/system",jsondata)
                elif data["action"] == "init":
                    if data["message"] == "OK":
                        print("On peut commencer a init tout pour le client")
                        print("Subscribe to all NEEDED topics")
                        subscribeStandBy()
                        
                        dictdata = {"action":"init","message": "OK"}  
                        jsondata = ujson.dumps(dictdata)
                        print("Data jsonified", jsondata)
                        mqttclient.publish(ESP_NAME + "/response/system",jsondata)
                elif data["action"] == "start":
                    
                    hydroclient.plant = data["plant"]
                    hydroclient.cyclestart = data["cyclestart"]
                    hydroclient.plantdata = data["plantdata"] #Est également un dict
                    hydroclient.starttime = data["starttime"]
                    print("Got the data")
                    hydroclient.initCycle()
                elif data["action"] == "delete":
                    #Arreter le cycle, remetter tout a zero pret pour recevoir un nouveau NEW de webapp
                    unsubscribeAll()"""
def restartHydroCycle():
    hydroclient.espstate = "running"
def pauseHydroCycle():
    hydroclient.espstate = "standby"
def resetHydroCycle():
    hydroclient.espstate = "init"
    #hydroclient.hydromethode = None
    #hydroclient.espid = None
    #hydroclient.userid = None
    hydroclient.plant = ""
    hydroclient.cyclestart = ""
    hydroclient.plantdata = {}
    hydroclient.starttime = ""

def unsubscribeAll():
    print("******************")
    print("UNSUBSCRIBE")
    print("******************")
    
    hydroclient.espstate = "off"

def subscribeStandBy():
    hydroclient.espstate = "connected"
    mqttclient.subscribe(ESP_NAME + "/command/relay")
    #Other subscribe to DO !!
def initSubscriber():
    mqttclient.subscribe(ESP_NAME + "/command/system") #Pour pouvoir se connecter la première fois
    mqttclient.subscribe(ESP_NAME + "/command/connection")
    mqttclient.subscribe(ESP_NAME + "/command/relay")
def sendSensorData():
    dictdata = hydroclient.getSensorData()
    dictdata["action"] = "sensor"
    dictdata["time_captured"] = "2026-06-06 06:06:06"
    jsondata = ujson.dumps(dictdata)
    print("JSONXXX")
    print(f"{jsondata}")
    print(f"{type(jsondata)}")
    mqttclient.publish(ESP_NAME + "/message/info",jsondata)
    
def sendPing():
    dictdata = {'action':'ping'}
    jsondata = ujson.dumps(dictdata)
    mqttclient.publish(ESP_NAME + "/response/connection",jsondata)

connect_wifi(WIFI_SSID,WIFI_PASSWORD)
mqttclient = connect_mqtt(ESP_NAME,BROKER_ADDR,BROKER_PORT,KEEP_ALIVE)
hydroclient = Microgreens()
initSubscriber()
print('hey')
print(dir(hydroclient))





while (True):
    try:
        mqttclient.check_msg()
        time.sleep(0.5)
        #mqttclient.publish("TEST/new",ESP_NAME.encode())
        print(".")
        try:
            print(f"State: {hydroclient.espstate}")
            for floor in hydroclient.floors:
                print(f"Floor {floor.name} in state: {floor.floorstate}")
        except:
            pass
        if hydroclient.espstate == "off":
            
            pass
        elif hydroclient.espstate == "connected":
            
            hydroclient.runFloorCycles()
            #sendSensorData()
            #sendPing()

        elif hydroclient.espstate == "standby":
            pass
            #sendSensorData()
            #sendPing()
        elif hydroclient.espstate == "running":
            pass
            #sendSensorData()
            #sendPing()
            
        
    except OSError as e:
        print("MQTT Connection Error:", e)
        mqttclient.disconnect()
        mqttclient.connect()
        initSubscriber()





