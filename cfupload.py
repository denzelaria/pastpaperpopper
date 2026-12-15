import boto3
import os
from botocore.config import Config
from dotenv import load_dotenv

#qualificationlevel/examboard/subject/papernumber/year/session/paperversion/documenttype/qNN.png
load_dotenv()
r2_account_id = os.getenv("R2_ACCOUNT_ID")
r2_access_key_id = os.getenv("R2_ACCESS_KEY_ID")
r2_secret_access_key = os.getenv("R2_SECRET_ACCESS_KEY")
s3 = boto3.client(
        service_name="s3",
        endpoint_url=f"https://{r2_account_id}.r2.cloudflarestorage.com",
        aws_access_key_id=r2_access_key_id,
        aws_secret_access_key=r2_secret_access_key,
        region_name="auto",
        config=Config(
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )

def upload_cf(file_source):
    try:
        file_dest = file_source.replace("-", "/")
        file_dest= file_dest.replace("assets/output/", "")
        with open(file_source, "rb") as f:
            s3.upload_fileobj(f, "pastpaperpopper-images", file_dest)
    except Exception as e:
        print(f"failed {str(file_source)}: {e}")