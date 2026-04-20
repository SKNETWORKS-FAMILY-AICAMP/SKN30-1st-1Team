#-*-coding:utf-8-*-
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

#드라이버 생성
driver = webdriver.Chrome()
driver.implicitly_wait(3)
#통계누리 사이트로 이동
driver.get('https://stat.molit.go.kr/portal/cate/statMetaView.do?hRsId=58&hFormId=5498&hSelectId=5498&hPoint=00&hAppr=1&hDivEng=&oFileName=&rFileName=&midpath=&sFormId=5498&sStart=202602&sEnd=202602&sStyleNum=2&settingRadio=xlsx')
# XPath //*[@id="main"]/div/div[3]/div[1]/div/div[2]/div[2]/div/dl/
# //*[@id="main"]/div/div[3]/div[1]/div/div[2]/div[2]/div/dl/dd[1]/ul/li[1]/a
# //*[contains(@onclick, '자동차 등록자료 통계.xlsx')]
#스크롤을 위해 요소 클릭
excel_box = driver.find_element( By.XPATH, '//*[@id="main"]/div/div[3]/div[1]/div/div[2]/div[2]/div')
excel_box.click()
#엑셀 파일 블럭이 가운데로 오도록
driver.execute_script("arguments[0].scrollIntoView({block : 'center'});", excel_box)
# XPath //*[@id="main"]/div/div[3]/div[1]/div/div[2]/div[2]/div/dl/
# //*[@id="main"]/div/div[3]/div[1]/div/div[2]/div[2]/div/dl/dd[1]/ul/li[1]/a
# //*[contains(@onclick, '자동차 등록자료 통계.xlsx')]
#스크롤을 위해 요소 클릭
excel_box = driver.find_element( By.XPATH, '//*[@id="main"]/div/div[3]/div[1]/div/div[2]/div[2]/div')
excel_box.click()
#엑셀 파일 블럭이 가운데로 오도록
driver.execute_script("arguments[0].scrollIntoView({block : 'center'});", excel_box)
# # 자동차 등록자료 통계 엑셀 파일 element
sel_ele = driver.find_elements(By.XPATH, "//*[@id=\"main\"]/div/div[3]/div[1]/div/div[2]/div[2]/div/dl//*[contains(@onclick, '자동차')]")
# print(sel_ele)
print(f'전체 파일은 :{len(sel_ele)}개 입니다.')
print(f'sel_ele[0].text')
cnt = 0

#for ele in sel_ele:
#     cnt += 1
#     time.sleep(3)     
#     ele.click()
#     print(f'{cnt} 번째 파일 다운로드 진행 중')
#print('모든 파일이 다운로드 되었습니다.')
