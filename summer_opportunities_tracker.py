import streamlit as st
import json
from pathlib import Path
from datetime import date, datetime

st.set_page_config(page_title="Summer Opportunities Tracker", page_icon="🎓", layout="wide")

DATA_FILE = Path("opportunities.json")

def load_data():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
    return []

def save_data(items):
    DATA_FILE.write_text(json.dumps(items, indent=2), encoding="utf-8")

if "items" not in st.session_state:
    st.session_state["items"] = load_data()

st.title("🎓 Summer Opportunities Tracker")
st.caption("Keep internships, summer programs, and application deadlines organized.")

items = st.session_state["items"]
today = date.today()
submitted = sum(x["status"] == "Submitted" for x in items)
in_progress = sum(x["status"] == "In Progress" for x in items)
upcoming = sum(0 <= (date.fromisoformat(x["deadline"]) - today).days <= 7 for x in items)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total opportunities", len(items))
c2.metric("Deadlines in 7 days", upcoming)
c3.metric("Submitted", submitted)
c4.metric("In progress", in_progress)

st.divider()
left, right = st.columns([1.15, 0.85], gap="large")

with left:
    st.subheader("➕ Add an opportunity")
    with st.form("add_opportunity", clear_on_submit=True):
        name = st.text_input("Program or internship name", placeholder="e.g. Research Summer Program")
        organization = st.text_input("Organization", placeholder="e.g. University or company")
        deadline = st.date_input("Application deadline", value=today)
        status = st.selectbox("Application status", ["Not Started", "In Progress", "Submitted"])
        link = st.text_input("Application link (optional)", placeholder="https://...")
        notes = st.text_area("Notes (optional)", placeholder="Eligibility, essay ideas, etc.")
        submitted_form = st.form_submit_button("Save opportunity", type="primary")
        if submitted_form:
            if not name.strip():
                st.error("Please enter a program or internship name.")
            else:
                items.append({
                    "name": name.strip(),
                    "organization": organization.strip(),
                    "deadline": deadline.isoformat(),
                    "status": status,
                    "link": link.strip(),
                    "notes": notes.strip()
                })
                save_data(items)
                st.success(f"Added {name.strip()}!")
                st.rerun()

with right:
    st.subheader("📅 Upcoming deadlines")
    sorted_items = sorted(items, key=lambda x: x["deadline"])
    if not sorted_items:
        st.info("Add your first opportunity to see deadlines here.")
    else:
        for item in sorted_items[:6]:
            days = (date.fromisoformat(item["deadline"]) - today).days
            if days < 0:
                timing = f"{abs(days)} day(s) overdue"
            elif days == 0:
                timing = "Due today"
            else:
                timing = f"{days} day(s) left"
            st.markdown(f"**{item['name']}**")
            st.caption(f"{item['organization'] or 'Organization not specified'} · {item['deadline']} · {timing}")
            st.divider()

st.subheader("🗂️ Your applications")
if not items:
    st.info("No opportunities yet. Use the form above to add one.")
else:
    for idx, item in enumerate(items):
        days = (date.fromisoformat(item["deadline"]) - today).days
        with st.expander(f"{item['name']} — {item['status']} · Deadline: {item['deadline']}"):
            st.write("**Organization:**", item["organization"] or "Not specified")
            st.write("**Time remaining:**", "Overdue" if days < 0 else ("Due today" if days == 0 else f"{days} day(s) left"))
            if item["link"]:
                st.markdown(f"[Open application]({item['link']})")
            if item["notes"]:
                st.write("**Notes:**", item["notes"])
            new_status = st.selectbox("Update status", ["Not Started", "In Progress", "Submitted"],
                                      index=["Not Started", "In Progress", "Submitted"].index(item["status"]),
                                      key=f"status_{idx}")
            col_a, col_b = st.columns(2)
            if col_a.button("Update status", key=f"update_{idx}"):
                items[idx]["status"] = new_status
                save_data(items)
                st.rerun()
            if col_b.button("Delete opportunity", key=f"delete_{idx}"):
                items.pop(idx)
                save_data(items)
                st.rerun()

st.divider()
st.caption("Built with Python and Streamlit. Your entries are stored locally in opportunities.json.")
