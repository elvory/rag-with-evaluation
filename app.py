"""Streamlit 演示界面：左侧问答 + 右侧检索来源 + 评估报告查看。

启动：streamlit run app.py
"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.config import settings
from src.rag import answer


st.set_page_config(page_title="RAG-Eval Demo", layout="wide")
st.title("RAG 问答 + 评估闭环 Demo")
st.caption("FastAPI 中文文档问答 · DeepSeek + ChromaDB + bge-small-zh")


tab_qa, tab_eval = st.tabs(["问答", "评估报告"])


with tab_qa:
    col_q, col_src = st.columns([3, 2])

    with col_q:
        q = st.text_area("问题", height=100, placeholder="例如：FastAPI 怎么声明可选查询参数？")
        top_k = st.slider("top_k", min_value=1, max_value=8, value=settings.top_k)
        run = st.button("提问", type="primary")

    if run and q.strip():
        with st.spinner("检索 + 生成中..."):
            res = answer(q.strip(), top_k=top_k)
        with col_q:
            st.markdown("### 答案")
            st.markdown(res.answer)
        with col_src:
            st.markdown("### 检索到的片段")
            for i, c in enumerate(res.retrieved, 1):
                with st.expander(f"{i}. {c.doc_id}  (score={c.score:.3f})"):
                    st.text(c.text)


with tab_eval:
    reports_dir = settings.reports_dir
    if not reports_dir.exists():
        st.info("还没有评估报告。请先运行：`python scripts/3_eval.py`")
    else:
        report_files = sorted(reports_dir.glob("*.json"))
        if not report_files:
            st.info("还没有评估报告。请先运行：`python scripts/3_eval.py`")
        else:
            # 汇总表
            summary_rows = []
            reports_data = {}
            for f in report_files:
                data = json.loads(f.read_text(encoding="utf-8"))
                reports_data[f.stem] = data
                summary_rows.append({
                    "实验": data["config"]["name"],
                    "chunk_size": data["config"]["chunk_size"],
                    "top_k": data["config"]["top_k"],
                    "Recall@k": round(data["recall_mean"], 3),
                    "MRR": round(data["mrr"], 3),
                    "准确性": round(data["accuracy_mean"], 2),
                    "忠实度": round(data["faithfulness_mean"], 2),
                    "完整性": round(data["completeness_mean"], 2),
                    "综合": round(data["judge_avg_mean"], 2),
                    "bad cases": len(data["bad_cases"]),
                })
            st.markdown("### A/B 对比")
            st.dataframe(pd.DataFrame(summary_rows), use_container_width=True)

            # 单实验细节
            st.markdown("### 单实验详情")
            choice = st.selectbox("选择实验", list(reports_data.keys()))
            data = reports_data[choice]

            sub_tab_q, sub_tab_bad = st.tabs(["每题结果", f"Bad cases ({len(data['bad_cases'])})"])

            with sub_tab_q:
                rows = []
                for r in data["per_question"]:
                    rows.append({
                        "qid": r["qid"],
                        "question": r["question"],
                        "recall": round(r["recall"], 2) if r["recall"] == r["recall"] else "N/A",
                        "accuracy": r["judge"]["accuracy"],
                        "faithfulness": r["judge"]["faithfulness"],
                        "completeness": r["judge"]["completeness"],
                        "category": r["category"],
                    })
                st.dataframe(pd.DataFrame(rows), use_container_width=True)

            with sub_tab_bad:
                if not data["bad_cases"]:
                    st.success("没有 bad case")
                for b in data["bad_cases"]:
                    with st.expander(f"{b['qid']}: {b['question']}"):
                        st.markdown(f"**参考答案**：{b['gold']}")
                        st.markdown(f"**模型答案**：{b['candidate']}")
                        st.markdown(f"**召回**：{b['recall']}  ·  **检索到**：{b['retrieved_docs']}  ·  **应召回**：{b['relevant_docs']}")
                        st.markdown(f"**评分**：acc={b['judge']['accuracy']} faith={b['judge']['faithfulness']} comp={b['judge']['completeness']}")
                        st.markdown(f"**评审理由**：{b['judge']['reason']}")
