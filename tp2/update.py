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
ZIP_KEY = common["zip_key"]

BUCKET_NAME = f"esgi-{CITY.lower()}-al-m2-iac-{USERNAME.lower()}-tp2"
ZIP_PATH = f"source_code/{ZIP_KEY}"
FUNCTION_NAME = f"EsgiAlM2{USERNAME}Tp2{CITY}"
USERS_FUNCTION = f"EsgiAlM2Users{CITY}"

session = boto3.Session(profile_name=common["profile"], region_name=REGION)
s3 = session.client("s3")
lambda_client = session.client("lambda")


with zipfile.ZipFile(ZIP_PATH, "w") as z:
    z.write("source_code/lambda_function.py", arcname="lambda_function.py")
s3.upload_file(ZIP_PATH, BUCKET_NAME, ZIP_KEY)

lambda_client.update_function_code(
    FunctionName=FUNCTION_NAME,
    S3Bucket=BUCKET_NAME,
    S3Key=ZIP_KEY,
)

lambda_client.get_waiter("function_updated").wait(FunctionName=FUNCTION_NAME)

lambda_client.update_function_configuration(
    FunctionName=FUNCTION_NAME,
    Runtime=common["runtime"],
    Handler=common["handler"],
    Timeout=common["timeout"],
    Environment={"Variables": {"USERS_FUNCTION": USERS_FUNCTION}},
)
print(f"Lambda {FUNCTION_NAME} mise à jour")