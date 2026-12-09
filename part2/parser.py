"""Parser for iperf3 client output.

Keeps only per-interval traffic lines and turns each of them into a dict:
{'Interval': '1.00-2.00', 'Transfer': 3.91, 'Bitrate': 32.8, 'Retr': 0.0, 'Cwnd': 320.0}

Transfer is normalised to MBytes, Bitrate to Mbits/sec, Cwnd to KBytes.
Summary lines (sender / receiver) are skipped.
"""
import re

KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')

# [  5]   1.00-2.00   sec  3.91 MBytes  32.8 Mbits/sec    0    320 KBytes
REGEXP = re.compile(
    r'^\[\s*\d+\]\s+'
    r'(?P<Interval>\d+\.\d+-\d+\.\d+)\s+sec\s+'
    r'(?P<Transfer>[\d.]+)\s+(?P<t_unit>[KMGT]?)Bytes\s+'
    r'(?P<Bitrate>[\d.]+)\s+(?P<b_unit>[KMGT]?)bits/sec\s+'
    r'(?P<Retr>\d+)\s+'
    r'(?P<Cwnd>[\d.]+)\s+(?P<c_unit>[KMGT]?)Bytes\s*$'
)

# multiplier relative to "mega" (bytes use 1024, bits use 1000 as iperf3 does)
_BYTES_TO_M = {'': 1 / 1024 ** 2, 'K': 1 / 1024, 'M': 1, 'G': 1024, 'T': 1024 ** 2}
_BITS_TO_M = {'': 1e-6, 'K': 1e-3, 'M': 1, 'G': 1e3, 'T': 1e6}
_BYTES_TO_K = {'': 1 / 1024, 'K': 1, 'M': 1024, 'G': 1024 ** 2, 'T': 1024 ** 3}


def parser(output):
    """
    :param output: stdout of the iperf3 client (str)
    :return: list of dicts, one per reported interval
    """
    result = []
    for line in output.splitlines():
        m = REGEXP.match(line.strip())
        if not m:
            continue
        result.append({
            'Interval': m['Interval'],
            'Transfer': round(float(m['Transfer']) * _BYTES_TO_M[m['t_unit']], 2),
            'Bitrate': round(float(m['Bitrate']) * _BITS_TO_M[m['b_unit']], 2),
            'Retr': float(m['Retr']),
            'Cwnd': round(float(m['Cwnd']) * _BYTES_TO_K[m['c_unit']], 2),
        })
    return result
