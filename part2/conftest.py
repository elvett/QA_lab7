"""Fixtures for the iperf3 test: the server is started over SSH (paramiko), the client via subprocess.

Server address and SSH credentials are NOT stored in the code: they are read from config.ini
(next to this file, excluded from git; see config.example.ini). Any value can be overridden
on the command line, e.g.  pytest -v --server-ip 192.168.31.144 --ssh-port 8022
"""
import configparser
import os
import subprocess
import time

import paramiko
import pytest

CONFIG_DEFAULT = os.path.join(os.path.dirname(__file__), 'config.ini')
# option name -> (config.ini key in [server], type, default)
SERVER_SETTINGS = {
    'server_ip': ('ip', str, '127.0.0.1'),
    'ssh_port': ('ssh_port', int, 22),
    'ssh_user': ('username', str, None),
    'ssh_password': ('password', str, None),
    'ssh_key': ('key_file', str, None),
}


def pytest_addoption(parser):
    parser.addoption('--config', default=CONFIG_DEFAULT, help='path to config.ini')
    parser.addoption('--server-ip', default=None)
    parser.addoption('--ssh-port', type=int, default=None)
    parser.addoption('--ssh-user', default=None)
    parser.addoption('--ssh-password', default=None)
    parser.addoption('--ssh-key', default=None, help='path to the private key')
    parser.addoption('--iperf-port', type=int, default=5201, help='port the server listens on')
    parser.addoption('--client-port', type=int, default=None,
                     help='port the client connects to (default = --iperf-port)')
    parser.addoption('--bitrate', default=None, help='client bitrate limit, e.g. 10M')
    parser.addoption('--duration', type=int, default=10)


@pytest.fixture(scope='session')
def settings(request):
    """Server settings: command line option > config.ini > default."""
    cfg = configparser.ConfigParser()
    cfg.read(request.config.getoption('--config'))
    section = cfg['server'] if cfg.has_section('server') else {}
    result = {}
    for name, (key, cast, default) in SERVER_SETTINGS.items():
        value = request.config.getoption('--' + name.replace('_', '-'))
        if value is None and section.get(key):
            value = cast(section.get(key))
        result[name] = default if value is None else value
    if result['ssh_key']:
        result['ssh_key'] = os.path.expanduser(result['ssh_key'])
    return result


@pytest.fixture(scope='function')
def server(request, settings):
    """
    Connects to the server via ssh (paramiko) and starts a one-off iperf3 server there.
    After the test the server process is stopped and the ssh connection is closed.

    :return: stderr of the iperf3 server (paramiko ChannelFile)
    """
    opt = request.config.getoption
    port = opt('--iperf-port')

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(settings['server_ip'], port=settings['ssh_port'], username=settings['ssh_user'],
                password=settings['ssh_password'], key_filename=settings['ssh_key'], timeout=10)

    # -1: serve a single client and exit
    _, _, stderr = ssh.exec_command(f'iperf3 -s -1 -p {port}')
    time.sleep(1)  # give the server time to start listening

    yield stderr

    # teardown: stop the server if it is still alive and close ssh
    _, out, _ = ssh.exec_command(f'pkill -f "^iperf3 -s -1 -p {port}"')
    out.channel.recv_exit_status()  # wait for pkill before closing the connection
    ssh.close()


@pytest.fixture(scope='function')
def client(request, settings, server):
    """
    Runs the iperf3 client via subprocess against the server started by the `server` fixture.

    :param server: server fixture (stderr of the iperf3 server)
    :return: (stdout, stderr) of the client and stderr of the server
    """
    opt = request.config.getoption
    port = opt('--client-port') or opt('--iperf-port')
    cmd = ['iperf3', '-c', settings['server_ip'], '-p', str(port),
           '-t', str(opt('--duration')), '-i', '1']
    if opt('--bitrate'):
        cmd += ['-b', opt('--bitrate')]

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stdout, stderr = proc.communicate()
    return stdout, stderr, server
