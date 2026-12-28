# Releasing

## Image Tags

| Tag | Moves | Use it for |
| --- | --- | --- |
| `0.1.0` | Never | Pinning one version |
| `0.1` | With each `0.1.x` release | Fixes without new features |
| `latest` | Daily, from `main` | Trying it out |
| `0.1.0-<time>-<commit>-<run>` | Never | Pinning one daily build |

Only numbered versions get their own GitHub release. Daily builds share the
`daily` pre-release, which holds the files of the newest one.

Numbered versions are not rebuilt, so base image fixes reach them only with the
next release.

## Publish A Version

1. Set `ARG VERSION` in the `Dockerfile` and merge that to `main`. Skip this if it
   already holds the new version.
2. Tag the commit on `main`:

   ```sh
   git tag v0.1.0
   git push origin v0.1.0
   ```

The release workflow does the rest. It fails early if the tag and the
`Dockerfile` disagree.
