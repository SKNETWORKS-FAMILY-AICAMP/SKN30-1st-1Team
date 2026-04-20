# 라이브러리
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver import Keys
from bs4 import BeautifulSoup

def Wait(wait, path) :
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, path)))
    print('-----------대기중------------')

# 현 페이지에서 노출되는 FAQ 목록 크롤링 진행 함수
def load_faq(faq_list, faqs, driver, title_text) :
    for faq in faqs :
        try :
            button = faq.find_element(By.CSS_SELECTOR, 'button')
            driver.execute_script('arguments[0].click();', button)

            soup = BeautifulSoup(faq.get_attribute('innerHTML'), 'html.parser')

            title = soup.select_one('.cmp-accordion__title').get_text(strip=True)
            conts = soup.select_one('.faqinner__wrap').get_text(strip=True)

            faq_list.append({'title':'['+ title_text +']'+title, 'conts':conts})
            print({'title':title, 'conts':conts})

        except Exception as e :
            #print(f'Error in {faq}')
            continue

def get_active_page(pages):
    for idx in range(len(pages)):
        try:
            if 'is-active' in pages[idx].get_attribute('class'):
                return idx
        except:
            pass  # stale 요소 무시
    return 0

def get_next_page(pages):
    for idx, page in enumerate(pages):
        try:
            if 'is-active' in page.get_attribute('class'):
                if idx + 1 < len(pages):
                    return pages[idx+1]
        except:
            pass
    return None

# 드라이버, Wait 생성
driver = webdriver.Chrome()
wait = WebDriverWait(driver, timeout = 300)

# URL 링크 주소
url = 'https://www.kia.com/kr/customer-service/center/faq'

# URL 접속 및 대기시간
driver.get(url)
Wait(wait, '.paging-list> li')

# FAQ 목록 획득
faq_titles = driver.find_elements(By.CSS_SELECTOR, '.tab-list > li')
print(f'lens_titles : {len(faq_titles)}')
faq_list = []

for title in faq_titles :

    button_title = title.find_element(By.CSS_SELECTOR, 'button')

    if button_title.get_attribute('aria-expanded') != 'true' :
        driver.execute_script('arguments[0].click();', button_title)
        time.sleep(2)

    paging_end = False

    while paging_end != True :
        pages = driver.find_elements(By.CSS_SELECTOR, '.paging-list> li')
        faqs = driver.find_elements(By.CSS_SELECTOR, '.cmp-accordion__item')

        load_faq(faq_list, faqs, driver, title.text) 

        # 페이지가 1개이거나 마지막 페이지면 종료
        if len(pages) == 0 or get_active_page(pages) == len(pages) - 1:
            try :
                if get_active_page(pages) == len(pages) -1 :
                    next_button = driver.find_element(By.CSS_SELECTOR, '.pagigation-btn-next')
                    driver.execute_script('arguments[0].click();', next_button)
                    time.sleep(2)
                    continue
                else :
                    paging_end = True
            except Exception as e :
                print('ERROR')
                paging_end = True
        else:
            next_page = get_next_page(pages)
            if next_page is None:  # ✅ None 체크
                paging_end = True
            else:
                button = next_page.find_element(By.CSS_SELECTOR, 'a')
                driver.execute_script('arguments[0].click();', button)
                time.sleep(2)
        
    print("=============one title end==================")

# faq 테스트 출력
for faq in faq_list :
    print(faq)

df_faq = pd.DataFrame(faq_list)
df_faq.to_csv('test_csv_faq_kia.txt', index=False, encoding='utf-8-sig')

driver.quit()