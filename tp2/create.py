import json
import sys
import zipfile

import boto3

with open("config/common.json") as f:
    common = json.load(f)
with open(sys.argv[1]) as f:
    region_config = json.load(f)

REGION = region_config["region"]
CITY = region_config["city"]

USERNAME = common["username"]
TAGS = {**common["tags"], "user": USERNAME}
ZIP_KEY = common["zip_key"]

BUCKET_NAME = f"esgi-{CITY.lower()}-al-m2-iac-{USERNAME.lower()}-tp2"
ZIP_PATH = f"source_code/{ZIP_KEY}"
FUNCTION_NAME = f"EsgiAlM2{USERNAME}Tp2{CITY}"
USERS_FUNCTION = f"EsgiAlM2Users{CITY}"
ROLE_ARN = f"arn:aws:iam::{common['account_id']}:role/EsgiAlM2Lambda{USERNAME}{CITY}"

session = boto3.Session(profile_name=common["profile"], region_name=REGION)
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

with zipfile.ZipFile(ZIP_PATH, "w") as z:
    z.write("source_code/lambda_function.py", arcname="lambda_function.py")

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
        Environment={"Variables": {"USERS_FUNCTION": USERS_FUNCTION}},
        Tags=TAGS,
    )
    print(f"Lambda {FUNCTION_NAME} créée")
except lambda_client.exceptions.ResourceConflictException:
    print(f"Lambda {FUNCTION_NAME} déjà existante")