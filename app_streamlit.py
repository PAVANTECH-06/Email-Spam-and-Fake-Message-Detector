import streamlit as st
from src.utils import load_joblib
from src.features import clean_text

# Page config
st.set_page_config(
    page_title="Spam & Fake Message Detector",
    page_icon="📧",
    layout="centered"
)

st.title("📧 Spam & Fake Message Detector")
st.markdown("### Detect whether a message/email is **Spam** or **Safe (Ham)**")

# Sidebar
st.sidebar.header("ℹ️ About")
st.sidebar.write(
    """
    This tool uses **Machine Learning** to classify messages as:
    - ✅ **Ham**: Legitimate message
    - 🚨 **Spam**: Fraud / Scam / Phishing attempt
    
    Built with **Python, scikit-learn, TF-IDF, Streamlit**.
    """
)

# Load model + vectorizer
model = load_joblib("artifacts/model.joblib")
vectorizer = load_joblib("artifacts/vectorizer.joblib")

# User input
txt = st.text_area("✍️ Enter a message/email text below:", height=150, placeholder="e.g., Congratulations! You won a free iPhone...")

if st.button("🔍 Analyze"):
    if not txt.strip():
        st.warning("⚠️ Please enter a message first.")
    else:
        x = vectorizer.transform([clean_text(txt)])
        pred = model.predict(x)[0]
        
        # Try to get confidence if model supports probability
        try:
            proba = model.predict_proba(x)[0]
            spam_score = round(proba[1]*100, 2) if model.classes_[1] == "spam" else round(proba[0]*100, 2)
        except:
            spam_score = None

        if pred == "spam":
            st.error(f"🚨 This looks like **SPAM**!")
            if spam_score:
                st.write(f"Confidence: **{spam_score}%**")
            st.info("💡 Tip: Do not click suspicious links or share personal info.")
        else:
            st.success(f"✅ This looks **SAFE (Ham)**")
            if spam_score:
                st.write(f"Confidence: **{spam_score}%**")

# Footer
st.markdown("---")
st.caption("🔒 Always stay cautious. This tool is for educational use only.")
