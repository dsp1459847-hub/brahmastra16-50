import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title="MAYA AI - Deep Adaptive Master", layout="wide")

st.title("MAYA AI 🦅: Deep Adaptive & Fail-Tracker Engine")
st.markdown("Isme **Floating History**, **Red Box (Super Strong)** aur **Eliminated Numbers** sab shamil hain. Date Match 100% correct hai!")

# --- 1. Sidebar ---
st.sidebar.header("📁 Data Settings")
uploaded_file = st.sidebar.file_uploader("Upload CSV/Excel", type=['csv', 'xlsx'])
selected_end_date = st.sidebar.date_input("Calculation Date (T)")
max_limit = st.sidebar.slider("Elimination Limit", 2, 5, 4)

shift_order = ["DB", "SG", "FD", "GD", "ZA", "GL", "DS"]

if uploaded_file is not None:
    try:
        # Data Loading
        if uploaded_file.name.endswith('.csv'): df = pd.read_csv(uploaded_file)
        else: df = pd.read_excel(uploaded_file)
        
        df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
        df = df.sort_values(by='DATE').reset_index(drop=True)
        for col in shift_order:
            if col in df.columns: df[col] = pd.to_numeric(df[col], errors='coerce')

        filtered_df = df[df['DATE'].dt.date <= selected_end_date].copy()
        if len(filtered_df) == 0: st.stop()
        
        target_date_next = selected_end_date + timedelta(days=1)
        st.info(f"📅 **Data Read Up To:** {selected_end_date.strftime('%d %B %Y')} | 🎯 **Target Date (Match):** {target_date_next.strftime('%d %B %Y')}")

        # ==========================================
        # 1. FLOATING 5-DAY HISTORY BOX
        # ==========================================
        five_days_ago = selected_end_date - timedelta(days=4)
        history_5_days = filtered_df[(filtered_df['DATE'].dt.date >= five_days_ago) & (filtered_df['DATE'].dt.date <= selected_end_date)].copy()
        
        table_html = "<table style='width: 100%; border-collapse: collapse; text-align: center; font-size: 14px;'><tr><th style='border: 1px solid #444; padding: 5px; background: #00FF7F; color: black;'>DATE</th>"
        for shift in shift_order: table_html += f"<th style='border: 1px solid #444; padding: 5px; background: #00FF7F; color: black;'>{shift}</th>"
        table_html += "</tr>"
        if not history_5_days.empty:
            history_5_days['DATE_STR'] = history_5_days['DATE'].dt.strftime('%d %b %Y')
            for _, row in history_5_days.iterrows():
                table_html += f"<tr><td style='border: 1px solid #444; padding: 5px; color: white;'><b>{row['DATE_STR']}</b></td>"
                for shift in shift_order:
                    val = row[shift] if pd.notna(row[shift]) else "-"
                    disp_val = f"{int(val):02d}" if val != "-" else "-"
                    table_html += f"<td style='border: 1px solid #444; padding: 5px; color: white;'>{disp_val}</td>"
                table_html += "</tr>"
        else:
            table_html += "<tr><td colspan='8' style='border: 1px solid #444; padding: 10px; color: white;'>Data nahi hai</td></tr>"
        table_html += "</table>"

        st.markdown(f"""
        <style>
        .floating-header {{ position: fixed; top: 55px; left: 50%; transform: translateX(-50%); width: 85%; max-width: 900px; background-color: #1e1e1e; border: 2px solid #00FF7F; border-radius: 8px; z-index: 99999; box-shadow: 0 4px 15px rgba(0,0,0,0.8); }}
        .floating-summary {{ padding: 12px; font-weight: bold; color: #00FF7F; cursor: pointer; font-size: 16px; text-align: center; list-style: none; }}
        .floating-summary::-webkit-details-marker {{ display: none; }}
        .floating-content {{ padding: 15px; background-color: #121212; border-bottom-left-radius: 6px; border-bottom-right-radius: 6px; }}
        </style>
        <div class="floating-header"><details><summary class="floating-summary">🔽 📜 PICHLE 5 DIN KA OPEN RECORD (Click Here) 🔽</summary><div class="floating-content">{table_html}</div></details></div>
        """, unsafe_allow_html=True)

        # --- CORE DEEP LEARNING LOGIC ---
        def get_all_tiers(past_list):
            past_list = [int(x) for x in past_list if pd.notna(x)]
            scores = {n: 0 for n in range(100)}
            for days in range(1, min(46, len(past_list) + 1)):
                sheet = past_list[-days:]
                for num, freq in Counter(sheet).items(): scores[num] += freq * (1 + (1/days)) 
            ranked = sorted(range(100), key=lambda x: scores[x], reverse=True)
            return {'H': ranked[0:33], 'M': ranked[33:66], 'L': ranked[66:100]}

        def get_eliminated(past_list, limit):
            past_list = [int(x) for x in past_list if pd.notna(x)]
            elim = set()
            for days in range(1, min(16, len(past_list) + 1)):
                sheet = past_list[-days:]
                counts = Counter(sheet)
                if len(counts) == len(sheet) and len(sheet) > 1: elim.update(sheet)
                for num, freq in counts.items():
                    if freq >= limit: elim.add(num)
            return list(elim)

        def get_tier_name(num, tiers_dict):
            if num in tiers_dict['H']: return 'H'
            elif num in tiers_dict['M']: return 'M'
            elif num in tiers_dict['L']: return 'L'
            return 'FAIL'

        def render_ank(nums, jackpots):
            nums = list(set(nums)); nums.sort()
            html = "<div style='display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px;'>"
            for n in nums:
                bg = "#FF4B4B" if n in jackpots else "#00FF7F"
                border = "#ff9999" if n in jackpots else "#008000"
                font_c = "white" if n in jackpots else "black"
                html += f"<div style='background:{bg}; padding:10px; border-radius:8px; text-align:center; min-width:45px; border:2px solid {border}; box-shadow: 2px 2px 5px rgba(0,0,0,0.5);'>" \
                        f"<span style='font-size:20px; font-weight:bold; color:{font_c};'>{n:02d}</span></div>"
            html += "</div>"
            return html

        # --- SHIFT PROCESSING ---
        for shift in shift_order:
            if shift not in df.columns: continue
            
            history_today = filtered_df[shift].dropna().astype(int).tolist()
            if len(history_today) < 60: continue
            
            st.markdown("---")
            st.subheader(f"🧩 Shift: {shift}")

            with st.spinner(f"Fail-Tracker aur Deep Sequence Match ho raha hai..."):
                
                today_tiers = get_all_tiers(history_today)
                elim_nums = get_eliminated(history_today, max_limit)
                
                # Build Winner Sequence
                winner_sequence = []
                start_idx = max(20, len(history_today) - 60)
                for i in range(start_idx, len(history_today)):
                    hist_temp = history_today[:i]
                    actual_result = history_today[i]
                    t = get_all_tiers(hist_temp)
                    w_t = get_tier_name(actual_result, t)
                    winner_sequence.append(w_t)
                
                points = {'H': 0, 'M': 0, 'L': 0}
                
                for p_len in range(2, 8):
                    cur_pat = winner_sequence[-p_len:]
                    matches = []
                    for k in range(len(winner_sequence) - p_len):
                        if winner_sequence[k:k+p_len] == cur_pat:
                            if k + p_len < len(winner_sequence): matches.append(winner_sequence[k+p_len])
                    if matches:
                        top_m, top_c = Counter(matches).most_common(1)[0]
                        if (top_c / len(matches)) > 0.4: points[top_m] += (p_len * 1000)

                for w in winner_sequence[-5:]: points[w] += 500
                    
                if len(winner_sequence) > 0:
                    last_winner = winner_sequence[-1]
                    trap_matches = [winner_sequence[k+1] for k in range(len(winner_sequence)-1) if winner_sequence[k] == last_winner]
                    if trap_matches:
                        trap_top = Counter(trap_matches).most_common(1)[0][0]
                        points[trap_top] += 1500 

                # ==========================================
                # FINAL NUMBERS & SUPER STRONG (JACKPOTS)
                # ==========================================
                sorted_tiers = sorted(points.keys(), key=lambda x: points[x], reverse=True)
                best_tier_1 = sorted_tiers[0]
                final_green_level_nums = today_tiers[best_tier_1]
                
                # Lal Dabbe (Top High Quality Nums) using multi-timeframe
                tfs = [3, 5, 7, 10, 14, 15, 20, 25, 30]
                vote_tally = {n: 0 for n in final_green_level_nums}
                for tf in tfs:
                    if len(history_today) < tf: continue
                    counts = Counter(history_today[-tf:])
                    for n in final_green_level_nums:
                        if n in counts: vote_tally[n] += (counts[n] * (30/tf))
                
                super_jackpots = sorted(final_green_level_nums, key=lambda x: vote_tally[x], reverse=True)[:5]
                
                # Check Actual Result for Histry Match (T+1)
                actual_row_next = df[df['DATE'].dt.date == target_date_next]
                actual_val_next = int(actual_row_next.iloc[0][shift]) if not actual_row_next.empty and pd.notna(actual_row_next.iloc[0][shift]) else None
                is_hit = (actual_val_next in final_green_level_nums) if actual_val_next is not None else False

            # --- UI DISPLAY ---
            c_res, c_stat = st.columns([1, 2.5])
            with c_res:
                if actual_val_next is not None:
                    m_color = "#28a745" if is_hit else "#FF4B4B"
                    st.markdown(f"<div style='background:{m_color}; padding:10px; border-radius:8px; text-align:center; color:white;'>"
                                f"Match Result ({target_date_next.strftime('%d %b')}):<br><b style='font-size:26px;'>{actual_val_next:02d}</b><br>{'HIT! ✅' if is_hit else 'MISS ❌'}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div style='background:#555; padding:10px; border-radius:8px; text-align:center; color:white;'>"
                                f"Result ({target_date_next.strftime('%d %b')}):<br><b>Waiting...</b></div>", unsafe_allow_html=True)
            
            with c_stat:
                st.markdown(f"<div style='border:2px solid #00FF7F; padding:10px; border-radius:8px; background:#00FF7F15;'>"
                            f"<b style='color:#00FF7F; font-size:18px;'>🦅 ADAPTIVE LEADERBOARD</b><br>"
                            f"🥇 <b>Tier {sorted_tiers[0]}</b> = <b style='color:#00FF7F; font-size:18px;'>{points[sorted_tiers[0]]} Points</b> (Selected!)<br>"
                            f"🥈 Tier {sorted_tiers[1]} = {points[sorted_tiers[1]]} Points | 🥉 Tier {sorted_tiers[2]} = {points[sorted_tiers[2]]} Points</div>", unsafe_allow_html=True)

            st.markdown(f"### 🔥 THE GREEN LEVEL (Target: {len(final_green_level_nums)} Nums):")
            st.markdown(render_ank(final_green_level_nums, super_jackpots), unsafe_allow_html=True)

            # ELIMINATED NUMBERS DISPLAY (Niche)
            if elim_nums:
                st.markdown(f"<p style='color:#FF4B4B; margin-top:15px; margin-bottom:5px; font-weight:bold;'>⚠️ Eliminated Numbers (Limit {max_limit} Cross):</p>", unsafe_allow_html=True)
                elim_html = "<div style='display: flex; flex-wrap: wrap; gap: 5px;'>"
                for en in sorted(elim_nums):
                    elim_html += f"<div style='background:#2e2e2e; padding:4px; border-radius:4px; border:1px solid #555; font-size:12px; color:#aaa;'>{en:02d}</div>"
                elim_html += "</div>"
                st.markdown(elim_html, unsafe_allow_html=True)

            st.markdown("""<style>.block-container { padding-top: 6rem; }</style>""", unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Error: {e}")
                                                          
