import os
import streamlit as st  # 웹 화면 구성
import pandas as pd  # 데이터 분석 (CSV 읽기, 필터링)
import plotly.graph_objects as go  # 정교한 그래프
import requests  # 외부 API 데이터 요청
import xml.etree.ElementTree as ET  # XML 데이터 해석
from datetime import datetime, timedelta
import re
import plotly.express as px  # 빠른 시각화
import pydeck as pdk  # 3D 지도 시각화
import pymysql

# DB 접속 정보
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = "car_db"


# mysql 연결
def get_connection():
    conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT,
        charset="utf8mb4",
        use_unicode=True,
    )
    with conn.cursor() as cursor:
        cursor.execute("SET NAMES utf8mb4")
    return conn


# 연료별, 데이터별 로드
@st.cache_data
def load_fuel_data():
    query = """
        SELECT
            cft.year AS year,
            r.region_name AS region,
            f.fuel_name AS fuel,
            cft.car_num AS count
        FROM car_fuel_table cft
        JOIN region r
            ON cft.region_code = r.region_code
        JOIN fuel f
            ON cft.fuel_code = f.fuel_code
    """
    conn = get_connection()
    try:
        df = pd.read_sql(query, conn)
    finally:
        conn.close()

    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["count"] = pd.to_numeric(df["count"], errors="coerce")
    df = df.dropna(subset=["year", "region", "fuel", "count"]).copy()
    df["year"] = df["year"].astype(int)
    return df


@st.cache_data
def load_disp_data():
    query = """
        SELECT
            cdt.year AS year,
            r.region_name AS region,
            p.purp_name AS purpose,
            ct.type_name AS car_type,
            d.disp_name AS displacement,
            cdt.car_num AS count
        FROM car_disp_table cdt
        JOIN region r
            ON cdt.region_code = r.region_code
        JOIN purpose p
            ON cdt.purp_code = p.purp_code
        JOIN car_type ct
            ON cdt.type_code = ct.type_code
        JOIN displacement d
            ON cdt.disp_code = d.disp_code
    """
    conn = get_connection()
    try:
        df = pd.read_sql(query, conn)
    finally:
        conn.close()

    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["count"] = pd.to_numeric(df["count"], errors="coerce")
    df = df.dropna(
        subset=["year", "region", "purpose", "car_type", "displacement", "count"]
    ).copy()
    df["year"] = df["year"].astype(int)
    return df
#홈 부분 데이터 로드
@st.cache_data
def load_home_data():
    query = """
        SELECT
            cft.year AS year,
            r.region_name AS region,
            SUM(cft.car_num) AS count
        FROM car_fuel_table cft
        JOIN region r
            ON cft.region_code = r.region_code
        GROUP BY cft.year, r.region_name
    """
    conn = get_connection()
    try:
        df = pd.read_sql(query, conn)
    finally:
        try:
            conn.close()
        except pymysql.err.Error:
            pass

    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["count"] = pd.to_numeric(df["count"], errors="coerce")
    df = df.dropna(subset=["year", "region", "count"]).copy()
    df["year"] = df["year"].astype(int)

    return df


st.title("전국 자동차 등록현황 조회")
# 스크립트 내 API 키 등의 정보가 있어서 삭제 후 업로드 진행
# 설정: 화면을 넓게 사용함
st.set_page_config(layout="wide")
OIL_API = os.getenv("OIL_API")
OIL_BASE = os.getenv("OIL_BASE")
NAVER_CLIENT_ID = os.getenv("client_id")
NAVER_CLIENT_SECRET = os.getenv("client_secret")
NAVER_BASE = os.getenv("NAVER_BASE")
NAVER_TAIL = os.getenv("NAVER_TAIL")


# --- 유가 정보 API 함수 ---
@st.cache_data
def get_oil_data():
    url = f"{OIL_BASE}{OIL_API}"
    response = requests.get(url)
    root = ET.fromstring(response.text)

    oil_data = {}
    for oil in root.findall(".//OIL"):
        name = oil.find("PRODNM").text
        price = float(oil.find("PRICE").text)
        diff = float(oil.find("DIFF").text)
        oil_data[name] = {"price": price, "diff": diff}
    return oil_data


# --- 뉴스 API 함수 ---
client_id = ""
client_secret = ""


def get_mini_news(keyword):
    url = f"{NAVER_BASE}{keyword}{NAVER_TAIL}"
    headers = {
        "X-Naver-Client-Id": NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
    }
    res = requests.get(url, headers=headers)
    return res.json().get("items", []) if res.status_code == 200 else []


def clean_text(text):
    return re.sub("<.*?>|&quot;|&amp;|&apos;|&gt;|&lt;", "", text)


# --- 자동차 등록현황 페이지: - 홈 화면(1번째 페이지)
def page1():
    st.sidebar.title("지금 계신 곳은 홈 화면입니다.")

    # 0. 지역별 좌표 정의 (딕셔너리)
    region_coords = {
        '서울': [37.5665, 126.9780], '부산': [35.1796, 129.0756],
        '대구': [35.8714, 128.6014], '인천': [37.4563, 126.7052],
        '광주': [35.1595, 126.8526], '대전': [36.3504, 127.3845],
        '울산': [35.5384, 129.3114], '경기': [37.4138, 127.5183],
        '강원': [37.8228, 128.1555], '충북': [36.6357, 127.4913],
        '충남': [36.5184, 126.8000], '전북': [35.8205, 127.1088],
        '전남': [34.8679, 126.9910], '경북': [36.5760, 128.5058],
        '경남': [35.2377, 128.6924], '제주': [33.4890, 126.4983],
        '세종': [36.4800, 127.2890]
    }

    # 1. 데이터 불러오기 및 전처리
    df = load_home_data()

    # 위경도 컬럼 생성
    df['lat'] = df['region'].map(lambda x: region_coords.get(x, [0, 0])[0])
    df['lon'] = df['region'].map(lambda x: region_coords.get(x, [0, 0])[1])

    # 표시용 단위 변환
    df['count_m'] = df['count'] / 1_000_000

    st.header("🌐 전국 통계 대시보드")

    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.subheader("📈 자동차 등록 추이 1 (단위: M)")
        yearly_df = df.groupby('year')['count_m'].sum().reset_index()
        st.bar_chart(data=yearly_df, x='year', y='count_m')

    with row1_col2:
        st.subheader("🗺 자동차 등록 추이 2")

        map_data = df.groupby(['region', 'lat', 'lon'])[['count', 'count_m']].sum().reset_index()
        map_data['count_m_round'] = map_data['count_m'].round(2)

        st.pydeck_chart(pdk.Deck(
            map_style='light',
            initial_view_state=pdk.ViewState(
                latitude=36.3,
                longitude=127.8,
                zoom=6.5,
                pitch=45,
            ),
            layers=[
                pdk.Layer(
                    'ColumnLayer',
                    data=map_data,
                    get_position='[lon, lat]',
                    get_elevation='count_m',
                    elevation_scale=100,
                    radius=15000,
                    get_fill_color=[255, 100, 100, 180],
                    pickable=True,
                    auto_highlight=True,
                ),
            ],
            tooltip={
                "html": "<b>지역:</b> {region}<br/><b>등록 차량 수:</b> {count_m_round}M",
                "style": {"color": "white"}
            }
        ))
    # 두 번째 줄
    row2_col1, row2_col2 = st.columns(2)
    with row2_col1:
        st.subheader("⛽ 유가 정보")

        # 여기에 세 번째: metric 삽입
        # 데이터 가져오기
        oil_dict = get_oil_data()

        target_names = ["고급휘발유", "휘발유", "자동차용경유"]
        selected_name = st.selectbox("유종을 선택하세요", target_names)

        # 선택된 데이터 추출
        current_data = oil_dict.get(selected_name)

        if current_data:
            # label: 상단 소제목
            # value: 메인 숫자
            # delta: 하단 변동폭
            st.metric(
                label="Average Price",
                value=f"{current_data['price']:,.1f} 원",
                delta=f"{current_data['diff']:,.1f} 원",
            )

    with row2_col2:
        st.subheader("📰 실시간 뉴스")
        # 여기에 네 번째: 그래프 코드 삽입
        search_keyword = st.text_input(
            "뉴스 키워드", value="자동차 등록", key="news_search"
        )

        # 키워드를 입력하면 네이버에서 온 검색결과를 그대로 가져옴
        # 한 번에 5개만 나오도록 설정
        if search_keyword:
            news_items = get_mini_news(search_keyword)
            if news_items:
                for item in news_items:
                    title = clean_text(item["title"])
                    st.markdown(
                        f"""
                            <div style="background-color: #ffffff; border: 1px solid #eee; border-radius: 8px; padding: 10px; margin-bottom: 8px; border-left: 4px solid #03c75a;">
                                <a href="{item["link"]}" target="_blank" style="text-decoration: none; color: #1a1a1a; font-weight: bold; font-size: 14px;">
                                    {title}
                                </a>
                                <div style="font-size: 11px; color: #999; margin-top: 5px;">  
                                    {item["pubDate"][:16]} | <a href="{item["originallink"]}" target="_blank" style="color: #03c75a; text-decoration: none;">원문</a>
                                </div>
                            </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info("뉴스 결과가 없습니다.")


# 자동차 등록현황 페이지 - 2번째 페이지
def page2():
    st.sidebar.title("📊 데이터 조회 영역")
    st.text('각 항목을 선택한 후에 "조회" 버튼을 누르세요.')

    view_type = st.selectbox("조회 기준", ["연료별 조회", "배기량별 조회"])

    if view_type == "연료별 조회":
        df_raw = load_fuel_data()

        year_options = ["전체"] + sorted(df_raw["year"].unique().tolist())
        fuel_options = ["전체"] + sorted(df_raw["fuel"].unique().tolist())
        region_options = ["전체"] + sorted(df_raw["region"].unique().tolist())

        col1, col2, col3 = st.columns(3)
        with col1:
            year = st.selectbox("연도", year_options, key="fuel_year")
        with col2:
            fuel = st.selectbox("연료", fuel_options, key="fuel_type")
        with col3:
            region = st.selectbox("지역(시, 도)", region_options, key="fuel_region")

        if st.button("조회", key="fuel_search"):
            result = df_raw.copy()

            if year != "전체":
                result = result[result["year"] == year]
            if fuel != "전체":
                result = result[result["fuel"] == fuel]
            if region != "전체":
                result = result[result["region"] == region]

            if result.empty:
                st.info("조회 결과가 없습니다.")
            else:
                col_left, col_right = st.columns(2)
                target_col = "count"

                with col_left:
                    trend_df = df_raw.copy()

                    if fuel != "전체":
                        trend_df = trend_df[trend_df["fuel"] == fuel]
                    if region != "전체":
                        trend_df = trend_df[trend_df["region"] == region]

                    trend_data = (
                        trend_df.groupby("year")[target_col].sum().reset_index()
                    )

                    fig_trend = go.Figure()
                    fig_trend.add_trace(
                        go.Bar(
                            x=trend_data["year"],
                            y=trend_data[target_col],
                            name="차량 수",
                        )
                    )
                    fig_trend.add_trace(
                        go.Scatter(
                            x=trend_data["year"],
                            y=trend_data[target_col],
                            mode="lines+markers",
                            name="추세",
                        )
                    )
                    fig_trend.update_layout(title="연도별 차량 추세", height=400)
                    st.plotly_chart(fig_trend, use_container_width=True)

                with col_right:
                    map_df = df_raw.copy()

                    if year != "전체":
                        map_df = map_df[map_df["year"] == year]
                    if fuel != "전체":
                        map_df = map_df[map_df["fuel"] == fuel]

                    map_data = map_df.groupby("region")[target_col].sum().reset_index()

                    fig_map = px.bar(
                        map_data,
                        x="region",
                        y=target_col,
                        color=target_col,
                        text_auto=".2s",
                        title="전국 지역별 분포",
                    )
                    fig_map.update_layout(height=400)
                    st.plotly_chart(fig_map, use_container_width=True)

                st.subheader("조회 결과")
                st.dataframe(result, use_container_width=True)

    else:
        df_raw = load_disp_data()

        year_options = ["전체"] + sorted(df_raw["year"].unique().tolist())
        region_options = ["전체"] + sorted(df_raw["region"].unique().tolist())
        purpose_options = ["전체"] + sorted(df_raw["purpose"].unique().tolist())
        car_type_options = ["전체"] + sorted(df_raw["car_type"].unique().tolist())
        displacement_options = ["전체"] + sorted(
            df_raw["displacement"].unique().tolist()
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            year = st.selectbox("연도", year_options, key="disp_year")
        with col2:
            region = st.selectbox("지역(시, 도)", region_options, key="disp_region")
        with col3:
            purpose = st.selectbox("용도", purpose_options, key="disp_purpose")

        col4, col5 = st.columns(2)
        with col4:
            car_type = st.selectbox("차종", car_type_options, key="disp_car_type")
        with col5:
            displacement = st.selectbox(
                "배기량", displacement_options, key="disp_displacement"
            )

        if st.button("조회", key="disp_search"):
            result = df_raw.copy()

            if year != "전체":
                result = result[result["year"] == year]
            if region != "전체":
                result = result[result["region"] == region]
            if purpose != "전체":
                result = result[result["purpose"] == purpose]
            if car_type != "전체":
                result = result[result["car_type"] == car_type]
            if displacement != "전체":
                result = result[result["displacement"] == displacement]

            if result.empty:
                st.info("조회 결과가 없습니다.")
            else:
                col_left, col_right = st.columns(2)
                target_col = "count"

                with col_left:
                    trend_df = df_raw.copy()

                    if region != "전체":
                        trend_df = trend_df[trend_df["region"] == region]
                    if purpose != "전체":
                        trend_df = trend_df[trend_df["purpose"] == purpose]
                    if car_type != "전체":
                        trend_df = trend_df[trend_df["car_type"] == car_type]
                    if displacement != "전체":
                        trend_df = trend_df[trend_df["displacement"] == displacement]

                    trend_data = (
                        trend_df.groupby("year")[target_col].sum().reset_index()
                    )

                    fig_trend = go.Figure()
                    fig_trend.add_trace(
                        go.Bar(
                            x=trend_data["year"],
                            y=trend_data[target_col],
                            name="차량 수",
                        )
                    )
                    fig_trend.add_trace(
                        go.Scatter(
                            x=trend_data["year"],
                            y=trend_data[target_col],
                            mode="lines+markers",
                            name="추세",
                        )
                    )
                    fig_trend.update_layout(title="연도별 차량 추세", height=400)
                    st.plotly_chart(fig_trend, use_container_width=True)

                with col_right:
                    map_df = df_raw.copy()

                    if year != "전체":
                        map_df = map_df[map_df["year"] == year]
                    if purpose != "전체":
                        map_df = map_df[map_df["purpose"] == purpose]
                    if car_type != "전체":
                        map_df = map_df[map_df["car_type"] == car_type]
                    if displacement != "전체":
                        map_df = map_df[map_df["displacement"] == displacement]

                    map_data = map_df.groupby("region")[target_col].sum().reset_index()

                    fig_map = px.bar(
                        map_data,
                        x="region",
                        y=target_col,
                        color=target_col,
                        text_auto=".2s",
                        title="전국 지역별 분포",
                    )
                    fig_map.update_layout(height=400)
                    st.plotly_chart(fig_map, use_container_width=True)

                st.subheader("조회 결과")
                st.dataframe(result, use_container_width=True)


# FAQ 페이지 - 3번째 페이지
def page3():
    st.sidebar.title("❔자주 묻는 질문")

    # 한 줄에 2개의 탭이 같은 크기로 출력이 되도록
    st.markdown(
        """
                <style>.stTabs [data-baseweb="tab-list"] button {
                flex: 1;
                text-align: center;
                }
                </style>
                """,
        unsafe_allow_html=True,
    )

    # HYUNDAI, KIA 두 개의 탭으로 설정
    tab1, tab2 = st.tabs(["HYUNDAI", "KIA"])
    with tab1:
        st.subheader("🚘 HYUNDAI")
        st.text("궁금하신 내용은 FAQ 검색을 통해 빠르게 확인하실 수 있습니다.")
        df = pd.read_csv(r"data/test_csv_faq.txt", sep=",")

        #  # 키워드 입력창 추가
        keyword = st.text_input("키워드를 입력하세요", key="hyundai")
        # 키워드가 있으면 검색 결과, 없으면 전체(df)를 display_df에 담음
        display_df = (
            df[df["title"].str.contains(keyword, case=False, na=False)]
            if keyword
            else df
        )

        # 스크롤 컨테이너 및 접이식 답변 적용
        # height 설정을 통해 400px 고정 스크롤 박스 생성
        with st.container(height=400):
            if display_df.empty:
                st.write("검색 결과가 없습니다.")
            else:
                for _, row in display_df.iterrows():
                    with st.expander(f"📌 {row['title']}"):
                        st.write(row["conts"])
    with tab2:
        st.subheader("🚖 KIA")
        st.text("궁금하신 내용은 FAQ 검색을 통해 빠르게 확인하실 수 있습니다.")
        df = pd.read_csv(r"data/test_csv_faq_kia.txt", sep=",")

        # 키워드 입력창 추가
        keyword = st.text_input("키워드를 입력하세요", key="kia")
        # 키워드가 있으면 검색 결과, 없으면 전체(df)를 display_df에 담음
        display_df = (
            df[df["title"].str.contains(keyword, case=False, na=False)]
            if keyword
            else df
        )

        # 스크롤 컨테이너 및 접이식 답변 적용
        # height 설정을 통해 400px 고정 스크롤 박스 생성
        with st.container(height=400):
            if display_df.empty:
                st.write("검색 결과가 없습니다.")
            else:
                for _, row in display_df.iterrows():
                    with st.expander(f"📌 {row['title']}"):
                        st.write(row["conts"])


# 딕셔너리 선언 {'selectbox 항목' : '페이지명'...}
page_names_to_funcs = {
    "🏡 홈": page1,
    "🚗 자동차 등록현황 조회": page2,
    "🙋 FAQ": page3,
}

# 페이지 선택 결과 저장
if "page" not in st.session_state:
    st.session_state.page = "🏡 홈"

# 사이드 바에서 button으로 현재 페이지 선택
for page_name in page_names_to_funcs:
    if st.sidebar.button(page_name):
        st.session_state.page = page_name

# # 현재 페이지 표시
st.markdown(f"Home / **{st.session_state.page}**")

# 해당 페이지 부르기
page_names_to_funcs[st.session_state.page]()
