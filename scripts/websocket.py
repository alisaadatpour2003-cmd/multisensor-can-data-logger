#!/usr/bin/env python3 
import asyncio
from math import log
from threading import Thread
import websockets
# import rospy
# from std_msgs.msg import Int16
# from std_msgs.msg import UInt16
# from hexa_package.msg import setting
# from hexa_package.msg import sensor
# from hexa_package.msg import drivesFeedBack
# from hexa_package.msg import controlParameters
# from std_msgs.msg import String
# from rospy_message_converter import message_converter
import sqlite3
# import logger_class
from concurrent.futures import ProcessPoolExecutor
import json
import traceback
import subprocess
import shlex
import uuid
import csv
import datetime
import time
from datetime import datetime as dt
import os
import shutil
from glob import glob
import pandas as pd
import logger
# import logger_class
from ast import literal_eval
# default hexa
DataLoggerDeviceType = "data_logger"
run_device = DataLoggerDeviceType

HexaDevice="Hexa"
# run_device = HexaDesvice

START_TIME = time.time()
comment_Folder="records/comments/"

connected = set()
os.makedirs('records', exist_ok=True)
database = sqlite3.connect('records/logger.sqlite3')
db = database.cursor()

load_cell_right = 0
load_cell_left = 0
actual_position_left = 0
actual_position_right = 0
comment_path = "records/comments/"
statusword = 0
comment_list=[]

ws = None
report_buffer = None
report = None
start_report_time = 0
current_report_id = None
duration=0
# comment=""
async def create_report_file(name, patient_id):
    
    global report_buffer
    global report
    global start_report_time
    global current_report_id

    report = open('records/' + name, 'w')
    # report_buffer = csv.writer(report, quoting=csv.QUOTE_ALL)
    # report_buffer.writerow(["Time", "Actual Position Right",
    #                        "Actual Position Left", "LoadCell Right", "LoadCell Left"])
    start_report_time = int(time.time() * 1000)
    data = {
        'type': 'report_timer',
        "report_timer": start_report_time,
    }
    db.execute("insert into report (patient_id,file_name,created_at,duration) values (?,?,?,?)",
               (int(patient_id), name, time.strftime('%Y-%m-%d %H:%M:%S'), 0))
    database.commit()
    current_report_id = db.lastrowid
    print("New Report session started")

    await ws.send(json.dumps(data))


def close_report_file():
    global report
    global report_buffer
    global start_report_time
    global current_report_id
    if report is not None:
        report_buffer = None
        report.close()
        db.execute("update report set duration = ? where id = ?", (int(
            time.time() * 1000) - start_report_time, current_report_id))
        database.commit()
        report = None
        print("start", start_report_time)
        print("duration",int(time.time() * 1000) - start_report_time)
        start_report_time = None
        print("report ended")
    else:
        print("report file is none")


def publish(data, message_type):
    try:
        if message_type == 'setting':
            message = message_converter.convert_dictionary_to_ros_message(
                'hexa_package/setting', data)
            print("Setting Published")
            setting_publisher.publish(message)
        if message_type == 'control_parameters':
            message = message_converter.convert_dictionary_to_ros_message(
                'hexa_package/controlParameters', data)
            control_parameters_publisher.publish(message)
    except Exception:
        traceback.print_exc()


def get_motor_data(message):
    data = message_converter.convert_ros_message_to_dictionary(message)
    global actual_position_left
    global actual_position_right
    global load_cell_left
    global load_cell_right
    global statusword
    actual_position_left = data['actualPosition0']
    actual_position_right = data['actualPosition1']
    load_cell_left = data['loadcell0']
    load_cell_right = data['loadcell1']
    statusword = data['statusword']
    if report_buffer is not None:
        report_buffer.writerow([int(time.time() * 1000), actual_position_right,
                               actual_position_left, load_cell_right, load_cell_left])


def parse_data(message):
    data = json.loads(message)
    global current_report_id
    global start_report_time
    print("dataa",data)
    if data['type'] == 'setting':
        data.pop('type', None)
        publish(data, 'setting')
    elif data['type'] == 'control_parameters':
        data.pop('type', None)
        #print(data)
        publish(data, 'control_parameters')
    elif data['type'] == 'date':
        linux_set_time(data['date'])
    elif data['type'] == 'new_report':

        if (run_device == DataLoggerDeviceType):
            #print("what is name",data)
            # create_report_file(data['name'], data['patient_id'])
            logger.start_recording(data['name'])
            logger.create_comment_file(data['name'])
            asyncio.ensure_future(create_report_file(data['name'], data['patient_id']))
            print("start logging")
            # in request we have selected sensors
            # we should create a csv file for each sensor
            # write a each sensor data to csv file
            # print("duration2",duration)
            # db.execute("insert into report (patient_id,file_name,created_at,duration) values (?,?,?,?)",(int( data['patient_id']), data['name'], time.strftime('%Y-%m-%d %H:%M:%S'), duration))
            # database.commit()
            #print("database",int( data['patient_id']),data['name'])
            current_report_id = db.lastrowid
        else:
            print("what is name",data)
            asyncio.ensure_future(create_report_file(
                data['name'], data['patient_id']))

    elif data['type'] == 'end_reporting':
        if (run_device == DataLoggerDeviceType):
            logger.stop_recording_procedure()
            logger.close_comment_file()
            close_report_file()
            # logger2.stop_recording_procedure()

            print("logging ended")
            # in request we have selected sensors
            # we should create a csv file for each sensor
            # write a each sensor data to csv file
        else:
            close_report_file()
    elif data['type'] == 'get_report_list':
        asyncio.ensure_future(send_report_list(data['patient_id']))
    elif data['type'] == 'sensor_list':
        asyncio.ensure_future(send_sensor_list())
    elif data['type'] == 'change_sensor_name':
        asyncio.ensure_future(change_sensor_name(data['can_id'], data['name']))
    elif data['type'] == 'change_is_selected':
        asyncio.ensure_future(change_is_selected(
            data['can_id'], data['is_selected']))
    elif data['type'] == 'save_recording_state':
        asyncio.ensure_future(save_recording_state(data['can_ids']))
    elif data['type'] == 'clear_logs':
        asyncio.ensure_future(clear_logs(data['patient_id']))
    elif data['type'] == 'comment':
        asyncio.ensure_future(add_comment(data['comment']))    
    elif data['type'] == 'device_type':
        asyncio.ensure_future(get_device_type())             
    elif data['type'] == 'disconnect':
        close_report_file()
        zero_imedance()
        asyncio.ensure_future(ready_to_disconnect())

async def add_comment(comment): 
    global comment_list
    # comment_csv = open(sorted(os.listdir(comment_path))[-1], 'a', newline='',buffering=1000000)
    # csv_writer = csv.writer(comment_csv)
    global current_report_id
    #current_report_id
    comment_list.append({"TimeStamp": str(datetime.datetime.now()),
                'Comment': comment,
})
    # csv_writer.writerow([datetime.datetime.now(),comment])
    #logger.add_comment(comment)
    print(comment_list,"commentlist")
    data = {
        'type': 'add_comment',
        "status": "success",
    }
    await ws.send(json.dumps(data))
async def save_recording_state(selectedSensors):
    logger.set_selected_sensors(selectedSensors)
    # logger2.selected_sensors(selectedSensors)
    status = 'notsuccess'
    if (len(selectedSensors) > 0):
        status = 'success'

    data = {
        'type': 'save_recording_state_response',
        "status": status,
    }

    await ws.send(json.dumps(data))

async def get_device_type():

    data = {
        'type': 'device_type',
        "device_type": run_device,
    }

    await ws.send(json.dumps(data))

async def change_sensor_name(can_id, name):
    # update sensor name in csv files
    df = pd.read_csv(
        logger.sensrListPath)
    df.loc[df['can_id'] == float(can_id), 'user_defined_name'] = name

    # Write the updated DataFrame back to the CSV file
    df.to_csv(logger.sensrListPath, index=False)
    # print(pd.read_csv("data.csv"))
    logger.updateSensorsList()
    # logger2.updateSensorsList()
    # print(df)
    # update sensor name in database
    data = {
        'type': 'sensor_name_changed',
        "status": "success",
    }
    await ws.send(json.dumps(data))

# asyncio.ensure_future(change_sensor_name(12, 'name')) #test


async def change_is_selected(can_id, is_selected):
    # update sensor name in csv file
    df = pd.read_csv(
        logger.sensrListPath)
    df.loc[df['can_id'] == float(can_id), 'is_selected'] = is_selected

    # Write the updated DataFrame back to the CSV file
    df.to_csv( logger.sensrListPath, index=False)
    # print(pd.read_csv("data.csv"))
    logger.updateSensorsList()
    # logger2.updateSensorsList()
    # print(df)
    # update sensor name in database
    data = {
        'type': 'is_selected_change',
        "status": "success",
    }
    await ws.send(json.dumps(data))


async def send_sensor_list():

    sensor_data_list = []
    number_of_sensors = 10
    avs = logger.get_available_sensors()
    # print(avs)
    sens_rate = logger.get_sensors_rate()
    sens_disconnected_times = logger.get_sensors_disconnectd_times()
    total_time_sensors_disconnected = logger.get_sensors_total_time_disconnected()
    total_time = time.time()- START_TIME
    #avs=logger2.get_available_sensors()
    # print(2 in avs)
    # with open('./data.csv', 'r') as f:
    #     reader = csv.reader(f)
    #     for row in reader:
    #         sensor_data_list.append({
    #             "can_id": row[0],
    #             'type': row[1],
    #             "sensor_name": row[2],
    #             "sensor_user_defined_name": row[3],
    #             "connection_state" : (int(row[0]) in avs) if  'on' else 'off',
    #             "sensor_lost" : 555,
    #         })

    df = pd.read_csv(
        logger.sensrListPath)
    for index, row in df.iterrows():

        sensor_data_list.append({

            "can_id": row.can_id,
            'type': row.type,
            "sensor_name": row.sensor_name,
            "sensor_user_defined_name": row.user_defined_name,
            "connection_state": 'on' if (row.can_id in avs) else 'off',
            "sensor_lost": sens_rate[int(row.can_id)],
            "disconnected_number": sens_disconnected_times[int(row.can_id)],
            "disconnected_time": int(total_time_sensors_disconnected[int(row.can_id)]),
            "rate": int(sens_rate[int(row.can_id)] / total_time),
            "is_selected": row.is_selected,

        })

    # for i in range(number_of_sensors):
    #     sensor_data_list.append({
    #         'type': 'imu', # imu, loadcell, insole, position,
    #         "sensor_name": "imu0_" + str(i),
    #         "sensor_user_defined_name": "imu_" + str(i),
    #         "connection_state" : "on",
    #         "sensor_lost" : 555,
    #     })

    # for i in range(number_of_sensors):
    #     sensor_data_list.append({
    #         'type': 'emg', # imu, loadcell, insole, position,
    #         "sensor_name": "imu_" + str(i),
    #         "sensor_user_defined_name": "imu_" + str(i),
    #         "connection_state" : "on",
    #         "sensor_lost" : 555,
    #     })

    # # for i in range(number_of_sensors):
    # #     sensor_data_list.append({
    # #         'type': 'loadcell', # imu, loadcell, insole, position,
    # #         "sensor_name": "imu_" + str(i),
    # #         "sensor_user_defined_name": "imu_" + str(i),
    # #         "connection_state" : "on",
    # #         "sensor_lost" : 555,
    # #     })

    # for i in range(number_of_sensors):
    #     sensor_data_list.append({
    #         'type': 'insole', # imu, loadcell, insole, position,
    #         "sensor_name": "insole",
    #         "sensor_user_defined_name": "insole_right",
    #         "connection_state" : "on",
    #         "sensor_lost" : 555,
    #     })
    data = {
        'type': 'sensor_list_response',
        "sensor_list": sensor_data_list,
    }

    await ws.send(json.dumps(data))


async def ready_to_disconnect():
    data = {
        'type': 'disconnect',
        "status": 'ready',
    }
    await ws.send(json.dumps(data))


def get_size(start_path='records'):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(start_path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            # skip if it is symbolic link
            if not os.path.islink(fp):
                total_size += os.path.getsize(fp)

    return total_size  # bytes


async def clear_logs(id):
    files = glob('records/*')
    for f in files:
        file_name = f.split('/')
        file_name = file_name[-1]
        if file_name.startswith(str(id) + '_'):
            os.remove(f)
    data = {
        'type': 'clear_logs',
        "status": 'completed',
    }
    db.execute("DELETE FROM report")
    database.commit()
    await ws.send(json.dumps(data))


async def get_last_comments():
    global comment_list
    # try:
    #     print(sorted(os.listdir(comment_Folder))[-1])
    #     print("file loc",    print(sorted(os.listdir(comment_Folder))[-1]))
    #     data=pd.read_csv(sorted(os.listdir(comment_Folder))[-1])

    #     for index, row in data.iterrows():

    #         comment_list.append({

    #             "TimeStamp": row.TimeStamp,
    #             'Comment': row.Comment,


    #         })
    # except:
    #     pass
    data = {
    'type': 'comment_list',
    "comment_list": comment_list,
}

    await ws.send(json.dumps(data))

async def send_report_list(id):
    db.execute(f"Select * from report where patient_id = {id}")
    reports = db.fetchall()
    patient_log_list = []
    #print("reports",reports)
    for report in reports:
        each = {
            "patient_id": report[1],
            "file_name": report[2],
            "created_at": report[3],
            "duration": report[4],
        }
        patient_log_list.append(each)

    total, used, free = shutil.disk_usage("/")

    log_size = get_size()
    print("size",int(log_size / 1024))
    data = {
        'type': 'patient_report_list',
        "log_size": str(int(log_size / 1024/1024)),
        "total_size": str(int(free /1024/1024)),
        'patient_log_list': patient_log_list
    }
    await ws.send(json.dumps(data))


def linux_set_time(date):
    print("Device time changes are disabled in this portfolio export.")


# rospy.init_node('gui', anonymous=True)

def zero_imedance():
    zero_impedance_command = {
        'assist_algorithm': 'assist_as_needed',
        'left_leg_algorithm': 'zero_impedance',
        'right_leg_algorithm': 'zero_impedance',
        'left_assistive_force': 0,
        'right_assistive_force': 0,
        'left_assistive_time': 0,
        'right_assistive_time': 0,
        'assist_delay_left': 0,
        'assist_delay_right': 0,
        'delta_theta_start': 0,
        'delta_theta_end': 0,
        'epsilon': 0
    }
    publish(zero_impedance_command, 'setting')


async def pinger(websocket, path):
    while True:
        try:
            try:
                pong_waiter = await websocket.ping()
                await asyncio.wait_for(pong_waiter, timeout=5)
            except asyncio.TimeoutError:
                connected.remove(websocket)
                # Set drive mode to zero impedance on reset
                # close_report_file()
                # publish(zero_impedance_command, 'setting')
                print("Timeout Error")
            await asyncio.sleep(1)
        except websockets.exceptions.ConnectionClosed:
            connected.remove(websocket)
            # Set drive mode to zero impedance on reset
            # close_report_file()
            # publish(zero_impedance_command, 'setting')
            print("ConnectionClosed")
            break

async def data_sender_interval(websocket):
    global statusword
    global start_report_time
    while True:
        if websocket in connected:
            data = {
                'type': 'plot',
                'load_cell_right': load_cell_right,
                'load_cell_left': load_cell_left,
                'actual_position_left': actual_position_left,
                'actual_position_right': actual_position_right,
                'statusword': statusword,
                'time': int(time.time() * 1000),
            }

            statusword = 0
            await websocket.send(json.dumps(data))
            await send_sensor_list()
            await get_last_comments()


        else:
            break
        await asyncio.sleep(0.5)


async def socket(websocket, path):
    print("New Connection")
    global ws
    connected.clear()
    connected.add(websocket)
    ws = websocket
    asyncio.ensure_future(pinger(websocket, path))
    asyncio.ensure_future(data_sender_interval(websocket))
    async for message in websocket:
        if message != "pong":
            try:
                parse_data(message)
            except Exception:
                traceback.print_exc()


# control_parameters_publisher = rospy.Publisher('controlParameters', controlParameters, queue_size=10)
# setting_publisher = rospy.Publisher('setting', setting, queue_size=10)
# rospy.Subscriber("drivesFeedBack", drivesFeedBack, get_motor_data)
def w1():
    (logger.Recording())
    #logger2.Recording()
    # logger2.Recording()

def w2():
    asyncio.run(websockets.serve(socket, host="127.0.0.1", port=3000))


if __name__ == "__main__":
    
    param = os.sched_param(os.sched_get_priority_max(os.SCHED_FIFO))
    os.sched_setscheduler(0, os.SCHED_FIFO, param)
    loop = asyncio.get_event_loop()
    try:
        logger_thread = Thread(target=w1)

        # websocket_thread = Thread(target = w2)
        logger_thread.start()
        # websocket_thread.start()
        # asyncio.ensure_future(logger.Recording())
        # asyncio.run(logger.Recording())
        # asyncio.ensure_future(logger.Recording())
        loop.run_until_complete(websockets.serve(socket, host="127.0.0.1", port=3000))
        print("dddd")
        loop.run_forever()
    except KeyboardInterrupt:
        print("Ctrl+C")
    #    rospy.signal_shutdown("Ctrl+C Manual Shutdown")
        print("Received exit, exiting")
        pending_tasks = [
            task for task in asyncio.Task.all_tasks() if not task.done()
        ]
        loop.run_until_complete(asyncio.gather(*pending_tasks))
        loop.close()
        report.close()
        exit()
