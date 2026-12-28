# Deployment

## Docker Compose

Use an immutable image reference by digest, not a mutable tag.

Find the digest of the current image:

```sh
docker buildx imagetools inspect ghcr.io/home-ops/librespeed-exporter:latest
```

[Verify it](verification.md) before you trust it. Then set it:

```sh
export IMAGE='ghcr.io/home-ops/librespeed-exporter@sha256:<verified-digest>'
docker compose -f deploy/docker-compose.yaml up -d
```

Compose requires a non-empty `IMAGE` value only; it does not validate whether
reference is immutable or trusted. Operators MUST set `IMAGE` to a verified
immutable GHCR digest reference (`ghcr.io/...@sha256:<digest>`), not a mutable
tag.

The example mounts server and web configuration read-only, binds host port to
loopback, and applies read-only root, non-root UID, dropped capabilities,
no-new-privileges, and CPU/memory/PID limits. Change the bind address only when
metrics are intentionally exposed on a trusted private interface. The provided
image is distroless and has no shell-based healthcheck. Use Kubernetes HTTP
probes or an external container health monitor.

## Kubernetes

The Kubernetes bundle deploys a single exporter Pod, a ClusterIP Service, a
servers ConfigMap, and an ingress-only NetworkPolicy. It starts with one pinned
public test server: Amsterdam, Netherlands, operated by Clouvider. This is a
working example, not a location recommendation. The exporter tests it
immediately at startup and every hour. Each test transfers data and exposes your
cluster's outbound source IP to the operator. Review [Clouvider's privacy
policy](https://www.clouvider.com/privacy-and-cookies-policy/) and confirm this is
acceptable before deploying.

For a closer test point, use the
[LibreSpeed.org server list](https://librespeed.org/backend-servers/servers.php)
to choose a server, then replace the sample entry. You can also use a
self-hosted LibreSpeed server. Replace the sample in
`deploy/kubernetes/servers-configmap.yaml` before deploying. The copy in
`examples/servers.json` documents the same server and does not update
automatically.

Replace the placeholder with a verified immutable GHCR digest in
`deploy/kubernetes/deployment.yaml`. The bundle defaults to namespace `default`;
change `namespace` in its `kustomization.yaml` for another namespace.

For a local deployment with a different reviewed server list, create a ConfigMap
from your local file and apply the remaining manifests:

```sh
kubectl create configmap librespeed-exporter-servers \
  --from-file=servers.json=/path/to/servers.json \
  --dry-run=client -o yaml > servers-configmap.yaml
kubectl apply -f deploy/kubernetes/deployment.yaml \
  -f deploy/kubernetes/service.yaml \
  -f deploy/kubernetes/networkpolicy.yaml \
  -f servers-configmap.yaml
```

For GitOps, create a Kustomize overlay with a `configMapGenerator` using your
reviewed server list. Include the resources from `deploy/kubernetes/`, exclude
`servers-configmap.yaml`, and generate a ConfigMap named
`librespeed-exporter-servers`. Keep private server URLs out of public Git.
Never include both the sample ConfigMap and a generated ConfigMap with the same
name.

The example Service is ClusterIP. The pod runs non-root with read-only root,
RuntimeDefault seccomp, no added capabilities, resource bounds, and HTTP probes.
Kubernetes probes use dedicated port `9468`, which serves only `/healthz` and
`/readyz`; it never serves metrics or carries sensitive data. This fixed listener
is bound inside the pod, is not declared in the container ports or published by
the Service. The example NetworkPolicy permits inbound TCP/9468 for health
probes and TCP/9469 only from Prometheus Pods labeled
`app.kubernetes.io/name: prometheus` in namespace `monitoring`; adapt labels and
namespace to your cluster. Verify that policy matches your Prometheus Pod labels.
The policy does not restrict egress. If your cluster enforces egress policies,
allow DNS and the configured LibreSpeed server endpoints. Standard Kubernetes
NetworkPolicy cannot portably allow egress by FQDN. Probe traffic can appear to
come from node addresses; allow kubelet/node-originated traffic to Pod TCP/9468
using CNI-specific policy if needed.

The default deployment does not enable `WEB_CONFIG_FILE` and requires no web
configuration Secret. To enable exporter-toolkit TLS or basic authentication,
add the `WEB_CONFIG_FILE` environment variable and mount a Secret containing
`web-config.yaml`; mount any certificate and key files referenced by that
configuration as Secrets too. The metrics Service then still listens on port
9469, using the configured TLS/auth behavior.

## Prometheus

For Prometheus, configure a scrape target using the Service DNS name and port:

```yaml
- job_name: librespeed-exporter
  static_configs:
    - targets: [librespeed-exporter.<namespace>.svc.cluster.local:9469]
```

Replace `<namespace>` with the namespace where you deploy the bundle; the
default is `default`. Scraping reads the latest completed test; it does not
start a test. Test cadence is
controlled by `TEST_INTERVAL`, which defaults to `1h` and must be at least `5m`.
Each test has a `2m` timeout by default. The exporter tests servers immediately
at startup, sequentially, then waits the configured interval after each full
cycle.

`deploy/prometheus/prometheus.yaml` shows a 30-second scrape interval and
10-second timeout against private cluster DNS target. Scraping does not trigger
a test and can finish during a test.

## TLS And Authentication

TLS certificate/key paths referenced from web config must be mounted into the
container. Protect web config, private keys, and bcrypt hashes as secrets. TLS
and authentication are commented out in
[`examples/web-config.yaml`](../examples/web-config.yaml); uncomment and configure
them with real mounted files and hashes to enable either feature.

This protects the metrics listener only. The health probe port stays plain HTTP,
and outbound tests are encrypted only if their server URLs use HTTPS.

Review the container and Kubernetes examples against your own platform's
policies before using them.
