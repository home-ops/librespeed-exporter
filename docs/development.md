# Development

## Validating Examples

Run `sh scripts/check-deploy-assets.sh` to parse JSON/YAML and check dashboard
queries against exporter metric descriptors. Run
`sh scripts/check-deploy-assets.sh --self-test` to confirm malformed JSON and
YAML are rejected. For deployment schema checks, also run `yamllint -s` over
the YAML examples, `promtool check config` and `promtool check web-config`, and
`kubeconform -strict -summary deploy/kubernetes/` with those tools installed.

## License Notices

Pinned `go-licenses` generates Go dependency license and copyright notices in
`LICENSES/GO-MODULES`; regenerate with:

```sh
go install github.com/google/go-licenses/v2@v2.0.1
PATH="$(go env GOPATH)/bin:$PATH" sh scripts/update-go-license-notices.sh
```

CI checks generated notices against pinned `go-licenses` v2.0.1. The exporter
module is excluded because its Apache-2.0 `LICENSE` ships separately; existing
CLI license files remain separate and are not duplicated in generated notices.
