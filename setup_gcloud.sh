#!/bin/bash

# path to gcloud binary
GCLOUD_PATH="/opt/homebrew/share/google-cloud-sdk/bin"

# Add to PATH
export PATH="$GCLOUD_PATH:$PATH"

echo "✅ Google Cloud SDK Setup"
echo "--------------------------------"
echo "Gcloud binary found at: $GCLOUD_PATH"
echo ""
echo "To make this permanent, add this line to your ~/.zshrc:"
echo "export PATH=\"$GCLOUD_PATH:\$PATH\""
echo "--------------------------------"
echo "Starting authentication flow..."
echo ""

# Run init
gcloud init
