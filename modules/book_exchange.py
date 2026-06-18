import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import urllib.parse
from modules.db_helper import (
    init_database,
    authenticate_student,
    register_student,
    get_student_by_id,
    update_contact_info,
    sync_user_search_demand,
    get_all_students,
    count_total_students,
    count_total_books,
    delete_student_cascade,
    delete_book_admin,
    delete_book_listing,
    delete_wishlist_entry,
    add_owned_book,
    add_demand_wishlist,
    get_student_owned_books,
    get_student_wishlist_demands,
    get_marketplace_listings,
    build_students_data_from_db,
    get_cycle_trade_directory,
)


# ==========================================
# [프로그램 완성코드 필수 기재 사항]
# 1. 실행 환경: Streamlit 웹 애플리케이션 (Python 3.9+)
# 2. 필수 라이브러리: streamlit, pandas, networkx, matplotlib
# 3. 핵심 알고리즘: DFS Cycle Detection (NetworkX), KMP 문자열 매칭 (공개 거래소 검색)
# 4. Input 데이터: MySQL gachon_barter + 가천대학교 IT학과 학생 교재 물물교환 데이터
# ==========================================

def logout_action():
    st.session_state.logged_in = False
    st.session_state.current_user = None
    st.session_state.dfs_result = None
    st.session_state.dfs_search_failed = False
    st.session_state.dfs_active_query = ""


def refresh_current_user():
    if st.session_state.current_user:
        updated = get_student_by_id(st.session_state.current_user["student_id"])
        if updated:
            st.session_state.current_user = updated


def find_barter_cycles(data):
    graph = {u: [] for u in data}
    for u in data:
        for v in data:
            if u != v and data[u]["has"] == data[v]["wants"]:
                graph[u].append(v)

    G = nx.DiGraph(graph)
    try:
        cycles = list(nx.simple_cycles(G))
        return [c for c in cycles if len(c) >= 2], graph
    except Exception:
        return [], graph


def count_active_mismatches(data):
    has_books = {info["has"] for info in data.values()}
    want_books = {info["wants"] for info in data.values()}
    mismatches = 0

    for info in data.values():
        no_buyer = info["has"] not in want_books
        no_supplier = info["wants"] not in has_books

        if no_buyer or no_supplier:
            mismatches += 1

    return mismatches


def _build_kmp_lps(pattern):
    lps = [0] * len(pattern)
    prefix_len = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[prefix_len]:
            prefix_len += 1
            lps[i] = prefix_len
            i += 1
        elif prefix_len:
            prefix_len = lps[prefix_len - 1]
        else:
            lps[i] = 0
            i += 1

    return lps


def kmp_contains(text, pattern):
    """KMP 문자열 매칭 — O(len(text) + len(pattern))"""
    if not pattern:
        return True

    if not text:
        return False

    lps = _build_kmp_lps(pattern)
    i = 0
    j = 0

    while i < len(text):
        if text[i] == pattern[j]:
            i += 1
            j += 1

            if j == len(pattern):
                return True
        elif j:
            j = lps[j - 1]
        else:
            i += 1

    return False


def kmp_match_book_fields(book_name, wanted_book_name, query):
    normalized_query = query.lower().replace(" ", "")

    if not normalized_query:
        return True

    for field in (book_name, wanted_book_name):
        normalized_text = field.lower().replace(" ", "")

        if kmp_contains(normalized_text, normalized_query):
            return True

    return False


def get_node_label(node_key, students_data):
    info = students_data.get(node_key, {})
    username = info.get("username", node_key)
    book_name = info.get("has", "")
    return f"{username}\n({book_name})"


def find_user_cycles(cycles, students_data, student_id):
    user_cycles = [
        cycle for cycle in cycles
        if any(students_data.get(node, {}).get("student_id") == student_id for node in cycle)
    ]
    user_cycles.sort(key=len)
    return user_cycles


def build_admin_student_table():
    students = get_all_students()
    rows = []

    for row in students:
        rows.append({
            "학번": row["student_id"],
            "이름": row["username"],
            "비밀번호 (생년월일 6자리)": row.get("password") or "—",
            "전화번호": row.get("contact_info") or "미등록",
            "역할": row.get("role", "student"),
        })

    return rows


def render_cycle_graph(cycle, students_data):
    cycle_graph = nx.DiGraph()
    labels = {}

    for j in range(len(cycle)):
        u = cycle[j]
        v = cycle[(j + 1) % len(cycle)]
        cycle_graph.add_edge(u, v)
        labels[u] = get_node_label(u, students_data)

    plt.rcParams["font.family"] = "Malgun Gothic"
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(6, 5))
    pos = nx.circular_layout(cycle_graph)

    nx.draw_networkx_nodes(cycle_graph, pos, node_color="#4EA8DE", node_size=1400, ax=ax)
    nx.draw_networkx_labels(
        cycle_graph, pos, labels=labels, font_size=8,
        font_weight="bold", font_family="Malgun Gothic", ax=ax,
    )
    nx.draw_networkx_edges(
        cycle_graph, pos, edge_color="#FF6B6B", width=2.2,
        arrows=True, arrowsize=18, arrowstyle="-|>",
        connectionstyle="arc3,rad=0.08", ax=ax,
    )

    ax.margins(0.3)
    ax.axis("off")
    fig.tight_layout(pad=1.5)
    st.pyplot(fig)
    plt.close(fig)


def render_phone_directory(cycle, students_data):
    contacts = get_cycle_trade_directory(cycle, students_data)

    if not contacts:
        return

    st.markdown("#### 📞 교환 매칭 사이클 연락망")
    st.caption("사이클 참여자에게 연락하여 교환 매칭을 완료하세요.")

    rows = [{
        "학번": c["student_id"],
        "이름": c["username"],
        "보유 교재": c["has"],
        "필요 교재": c["wants"],
        "전화번호": c["contact_info"],
        "조정 안내": (
            f"{c['contact_info']}번으로 {c['username']}님에게 연락하여 "
            f"교환 사이클 매칭을 완료하세요."
        ),
    } for c in contacts]

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def resolve_target_book(user, search_query=""):
    if search_query and search_query.strip():
        return search_query.strip()

    demands = get_student_wishlist_demands(user["student_id"])
    if demands:
        return demands[0]["wanted_book_name"]

    return "IT 교재"


def render_external_book_recommendations(user, search_query=""):
    target_book = resolve_target_book(user, search_query)
    encoded_kw = urllib.parse.quote_plus(target_book)

    with st.container(border=True):
        st.markdown("### 💡 대체 교재 구매 방안 안내")
        st.caption(
            "G-Barter 거래소에서 교재를 찾지 못하셨나요? "
            "입력하신 필요 교재를 기준으로 대체 구매 경로를 안내합니다."
        )

        st.info(f"🎯 목표 교재: **{target_book}**")

        st.markdown("---")

        st.markdown("#### 🏢 오프라인 구매 (직접 방문)")

        offline_col1, offline_col2 = st.columns(2)

        with offline_col1:
            with st.container(border=True):
                st.markdown("**가천대학교 구내서점 (비전타워 B3)**")
                st.markdown(
                    "*위치:* 비전타워 지하 3층 B103-1호, "
                    "가천대학교 역 지하철 입구 인근."
                )
                st.markdown("*전화번호:* **031-759-9895**")

        with offline_col2:
            with st.container(border=True):
                st.markdown("**알라딘 중고서점 (모란역 지점)**")
                st.markdown(
                    "*위치:* 모란역(모란역) 지하 1층, "
                    "수인분당선 (캠퍼스에서 2정거장)."
                )
                st.link_button(
                    f"📍 알라딘에서 '{target_book}' 검색",
                    f"https://www.aladin.co.kr/search/wsearchresult.aspx?SearchTarget=UsedStore&KeyWord={encoded_kw}",
                    use_container_width=True,
                )

        st.markdown("---")

        st.markdown("#### 🌐 온라인 구매 (로켓 배송)")

        online_col1, online_col2 = st.columns(2)

        with online_col1:
            with st.container(border=True):
                st.markdown("**쿠팡 로켓 배송**")
                st.markdown(
                    "태평동 일대 주소로 익일 오전 배송됩니다."
                )
                st.link_button(
                    f"🛒 쿠팡에서 '{target_book}' 검색",
                    f"https://www.coupang.com/np/search?q={encoded_kw}",
                    use_container_width=True,
                )

        with online_col2:
            with st.container(border=True):
                st.markdown("**교보문고 온라인 서점**")
                st.markdown("학생 대상 10% 할인 및 포인트 적립.")
                st.link_button(
                    f"📚 교보문고에서 '{target_book}' 검색",
                    f"https://search.kyobobook.co.kr/search?keyword={encoded_kw}",
                    use_container_width=True,
                )


def inject_saas_styles():
    st.markdown(
        """
        <style>
        .block-container { padding-top: 1.5rem; }
        div[data-testid="stMetric"] {
            background: linear-gradient(145deg, #f8fafc 0%, #eef4ff 100%);
            padding: 1rem 1.25rem;
            border-radius: 14px;
            border: 1px solid #e2e8f0;
        }
        .profile-name { font-size: 1.15rem; font-weight: 700; color: #1e3a5f; margin: 0; }
        .profile-meta { font-size: 0.88rem; color: #64748b; margin: 0.2rem 0 0; line-height: 1.5; }
        .admin-badge {
            display: inline-block; background: #fef3c7; color: #92400e;
            font-size: 0.75rem; font-weight: 700; padding: 0.15rem 0.55rem;
            border-radius: 999px; margin-top: 0.35rem;
        }
        .badge-available {
            display: inline-block; background: #dcfce7; color: #166534;
            font-size: 0.75rem; font-weight: 700; padding: 0.12rem 0.5rem;
            border-radius: 999px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_login_register_ui():
    st.header("🔐 가천대학교 학생 인증")
    st.caption("MySQL 연동 및 G-Barter 시스템 로그인")

    login_tab, register_tab = st.tabs(["🔑 로그인", "📝 새 계정 등록"])

    with login_tab:
        with st.container(border=True):
            st.markdown("#### 다시 오신 것을 환영합니다!")
            with st.form("login_form"):
                login_id = st.number_input(
                    "학번",
                    min_value=1,
                    step=1,
                    value=202339835,
                    format="%d",
                    key="login_student_id_input",
                )
                login_password = st.text_input(
                    "비밀번호 (생년월일 6자리)",
                    type="password",
                    max_chars=6,
                    placeholder="예: 000807",
                    key="login_password_input",
                )
                if st.form_submit_button("로그인", type="primary", use_container_width=True, key="login_submit_btn"):
                    if not login_password or len(login_password) != 6:
                        st.warning("비밀번호는 생년월일 6자리 숫자여야 합니다.")
                    else:
                        user = authenticate_student(int(login_id), login_password)
                        if user:
                            st.session_state.logged_in = True
                            st.session_state.current_user = user
                            st.success(f"로그인 성공! **{user['username']}**님, 환영합니다.")
                            st.rerun()
                        else:
                            st.error("학번 또는 비밀번호가 올바르지 않습니다.")

    with register_tab:
        with st.container(border=True):
            st.markdown("#### 새 계정 만들기")
            with st.form("register_form"):
                reg_id = st.number_input(
                    "학번",
                    min_value=1,
                    step=1,
                    value=202400001,
                    format="%d",
                    key="register_student_id_input",
                )
                reg_name = st.text_input("이름", placeholder="예: 홍길동", key="register_name_input")
                reg_password = st.text_input(
                    "비밀번호 (생년월일 6자리)",
                    type="password",
                    max_chars=6,
                    placeholder="예: 150320",
                    key="register_password_input",
                )
                reg_confirm_password = st.text_input(
                    "비밀번호 확인",
                    type="password",
                    max_chars=6,
                    placeholder="비밀번호 6자리 재입력",
                    key="register_confirm_password_input",
                )
                if st.form_submit_button("등록", type="primary", use_container_width=True, key="register_submit_btn"):
                    if not reg_name.strip():
                        st.warning("이름을 입력해 주세요.")
                    elif not reg_password or len(reg_password) != 6 or not reg_password.isdigit():
                        st.warning("비밀번호는 생년월일 6자리 숫자여야 합니다.")
                    elif reg_password != reg_confirm_password:
                        st.error("비밀번호 확인이 일치하지 않습니다. 다시 확인해 주세요.")
                    else:
                        success, message = register_student(int(reg_id), reg_name.strip(), reg_password)
                        st.success(message) if success else st.error(message)


def render_profile_sidebar(user, show_admin_badge=False, widget_prefix="profile"):
    with st.container(border=True):
        st.markdown(f'<p class="profile-name">👤 {user["username"]}</p>', unsafe_allow_html=True)
        st.markdown(
            f'<p class="profile-meta">학번: {user["student_id"]}<br>'
            f'역할: {user.get("role", "student")}</p>',
            unsafe_allow_html=True,
        )
        if show_admin_badge:
            st.markdown('<span class="admin-badge">최고 관리자</span>', unsafe_allow_html=True)
        st.button(
            "로그아웃",
            on_click=logout_action,
            use_container_width=True,
            key=f"logout_sidebar_btn_{widget_prefix}",
        )


def render_contact_form(user, widget_prefix="profile"):
    with st.container(border=True):
        st.markdown("#### 📱 연락처 전화번호")
        st.caption("한국 형식: 010-XXXX-XXXX")

        with st.form(f"contact_form_{widget_prefix}"):
            contact_value = st.text_input(
                "연락처 전화번호",
                value=user.get("contact_info") or "Chưa cập nhật",
                placeholder="예: 010-1234-5678",
                key=f"contact_input_{widget_prefix}",
            )
            if st.form_submit_button(
                "💾 전화번호 저장",
                use_container_width=True,
                key=f"contact_save_btn_{widget_prefix}",
            ):
                if not contact_value.strip() or contact_value.strip() == "Chưa cập nhật":
                    st.warning("유효한 전화번호를 입력해 주세요.")
                else:
                    success, message = update_contact_info(user["student_id"], contact_value.strip())
                    if success:
                        st.success(message)
                        refresh_current_user()
                        st.rerun()
                    else:
                        st.error(message)


def render_admin_dashboard():
    st.header("🛡️ 최고 관리자 대시보드")
    st.caption("계정 관리, 콘텐츠 검수 및 교환 네트워크 모니터링")

    students_data = build_students_data_from_db()
    metric_cols = st.columns(3)
    metric_cols[0].metric("등록 계정 수", count_total_students())
    metric_cols[1].metric("등록 거래 건수", count_total_books())
    metric_cols[2].metric("수급 불일치", count_active_mismatches(students_data))

    with st.container(border=True):
        st.markdown("#### 👥 사용자 관리 테이블")
        st.caption("시연용 계정 확인을 위해 학번 및 비밀번호를 표시합니다.")

        admin_rows = build_admin_student_table()
        if admin_rows:
            st.dataframe(pd.DataFrame(admin_rows), use_container_width=True, hide_index=True)

            options = {
                f"{r['학번']} — {r['이름']} ({r['역할']})": r["학번"]
                for r in admin_rows
                if r["학번"] != st.session_state.current_user["student_id"]
            }
            if options:
                c1, c2 = st.columns([2, 1])
                with c1:
                    label = st.selectbox(
                        "삭제할 계정 선택",
                        list(options.keys()),
                        key="admin_delete_student_select",
                    )
                    target_id = options[label]
                with c2:
                    st.markdown("")
                    st.markdown("")
                    if st.button(
                        "❌ 학생 계정 삭제",
                        type="primary",
                        use_container_width=True,
                        key=f"delete_student_{target_id}",
                    ):
                        ok, msg = delete_student_cascade(target_id)
                        st.success(msg) if ok else st.error(msg)
                        if ok:
                            st.rerun()
            else:
                st.info("삭제할 다른 계정이 없습니다.")
        else:
            st.info("사용자 데이터가 없습니다.")

    with st.container(border=True):
        st.markdown("#### 📚 전체 교재 검수 로그")
        listings = get_marketplace_listings()
        if listings:
            audit_df = pd.DataFrame([{
                "교재 ID": r["book_id"],
                "학번": r["student_id"],
                "이름": r["username"],
                "보유 교재": r["book_name"],
                "필요 교재": r["wanted_book_name"],
                "전화번호": r["contact_info"],
                "상태": r["status"],
            } for r in listings])
            st.dataframe(audit_df, use_container_width=True, hide_index=True)

            book_opts = {
                f"#{r['book_id']} — {r['book_name']} ({r['username']})": r["book_id"]
                for r in listings
            }
            sel = st.selectbox(
                "삭제할 부적절/스팸 게시물 선택",
                list(book_opts.keys()),
                key="admin_book_audit_select",
            )
            selected_book_id = book_opts[sel]
            if st.button(
                "🗑️ 거래소에서 교재 제거",
                type="primary",
                key=f"delete_book_{selected_book_id}",
            ):
                ok, msg = delete_book_admin(selected_book_id)
                st.success(msg) if ok else st.error(msg)
                if ok:
                    st.rerun()
        else:
            st.info("거래소에 등록된 교재가 없습니다.")


def render_my_books_tab(user, widget_prefix="student"):
    owned_books = get_student_owned_books(user["student_id"])
    demands = get_student_wishlist_demands(user["student_id"])

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("##### 📚 보유 교재 목록")

            if owned_books:
                for row in owned_books:
                    item_col, del_col = st.columns([4, 1])
                    with item_col:
                        st.markdown(f"**{row['book_name']}**")
                    with del_col:
                        if st.button(
                            "🗑️ 삭제",
                            key=f"del_owned_{widget_prefix}_{row['book_id']}",
                            use_container_width=True,
                        ):
                            ok, msg = delete_book_listing(user["student_id"], row["book_id"])
                            st.success(msg) if ok else st.error(msg)
                            if ok:
                                st.rerun()
            else:
                st.caption("보유 중인 교재가 없습니다.")

            st.markdown("---")
            owned_title = st.text_input(
                "보유 중인 교재명 입력",
                placeholder="예: 자료구조",
                key=f"owned_title_{widget_prefix}",
            )
            if st.button(
                "➕ 보유 교재 추가",
                use_container_width=True,
                key=f"owned_add_btn_{widget_prefix}",
            ):
                if owned_title.strip():
                    ok, msg = add_owned_book(user["student_id"], owned_title)
                    st.success(msg) if ok else st.error(msg)
                    if ok:
                        st.rerun()
                else:
                    st.warning("교재명을 입력해 주세요.")

    with col2:
        with st.container(border=True):
            st.markdown("##### 🎯 필요 교재 목록")

            if demands:
                for row in demands:
                    item_col, del_col = st.columns([4, 1])
                    with item_col:
                        st.markdown(f"**{row['wanted_book_name']}**")
                    with del_col:
                        if st.button(
                            "🗑️ 삭제",
                            key=f"del_demand_{widget_prefix}_{row['wish_id']}",
                            use_container_width=True,
                        ):
                            ok, msg = delete_wishlist_entry(user["student_id"], row["wish_id"])
                            st.success(msg) if ok else st.error(msg)
                            if ok:
                                st.rerun()
            else:
                st.caption("등록된 필요 교재가 없습니다.")

            st.markdown("---")
            demand_title = st.text_input(
                "필요한 교재명 입력",
                placeholder="예: 알고리즘",
                key=f"demand_title_{widget_prefix}",
            )
            if st.button(
                "➕ 필요 교재 추가",
                use_container_width=True,
                key=f"demand_add_btn_{widget_prefix}",
            ):
                if demand_title.strip():
                    ok, msg = add_demand_wishlist(user["student_id"], demand_title)
                    st.success(msg) if ok else st.error(msg)
                    if ok:
                        st.rerun()
                else:
                    st.warning("교재명을 입력해 주세요.")


def render_marketplace_tab(user, widget_prefix="student"):
    st.markdown("#### 🛒 공개 교재 거래소")
    st.caption("G-Barter 네트워크 전체 사용자의 교환 거래 목록입니다.")

    search = st.text_input(
        "🔍 교재 검색 (KMP Search)",
        placeholder="예: 알고리즘",
        key=f"market_search_{widget_prefix}",
    ).strip()
    listings = get_marketplace_listings(exclude_student_id=user["student_id"])

    if not listings:
        st.info("다른 사용자의 공개 거래 등록이 없습니다.")
        render_external_book_recommendations(user, search_query=search)
        return

    if search:
        listings = [
            r for r in listings
            if kmp_match_book_fields(r["book_name"], r["wanted_book_name"], search)
        ]

        if not listings:
            st.warning("입력한 키워드와 일치하는 교재를 찾을 수 없습니다.")
            render_external_book_recommendations(user, search_query=search)
            return

    st.markdown(f"**{len(listings)}**건의 거래가 등록되어 있습니다.")

    for i in range(0, len(listings), 2):
        cols = st.columns(2)
        for col, row in zip(cols, listings[i:i + 2]):
            with col:
                with st.container(border=True):
                    st.markdown(f"**👤 {row['username']}** · 학번 {row['student_id']}")
                    st.markdown(f"📖 **보유:** {row['book_name']}")
                    st.markdown(f"🎯 **필요:** {row['wanted_book_name']}")
                    contact_display = row.get("contact_info", "Chưa cập nhật")
                    if contact_display == "Chưa cập nhật":
                        contact_display = "미등록"
                    st.markdown(f"📞 **전화:** {contact_display}")
                    st.markdown('<span class="badge-available">Available</span>', unsafe_allow_html=True)


def get_default_dfs_search_query(user):
    demands = get_student_wishlist_demands(user["student_id"])
    if demands:
        return demands[0]["wanted_book_name"]
    return "IT 교재"


def render_dfs_tab(user, widget_prefix="student"):
    st.markdown("#### 🗺️ 교환 사이클 최적화 엔진 (DFS)")
    st.caption("목표 교재를 입력하고 MySQL과 동기화한 뒤 DFS 엔진을 실행합니다.")

    listing_count = len(get_marketplace_listings())

    if listing_count == 0:
        st.warning("교환 네트워크가 비어 있습니다.")
        return

    input_key = f"dfs_search_input_{widget_prefix}"
    if input_key not in st.session_state:
        st.session_state[input_key] = get_default_dfs_search_query(user)

    dfs_result = st.session_state.get("dfs_result")
    has_result = dfs_result and dfs_result.get("widget_prefix") == widget_prefix

    m1, m2, m3 = st.columns(3)
    m1.metric("등록 거래 건수", listing_count)
    m2.metric(
        "내 참여 사이클",
        dfs_result.get("user_cycle_count", 0) if has_result else "—",
    )
    m3.metric(
        "전체 사이클 수",
        dfs_result.get("total_cycles", 0) if has_result else "—",
    )

    with st.container(border=True):
        st.markdown("##### 🔎 검색 및 사이클 매칭")
        active_search_query = st.text_input(
            "🔍 교환할 교재명을 입력하세요:",
            key=input_key,
            placeholder="예: 알고리즘",
        )

        if st.button(
            "폐쇄형 교환 사이클 매칭 엔진 가동 (DFS)",
            type="primary",
            use_container_width=True,
            key=f"dfs_run_btn_{widget_prefix}",
        ):
            query = active_search_query.strip()
            if not query:
                st.warning("DFS 엔진 실행 전 교재명을 입력해 주세요.")
            else:
                ok, msg = sync_user_search_demand(user["student_id"], query)
                if not ok:
                    st.error(msg)
                else:
                    students_data = build_students_data_from_db()
                    cycles, _ = find_barter_cycles(students_data)
                    user_cycles = find_user_cycles(cycles, students_data, user["student_id"])
                    st.session_state.dfs_active_query = query

                    if user_cycles:
                        st.session_state.dfs_result = {
                            "cycle": user_cycles[0],
                            "all_matches": user_cycles[:5],
                            "widget_prefix": widget_prefix,
                            "students_data": students_data,
                            "total_cycles": len(cycles),
                            "user_cycle_count": len(user_cycles),
                        }
                        st.session_state.dfs_search_failed = False
                    else:
                        st.session_state.dfs_result = None
                        st.session_state.dfs_search_failed = True
                    st.rerun()

    result = st.session_state.get("dfs_result")
    if not result or result.get("widget_prefix") != widget_prefix:
        if st.session_state.get("dfs_search_failed"):
            st.error("현재 참여 가능한 교환 사이클이 없습니다.")
            fallback_query = st.session_state.get("dfs_active_query", active_search_query)
            render_external_book_recommendations(user, search_query=fallback_query)
        else:
            st.info("목표 교재를 입력하고 DFS 엔진을 실행하여 사이클 매칭을 시작하세요.")
        return

    students_data = result["students_data"]
    best_cycle = result["cycle"]
    st.success(
        f"✅ 교환 매칭 사이클 검증 완료 — "
        f"**{len(best_cycle)}**개 노드의 조정 사이클이 발견되었습니다!"
    )

    col_text, col_graph = st.columns([1.2, 1])
    with col_text:
        st.markdown("#### 📋 사이클 매칭 등록부")
        for i, cycle in enumerate(result["all_matches"]):
            labels = [get_node_label(n, students_data) for n in cycle]
            st.markdown(f"**사이클 {i + 1}** · {len(cycle)}개 노드")
            st.code(" ➔ ".join(labels) + f" ➔ {labels[0]}", language=None)

    with col_graph:
        st.markdown("#### 🗺️ 사이클 조정 다이어그램")
        try:
            render_cycle_graph(best_cycle, students_data)
        except Exception as exc:
            st.error(f"그래프 표시 오류: {exc}")

    render_phone_directory(best_cycle, students_data)


def render_student_workspace(user, title="🔄 G-Barter · 사용자 대시보드", widget_prefix="student"):
    st.header(title)
    st.caption("개인 교재 관리, 공개 거래소 및 DFS 엔진 (MySQL 연동)")

    col_left, col_right = st.columns([1, 2])

    with col_left:
        render_profile_sidebar(
            user,
            show_admin_badge=user.get("role") == "admin",
            widget_prefix=widget_prefix,
        )
        st.markdown("")
        render_contact_form(user, widget_prefix=widget_prefix)

    with col_right:
        tab_my, tab_market, tab_dfs = st.tabs([
            "📦 개인 교재 리소스 관리",
            "🛒 공개 교재 거래소",
            "🗺️ 교환 사이클 최적화 엔진 (DFS)",
        ])
        with tab_my:
            render_my_books_tab(user, widget_prefix=widget_prefix)
        with tab_market:
            render_marketplace_tab(user, widget_prefix=widget_prefix)
        with tab_dfs:
            render_dfs_tab(user, widget_prefix=widget_prefix)


def render_barter_ui():
    db_ok, db_message = init_database()

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "current_user" not in st.session_state:
        st.session_state.current_user = None
    if "dfs_result" not in st.session_state:
        st.session_state.dfs_result = None
    if "dfs_search_failed" not in st.session_state:
        st.session_state.dfs_search_failed = False
    if "dfs_active_query" not in st.session_state:
        st.session_state.dfs_active_query = ""

    inject_saas_styles()

    if not db_ok:
        st.error(db_message)
        st.info("MySQL(127.0.0.1:3306) 연결을 확인한 후 페이지를 새로고침하세요.")
        return

    if not st.session_state.logged_in:
        render_login_register_ui()
        return

    refresh_current_user()
    user = st.session_state.current_user
    role = user.get("role", "student")

    if role == "admin":
        render_profile_sidebar(user, show_admin_badge=True, widget_prefix="admin_header")
        st.markdown("")
        render_admin_dashboard()
        st.divider()
        render_student_workspace(
            user,
            title="🎓 G-Barter · 사용자 시연 환경",
            widget_prefix="admin_demo",
        )
    else:
        render_student_workspace(user, widget_prefix="student_main")
