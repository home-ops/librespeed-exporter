def required_assets(cli_version):
    return {
        "LICENSE",
        "GPL-3.0.txt",
        "librespeed-cli-LGPL-3.0.txt",
        "go-module-licenses.tar.gz",
        "THIRD_PARTY.md",
        "sbom.spdx.json",
        "trivy-source.json",
        "trivy-image.json",
        f"librespeed-cli-{cli_version}-source.tar.gz",
        f"librespeed-cli-{cli_version}-source.tar.gz.sha256",
    }


def validate_assets(names, cli_version):
    return required_assets(cli_version) <= set(names)
