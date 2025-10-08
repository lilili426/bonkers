import pandas as pd
import re
from datetime import datetime
import pytz


def process_bank_data(input_file, output_file):
    # 读取CSV文件
    df = pd.read_csv(input_file)

    # 1. 删除Term1_Deposit_Guarantee列
    if 'Term1_Deposit_Guarantee' in df.columns:
        df = df.drop('Term1_Deposit_Guarantee', axis=1)

    # 2. 重命名Global_Amount列为Amount
    if 'Global_Amount' in df.columns:
        df = df.rename(columns={'Global_Amount': 'Amount'})

    # 3. 分割Bank_Account列为Bank和Account两列
    def split_bank_account(value):
        if isinstance(value, str) and '-' in value:
            parts = value.split('-', 1)
            bank = parts[0].strip()
            account = parts[1].strip() if len(parts) > 1 else ''
            return bank, account
        else:
            return value, ''

    # 应用分割函数
    split_result = df['Bank_Account'].apply(lambda x: pd.Series(split_bank_account(x)))
    df['Bank'] = split_result[0]
    df['Account'] = split_result[1]

    # 删除原始的Bank_Account列
    df = df.drop('Bank_Account', axis=1)

    # 4. 从Term列提取数字到TermMonths列
    def extract_term_months(term_value):
        if isinstance(term_value, str):
            # 使用正则表达式提取数字
            numbers = re.findall(r'\d+', term_value)
            if numbers:
                return int(numbers[0])  # 返回第一个找到的数字
        return ''  # 如果没有数字则返回空字符串

    df['TermMonths'] = df['Term'].apply(extract_term_months)

    # 5. 从MinMax列提取MIN和MAX值
    def extract_min_max(minmax_value):
        if not isinstance(minmax_value, str):
            return '', ''

        # 查找所有€符号后的值
        euro_values = re.findall(r'€\s*([\d,]+\.?\d*|No limit)', minmax_value)
        min_val = ''
        max_val = 'No limit'

        if len(euro_values) >= 1:
            min_val = euro_values[0]
            if min_val != 'No limit':
                min_val = min_val.replace(',', '')

        if len(euro_values) >= 2:
            max_val = euro_values[1]
            if max_val != 'No limit':
                max_val = max_val.replace(',', '')

        return min_val, max_val

    # 应用提取函数
    min_max_result = df['MinMax'].apply(lambda x: pd.Series(extract_min_max(x)))
    df['Min'] = min_max_result[0]
    df['Max'] = min_max_result[1]

    # 6. 重命名Feature列为Features
    if 'Feature' in df.columns:
        df = df.rename(columns={'Feature': 'Features'})

    # 7. 添加新列
    df['QueryCriteria'] = 'Not a child saver | credit rating not important'
    df['date_scraped'] = datetime.now(pytz.timezone('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M:%S %z')
    df['QueryNotice'] = ''
    df['QueryTerm'] = ''
    df['RunDate'] = datetime.now().strftime('%Y/%m/%d %H:%M')  # 当前时间
    df['InsertUpdateTime'] = datetime.now().strftime('%Y/%m/%d %H:%M')  # 当前时间
    est_time = datetime.now(pytz.timezone('US/Eastern')).strftime('%Y/%m/%d %H:%M EST')
    df['InsertUpdateTimeEST'] = est_time

    # 8. 调整列的顺序
    new_column_order = [
        'RowID', 'QueryCriteria', 'Type', 'date_scraped', 'Results', 'Amount',
        'Account', 'Bank', 'Features', 'Term', 'TermMonths', 'MinMax', 'Min', 'Max',
        'Comment', 'AER', 'QueryNotice', 'QueryTerm', 'RunDate', 'InsertUpdateTime', 'InsertUpdateTimeEST'
    ]

    # 确保所有列都存在
    for col in new_column_order:
        if col not in df.columns:
            df[col] = ''

    # 重新排列列顺序
    df = df[new_column_order]

    # 9. 保存处理后的数据
    df.to_csv(output_file, index=False)
    print(f"处理完成！结果已保存到: {output_file}")

    return df


# 使用示例
if __name__ == "__main__":
    input_filename = "bank_output_with_type.csv"
    output_filename = "bonkers.csv"

    # 处理数据
    processed_df = process_bank_data(input_filename, output_filename)

    # 显示前几行数据确认处理结果
    print("\n处理后的数据前5行:")
    print(processed_df.head())

    # 显示列信息
    print("\n列信息:")
    print(processed_df.columns.tolist())