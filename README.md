# 🦁 Gachon Finder Pro (Enterprise Edition)

가천대학교 학생들을 위한 캠퍼스 내비게이션, 리소스 관리 및 알고리즘 기반 자동 교재 물물교환 통합 플랫폼입니다.  
*(An integrated ecosystem for campus navigation, resource management, and automated textbook exchange using graph algorithms).*

---

## 2. Core Modules & Contributions

### 기능 및 멤버별 기여도

본 프로젝트는 **Data Structures & Algorithms** 교과목의 핵심 개념을 실제 서비스형 애플리케이션 구조로 구현한 Streamlit 기반 통합 플랫폼입니다. 각 모듈은 독립적인 알고리즘 책임을 가지며, 최종 UI에서 하나의 Enterprise-style Dashboard로 통합됩니다.

### Member 1: 캠퍼스 내비게이션 엔진

**Campus Navigation**

- 캠퍼스 주요 건물과 이동 경로를 **Graph** 구조로 모델링합니다.
- `Dijkstra Algorithm`을 활용하여 캠퍼스 내 최단 경로를 계산합니다.
- `A* Search Algorithm`을 적용하여 목적지까지의 최적 경로 탐색 성능을 향상합니다.
- 사용자는 출발지와 목적지를 선택하여 실시간으로 최적 이동 경로를 확인할 수 있습니다.

### Member 2: 강의실 및 간행물 관리

**Room & Publication Management**

- 강의실, 학습 공간, 간행물 정보를 효율적으로 관리하기 위한 리소스 관리 모듈입니다.
- `Hash Table`을 활용하여 강의실 ID 기반 빠른 조회를 지원합니다.
- `Binary Search Tree (BST)`를 기반으로 예약 및 리소스 탐색 구조를 구현합니다.
- `Quick Sort`를 사용하여 수용 인원, 상태, 조건별 정렬 기능을 제공합니다.

### ⭐ Member 3: 스마트 교재 물물교환 에코시스템

**G-Barter: Algorithm-Based Textbook Exchange Platform**

> 본 프로젝트의 핵심 확장 기능으로, 다자간 교재 교환 요구사항을 **Directed Graph**로 모델링하고 완벽하게 맞물리는 교환 사이클을 자동으로 탐색합니다.

#### Core Algorithms

- `DFS Cycle Detection`: NetworkX 기반 폐쇄형 교환 사이클 탐색
- `KMP Algorithm`: 교재명 및 키워드 기반 문자열 검색 최적화
- `Greedy Matching`: 교환 가능성이 높은 요청을 우선적으로 매칭
- `Directed Graph Modeling`: 학생의 보유 교재와 희망 교재 관계를 방향 그래프로 표현

#### Module Description

다자간 교재 교환 요구사항을 방향 그래프(`Directed Graph`)로 모델링하여, 완벽하게 맞물리는 교환 사이클을 자동으로 찾아냅니다. 예를 들어, 학생 A가 학생 B의 교재를 원하고, 학생 B가 학생 C의 교재를 원하며, 학생 C가 학생 A의 교재를 원하는 경우 시스템은 이를 하나의 폐쇄형 교환 사이클로 감지합니다.

이를 통해 기존의 1:1 중고 거래 방식보다 더 높은 매칭 성공률을 제공하며, 알고리즘 기반의 자동화된 캠퍼스 교재 교환 생태계를 구현합니다.

---

## 3. MySQL Database Setup

### 데이터베이스 연동 가이드 - Member 3

`G-Barter` 모듈은 MySQL Database와 연동되어 학생 계정, 보유 교재, 희망 교재, 교환 요청 및 매칭 결과를 관리합니다. 평가자 또는 교수님은 아래 설정을 본인 환경에 맞게 수정한 뒤 애플리케이션을 실행하면 됩니다.

### Step 1: MySQL Server 실행

로컬 환경 또는 원격 서버에서 MySQL Server를 실행합니다.

```bash
# Example: MySQL server should be running before Streamlit starts
mysql --version
```

### Step 2: Database Credential 설정

`modules/db_helper.py` 파일 상단의 `DB_CONFIG` 값을 본인의 MySQL 접속 정보에 맞게 수정합니다.

```python
# modules/db_helper.py

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
}

DATABASE_NAME = "gachon_barter"
```

### Step 3: 권장 보안 설정

최종 제출 및 평가 환경에서는 `.env` 파일을 사용하여 Database Credential을 분리하는 방식을 권장합니다.

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD
MYSQL_DATABASE=gachon_barter
```

### Auto-Seeding Feature

최초 실행 시 10명의 가상 학생 데이터와 교재 정보가 MySQL DB에 자동 생성됩니다.

- 테스트용 학생 계정 자동 생성
- 한국어 IT 전공 교재 데이터 자동 삽입
- 다자간 교환 사이클 검증을 위한 샘플 교환 관계 자동 구성
- 평가자가 별도의 SQL Script를 직접 실행하지 않아도 즉시 테스트 가능

---

## 4. Installation & How To Run

### 설치 및 실행 방법

아래 명령어를 순서대로 실행하면 로컬 환경에서 `Gachon Finder Pro`를 실행할 수 있습니다.

### Prerequisites

- **Python 3.10 이상** (필수)
- **MySQL Server** (`G-Barter` 모듈 사용 시)
- `python3` / `py` / `python` 중 하나는 OS에 맞게 사용 가능해야 합니다.

| OS | 권장 명령어 |
| --- | --- |
| **Windows** | `py` (Python Launcher) |
| **macOS / Linux** | `python3` |

> Windows에서는 `python3` 명령이 동작하지 않는 경우가 많습니다. 이 경우 `py`를 사용하세요.

### Step 1: Clone The Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd Gachon_Finder
```

### Step 2: Create And Activate Virtual Environment

#### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

#### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Windows (Command Prompt)

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

### Step 3: Install Requirements

```bash
pip install streamlit networkx mysql-connector-python
```

> 전체 의존성을 한 번에 설치하려면 아래 명령어를 사용할 수 있습니다.

```bash
pip install -r requirements.txt
```

### Step 4: Run The Application

```bash
streamlit run main.py
```

실행 후 브라우저에서 아래 주소로 접속합니다.

```text
http://localhost:8501
```

