plantdata_query = f"""
        SELECT
            "seedling",
            ss.cycle_time,
            ss.air_temperature_c_bot,
            ss.air_temperature_c_top, 
            ss.water_temperature_c_bot,
            ss.water_temperature_c_top,
            ss.humidity_percentage_bot,
            ss.humidity_percentage_top,
            ss.ph_bot,
            ss.ph_top,
            ss.ec_bot,
            ss.ec_top,
            ss.tds_bot,
            ss.tds_top,
            ss.water_freq,
            ss.water_time,
            ss.air_pump_freq,
            ss.air_pump_time,
            ss.led_start,
            ss.led_time

        FROM
            Plants p
        JOIN
            seedlingstate ss ON p.seedlingstate_id = ss.seedlingstate_id
        WHERE
            p.plant_name = (?)

        UNION

        SELECT
            "vegetative",
            vs.cycle_time,
            vs.air_temperature_c_bot,
            vs.air_temperature_c_top, 
            vs.water_temperature_c_bot,
            vs.water_temperature_c_top,
            vs.humidity_percentage_bot,
            vs.humidity_percentage_top,
            vs.ph_bot,
            vs.ph_top,
            vs.ec_bot,
            vs.ec_top,
            vs.tds_bot,
            vs.tds_top,
            vs.water_freq,
            vs.water_time,
            vs.air_pump_freq,
            vs.air_pump_time,
            vs.led_start,
            vs.led_time
        FROM
            Plants p
        JOIN
            vegetativestate vs ON p.vegetativestate_id = vs.vegetativestate_id
        WHERE
            p.plant_name = (?)

        UNION

        SELECT
            "flowering",
            fs.cycle_time,
            fs.air_temperature_c_bot,
            fs.air_temperature_c_top, 
            fs.water_temperature_c_bot,
            fs.water_temperature_c_top,
            fs.humidity_percentage_bot,
            fs.humidity_percentage_top,
            fs.ph_bot,
            fs.ph_top,
            fs.ec_bot,
            fs.ec_top,
            fs.tds_bot,
            fs.tds_top,
            fs.water_freq,
            fs.water_time,
            fs.air_pump_freq,
            fs.air_pump_time,
            fs.led_start,
            fs.led_time
        FROM
            Plants p
        JOIN
            floweringstate fs ON p.floweringstate_id = fs.floweringstate_id
        WHERE
            p.plant_name = (?)

        UNION

        SELECT
            "fruiting",
            frs.cycle_time,
            frs.air_temperature_c_bot,
            frs.air_temperature_c_top, 
            frs.water_temperature_c_bot,
            frs.water_temperature_c_top,
            frs.humidity_percentage_bot,
            frs.humidity_percentage_top,
            frs.ph_bot,
            frs.ph_top,
            frs.ec_bot,
            frs.ec_top,
            frs.tds_bot,
            frs.tds_top,
            frs.water_freq,
            frs.water_time,
            frs.air_pump_freq,
            frs.air_pump_time,
            frs.led_start,
            frs.led_time
        FROM
            Plants p
        JOIN
            fruitingstate frs ON p.fruitingstate_id = frs.fruitingstate_id
        WHERE
            p.plant_name = (?);
        """