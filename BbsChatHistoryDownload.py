import requests
import json
import os
import re
from typing import Dict, List, Any

header = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Host": "bbs.chaitin.cn",
    "Pragma": "no-cache",
    "Referer": "https://bbs.chaitin.cn/admin/",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:136.0) Gecko/20100101 Firefox/136.0",
    "X-User-Token": "becf780ac40e4d3cbb3e4664a408cc75"
}

def SsesionShow(当天时间,header): #响应数据[{'产品名称': '洞鉴', '客户名称': '江西研鑫科技有限公司', 'PtsID': '', '会话ID': 33553}, {'产品名称': '洞鉴', '客户名称': '广东南方网络信息科技有限公司', 'PtsID': '6888e2f927e09f375be50afb', '会话ID': 33547}, {'产品名称': '洞鉴', '客户名称': '福州闽安慧创科技有限公司', 'PtsID': '', '会话ID': 33509}]
    # 构建请求URL
    会话查询请求URL = f"https://bbs.chaitin.cn/api/admin/kefu-session-round/list?timeRange%5B0%5D={当天时间}&timeRange%5B1%5D={当天时间}&page=1&limit=100&dateFrom={当天时间}&dateTo={当天时间}"
    
    # 发送请求
    try:
        print(f"请求URL: {会话查询请求URL}")
        响应 = requests.get(url=会话查询请求URL, headers=header)
        print(f"响应状态码: {响应.status_code}")
        响应.raise_for_status()  # 检查HTTP错误
        
        # 初始化结果列表
        会话记录列表 = []
        
        # 解析JSON响应
        响应数据 = 响应.json()
        #print(f"响应数据: {json.dumps(响应数据, indent=2, ensure_ascii=False)}")
        
        # 修正这里：变量名应该是"响应数据"而不是"响应_data"
        if 'data' in 响应数据 and 'results' in 响应数据['data']:
            会话记录集 = 响应数据['data']['results']
            
            # 遍历所有会话记录
            for 单独会话记录 in 会话记录集:
                # 提取所需字段
                记录详情 = {
                    '产品名称': 单独会话记录.get('product', ''),
                    '客户名称': 单独会话记录.get('customerCompanyName', ''),
                    '会话ID': 单独会话记录.get('id', '')
                }
                # 添加到结果列表
                会话记录列表.append(记录详情)
            
            return 会话记录列表
        else:
            print("响应数据结构不符合预期")
            print("期望的路径: data -> results")
            return []
            
    except requests.exceptions.RequestException as e:
        print(f"请求发生错误: {e}")
        return []
    except json.JSONDecodeError:
        print("响应不是有效的JSON格式")
        return []

def ChatHistory(ssesionid,header):
    url = "https://bbs.chaitin.cn/api/admin/kefu/round_messages?roundId=" + str(ssesionid) 
    response = requests.get(url=url,headers=header)
    return response.text




def parse_chat_data(response_json: str) -> Dict[str, Any]:
    """
    解析聊天数据，返回产品信息和结构化聊天记录
    
    Args:
        response_json: API返回的JSON字符串
        
    Returns:
        包含产品信息和聊天记录的字典
    """
    try:
        data = json.loads(response_json)
    except json.JSONDecodeError:
        return {
            "status": "error",
            "error": "无效的JSON格式",
            "message_count": 0,
            "product": "未知",
            "chat_records": []
        }
    
    # 检查 data 是否为 null
    if data.get('data') is None:
        return {
            "status": "success",
            "message_count": 0,
            "product": "未知",
            "chat_records": []
        }
    
    messages = data.get('data', [])
    
    # 提取产品信息
    product_info = None
    for msg in messages:
        msg_type = msg.get('type')
        msg_data = msg.get('data', {})
        
        if msg_type == 'workOrderDetail':
            product_info = msg_data.get('productTypeStr')
            if product_info:
                break
        elif msg_type == 'systemTips':
            content = msg_data.get('content', '')
            match = re.search(r'产品：(.+?)<', content)
            if match:
                product_info = match.group(1)
                break
    
    # 处理聊天消息
    chat_records = []
    for msg in messages:
        msg_type = msg.get('type')
        msg_data = msg.get('data', {})
        
        # 跳过不需要处理的消息类型
        if msg_type in ['docCats', 'docList', 'systemNotice']:
            continue
            
        # 处理HTML类型的消息
        if msg_type == 'html':
            content = msg_data.get('content', '')
            # 去除HTML标签
            content = re.sub('<[^<]+?>', '', content)
            
            # 确定发送方类型
            user_type_str = msg_data.get('userTypeStr', '')
            user_type = msg_data.get('userType', '')
            from_nickname = msg_data.get('fromNickname', '未知')
            
            if user_type_str == '普通用户':
                sender_type = 'customer'
                sender_name = from_nickname
            elif user_type == 'kefu':
                sender_type = 'support'
                sender_name = from_nickname
            else:
                sender_type = 'system'
                sender_name = from_nickname
            
            # 添加时间戳
            create_time = msg_data.get('createTime', 0)
            
            chat_records.append({
                'sender_type': sender_type,
                'sender_name': sender_name,
                'content': content,
                'timestamp': create_time
            })
        
        # 处理其他可能需要处理的消息类型
        elif msg_type == 'workOrderDetail':
            # 这里可以处理工单详情信息
            pass
        
        # 可以根据需要添加其他消息类型的处理
    
    # 按时间顺序排列消息（最早的消息在前）
    chat_records.sort(key=lambda x: x['timestamp'])
    
    # 构建返回结果，在开头添加状态字段
    result = {
        'status': 'success',
        'message_count': len(chat_records),
        'product': product_info if product_info else '未知',
        'chat_records': chat_records
    }
    
    return result


def start(time):
    # 获取所有会话数据并转换为列表，以便获取总数
    sessions = list(SsesionShow(time, header))
    total_sessions = len(sessions)
    
    for index, session in enumerate(sessions, 1):
        chat = parse_chat_data(ChatHistory(session['会话ID'], header))
        chat = {
            "客户名称": session['客户名称'],
            "会话ID": session['会话ID'],
            **chat
        }
        
        try:
            with open("/Users/psdpan/Desktop/python/bot/ChatHistory.txt", "a", encoding="utf-8") as file:
                file.write(str(chat) + "\n")
            
            # 计算并显示进度
            progress = (index / total_sessions) * 100
            print(f"已完成 {index}/{total_sessions} ({progress:.1f}%) - 会话ID: {session['会话ID']}")
            
        except Exception as e:
            print(f"写入失败：{e}")
            print(f"失败会话ID: {session['会话ID']}")

start("1756051200000")
#print(SsesionShow("1756051200000",header))
