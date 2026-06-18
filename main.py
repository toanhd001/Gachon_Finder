import streamlit as st
import json
import os
from modules.navigation import CampusGraph, render_navigation_tab
from modules.booking import RoomHashTable, BookingBST, quick_sort_rooms, binary_search_by_capacity, \
    filter_rooms_by_capacity, recommend_rooms
from modules.book_exchange import render_barter_ui

# 실행 환경: Streamlit 웹 UI (요구사항 4번 - 실행 환경 명시)
<<<<<<< HEAD
st.set_page_config(page_title="Gachon Finder Pro", page_icon="🦁", layout="wide")

NAV_HOME = "🏠 홈"
NAV_ANALYTICS = "📊 캠퍼스 지도 분석 & 자원 관리"
NAV_BARTER = "🔄 자동 교재 교환 시스템 (G-Barter)"
NAV_OPTIONS = [NAV_HOME, NAV_ANALYTICS, NAV_BARTER]
=======
# CRITICAL: layout="wide" prevents container compression
st.set_page_config(page_title="Gachon Campus Finder", page_icon="🏫", layout="wide")
>>>>>>> 825d60162aa3cb1156238e9b192f1fa98a5279b9

# 데이터 로드
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, 'data', 'campus_map.json'), 'r', encoding='utf-8') as f:
    map_data = json.load(f)
with open(os.path.join(BASE_DIR, 'data', 'facilities.json'), 'r', encoding='utf-8') as f:
    facility_data = json.load(f)

gachon_graph = CampusGraph(map_data)

# 해시 테이블 및 BST 전역 세션 유지 (Streamlit 특성 대응)
if 'room_handler' not in st.session_state:
    st.session_state.room_handler = RoomHashTable(size=10)
    for room in facility_data["rooms"]:
        st.session_state.room_handler.insert(room["room_id"], room)

if 'booking_tree' not in st.session_state:
    st.session_state.booking_tree = BookingBST()


def inject_layout_styles():
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {
            background-color: var(--background-color);
            color: var(--text-color);
        }

        section[data-testid="stSidebar"] .stMarkdown,
        section[data-testid="stSidebar"] .stMarkdown p,
        section[data-testid="stSidebar"] .stMarkdown h1,
        section[data-testid="stSidebar"] .stMarkdown h2,
        section[data-testid="stSidebar"] .stMarkdown h3,
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] .stRadio label,
        section[data-testid="stSidebar"] .stRadio label span,
        section[data-testid="stSidebar"] .stRadio label p,
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
            color: var(--text-color);
        }

        section[data-testid="stSidebar"] .stRadio label {
            font-weight: 600;
        }

        .welcome-hero {
            background: linear-gradient(
                135deg,
                color-mix(in srgb, var(--secondary-background-color) 92%, #1e3a5f) 0%,
                var(--secondary-background-color) 55%,
                color-mix(in srgb, var(--secondary-background-color) 88%, #2563eb) 100%
            );
            border: 1px solid color-mix(in srgb, var(--text-color) 12%, transparent);
            border-radius: 18px;
            padding: 3rem 2.5rem 2.75rem;
            margin-bottom: 2rem;
            text-align: center;
            box-shadow: 0 8px 32px color-mix(in srgb, #1e3a5f 8%, transparent);
        }
        .welcome-hero .hero-eyebrow {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.22em;
            text-transform: uppercase;
            color: color-mix(in srgb, var(--text-color) 55%, #2563eb);
            margin-bottom: 0.85rem;
        }
        .welcome-hero .hero-title {
            font-size: 2.65rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            color: var(--text-color);
            margin: 0 0 0.65rem;
            line-height: 1.15;
        }
        .welcome-hero .hero-subtitle {
            font-size: 1.12rem;
            font-weight: 600;
            color: color-mix(in srgb, var(--text-color) 88%, #2563eb);
            margin: 0 0 1.1rem;
            line-height: 1.5;
        }
        .welcome-hero .hero-desc {
            font-size: 0.98rem;
            color: var(--text-color);
            opacity: 0.82;
            line-height: 1.75;
            max-width: 820px;
            margin: 0 auto;
        }
        .section-heading {
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            color: var(--text-color);
            margin: 0 0 0.35rem;
        }
        .module-card-title {
            font-size: 1.08rem;
            font-weight: 800;
            color: var(--text-color);
            margin-bottom: 0.65rem;
            letter-spacing: 0.02em;
        }
        .module-card-tag {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #2563eb;
            background: color-mix(in srgb, #2563eb 12%, transparent);
            border: 1px solid color-mix(in srgb, #2563eb 28%, transparent);
            border-radius: 999px;
            padding: 0.2rem 0.65rem;
            margin-bottom: 0.75rem;
        }
        .module-card-desc {
            font-size: 0.9rem;
            color: var(--text-color);
            opacity: 0.82;
            line-height: 1.65;
        }
        .module-card-desc b {
            font-weight: 700;
            opacity: 1;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_welcome_page():
    st.markdown(
        """
        <div class="welcome-hero">
            <div class="hero-eyebrow">Enterprise Resource Platform</div>
            <h1 class="hero-title">GACHON FINDER PRO</h1>
            <p class="hero-subtitle">
                자원 관리 및 이동 경로 최적화 통합 시스템 (Enterprise Edition)
            </p>
            <p class="hero-desc">
                가천대학교 캠퍼스 생태계를 위한 핵심 알고리즘(Core Algorithms) 기반 플랫폼으로,
                공간 경로 탐색과 폐쇄형 교환 거래 조정을 지원합니다.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<p class="section-heading">📦 핵심 모듈 구조 (CORE MODULES)</p>',
        unsafe_allow_html=True,
    )
    st.caption("2계층 모듈형 아키텍처 — Spatial Routing Engine & Trade Matching Engine")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown('<span class="module-card-tag">Subsystem 01</span>', unsafe_allow_html=True)
            st.markdown(
                '<p class="module-card-title">모듈 1: 공간 경로 탐색 &amp; 자원 관리</p>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<p class="module-card-desc">'
                '<b>Core Algorithms:</b> Dijkstra Shortest Path, A* Heuristic Search<br>'
                '<b>Data Structures:</b> Adjacency List Graph, Hash Table (Chaining), Binary Search Tree<br>'
                '<b>Operational Scope:</b> Campus spatial routing, publication inventory lookup, '
                'and classroom resource allocation.'
                '</p>',
                unsafe_allow_html=True,
            )

    with col2:
        with st.container(border=True):
            st.markdown('<span class="module-card-tag">Subsystem 02</span>', unsafe_allow_html=True)
            st.markdown(
                '<p class="module-card-title">모듈 2: G-Barter — 교환 매칭 시스템</p>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<p class="module-card-desc">'
                '<b>Core Algorithms:</b> DFS Cycle Detection, Greedy Matching, KMP Pattern Search<br>'
                '<b>Data Structures:</b> Directed Graph (NetworkX), MySQL Relational Store<br>'
                '<b>Operational Scope:</b> Closed-loop textbook barter orchestration '
                'and multi-party trade cycle discovery.'
                '</p>',
                unsafe_allow_html=True,
            )

    st.markdown("")
    st.markdown(
        '<p class="section-heading">⚙️ 알고리즘 및 데이터 구조 사양 (TECHNICAL SPECS)</p>',
        unsafe_allow_html=True,
    )
    st.caption("시스템에 구현된 각 알고리즘 엔진의 표준화된 기술 사양")

    summary_rows = [
        {
            "Engine Name": "Campus Navigation Engine",
            "Data Structures Applied": "Adjacency List Graph, Min-Heap Priority Queue",
            "Algorithmic Complexity / Core Logic": "Dijkstra O((V+E) log V) · A* Heuristic Search",
            "Target Objective": "Shortest-path spatial routing across campus topology",
        },
        {
            "Engine Name": "Publication Resource Center",
            "Data Structures Applied": "Chaining Hash Table, Binary Search Tree (BST)",
            "Algorithmic Complexity / Core Logic": "O(1) Hash Lookup · Quick Sort O(n log n) · BST O(log n)",
            "Target Objective": "Resource allocation, room ranking & capacity-based recommendation",
        },
        {
            "Engine Name": "G-Barter Exchange Engine",
            "Data Structures Applied": "Directed Graph (NetworkX), MySQL Relational Schema",
            "Algorithmic Complexity / Core Logic": "DFS Cycle Detection O(V+E) · Greedy Matching · KMP Search",
            "Target Objective": "Circular exchange loop discovery & multi-node trade orchestration",
        },
    ]

    st.dataframe(summary_rows, use_container_width=True, hide_index=True)

    st.success(
        "시스템 시작: 왼쪽 **시스템 기능 메뉴**에서 원하는 모듈을 선택하여 알고리즘 엔진을 실행하세요."
    )


def render_analytics_publication_center():
    st.header("📊 출판물 & 자원 관리 센터")
    st.caption("Hash Table lookup, BST reservations, Quick Sort ranking, Binary Search, and room recommendation.")

    rooms = st.session_state.room_handler.values()
    sorted_rooms = quick_sort_rooms(rooms)
    capacities = [room["capacity"] for room in sorted_rooms]
    available_count = sum(1 for room in rooms if room["status"] == "Available")
    occupied_count = sum(1 for room in rooms if room["status"] == "Occupied")
    maintenance_count = sum(1 for room in rooms if room["status"] == "Maintenance")

    metric_cols = st.columns(4)
    metric_cols[0].metric("Total rooms", len(rooms))
    metric_cols[1].metric("Available", available_count)
    metric_cols[2].metric("Occupied", occupied_count)
    metric_cols[3].metric("Hash load factor", f"{st.session_state.room_handler.load_factor():.2f}")

    if maintenance_count:
        st.warning(f"{maintenance_count} room(s) are under maintenance and excluded from default recommendations.")

    sub_tab1, sub_tab2, sub_tab3, sub_tab4 = st.tabs([
        "Hash Lookup",
        "BST Booking",
        "Sort & Search",
        "Smart Filter"
    ])

    with sub_tab1:
        left, right = st.columns([1, 1.2])
        with left:
            st.subheader("O(1) classroom lookup")
            room_options = [room["room_id"] for room in sorted_rooms]
            room_id = st.selectbox("Room ID", room_options, index=0)
            if st.button("Lookup room in hash table", type="primary", use_container_width=True):
                room = st.session_state.room_handler.search(room_id)
                if room:
                    st.success(f"{room_id} found in the chaining hash table.")
                    st.json(room)
                else:
                    st.error("Room not found.")
        with right:
            st.subheader("Hash bucket diagnostics")
            st.caption("Shows how room IDs are distributed across chained buckets.")
            st.dataframe(st.session_state.room_handler.bucket_summary(), use_container_width=True, hide_index=True)

    with sub_tab2:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Create or update reservation")
            st_id_in = st.number_input("Student ID", step=1, value=202000000)
            available_rooms = [room["room_id"] for room in sorted_rooms if room["status"] == "Available"]
            r_id_in = st.selectbox("Available room", available_rooms) if available_rooms else None
            if not available_rooms:
                st.warning("No rooms are currently available for booking.")
            if st.button("Confirm reservation", type="primary", use_container_width=True, disabled=not available_rooms):
                room = st.session_state.room_handler.search(r_id_in)
                if not room:
                    st.error("This room ID is not registered.")
                elif room["status"] != "Available":
                    st.error("This room is not available right now.")
                else:
                    st.session_state.booking_tree.insert(st_id_in, r_id_in)
                    st.session_state.room_handler.update_status(r_id_in, "Occupied")
                    st.success(f"Reservation saved in BST: {st_id_in} -> {r_id_in}")
                    st.rerun()
        with c2:
            st.subheader("Search reservation")
            st_id_out = st.number_input("Student ID to search", step=1, value=202000000)
            if st.button("Search BST", use_container_width=True):
                res = st.session_state.booking_tree.search(st_id_out)
                if res:
                    st.info(f"Student {st_id_out} currently reserved **{res.room_id}**.")
                else:
                    st.error("No reservation found.")

        st.subheader("BST in-order reservation table")
        reservation_rows = st.session_state.booking_tree.inorder()
        if reservation_rows:
            st.dataframe(reservation_rows, use_container_width=True, hide_index=True)
        else:
            st.info("No reservations yet. Add one above to see the BST traversal result.")

    with sub_tab3:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.subheader("Quick Sort by capacity")
            if st.button("Run Quick Sort", use_container_width=True):
                st.dataframe(sorted_rooms, use_container_width=True, hide_index=True)
        with c2:
            st.subheader("Binary Search exact capacity")
            target_cap = st.number_input("Capacity to find", step=5, value=60)
            if st.button("Run Binary Search", use_container_width=True):
                match = binary_search_by_capacity(sorted_rooms, target_cap)
                if match:
                    st.success(f"Match: {match['room_id']} ({match['capacity']} seats)")
                    st.json(match)
                else:
                    st.error("No classroom has exactly that capacity.")

        st.subheader("Smart room recommendation")
        buildings = ["Any"] + sorted({room["building"] for room in rooms})
        rec_cols = st.columns(3)
        needed_capacity = rec_cols[0].number_input("Minimum seats", min_value=1, value=45, step=5)
        preferred_building = rec_cols[1].selectbox("Preferred building", buildings)
        available_only = rec_cols[2].checkbox("Available only", value=True)

        recommendations = recommend_rooms(rooms, needed_capacity, preferred_building, available_only)
        if recommendations:
            st.dataframe(recommendations, use_container_width=True, hide_index=True)
            best = recommendations[0]
            st.success(
                f"Best match: {best['room_id']} with {best['capacity']} seats "
                f"({best['capacity_gap']} extra seats)."
            )
        else:
            st.warning("No room matches the selected recommendation filters.")

    with sub_tab4:
        st.subheader("Interactive classroom table")
        selected_capacity = st.slider(
            "Capacity range",
            min_value=min(capacities),
            max_value=max(capacities),
            value=(min(capacities), max(capacities)),
            step=5,
        )
        filtered_rooms = filter_rooms_by_capacity(sorted_rooms, selected_capacity[0], selected_capacity[1])

        status_filter = st.multiselect(
            "Status",
            ["Available", "Occupied", "Maintenance"],
            default=["Available", "Occupied", "Maintenance"],
        )
        filtered_rooms = [room for room in filtered_rooms if room["status"] in status_filter]

        st.metric("Matching rooms", len(filtered_rooms))
        st.dataframe(filtered_rooms, use_container_width=True, hide_index=True)


# =====================================================================
# Sidebar Navigation
# =====================================================================
inject_layout_styles()

def render_analytics_module():
    st.header("📊 캠퍼스 지도 분석 & 자원 관리")
    st.caption("캠퍼스 공간 분석 및 출판물·강의실 자원 통합 관리 플랫폼")

    tab_map, tab_publication = st.tabs([
        "🗺️ 캠퍼스 지도 분석",
        "📚 출판물 & 강의실 관리",
    ])

    with tab_map:
        render_navigation_tab(gachon_graph)

    with tab_publication:
        render_analytics_publication_center()


with st.sidebar:
    st.markdown("### 시스템 기능 메뉴")
    st.markdown("---")
    active_page = st.radio(
        "Menu",
        NAV_OPTIONS,
        index=0,
        label_visibility="collapsed",
        key="sidebar_nav",
    )
    st.markdown("---")
    st.caption("Gachon Finder Pro · 2026 Algorithm Project")

# =====================================================================
# Main Header
# =====================================================================
st.title("🦁 Gachon Finder Pro")
st.caption("2026 알고리즘 기말 프로젝트 결과물 - 각 멤버별 독립 모듈화 구현")

# =====================================================================
# Page Routing
# =====================================================================
if active_page == NAV_HOME:
    render_welcome_page()

elif active_page == NAV_ANALYTICS:
    render_analytics_module()

elif active_page == NAV_BARTER:
    render_barter_ui()
