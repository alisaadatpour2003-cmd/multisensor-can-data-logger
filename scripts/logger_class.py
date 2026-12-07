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


class Logger:
    def __init__(self):
        self.selected_sensors = []
        self.stop_recording = True
        self.lastRecivedMessage = {}  # key can_id #value time
        self.sensrListPath = os.getenv("HEXA_SENSOR_MANIFEST", "config/sensor_manifest.example.csv")
        self.sensorListDf = pd.read_csv(self.sensrListPath)
        self.imus_canId = []
        self.emgs_canId = []
        self.int_emg_canId = []
        self.insole_canId = []
        self.recordingCsvWriter = {}  # for each can id we have one csv writer
        self.recordingCsvWriterFile = {}
        # setting the path of csv file for recording the data
        self.csv_path = "records/data_log/"
        self.excel_folder_path = "records/excel/"
        self.ids = self.sensorListDf.copy()
        self.others = []
        self.imu_headers_6 = ["TimeStamp", "Acc_Y", "Acc_Z"]
        self.imu_headers_7 = ["TimeStamp", "Gyr_Y", "Gyr_Z", "Acc_X"]
        self.imu_headers_8 = ["TimeStamp", "Roll", "Pitch", "Yaw", "Gyr_X"]
        self.emg_headers = ["TimeStamp", "EMG1", "EMG2", "EMG3", "EMG4"]
        self.insole_headers = ["TimeStamp",
                               "FSR1_1", "FSR1_2", "FSR1_3", "FSR1_4"]
        self.user_defined_name = {}
        self.sensors_rate = {}  # key can_id #value number of recieved messages
        # key can_id #value time of sensors not connected
        self.sensors_disconnected_total_time = {}
        self.sensors_connection_state = {}  # key can_id #value is connected bood
        # key can_id #value is number of disconnection
        self.sensors_disconnected_number = {}
        self.initiate_state_dic()
        self.filename=""
    def get_sensors_disconnectd_times(self):
        return self.sensors_disconnected_number

    def get_sensors_total_time_disconnected(self):
        return self.sensors_disconnected_total_time

    def get_sensors_rate(self):
        return self.sensors_rate

    def get_user_defined_name(self):
        self.sensorListDf
        for index, row in self.sensorListDf.iterrows():
            self.user_defined_name[row.can_id] = row.user_defined_name

    def initiate_state_dic(self):

        for i in range(128):
            self.sensors_rate[i] = 0
            self.sensors_disconnected_number[i] = 0
            self.sensors_connection_state[i] = False
            self.lastRecivedMessage[i] = 0
            self.sensors_disconnected_total_time[i] = 0

        self.get_user_defined_name()

    def csv_to_excel(self):
        last_path = sorted(os.listdir(self.csv_path))
        # writer = pd.ExcelWriter(f"output{last_path[-1]}.xlsx")
        writer = pd.ExcelWriter(self.excel_folder_path+f"output{last_path[-1]}.xlsx")

        # adding all of the csv for to a sheet
        for csv_file in os.listdir(self.csv_path+last_path[-1]):
            # Read the first CSV file into a dataframe
            df = pd.read_csv(self.csv_path + last_path[-1]+"//"+csv_file)
            # maybe we could set sheet_name==available_sensors
            df.to_excel(writer, sheet_name=csv_file[:-4], index=False)
        # Read the second CSV file into a dataframe
        writer.save()

    def create_csv_file(self, experinment_path, selected_can_ids):
        list(set(self.int_emg_canId))
        # reading the csv file and then write the needed  header
        # print("selected can_id " , selected_can_ids)
        for name in selected_can_ids:
            print(self.imus_canId,type(self.imus_canId))
            print(self.emgs_canId,type(self.emgs_canId))
            print(self.insole_canId,type(self.insole_canId))
            
            if (name in str(self.imus_canId)):
                name = float(name)
                name = int(name)
                # for  6 byte data
                filename_1 = self.csv_path+experinment_path+"/"+f"{name}_6.csv"
                # filename_1 = csv_path+experinment_path+"/"+f"{user_defined_name[name]}_6.csv" file name based on user_defined_name
                temp1=["TimeStamp"]
    
                csvfile_1 = open(filename_1, 'w', newline='',buffering=1000000)
                csvwriter_imu_1 = csv.writer(csvfile_1)
                for i in list(element + self.user_defined_name[float(name)] for element in self.imu_headers_6[1:]):
                    temp1.append(i)            
                csvwriter_imu_1.writerow(temp1)
                print("temp1",temp1)

                # csvwriter_imu_1.writerow(imu_headers_6)
                
                self.recordingCsvWriter[str(name) + '_6'] = csvwriter_imu_1
                # saving the writer object for closing it in the future
                self.recordingCsvWriterFile[str(name) + '_6'] = csvfile_1
                # for 7 byte data
                filename_2 = self.csv_path+experinment_path+"/"+f"{name}_7.csv"

                # filename_2 = csv_path+experinment_path+"/"+f"{user_defined_name[name]}_7.csv" file name based on user_defined_name
                csvfile_2 = open(filename_2, 'w', newline='',buffering=1000000)
                csvwriter_imu_2 = csv.writer(csvfile_2)
                # csvwriter_imu_2.writerow(imu_headers_7)
                temp2=["TimeStamp"]
                for i in list(element + self.user_defined_name[float(name)] for element in self.imu_headers_7[1:]):
                    temp2.append(i) 
                print("temp2",temp2)
                csvwriter_imu_2.writerow(temp2)
                self.recordingCsvWriter[str(name) + '_7'] = csvwriter_imu_2
                # saving the writer object
                self.recordingCsvWriterFile[str(name) + '_7'] = csvfile_2
                # for  8 byte data
                temp3=["TimeStamp"]
                for i in list(element + self.user_defined_name[float(name)] for element in self.imu_headers_8[1:]):
                    temp3.append(i)    

                filename_3 = self.csv_path+experinment_path+"/"+f"{name}_8.csv"

                # filename_3 = csv_path+experinment_path+"/"+f"{user_defined_name[name]}_8.csv" file name based on user_defined_name
                csvfile_3 = open(filename_3, 'w', newline='',buffering=1000000)
                csvwriter_imu_3 = csv.writer(csvfile_3)
                # csvwriter_imu_3.writerow(imu_headers_8)
                print("temp3",temp3)

                csvwriter_imu_3.writerow(temp3)#adding headers


                self.recordingCsvWriter[str(name) + '_8'] = csvwriter_imu_3
                # saving the writer object
                self.recordingCsvWriterFile[str(name) + '_8'] = csvfile_3
        # print(sensorListDf.loc[sensorListDf['can_id']==name])
            # print(sensorListDf.loc[sensorListDf['can_id']==name]["type"].values)
        # Define the file name and path
            # for creating csv file for EMGs
            if (float(name) in self.int_emg_canId):
                # filename = csv_path+experinment_path+"/"+f"{user_defined_name[float(name)]}.csv"
                filename = self.csv_path+experinment_path+"/"+f"{name}.csv"

                csvfile_4 = open(filename, 'w', newline='',buffering=1000000)
                csvwriter_emg = csv.writer(csvfile_4)
                temp4=["TimeStamp"]
                # csvwriter_emg.writerow(emg_headers)
                for i in list(element + self.user_defined_name[float(name)] for element in self.emg_headers[1:]):
                    temp4.append(i)    
                print("t4",temp4)
        
                csvwriter_emg.writerow(temp4)
                
                self.recordingCsvWriter[name] = csvwriter_emg
                self.recordingCsvWriterFile[name] = csvfile_4
            # for creating csv file for insoles
            if (float(name) in (self.insole_canId)):
                filename = self.csv_path+experinment_path+"/"+f"{name}.csv"
                # filename = csv_path+experinment_path+"/"+f"{user_defined_name[float(name)]}.csv"
                csvfile_5 = open(filename, 'w', newline='',buffering=1000000)
                temp5=["TimeStamp"]
                for i in list(element + self.user_defined_name[float(name)] for element in self.insole_headers[1:]):
                    temp5.append(i)            
                print("t5",temp5)
                csvwriter_insole = csv.writer(csvfile_5)

                # csvwriter_insole.writerow(insole_headers)
                csvwriter_insole.writerow(temp5)
                self.recordingCsvWriter[name] = csvwriter_insole
                self.recordingCsvWriterFile[name] = csvfile_5
        # print(recordingCsvWriter)

    def merge_csv_files(self):
        last_path = sorted(os.listdir(self.csv_path))[-1]
        csv_files = os.listdir(self.csv_path+last_path)
        print(csv_files)
        df1=pd.read_csv(self.csv_path+last_path+"/"+csv_files[0])
        df2=pd.read_csv(self.csv_path+last_path+"/"+csv_files[1])
        df1['TimeStamp'] = pd.to_datetime(df1['TimeStamp'], unit='s')
        df2['TimeStamp'] = pd.to_datetime(df2['TimeStamp'], unit='s')
        df2 = df2.dropna(how="any")
        df1 = df1.dropna(how="any")

        res=pd.merge_asof(df1, df2, on="TimeStamp")

        for i in range(2,len(csv_files)):
            df=pd.read_csv(self.csv_path+last_path+"/"+csv_files[i])
            df = df.dropna(how="any")
            df['TimeStamp'] = pd.to_datetime(df['TimeStamp'], unit='s')

            res=pd.merge_asof(res, df, on="TimeStamp")

        res = res.set_index('TimeStamp')
        res = res.resample('5L').pad()
        res=res.reset_index()
        res['TimeStamp']=pd.to_datetime(res['TimeStamp'], unit='s').apply(datetime.datetime.timestamp)
        print("Mergred")
        res.to_csv(f"records/{self.filename}.csv", index=False)
        res.to_csv(f"records/{self.filename}.csv", index=False)       
        # res.to_excel(f"records/{last_path}.xlsx", index=False)

    def create_experiment_folder(self, csv_path):
        name = int(time.time())
        os.makedirs(csv_path+'/' + str(name))

        return (str(name))

    def parse_imu_data_8(self, data):

        Roll = int.from_bytes(data[:2], 'big', signed=True) / 100
        Pitch = int.from_bytes(data[2:4], 'big', signed=True) / 100
        Yaw = int.from_bytes(data[4:6], 'big', signed=True) / 100
        Gyr_X = int.from_bytes(data[6:], 'big', signed=True)
        return Roll, Pitch, Yaw, Gyr_X

    def parse_imu_data_7(self, data):

        Gyr_Y = int.from_bytes(data[0:2], 'big', signed=True)
        Gyr_Z = int.from_bytes(data[2:4], 'big', signed=True)
        Acc_X = int.from_bytes(data[4:], 'big', signed=True)
        return Gyr_Y, Gyr_Z, Acc_X

    def parse_imu_data_6(self, data):

        Acc_Y = int.from_bytes(data[:3], 'big', signed=True)
        Acc_Z = int.from_bytes(data[3:], 'big', signed=True)
        return Acc_Y, Acc_Z

    def parse_emg_data(self, data):
        EMG1 = int.from_bytes(data[:2], 'big', signed=False)
        EMG2 = int.from_bytes(data[2:4], 'big', signed=False)
        EMG3 = int.from_bytes(data[4:6], 'big', signed=False)
        EMG4 = int.from_bytes(data[6:], 'big', signed=False)
        return EMG1, EMG2, EMG3, EMG4

    def parse_insole_data(self, data):
        FSR1_1 = int.from_bytes(data[:2], 'little', signed=False)
        FSR1_2 = int.from_bytes(data[2:4], 'little', signed=False)
        FSR1_3 = int.from_bytes(data[4:6], 'little', signed=False)
        FSR1_4 = int.from_bytes(data[6:], 'little', signed=False)
        return FSR1_1, FSR1_2, FSR1_3, FSR1_4

    def parse_loadcell(self, data):
        loadCell0 = data[0] + data[1] * 256
        loadCell1 = data[2] + data[3] * 256
        return loadCell0, loadCell1

    def start_recording(self,input_fileName):

        self.filename=input_fileName
        self.initiate_state_dic()
        # create a new folder
        # create a new path for each time user clicked record
        path = self.create_experiment_folder(self.csv_path)
        print(self.selected_sensors)

        # print("selected Sensors are " , selected_sensors)
        # creating the csv file for each selected sensor
        self.create_csv_file(path, self.selected_sensors)

        time.sleep(0.001)
        self.stop_recording = False

    def stop_recording_procedure(self):
        self.stop_recording = True
        for i in self.recordingCsvWriterFile:
            self.recordingCsvWriterFile[i].close()
            print(i)
        #self.csv_to_excel()
        self.merge_csv_files()
        self.merge_csv_files()

    # time.sleep(0.1)
    # print("scv writer",(recordingCsvWriter))
        # for key in recordingCsvWriter:
        #  recordingCsvWriter[key]

        # merge csv files ...

    def get_available_sensors(self):
        self.updateSensorsList()
        avs = []
        for index, row in self.sensorListDf.iterrows():
            sensor_id = int(row.can_id)
            if sensor_id in self.lastRecivedMessage.keys():
                delta_time = time.time() - self.lastRecivedMessage[sensor_id]
                # print(delta_time)
                if delta_time < 1:
                    # print("available")
                    avs.append(row.can_id)
        return avs

    def set_selected_sensors(self, ssonsors_ids):
        # print("set selected sensors to " , ssonsors_ids)
        # print()
        # for i in range(len(ss)):
        #     ss[i] = int(ss[i])

        self.initiate_state_dic()
        self.selected_sensors = ssonsors_ids

    def updateSensorsList(self):
        self.insole_canId = []
        self.emgs_canId = []
        self.imus_canId = []
        self.int_emg_canId = []
        self.sensorListDf = pd.read_csv(self.sensrListPath)
        for index, row in self.sensorListDf.iterrows():
            if row.type == "imu":
                self.imus_canId.append(row.can_id)
                for id in literal_eval(row.other_ids):
                    # print(row.can_id)
                    self.imus_canId.append(id)
            # todo for other sensors check other can id
            if row.type == "emg":
                self.emgs_canId.append(row.can_id)
                self.int_emg_canId.append(int(row.can_id))
                for id in literal_eval(row.other_ids):
                    # print(row.can_id)
                    self.emgs_canId.append(id)
            if row.type == "insole":
                self.insole_canId.append(row.can_id)
                for id in literal_eval(row.other_ids):
                    # print(row.can_id)
                    self.insole_canId.append(id)

    def get_disconnected_comment(self, sensor_id):

        return sensor_id

    def Recording(self):

        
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
        self.updateSensorsList()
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
        for x, y in list(enumerate(self.ids['other_ids'])):
            self.others.append(y)
        #

        #

        while True:
            # read can packet
            # parse data base on can id
            # save data to individual csv file
            # log the fps of each sensors and data lost

            msg = bus.recv(None)

            
            
            self.sensors_rate[msg.arbitration_id] += 1 
            prev_state = self.sensors_connection_state[msg.arbitration_id]
            
            self.sensors_connection_state[msg.arbitration_id] = ((time.time() - self.lastRecivedMessage[msg.arbitration_id]) < 1)
            
            if(prev_state == True) and (self.sensors_connection_state[msg.arbitration_id] == False):
                self.sensors_disconnected_number[msg.arbitration_id] += 1
                self.sensors_disconnected_total_time[msg.arbitration_id] += time.time() - self.lastRecivedMessage[msg.arbitration_id]
                print("disconnected",msg.arbitration_id,self.selected_sensors)
                self.get_disconnected_comment(msg.arbitration_id)
            # print(prev_state, sensors_connection_state[msg.arbitration_id]) 
            if(prev_state == False) and (self.sensors_connection_state[msg.arbitration_id] == True) and self.lastRecivedMessage[msg.arbitration_id] != 0:
                self.sensors_disconnected_total_time[msg.arbitration_id] += time.time() - self.lastRecivedMessage[msg.arbitration_id]
            
            self.lastRecivedMessage[msg.arbitration_id] = msg.timestamp
            
            # print(msg.arbitration_id, msg.timestamp)
            if self.stop_recording:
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
            # print(selected_sensors)
            if not str(float(msg.arbitration_id)) in self.selected_sensors:  # this only works for IMU
                if (not str((msg.arbitration_id)) in self.others):  # chech if the id is in other_ids
                    continue
            # print(msg.arbitration_id)
            # it was if ((msg.arbitration_id)) in selected_sensors:
            if (float(msg.arbitration_id)) in self.imus_canId:

            # print(parse_imu_data(msg.data))
            # print(recordingCsvWriter.keys())
                if (len(msg.data) == 6):
                    p_data = self.parse_imu_data_6(msg.data)
                    # print(p_data)
                    # print(parse_imu_data_6(msg.data))
                    # msg.timestamp
                    self.recordingCsvWriter[str(msg.arbitration_id) + '_6'].writerow([msg.timestamp, p_data[0], p_data[1]])

                if (len(msg.data) == 7):
                    p_data = self.parse_imu_data_7(msg.data)
                    # print(p_data)
                    # print(parse_imu_data_7(msg.data))
                    self.recordingCsvWriter[str(msg.arbitration_id) + '_7'].writerow(
                        [msg.timestamp, p_data[0], p_data[1], p_data[2]])
                if (len(msg.data) == 8):
                    p_data = self.parse_imu_data_8(msg.data)
                    # print(p_data)
                    # print(parse_imu_data_8(msg.data))
                    self.recordingCsvWriter[str(msg.arbitration_id) + '_8'].writerow(
                        [msg.timestamp, p_data[0], p_data[1], p_data[2], p_data[3]])
            if (float(msg.arbitration_id)) in self.int_emg_canId:
                p_data = self.parse_emg_data(msg.data)
                self.recordingCsvWriter[str(float(msg.arbitration_id))].writerow(
                    [msg.timestamp, p_data[0], p_data[1], p_data[2], p_data[3]])
            if (float(msg.arbitration_id)) in self.insole_canId:
                p_data = self.parse_insole_data(msg.data)
                self.recordingCsvWriter[str(float(msg.arbitration_id))].writerow(
                    [msg.timestamp, p_data[0], p_data[1], p_data[2], p_data[3]])
            time.sleep(0.0001)


    # def stop_recording():
    #     pass


    # Recording()
