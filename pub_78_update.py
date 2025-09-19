import boto3
import requests
from lxml import etree
from datetime import datetime

headers = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0"}
url_irs = 'https://www.irs.gov/charities-non-profits/tax-exempt-organization-search-bulk-data-downloads'
url_file = 'https://apps.irs.gov/pub/epostcard/data-download-pub78.zip'

bucket = "irs-publication-78-update"
txt_name = "latest_date.txt"
latest_date = ""

def get_latest_date():
    s3 = boto3.client('s3')
    obj = s3.get_object(Bucket=bucket, Key=txt_name)
    return obj['Body'].read().decode('utf-8')

def update_date(date):
    s3 = boto3.client('s3')
    s3.put_object(Bucket=bucket, Key=txt_name, Body=date)

def check_update():
    global latest_date
    response = requests.get(url=url_irs, headers=headers).text
    tree = etree.HTML(response)
    date = tree.xpath("//p[contains(text(), 'Last Updated:')]/strong/text()")[0].strip()
    latest_date = get_latest_date()
    if date == latest_date:
        return False
    else:
        update_date(date)
        latest_date = date
        return True
        
def download_file():
    response = requests.get(url=url_file, headers=headers)
    return response.content

def upload_file(file_content, sd_date):
    s3 = boto3.client('s3')
    s3.put_object(Bucket=bucket, Key=sd_date+'.zip', Body=file_content)

def send_notification(message, sns_topic_arn):
    sns = boto3.client('sns')
    sns.publish(TopicArn=sns_topic_arn, Message=message)


def main(event, context):
    try:
        if check_update():
            date_obj = datetime.strptime(latest_date, '%B %d, %Y')
            sd_date = date_obj.strftime('%Y-%m-%d')
            file_content = download_file()
            upload_file(file_content, sd_date)

    except Exception as e:
        sns_topic_arn = "arn:aws:sns:us-east-1:100330447137:pub-78-notification"
        send_notification(str(e), sns_topic_arn)

if __name__ == "__main__":
    main(event=None, context=None)


