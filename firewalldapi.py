import requests
import json
import time
import hmac
import hashlib

# 配置参数
app_id = "psdpan"
secret_key = "psdpan12345"
api_url = "https://ctdsg-e.chaitin.net"  # 管理接口基础地址

# 当前时间戳（秒）
timestamp = str(int(time.time()))

# 请求数据
data = {
    "action": "save",
    "ip_area": "1.1.1.1",  # 要封禁的IP
    "type": 0,              # 0表示IP类型
    "time": 1             # 1表示永久封禁
    # "punish_time": 60,    # 如果非永久封禁，需设置惩罚时间
    # "time_unit": 1        # 时间单位（1:分钟, 2:小时, 3:天）
}

# 生成签名 - 按照文档要求：数据体json编码后+HTTP_HY_BZ_API_TIMESTAMP的值
data_json = json.dumps(data)
data_to_sign = data_json + timestamp
signature = hmac.new(
    secret_key.encode('utf-8'),
    data_to_sign.encode('utf-8'),
    hashlib.md5
).hexdigest()

# 设置请求头 - 按照文档中的参数名
headers = {
    "HY-BZ-API-APP-ID": app_id,
    "HY-BZ-API-TIMESTAMP": timestamp,
    "HY-BZ-API-SIGNATURE": signature,
    "Content-Type": "application/json"
}

# 完整的请求URL
full_url = f"{api_url}/api.php/inter/Inter?q=addblack2"

try:
    # 发送POST请求
    response = requests.post(
        full_url,
        headers=headers,
        data=data_json,  # 直接使用JSON字符串
        verify=False  # 如果使用自签名证书，需要设置为False
    )
    
    # 输出响应
    print("Status Code:", response.status_code)
    print("Response:", response.text)
    
    # 尝试解析JSON响应
    try:
        response_json = response.json()
        print("Parsed JSON:", response_json)
    except:
        print("Response is not JSON format")
    
except requests.exceptions.RequestException as e:
    print("Request failed:", e)