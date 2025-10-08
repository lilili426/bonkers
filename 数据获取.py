from DrissionPage import Chromium
from DrissionPage.errors import ElementNotFoundError
import csv

# -------------------- 初始化浏览器和全局变量 --------------------
tab = Chromium().latest_tab
target_urls = [
    'https://www.bonkers.ie/compare-savings-accounts/your-results/?saverType=LUMP&savingsAmount=20000&instantAccess=Yes',
    'https://www.bonkers.ie/compare-savings-accounts/your-results/?saverType=LUMP&savingsAmount=20000&accountType=TERM_DEPOSIT&termDeposit=3',
    'https://www.bonkers.ie/compare-savings-accounts/your-results/?saverType=LUMP&savingsAmount=20000&accountType=NOTICE_ACCOUNT&withdrawalNotice=7'
]

# 全局列表存储所有URL数据（解决覆盖问题）
all_bank_data = []
# 全局RowID计数器
row_id_counter = [1]


for target_url in target_urls:
    # 你的原始代码：处理单个URL
    tab.get(target_url)
    tab.wait.load_start()

    # 提取Type
    selected_type = ""
    label_eles = tab.eles(".UiRadio group grid grid-flow-col cursor-pointer justify-start items-center gap-xxs")
    for label in label_eles:
        exist = False  # 初始化变量
        dot_ele = None
        try:
            dot_ele = label.ele('tag:input@checked')
            exist = True
        except ElementNotFoundError:
            exist = False
        if exist and dot_ele:
            selected_type=label.text

    # 提取顶部全局Amount
    outer_div = tab.ele('.flex gap-xxxs rounded-lg border p-sm')
    p_elements = outer_div.eles('tag:p')
    global_amount = ''.join([p.text for p in p_elements])

    # 提取银行行数据
    rows = tab.eles('.md:border-b-0')
    results_count = f"{len(rows)} results found"
    print(f"当前网页结果计数：{results_count}")

    # 提取AER数据
    aer_list = [row1.ele("tag:p").text.strip() for row1 in tab.eles(".flex flex-col md:items-center")]

    for row_idx, row in enumerate(rows, 1):
        try:
            bank_account = row.ele('.grid gap-xxs p-sm').ele('tag:p').text.strip()

            feature_eles = row.ele('.mt-xxs flex flex-wrap gap-xs md:mt-0').children()
            feature = ','.join([ele.text.strip() for ele in feature_eles]).rstrip(',')

            term_eles = row.ele('.border-t border-secondary-alt-400 md:grid md:grid-flow-col md:[&>*:not(:last-child)]:border-r').children()
            terms = []
            for term_ele in term_eles:
                term_text = ' '.join([p.text.strip() for p in term_ele.eles('tag:p')])
                terms.append(term_text)
            term1 = terms[0] if len(terms) >= 1 else ''
            term2 = terms[1] if len(terms) >= 2 else ''
            term3 = terms[2] if len(terms) >= 3 else ''
            term4 = terms[3] if len(terms) >= 4 else ''

            # 匹配AER（你的原始逻辑）
            aer = aer_list[row_idx - 1] if (row_idx - 1) < len(aer_list) else ''

            # 构建数据（使用全局RowID）
            bank_data = {
                'RowID': row_id_counter[0],  # 全局连续ID
                'Type': selected_type,
                'Results': results_count,
                'Global_Amount': global_amount,
                'Bank_Account': bank_account,
                'Feature': feature,
                'Term1_Deposit_Guarantee': term1,
                'Term': term2,
                'MinMax': term3,
                'Comment': term4,
                'AER': aer
            }
            all_bank_data.append(bank_data)
            row_id_counter[0] += 1  # 计数器递增

        except Exception as e:
            print(f"第{row_idx}行解析失败：{e}")
            error_data = {
                'RowID': row_id_counter[0],
                'Type': selected_type,
                'Results': results_count,
                'Global_Amount': global_amount,
                'Bank_Account': f"解析失败：{str(e)}",
                'Feature': '', 'Term1_Deposit_Guarantee': '', 'Term': '',
                'MinMax': '', 'Comment': '', 'AER': ''
            }
            all_bank_data.append(error_data)
            row_id_counter[0] += 1

    print(f"当前URL处理完成，累计数据行数：{len(all_bank_data)}")



csv_columns = [
    'RowID', 'Type', 'Results',
    'Global_Amount', 'Bank_Account', 'Feature',
    'Term1_Deposit_Guarantee', 'Term', 'MinMax', 'Comment', 'AER'
]

with open('bank_output_with_type.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=csv_columns)
    writer.writeheader()
    writer.writerows(all_bank_data)

print(f"\nCSV文件已生成：bank_output_with_type.csv")
print(f"总数据行数：{len(all_bank_data)}")


tab.close()
