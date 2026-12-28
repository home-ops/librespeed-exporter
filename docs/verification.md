# Release Verification

Pin deployment to immutable image digest. Before trusting an image, obtain its
digest and verify release signature and provenance against expected repository
and workflow identity. For releases published with Cosign keyless signing and
GitHub artifact attestations, example checks are:

```sh
cosign verify \
  --certificate-identity-regexp='^https://github\.com/home-ops/librespeed-exporter/\.github/workflows/release\.yaml@refs/(heads/main|tags/v[0-9]+\.[0-9]+\.[0-9]+)$' \
  --certificate-oidc-issuer=https://token.actions.githubusercontent.com \
  ghcr.io/home-ops/librespeed-exporter@sha256:<digest>
gh attestation verify oci://ghcr.io/home-ops/librespeed-exporter@sha256:<digest> \
  --repo home-ops/librespeed-exporter
```

Use actual release identity/workflow and inspect verifier output; signature
verification alone does not establish that image is safe. Confirm source commit,
SBOM, scan report, and corresponding-source CLI archive for release. These
commands require `cosign` and `gh`; artifact availability depends on release
publication configuration. A digest makes reference immutable, not trustworthy
by itself.
