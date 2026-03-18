import requests
import json

api_token = "DONpLmqoTix3DXB7hV3iMxiWwZXbdWhPkZLiGeOQ"
waf_url = "https://sl1.pl.in.chaitin.net/api/ACLRuleExecutionLogAPI"

headers = {"API-TOKEN": api_token}

params = {
    "total": 100,
    "count": 100,
    "timestamp_tsrange__range": [1751299200-1753891200]
}

resp = requests.get(url=waf_url,headers=headers,params=params,verify=False)
print(json.loads(resp.text))