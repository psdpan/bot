import requests
import argparse
import sys
import os
import csv
from urllib.parse import urlparse

# 禁用SSL警告
from requests.packages.urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

def get_sites(api_token, base_url):
    """
    获取所有站点信息
    
    参数:
        api_token (str): API认证令牌
        base_url (str): 基础URL（不带路径）
    
    返回:
        list: 站点信息列表
    """
    url = f"{base_url}/api/FilterV2API"
    params = {"scope": "detect:asset:site:all"}
    
    headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-language': 'zh-hans',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
        'api-token': api_token
    }
    
    try:
        response = requests.get(
            url, 
            headers=headers, 
            params=params, 
            timeout=10,
            verify=False  # 忽略SSL证书验证
        )
        response.raise_for_status()
        data = response.json()
        
        if data.get("err") is None:
            return data.get("data", [])
        else:
            print(f"API返回错误: {data.get('msg')}")
            return []
            
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {str(e)}")
        return []
    except ValueError:
        print("响应解析失败")
        return []

def enable_disable_website(api_token, base_url, id_list, action):
    """
    启用/禁用网站API
    
    参数:
        api_token (str): API认证令牌
        base_url (str): 基础URL（不带路径）
        id_list (list): 网站ID列表
        action (str): 操作类型("enable"或"disable")
    
    返回:
        dict|str: 响应内容
    """
    url = f"{base_url}/api/EnableDisableWebsiteAPI"
    
    headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-language': 'zh-hans',
        'content-type': 'application/json',
        'origin': base_url,
        'priority': 'u=1, i',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
        'api-token': api_token
    }
    
    payload = {
        "id__in": id_list,
        "action": action
    }
    
    try:
        response = requests.put(
            url, 
            headers=headers, 
            json=payload, 
            timeout=10,
            verify=False  # 忽略SSL证书验证
        )
        response.raise_for_status()
        try:
            return response.json()
        except ValueError:
            return response.text
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

def save_to_file(sites, output_path, action):
    """
    将站点信息保存到文件
    
    参数:
        sites (list): 站点信息列表
        output_path (str): 输出文件路径
        action (str): 执行的操作类型
    """
    try:
        # 确定文件格式
        file_ext = os.path.splitext(output_path)[1].lower()
        
        if file_ext == '.csv':
            # CSV格式输出
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # 写入表头
                writer.writerow(['站点ID', '站点名称', '原状态', '操作类型'])
                # 写入数据
                for site in sites:
                    original_status = "已启用" if site['is_enabled'] else "已禁用"
                    writer.writerow([site['id'], site['name'], original_status, action])
            return f"结果已保存为CSV文件: {output_path}"
        else:
            # 文本格式输出
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"操作类型: {action}\n")
                f.write(f"操作站点数量: {len(sites)}\n\n")
                f.write("站点ID\t站点名称\t原状态\n")
                f.write("-" * 40 + "\n")
                for site in sites:
                    original_status = "已启用" if site['is_enabled'] else "已禁用"
                    f.write(f"{site['id']}\t{site['name']}\t{original_status}\n")
            return f"结果已保存为文本文件: {output_path}"
            
    except Exception as e:
        return f"保存文件失败: {str(e)}"

def print_to_terminal(sites, action):
    """
    将站点信息输出到终端
    
    参数:
        sites (list): 站点信息列表
        action (str): 执行的操作类型
    """
    result = []
    result.append(f"操作类型: {action}")
    result.append(f"操作站点数量: {len(sites)}")
    result.append("\n站点ID\t站点名称\t原状态")
    result.append("-" * 40)
    
    for site in sites:
        original_status = "已启用" if site['is_enabled'] else "已禁用"
        result.append(f"{site['id']}\t{site['name']}\t{original_status}")
    
    return "\n".join(result)

def main():
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(
        description='网站状态管理工具',
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="使用示例:\n"
               "  启用站点: python3 website.py -t YOUR_TOKEN -s start -u https://example.com\n"
               "  禁用站点: python3 website.py --token YOUR_TOKEN --status stop --url https://example.com\n"
               "  输出到终端: python3 website.py -t YOUR_TOKEN -s start -u https://example.com -o\n"
               "  保存到文件: python3 website.py -t YOUR_TOKEN -s start -u https://example.com -o /path/to/output.csv"
    )
    
    # 添加命令行参数
    parser.add_argument('-t', '--token', required=True, 
                        help='API认证令牌，例如: --token 82SLLTn9iR6cb9aEAB5evYoLa3ut9v2OF3h08IFE')
    parser.add_argument('-s', '--status', required=True, choices=['start', 'stop'],
                        help='操作命令: start(启用站点) 或 stop(禁用站点)')
    parser.add_argument('-u', '--url', required=True,
                        help='基础URL，例如: --url https://sl3.pl.in.chaitin.net\n'
                             '注意: URL不能包含路径，不能以斜杠结尾')
    parser.add_argument('-o', '--output', nargs='?', const='terminal', default=None,
                        help='输出结果。单独使用-o输出到终端，-o /path/to/file 输出到文件')
    parser.add_argument('-f', '--force', action='store_true',
                        help='自动确认操作，无需提示')
    
    # 解析参数
    args = parser.parse_args()
    
    # 清理URL：移除末尾的斜杠和路径
    base_url = args.url.rstrip('/')
    if '://' not in base_url:
        print("错误: URL格式不正确，必须包含协议(如https://)")
        sys.exit(1)
    
    # 显示配置信息
    print(f"\n{'='*50}")
    print(f"API地址: {base_url}")
    print(f"操作类型: {'启用' if args.status == 'start' else '禁用'}站点")
    
    # 处理输出选项
    if args.output == 'terminal':
        print(f"输出方式: 终端显示")
    elif args.output:
        print(f"输出方式: 文件 ({args.output})")
    else:
        print(f"输出方式: 无详细输出")
    
    print(f"{'='*50}\n")
    
    # 获取所有站点信息
    sites = get_sites(args.token, base_url)
    if not sites:
        print("未获取到站点信息")
        sys.exit(1)
    
    # 根据命令筛选站点ID
    if args.status == 'start':
        # 只处理当前禁用的站点
        target_sites = [site for site in sites if site.get("is_enabled") is False]
        action = "enable"
        action_name = "启用"
    else:  # args.status == 'stop'
        # 只处理当前启用的站点
        target_sites = [site for site in sites if site.get("is_enabled") is True]
        action = "disable"
        action_name = "禁用"
    
    if not target_sites:
        print("没有符合条件的站点需要操作")
        sys.exit(0)
    
    # 提取站点ID列表
    target_ids = [int(site["id"]) for site in target_sites]
    
    # 显示操作摘要
    print(f"准备{action_name} {len(target_sites)} 个站点:")
    for i, site in enumerate(target_sites[:5], 1):  # 最多显示5个站点
        status = "已启用" if site['is_enabled'] else "已禁用"
        print(f"  {i}. ID: {site['id']}, 名称: {site['name']}, 当前状态: {status}")
    if len(target_sites) > 5:
        print(f"  还有 {len(target_sites)-5} 个站点...")
    
    # 确认操作（如果未使用--force参数）
    if not args.force:
        confirm = input(f"\n确定要{action_name}以上站点吗? (y/n): ").strip().lower()
        if confirm != 'y':
            print("操作已取消")
            sys.exit(0)
    else:
        print("\n[--force 参数已启用，自动确认操作]")
    
    # 执行启用/禁用操作
    print(f"\n正在执行{action_name}操作...")
    result = enable_disable_website(args.token, base_url, target_ids, action)
    
    # 处理结果
    print(f"\n{'='*50}")
    print(f"操作结果:")
    
    # 检查操作是否成功
    if isinstance(result, dict) and result.get("err") is None:
        print(f"状态: 成功")
        print(f"消息: {result.get('msg', '操作成功')}")
        print(f"处理站点数量: {len(target_sites)}")
        
        # 处理输出
        output_result = ""
        if args.output == 'terminal':
            # 输出到终端
            output_result = print_to_terminal(target_sites, action_name)
        elif args.output:
            # 保存到文件
            output_result = save_to_file(target_sites, args.output, action_name)
        
        # 显示输出结果
        if output_result:
            print(f"\n{'='*50}")
            print("输出详情:")
            print(output_result)
    else:
        print(f"状态: 失败")
        if isinstance(result, dict):
            print(f"错误: {result.get('error', result.get('msg', '未知错误'))}")
        else:
            print(f"错误: {result}")
    
    print(f"\n{'='*50}")
    print(f"操作完成!")

if __name__ == "__main__":
    main()