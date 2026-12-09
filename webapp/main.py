from flask import Flask, render_template, redirect, request, url_for,jsonify, session
from flask_socketio import SocketIO, emit
from flask_mqtt import Mqtt
import random
from datetime import timedelta, datetime
import json
import os
from hydrodb import HydroDb

# All secrets and machine-specific settings come from environment variables
# (or a local .env file, see .env.example). Nothing sensitive is stored in the code.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY') or os.urandom(32)
app.config['MQTT_BROKER_URL'] = os.environ.get('MQTT_BROKER_URL', 'test.mosquitto.org')
app.config['MQTT_BROKER_PORT'] = int(os.environ.get('MQTT_BROKER_PORT', 1883))
app.config['MQTT_USERNAME'] = os.environ.get('MQTT_USERNAME', '')
app.config['MQTT_PASSWORD'] = os.environ.get('MQTT_PASSWORD', '')
app.config['MQTT_KEEPALIVE'] = 5  # Set KeepAlive time in seconds
app.config['MQTT_TLS_ENABLED'] = os.environ.get('MQTT_TLS_ENABLED', 'false').lower() == 'true'

socketio = SocketIO(app)
mqttclient = Mqtt(app)

app.permanent_session_lifetime = timedelta(days=2)

dbpath = os.environ.get('HYDRO_DB_PATH', os.path.join(BASE_DIR, 'database', 'HydroponicsDB.db'))
hydrodbclient = HydroDb(dbpath)


# ############################################################################
# ############################################################################
#                           FLASK API ROUTES
# ############################################################################
# ############################################################################
@app.route('/')
def home():
    return render_template('home.html')
#**************
#**** HOME PAGE
#**************
@app.route('/home')
def homebis():
    return render_template('home.html')

#**************
#**** LOGIN PAGE
#**************  
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":     
        username = request.form.get("username")
        password = request.form.get("password")
        state,level = hydrodbclient.verifyLogin(username,password)
        if state == True:
            print("1")
            session["username"] = username
            session["level"] = level
            return redirect(url_for("useraccount"))
        elif state == False:
            print("2")
            return render_template("login.html", message="Invalid username or password.")
    else:
        if "username" in session:
            print("3")
            return(redirect(url_for("useraccount")))
        print('4')
        return render_template("login.html")
#**************
#**** SIGN UP PAGE
#**************

@app.route('/signup',methods = ['GET','POST'])
def singup():
    if request.method == "POST":
        # Validate form data
        username = request.form.get("username")
        password = request.form.get("password")
        email = request.form.get("email")      
        ## Partie ajoutée non vérifiée, jpense que c'est bon
        if not (username and password and email):
            return render_template("signup.html")
        ## Jusqu'ici
        else:
            state,level = hydrodbclient.verifySignUp(username,password,email)
            if state == True:
                print("Sign Up done.")
                session["username"] = username
                session["level"] = level  
                return redirect("/useraccount") 
            elif state == False:
                print("Sign up failed.")
                return render_template("signup.html")
    return render_template("signup.html")
#**************
#**** LOG OUT
#**************
@app.route('/logout')
def logout():
    session.pop("username",None)
    session.pop("level",None)
    return redirect(url_for("login")) 

#**************
#**** ESP32 CLIENTS PAGE
#**************
@app.route('/clients')
def clients():
    if "username" in session:
        user = session["username"]
        data = hydrodbclient.getUserEspLst(user)
        print("DATA POUR LES CLIENTS",data)
        return render_template('clients.html',data = data)  
    else:
        return redirect(url_for("login"))
#**************
#**** USER ACCOUNT PAGE
#**************          

@app.route('/useraccount')
def useraccount():
    if "username" in session:
        user = session["username"]
        userdata = hydrodbclient.getUserInfo(user)
        print("Ask all the data of user to db")
        return render_template("useraccount.html", username=user, user_id = userdata[0], password = userdata[1], email = userdata[2], level = userdata[3] )
    else:
        return redirect(url_for("login"))
    
@app.route('/change_password', methods=['POST'])
def change_password():
    current_password = request.form['currentPassword']
    new_password = request.form['newPassword']
    confirm_password = request.form['confirmPassword'] 
    if new_password == confirm_password:
        state = hydrodbclient.changePassword(session["username"],current_password,new_password)
        if state == True:
            print("Password change confirmed.")
            return redirect(url_for("useraccount")) 
        elif state == False:
            print("Password change FAILED.")
            return redirect(url_for("useraccount"))
    else:
         print("Passwords are not the same")
         return redirect(url_for("useraccount"))
#**************
#**** CONNECT TO ESP32 CLIENT
#**************
@app.route('/addclient', methods=['GET', 'POST'])
def addclient():    
    print("++++++ CLIENT +++++++++")
    if request.method == "POST":
        #Get les données du html
        espid = request.form['espid']
        rackname = request.form['rackname']
        hydromethode = request.form['hydromethode']
        username = session["username"]
        now = datetime.now()
        formatted_datetime = now.strftime("%y-%m-%d %H:%M:%S")
        print("NOW formatted",formatted_datetime)

        hydrodbclient.addEspConnection(espid,username,'CONNECTING',formatted_datetime,rackname)

        msg = {"action":"new","espid":espid,"userid":username,"hydromethode":hydromethode}
        print("4444est quoi ce message",msg)
        json_data = json.dumps(msg)
        print(f"JSONDATA {json_data}")
        mqttclient.publish(espid + '/command/connection', json_data)
        mqttclient.subscribe(espid + '/response/connection')
        return redirect("/clients")
    else:
        return render_template('addclient.html')  # render a template

@app.route('/deleteesp/<esp_id>/<rackname>') 
def deleteesp(esp_id,rackname):
    if "username" in session:
        hydrodbclient.deleteConnectionEsp(esp_id,session["username"],rackname)
        dict = {"action":"delete"}
        json_data = json.dumps(dict)
        mqttclient.unsubscribe(esp_id + "/response/system")
        mqttclient.unsubscribe(esp_id + "/message/info")
        mqttclient.publish(esp_id + "/command/system", json_data)
        
        return redirect(url_for("clients"))



#**************
#**** ESP32 PROFILE PAGE
#**************
@app.route('/esppage/<variable>/<rackname>')
def esppage(variable,rackname):
    esp_info = hydrodbclient.getEspInfo(variable)
    print("ESP INFO",esp_info)
    username = hydrodbclient.getUsernameofUserid(esp_info[1])
    if username == session['username']:
        print("I'am the owner")
        message = {'action':'ping'}
        jsoncomm = json.dumps(message)
        mqttclient.publish(variable + "/command/system",jsoncomm)  # A ajouter la partie ping dans l'ESP
        esp_id = esp_info[0]
        owner = esp_info[1]
        plant_id = esp_info[2]
        start_time = esp_info[3]
        cycle_state = esp_info[4]
        if "username" in session:
            if plant_id == None:
                print("Pas encore de plante choisi")
            else:
                print("On a déja une plante de choisi")
                
            #IL FAUT VERIFIER CE QU4IL Y A DEJA DANS LA DB
            return render_template("esppage.html",espid = variable,rackname=rackname)
        else:
            return redirect(url_for("login"))
    else:
        print("Iam not the owner or there is no ESP with that name")


#**************
#**** NEW ESP32 PROFILE PAGE WITH FLOORS
#**************
@app.route('/espfloors/<floorlevel>/<espid>/<rackname>')
def espfloors(floorlevel,espid,rackname):
    espdata = hydrodbclient.getEspFloorData(espid,floorlevel)
    # E
    return render_template("espfloors.html",espid = espid,rackname = rackname, espdata = espdata)


#**************
#**** ADD A PLANT TO A FLOOR OF THE ESP32
#**************
@app.route('/addplant', methods=['POST'])
def add_plant():
    if request.method == "POST": 
        data = request.get_json()
        plantchoice = data['plantchoice']
        cyclestart = data['cyclestart']
        starttime = data['starttime']
        floorlevel = data["floorlevel"]
        espid = data["espid"]
        print("data espfsdfqsdf")
        print(plantchoice)
        print(cyclestart)
        print(starttime)
        print(floorlevel)
        #Get data of the plant
        plantdata = hydrodbclient.getPlantData(plantchoice)
        print("add plant plantdata",plantdata)

        end_cycle,end_total_cycles = hydrodbclient.calculateEndCycles(plantdata,starttime,cyclestart)
        hydrodbclient.addPlantInfoToClient(espid,floorlevel,plantchoice,cyclestart,starttime,end_cycle,end_total_cycles)
        print("END cycle",end_cycle)
        print("total end",end_total_cycles)




        mqttdata = {"action":"plant", "endcycle":str(end_cycle),"endtotalcycles":str(end_total_cycles),"floorlevel":floorlevel,"plant":plantchoice,"cyclestart":cyclestart,"starttime":starttime,"plantdata":plantdata}
        jsonmqttata = json.dumps(mqttdata)
        mqttclient.publish(data["espid"] + "/command/system", jsonmqttata)

        # Process the data here (e.g., save it to a database)
        new_data = {"cycle_state":"running", "plant_name":plantchoice, "endcyle":end_cycle, "endtotalcycle":end_total_cycles,"cycle_ongoing":cyclestart}
        return jsonify(new_data)
    
    
@app.route('/togglerelay', methods=['POST'])
def toggleRelay():
    if request.method == 'POST':
        print("TOGGLEEEEE")
        data = request.get_json()
        print("Data toggle",data)
        espclient = data['espid']
        relayname = data['relayname']
        floorlevel = data["floorlevel"]
        mqttmsg = { "action": "toggle",
                "relay": relayname,
                "floorlevel": floorlevel
                }
        jsoncomm = json.dumps(mqttmsg)
        print(espclient + "/command/relay")
        print(mqttmsg)
        mqttclient.publish(espclient + "/command/relay",  jsoncomm)
        return jsonify({'message': 'Data recorded successfully'})   

@app.route('/data', methods=['POST']) 
def get_data():
    if "username" in session:
        if request.method == 'POST':
            data = request.get_json()
            espid = data.get('my_variable')
            print(f"getdata espid {espid}")
            sensordata = hydrodbclient.getLastSensorData(espid)
    return jsonify({"airt": sensordata["airt"],"airhumi": sensordata["airhumi"],"watert": sensordata["watert"],"ph": sensordata["ph"],"ec": sensordata["ec"],"tds": sensordata["tds"],"time_captured": sensordata["time_captured"]})  

@app.route('/editCycleFunction', methods=['POST'])
def editCycleFunction():
    if request.method == 'POST':
            print("EDIT CYCKLE")
            data = request.get_json()
            comm = data["command"]
            espid = data["espid"]
            floorlevel = data["floorlevel"]
            print("EDIT DATA:",data)
            if comm in ['start','pause','reset','disconnect']:
                message = {'action':comm, 'floorlevel':floorlevel}
                jsoncomm = json.dumps(message)          
                mqttclient.publish(espid + "/command/system",jsoncomm)
                hydrodbclient.changeFloorCycleState(espid,floorlevel,comm)
                return jsonify({'new_cycle_state': comm})
  


@app.route('/graphpage')
def graphpage():
    return render_template("graphpage.html")

@app.route('/espcycle')
def espcycle():
    return render_template("espcycle.html")

@app.route('/submitsensor', methods=['POST'])
def submit_form():
    print("SUMBMIT FORM")
    if request.method == "POST":
        print("POST SUBMIT FORM")
        thedata = request.get_json()
        print('THE DATA',thedata)
        espid = thedata["esp_id"]
        sensorchoice = thedata["combobox"]
        #graphsensor = thedata["graphsensor"]
        print("data get graph",thedata)
        graphdata = hydrodbclient.getGraphData(espid,session["username"],sensorchoice,100)
        print(f"GRaph DATA: \n {graphdata}")
        return jsonify(graphdata)
    


@app.route('/sensorchoice', methods=['POST'])
def sensorChoice():
    print("Mon test")
    if request.method == "POST":
        thedata = request.get_json()
        choice = request.form.get('choice')
        print("The data",thedata)
        print("Choice",choice)
        if choice:
            # Process the choice here
            response = {"message": f"You selected: {choice}"}
            return jsonify(response)
        else:
            return jsonify({"error": "No choice selected"}), 400

#**************
#**** ESP32 DATA GRAPHS PAGE
#**************


@app.route("/getdataforgraph")
def getdataforgraph():
    data = [random.randint(1, 50), random.randint(1, 50), random.randint(1, 50), random.randint(1, 50), random.randint(1, 50)]
    print(f"New data: {data}")
    return jsonify(data)



# ############################################################################
# ############################################################################
#                           SOCKET IO FUNCTIONS
# ############################################################################
# ############################################################################
#SOCKET IO
@socketio.on('connect')
def handle_connect():
    random_value = random.randint(1, 10)
    print("Random value:",random_value)
    emit('random_value', random_value)

@socketio.on('message')
def handle_message(data):
    print(f'Received message: {data}')
    emit('response', data, broadcast=True)


# ############################################################################
# ############################################################################
#                           MQTT FUNCTIONS
# ############################################################################
# ############################################################################


@mqttclient.on_connect()
def handle_connect(client, userdata, flags, rc):
   if rc == 0:
       print('Connected successfully')
   else:
       print('Bad connection. Code:', rc)


@mqttclient.on_message()
def handle_mqtt_message(client, userdata, message):
   all_esp_ids = hydrodbclient.getAllESPs()
   print("ALL ESP IDSSSS",all_esp_ids)
   """data = dict(
       topic=message.topic,
       payload=message.payload.decode()
  )
   
   print('Received message on topic: {topic} with payload: {payload}'.format(**data))
   print(message.topic)
   print(type(message.topic))
   print(message.payload.decode())
   print(type(message.payload.decode()))
   print(message.payload)
   print(type(message.payload))"""

   topicstr= message.topic
   topicsteps = topicstr.split("/")
   dictdata = json.loads(message.payload)
   print(f"Topicsteps: {topicsteps}")
   print(f"DictData V: {dictdata}")
   print(f"Normal Data{message.payload}")

   if topicsteps[0] == "API":
       print("A voir ce qu'on fera")

   elif topicsteps[0] in all_esp_ids:
       print("C'est bien un client qu'on a dans le liste.")
       if topicsteps[1] == "response":
           if topicsteps[2] =="connection":
                if dictdata["action"] == "new":
                    if dictdata["message"] == "OK":
                        #Send next message to start the initiation
                        dt = {"action": "init","message":"OK"}
                        json_data = json.dumps(dt, indent=4)
                        print(json_data)
                        mqttclient.publish(topicsteps[0] + "/command/connection",json_data)
               
                elif dictdata["action"] == "init":
                    if dictdata["message"] == "OK":
                        print("ESP a bien recu le message. On peut confirmer la connection.")
                        hydrodbclient.espUpdateConnected(topicsteps[0])
                        subscribeAllESP(topicsteps[0])
                elif dictdata["action"] == "ping":
                    now = datetime.now()
                    formatted_datetime = now.strftime("%y-%m-%d %H:%M:%S")

                    hydrodbclient.addPing(topicsteps[0],formatted_datetime)
       elif topicsteps[1] == "message":
            if topicsteps[2] == "info":
               if dictdata["action"] == "sensor":


                    print("On doit enregistrer les infos dans la DB")
                    hydrodbclient.savePlantData(topicsteps[0],dictdata)
               
           
@mqttclient.on_log()
def handle_logging(client, userdata, level, buf):
    print(level, buf)



# ############################################################################
# ############################################################################
#                           NORMAL FUNCTIONS
# ############################################################################
# ############################################################################

def subscribeAllESP(espid):
    print("Ici faut subscribe a tout pour faire fonctionner l'ESP.")
    mqttclient.subscribe(espid + '/message/info')
    mqttclient.subscribe(espid + '/system/info')
    mqttclient.subscribe(espid + '/system/connection')
    mqttclient.subscribe(espid + '/response/connection')
    mqttclient.subscribe(espid + '/response/system')

def dictToJson(dict_data):
    jsondata = json.dumps(dict_data)
    return (jsondata)
def jsonToDict(json_data):
    dictdata = json.loads(json_data)
    return(dictdata)
if __name__ == '__main__':
    socketio.run(app)