import sqlite3
import json
import datetime
import dbqueries
class HydroDb():
    def __init__(self,dbpath):
        self.dbpath = dbpath

    def getUserInfo(self,username):
        query = f''' SELECT user_id, secret_password, email, level FROM Users WHERE username = '{username}'; '''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        result = cursor.fetchall()
        conn.commit()
        cursor.close()
        conn.close()
        return result[0]
    def getAllESPs(self):
        query = f'''SELECT esp_id FROM ESPs; '''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        result = [row[0] for row in cursor.fetchall()]
        
        conn.commit()
        cursor.close()
        conn.close()
        print(result)
        return result
    def getEspInfo(self,espid):
        query = f''' SELECT  esp_id, user_id, plant_id, start_time, cycle_state FROM ESPs WHERE esp_id = '{espid}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        result = cursor.fetchall()
        conn.commit()
        cursor.close()
        conn.close()
        print("Result esp: ",result)
        return (result[0])
    def verifyLogin(self,username,password):
        query = f"SELECT secret_password, level FROM Users WHERE username = '{username}';"
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        result = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        if result == None:
            print("Cette combinaison est incorrecte.")
            return (False,None)
        else:
            if password == result[0]:
                print("Combinaison correcte")
                return(True,result[1])
    def verifySignUp(self,username,password,email):
        query = f"SELECT EXISTS (SELECT 1 FROM Users WHERE username ='{username}');"
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()       
        cursor.execute(query)
        result = cursor.fetchall()
        cursor.close()
        print(result)
        state = result[0][0]
        print("Result : \n",result[0][0])
        if state == 0:
                level = "user"
                print("Username not used.")
                cursor = conn.cursor()
                query = f'''INSERT INTO Users (username, secret_password, email, level) VALUES ('{username}','{password}','{email}','{level}');'''
                cursor.execute(query)
                conn.commit()
                cursor.close()
                conn.close()
                return (True,level)
        elif state == 1:
            return (False,None)
            
    def changePassword(self,username,current_password,new_password):
        query = f'''SELECT * FROM Users WHERE username = '{username}' AND secret_password = '{current_password}';'''

        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()       
        cursor.execute(query)
        result = cursor.fetchone()
        conn.commit()

        print(result) 
        if result != None:
            print("Combinaison user mdp oke.")
            query = f'''UPDATE Users SET secret_password = '{new_password}' WHERE (username='{username}' AND secret_password = '{current_password}');'''
            cursor.execute(query)
            conn.commit()
            cursor.close()
            conn.close()
            print("Result2",result)
            return True
        else:
            return False
    def getLastSensorData(self,espid):
        print(f"setLastSensorData: esp -> {espid}")
        print(f"type {type(espid)}")
        count = 0
        for i in espid:

            print(f"{count}: {i}")
            count += 1
        query = f'''SELECT watert, airt, airhumi, ph, ec, tds, time_captured FROM SensorData WHERE esp_id = '{espid}' ORDER BY time_captured DESC LIMIT 1;'''


        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query) 
        result = cursor.fetchall()
        print(f"RESULT LAST SENSOR DATA {result}")
        print(f"{result[0]}")
        print(f"{type(result[0])}")
        print(f"{result[0][0]}")
        print(f"{type(result[0][0])}")
        print(f"{result[0][6]}")
        print(f"{type(result[0][6])}")
        datadict = {"watert":result[0][0],"airt":result[0][1], "airhumi":result[0][2],"ph":result[0][3],"ec":result[0][4],"tds":result[0][5],"time_captured":result[0][6]
        }
        return(datadict)
        
    def getUserEspLst(self,username):
        print("GET USER ESP LST")
        #OUTPUT: liste des esp_id et rackname connectés au user
        # dict = [["aaa","basil"],["ccc","pepper"]]
        userid = self.getUseridofUsername(username)
        print("User id",userid)
        query = f'''SELECT c.esp_id, c.connection_state, e.rackname
                        FROM Connections c
                        INNER JOIN ESPs e ON c.esp_id = e.esp_id
                        WHERE c.user_id = '{userid}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query) 
        result = cursor.fetchall()
        #result = [row[0] for row in cursor.fetchall()]
        conn.commit()
        cursor.close()
        conn.close()
        print("the result", result)
        if len(result) == 0:
            print("Pas de ESP déjà connecté")
            return False
        else :
            return result
    

    def savePlantData(self,espid,datadict):   
        
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()       
        query = f'''SELECT user_id FROM Connections WHERE (esp_id = '{espid}')'''
        cursor.execute(query)
        userid = cursor.fetchone()


        datetime_obj = datetime.datetime.strptime(datadict["time_captured"], "%Y-%m-%d %H:%M:%S")

        print(datetime_obj)
        print(type(datetime_obj))
        query = f'''INSERT INTO SensorData (esp_id, user_id, airt, airhumi, watert, ph, ec, tds, time_captured) '''
        query += f'''VALUES ('{espid}','{userid[0]}','{datadict["airt"]}','{datadict["airhumi"]}','{datadict["watert"]}','{datadict["ph"]}','{datadict["ec"]}','{datadict["tds"]}','{datetime_obj}');'''
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close()

    def espUpdateConnected(self,espid ):
        query = f'''UPDATE Connections SET connection_state = "CONNECTED" WHERE (esp_id='{espid}');'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close() 
        for i in range(3):
            query = f'''INSERT INTO ESPFloors (esp_id, floorlevel) VALUES ('{espid}','{i+1}');'''   
            conn = sqlite3.connect(self.dbpath)
            cursor = conn.cursor()
            cursor.execute(query)
            conn.commit()
            cursor.close()
            conn.close()

    def addPlantInfoToClient(self,espid,floorlevel,plantname,cyclestart,starttime,end_cycle_time,end_total_cycles_time):
        plant_id = self.getPlantIDofPlantname(plantname)
        print("WTFFFFFFFFFFFFF")
        print("espid",espid)
        print("floorlevel",floorlevel)
        print("plantname",plantname)
        print("cyclestart",cyclestart)
        print("starttime",starttime)
        print("end_cycle_time",end_cycle_time)
        print("end_total_cycles_time",end_total_cycles_time)

        query = f'''UPDATE ESPFloors SET plant_id = '{plant_id}', cycle_state = 'init',start_time = '{cyclestart}', start_time = '{starttime}', end_cycle_time = '{end_cycle_time}',end_total_cycles_time = '{end_total_cycles_time}', cycle_ongoing = '{cyclestart}' WHERE esp_id='{espid}' and floorlevel = '{floorlevel}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close()  
        
    def calculateEndCycles(self,plantdata,starttime,cyclestart):
        dt = datetime.datetime.strptime(starttime, "%Y-%m-%dT%H:%M")

        days_ofcycle= plantdata[cyclestart]["cycle_time"]
        end_cycle = dt + datetime.timedelta(days=days_ofcycle)
        cycle_times = [plantdata[key]['cycle_time'] for key in plantdata]
        end_total_cycles = dt
        for days in cycle_times:
            end_total_cycles += datetime.timedelta(days=days)
        print(end_cycle)
        print(end_total_cycles)
        return(end_cycle,end_total_cycles)

    def getEspFloorData(self,espid,floorlevel):
        query = f''' SELECT last_ping, connection_state, user_id  FROM Connections WHERE esp_id = '{espid}' ;'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        result1 = cursor.fetchone()
        cursor.close()
        conn.close()
         
        print("Result1:", result1)
        query = f''' SELECT floorlevel, plant_id, cycle_state, start_time, end_cycle_time, end_total_cycles_time, cycle_ongoing FROM ESPFloors WHERE esp_id = '{espid}' and floorlevel = '{floorlevel}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        result2 = cursor.fetchone()
        cursor.close()
        conn.close()
        username = self.getUsernameofUserid(result1[2])
        dict = {"username": username,
                "last_ping":result1[0],
                "connection_state":result1[1],
                 "floorlevel" : result2[0],
                 "cycle_state": result2[2], 
                  "start_time": result2[3], 
                  "end_cycle_time" : result2[4], 
                  "end_total_cycles_time" : result2[5],
                  "cycle_ongoing" : result2[6] }
        if result2[1] == None:
            print("Pas encore de plante de choisi")
            dict["plant_name"] = None
        else:
            print("Result2:", result2)
            plantname = self.getPlantnameofPlantId(result2[1])
            dict["plant_name"] = plantname
            
        

        return dict
    def changeFloorCycleState(self,espid,floorlevel,newstate):
        query = f''' UPDATE ESPFloors SET cycle_state = '{newstate}' WHERE (esp_id = '{espid}' and floorlevel = '{floorlevel}' ):'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close() 
    def addPing(self,esp_id,ping_time):
        query = f'''UPDATE Connections SET last_ping = '{ping_time}' WHERE (esp_id='{esp_id}');'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close() 
        print("Ping added")
    def getPlantId(self,plantname):
        query = f'''SELECT plant_id FROM Plants WHERE plant_name = '{plantname}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        result = cursor.fetchone() 
        cursor.close()
        conn.close() 
        return result[0]
    def getPlantData(self,plant_name):
        print(f"PLANT NAME GET PLANT DATA {plant_name}")
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(dbqueries.plantdata_query,(plant_name,plant_name,plant_name,plant_name))
        plantdata = cursor.fetchall()
        test = self.convert_to_complex_dict(plantdata)
        conn.commit()
        cursor.close()
        conn.close()  
        return (test)
     
    def convert_to_complex_dict(self,list_of_tuples):
        keys = ["cycle_time","air_temperature_C","air_temperature_tol","water_temperature_C","water_temperature_tol","water_temperature_C","water_temperature_tol","humidity_percentage","humidity_percentage_tol", "pH","pH_tol","EC","EC_tol","TDS","TDS_tol","water_freq","water_time","air_pump_freq","air_pump_time","LED_start","LED_time"]
        result_dict = {}
        for key, *values in list_of_tuples:
            sub_dict = dict(zip(keys, values))
            result_dict[key] = sub_dict
        return result_dict

    def deleteConnectionEsp(self,espid,username,rackname):
        userid =self.getUseridofUsername(username)   
        print("DELETE here?")
        query = f''' DELETE FROM Connections WHERE (esp_id = '{espid}' AND user_id = '{userid}'); '''
        print(f"Delete querry {query}")
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close() 
        query = f''' DELETE FROM ESPs WHERE (esp_id = '{espid}' AND user_id = '{userid}'); '''
        print(f"Delete querry {query}")
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close() 
        query = f''' DELETE FROM ESPFloors WHERE (esp_id = '{espid}'); '''
        print(f"Delete querry {query}")
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close() 

    def getUseridofUsername(self,username):
        query = f'''SELECT user_id FROM Users WHERE username = '{username}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)      
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result[0]
    def getUsernameofUserid(self,userid):
        query = f'''SELECT username FROM Users WHERE user_id = '{userid}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)      
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result[0]
    def getPlantIDofPlantname(self,plantname):
        query = f'''SELECT plant_id FROM Plants WHERE plant_name = '{plantname}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)      
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result[0]
    def getPlantnameofPlantId(self,plantid):
        query = f'''SELECT plant_name FROM Plants WHERE plant_id = '{plantid}';'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)      
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result[0]

    def addEspConnection(self,espid,username,state, time_captured,rackname):
        #Verify if connection already exists
        query = f''' SELECT EXISTS (
                        SELECT 1
                        FROM Connections
                        WHERE esp_id = 'ccc'
                        );'''
        conn = sqlite3.connect(self.dbpath)
        cursor = conn.cursor()
        cursor.execute(query)      
        conn.commit()
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        print('Does user exists?',result[0])
        if result[0] == 1:
            print("Connection existe deja")
            return(False)
        elif result[0] == 0:
            print("Connection n'existe pas encore")
            userid = self.getUseridofUsername(username)
            query = f"INSERT INTO Connections (esp_id, user_id, connection_state, last_ping) VALUES ('{espid}','{userid}','{state}','{time_captured}');"
            print("addespconnection: ",query)
            conn = sqlite3.connect(self.dbpath)
            cursor = conn.cursor()
            cursor.execute(query)      
            conn.commit()
            cursor.close()
            conn.close()
            query = f"INSERT INTO ESPs (esp_id, user_id, rackname) VALUES ('{espid}','{userid}','{rackname}');"
            conn = sqlite3.connect(self.dbpath)
            cursor = conn.cursor()
            cursor.execute(query)      
            conn.commit()
            cursor.close()
            conn.close()
            
            

            return(True)

        
    def getGraphData(self, esp_id,username,sensor,number):
        user_id = self.getUseridofUsername(username)

        sensor_data_types = ["watert","airt","airhumi","ph","ec","tds"]
        if sensor in sensor_data_types:
            print(f"esp id: {esp_id} | user id:{user_id} | sensor: {sensor} | number: {number}")
            query = f'''SELECT {sensor},time_captured FROM SensorData WHERE (esp_id = '{esp_id}' and user_id = '{user_id}') ORDER BY time_captured DESC LIMIT {number}; '''
            conn = sqlite3.connect(self.dbpath)
            cursor = conn.cursor()
            cursor.execute(query)     
            result = cursor.fetchall() 
            conn.commit()
            cursor.close()
            conn.close()
            if len(result)< 100:
                print("En dessous de 100")
                while len(result)>=100:
                    result.append((None,None))
            data= {}
            labels = []
            values = []  
            for pnt in result:
                values.append(pnt[0])
                labels.append(pnt[1])

            data["values"] = values
            data["labels"] = labels
            print("data",data)
            return(data)
        else:
            print("Mauvais data de capteur cherché.")
            return None
    

class InitHydroDb():
    def __init__(self):
        print("Init of the Database initiated....")
        print("Creating all tables.")
if __name__ == "__main__":
    # Quick manual test: reads the plant data for "basil" from the local database.
    import os
    dbpath = os.environ.get("HYDRO_DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "HydroponicsDB.db"))
    client = HydroDb(dbpath)
    print(client.getPlantData("basil"))
