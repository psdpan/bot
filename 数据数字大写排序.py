#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据数字大写排序脚本
将数字按照中文大写数字的字典序进行排序
"""

def num_to_chinese(num):
    """
    将阿拉伯数字转换为中文大写数字
    """
    chinese_nums = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九']

    if num < 0:
        return '负' + num_to_chinese(-num)
    elif num == 0:
        return '零'
    elif num < 10:
        return chinese_nums[num]
    elif num < 20:
        return '十' + ('' if num == 10 else chinese_nums[num % 10])
    elif num < 100:
        tens = chinese_nums[num // 10]
        units = num % 10
        if units == 0:
            return tens + '十'
        else:
            return tens + '十' + chinese_nums[units]
    elif num < 1000:
        hundreds = chinese_nums[num // 100]
        remainder = num % 100

        result = hundreds + '百'
        if remainder == 0:
            return result
        elif remainder < 10:
            return result + '零' + chinese_nums[remainder]
        else:
            tens_digit = remainder // 10
            units_digit = remainder % 10

            if tens_digit == 0:
                return result + '零' + chinese_nums[units_digit]
            elif units_digit == 0:
                return result + chinese_nums[tens_digit] + '十'
            else:
                return result + chinese_nums[tens_digit] + '十' + chinese_nums[units_digit]
    else:
        # 对于更大的数字，可以继续扩展
        return str(num)  # 暂时返回原数字作为字符串

def sort_by_chinese_numbers(numbers):
    """
    根据中文大写数字的字典序对数字列表进行排序
    """
    def sort_key(num):
        return num_to_chinese(num)

    return sorted(numbers, key=sort_key)

def main():
    print("=== 数据数字大写排序工具 ===")
    print("此脚本将对输入的数字按中文大写数字的字典序进行排序")
    print()

    # 示例用法
    example_list = [15, 3, 102, 7, 20, 1, 99, 1000]
    print(f"示例数字列表: {example_list}")

    sorted_example = sort_by_chinese_numbers(example_list)
    print("\n按中文大写数字排序:")
    for num in example_list:
        print(f"{num} -> {num_to_chinese(num)}")

    print("\n排序后的列表:", sorted_example)

    print("\n按中文大写数字对应的排序:")
    for num in sorted_example:
        print(f"{num} ({num_to_chinese(num)})")

    print("\n" + "="*40)

    # 用户输入部分（为了适应自动化环境，直接展示示例）
    print("\n使用示例数据...")
    sorted_numbers = sort_by_chinese_numbers(example_list)
    print("按中文大写数字排序后:", sorted_numbers)

    print("\n详细对应关系:")
    for num in sorted_numbers:
        print(f"{num} ({num_to_chinese(num)})")

    print("\n程序执行完毕！")

if __name__ == "__main__":
    main()