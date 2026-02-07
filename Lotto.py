import streamlit as st
import random
import pandas as pd
import numpy as np

# --- 페이지 설정 ---
st.set_page_config(
    page_title="로또 6/45 시뮬레이터",
    page_icon="🎱",
    layout="wide"
)

# --- 상수 및 확률 설정 (한국 로또 6/45 기준) ---
TOTAL_COMBINATIONS = 8145060

# 각 등수의 1게임당 당첨 확률
PROBS = {
    "1등": 1 / TOTAL_COMBINATIONS,
    "2등": 5 / TOTAL_COMBINATIONS, 
    "3등": 222 / TOTAL_COMBINATIONS, 
    "4등": 11115 / TOTAL_COMBINATIONS, 
    "5등": 182780 / TOTAL_COMBINATIONS 
}

FIXED_PRIZES = {
    "4등": 50000,
    "5등": 5000
}

# --- 함수 정의 ---

def get_ball_color(number):
    """로또 번호별 공 색상 반환"""
    if 1 <= number <= 10:
        return "#FBC400" # 노랑
    elif 11 <= number <= 20:
        return "#69C8F2" # 파랑
    elif 21 <= number <= 30:
        return "#FF7272" # 빨강
    elif 31 <= number <= 40:
        return "#AAAAAA" # 회색
    else:
        return "#B0D840" # 녹색

def draw_lotto_numbers():
    """1~45 중 6개 랜덤 추출 및 정렬"""
    return sorted(random.sample(range(1, 46), 6))

def calculate_win_prob_n(prob_one, n):
    """n장을 샀을 때 적어도 한 번 당첨될 확률"""
    return 1 - (1 - prob_one) ** n

# --- UI 구성 ---

st.title("🎱 로또 6/45 번호 추첨 & 확률 분석기")
st.markdown("한국 로또 방식(6/45)을 기반으로 번호를 추첨하고, 구매 수량에 따른 통계적 확률과 손익을 분석합니다.")

# 사이드바: 설정
with st.sidebar:
    st.header("⚙️ 설정")
    n_tickets = st.number_input("구매할 로또 장수 (n)", min_value=1, max_value=1000, value=5, step=1)
    
    st.markdown("---")
    st.subheader("💰 예상 당첨금 설정")
    st.caption("1~3등은 당첨금이 변동되므로 예상 금액을 입력하세요.")
    prize_1st = st.number_input("1등 예상 당첨금", value=2000000000, step=100000000, format="%d")
    prize_2nd = st.number_input("2등 예상 당첨금", value=50000000, step=1000000, format="%d")
    prize_3rd = st.number_input("3등 예상 당첨금", value=1500000, step=100000, format="%d")

    CURRENT_PRIZES = {
        "1등": prize_1st,
        "2등": prize_2nd,
        "3등": prize_3rd,
        "4등": FIXED_PRIZES["4등"],
        "5등": FIXED_PRIZES["5등"]
    }

    cost = n_tickets * 1000
    st.success(f"총 구매 비용: {cost:,}원")

# 탭 구성
tab1, tab2 = st.tabs(["🎲 번호 추첨", "📊 확률 및 손익 분석"])

# --- 탭 1: 번호 추첨 ---
with tab1:
    st.subheader(f"{n_tickets}게임 번호 생성")
    
    if st.button("번호 추첨하기", type="primary"):
        st.write(f"총 {n_tickets}게임의 번호를 생성합니다.")
        st.divider()
        
        for i in range(n_tickets):
            numbers = draw_lotto_numbers()
            
            # HTML 문자열 생성
            balls_html = ""
            for num in numbers:
                color = get_ball_color(num)
                balls_html += f'<div style="display: inline-flex; align-items: center; justify-content: center; width: 40px; height: 40px; background-color: {color}; border-radius: 50%; color: white; font-weight: bold; margin-right: 5px; box-shadow: 2px 2px 5px rgba(0,0,0,0.2);">{num}</div>'
            
            # HTML 렌더링
            st.markdown(f"""
            <div style="display: flex; align-items: center; margin-bottom: 10px;">
                <span style="font-weight: bold; margin-right: 15px; width: 80px;">Game {i+1}</span>
                {balls_html}
            </div>
            """, unsafe_allow_html=True)
            
        st.divider()

# --- 탭 2: 분석 ---
with tab2:
    st.subheader(f"📈 {n_tickets}장 구매 시 통계 분석")

    # 1. 확률 계산
    prob_any_win_one = sum(PROBS.values()) # 1장에 대한 당첨 확률
    prob_lose_all_n = (1 - prob_any_win_one) ** n_tickets # n장 모두 꽝일 확률
    prob_win_any_n = 1 - prob_lose_all_n # 적어도 하나 당첨될 확률

    # 2. 상세 데이터 및 총 기대값 계산
    data = []
    expected_return_total = 0 # (당첨금 * 확률 * n)의 합

    for rank, prob_one in PROBS.items():
        prob_n = calculate_win_prob_n(prob_one, n_tickets)
        prob_percent = prob_n * 100
        net_profit = CURRENT_PRIZES[rank] - cost
        
        # 기댓값 누적
        expected_return_total += (CURRENT_PRIZES[rank] * prob_one * n_tickets)

        data.append({
            "등수": rank,
            "1게임 당첨 확률": f"1/{round(1/prob_one):,}",
            f"{n_tickets}장 구매 시 당첨 확률": f"{prob_percent:.6f}%",
            "당첨금": f"{CURRENT_PRIZES[rank]:,}원",
            "당첨 시 순수익": f"{net_profit:,}원"
        })

    # --- 상단 메트릭 표시 ---
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            label="🎉 적어도 하나 당첨될 확률",
            value=f"{prob_win_any_n * 100:.2f}%",
            delta="5등 포함"
        )
    with col2:
        st.metric(
            label="😭 100% 꽝일 확률 (전체 낙첨)",
            value=f"{prob_lose_all_n * 100:.2f}%",
            delta_color="inverse",
            delta="전액 손실"
        )
    
    st.markdown("---")

    # --- 시나리오별 손익 계산 ---
    loss_when_fail = -cost

    if prob_win_any_n > 0:
        expected_revenue_if_win = expected_return_total / prob_win_any_n
        expected_profit_if_win = expected_revenue_if_win - cost
    else:
        expected_profit_if_win = 0

    st.markdown("#### 💰 시나리오별 예상 손익")
    
    col_sc1, col_sc2 = st.columns(2)
    
    with col_sc1:
        st.success(f"**📈 하나라도 당첨되었을 때 기대 순수익**")
        st.markdown(f"""
        당첨된 경우들만 모아서 평균을 내면 이 정도 수익입니다.
        ### **{expected_profit_if_win:,.0f} 원**
        """)
        
    with col_sc2:
        st.error(f"**📉 모두 꽝일 경우 (낙첨)**")
        st.markdown(f"""
        구매한 {n_tickets}장이 모두 휴지 조각이 됩니다.
        ### **{loss_when_fail:,} 원**
        """)

    st.markdown("---")
    
    # --- 상세 데이터 ---
    st.markdown("#### 📋 상세 등수별 확률")
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True) # 간격 추가

    # --- 전체 통계적 기대 손익 (디자인 개선됨) ---
    expected_net_value = expected_return_total - cost
    
    # 스타일 색상 결정 (손해면 붉은색 계열, 이득이면 초록색 계열)
    if expected_net_value < 0:
        box_bg = "#FFF5F5"
        box_border = "#FF4B4B"
        text_color = "#FF4B4B"
        msg = "📉 통계적으로 손해를 볼 확률이 높습니다."
    else:
        box_bg = "#F0FFF4"
        box_border = "#28A745"
        text_color = "#28A745"
        msg = "📈 기적적으로 기대값이 양수입니다!"

    # HTML/CSS로 카드 디자인 적용
    st.markdown(f"""
    <div style="
        background-color: {box_bg};
        border: 2px solid {box_border};
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin-top: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    ">
        <h3 style="margin-top: 0; color: #333; font-size: 1.2rem;">💡 전체 통계적 기대 손익 (Expected Value)</h3>
        <p style="color: #666; font-size: 0.95rem; margin-bottom: 10px;">
            {n_tickets}장({cost:,}원)을 구매했을 때, 당첨과 낙첨 모든 확률을 합친 수학적 평균값
        </p>
        <div style="
            font-size: 2.5rem; 
            font-weight: 800; 
            color: {text_color}; 
            margin: 15px 0;
        ">
            {expected_net_value:,.0f} 원
        </div>
        <p style="
            background-color: {text_color}; 
            color: white; 
            display: inline-block; 
            padding: 5px 15px; 
            border-radius: 20px; 
            font-size: 0.85rem;
            font-weight: bold;
        ">
            {msg}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<div style='text-align: right; color: #888; font-size: 0.8em; margin-top: 10px;'>※ 복권은 소액으로 건전하게 즐기세요.</div>", unsafe_allow_html=True)