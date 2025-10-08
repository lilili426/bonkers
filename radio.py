
from DrissionPage import Chromium
from DrissionPage.errors import ElementNotFoundError

tab = Chromium().latest_tab
tab.get('https://www.bonkers.ie/compare-savings-accounts/your-results/?saverType=LUMP&savingsAmount=20000&accountType=NOTICE_ACCOUNT&withdrawalNotice=7')
label_eles=tab.eles(".UiRadio group grid grid-flow-col cursor-pointer justify-start items-center gap-xxs")
for label in label_eles:
    exist = False  # 初始化变量
    dot_ele = None

    try:
        dot_ele = label.ele('tag:input@checked')
        exist = True
        print("被选定")
    except ElementNotFoundError:
        exist = False
        print('未被选定')

    if exist and dot_ele:
        # 正确的语法：使用 .ele() 方法查找子元素
        print(label.text)