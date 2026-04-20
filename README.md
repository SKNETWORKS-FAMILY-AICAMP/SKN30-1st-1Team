# readme

---

# 🚗 전국 자동차 등록 현황 조회 시스템

자동차 등록 현황과 자동차 관련 정보를 한곳에서 조회할 수 있는 플랫폼입니다.

전국 자동차 등록 통계, 기업별 자동차 FAQ, 유가 및 자동차 관련 뉴스 정보를 통합하여 제공합니다.

---

## 📌 프로젝트 개요

본 프로젝트는 자동차 관련 정보를 보다 쉽게 확인할 수 있도록 다음 기능을 제공하는 것을 목표로 합니다.

- 전국 자동차 등록 현황 조회
- 기업별 자동차 관련 FAQ 조회
- 유가 및 자동차 관련 뉴스 조회

---

## 🛠 추가 변경 사항

### 2026.04.19

- Dockerization 완료
- 차트 데이터가 SQL Database를 참조하도록 변경

### 2026.04.20

- 첫 페이지 부분 레이아웃 수정

---

## ✨ 팀 소개

| 이름 | 담당 업무 |
| --- | --- |
| 서해연 | • 프로젝트 진행 매니지먼트 및 발표<br>• 프로젝트 Dockerization 수행<br>• Selenium을 통한 자동차 등록 현황 데이터 다운로드 |
| 천성배 | • API를 통한 데이터 수집<br>&nbsp;&nbsp;◦ 네이버 뉴스 API를 활용한 뉴스 정보 수집<br>&nbsp;&nbsp;◦ Opinet API를 활용한 유가 정보 수집<br>• 프로젝트 자료 취합 및 정리, 발표 자료 작성 |
| 김진남 | • Selenium, BeautifulSoup을 활용한 기업별 FAQ 데이터 수집<br>• ERD 작성 지원 및 DB 처리 관련 기술 지원<br>• 자동차 등록 정보 데이터 정제 및 가공<br>• Python 개발 관련 기술 지원<br>• 발표 자료 작성 지원 |
| 김동휘 | • Streamlit을 활용한 frontend 페이지 구축<br>• 홈 화면 및 레이아웃 구성<br>• API를 통해 전달받은 정보 표시(유가, 뉴스)<br>• 자동차 등록 현황 조회 페이지 및 시각화 구성<br>• FAQ 조회 페이지 작성 |
| 장규원 | • DB 및 ERD 설계 담당<br>• 자동차 등록 정보 데이터 정제 및 가공<br>• ERD 기반 MySQL 데이터베이스 테이블 생성 및 데이터 입력 |

---

## 👀 둘러보기

### 홈 화면

![image.png](images/screenshot/image.png)

![image1.png](images/screenshot/image1.png)

### 자동차 등록현황 조회 화면

![image2.png](images/screenshot/image2.png)

![image3.png](images/screenshot/image3.png)

### FAQ 화면

![image4.png](images/screenshot/image4.png)

### 시연 영상

---

## 📂 사용 데이터

### 📊 통계 자료

- **국토교통 통계누리 - 자동차등록현황보고**
    - [https://stat.molit.go.kr/portal/cate/statMetaView.do?hRsId=58](https://stat.molit.go.kr/portal/cate/statMetaView.do?hRsId=58)

### 🔌 API

- **오피넷 유가정보 API**
    - 유가 정보 조회에 활용
    - [https://www.opinet.co.kr/](https://www.opinet.co.kr/)
- **네이버 검색 API**
    - 뉴스 검색 기능에 활용
    - [https://developers.naver.com/products/service-api/search/](https://developers.naver.com/products/service-api/search/)

---

## 🔥 기술 스택

### Language

- Python

### Library / Framework

- Streamlit
- PyMySQL
- plotly
- Selenium
- BeautifulSoup

### Database

- MySQL
- DBeaver

### Containerization

- Docker

---

## 📁 프로젝트 구조 / ERD

```
├── README.md
├── compose.yaml
├── crawling_data/              # 크롤링 원본 데이터 저장
├── data_for_mysql/             # MySQL import용 데이터
├── init/
│   └── 01-grants.sql
├── mysql_data/                 # MySQL 데이터 저장 디렉토리
├── streamlit_app/
│   ├── app.py                  # Streamlit 실행 스크립트
│   ├── data/                   # FAQ 및 기타 데이터 파일
│   │   ├── oil_price_2weeks.csv
│   │   ├── test_csv_faq.txt
│   │   └── test_csv_faq_kia.txt
│   ├── dockerfile
│   ├── pyproject.toml
│   └── uv.lock
└── structure_tree.txt          # 프로젝트 구조 정리 파일
```

![SKN_1st_ERD.png](images/screenshot/SKN_1st_ERD.png)
