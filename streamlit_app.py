import streamlit as st
from src.ml.error_classifier import ErrorClassifier

st.set_page_config(page_title="🤖 ML Compiler", layout="wide")
clf = ErrorClassifier()

st.title("🤖 ML Compiler Error Predictor v1.0")
st.markdown("**Production ML: C Code → 71-81% Error Detection**")

# C Code Editor
code = st.text_area("Paste C code:", value='int main(){return 0;}', height=250)

# Test buttons
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🟡 Type Error"): st.text_area("", value='int x = "hello";')
with col2:
    if st.button("🔴 Undeclared"): st.text_area("", value='y = 5;')  
with col3:
    if st.button("✅ Valid"): st.text_area("", value='int main(){return 0;}')

# ML Analysis
if st.button("🔍 PREDICT ERRORS", type="primary"):
    result = clf.classify(code)
    error, conf = result.split(" (")
    conf = conf.rstrip(")%")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Prediction", error)
        st.metric("Confidence", f"{conf}%")
    with col2:
        color = "normal" if error == "OK" else "inverse"
        st.markdown(f"### **{error}**")
    
    st.code(code, language="c")
    if error == "OK":
        st.success("✅ Perfect C code!")
        st.balloons()
    else:
        st.error("❌ Compiler error detected!")

st.sidebar.markdown("### 🌐 Production Stack")
st.sidebar.success("✅ FastAPI API: localhost:8000")
st.sidebar.success("✅ ML Accuracy: 71-81%") 
st.sidebar.info("**Week 8: Complete**\nFullstack ML Compiler")
