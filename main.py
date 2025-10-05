import streamlit as st
import pickle
import os
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Email Spam Detection",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    /* Main background with gradient */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        font-family: 'Poppins', sans-serif;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Title styling */
    .main-title {
        text-align: center;
        color: #ffffff;
        font-size: 3.5em;
        font-weight: 700;
        text-shadow: 3px 3px 6px rgba(0, 0, 0, 0.3);
        margin-bottom: 10px;
        letter-spacing: 2px;
        animation: fadeInDown 0.8s ease;
    }

    .subtitle {
        text-align: center;
        color: #e0e7ff;
        font-size: 1.3em;
        font-weight: 300;
        margin-bottom: 40px;
        animation: fadeInDown 1s ease;
    }

    /* Card container */
    .card-container {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 25px;
        padding: 50px;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(10px);
        margin: 20px auto;
        max-width: 900px;
        animation: fadeInUp 0.8s ease;
    }

    /* Input label */
    .input-label {
        color: #4c1d95;
        font-size: 1.2em;
        font-weight: 600;
        margin-bottom: 15px;
        display: block;
    }

    /* Text area styling */
    .stTextArea textarea {
        background: #faf5ff !important;
        border: 2px solid #c7d2fe !important;
        border-radius: 12px !important;
        font-size: 1.1em !important;
        padding: 15px !important;
        transition: all 0.3s ease !important;
    }

    .stTextArea textarea:focus {
        border-color: #667eea !important;
        background: #ffffff !important;
        box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1) !important;
    }

    /* Word count styling */
    .word-count {
        text-align: right;
        color: #000000;
        font-size: 1em;
        font-weight: 600;
        margin-top: 10px;
        padding-right: 10px;
    }

    /* Button styling */
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 18px 40px !important;
        font-size: 1.3em !important;
        font-weight: 600 !important;
        width: 100% !important;
        text-transform: uppercase !important;
        letter-spacing: 2px !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4) !important;
        transition: all 0.3s ease !important;
        cursor: pointer !important;
        margin-top: 20px !important;
    }

    .stButton button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6) !important;
    }

    /* Result boxes */
    .result-spam {
        background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
        border: 3px solid #ef4444;
        border-radius: 15px;
        padding: 30px;
        margin-top: 30px;
        animation: slideIn 0.5s ease;
    }

    .result-ham {
        background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
        border: 3px solid #22c55e;
        border-radius: 15px;
        padding: 30px;
        margin-top: 30px;
        animation: slideIn 0.5s ease;
    }

    .result-title-spam {
        color: #dc2626;
        font-size: 2em;
        font-weight: 700;
        text-align: center;
        margin-bottom: 15px;
    }

    .result-title-ham {
        color: #16a34a;
        font-size: 2em;
        font-weight: 700;
        text-align: center;
        margin-bottom: 15px;
    }

    .result-message {
        color: #374151;
        font-size: 1.2em;
        text-align: center;
        line-height: 1.6;
    }

    /* Footer styling */
    .footer {
        text-align: center;
        color: #e0e7ff;
        font-size: 1.1em;
        margin-top: 50px;
        padding: 20px;
        animation: fadeIn 1s ease;
    }

    .developer {
        color: #ffffff;
        font-weight: 700;
        font-size: 1.2em;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
    }

    /* Animations */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes fadeIn {
        from {
            opacity: 0;
        }
        to {
            opacity: 1;
        }
    }

    @keyframes slideIn {
        from {
            opacity: 0;
            transform: scale(0.95);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }

    /* Mail icon background */
    .stApp::before {
        content: '📧';
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        font-size: 40em;
        opacity: 0.03;
        z-index: 0;
        pointer-events: none;
    }
</style>
""", unsafe_allow_html=True)


# Load ML model and vectorizer
@st.cache_resource
def load_model():
    try:
        # Load model - try different paths
        model_path = "Assets/spam_model.pkl"
        vectorizer_path = "Assets/vectorizer.pkl"

        # Check if files exist
        if not os.path.exists(model_path):
            st.error(f"❌ Model file not found at: {model_path}")
            return None, None

        if not os.path.exists(vectorizer_path):
            st.error(f"❌ Vectorizer file not found at: {vectorizer_path}")
            return None, None

        # Load model with explicit encoding
        with open(model_path, 'rb') as f:
            model = pickle.load(f, encoding='latin1')

        with open(vectorizer_path, 'rb') as f:
            vectorizer = pickle.load(f, encoding='latin1')

        st.success("✅ Model and vectorizer loaded successfully!")
        return model, vectorizer

    except UnicodeDecodeError as e:
        st.error(f"❌ Encoding error: {str(e)}")
        st.info("💡 Try re-saving your model with: pickle.dump(model, file, protocol=pickle.HIGHEST_PROTOCOL)")
        return None, None

    except Exception as e:
        st.error(f"❌ Error loading model: {str(e)}")
        st.info("""
        **Common fixes:**
        1. Make sure the .pkl files are valid pickle files
        2. Re-save your model using: `pickle.dump(model, open('spam_model.pkl', 'wb'))`
        3. Check Python version compatibility
        4. Ensure the Assets folder is in the same directory as this script
        """)
        return None, None


# Load the model
model, vectorizer = load_model()

# Header
st.markdown('<h1 class="main-title">📧 Email Spam Detection</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Advanced ML-Powered Email Classification System</p>', unsafe_allow_html=True)

# Main container
col1, col2, col3 = st.columns([1, 6, 1])

with col2:
    # Input section
    st.markdown('<label class="input-label">Enter Email Text:</label>', unsafe_allow_html=True)
    email_text = st.text_area(
        "",
        height=200,
        placeholder="Type or paste your email content here...",
        label_visibility="collapsed"
    )

    # Word count
    if email_text:
        word_count = len(email_text.split())
        st.markdown(f'<div class="word-count">Word Count: <strong>{word_count}</strong></div>',
                    unsafe_allow_html=True)
    else:
        st.markdown('<div class="word-count">Word Count: <strong>0</strong></div>',
                    unsafe_allow_html=True)

    # Predict button
    if st.button("🔍 ANALYZE EMAIL"):
        if not email_text or email_text.strip() == "":
            st.warning("⚠️ Please enter some text to analyze!")
        elif model is None or vectorizer is None:
            st.error("❌ Model not loaded properly. Please check the Assets folder.")
        else:
            try:
                # Vectorize the input text
                text_vectorized = vectorizer.transform([email_text])

                # Make prediction
                prediction = model.predict(text_vectorized)[0]

                # Display result
                if prediction == 1:  # Spam
                    st.markdown("""
                    <div class="result-spam">
                        <div class="result-title-spam">🚫 SPAM DETECTED</div>
                        <div class="result-message">
                            This email appears to be <strong>SPAM</strong>. It contains patterns and characteristics 
                            commonly found in spam messages. Please be cautious with this content.
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:  # Ham (Legitimate)
                    st.markdown("""
                    <div class="result-ham">
                        <div class="result-title-ham">✅ LEGITIMATE EMAIL</div>
                        <div class="result-message">
                            This email appears to be <strong>LEGITIMATE</strong>. No spam indicators detected. 
                            The content seems safe and genuine.
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"❌ Error during prediction: {str(e)}")

# Footer
st.markdown("""
<div class="footer">
    Developed by <span class="developer">Shaban Hussain</span>
</div>
""", unsafe_allow_html=True)