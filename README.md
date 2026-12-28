# LibreSpeed Exporter

Track your internet speed over time: this runs [LibreSpeed](https://librespeed.org)
tests on a schedule and exports the results to Prometheus, with a ready-made
Grafana dashboard.

![Grafana dashboard with a summary row and the current results per server](docs/images/dashboard-overview.jpg)

*Sample data. [See the history charts](docs/dashboard.md).*

- **Scraping never starts a test.** Tests run on their own schedule, hourly by
  default, so Prometheus always gets an instant answer.
- **You choose the servers.** Use a public LibreSpeed server or your own.
- **Private by default.** No telemetry and no shared results.
- **Verifiable and locked down.** Images are signed, with provenance and an
  SBOM, and run as non-root. Hardened deployment files are included.

## Quick Start

You need Docker on an amd64 (x86-64) machine. There is no ARM image yet.

```sh
curl -fsSLO https://raw.githubusercontent.com/home-ops/librespeed-exporter/main/examples/servers.json

docker run -d --name librespeed-exporter \
  -p 127.0.0.1:9469:9469 \
  -v "$PWD/servers.json:/etc/librespeed/servers.json:ro" \
  ghcr.io/home-ops/librespeed-exporter:latest
```

The first test starts right away and takes about 35 seconds. Then:

```sh
curl -s http://127.0.0.1:9469/metrics | grep '^librespeed_'
```

```text
librespeed_download_bits_per_second{server_id="51"} 6.455e+07
librespeed_upload_bits_per_second{server_id="51"} 8.918e+07
librespeed_ping_seconds{server_id="51"} 0.1767
```

The sample server is in Amsterdam, and its operator sees your IP address. For
useful numbers, [pick a server near you](docs/servers.md).

**Next:**
1. Add the exporter to Prometheus:

   ```yaml
   scrape_configs:
     - job_name: librespeed-exporter
       static_configs:
         - targets: ["127.0.0.1:9469"]
   ```

   If Prometheus runs in a container or on another machine, use an address it
   can reach.
2. Import [`grafana/librespeed-dashboard.json`](grafana/librespeed-dashboard.json)
   into Grafana.
3. For a permanent setup, use the hardened
   [Docker Compose or Kubernetes files](docs/deployment.md).

## Data Use

Each test runs at full speed for about 15 seconds in each direction. With the
default hourly schedule and one server, that is roughly:

| Connection | Per day, each way |
| --- | --- |
| 100 Mbit/s | 5 GB |
| 500 Mbit/s | 23 GB |
| 1 Gbit/s | 47 GB |

Each extra server adds the same again. On a metered connection, raise
`TEST_INTERVAL`.

## Configuration

| Environment variable | Default | Constraint |
| --- | --- | --- |
| `LIBRESPEED_SERVERS_FILE` | `/etc/librespeed/servers.json` | Readable valid JSON file |
| `LISTEN_ADDRESS` | `:9469` | Go TCP listen address |
| `TEST_INTERVAL` | `1h` | Go duration, minimum `5m`; delay after complete cycle |
| `TEST_TIMEOUT` | `2m` | Positive Go duration per server test |
| `CLI_PATH` | `/usr/local/bin/librespeed-cli` | LibreSpeed CLI executable |
| `WEB_CONFIG_FILE` | unset | Optional exporter-toolkit TLS/basic-auth YAML |

The server list format is described in [Test Servers And Privacy](docs/servers.md).

## Metrics

All exporter metrics have one bounded label, `server_id`, containing configured
server IDs. Rates are bits/second, ping and jitter are seconds, transfer values
are bytes, durations are seconds, and timestamps are Unix seconds.

| Metric | Type | Meaning |
| --- | --- | --- |
| `librespeed_download_bits_per_second` | Gauge | Download rate from latest successful test |
| `librespeed_upload_bits_per_second` | Gauge | Upload rate from latest successful test |
| `librespeed_ping_seconds` | Gauge | Ping from latest successful test |
| `librespeed_jitter_seconds` | Gauge | Jitter from latest successful test |
| `librespeed_bytes_sent` | Gauge | Bytes sent in latest successful test |
| `librespeed_bytes_received` | Gauge | Bytes received in latest successful test |
| `librespeed_test_duration_seconds` | Gauge | Duration of latest attempt, successful or failed |
| `librespeed_test_last_attempt_timestamp_seconds` | Gauge | Time of latest attempt |
| `librespeed_test_last_success_timestamp_seconds` | Gauge | Time of latest success; zero before first success |
| `librespeed_test_success` | Gauge | One for latest successful attempt, otherwise zero |
| `librespeed_test_failures_total` | Counter | Failed attempts since process start |
| `librespeed_test_attempts_total` | Counter | All test attempts since process start |
| `librespeed_test_successes_total` | Counter | Successful test attempts since process start |
| `librespeed_bytes_sent_total` | Counter | Bytes sent in successful tests since process start |
| `librespeed_bytes_received_total` | Counter | Bytes received in successful tests since process start |

Failed tests preserve last-good measurement gauges and last-success time, while
setting latest-attempt status to failure. Byte counters include successful tests
only. Counter values reset when process restarts, and pre-deployment history
cannot be reconstructed. `/healthz` reports process health; `/readyz` reports
configuration/scheduler readiness and does not require successful Internet
tests.

## Limitations

- Results depend on the test server, the route and the load on your host. They
  don't prove what your provider delivers.
- After a failed test, the last good values stay in place. Check
  `librespeed_test_success` or the last-success time to spot old results.
- Packet loss is not measured, and counters reset when the exporter restarts.

## More

- [Test servers and privacy](docs/servers.md)
- [Deployment: Docker Compose, Kubernetes, TLS](docs/deployment.md)
- [Grafana dashboard](docs/dashboard.md)
- [Verifying images](docs/verification.md)
- [Development](docs/development.md)
- [Reporting a security problem](SECURITY.md)

[`brendonmatheson/prometheus-librespeed-exporter`](https://github.com/brendonmatheson/prometheus-librespeed-exporter)
is an earlier project with the same purpose.

## License

Apache-2.0. The bundled LibreSpeed CLI is licensed under LGPL-3.0 and GPL-3.0;
see [`THIRD_PARTY.md`](THIRD_PARTY.md).
