import json
import sys

import boto3

# Lecture du fichier de config passé en argument
with open(sys.argv[1]) as f:
    config = json.load(f)

REGION = config["region"]
CITY = config["city"]
ZIP_KEY = config["zip_key"]

PROFILE = "esgi"
USERNAME = "CCartier"

BUCKET_NAME = f"esgi-{CITY.lower()}-al-m2-iac-{USERNAME.lower()}-tp2"
ZIP_PATH = f"source_code/{ZIP_KEY}"

FUNCTION_NAME = f"EsgiAlM2{USERNAME}Tp2{CITY}"
ROLE_ARN = f"arn:aws:iam::815270442346:role/EsgiAlM2Lambda{USERNAME}{CITY}"
HANDLER = "lambda_function.lambda_handler"

TAGS = [
    {"Key": "school", "Value": "esgi"},
    {"Key": "promotion", "Value": "al-m2"},
    {"Key": "user", "Value": USERNAME},
]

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
    Tagging={"TagSet": TAGS},
)

s3.upload_file(ZIP_PATH, BUCKET_NAME, ZIP_KEY)
print(f"{ZIP_KEY} uploadé")

try:
    lambda_client.create_function(
        FunctionName=FUNCTION_NAME,
        Role=ROLE_ARN,
        Handler=HANDLER,
        Runtime="python3.13",
        Code={"S3Bucket": BUCKET_NAME, "S3Key": ZIP_KEY},
        Tags={tag["Key"]: tag["Value"] for tag in TAGS},
    )
    print(f"Lambda {FUNCTION_NAME} créée")
except lambda_client.exceptions.ResourceConflictException:
    print(f"Lambda {FUNCTION_NAME} déjà existante")