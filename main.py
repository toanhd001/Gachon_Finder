import streamlit as st
import json
import os
import base64
from modules.navigation import CampusGraph, render_navigation_tab
from modules.booking import RoomHashTable, BookingBST, quick_sort_rooms, binary_search_by_capacity, \
    filter_rooms_by_capacity, recommend_rooms
from modules.book_exchange import render_barter_ui

# 실행 환경: Streamlit 웹 UI (요구사항 4번 - 실행 환경 명시)
st.set_page_config(page_title="Gachon Finder Pro", page_icon="🦁", layout="wide")

NAV_HOME = "🏠 홈"
NAV_ANALYTICS = "📊 캠퍼스 지도 분석 & 자원 관리"
NAV_BARTER = "🔄 자동 교재 교환 시스템 (G-Barter)"
NAV_OPTIONS = [NAV_HOME, NAV_ANALYTICS, NAV_BARTER]

# 데이터 로드
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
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
        /* Reduce default top padding so the hero image sits near the top */
        section[data-testid="stMain"] .block-container {
            padding-top: 1.5rem;
        }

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
        section[data-testid="stSidebar"] label {
            color: var(--text-color);
        }

        /* ===== Sidebar navigation as full-width cards ===== */
        section[data-testid="stSidebar"] .stRadio > label {
            display: none;
        }

        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
            display: flex;
            flex-direction: column;
            gap: 0.6rem;
        }

        /* Hide the default radio circle */
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label > div:first-child {
            display: none !important;
        }

        /* Each option becomes a card */
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label {
            display: flex;
            align-items: center;
            width: 100%;
            margin: 0;
            padding: 0.85rem 1rem;
            border-radius: 8px;
            border: 1px solid color-mix(in srgb, var(--text-color) 12%, transparent);
            background: var(--secondary-background-color);
            cursor: pointer;
            transition: all 0.18s ease-in-out;
            box-shadow: 0 1px 2px color-mix(in srgb, #1e3a8a 6%, transparent);
        }

        /* Label text + icon sizing */
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label p {
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--text-color);
            margin: 0;
            transition: color 0.18s ease-in-out;
        }

        /* Enlarge the leading emoji icon for visual emphasis */
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label p::first-letter {
            font-size: 1.4rem;
            margin-right: 0.15rem;
        }

        /* Hover: light blue background, highlighted text */
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label:hover {
            background: #e0f2fe;
            border-color: #7dd3fc;
            transform: translateX(2px);
            box-shadow: 0 4px 12px color-mix(in srgb, #2563eb 14%, transparent);
        }
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label:hover p {
            color: #0369a1;
        }

        /* Active (checked) option: primary blue background, white text */
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label:has(input:checked) {
            background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
            border-color: #1d4ed8;
            box-shadow: 0 6px 18px color-mix(in srgb, #2563eb 35%, transparent);
        }
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label:has(input:checked) p {
            color: #ffffff;
        }
        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label:has(input:checked):hover {
            transform: none;
        }

        .welcome-hero {
            position: relative;
            overflow: hidden;
            background: linear-gradient(
                125deg,
                #1e3a8a 0%,
                #2563eb 38%,
                #0891b2 72%,
                #7c3aed 100%
            );
            border: 1px solid color-mix(in srgb, #ffffff 18%, transparent);
            border-radius: 20px;
            padding: 0;
            margin-bottom: 2rem;
            text-align: center;
            box-shadow: 0 16px 40px color-mix(in srgb, #1e3a8a 28%, transparent);
        }
        .welcome-hero .hero-visual {
            width: 100%;
            max-height: 280px;
            object-fit: cover;
            display: block;
            border-radius: 20px 20px 0 0;
            opacity: 0.95;
        }
        .welcome-hero .hero-content {
            padding: 1.75rem 2rem 2.1rem;
            background: linear-gradient(
                180deg,
                color-mix(in srgb, #0f172a 10%, transparent) 0%,
                color-mix(in srgb, #0f172a 35%, transparent) 100%
            );
        }
        .welcome-hero .hero-eyebrow {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.22em;
            text-transform: uppercase;
            color: #bfdbfe;
            margin-bottom: 0.75rem;
        }
        .welcome-hero .hero-title {
            font-size: 2.15rem;
            font-weight: 800;
            letter-spacing: 0.05em;
            color: #ffffff;
            margin: 0 0 0.55rem;
            line-height: 1.2;
            text-shadow: 0 2px 12px color-mix(in srgb, #0f172a 35%, transparent);
        }
        .welcome-hero .hero-subtitle {
            font-size: 1rem;
            font-weight: 600;
            color: #e0f2fe;
            margin: 0 0 0.85rem;
            line-height: 1.5;
        }
        .welcome-hero .hero-desc {
            font-size: 0.92rem;
            color: #f8fafc;
            opacity: 0.92;
            line-height: 1.75;
            max-width: 820px;
            margin: 0 auto;
        }
        .visual-showcase-wrap {
            border-radius: 16px;
            overflow: hidden;
            border: 1px solid color-mix(in srgb, #2563eb 22%, transparent);
            margin: 0.25rem 0 1.5rem;
            box-shadow: 0 10px 28px color-mix(in srgb, #2563eb 10%, transparent);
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
        .module-card-shell {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid color-mix(in srgb, var(--text-color) 10%, transparent);
            background: var(--secondary-background-color);
            height: 100%;
        }
        .module-card-shell.shell-map {
            border-top: 4px solid #0ea5e9;
        }
        .module-card-shell.shell-resource {
            border-top: 4px solid #22c55e;
        }
        .module-card-shell.shell-barter {
            border-top: 4px solid #f97316;
        }
        .module-card-image {
            width: 100%;
            height: 140px;
            object-fit: cover;
            display: block;
        }
        .module-card-body {
            padding: 0.9rem 1rem 1.1rem;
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
        .module-card-tag.tag-map {
            color: #0369a1;
            background: #e0f2fe;
            border: 1px solid #7dd3fc;
        }
        .module-card-tag.tag-resource {
            color: #15803d;
            background: #dcfce7;
            border: 1px solid #86efac;
        }
        .module-card-tag.tag-barter {
            color: #c2410c;
            background: #ffedd5;
            border: 1px solid #fdba74;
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
        .flow-section-caption {
            font-size: 0.88rem;
            color: var(--text-color);
            opacity: 0.72;
            margin: 0 0 0.85rem;
        }
        .home-cta-banner {
            display: flex;
            align-items: center;
            gap: 1.1rem;
            background: linear-gradient(135deg, #e0f2fe 0%, #dbeafe 48%, #eff6ff 100%);
            border: 1px solid #93c5fd;
            border-radius: 16px;
            padding: 1.35rem 1.6rem;
            margin-top: 0.5rem;
            box-shadow: 0 10px 28px color-mix(in srgb, #2563eb 12%, transparent);
        }
        .home-cta-banner .cta-icon {
            font-size: 2.2rem;
            line-height: 1;
            flex-shrink: 0;
        }
        .home-cta-banner .cta-title {
            font-size: 1.22rem;
            font-weight: 800;
            color: #1e3a8a;
            margin: 0 0 0.35rem;
            letter-spacing: 0.02em;
        }
        .home-cta-banner .cta-desc {
            font-size: 0.95rem;
            color: #1e40af;
            margin: 0;
            line-height: 1.6;
        }
        .home-cta-banner .cta-desc strong {
            color: #1d4ed8;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_module_flowchart():
    flow_dot = """
    digraph GachonModules {
        graph [
            rankdir=LR,
            bgcolor="transparent",
            splines=ortho,
            nodesep=0.55,
            ranksep=0.75,
            fontname="Malgun Gothic"
        ];
        node [
            shape=box,
            style="rounded,filled",
            fontname="Malgun Gothic",
            fontsize=11,
            margin="0.22,0.14"
        ];
        edge [color="#64748b", penwidth=1.2, fontname="Malgun Gothic", fontsize=10];

        home [
            label="🏠 홈 대시보드\\nGachon Finder Pro",
            fillcolor="#dbeafe",
            color="#2563eb"
        ];
        map_mod [
            label="🗺️ 모듈 1 · 캠퍼스 지도\\nDijkstra · A* Search",
            fillcolor="#ecfeff",
            color="#0891b2"
        ];
        resource_mod [
            label="📅 모듈 2 · 강의실·자원 관리\\nHash Table · BST · Quick Sort",
            fillcolor="#f0fdf4",
            color="#16a34a"
        ];
        barter_mod [
            label="🔄 모듈 3 · G-Barter\\nDFS Cycle · Greedy · KMP",
            fillcolor="#fff7ed",
            color="#ea580c"
        ];

        home -> map_mod -> resource_mod -> barter_mod;
        barter_mod -> home [style=dashed, label="통합 피드백"];
    }
    """
    st.graphviz_chart(flow_dot, use_container_width=True)


def asset_path(filename):
    return os.path.join(ASSETS_DIR, filename)


def render_welcome_page():
    hero_path = asset_path("hero_campus_platform.png")
    if os.path.exists(hero_path):
        st.image(hero_path, use_container_width=True)

    st.markdown(
        """
        <div class="welcome-hero">
            <div class="hero-content" style="border-radius:20px;">
                <div class="hero-eyebrow">Enterprise Resource Platform</div>
                <h1 class="hero-title">GACHON FINDER PRO</h1>
                <p class="hero-subtitle">
                    자원 관리 및 이동 경로 최적화 통합 시스템
                </p>
                <p class="hero-desc">
                    가천대학교 캠퍼스 생태계를 위한 핵심 알고리즘(Core Algorithms) 기반 플랫폼으로,
                    공간 경로 탐색과 폐쇄형 교환 거래 조정을 지원합니다.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    showcase_path = asset_path("modules_showcase.png")
    if os.path.exists(showcase_path):
        st.markdown(
            '<p class="section-heading">🎨 플랫폼 비주얼 개요 (VISUAL OVERVIEW)</p>',
            unsafe_allow_html=True,
        )
        st.caption("지도 · 자원 · 교환 매칭을 하나의 캠퍼스 생태계로 연결합니다.")
        st.image(showcase_path, use_container_width=True)

    st.markdown(
        '<p class="section-heading">📦 핵심 모듈 구조 (CORE MODULES)</p>',
        unsafe_allow_html=True,
    )
    st.caption("3계층 모듈형 아키텍처 — 지도 · 자원 · 교환 매칭 엔진")

    module_cards = [
        {
            "shell": "shell-map",
            "tag": "tag-map",
            "label": "Module 01",
            "title": "캠퍼스 지도 분석",
            "image": "module_navigation.png",
            "desc": (
                "<b>Algorithms:</b> Dijkstra, A* Search<br>"
                "<b>Structures:</b> Adjacency List Graph<br>"
                "<b>Scope:</b> Campus spatial routing & shortest-path visualization"
            ),
        },
        {
            "shell": "shell-resource",
            "tag": "tag-resource",
            "label": "Module 02",
            "title": "강의실 · 자원 관리",
            "image": "module_resource.png",
            "desc": (
                "<b>Algorithms:</b> Quick Sort, Binary Search<br>"
                "<b>Structures:</b> Hash Table, BST<br>"
                "<b>Scope:</b> Room lookup, reservation & capacity recommendation"
            ),
        },
        {
            "shell": "shell-barter",
            "tag": "tag-barter",
            "label": "Module 03",
            "title": "G-Barter 교환 매칭",
            "image": "module_barter.png",
            "desc": (
                "<b>Algorithms:</b> DFS Cycle, Greedy, KMP<br>"
                "<b>Structures:</b> Directed Graph, MySQL<br>"
                "<b>Scope:</b> Multi-party textbook barter orchestration"
            ),
        },
    ]

    col1, col2, col3 = st.columns(3)
    for col, card in zip([col1, col2, col3], module_cards):
        image_path = asset_path(card["image"])

        with col:
            if os.path.exists(image_path):
                st.image(image_path, use_container_width=True)

            st.markdown(
                f"""
                <div class="module-card-shell {card['shell']}">
                    <div class="module-card-body">
                        <span class="module-card-tag {card['tag']}">{card['label']}</span>
                        <p class="module-card-title">{card['title']}</p>
                        <p class="module-card-desc">{card['desc']}</p>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("")
    st.markdown(
        '<p class="section-heading">🔀 모듈 상호작용 플로우 (SYSTEM FLOW)</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="flow-section-caption">홈 대시보드에서 3개 모듈이 어떻게 연결되는지 한눈에 확인하세요.</p>',
        unsafe_allow_html=True,
    )

    try:
        render_module_flowchart()
    except Exception as exc:
        st.warning(f"Flowchart를 표시할 수 없습니다. Graphviz 설치 후 다시 시도하세요. ({exc})")

    st.markdown("")
    st.markdown(
        """
        <div class="home-cta-banner">
            <div class="cta-icon">🚀</div>
            <div class="cta-copy">
                <p class="cta-title">시스템 시작하기</p>
                <p class="cta-desc">
                    왼쪽 <strong>시스템 기능 메뉴</strong>에서
                    <strong>캠퍼스 지도 분석</strong> · <strong>자원 관리</strong> ·
                    <strong>G-Barter</strong> 모듈을 선택해 알고리즘 엔진을 실행하세요.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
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
    gachon_logo_path = asset_path("gachon_logo.png")
    if os.path.exists(gachon_logo_path):
        logo_col = st.columns([1, 2, 1])[1]
        logo_col.image(gachon_logo_path, use_container_width=True)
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
