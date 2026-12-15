"""DealDesk demo UI.   Run:  streamlit run app.py"""
import json
import os
from pathlib import Path

import streamlit as st

from dealdesk import crm, llm  # llm import loads .env
from dealdesk.pipeline import process
from dealdesk.schemas import Email

ROOT = Path(__file__).parent
ROWS = [json.loads(l) for l in (ROOT / "data" / "emails.jsonl").open()]
COLORS = {"deal": "green", "routine": "blue", "spam": "gray", "scam": "red"}

st.set_page_config(page_title="DealDesk", page_icon="📬", layout="wide")
st.title("📬 DealDesk")
st.caption("An AI inbox teammate for creator talent managers: sort, extract, verify, draft.")

# ------------------------------------------------------------------ sidebar
has_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
with st.sidebar:
    st.header("Settings")
    backend = st.radio("Engine", ["llm", "rules"], index=0 if has_key else 1,
                       format_func=lambda b: f"AI ({llm.DEFAULT_MODEL})" if b == "llm" else "Rules baseline (no AI)")
    if backend == "llm" and not has_key:
        st.error("No ANTHROPIC_API_KEY found. Add it to .env or pick the rules baseline.")
    web = st.checkbox("Live web lookup of brand site", value=False,
                      help="Fetches the brand's homepage title/description. Test brands are made up, so this only works on real ones.")
    st.divider()
    st.header("Email")
    split = st.selectbox("Sample set", ["holdout", "test", "dev", "paste my own"])
    picked = None
    if split != "paste my own":
        pool = [r for r in ROWS if r["split"] == split]
        picked = st.selectbox("Pick an email", pool, format_func=lambda r: f"{r['id']} · {r['subject'][:45]}")

# -------------------------------------------------------------------- tabs
inbox, crm_tab, eval_tab = st.tabs(["Inbox", "CRM", "Accuracy"])

with inbox:
    left, right = st.columns([1, 1.2], gap="large")
    with left:
        st.subheader("Incoming email")
        key = picked["id"] if picked else "own"
        sender = st.text_input("From", picked["from"] if picked else "", key=f"from_{key}")
        reply_to = st.text_input("Reply-To (optional)", (picked or {}).get("reply_to") or "", key=f"rt_{key}")
        subject = st.text_input("Subject", picked["subject"] if picked else "", key=f"subj_{key}")
        body = st.text_area("Body", picked["body"] if picked else "", height=260, key=f"body_{key}")
        run = st.button("Run DealDesk", type="primary", width="stretch",
                        disabled=not body or (backend == "llm" and not has_key))
        if picked:
            with st.expander("Answer key (hidden from the model)"):
                st.json(picked["label"])

    if run:
        email = Email(id=key, sender=sender, reply_to=reply_to or None, subject=subject, body=body)
        with st.spinner("Reading the email..."):
            try:
                st.session_state.result = process(email, backend=backend, web_lookup=web)
                crm.save(st.session_state.result)
            except Exception as e:  # show API/key errors in the UI instead of a stack trace
                st.session_state.result = None
                st.error(f"Something went wrong: {e}")

    res = st.session_state.get("result")
    with right:
        if res and res.email.id == key:
            tri, bc = res.triage, res.brand_check
            st.subheader(f":{COLORS[tri.category]}[{tri.category.upper()}]  ·  {tri.confidence:.0%} confident")
            for r in tri.reasons:
                st.write(f"- {r}")

            st.markdown("**Sender check**")
            st.write(f"`{bc.sender_domain}` → **{bc.status}**" + (f" (claims {bc.claimed_brand})" if bc.claimed_brand else ""))
            for s in bc.signals:
                st.caption(s)
            if bc.web_summary:
                st.caption(f"Website: {bc.web_summary}")

            if res.flags:
                st.markdown("**Talent manager checklist**")
                for f in res.flags:
                    {"stop": st.error, "warn": st.warning, "info": st.info}[f.level](f.text)

            if tri.terms:
                st.markdown("**Deal terms**")
                t = tri.terms.model_dump()
                t["deliverables"] = ", ".join(f"{n}× {k.replace('_', ' ')}" for k, n in t["deliverables"].items() if n) or None
                st.table({k: [("—" if v is None else str(v))] for k, v in t.items()})

            if res.draft:
                st.markdown("**Draft reply** (nothing is sent automatically)")
                draft = st.text_area("Edit before approving", res.draft, height=220, key=f"draft_{key}")
                if st.button("Approve & log to CRM"):
                    res.draft = draft
                    crm.save(res, approved=True)
                    st.success("Logged as approved. Copy the draft into your email client to send.")
            elif tri.category == "scam":
                st.error("No reply drafted. Don't engage with this sender.")
        else:
            st.info("Pick or paste an email, then press **Run DealDesk**.")

with crm_tab:
    st.subheader("Processed emails")
    st.dataframe(crm.rows("emails"), width="stretch")
    st.subheader("Brands seen")
    st.dataframe(crm.rows("brands"), width="stretch")

with eval_tab:
    reports = sorted((ROOT / "eval").glob("results_*.md"))
    if not reports:
        st.info("Run `python eval/run_eval.py --backend llm --split holdout` to generate an accuracy report.")
    for p in reports:
        with st.expander(p.stem.replace("results_", "").replace("_", " · "), expanded=len(reports) == 1):
            st.markdown(p.read_text())
