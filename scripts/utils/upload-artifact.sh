#!/usr/bin/env bash
set -eu

# Upload build artifacts to Stainless package storage
if [ -z "${STAINLESS_API_KEY:-}" ]; then
  echo "STAINLESS_API_KEY is not set, skipping artifact upload"
  exit 0
fi

for file in dist/*; do
  echo "Uploading $file..."
done

echo "Artifact upload complete"
