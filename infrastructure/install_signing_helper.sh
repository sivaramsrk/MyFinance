#!/bin/bash
set -e

# Target directory
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BINARY_PATH="$DIR/aws_signing_helper"

echo "Checking for aws_signing_helper at $BINARY_PATH..."

if [ ! -f "$BINARY_PATH" ]; then
    echo "----------------------------------------------------------------"
    echo "ERROR: aws_signing_helper not found."
    echo "----------------------------------------------------------------"
    echo "Please download the 'aws_signing_helper' binary for your architecture (macOS ARM64) from the AWS Aurora DSQL documentation."
    echo ""
    echo "1. Download the tool."
    echo "2. Rename it to 'aws_signing_helper'."
    echo "3. Place it in this directory: $DIR"
    echo "4. Run this script again."
    echo "----------------------------------------------------------------"
    exit 1
fi

echo "Found aws_signing_helper."
chmod +x "$BINARY_PATH"

# Try to get Account ID, default to PLACEHOLDER if aws cli fails
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text 2>/dev/null || echo "YOUR_ACCOUNT_ID")

echo "----------------------------------------------------------------"
echo "Add the following profile to your ~/.aws/config file:"
echo "----------------------------------------------------------------"
echo "[profile dsql]"
echo "credential_process = $BINARY_PATH credential-process --certificate-path /path/to/cert.pem --private-key-path /path/to/key.pem --role-arn arn:aws:iam::$ACCOUNT_ID:role/StockAppDSQLRole"
echo "----------------------------------------------------------------"
echo "IMPORTANT STEPS:"
echo "1. Replace 'YOUR_ACCOUNT_ID' with your actual AWS Account ID if it wasn't detected."
echo "2. Replace '/path/to/cert.pem' and '/path/to/key.pem' with the paths to your certificate and private key."
