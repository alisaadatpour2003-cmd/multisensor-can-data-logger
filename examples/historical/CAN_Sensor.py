import can
from time import sleep


def main():
    bus = can.Bus(interface='socketcan',channel='can0',receive_own_messages=False)

    try:
        while True:

            msg = bus.recv(None)
            try:
                #CAN ID ha baiad moshkhas shavad
                if msg.arbitration_id == 0x1B2:
                    print(msg)

                if msg.arbitration_id == 0x1B3:
                    print(msg)

                if msg.arbitration_id == 0x1B4:
                    print(msg)

                if msg.arbitration_id == 0x1B5:
                    print(msg)

            except AttributeError:
                print("Nothing received this time")

            sleep(0.2)

    except KeyboardInterrupt:
        print("Program Exited")
    except can.CanError:
        print("Message NOT sent")

    bus.shutdown()


if __name__ == '__main__':
    #main()
    bus = can.Bus(interface='socketcan',channel='can0',receive_own_messages=False)

