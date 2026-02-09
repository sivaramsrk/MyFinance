#!/bin/bash
set -e

ROLE_NAME="StockAppDSQLRole"
POLICY_NAME="DSQLDbConnectPolicy"
TRUST_ENTITY="ec2.amazonaws.com" # Default to EC2, change if needed
REGION=$(aws configure get region) || REGION="us-east-1"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
CURRENT_USER_ARN=$(aws sts get-caller-identity --query Arn --output text)

echo "Creating IAM resources in Account: $ACCOUNT_ID, Region: $REGION"
echo "Adding Trust for: $TRUST_ENTITY AND $CURRENT_USER_ARN"

# 1. Create Trust Policy
cat > trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "$TRUST_ENTITY"
      },
      "Action": "sts:AssumeRole"
    },
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "$CURRENT_USER_ARN"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

# 2. Create Permission Policy
cat > dsql-policy.json <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "dsql:DbConnect",
            "Resource": "*"
        }
    ]
}
EOF

# 3. Create Role
echo "Creating Role: $ROLE_NAME..."
if aws iam get-role --role-name "$ROLE_NAME" >/dev/null 2>&1; then
    echo "Role $ROLE_NAME already exists."
else
    aws iam create-role --role-name "$ROLE_NAME" --assume-role-policy-document file://trust-policy.json
    echo "Role created."
fi

# 4. Create Policy
echo "Creating Policy: $POLICY_NAME..."
POLICY_ARN="arn:aws:iam::$ACCOUNT_ID:policy/$POLICY_NAME"

# Check if policy exists (by ARN) is tricky if we don't know path, but standard path is /
if aws iam get-policy --policy-arn "$POLICY_ARN" >/dev/null 2>&1; then
    echo "Policy $POLICY_NAME already exists (ARN: $POLICY_ARN)."
    # Optional: Update policy version if needed, but for now we skip
else
    POLICY_ARN=$(aws iam create-policy --policy-name "$POLICY_NAME" --policy-document file://dsql-policy.json --query 'Policy.Arn' --output text)
    echo "Policy created with ARN: $POLICY_ARN"
fi

# 5. Attach Policy to Role
echo "Attaching policy $POLICY_ARN to role $ROLE_NAME..."
aws iam attach-role-policy --role-name "$ROLE_NAME" --policy-arn "$POLICY_ARN"

echo "Success! Role $ROLE_NAME is ready."

# Cleanup
rm trust-policy.json dsql-policy.json
