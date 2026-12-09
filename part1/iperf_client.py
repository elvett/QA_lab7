#!/usr/bin/env python3
"""Lab 7, part 1: run an iperf3 client from Python via subprocess and parse its output.

The iperf3 server is started manually in another terminal:  iperf3 -s
Usage:  python3 iperf_client.py <server_ip> [-p PORT] [-t SEC] [-b BITRATE]

Test TC-IPERF-01: every interval must have Transfer > 2 MBytes and Bitrate > 20 Mbits/sec.
Exit code: 0 - PASS, 1 - FAIL, 2 - client error.
"""
import argparse
import subprocess
import sys

import parser

TRANSFER_MIN = 2    # MBytes
BITRATE_MIN = 20    # Mbits/sec

server_ip = '127.0.0.1'


def client(server_ip, port=5201, duration=10, bitrate=None):
    """
    Connects iperf3 client to the server.

    :param server_ip: address of the iperf3 server
    :return: (stdout, stderr) of the iperf3 client
    """
    cmd = ['iperf3', '-c', server_ip, '-p', str(port), '-t', str(duration), '-i', '1']
    if bitrate:
        cmd += ['-b', bitrate]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stdout, stderr = proc.communicate()
    return stdout, stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('server_ip', nargs='?', default=server_ip)
    ap.add_argument('-p', '--port', type=int, default=5201)
    ap.add_argument('-t', '--time', type=int, default=10)
    ap.add_argument('-b', '--bitrate', help='limit client bitrate, e.g. 10M')
    args = ap.parse_args()

    result, error = client(args.server_ip, args.port, args.time, args.bitrate)
    if error:
        print(error, end='')
        sys.exit(2)

    result_list = parser.parser(result)
    passed = []
    failed = []
    for value in result_list:
        if value['Transfer'] > TRANSFER_MIN and value['Bitrate'] > BITRATE_MIN:
            passed.append(value)
        else:
            failed.append(value)

    print(f'Intervals with Transfer > {TRANSFER_MIN} MBytes and Bitrate > {BITRATE_MIN} Mbits/sec:')
    for value in passed:
        print(' ', value)
    if failed:
        print('Intervals below the threshold:')
        for value in failed:
            print(' ', value)

    ok = bool(result_list) and not failed
    print(f'\nTC-IPERF-01: {"PASS" if ok else "FAIL"} '
          f'({len(passed)}/{len(result_list)} intervals meet the criteria)')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
