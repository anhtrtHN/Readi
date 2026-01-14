def get_custom_css():
    return """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

        /* FORCE LIGHT THEME BASE */
        .stApp {
            font-family: 'Inter', sans-serif;
            background-color: #f8f9fa !important;
            color: #212529 !important;
        }

        /* Override general text colors to ensure visibility */
        p, div, span, label, h1, h2, h3, h4, h5, h6, li {
            color: #212529 !important;
        }

        /* Remove top padding */
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
        }

        /* Header Styling */
        .main-header {
            text-align: center;
            margin-bottom: 3rem;
        }
        
        .main-header h1 {
            font-size: 3rem;
            font-weight: 800;
            background: -webkit-linear-gradient(45deg, #1A73E8, #8E24AA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
            /* Reset color for fallback if gradient fails */
            color: #1A73E8 !important;
        }
        
        .main-header p {
            font-size: 1.2rem;
            color: #5f6368 !important;
            font-weight: 400;
        }

        /* File Uploader Customization */
        [data-testid='stFileUploader'] {
            border: 2px dashed #dadce0;
            border-radius: 12px;
            padding: 2rem;
            transition: all 0.2s ease;
            background-color: white !important;
        }
        [data-testid='stFileUploader']:hover {
            border-color: #1A73E8;
            background-color: #f1f8ff !important;
        }
        section[data-testid="stFileUploader"] > div > small {
            font-size: 0.9rem;
            color: #5f6368 !important;
        }
        
        /* Force uploader internal text to be visible */
        [data-testid="stMarkdownContainer"] p {
             color: #212529 !important;
        }

        /* Generate Button */
        .stButton button {
            background-color: #1A73E8 !important;
            color: white !important;
            border-radius: 24px !important;
            padding: 0.75rem 2.5rem !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
            box-shadow: 0 4px 6px rgba(26, 115, 232, 0.2);
            border: none;
            width: 100%;
        }
        .stButton button:hover {
            box-shadow: 0 6px 8px rgba(26, 115, 232, 0.3);
            transform: translateY(-1px);
             color: white !important;
        }
        .stButton button p {
             color: white !important;
        }

        /* Result container */
        .result-card {
            background: white !important;
            border-radius: 16px;
            padding: 2.5rem;
            box-shadow: 0 4px 20px rgba(0,0,0,0.05);
            margin-top: 2rem;
            color: #212529 !important;
        }
        
        .result-card p, .result-card div {
            color: #212529 !important;
        }
        
        /* Markdown Headers in Result */
        .result-card h1 { 
            color: #1A73E8 !important; 
            font-size: 1.8rem; 
            border-bottom: 1px solid #eee;
            padding-bottom: 0.5rem;
            margin-top: 2rem;
        }
        .result-card h2 { 
            color: #202124 !important; 
            font-size: 1.4rem; 
            margin-top: 1.5rem; 
        }
        
        /* Sidebar Polish */
        [data-testid="stSidebar"] {
            background-color: white !important;
            border-right: 1px solid #eee;
        }
        
        /* Sidebar text override */
        [data-testid="stSidebar"] p, [data-testid="stSidebar"] label {
            color: #212529 !important;
        }
        
        /* Status Elements */
        .stStatus {
            background-color: white !important;
            border: 1px solid #eee;
            border-radius: 12px;
            padding: 1rem;
        }
        
        /* Toast/Error colors */
        .stToast {
            background-color: white !important;
            color: black !important;
        }

        /* HIDE DEPLOY BUTTON ONLY - AGGRESSIVE */
        .stDeployButton, 
        [data-testid="stDeployButton"],
        button[kind="header"] {
            display: none !important;
            visibility: hidden !important;
        }
    </style>
    """
