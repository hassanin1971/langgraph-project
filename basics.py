# ========================================================
from langgraph.graph import StateGraph, START, END
from typing import TypedDict


class MyState(TypedDict):
    message: str
# =========================================================
# إنشاء graph
graph = StateGraph(MyState)

# node
def hello_node(state):
    print("Running node")

    return {
        "message": "Hello LangGraph"
    }
# ===========================================================
# إضافة node
graph.add_node("hello", hello_node)

# التوصيل
graph.add_edge(START, "hello")
graph.add_edge("hello", END)
# =============================================================

# compilation
app = graph.compile()

# التشغيل
result = app.invoke({})

# =============================================================
# العقدة الثانية: تقرأ الحالة وتعدلها
def fanz_node(state):
    # 1. قراءة ما أنتجته العقدة الأولى
    current_message = state["message"] 
    
    # 2. التعديل عليه بناءً على منطق فلسفي جديد
    new_message = current_message + " and Welcome, Brilliant Mind!"
    
    return {
        "message": new_message
    }
# =============================================================
# تسجيل العقدة الجديدة وتغيير المسارات
graph.add_node("fanz", fanz_node)

# إعادة التوصيل الطوبولوجي
graph.add_edge(START, "hello")
graph.add_edge("hello", "fanz") # حافة جديدة تربط العقد معاً
graph.add_edge("fanz", END)
# ========================================================================

app = graph.compile()

app.get_graph().print_ascii()

result = app.invoke({})