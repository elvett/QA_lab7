# Lab 7 — iperf3 + Python (subprocess, paramiko, pytest)

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Part 1 — subprocess client
```
iperf3 -s                                    # terminal 1
cd part1 && python3 iperf_client.py 127.0.0.1 -t 5          # PASS
cd part1 && python3 iperf_client.py 127.0.0.1 -t 5 -b 10M   # FAIL (slow link)
```

## Part 2 — pytest (server started over SSH)
```
cd part2
cp ../config.example.ini config.ini   # fill in IP / user / password or key
pytest -v iperf_test.py                          # settings from part2/config.ini (copy config.example.ini)
pytest -v iperf_test.py ... --bitrate 10M        # negative: throughput below threshold
pytest -v iperf_test.py ... --client-port 5202   # negative: connection refused
```
