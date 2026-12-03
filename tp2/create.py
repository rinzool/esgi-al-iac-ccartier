import json
import sys

import boto3

PROFILE = "esgi"

with open("config/common.json") as f:
    common = json.load(f)
with open(sys.argv[1]) as f:
    region_config = json.load(f)

REGION = region_config["region"]
CITY = region_config["city"]
ZIP_KEY = region_config["zip_key"]

USERNAME = common["username"]
TAGS = {**common["tags"], "user": USERNAME}

BUCKET_NAME = f"esgi-{CITY.lower()}-al-m2-iac-{USERNAME.lower()}-tp2"
ZIP_PATH = f"source_code/{ZIP_KEY}"
FUNCTION_NAME = f"EsgiAlM2{USERNAME}Tp2{CITY}"
ROLE_ARN = f"arn:aws:iam::{common['account_id']}:role/EsgiAlM2Lambda{USERNAME}{CITY}"

session = boto3.Session(profile_name=PROFILE, region_name=REGION)
s3 = session.client("s3")
lambda_client = session.client("lambda")

try:
    s3.create_bucket(
        Bucket=BUCKET_NAME,
        CreateBucketConfiguration={"LocationConstraint": REGION},
    )
    print(f"Bucket {BUCKET_NAME} créé")
except s3.exceptions.BucketAlreadyOwnedByYou:
    print(f"Bucket {BUCKET_NAME} déjà existant")

s3.put_bucket_tagging(
    Bucket=BUCKET_NAME,
    Tagging={"TagSet": [{"Key": k, "Value": v} for k, v in TAGS.items()]},
)

s3.upload_file(ZIP_PATH, BUCKET_NAME, ZIP_KEY)
print(f"{ZIP_KEY} uploadé")

try:
    lambda_client.create_function(
        FunctionName=FUNCTION_NAME,
        Role=ROLE_ARN,
        Handler=common["handler"],
        Runtime=common["runtime"],
        Timeout=common["timeout"],
        Code={"S3Bucket": BUCKET_NAME, "S3Key": ZIP_KEY},
        Tags=TAGS,
    )
    print(f"Lambda {FUNCTION_NAME} créée")
except lambda_client.exceptions.ResourceConflictException:
    print(f"Lambda {FUNCTION_NAME} déjà existante")