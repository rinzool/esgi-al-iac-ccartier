from datetime import datetime
import json
import os

import boto3

client = boto3.client("lambda")


def lambda_handler(event, context):
    response = client.invoke(
        FunctionName=os.environ["USERS_FUNCTION"],
        Payload=json.dumps({"uid": event["uid"]}),
    )
    content = json.loads(response["Payload"].read().decode())

    return {"age": datetime.now().year - content["birthyear"]}