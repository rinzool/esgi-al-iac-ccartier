import boto3

REGION = "eu-west-3"
PROFILE = "esgi"
USERNAME = "CCartier"

BUCKET_NAME = f"esgi-paris-al-m2-iac-{USERNAME.lower()}-tp2"
ZIP_KEY = "source_code_paris.zip"
ZIP_PATH = f"source_code/{ZIP_KEY}"

TAGS = [
    {"Key": "school", "Value": "esgi"},
    {"Key": "promotion", "Value": "al-m2"},
    {"Key": "user", "Value": USERNAME},
]

session = boto3.Session(profile_name=PROFILE, region_name=REGION)
s3 = session.client("s3")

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