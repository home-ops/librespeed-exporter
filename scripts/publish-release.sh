#!/usr/bin/env bash
# Create or update the GitHub release for this build.
# A version tag gets its own release with generated notes. Every other build
# updates the single "daily" pre-release, so the releases page lists versions.
set -euo pipefail

: "${RELEASE_TAG:?}" "${VERSION:?}" "${IMAGE:?}" "${IMAGE_TAG:?}" "${DIGEST:?}"
: "${GITHUB_SHA:?}" "${GITHUB_REPOSITORY:?}"

exists() { gh release view "$RELEASE_TAG" >/dev/null 2>&1; }

if [ "$RELEASE_TAG" = daily ]; then
	notes="Latest automatic build of \`main\`. It may contain changes that are not in a numbered release yet.

- Image: \`$IMAGE:$IMAGE_TAG\`
- Digest: \`$DIGEST\`
- Source: $GITHUB_SHA"
	if exists; then
		gh api --method PATCH "repos/$GITHUB_REPOSITORY/git/refs/tags/daily" \
			-f sha="$GITHUB_SHA" -F force=true >/dev/null ||
			echo '::warning::Could not move the daily tag; the notes name the source commit.'
		# Source archives of earlier CLI versions stay attached for older images.
		gh release upload daily --clobber "$@"
		gh release edit daily --prerelease --title 'Daily build' --notes "$notes"
	else
		gh release create daily --prerelease --latest=false --target "$GITHUB_SHA" \
			--title 'Daily build' --notes "$notes" "$@"
	fi
	exit 0
fi

if exists; then
	gh release upload "$RELEASE_TAG" --clobber "$@"
	exit 0
fi
notes="\`\`\`sh
docker pull $IMAGE:$VERSION
\`\`\`

Digest: \`$DIGEST\`"
previous=$(gh release list --limit 100 --json tagName \
	--jq '[.[].tagName | select(test("^v[0-9]"))][0] // empty')
since=()
if [ -n "$previous" ]; then
	since=(--notes-start-tag "$previous")
fi
gh release create "$RELEASE_TAG" --verify-tag --latest --title "$RELEASE_TAG" \
	--notes "$notes" --generate-notes ${since[@]+"${since[@]}"} "$@"
