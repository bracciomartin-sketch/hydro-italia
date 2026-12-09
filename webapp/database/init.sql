-- HydroItalia database: full schema + plant reference data.
-- No user accounts, ESP registrations or sensor readings are included.
BEGIN TRANSACTION;
CREATE TABLE "PlantTypes" (
	"planttype_id"	INTEGER,
	"planttype_name"	TEXT,
	PRIMARY KEY("planttype_id")
);
CREATE TABLE "LogData" (
	"time_captured"	INTEGER,
	"topic"	INTEGER,
	"message"	INTEGER
);
CREATE TABLE "SeedlingState" (
	"seedlingstate_id"	INTEGER,
	"cycle_time"	INTEGER,
	"air_temperature_c_bot"	INTEGER,
	"air_temperature_c_top"	INTEGER,
	"water_temperature_c_bot"	INTEGER,
	"water_temperature_c_top"	NUMERIC,
	"humidity_percentage_bot"	INTEGER,
	"humidity_percentage_top"	INTEGER,
	"ph_bot"	INTEGER,
	"ph_top"	INTEGER,
	"ec_bot"	INTEGER,
	"ec_top"	INTEGER,
	"tds_bot"	INTEGER,
	"tds_top"	INTEGER,
	"water_freq"	INTEGER,
	"water_time"	INTEGER,
	"air_pump_freq"	INTEGER,
	"air_pump_time"	INTEGER,
	"led_start"	INTEGER,
	"led_time"	INTEGER,
	FOREIGN KEY("seedlingstate_id") REFERENCES "Plants"("plant_id"),
	PRIMARY KEY("seedlingstate_id" AUTOINCREMENT)
);
CREATE TABLE "FloweringState" (
	"floweringstate_id"	INTEGER,
	"cycle_time"	INTEGER,
	"air_temperature_c_bot"	INTEGER,
	"air_temperature_c_top"	INTEGER,
	"water_temperature_c_bot"	INTEGER,
	"water_temperature_c_top"	NUMERIC,
	"humidity_percentage_bot"	INTEGER,
	"humidity_percentage_top"	INTEGER,
	"ph_bot"	INTEGER,
	"ph_top"	INTEGER,
	"ec_bot"	INTEGER,
	"ec_top"	INTEGER,
	"tds_bot"	INTEGER,
	"tds_top"	INTEGER,
	"water_freq"	INTEGER,
	"water_time"	INTEGER,
	"air_pump_freq"	INTEGER,
	"air_pump_time"	INTEGER,
	"led_start"	INTEGER,
	"led_time"	INTEGER,
	PRIMARY KEY("floweringstate_id" AUTOINCREMENT),
	FOREIGN KEY("floweringstate_id") REFERENCES "Plants"("plant_id")
);
CREATE TABLE "FruitingState" (
	"fruitingstate_id"	INTEGER,
	"cycle_time"	INTEGER,
	"air_temperature_c_bot"	INTEGER,
	"air_temperature_c_top"	INTEGER,
	"water_temperature_c_bot"	INTEGER,
	"water_temperature_c_top"	NUMERIC,
	"humidity_percentage_bot"	INTEGER,
	"humidity_percentage_top"	INTEGER,
	"ph_bot"	INTEGER,
	"ph_top"	INTEGER,
	"ec_bot"	INTEGER,
	"ec_top"	INTEGER,
	"tds_bot"	INTEGER,
	"tds_top"	INTEGER,
	"water_freq"	INTEGER,
	"water_time"	INTEGER,
	"air_pump_freq"	INTEGER,
	"air_pump_time"	INTEGER,
	"led_start"	INTEGER,
	"led_time"	INTEGER,
	PRIMARY KEY("fruitingstate_id" AUTOINCREMENT),
	FOREIGN KEY("fruitingstate_id") REFERENCES "Plants"("plant_id")
);
CREATE TABLE "VegetativeState" (
	"vegetativestate_id"	INTEGER,
	"cycle_time"	INTEGER,
	"air_temperature_c_bot"	INTEGER,
	"air_temperature_c_top"	INTEGER,
	"water_temperature_c_bot"	INTEGER,
	"water_temperature_c_top"	NUMERIC,
	"humidity_percentage_bot"	INTEGER,
	"humidity_percentage_top"	INTEGER,
	"ph_bot"	INTEGER,
	"ph_top"	INTEGER,
	"ec_bot"	INTEGER,
	"ec_top"	INTEGER,
	"tds_bot"	INTEGER,
	"tds_top"	INTEGER,
	"water_freq"	INTEGER,
	"water_time"	INTEGER,
	"air_pump_freq"	INTEGER,
	"air_pump_time"	INTEGER,
	"led_start"	INTEGER,
	"led_time"	INTEGER,
	FOREIGN KEY("vegetativestate_id") REFERENCES "Plants"("plant_id"),
	PRIMARY KEY("vegetativestate_id" AUTOINCREMENT)
);
CREATE TABLE "Users" (
	"user_id"	INTEGER,
	"username"	TEXT,
	"secret_password"	TEXT,
	"email"	TEXT,
	"level"	TEXT,
	PRIMARY KEY("user_id" AUTOINCREMENT)
);
CREATE TABLE "Plants" (
	"plant_id"	INTEGER NOT NULL,
	"plant_name"	TEXT NOT NULL,
	"planttype_id"	INTEGER,
	"seedlingstate_id"	INTEGER,
	"vegetativestate_id"	INTEGER,
	"floweringstate_id"	INTEGER,
	"fruitingstate_id"	INTEGER,
	PRIMARY KEY("plant_id"),
	FOREIGN KEY("planttype_id") REFERENCES "PlantTypes"("planttype_id")
);
CREATE TABLE "SensorData" (
	"esp_id"	INTEGER,
	"user_id"	INTEGER,
	"airt"	INTEGER,
	"airhumi"	INTEGER,
	"watert"	INTEGER,
	"ph"	INTEGER,
	"ec"	INTEGER,
	"tds"	INTEGER,
	"time_captured"	INTEGER
);
CREATE TABLE "Connections" (
	"connection_id"	INTEGER,
	"esp_id"	INTEGER,
	"user_id"	INTEGER,
	"connection_state"	INTEGER,
	"last_ping"	INTEGER,
	PRIMARY KEY("connection_id" AUTOINCREMENT)
);
CREATE TABLE "ESPs" (
	"esp_id"	TEXT,
	"country"	INTEGER,
	"version"	INTEGER,
	"user_id"	INTEGER,
	"rackname"	INTEGER,
	"floor1_id"	INTEGER,
	"floor2_id"	INTEGER,
	"floor3_id"	INTEGER
);
CREATE TABLE "ESPFloors" (
	"esp_id"	INTEGER,
	"floor_id"	INTEGER,
	"floorlevel"	INTEGER,
	"plant_id"	INTEGER,
	"cycle_state"	INTEGER,
	"start_time"	INTEGER,
	"end_cycle_time"	INTEGER,
	"end_total_cycles_time"	INTEGER,
	"cycle_ongoing"	INTEGER,
	PRIMARY KEY("floor_id" AUTOINCREMENT)
);
INSERT INTO "PlantTypes" VALUES(1,'Herbs');
INSERT INTO "PlantTypes" VALUES(2,'Letuce');
INSERT INTO "PlantTypes" VALUES(3,'Microgreens');
INSERT INTO "SeedlingState" VALUES(1,10,24,2,20,2,50,10,6,0.5,1.1,0.1,1000,200,1,120,5,60,8,14);
INSERT INTO "SeedlingState" VALUES(4,10,20,4,20,2,50,10,6,0.2,0.5,0.1,4,4,30,10,30,10,14,4);
INSERT INTO "VegetativeState" VALUES(1,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10);
INSERT INTO "FloweringState" VALUES(4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,44);
INSERT INTO "Plants" VALUES(1,'basil',1,1,1,4,NULL);
INSERT INTO "Plants" VALUES(2,'korriander',1,NULL,NULL,NULL,NULL);
INSERT INTO "Plants" VALUES(3,'iceberg',2,NULL,NULL,NULL,NULL);
INSERT INTO "Plants" VALUES(4,'china rose radish',3,NULL,NULL,NULL,NULL);
COMMIT;
