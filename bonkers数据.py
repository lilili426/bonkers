from DrissionPage import Chromium

# 初始化 Chromium 并获取最新标签页
tab = Chromium().latest_tab
# 打开目标网页
tab.get('https://www.bonkers.ie/compare-savings-accounts/your-results/?saverType=LUMP&savingsAmount=20000&accountType=TERM_DEPOSIT&termDeposit=3')



outer_div = tab.ele('.flex gap-xxxs rounded-lg border p-sm')
p_elements = outer_div.eles('tag:p')
for p in p_elements:
    # amount
    print(p.text,end="")
print()

rows=tab.eles('.md:border-b-0')
for row in rows:
    print("bank+account")
    print(row.ele('.grid gap-xxs p-sm').ele('tag:p').text)
    print("-------------------------------------------------------")
    print('feature')
    for feature in  row.ele('.mt-xxs flex flex-wrap gap-xs md:mt-0').children():
        print(feature.text,end=",")
    print()
    print("-------------------------------------------------------")
    for com in row.ele('.border-t border-secondary-alt-400 md:grid md:grid-flow-col md:[&>*:not(:last-child)]:border-r').children():
        for p in com.eles('tag:p'):
            print(p.text,end=" ")
        print()

rows1=tab.eles(".flex flex-col md:items-center")
for row1 in rows1:
    print(row1.ele("tag:p").text)