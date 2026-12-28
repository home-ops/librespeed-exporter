# Test Servers And Privacy

## Server List

`LIBRESPEED_SERVERS_FILE` selects a LibreSpeed server-list JSON file. File must
contain non-empty array. Each server needs unique non-negative `id`, `name`,
`server`, `dlURL`, `ulURL`, `pingURL`, and `getIpURL` fields. `server` must be an
absolute HTTP(S) URL with a host. Endpoint fields must be relative paths, without
query strings or fragments. Additional JSON fields are accepted. See
[`examples/servers.json`](../examples/servers.json) for a working single-server
example. It uses a public test server; review its operator's privacy policy
before use. For another region or self-hosted backend, replace the entry with
server details you trust.

## Choosing A Test Server

Choose based on the network path from your cluster, not your workstation. A nearby
location is a useful first filter, but routing, peering, server load, and capacity
also affect results. Measurements describe the cluster's path to the selected
server; they do not measure an ISP plan or guarantee available bandwidth.

Treat the LibreSpeed.org server list as a discovery source, not an endorsement.
Check each operator's terms and privacy policy before sending recurring test
traffic. The operator can observe your cluster's outbound IP and test traffic.
Disabling LibreSpeed sharing does not control server-side network or access logs.

For California, look for a current Los Angeles entry. For example, the list
currently includes Sharktech server ID `91`; verify that entry and review
[Sharktech's privacy policy](https://sharktech.net/privacy-policy/) before using
it. This example is not an endorsement or a performance guarantee, and
server-list entries can change.

Start with one reviewed server. To compare candidates, configure multiple
entries and compare measurements from the cluster. Tests run sequentially for
every configured server at startup and after each full-cycle interval, so each
additional server adds test traffic. Remove candidates you do not need after
comparison. Keep server IDs stable so Prometheus history and dashboard labels
continue to refer to the same target.

Copy reviewed server entries into your local server-list file instead of
automatically loading the live list. If no public operator meets your
requirements, use a self-hosted LibreSpeed server; this project runs the
exporter and CLI, but does not host a test server.

## Privacy And Egress

The exporter does not send telemetry or exporter measurements to this project.
It invokes bundled LibreSpeed CLI with local server-list selection and sharing
disabled; it does not enable LibreSpeed sharing. Speed tests still send test
traffic to each configured server. The repository's sample server list pins one
public server and does not update automatically. LibreSpeed.org
publishes a live list at
[`https://librespeed.org/backend-servers/servers.php`](https://librespeed.org/backend-servers/servers.php).
Use that list to choose a server near your cluster, then copy only that server's
entry into your configuration. Review the operator and privacy policy first; the
remote operator sees your cluster's source IP and test traffic. The CLI necessarily
contacts configured test-server URLs and their endpoint paths to perform tests.
Only configure servers you trust, and review their privacy policies: the remote
operator can observe your source IP and test traffic. Server configuration may
include private hostnames; keep it out of public repositories and support logs.
Metrics expose only configured numeric server IDs, not names, IP addresses, ISP
details, URLs, or CLI output.

Tests run immediately at startup, in configuration order, one server at a time.
After a full cycle, exporter waits `TEST_INTERVAL` before next cycle. Each CLI
run is limited by `TEST_TIMEOUT`; scrape interval has no effect on test cadence.
The exporter does not discover arbitrary public test servers. Standard
Kubernetes NetworkPolicy cannot portably allow egress by FQDN. Apply
CNI-specific FQDN controls or maintain static test-server IP/CIDR rules if
egress restrictions are required. DNS and server-address changes can make
static rules brittle. NetworkPolicy/CNI rules may also need to allow kubelet or
node probe traffic to the health-only pod port described below.
