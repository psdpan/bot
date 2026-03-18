import requests,json


url = "https://xray1.pl.in.chaitin.net"  #url地址
planname = "扫描任务名称"  #自定义任务名称
limit = 10 #多少行
offset = 0 #多少页
scanadd = ["1.1.1.1"]  #扫描目标
token = "JrZ9LGyNotWRnl9HwiHTwLBB5eYpZ9OteEruHSwZ"   #token

header = {
    "accept": "application/json",
    "token": token,
    "Content-Type": "application/json"
    }

def CreatePayload(planname,scanadd,template,template_ids):
    data = {
        "active": True,
        "basic_setting": {
            "remark": "",
            "taskName": planname,
            "whiteList": [],
            "taskTarget": { "target": scanadd, "targetType": "MANUAL" },
            "planSetting": { "enabled": False, "planType": "NOW" },
            "engineChoice": ["00000000000000000000000000000001"],
            "executionSetting": { "enabled": False }
            },
        "exec_right_now": True,
        "task_setting": template,
        "task_template_id": template_ids
        }
    return data
template_respose = requests.get(url=url + "/api/v2/template/?limit=" + str(limit) + "&offset=" + str(offset),headers=header,verify=False)

for template_id in json.loads(template_respose.text)['data']['content']:
    pass
    
    template_ids = template_id['id']
    template_names = template_id['name']
    if "基础服务漏洞扫描" == template_names:
        template = template_id['task_setting']
        dd = requests.post(url=url + "/api/v2/plan/create/",headers=header,json=CreatePayload(planname,scanadd,template,template_ids),verify=False)
        print(dd.text)
        
    