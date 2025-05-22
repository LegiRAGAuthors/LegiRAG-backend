import re
import chardet
import os

def arabic_to_chinese(num):
    if not 0 <= num <= 9999:
        return "超出转换范围"
    chinese = {0: '零', 1: '一', 2: '二', 3: '三', 4: '四', 5: '五', 6: '六', 7: '七', 8: '八', 9: '九', 10: '十', 100: '百', 1000: '千', 10000: '万'}
    if num < 10: return chinese[num]
    elif num < 20: return chinese[10] + chinese.get(num % 10, '')
    elif num < 100: ten = num // 10; unit = num % 10; return chinese[ten] + chinese[10] + (chinese[unit] if unit != 0 else '')
    elif num < 1000: hundred = num // 100; ten_unit = num % 100; res = chinese[hundred] + chinese[100]; return res + arabic_to_chinese(ten_unit) if ten_unit != 0 else res
    elif num < 10000: thousand = num // 1000; hundred_ten_unit = num % 1000; res = chinese[thousand] + chinese[1000]; hundred = hundred_ten_unit // 100; return res + (chinese[0] if hundred_ten_unit < 100 and thousand != 0 and hundred == 0 else "") + arabic_to_chinese(hundred_ten_unit) if hundred_ten_unit != 0 else res
    return ""

def detect_encoding(filepath):
    with open(filepath, 'rb') as f: raw_data = f.read(); return chardet.detect(raw_data)['encoding']

def parse_law_markdown(filepath):
    law_articles = {}
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        matches = re.findall(r"中华人民共和国刑法第(.+?)条\s+(.+?)(?=\n中华人民共和国刑法第|$)", content, re.DOTALL)
        for match in matches: law_articles[match[0].strip()] = match[1].strip()
    return law_articles

def find_law_article_by_arabic_id(article_id_arabic, law_file_path="D:/Grade3/SoftWare3/codes/iterate3_backend_core/app/core/中华人民共和国刑法.md"):
    """
    根据阿拉伯数字的法条ID，自动加载并查找对应的法律条文内容。

    Args:
        article_id_arabic (int): 要查找的法条的阿拉伯数字ID。
        law_file_path (str, optional): 法律条文 Markdown 文件的路径。
                                        默认为 "legal_articles/中华人民共和国刑法.md"。

    Returns:
        str: 如果找到对应的法条，则返回包含条文标题和内容的字符串；否则返回未找到的提示信息。
    """
    detected_encoding = detect_encoding(law_file_path)
    law_article_map = parse_law_markdown(law_file_path)
    article_id_chinese = arabic_to_chinese(article_id_arabic)
    if article_id_chinese in law_article_map:
        return f"《刑法》第 {article_id_chinese} 条：\n{law_article_map[article_id_chinese]}"
    else:
        return f"未找到《刑法》第 {article_id_chinese} 条。 (原始阿拉伯数字: {article_id_arabic})"

# 只需要传入阿拉伯数字 ID 即可
article_id_to_find = 233
result = find_law_article_by_arabic_id(article_id_to_find)
print(result)

article_id_to_find = 234
result = find_law_article_by_arabic_id(article_id_to_find)
print(result)
