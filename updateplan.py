import requests,json


url = "https://cw1-star2.pl.in.chaitin.net"
plan_name = "外网"  #任务名称模糊匹配
task_template_name = "基础服务漏洞扫描"   #扫描任务使用的策略名称
token = "cEkctWgKFUJnz3Bh7Okfv9qpUnTyeTiobotr6xrz"   #token
query_plan = {
  "limit": 100,
  "offset": 0,
  "plan_name": [
    {
      "is_partial": True,
      "content": plan_name
    }
  ],
  "task_template_name": [
    {
      "is_partial": True,
      "content": task_template_name
    }
  ]
}


header = {
    "accept": "application/json",
    "token": token,
    "Content-Type": "application/json"
    }


query_plan_response = requests.post(url=url + "/api/v2/plan/filter/",headers=header,json=query_plan,verify=False)
for plan_set in json.loads(query_plan_response.text)['data']['result']:
    paln_set_payload = plan_set['task_setting']
    paln_set_payload['extraOptions']['maxParallel'] = 10
    paln_set_payload['pluginSetting'].append({"key": "domxss/domxss/default","enabled": True})
    paln_set_payload['pluginSetting'].append({"key": "storedxss/storedxss/default","enabled": True})
    update_plan = {
    "id": plan_set['id'],
    "exec_right_now": False,
    "task_setting": paln_set_payload
    }
    update_plan_response = requests.post(url=url+ "/api/v2/plan/update/",headers=header,json=update_plan,verify=False)
    print(update_plan_response.text)
    
    
