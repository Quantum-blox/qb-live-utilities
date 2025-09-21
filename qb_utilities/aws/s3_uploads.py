import logging
import os
import boto3
from datetime import datetime

class S3Uploader:

    # TODO: Move to qb_utilities aws/s3
    def upload_to_s3(strategy_name, file_path, bucket_name, region="ap-south-1"):
        s3 = boto3.client("s3", region_name=region)
        today_str = datetime.today().strftime("%d-%m-%Y")
        s3_key = f"{strategy_name}/{today_str}/{os.path.basename(file_path)}"

        try:
            s3.upload_file(file_path, bucket_name, s3_key)
            logging.info(f"File uploaded to s3://{bucket_name}/{s3_key}")
        except Exception as e:
            logging.error(f"Upload failed: {e}")