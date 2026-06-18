import mysql.connector
from mysql.connector import Error
import streamlit as st

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "000807",
}

DATABASE_NAME = "gachon_barter"
MIN_STUDENTS_TO_SKIP_SEED = 10

IT_TEXTBOOK_POOL = [
    "자료구조",
    "알고리즘",
    "웹 프로그래밍",
    "운영체제",
    "데이터베이스",
    "인공지능",
    "컴퓨터 네트워크",
    "이산수학",
    "자바 프로그래밍",
    "소프트웨어 공학",
]

DEFAULT_STUDENT = {
    "student_id": 202339835,
    "username": "쩐득롱",
    "password": "000807",
    "points": 45000,
    "contact_info": "010-9807-0008",
    "role": "admin",
    "listings": [
        {"has": "자료구조", "wants": "알고리즘"},
        {"has": "인공지능", "wants": "컴퓨터 네트워크"},
    ],
}

# 10 mock students — exactly 2 owned books + 2 wishes each (010-XXXX-XXXX)
# Guaranteed 4-person cycle: 쩐득롱 → 박지훈 → 이서연 → 김민준 → 쩐득롱
MOCK_CAMPUS_STUDENTS = [
    {
        "student_id": 202310201, "username": "박지훈", "password": "120315",
        "points": 41800, "contact_info": "010-2101-3344",
        "listings": [
            {"has": "알고리즘", "wants": "웹 프로그래밍"},
            {"has": "이산수학", "wants": "소프트웨어 공학"},
        ],
    },
    {
        "student_id": 202310202, "username": "이서연", "password": "080420",
        "points": 39200, "contact_info": "010-2202-4455",
        "listings": [
            {"has": "웹 프로그래밍", "wants": "운영체제"},
            {"has": "데이터베이스", "wants": "자바 프로그래밍"},
        ],
    },
    {
        "student_id": 202310203, "username": "김민준", "password": "010315",
        "points": 42500, "contact_info": "010-3103-1122",
        "listings": [
            {"has": "운영체제", "wants": "자료구조"},
            {"has": "컴퓨터 네트워크", "wants": "알고리즘"},
        ],
    },
    {
        "student_id": 202310204, "username": "박서윤", "password": "020420",
        "points": 38700, "contact_info": "010-3104-2233",
        "listings": [
            {"has": "자바 프로그래밍", "wants": "데이터베이스"},
            {"has": "소프트웨어 공학", "wants": "이산수학"},
        ],
    },
    {
        "student_id": 202310205, "username": "이도현", "password": "150612",
        "points": 41100, "contact_info": "010-3105-3344",
        "listings": [
            {"has": "데이터베이스", "wants": "인공지능"},
            {"has": "알고리즘", "wants": "컴퓨터 네트워크"},
        ],
    },
    {
        "student_id": 202310206, "username": "최하은", "password": "220908",
        "points": 36500, "contact_info": "010-3106-4455",
        "listings": [
            {"has": "컴퓨터 네트워크", "wants": "자바 프로그래밍"},
            {"has": "운영체제", "wants": "소프트웨어 공학"},
        ],
    },
    {
        "student_id": 202310207, "username": "정지훈", "password": "031127",
        "points": 39800, "contact_info": "010-4107-5566",
        "listings": [
            {"has": "소프트웨어 공학", "wants": "웹 프로그래밍"},
            {"has": "이산수학", "wants": "운영체제"},
        ],
    },
    {
        "student_id": 202310208, "username": "강수아", "password": "140503",
        "points": 37400, "contact_info": "010-4108-6677",
        "listings": [
            {"has": "인공지능", "wants": "알고리즘"},
            {"has": "웹 프로그래밍", "wants": "데이터베이스"},
        ],
    },
    {
        "student_id": 202310209, "username": "한예은", "password": "251118",
        "points": 40600, "contact_info": "010-4109-7788",
        "listings": [
            {"has": "자바 프로그래밍", "wants": "컴퓨터 네트워크"},
            {"has": "자료구조", "wants": "소프트웨어 공학"},
        ],
    },
    {
        "student_id": 202310210, "username": "윤시우", "password": "190704",
        "points": 35900, "contact_info": "010-4110-8899",
        "listings": [
            {"has": "알고리즘", "wants": "이산수학"},
            {"has": "운영체제", "wants": "인공지능"},
        ],
    },
]


@st.cache_resource
def get_db_connection():
    config = {**DB_CONFIG, "database": DATABASE_NAME}
    return mysql.connector.connect(**config)


def _ensure_db_connection(conn):
    if not conn.is_connected():
        conn.reconnect(attempts=3, delay=1)
    return conn


def invalidate_data_cache():
    st.cache_data.clear()


def _format_contact_display(contact_info):
    if not contact_info or contact_info == "미등록":
        return "미등록"
    return contact_info


def _ensure_column(cursor, table, column, definition):
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s
        """,
        (DATABASE_NAME, table, column),
    )
    if cursor.fetchone()[0] == 0:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def _seed_default_admin(cursor):
    cursor.execute("SELECT student_id FROM students WHERE student_id = %s", (DEFAULT_STUDENT["student_id"],))
    existing = cursor.fetchone()

    if existing:
        cursor.execute(
            """
            UPDATE students
            SET username = %s, password = %s, points = %s, role = %s, contact_info = %s
            WHERE student_id = %s
            """,
            (
                DEFAULT_STUDENT["username"],
                DEFAULT_STUDENT["password"],
                DEFAULT_STUDENT["points"],
                DEFAULT_STUDENT["role"],
                DEFAULT_STUDENT["contact_info"],
                DEFAULT_STUDENT["student_id"],
            ),
        )
    else:
        cursor.execute(
            """
            INSERT INTO students (student_id, username, password, points, contact_info, role)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                DEFAULT_STUDENT["student_id"],
                DEFAULT_STUDENT["username"],
                DEFAULT_STUDENT["password"],
                DEFAULT_STUDENT["points"],
                DEFAULT_STUDENT["contact_info"],
                DEFAULT_STUDENT["role"],
            ),
        )


def _insert_listing(cursor, student_id, has_book, wants_book):
    cursor.execute(
        """
        INSERT INTO books (student_id, book_name, status)
        VALUES (%s, %s, 'Available')
        """,
        (student_id, has_book),
    )
    book_id = cursor.lastrowid

    cursor.execute(
        """
        INSERT INTO wishlist (student_id, have_book_id, wanted_book_name)
        VALUES (%s, %s, %s)
        """,
        (student_id, book_id, wants_book),
    )

    return book_id


def _insert_dense_listings(cursor, student_id, listings):
    for pair in listings:
        _insert_listing(cursor, student_id, pair["has"], pair["wants"])


def _insert_student_dense(cursor, student):
    cursor.execute(
        """
        INSERT INTO students (student_id, username, password, points, contact_info, role)
        VALUES (%s, %s, %s, %s, %s, 'student')
        """,
        (
            student["student_id"],
            student["username"],
            student["password"],
            student["points"],
            student["contact_info"],
        ),
    )
    _insert_dense_listings(cursor, student["student_id"], student["listings"])


def _seed_admin_listings(cursor):
    _insert_dense_listings(
        cursor,
        DEFAULT_STUDENT["student_id"],
        DEFAULT_STUDENT["listings"],
    )


def _clear_marketplace_tables(cursor):
    cursor.execute("DELETE FROM wishlist")
    cursor.execute("DELETE FROM books")
    cursor.execute("DELETE FROM students")


def _seed_mock_campus_network(cursor):
    _clear_marketplace_tables(cursor)
    _seed_default_admin(cursor)
    _seed_admin_listings(cursor)

    for student in MOCK_CAMPUS_STUDENTS:
        _insert_student_dense(cursor, student)


def _ensure_campus_dataset(cursor):
    cursor.execute("SELECT COUNT(*) FROM students")
    student_count = cursor.fetchone()[0]

    if student_count >= MIN_STUDENTS_TO_SKIP_SEED:
        print("Database already seeded. Skipping initialization.")
        return

    _seed_mock_campus_network(cursor)


def init_database():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DATABASE_NAME}")
        cursor.execute(f"USE {DATABASE_NAME}")

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id INT PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                password VARCHAR(6) NOT NULL,
                points INT DEFAULT 45000,
                contact_info VARCHAR(255) DEFAULT '미등록',
                role VARCHAR(20) DEFAULT 'student'
            )
            """
        )

        _ensure_column(cursor, "students", "contact_info", "VARCHAR(255) DEFAULT '미등록'")
        _ensure_column(cursor, "students", "role", "VARCHAR(20) DEFAULT 'student'")

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                book_id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                book_name VARCHAR(255),
                status VARCHAR(50) DEFAULT 'Available'
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS wishlist (
                wish_id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                have_book_id INT,
                wanted_book_name VARCHAR(255)
            )
            """
        )

        _ensure_campus_dataset(cursor)

        conn.commit()
        cursor.close()
        conn.close()
        invalidate_data_cache()
        return True, "MySQL 연결 성공."

    except Error as exc:
        return False, f"MySQL 연결 오류: {exc}"


def _student_select_fields():
    return "student_id, username, password, points, contact_info, role"


def authenticate_student(student_id, password):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            f"""
            SELECT {_student_select_fields()}
            FROM students
            WHERE student_id = %s AND password = %s
            """,
            (student_id, password),
        )
        row = cursor.fetchone()

        cursor.close()

        return row

    except Error:
        return None


def register_student(student_id, username, password):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT student_id FROM students WHERE student_id = %s", (student_id,))
        if cursor.fetchone():
            cursor.close()
            return False, "이미 등록된 학번입니다."

        cursor.execute(
            """
            INSERT INTO students (student_id, username, password, points, contact_info, role)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (student_id, username, password, 45000, "미등록", "student"),
        )

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "계정 등록이 완료되었습니다. 바로 로그인할 수 있습니다."

    except Error as exc:
        return False, f"등록 오류: {exc}"


def get_student_by_id(student_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            f"""
            SELECT {_student_select_fields()}
            FROM students
            WHERE student_id = %s
            """,
            (student_id,),
        )
        row = cursor.fetchone()

        cursor.close()

        return row

    except Error:
        return None


def get_students_by_ids(student_ids):
    if not student_ids:
        return []

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        placeholders = ", ".join(["%s"] * len(student_ids))

        cursor.execute(
            f"""
            SELECT student_id, username, contact_info, role, points
            FROM students
            WHERE student_id IN ({placeholders})
            ORDER BY username
            """,
            tuple(student_ids),
        )
        rows = cursor.fetchall()

        cursor.close()

        return rows

    except Error:
        return []


def update_contact_info(student_id, contact_info):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE students
            SET contact_info = %s
            WHERE student_id = %s
            """,
            (contact_info.strip(), student_id),
        )

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "연락처 전화번호가 성공적으로 업데이트되었습니다."

    except Error as exc:
        return False, f"업데이트 오류: {exc}"


def get_all_students():
    return [dict(row_items) for row_items in _cached_all_students()]


@st.cache_data(ttl=60)
def _cached_all_students():
    try:
        conn = _ensure_db_connection(get_db_connection())
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT student_id, username, password, points, contact_info, role
            FROM students
            ORDER BY student_id
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        return tuple(tuple(row.items()) for row in rows)

    except Error:
        return ()


def count_total_students():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM students")
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    except Error:
        return 0


def count_total_books():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books WHERE status = 'Available'")
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    except Error:
        return 0


def delete_student_cascade(student_id):
    if student_id == DEFAULT_STUDENT["student_id"]:
        return False, "주 관리자 계정은 삭제할 수 없습니다."

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE w FROM wishlist w
            INNER JOIN books b ON w.have_book_id = b.book_id
            WHERE b.student_id = %s
            """,
            (student_id,),
        )
        cursor.execute("DELETE FROM wishlist WHERE student_id = %s", (student_id,))
        cursor.execute("DELETE FROM books WHERE student_id = %s", (student_id,))
        cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))

        conn.commit()
        cursor.close()
        invalidate_data_cache()

        return True, "학생 계정 및 관련 데이터가 모두 삭제되었습니다."

    except Error as exc:
        return False, f"학생 삭제 오류: {exc}"


def add_book_listing(student_id, book_name, wanted_book_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        _insert_listing(cursor, student_id, book_name.strip(), wanted_book_name.strip())
        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "교재가 성공적으로 추가되었습니다."

    except Error as exc:
        return False, f"교재 등록 오류: {exc}"


def add_owned_book(student_id, book_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO books (student_id, book_name, status)
            VALUES (%s, %s, 'Available')
            """,
            (student_id, book_name.strip()),
        )

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "보유 교재가 목록에 등록되었습니다."

    except Error as exc:
        return False, f"교재 등록 오류: {exc}"


def add_demand_wishlist(student_id, wanted_book_name, have_book_id=None):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if have_book_id is not None:
            cursor.execute(
                """
                SELECT book_id FROM books
                WHERE book_id = %s AND student_id = %s AND status = 'Available'
                """,
                (have_book_id, student_id),
            )
            if not cursor.fetchone():
                cursor.close()
                return False, "선택한 보유 교재가 유효하지 않습니다."

        cursor.execute(
            """
            INSERT INTO wishlist (student_id, have_book_id, wanted_book_name)
            VALUES (%s, %s, %s)
            """,
            (student_id, have_book_id, wanted_book_name.strip()),
        )

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "필요 교재가 시스템에 등록되었습니다."

    except Error as exc:
        return False, f"필요 교재 등록 오류: {exc}"


def get_student_owned_books(student_id):
    return [dict(row_items) for row_items in _cached_student_owned_books(student_id)]


@st.cache_data(ttl=60)
def _cached_student_owned_books(student_id):
    try:
        conn = _ensure_db_connection(get_db_connection())
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT book_id, book_name, status
            FROM books
            WHERE student_id = %s AND status = 'Available'
            ORDER BY book_id DESC
            """,
            (student_id,),
        )
        rows = cursor.fetchall()
        cursor.close()
        return tuple(tuple(row.items()) for row in rows)

    except Error:
        return ()


def get_student_wishlist_demands(student_id):
    return [dict(row_items) for row_items in _cached_student_wishlist_demands(student_id)]


@st.cache_data(ttl=60)
def _cached_student_wishlist_demands(student_id):
    try:
        conn = _ensure_db_connection(get_db_connection())
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                w.wish_id,
                w.wanted_book_name,
                w.have_book_id,
                b.book_name AS linked_book_name
            FROM wishlist w
            LEFT JOIN books b ON b.book_id = w.have_book_id
            WHERE w.student_id = %s
            ORDER BY w.wish_id DESC
            """,
            (student_id,),
        )
        rows = cursor.fetchall()
        cursor.close()
        return tuple(tuple(row.items()) for row in rows)

    except Error:
        return ()


def delete_wishlist_entry(student_id, wish_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT wish_id FROM wishlist WHERE wish_id = %s AND student_id = %s",
            (wish_id, student_id),
        )
        if not cursor.fetchone():
            cursor.close()
            return False, "해당 필요 교재를 찾을 수 없거나 삭제 권한이 없습니다."

        cursor.execute("DELETE FROM wishlist WHERE wish_id = %s", (wish_id,))

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "필요 교재가 시스템에서 삭제되었습니다."

    except Error as exc:
        return False, f"필요 교재 삭제 오류: {exc}"


def update_wishlist_item(student_id, wish_id, wanted_book_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT wish_id FROM wishlist
            WHERE wish_id = %s AND student_id = %s
            """,
            (wish_id, student_id),
        )
        if not cursor.fetchone():
            cursor.close()
            return False, "해당 항목을 찾을 수 없거나 수정 권한이 없습니다."

        cursor.execute(
            """
            UPDATE wishlist
            SET wanted_book_name = %s
            WHERE wish_id = %s AND student_id = %s
            """,
            (wanted_book_name.strip(), wish_id, student_id),
        )

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "필요 교재가 성공적으로 업데이트되었습니다."

    except Error as exc:
        return False, f"wishlist 업데이트 오류: {exc}"


def sync_user_search_demand(student_id, wanted_book_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT wish_id FROM wishlist
            WHERE student_id = %s
            ORDER BY wish_id DESC
            LIMIT 1
            """,
            (student_id,),
        )
        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                """
                UPDATE wishlist
                SET wanted_book_name = %s
                WHERE wish_id = %s AND student_id = %s
                """,
                (wanted_book_name.strip(), existing["wish_id"], student_id),
            )
        else:
            cursor.execute(
                """
                SELECT book_id FROM books
                WHERE student_id = %s AND status = 'Available'
                ORDER BY book_id DESC
                LIMIT 1
                """,
                (student_id,),
            )
            book_row = cursor.fetchone()
            have_book_id = book_row["book_id"] if book_row else None

            cursor.execute(
                """
                INSERT INTO wishlist (student_id, have_book_id, wanted_book_name)
                VALUES (%s, %s, %s)
                """,
                (student_id, have_book_id, wanted_book_name.strip()),
            )

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "검색 필요 교재가 데이터베이스에 동기화되었습니다."

    except Error as exc:
        return False, f"필요 교재 동기화 오류: {exc}"


def delete_book_listing(student_id, book_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT book_id FROM books WHERE book_id = %s AND student_id = %s",
            (book_id, student_id),
        )
        if not cursor.fetchone():
            cursor.close()
            return False, "해당 교재를 찾을 수 없거나 삭제 권한이 없습니다."

        cursor.execute("DELETE FROM wishlist WHERE have_book_id = %s", (book_id,))
        cursor.execute("DELETE FROM books WHERE book_id = %s", (book_id,))

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "보유 교재가 목록에서 삭제되었습니다."

    except Error as exc:
        return False, f"교재 삭제 오류: {exc}"


def delete_book_admin(book_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM wishlist WHERE have_book_id = %s", (book_id,))
        cursor.execute("DELETE FROM books WHERE book_id = %s", (book_id,))

        conn.commit()
        cursor.close()
        invalidate_data_cache()
        return True, "시스템에서 교재가 삭제되었습니다."

    except Error as exc:
        return False, f"교재 삭제 오류: {exc}"


def get_student_listings(student_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                b.book_id,
                b.book_name,
                b.status,
                w.wish_id,
                w.wanted_book_name,
                s.username,
                s.student_id,
                s.contact_info
            FROM books b
            INNER JOIN wishlist w ON w.have_book_id = b.book_id
            INNER JOIN students s ON s.student_id = b.student_id
            WHERE b.student_id = %s AND b.status = 'Available'
            ORDER BY b.book_id DESC
            """,
            (student_id,),
        )
        rows = cursor.fetchall()

        cursor.close()

        return rows

    except Error:
        return []


def get_all_active_listings():
    return [dict(row_items) for row_items in _cached_all_active_listings()]


@st.cache_data(ttl=60)
def _cached_all_active_listings():
    try:
        conn = _ensure_db_connection(get_db_connection())
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                b.book_id,
                b.book_name,
                b.status,
                w.wish_id,
                w.wanted_book_name,
                s.username,
                s.student_id,
                s.contact_info
            FROM books b
            INNER JOIN wishlist w ON w.have_book_id = b.book_id
            INNER JOIN students s ON s.student_id = b.student_id
            WHERE b.status = 'Available'
            ORDER BY b.book_id DESC
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        return tuple(tuple(row.items()) for row in rows)

    except Error:
        return ()


def get_marketplace_listings(exclude_student_id=None):
    listings = get_all_active_listings()

    if exclude_student_id is None:
        return listings

    return [row for row in listings if row["student_id"] != exclude_student_id]


def build_students_data_from_db():
    listings = get_all_active_listings()
    data = {}

    for row in listings:
        node_key = f"{row['student_id']}-{row['book_id']}"
        data[node_key] = {
            "has": row["book_name"],
            "wants": row["wanted_book_name"],
            "username": row["username"],
            "student_id": row["student_id"],
            "book_id": row["book_id"],
            "wish_id": row["wish_id"],
            "contact_info": _format_contact_display(row.get("contact_info")),
            "desc": row["status"],
        }

    return data


def get_cycle_trade_directory(cycle, students_data):
    ordered_entries = []
    seen_students = set()

    for node in cycle:
        info = students_data.get(node)
        if not info:
            continue

        student_id = info["student_id"]
        if student_id in seen_students:
            continue

        seen_students.add(student_id)
        ordered_entries.append((student_id, info))

    if not ordered_entries:
        return []

    student_ids = [student_id for student_id, _ in ordered_entries]
    contact_map = {
        row["student_id"]: row
        for row in get_students_by_ids(student_ids)
    }

    directory = []
    for student_id, info in ordered_entries:
        db_row = contact_map.get(student_id)
        directory.append({
            "student_id": student_id,
            "username": info["username"],
            "has": info["has"],
            "wants": info["wants"],
            "contact_info": _format_contact_display(
                db_row.get("contact_info") if db_row else info.get("contact_info")
            ),
        })

    return directory


def get_cycle_contact_directory(cycle, students_data):
    return get_cycle_trade_directory(cycle, students_data)
