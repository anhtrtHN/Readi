import streamlit as st
import os
from dotenv import load_dotenv

from src.text_extractor import extract_text_from_file
from src.ai_services import analyze_document, configure_genai
from src.styles import get_custom_css

# Load environment variables
load_dotenv()

# Page Config
st.set_page_config(
    page_title="DeepSum AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed" # Start collapsed for maximum clean look
)

# Inject Custom CSS
st.markdown(get_custom_css(), unsafe_allow_html=True)

def main():
    # --- SIDEBAR (Settings only) ---
    with st.sidebar:
        st.title("⚙️ Cài đặt")
        
        # API Key (Hidden by expander if it exists, or prominent if missing)
        env_api_key = os.getenv("GOOGLE_API_KEY")
        if not env_api_key:
            api_key = st.text_input("🔑 Nhập API Key", type="password", help="lấy tại aistudio.google.com")
            if api_key:
                os.environ["GOOGLE_API_KEY"] = api_key
        else:
            with st.expander("🔑 API Key"):
                st.info("Đã cấu hình từ hệ thống.")
                new_key = st.text_input("Thay đổi Key", type="password")
                if new_key:
                    os.environ["GOOGLE_API_KEY"] = new_key

        st.subheader("Tùy chọn phân tích")
        summary_length = st.radio(
            "Độ chi tiết:",
            ["Ngắn gọn (Overview)", "Tiêu chuẩn (Standard)", "Chuyên sâu (Deep Dive)"],
            index=1,
            help="Chọn 'Chuyên sâu' cho sách hoặc tài liệu nghiên cứu."
        )
        
        st.divider()
        st.info("💡 DeepSum v2.0\n\nHỗ trợ: PDF, DOCX, EPUB, XLSX")

    # --- MAIN CONTENT ---
    
    # 1. Header
    st.markdown(
        """
        <div class='main-header'>
            <h1>DeepSum AI</h1>
            <p>Trợ lý phân tích & tóm tắt tài liệu thông minh</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 2. Centered Uploader
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        uploaded_file = st.file_uploader(
            "Tải tài liệu lên để bắt đầu", 
            type=['pdf', 'docx', 'doc', 'xlsx', 'xls', 'epub'],
            label_visibility="collapsed"
        )

    # 3. Action Area
    if uploaded_file:
        file_details = f"📄 **File:** {uploaded_file.name}  |  💾 **Size:** {uploaded_file.size / 1024:.1f} KB"
        
        # Center the button and info
        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            st.markdown(f"<div style='text-align: center; margin-bottom: 1rem; color: #5f6368;'>{file_details}</div>", unsafe_allow_html=True)
            analyze_btn = st.button("✨ Phân Tích Ngay")

        if analyze_btn:
            # Check API Key
            current_api_key = os.getenv("GOOGLE_API_KEY")
            if not current_api_key:
                st.toast("⚠️ Vui lòng nhập API Key trong phần Cài đặt (Sidebar)!", icon="⚠️")
                st.error("⚠️ Vui lòng nhập API Key trong phần Cài đặt (Sidebar)!") # Add error for visibility
            else:
                configure_genai(current_api_key)
                
                # --- PROCESSING ---
                with st.status("🤖 AI đang làm việc...", expanded=True) as status:
                    st.write("📖 Đang đọc & trích xuất dữ liệu...")
                    text_content = extract_text_from_file(uploaded_file)
                    
                    if text_content.startswith("Error"):
                        status.update(label="❌ Lỗi đọc file", state="error")
                        st.error(text_content)
                    else:
                        # Token Info
                        est_tokens = len(text_content) / 4
                        st.write(f"📊 Đang xử lý khoảng {int(est_tokens):,} tokens...")

                        st.write("🧠 Đang tổng hợp & viết báo cáo...")
                        
                        # AI Call
                        length_map = {
                            "Ngắn gọn (Overview)": "Ngắn gọn, súc tích",
                            "Tiêu chuẩn (Standard)": "Trung bình, đầy đủ ý chính",
                            "Chuyên sâu (Deep Dive)": "Rất chi tiết, phân tích sâu"
                        }
                        
                        summary_result = analyze_document(text_content, length_map[summary_length])
                        
                        if summary_result.startswith("Lỗi") or summary_result.startswith("⚠️") or summary_result.startswith("❌"):
                            status.update(label="❌ Có lỗi xảy ra", state="error")
                            st.error(summary_result)
                        else:
                            status.update(label="✅ Hoàn tất!", state="complete", expanded=False)
                            
                            # Store in session state
                            st.session_state['summary_result'] = summary_result
                            st.session_state['analyzed_file'] = uploaded_file.name
                            
                            # Clear stale PDF data
                            if 'pdf_data' in st.session_state:
                                del st.session_state['pdf_data']

        if not uploaded_file and 'summary_result' in st.session_state:
         pass
         
    # --- RESULT DISPLAY (Persistent) ---
    if 'summary_result' in st.session_state:
        st.markdown("<div class='result-card'>", unsafe_allow_html=True)
        st.markdown(st.session_state['summary_result'])
        st.markdown("</div>", unsafe_allow_html=True)
        
        # PDF Generation Logic
        from src.pdf_generator import ISOReportGenerator
        import tempfile
        
        st.markdown("<br>", unsafe_allow_html=True)
        col_dl1, col_dl2 = st.columns(2)
        
        # TXT Download
        with col_dl1:
            st.download_button(
                "📥 Tải về (TXT)",
                st.session_state['summary_result'],
                file_name=f"DeepSum_{st.session_state.get('analyzed_file', 'result')}.txt",
                use_container_width=True
            )
            
        # PDF Download
        with col_dl2:
            # Generate PDF only when clicked effectively requires handling it inside button or caching.
            # Since streamlig download button needs data upfront, we generate to a temp buffer.
            # To optimize: store PDF binary in session_state too?
            
            if 'pdf_data' not in st.session_state:
                with st.spinner("Đang tạo PDF chuẩn ISO..."):
                    try:
                        pdf_gen = ISOReportGenerator()
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_pdf:
                            pdf_gen.generate_pdf(st.session_state['summary_result'], tmp_pdf.name)
                            tmp_pdf_path = tmp_pdf.name
                        
                        with open(tmp_pdf_path, "rb") as f:
                            pdf_bytes = f.read()
                        
                        st.session_state['pdf_data'] = pdf_bytes
                        # Cleanup
                        os.remove(tmp_pdf_path)
                    except Exception as e:
                        st.error(f"Lỗi tạo PDF: {e}")
            
            if 'pdf_data' in st.session_state:   
                st.download_button(
                    "📄 Tải về (PDF ISO)",
                    st.session_state['pdf_data'],
                    file_name=f"DeepSum_Report_{st.session_state.get('analyzed_file', 'doc')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
    
    # Handle state clearance on new upload
    # We must reset 'pdf_data' if a new analysis happens.
    # We can do this in the Analyze button click block.

    else:
        # Empty Start State - Tips
        st.markdown(
            """
            <div style='text-align: center; margin-top: 3rem; color: #9aa0a6;'>
                <i>Hỗ trợ mọi định dạng phổ biến. Không lưu trữ dữ liệu của bạn.</i>
            </div>
            """, 
            unsafe_allow_html=True
        )

if __name__ == "__main__":
    main()
