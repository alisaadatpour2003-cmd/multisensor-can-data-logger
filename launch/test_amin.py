from driver import driver
import threading
import math
import time
import os



#motor1 = driver('can0', 0x2, 0x0)
motor2 = driver('can0', 0x2, 0x1, 0x0)
#motor2.reset_can(0)
#motor2.reset_can(1)

#motor1.disable()
motor2.disable()
time.sleep(0.5)
#motor1.enable()
motor2.enable()
time.sleep(0.5)
#motor1.send_cmd(0, 0, 0, 0, 0)
motor2.send_cmd(0, 0, 0, 0, 0, 0)
time.sleep(0.5)
motor2.send_cmd(0, 0, 0, 0, 0, 1)
time.sleep(0.5)
motor2.set_zero_pos()
time.sleep(0.5)
#threading.Thread(target=motor1.recv_feedback).start()
threading.Thread(target=motor2.recv_feedback).start()
#threading.Thread(target=motor2.recv_feedback2).start()
for i in range (10000000):
    #motor2.send_cmd(i / 10.0,0, 1, 1, 0, 0)
    d_p0 = 50.2 * math.sin(i * math.pi / 1000.0) #+ 2.2 * math.cos(i * math.pi / 100.0)
    d_p1 = 40.2 * math.sin(i * math.pi / 1000.0 + (math.pi / 2.0))# - 3.2 * math.sin(i * math.pi / 100.0)
    
    # d_p0 = 8
    # d_p1 = 8
    
    motor2.send_cmd(d_p0, 0, 1, 1, 0, 0)
    #time.sleep(0.01)
    #motor2.send_cmd(i / 10.0,0, 1, 1, 0, 1)
    motor2.send_cmd(d_p1, 0, 1, 1, 0, 1)
    if i % 200 == 0:
        print(i, motor2.p0, d_p0 , motor2.p1, d_p1)
    time.sleep(0.001)
    #print(i)
    
    
motor2.send_cmd(0, 0, 0, 0, 0, 0)
time.sleep(0.1)
motor2.send_cmd(0, 0, 0, 0, 0, 0)
time.sleep(0.1)
motor2.disable()
exit()



for i in range(500):
    #motor1.send_cmd(0, 0, 0, 0, 1 * math.sin(i * math.pi / 1000))
    motor2.send_cmd(5 * math.sin(i * math.pi / 1000),0, 1, 1, 0, 0)
    motor2.send_cmd(5 * math.sin(i * math.pi / 1000),0, 1, 1, 0, 1)
    time.sleep(0.05)
    print(motor2.v, ',', sep='')

# for _ in range(1000):
#     try:
#         motor1.send_cmd(0, 0, 0, 0, 0)
#         motor2.send_cmd(0, 0, 0, 0, 0)

#         if abs(motor2.p) - abs(motor1.p) > 1:
#             motor2.send_cmd(0, 0, 0, 0, 1)
#         elif abs(motor2.p) - abs(motor1.p) < -1:
#             motor2.send_cmd(0, 0, 0, 0, -1)
#         else:
#             motor2.send_cmd(0, 0, 0, 0, 0.5)

#     except Exception as e:
#         pass

#     time.sleep(0.005)

#motor1.send_cmd(0, 0, 0, 0, 0)
motor2.send_cmd(0, 0, 0, 0, 0, 0)
motor2.send_cmd(0, 0, 0, 0, 0, 0)
#motor1.disable()
motor2.disable()
