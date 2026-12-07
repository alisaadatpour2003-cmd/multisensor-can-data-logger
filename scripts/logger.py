from re import L
from turtle import pu
import pandas as pd

#!/usr/bin/env python3
# import rospy
import can
from time import sleep
import time
import os
import pandas as pd
import time
import csv
import datetime
import glob
import numpy as np
from ast import literal_eval
selected_sensors = []
stop_recording = True
lastRecivedMessage = {}  # key can_id #value time
sensrListPath = os.getenv("HEXA_SENSOR_MANIFEST", "config/sensor_manifest.example.csv")
comment_path="records/comments/"
comment_Folder="records/comments/"
sensorListDf = pd.read_csv(sensrListPath)
imus_canId = []
emgs_canId = []
int_emg_canId=[]
insole_canId = []
recordingCsvWriter = {}  # for each can id we have one csv writer
recordingCsvWriterFile = {}
# setting the path of csv file for recording the data
csv_path = "records/data_log/"
excel_folder_path= "records/excel/"
ids = sensorListDf.copy()
Other_ids = []
imu_headers_6 = ["TimeStamp", "Acc_Y", "Acc_Z"]
imu_headers_7 = ["TimeStamp", "Gyr_Y", "Gyr_Z", "Acc_X"]
imu_headers_8 = ["TimeStamp", "Roll", "Pitch", "Yaw", "Gyr_X"]
emg_headers_1 = ["TimeStamp", "EMG1", "EMG2", "EMG3", "EMG4"]
emg_headers_2 = ["TimeStamp", "EMG5", "EMG6", "EMG7", "EMG8"]
emg_headers_3 = ["TimeStamp", "EMG9", "EMG10", "EMG11", "EMG12"]
insole_headers = ["TimeStamp", "FSR1_1", "FSR1_2", "FSR1_3", "FSR1_4"]
output_filename=''
user_defined_name={}
sensors_rate = {} #key can_id #value number of recieved messages
sensors_disconnected_total_time = {}#key can_id #value time of sensors not connected
sensors_connection_state = {}#key can_id #value is connected bood
sensors_disconnected_number = {}#key can_id #value is number of disconnectio 
comment_writer=[]
comment_writer_object=[]
#EMG
isEmgInitiated = False
lastChangeInEMGTime = {}
lastEMGVlues = {}

    
def get_sensors_disconnectd_times():
    return sensors_disconnected_number

def get_sensors_total_time_disconnected():
    return sensors_disconnected_total_time

def get_sensors_rate():
    return sensors_rate
def get_user_defined_name():
    global sensorListDf
    for index, row in sensorListDf.iterrows():
        user_defined_name[row.can_id]=row.user_defined_name

#initiate dicts
def initiate_state_dic():

    for i in range(128):
        sensors_rate[i] = 0
        sensors_disconnected_number[i] = 0
        sensors_connection_state[i] = False
        lastRecivedMessage[i] = 0
        sensors_disconnected_total_time[i] = 0

    get_user_defined_name()


initiate_state_dic()

# def parser_imu_data_channel():
def create_comment_file(name):#Here name is the same as the name for the merged file 
    global comment_writer
    global comment_writer_object
    csvfile = open(comment_path+"Comment_"+name, 'w', newline='',buffering=1000000)
    comment_writer = csv.writer(csvfile)
    comment_writer.writerow(["TimeStamp","Comment"])
    comment_writer_object=csvfile #for closing it in the future
def add_comment(comment):
    print("commentttt",comment)
    comment_writer.writerow([datetime.datetime.now(),comment])    
def close_comment_file():
    global comment_writer_object
    comment_writer_object.close()
def csv_to_excel():
    last_path = sorted(os.listdir(csv_path))
    # writer = pd.ExcelWriter(f"output{last_path[-1]}.xlsx")
    writer = pd.ExcelWriter(excel_folder_path+f"output{last_path[-1]}.xlsx")

    # adding all of the csv for to a sheet
    for csv_file in os.listdir(csv_path+last_path[-1]):
        # Read the first CSV file into a dataframe
        df = pd.read_csv(csv_path + last_path[-1]+"//"+csv_file)
        # maybe we could set sheet_name==available_sensors
        df.to_excel(writer, sheet_name=csv_file[:-4], index=False)
    # Read the second CSV file into a dataframe
    writer.save()


# create csv for each sensor and experinment_path is for getting the current path
def create_csv_file(experinment_path, selected_can_ids):
    list(set(int_emg_canId))
    # reading the csv file and then write the needed  header
    # print("selected can_id " , selected_can_ids)
    for name in selected_can_ids:
        print('Nmae',name)
        if (name in str(imus_canId)):
            name = float(name)
            name = int(name)
            # for  6 byte data
            filename_1 = csv_path+experinment_path+"/"+f"{name}_6.csv"
            # filename_1 = csv_path+experinment_path+"/"+f"{user_defined_name[name]}_6.csv" file name based on user_defined_name
            temp1=["TimeStamp"]
 
            csvfile_1 = open(filename_1, 'w', newline='',buffering=1000000)
            csvwriter_imu_1 = csv.writer(csvfile_1)
            for i in list(element + user_defined_name[float(name)] for element in imu_headers_6[1:]):
                temp1.append(i)            
            csvwriter_imu_1.writerow(temp1)
            print("temp1",temp1)

            # csvwriter_imu_1.writerow(imu_headers_6)
            
            recordingCsvWriter[str(name) + '_6'] = csvwriter_imu_1
            # saving the writer object for closing it in the future
            recordingCsvWriterFile[str(name) + '_6'] = csvfile_1
            # for 7 byte data
            filename_2 = csv_path+experinment_path+"/"+f"{name}_7.csv"

            # filename_2 = csv_path+experinment_path+"/"+f"{user_defined_name[name]}_7.csv" file name based on user_defined_name
            csvfile_2 = open(filename_2, 'w', newline='',buffering=1000000)
            csvwriter_imu_2 = csv.writer(csvfile_2)
            # csvwriter_imu_2.writerow(imu_headers_7)
            temp2=["TimeStamp"]
            for i in list(element + user_defined_name[float(name)] for element in imu_headers_7[1:]):
                temp2.append(i) 
            print("temp2",temp2)
            csvwriter_imu_2.writerow(temp2)
            recordingCsvWriter[str(name) + '_7'] = csvwriter_imu_2
            # saving the writer object
            recordingCsvWriterFile[str(name) + '_7'] = csvfile_2
            # for  8 byte data
            temp3=["TimeStamp"]
            for i in list(element + user_defined_name[float(name)] for element in imu_headers_8[1:]):
                temp3.append(i)    

            filename_3 = csv_path+experinment_path+"/"+f"{name}_8.csv"

            # filename_3 = csv_path+experinment_path+"/"+f"{user_defined_name[name]}_8.csv" file name based on user_defined_name
            csvfile_3 = open(filename_3, 'w', newline='',buffering=1000000)
            csvwriter_imu_3 = csv.writer(csvfile_3)
            # csvwriter_imu_3.writerow(imu_headers_8)
            print("temp3",temp3)

            csvwriter_imu_3.writerow(temp3)#adding headers


            recordingCsvWriter[str(name) + '_8'] = csvwriter_imu_3
            # saving the writer object
            recordingCsvWriterFile[str(name) + '_8'] = csvfile_3
    # print(sensorListDf.loc[sensorListDf['can_id']==name])
        # print(sensorListDf.loc[sensorListDf['can_id']==name]["type"].values)
    # Define the file name and path
        # for creating csv file for EMGs
        if (float(name) in int_emg_canId):
            print(name,"ya Ali")
            # filename = csv_path+experinment_path+"/"+f"{user_defined_name[float(name)]}.csv"
            filename = csv_path+experinment_path+"/"+f"{name}.csv"

            csvfile_4 = open(filename, 'w', newline='',buffering=1000000)
            csvwriter_emg = csv.writer(csvfile_4)
            # temp4=["TimeStamp"]
            # # csvwriter_emg.writerow(emg_headers)
            # for i in list(element + user_defined_name[float(name)] for element in emg_headers[1:]):
            #     temp4.append(i)    
            # print("t4",temp4)
            if(int(float(name))==10):
                csvwriter_emg.writerow(emg_headers_1)
            if(int(float(name))==11):
                csvwriter_emg.writerow(emg_headers_2)
            if(int(float(name))==12):
                csvwriter_emg.writerow(emg_headers_3)            
            recordingCsvWriter[name] = csvwriter_emg
            recordingCsvWriterFile[name] = csvfile_4
        # for creating csv file for insoles
        if (float(name) in (insole_canId)):
            filename = csv_path+experinment_path+"/"+f"{name}.csv"
            # filename = csv_path+experinment_path+"/"+f"{user_defined_name[float(name)]}.csv"
            csvfile_5 = open(filename, 'w', newline='',buffering=1000000)
            temp5=["TimeStamp"]
            for i in list(element + user_defined_name[float(name)] for element in insole_headers[1:]):
                temp5.append(i)            
            print("t5",temp5)
            csvwriter_insole = csv.writer(csvfile_5)

            # csvwriter_insole.writerow(insole_headers)
            csvwriter_insole.writerow(temp5)
            recordingCsvWriter[name] = csvwriter_insole
            recordingCsvWriterFile[name] = csvfile_5
    # print(recordingCsvWriter)

def merge_csv_files():
    last_path = sorted(os.listdir(csv_path))[-1]
    csv_files = os.listdir(csv_path+last_path)
    print(csv_files)
    print("len",len(csv_files))
    if(len(csv_files)>=2):
        df1=pd.read_csv(csv_path+last_path+"/"+csv_files[0])
        df2=pd.read_csv(csv_path+last_path+"/"+csv_files[1])
        df1['TimeStamp'] = pd.to_datetime(df1['TimeStamp'], unit='s')
        df2['TimeStamp'] = pd.to_datetime(df2['TimeStamp'], unit='s')
        df2 = df2.dropna(how="any")
        df1 = df1.dropna(how="any")

        res=pd.merge_asof(df1, df2, on="TimeStamp")

        for i in range(2,len(csv_files)):
            df=pd.read_csv(csv_path+last_path+"/"+csv_files[i])
            df = df.dropna(how="any")
            df['TimeStamp'] = pd.to_datetime(df['TimeStamp'], unit='s')

            res=pd.merge_asof(res, df, on="TimeStamp")

        res = res.set_index('TimeStamp')
        res = res.resample('1L').mean().interpolate()
        res = res.dropna()
        columns = res.columns
        sorted_columns = sorted(columns, key=lambda col: col.split('_')[-1:-4])

# Create a new DataFrame with sorted columns
        res = res[sorted_columns]
        res=res.reset_index()
        res['TimeStamp']=pd.to_datetime(res['TimeStamp'], unit='s').apply(datetime.datetime.timestamp)
        print("Mergred")
        res.to_csv(f"records/{output_filename}", index=False)
        res.to_csv(f"records/{output_filename}", index=False)       
    else : 
        df=pd.read_csv(csv_path+last_path+"/"+csv_files[0])
        df.to_csv(f"records/{output_filename}", index=False)
        df.to_csv(f"records/{output_filename}", index=False) 
        print("Merged")     
    # res.to_excel(f"records/{last_path}.xlsx", index=False)
# create another folder for each time the user click the record button
def create_experiment_folder(csv_path):
    name = int(time.time())
    os.makedirs(csv_path+'/' + str(name))

    return (str(name))


def parse_imu_data_8(data):

    Roll = int.from_bytes(data[:2], 'big', signed=True) / 100
    Pitch = int.from_bytes(data[2:4], 'big', signed=True) / 100
    Yaw = int.from_bytes(data[4:6], 'big', signed=True) / 100
    Gyr_X = int.from_bytes(data[6:], 'big', signed=True)
    return Roll, Pitch, Yaw, Gyr_X


def parse_imu_data_7(data):

    Gyr_Y = int.from_bytes(data[0:2], 'big', signed=True)
    Gyr_Z = int.from_bytes(data[2:4], 'big', signed=True)
    Acc_X = int.from_bytes(data[4:], 'big', signed=True)
    return Gyr_Y, Gyr_Z, Acc_X


def parse_imu_data_6(data):

    Acc_Y = int.from_bytes(data[:3], 'big', signed=True)
    Acc_Z = int.from_bytes(data[3:], 'big', signed=True)
    return Acc_Y, Acc_Z


def parse_emg_data(data):
    EMG1 = int.from_bytes(data[:2], 'big', signed=False)
    EMG2 = int.from_bytes(data[2:4], 'big', signed=False)
    EMG3 = int.from_bytes(data[4:6], 'big', signed=False)
    EMG4 = int.from_bytes(data[6:], 'big', signed=False)
    return EMG1, EMG2, EMG3, EMG4


def parse_insole_data(data):
    # print("insole",data)
    FSR1_1 = int.from_bytes(data[:2], 'little', signed=False)
    FSR1_2 = int.from_bytes(data[2:4], 'little', signed=False)
    FSR1_3 = int.from_bytes(data[4:6], 'little', signed=False)
    FSR1_4 = int.from_bytes(data[6:], 'little', signed=False)
    return FSR1_1, FSR1_2, FSR1_3, FSR1_4


def parse_loadcell(data):
    loadCell0 = data[0] + data[1] * 256
    loadCell1 = data[2] + data[3] * 256
    return loadCell0, loadCell1


def start_recording(input_fileName):
    global stop_recording

    global output_filename
    output_filename= input_fileName
    initiate_state_dic()
    # create a new folder
    # create a new path for each time user clicked record
    path = create_experiment_folder(csv_path)
    print(selected_sensors)

    # print("selected Sensors are " , selected_sensors)
    # creating the csv file for each selected sensor
    create_csv_file(path, selected_sensors)

    time.sleep(0.001)
    stop_recording = False


def stop_recording_procedure():
    global stop_recording
    stop_recording = True
    for i in recordingCsvWriterFile:
        recordingCsvWriterFile[i].close()
        print(i)

    merge_csv_files()
    csv_to_excel()
   # time.sleep(0.1)
   # print("scv writer",(recordingCsvWriter))
    # for key in recordingCsvWriter:
    #  recordingCsvWriter[key]

    # merge csv files ...


def get_available_sensors():
    global sensorListDf
    updateSensorsList()
    avs = []
    for index, row in sensorListDf.iterrows():
        sensor_id = int(row.can_id)

        if row.can_id in lastChangeInEMGTime.keys():
            # print(time.time(), lastChangeInEMGTime[row.can_id])
            delta_time = time.time() - lastChangeInEMGTime[row.can_id]
            # print(delta_time,"deltatime")
            # delta_time = time.time() - lastRecivedMessage[sensor_id]
            if delta_time < 1:
                print("available")
                avs.append(row.can_id)
        elif sensor_id in lastRecivedMessage.keys():
            delta_time = time.time() - lastRecivedMessage[sensor_id]
            # print(delta_time)
            if delta_time < 1:
                # print(delta_time,"delta_time")

                # print("available")
                avs.append(row.can_id)
    # print(avs)
    return avs



# def update_sensors_state():
#     global sensorListDf
#     global sensors_connection_state
#     for index, row in sensorListDf.iterrows():
#         sensor_id = int(row.can_id)
#         if sensor_id in lastRecivedMessage.keys():
#             delta_time = time.time() - lastRecivedMessage[sensor_id]
            
#             sensors_connection_state[row.can_id] = (delta_time < 1)
                

def set_selected_sensors(ssonsors_ids):
    # print("set selected sensors to " , ssonsors_ids)
    global selected_sensors
    # print()
    # for i in range(len(ss)):
    #     ss[i] = int(ss[i])
    
    initiate_state_dic()
    selected_sensors = ssonsors_ids


def updateSensorsList():
    global insole_canId, emgs_canId, imus_canId,int_emg_canId,lastEMGVlues,lastChangeInEMGTime,isEmgInitiated
    insole_canId = []
    emgs_canId = []
    imus_canId = []
    int_emg_canId=[]
    sensorListDf = pd.read_csv(sensrListPath)
    for index, row in sensorListDf.iterrows():
        
        if row.type == "imu":
            imus_canId.append(row.can_id)
            for id in literal_eval(row.other_ids):
                # print(row.can_id)
                imus_canId.append(id)
        # todo for other sensors check other can id
        if row.type == "emg":
            # print(row.can_id,"can_id")
            emgs_canId.append(row.can_id)
            int_emg_canId.append(int(row.can_id))
            # print(type(row.other_ids))
            if row.other_ids!="[]":
                for id in literal_eval(row.other_ids):
                    # print(row.can_id)
                    # print(id)
                    emgs_canId.append(id)
                    print("emg other id ")
            if not isEmgInitiated:
                lastEMGVlues[row.can_id] = 0
                lastChangeInEMGTime[row.can_id] = 0
        if row.type == "insole":
            insole_canId.append(row.can_id)
            for id in literal_eval(row.other_ids):
                # print(row.can_id)
                insole_canId.append(id)
    isEmgInitiated = True
            

    # print(lastEMGVlues,"lastEMGVlues")
    # print(lastChangeInEMGTime,"int_emg_canId")

def get_disconnected_comment(sensor_id):
    
    return sensor_id
def Recording():
    global selected_sensors
    global lastRecivedMessage
    global sensors_connection_state
    global lastChangeInEMGTime
    global lastEMGVlues
    print("start recording")
    # filter can base on sensor id
    # and define can network parameters
    # param = os.sched_param(os.sched_get_priority_max(os.SCHED_FIFO))
    # os.sched_setscheduler(0, os.SCHED_FIFO, param)

    # lastMassageSentToRos = 0
    bus = can.Bus(interface='socketcan', channel='can0',
                  receive_own_messages=False)
    # can_filters = []
    # #first update sensors list
    updateSensorsList()
    # for index, row in sensorListDf.iterrows():
    #     can_filters.append({s
    #         "can_id" : row.can_id,
    #         "can_mask" : 0xf,
    #         "extended" : False
    #     })
    #     for id in row.other_ids:
    #         can_filters.append({
    #             "can_id" : id,
    #             "can_mask" : 0xf,
    #             "extended" : False
    #         })
    # bus.set_filters(can_filters)
    # other ids
    for x, y in list(enumerate(ids['other_ids'])):
        Other_ids.append(y)


    while True:
        # read can packet
        # parse data base on can id
        # save data to individual csv file
        # log the fps of each sensors and data lost

        msg = bus.recv(None)

        
        sensors_rate[msg.arbitration_id] += 1 
        prev_state = sensors_connection_state[msg.arbitration_id]
        
        sensors_connection_state[msg.arbitration_id] = ((time.time() - lastRecivedMessage[msg.arbitration_id]) < 1)
        
        if(prev_state == True) and (sensors_connection_state[msg.arbitration_id] == False):
            sensors_disconnected_number[msg.arbitration_id] += 1
            sensors_disconnected_total_time[msg.arbitration_id] += time.time() - lastRecivedMessage[msg.arbitration_id]
            print("disconnected",msg.arbitration_id,selected_sensors)
            get_disconnected_comment(msg.arbitration_id)
        # print(prev_state, sensors_connection_state[msg.arbitration_id]) 
        if(prev_state == False) and (sensors_connection_state[msg.arbitration_id] == True) and lastRecivedMessage[msg.arbitration_id] != 0:
            sensors_disconnected_total_time[msg.arbitration_id] += time.time() - lastRecivedMessage[msg.arbitration_id]
        
        lastRecivedMessage[msg.arbitration_id] = msg.timestamp
        
        # print(msg.arbitration_id, msg.timestamp)
        if stop_recording:
            continue
        # print(msg.arbitration_id)
        # if msg.arbitration_id == 292 and len(msg.data) == 8:
        #     loadCell0, loadCell1 = parse_loadcell(msg.data)
        # print(time.time(),  msg.timestamp)
        # get_available_sensors()
        # print(time.time(),  msg.timestamp)
        # if msg.arbitration_id == 293 and len(msg.data) == 4:
        #         loadCell0, loadCell1 = parse_loadcell(msg.data)

        # print(msg.arbitration_id in imus_canId)

        # print("id",str(float(msg.arbitration_id)))
        # if(str(float(msg.arbitration_id))=="4.0"):
        # #   print("4 is here")
        # if(str(float(msg.arbitration_id))!="4.0"):
        #     #    print("not4 ")
        # print(msg.arbitration_id)
        # print(Other_ids)
        # print(selected_sensors)
        if not str(float(msg.arbitration_id)) in selected_sensors:  # this only works for IMU
            if (not str((msg.arbitration_id)) in Other_ids):  # chech if the id is in other_ids
                continue
        # print(msg.arbitration_id)
        # it was if ((msg.arbitration_id)) in selected_sensors:
        if (float(msg.arbitration_id)) in imus_canId:

           # print(parse_imu_data(msg.data))
           # print(recordingCsvWriter.keys())
            if (len(msg.data) == 6):
                p_data = parse_imu_data_6(msg.data)
                # print(p_data)
                # print(parse_imu_data_6(msg.data))
                # msg.timestamp
                recordingCsvWriter[str(msg.arbitration_id) + '_6'].writerow([msg.timestamp, p_data[0], p_data[1]])

            if (len(msg.data) == 7):
                p_data = parse_imu_data_7(msg.data)
                # print(p_data)
                # print(parse_imu_data_7(msg.data))
                recordingCsvWriter[str(msg.arbitration_id) + '_7'].writerow([msg.timestamp, p_data[0], p_data[1], p_data[2]])
            if (len(msg.data) == 8):
                p_data = parse_imu_data_8(msg.data)
                # print(p_data)
                # print(parse_imu_data_8(msg.data))
                recordingCsvWriter[str(msg.arbitration_id) + '_8'].writerow([msg.timestamp, p_data[0], p_data[1], p_data[2], p_data[3]])
        # if float(msg.arbitration_id in emgs_canId):
            # print("salam be roye mahet")    
        # print(msg.arbitration_id)    
        if float(msg.arbitration_id) in int_emg_canId:
            
            p_data = parse_emg_data(msg.data)
            recordingCsvWriter[str(float(msg.arbitration_id))].writerow(
                [msg.timestamp, p_data[0], p_data[1], p_data[2], p_data[3]])
            for i, data in enumerate(p_data):
                lastValue = lastEMGVlues[msg.arbitration_id + (i / 10)]
                lastEMGVlues[msg.arbitration_id + (i / 10)] = data
                # print(msg.arbitration_id + (i / 10) , lastValue, data)
                if lastValue != data:
                    lastChangeInEMGTime[msg.arbitration_id + (i / 10)] = msg.timestamp
                    # print("updated " )

        if (float(msg.arbitration_id)) in insole_canId:
            p_data = parse_insole_data(msg.data)
            recordingCsvWriter[str(float(msg.arbitration_id))].writerow(
                [msg.timestamp, p_data[0], p_data[1], p_data[2], p_data[3]])
        time.sleep(0.0001)


# def stop_recording():
#     pass


# Recording()
