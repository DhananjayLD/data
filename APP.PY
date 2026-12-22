import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="ग्राहक दस्तऐवज व्यवस्थापन", layout="wide")

st.title("📄 ग्राहक दस्तऐवज अपलोड आणि परतावा")

# ---------- 1. ग्राहक दस्तऐवज अपलोड ----------
st.header("1. ग्राहक दस्तऐवज अपलोड करा")

uploaded_files = st.file_uploader(
    "दस्तऐवज निवडा (PDF, Word, Excel, CSV, इमेज समर्थित)",
    type=["pdf", "docx", "xlsx", "csv", "png", "jpg", "jpeg"],
    accept_multiple_files=True,
    key="customer_docs",
    help="एकाच वेळी अनेक फाइलें अपलोड करता येतात, प्रत्येक फाइल कमाल 200MB"
)

# अपलोड केलेली फाइल माहिती session_state मध्ये साठवा (रीफ्रेश झाल्यावर नष्ट होऊ नये म्हणून)
if uploaded_files:
    st.session_state["uploaded_files_info"] = []
    for f in uploaded_files:
        st.session_state["uploaded_files_info"].append({
            "name": f.name,
            "size": f.size,
            "type": f.type,
            "data": f.getvalue()  # bytes
        })

# अपलोड केलेली फाइल सूची दाखवा
if "uploaded_files_info" in st.session_state and st.session_state["uploaded_files_info"]:
    st.subheader(f"✅ प्राप्त झालेल्या दस्तऐवजांची यादी ({len(st.session_state['uploaded_files_info'])} फाइलें)")
    
    for i, info in enumerate(st.session_state["uploaded_files_info"]):
        col1, col2, col3 = st.columns([3, 2, 2])
        with col1:
            st.write(f"**{info['name']}**")
        with col2:
            st.write(f"{info['size'] / 1024:.1f} KB")
        with col3:
            st.write(f"{info['type'] or 'अज्ञात प्रकार'}")
    
    # CSV फाइलचे पूर्वावलोकन (असल्यास)
    csv_files = [info for info in st.session_state["uploaded_files_info"] if info["name"].endswith(".csv")]
    if csv_files:
        st.subheader("📊 CSV दस्तऐवज पूर्वावलोकन")
        for info in csv_files[:3]:  # फक्त पहिल्या 3 दाखवा
            try:
                df = pd.read_csv(BytesIO(info["data"]))
                st.write(f"**{info['name']}** — {df.shape[0]} पंक्ती, {df.shape[1]} स्तंभ")
                st.dataframe(df.head(5), use_container_width=True)
            except Exception as e:
                st.warning(f"{info['name']} वाचता आले नाही: {e}")
else:
    st.info("👆 कृपया प्रथम ग्राहक दस्तऐवज अपलोड करा")


# ---------- 2. दस्तऐवज प्रक्रिया आणि परतावा ----------
st.header("2. प्रक्रिया केलेला अहवाल परत पाठवा")

if "uploaded_files_info" in st.session_state and st.session_state["uploaded_files_info"]:
    
    # सोपी प्रक्रिया उदाहरण: सर्व अपलोड केलेल्या फाइलांची सारांश CSV तयार करा
    if st.button("📋 दस्तऐवज सारांश तयार करा"):
        summary_rows = []
        for info in st.session_state["uploaded_files_info"]:
            summary_rows.append({
                "फाइलनाव": info["name"],
                "आकार (KB)": round(info["size"] / 1024, 1),
                "प्रकार": info["type"] or "अज्ञात",
                "अपलोड वेळ": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        summary_df = pd.DataFrame(summary_rows)
        csv_bytes = summary_df.to_csv(index=False).encode("utf-8-sig")
        st.session_state["summary_csv"] = csv_bytes
        st.success("सारांश तयार झाला, खालील बटणावर क्लिक करून डाउनलोड करा")
    
    # डाउनलोड बटण
    if "summary_csv" in st.session_state:
        st.download_button(
            label="⬇️ दस्तऐवज सारांश डाउनलोड करा (CSV)",
            data=st.session_state["summary_csv"],
            file_name=f"दस्तऐवज_सारांश_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            key="download_summary"
        )
    
    # तुमची खरी प्रक्रिया लॉजिक येथे जोडा
    st.divider()
    st.caption("टीप: वरील हे केवळ उदाहरण प्रक्रिया आहे. तुमची खरी व्यवसाय प्रक्रिया (उदा. PDF मजकूर काढणे, Excel डेटा विलीन करणे) येथे जोडली जाऊ शकते.")
else:
    st.warning("प्रथम दस्तऐवज अपलोड करा, त्यानंतरच प्रक्रिया करून परत पाठवता येईल")


# ---------- 3. साइडबार: अपलोड स्थिती आणि साफसफाई ----------
with st.sidebar:
    st.header("⚙️ नियंत्रण")
    if st.button("🗑️ सर्व अपलोड साफ करा"):
        st.session_state.pop("uploaded_files_info", None)
        st.session_state.pop("summary_csv", None)
        st.rerun()
    
    st.caption("अपलोड केलेली फाइली मेमरीमध्ये तात्पुरती साठवली जातात, पृष्ठ बंद केल्यावर नष्ट होतात.")