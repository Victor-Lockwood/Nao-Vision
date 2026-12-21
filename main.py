import robot
import os
import sys
import argparse


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('-ip', default='192.168.1.3')
    parser.add_argument('-port', default=9559)

    args = parser.parse_args()

    ip = args.ip
    port = args.port
    password = os.getenv("ROBOT_PASS")

    try:
        nao = robot.Robot(ip, port, password)
        input("Press enter to exit...")
        nao.exit()
    except RuntimeError:
        print(f"Can't connect to Nao at {ip} on port {port}.")
        sys.exit(1)

