from time import sleep
import time 
import can
bus = can.Bus(interface='socketcan', channel='can0',
                  receive_own_messages=False)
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

while 1:
        msg = bus.recv(None)
        if (len(msg.data) == 6):
                p_data = parse_imu_data_6(msg.data)
                    # print(p_data)
                    # print(parse_imu_data_6(msg.data))
                    # msg.timestamp
                print(p_data)
        if (len(msg.data) == 7):
                p_data = parse_imu_data_7(msg.data)
                print(p_data)
        if (len(msg.data) == 8):
                p_data = parse_imu_data_8(msg.data)
                print(p_data)

        time.sleep(0.0001)             
