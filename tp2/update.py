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

USERNAME = common["username"]
FUNCTION_NAME = f"EsgiAlM2{USERNAME}Tp2{CITY}"

session = boto3.Session(profile_name=PROFILE, region_name=REGION)
lambda_client = session.client("lambda")

lambda_client.update_function_configuration(
    FunctionName=FUNCTION_NAME,
    Runtime=common["runtime"],
    Handler=common["handler"],
    Timeout=common["timeout"],
)
print(f"Lambda {FUNCTION_NAME} mise à jour ({common['runtime']})")