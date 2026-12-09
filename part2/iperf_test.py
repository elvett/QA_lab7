# Module with the iperf3 output parser
import parser

TRANSFER_MIN = 2    # MBytes
BITRATE_MIN = 20    # Mbits/sec


class TestSuite():

    def test_iperf3_client_connection(self, client):
        """
        TC-IPERF-02: checks the throughput reported by the iperf3 client.
        First the client must not return an error (empty stderr), then every
        interval must have Transfer > 2 MBytes and Bitrate > 20 Mbits/sec.

        :param client: client fixture
        """
        stdout, error, error_serv = client
        print('     > Received from fixture client is: {}'.format(stdout))
        assert not error

        intervals = parser.parser(stdout)
        assert intervals, 'no intervals found in iperf3 output'
        for value in intervals:
            assert value['Transfer'] > TRANSFER_MIN and value['Bitrate'] > BITRATE_MIN
