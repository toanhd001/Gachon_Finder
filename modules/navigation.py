import math
import streamlit as st
import time

class MinHeap:
    """
    [Member 1] 우선순위 큐 연산을 위한 커스텀 최소 힙(Min-Heap) 구현.
    Dijkstra 및 A* 알고리즘에서 최소 비용 노드를 O(log N)에 추출하는 데 사용됨.
    """
    def __init__(self):
        self.heap = []

    def push(self, element):
        """새로운 요소 (비용, 노드)를 힙에 추가."""
        self.heap.append(element)
        self._up_heap(len(self.heap) - 1)

    def pop(self):
        """힙에서 최소 요소를 제거하고 반환."""
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()
        
        root = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._down_heap(0)
        return root

    def is_empty(self):
        """힙이 비어있는지 확인."""
        return len(self.heap) == 0

    def _up_heap(self, index):
        parent = (index - 1) // 2
        if index > 0 and self.heap[index][0] < self.heap[parent][0]:
            self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
            self._up_heap(parent)

    def _down_heap(self, index):
        left = 2 * index + 1
        right = 2 * index + 2
        smallest = index

        if left < len(self.heap) and self.heap[left][0] < self.heap[smallest][0]:
            smallest = left
        if right < len(self.heap) and self.heap[right][0] < self.heap[smallest][0]:
            smallest = right

        if smallest != index:
            self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
            self._down_heap(smallest)


class CampusGraph:
    """
    [Member 1] 캠퍼스 맵을 나타내는 인접 리스트 그래프.
    캠퍼스 레이아웃과 같은 희소 그래프에서 메모리 효율성을 위해 선택됨.
    """
    def __init__(self, json_data):
        self.graph = {}
        self.coordinates = {}
        self._load_data(json_data)

    def _load_data(self, json_data):
        """JSON에서 건물 및 인접 데이터를 파싱함."""
        for node, info in json_data["buildings"].items():
            self.graph[node] = info["neighbors"]
            self.coordinates[node] = info["coordinates"]

    def get_neighbors(self, node):
        """주어진 노드에 대한 인접 노드와 가중치(분) 딕셔너리를 반환."""
        return self.graph.get(node, {})

    def get_coordinates(self, node):
        """노드의 (x, y) 좌표를 반환."""
        return self.coordinates.get(node, [0, 0])


def dijkstra_search(campus_graph, start, end):
    """
    [Member 1] Dijkstra 최단 경로 알고리즘.
    """
    start_time = time.time()
    distances = {node: float('inf') for node in campus_graph.graph}
    distances[start] = 0
    precursors = {node: None for node in campus_graph.graph}
    visited_nodes = []
    pq = MinHeap()
    pq.push((0, start))

    while not pq.is_empty():
        current_distance, current_node = pq.pop()
        if current_node in visited_nodes: continue
        visited_nodes.append(current_node)
        if current_node == end: break
        if current_distance > distances[current_node]: continue

        for neighbor, weight in campus_graph.get_neighbors(current_node).items():
            distance = current_distance + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                precursors[neighbor] = current_node
                pq.push((distance, neighbor))

    exec_time = (time.time() - start_time) * 1000
    return _reconstruct_path(precursors, start, end), distances[end], len(visited_nodes), exec_time


def a_star_search(campus_graph, start, end):
    """
    [Member 1] A* 탐색 알고리즘 (Heuristic 적용).
    """
    start_time = time.time()
    def heuristic(node1, node2):
        c1 = campus_graph.get_coordinates(node1)
        c2 = campus_graph.get_coordinates(node2)
        dist = math.sqrt((c1[0] - c2[0])**2 + (c1[1] - c2[1])**2)
        return dist / 60.0

    g_score = {node: float('inf') for node in campus_graph.graph}
    g_score[start] = 0
    f_score = {node: float('inf') for node in campus_graph.graph}
    f_score[start] = heuristic(start, end)
    precursors = {node: None for node in campus_graph.graph}
    visited_nodes = []
    pq = MinHeap()
    pq.push((f_score[start], start))

    while not pq.is_empty():
        _, current_node = pq.pop()
        if current_node in visited_nodes: continue
        visited_nodes.append(current_node)
        if current_node == end: break

        for neighbor, weight in campus_graph.get_neighbors(current_node).items():
            tentative_g_score = g_score[current_node] + weight
            if tentative_g_score < g_score[neighbor]:
                precursors[neighbor] = current_node
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + heuristic(neighbor, end)
                pq.push((f_score[neighbor], neighbor))

    exec_time = (time.time() - start_time) * 1000
    return _reconstruct_path(precursors, start, end), g_score[end], len(visited_nodes), exec_time


def _reconstruct_path(precursors, start, end):
    path = []
    current = end
    while current is not None:
        path.append(current)
        current = precursors[current]
    path.reverse()
    return path if path and path[0] == start else []

def render_navigation_tab(campus_graph):
    """
    [Member 1] 직관적인 내비게이션 대시보드.
    사이드바를 사용하지 않고 메인 화면에서 모든 제어가 이루어짐.
    """
    st.markdown("""
        <style>
        .nav-card {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }
        .route-step {
            padding: 10px;
            border-left: 3px solid #3B82F6;
            margin-left: 10px;
            margin-bottom: 5px;
            background-color: #f8fafc;
        }
        .algo-highlight {
            color: #1E40AF;
            font-weight: bold;
            background-color: #DBEAFE;
            padding: 2px 6px;
            border-radius: 4px;
        }
        </style>
    """, unsafe_allow_html=True)

    st.header("📍 Gachon Campus Smart Navigator")
    st.caption("알고리즘 기반 최적 경로 탐색 및 건강 관리 대시보드")
    
    buildings = sorted(list(campus_graph.graph.keys()))
    
    # 설정 영역
    st.markdown("<div class='nav-card'>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        start_node = st.selectbox("🚩 출발지", buildings, index=0)
    with col2:
        end_node = st.selectbox("🏁 목적지", buildings, index=len(buildings)-1)
    with col3:
        mode = st.selectbox("분석 모드", ["스마트 단일 탐색", "Dijkstra vs A* 비교"])
    
    # 추가 건강 정보 입력 (Health Management)
    st.markdown("---")
    h_col1, h_col2, h_col3 = st.columns([1.5, 1.5, 1])
    with h_col1:
        user_weight = st.number_input("⚖️ 사용자 체중 (kg)", min_value=30, max_value=150, value=65, step=1)
    with h_col2:
        algo_choice = "Dijkstra"
        if mode == "스마트 단일 탐색":
            algo_choice = st.radio("알고리즘", ["Dijkstra (안정성)", "A* (지능형 속도)"], horizontal=True)
    with h_col3:
        st.write("") # 간격 맞춤
        execute = st.button("🚀 분석 실행", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if execute:
        if start_node == end_node:
            st.warning("⚠️ 출발지와 목적지가 같습니다.")
        else:
            with st.spinner("알고리즘 연산 중..."):
                if mode == "스마트 단일 탐색":
                    if "Dijkstra" in algo_choice:
                        path, cost, v_count, e_time = dijkstra_search(campus_graph, start_node, end_node)
                        a_name = "Dijkstra"
                    else:
                        path, cost, v_count, e_time = a_star_search(campus_graph, start_node, end_node)
                        a_name = "A* Search"
                    
                    # 결과 표시
                    st.divider()
                    
                    # 상단 메트릭 (건강 중심)
                    dist = cost * 80 # m
                    steps = int(dist / 0.75) # steps
                    calories = (3.5 * 3.5 * user_weight * cost) / 200
                    co2_saved = dist * 0.12 # g
                    
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("👣 예상 걸음", f"{steps} 보")
                    m2.metric("🔥 소모 칼로리", f"{calories:.1f} kcal")
                    m3.metric("⏱️ 소요 시간", f"{cost} 분")
                    m4.metric("🌿 탄소 절감", f"{co2_saved:.1f} g")

                    res_col1, res_col2 = st.columns([1, 1])
                    
                    with res_col1:
                        st.subheader("🏥 건강 관리 리포트")
                        st.markdown(f"""
                        <div style='background-color: #f0fdf4; padding: 15px; border-radius: 10px; border: 1px solid #bbf7d0;'>
                            <h4 style='color: #166534; margin-top:0;'>🏃 Exercise Analysis</h4>
                            <p style='color: #166534; margin-bottom:0;'>
                                이 경로는 일일 권장 운동량의 <b>{(steps/10000)*100:.1f}%</b>를 차지합니다.<br>
                                꾸준한 도보 이동은 심혈관 건강에 큰 도움이 됩니다.
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown("---")
                        st.write(f"⚙️ **기술 통계:** `{a_name}` 알고리즘 사용")
                        st.write(f"🔍 탐색 노드: `{v_count}개` | ⏱️ 연산 시간: `{e_time:.4f}ms`")

                    with res_col2:
                        st.subheader("🚶 상세 경로")
                        for i in range(len(path) - 1):
                            u, v = path[i], path[i+1]
                            st.markdown(f"<div class='route-step'><b>{i+1}. {u}</b> → {v}</div>", unsafe_allow_html=True)
                        st.success(f"🏁 **{end_node}** 도착!")

                else:
                    # 비교 모드
                    p_d, c_d, v_d, e_d = dijkstra_search(campus_graph, start_node, end_node)
                    p_a, c_a, v_a, e_a = a_star_search(campus_graph, start_node, end_node)
                    
                    st.divider()
                    st.subheader("⚖️ 알고리즘 효율성 비교")
                    
                    col_table, col_chart = st.columns([1, 1])
                    with col_table:
                        comp_data = {
                            "항목": ["최단 시간(분)", "탐색 노드 수", "연산 시간(ms)"],
                            "Dijkstra": [f"{c_d} min", f"{v_d}개", f"{e_d:.4f}ms"],
                            "A* Search": [f"{c_a} min", f"{v_a}개", f"{e_a:.4f}ms"]
                        }
                        st.table(comp_data)
                    
                    with col_chart:
                        chart_data = {
                            "Algorithm": ["Dijkstra", "A* Search"],
                            "Visited Nodes": [v_d, v_a]
                        }
                        st.bar_chart(data=chart_data, x="Algorithm", y="Visited Nodes", color="#3B82F6")
                    
                    st.info(f"💡 **분석 결과:** A* 알고리즘이 Dijkstra 대비 **{v_d - v_a}개**의 노드를 덜 탐색하였습니다.")
