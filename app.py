"""Streamlit 演示界面：左侧问答 + 右侧检索来源 + 评估报告查看。

启动：streamlit run app.py
"""
import json

import pandas as pd
import streamlit as st

from src.config import settings
from src.rag import answer


def rounded_metric(value, digits=3):
    return round(value, digits) if value is not None else None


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
    runs = {}
    for path in sorted(settings.reports_dir.glob("*/report.json"), reverse=True):
        try:
            runs[path.parent.name] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            st.warning(f"无法读取本次评估报告（{path.parent.name}）。")

    if not runs:
        st.info("还没有评估报告。请先运行 `python scripts/3_eval.py --mode retrieval`。")
    else:
        summary = []
        for run_id, report in runs.items():
            config = report["config"]
            counts = report["metric_sample_counts"]
            summary.append({
                "实验": config["name"],
                "运行 ID": run_id,
                "模式": report["mode"],
                "chunk_size": config["chunk_size"],
                "overlap": config["chunk_overlap"],
                "top_k": config["top_k"],
                "文档题数": counts["document"],
                "文档 Recall": rounded_metric(report["recall_mean"]),
                "文档 Precision": rounded_metric(report["precision_mean"]),
                "文档 MRR": rounded_metric(report["mrr"]),
                "文档 Hit Rate": rounded_metric(report["hit_rate"]),
                "证据题数": counts["evidence"],
                "证据 Recall": rounded_metric(report["evidence_recall_mean"]),
                "证据 MRR": rounded_metric(report["evidence_mrr"]),
                "证据 Hit Rate": rounded_metric(report["evidence_hit_rate"]),
                "失败案例": len(report["bad_cases"]),
            })
        st.dataframe(pd.DataFrame(summary), use_container_width=True)

        selected = st.selectbox("选择运行", list(runs))
        report = runs[selected]
        if report["metric_sample_counts"]["judge"]:
            st.markdown("### 生成评审均分")
            st.dataframe(pd.DataFrame([{
                "准确性": rounded_metric(report["accuracy_mean"], 2),
                "忠实度": rounded_metric(report["faithfulness_mean"], 2),
                "完整性": rounded_metric(report["completeness_mean"], 2),
                "评审题数": report["metric_sample_counts"]["judge"],
            }]), use_container_width=True)

        errors = {
            stage: counts["error"] for stage, counts in report["status_counts"].items()
            if counts["error"]
        }
        if errors:
            st.warning(f"本次运行存在执行错误 {errors}")

        bad_cases = report["bad_cases"]
        per_question, failures = st.tabs(["每题结果", f"失败案例 ({len(bad_cases)})"])
        with per_question:
            rows = []
            for row in report["per_question"]:
                rows.append({
                    "ID": row["qid"],
                    "问题": row["question"],
                    "类别": row["category"],
                    "文档 Recall": rounded_metric(row["recall"]),
                    "文档 RR": rounded_metric(row["rr"]),
                    "证据 Recall": rounded_metric(row["evidence"]["recall"]),
                    "证据 RR": rounded_metric(row["evidence"]["rr"]),
                    "检索状态": row["retrieval"]["status"],
                    "生成状态": row["generation"]["status"],
                    "评审状态": row["judge"]["status"],
                    "准确性": row["judge"].get("accuracy"),
                    "忠实度": row["judge"].get("faithfulness"),
                    "完整性": row["judge"].get("completeness"),
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True)

        with failures:
            if not bad_cases:
                st.info("没有触发失败案例判定的题目。")
            for row in bad_cases:
                with st.expander(f"{row['qid']} · {row['question']}"):
                    st.write("触发条件", ", ".join(row["bad_case_reasons"]))
                    st.write("参考答案", row["gold_answer"])
                    if row["candidate_answer"] is not None:
                        st.write("生成答案", row["candidate_answer"])
                    if row["judge"]["status"] == "ok":
                        judge = row["judge"]
                        st.write(f"准确性 {judge['accuracy']} · 忠实度 {judge['faithfulness']} · 完整性 {judge['completeness']}")
                        st.write("评审说明", judge["reason"])
                    st.write("金标文件", row["relevant_docs"])
                    st.write("命中证据", row["evidence"]["matched_evidence_ids"])
                    for chunk in row["retrieved_chunks"]:
                        st.write(f"排名 {chunk['rank']} · {chunk['doc_id']} · 得分 {chunk['score']:.3f}")
                        st.text(chunk["text"])
