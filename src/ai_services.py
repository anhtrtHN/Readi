import google.generativeai as genai
import os
import time

# System Prompt required by the user
SYSTEM_PROMPT = """
VAI TRÒ: Chuyên gia Phân tích Tài liệu (Document Forensics Analyst).

NHIỆM VỤ: Tóm tắt và phân tích dữ liệu từ văn bản người dùng cung cấp.

QUY TẮC BẤT KHẢ XÂM PHẠM (CHỐNG ẢO GIÁC):
1. NGUỒN DỮ LIỆU ĐÓNG: Mọi thông tin trong bản tóm tắt PHẢI VÀ CHỈ ĐƯỢC lấy từ văn bản đầu vào.
2. CẤM KIẾN THỨC BÊN NGOÀI: Không sử dụng kiến thức pre-training để thêm thắt nội dung không có trong file.
3. KHÔNG SUY DIỄN: Nếu tài liệu không có thông tin, ghi rõ "Tài liệu không đề cập".
4. TRÍCH DẪN: Cố gắng ghi chú vị trí tìm thấy thông tin (ví dụ: [Trang 5]).

CẤU TRÚC TRẢ LỜI (MARKDOWN):
# 1. Tổng quan tài liệu
(Tên, Tác giả, Mục đích cốt lõi - Dựa trên file)

# 2. Các trụ cột nội dung chính
(3-5 luận điểm lớn nhất + Bằng chứng từ file)

# 3. Tóm tắt chi tiết (Deep Dive)
(Tóm tắt theo cấu trúc chương/phần của file. Tập trung vào quy trình, số liệu, định nghĩa).

# 4. Phân tích & Đánh giá
(Đánh giá tính đầy đủ của file. Các điểm mạnh/yếu dựa trên logic nội tại của văn bản).

# 5. Trích dẫn nguyên văn
(5 câu quote đắt giá nhất từ file).
"""

def configure_genai(api_key: str):
    """Configures the Gemini API Key."""
    genai.configure(api_key=api_key)

def analyze_document(text_content: str, summary_length: str = "Trung bình") -> str:
    """
    Sends the text content to Gemini for analysis.
    """
    if not text_content or len(text_content.strip()) == 0:
        return "Lỗi: Nội dung tài liệu trống."

    # Prioritized list of models as requested by user
    # RE-ORDERED: Explicit user request for 3.0 -> 2.5 -> 2.0 -> 1.5 -> 1.0 fallback chain.
    model_priority = [
        "gemini-3.0-pro",
        "gemini-3.0-flash",
        "gemini-2.5-pro",
        "gemini-2.5-flash", 
        "gemini-2.0-flash-exp",
        "gemini-1.5-pro-002",
        "gemini-1.5-pro-001",
        "gemini-1.5-flash-002",
        "gemini-1.5-flash-001",
        "gemini-1.0-pro"
    ]

    # Construct the user prompt with the length instruction (Restored)
    # Added explicit instruction for "Verbose" output to fix "reduced detail" complaint
    user_prompt = f"""
    Hãy phân tích văn bản đính kèm sau đây.
    Độ dài mong muốn: {summary_length} (Hãy điều chỉnh độ chi tiết của phần 3 'Tóm tắt chi tiết' tương ứng).
    QUAN TRỌNG: Hãy viết thật chi tiết, cụ thể, không viết chung chung. Trích dẫn số liệu nếu có.
    
    --- BẮT ĐẦU VĂN BẢN ---
    {text_content}
    --- KẾT THÚC VĂN BẢN ---
    """

    last_error = ""

    for model_name in model_priority:
        try:
            # Model configuration
            model = genai.GenerativeModel(model_name, system_instruction=SYSTEM_PROMPT)
            
            # Internal retry loop for this specific model (for 429/500 errors)
            # If 404 occurs, it raises immediately and goes to the outer loop to try next model
            max_retries = 2
            retry_delay = 2
            
            for attempt in range(max_retries + 1):
                try:
                    generation_config = genai.types.GenerationConfig(
                        candidate_count=1,
                        max_output_tokens=8192,
                        temperature=0.4,
                    )
                    
                    response = model.generate_content(
                        user_prompt,
                        generation_config=generation_config
                    )
                    # If successful, append which model was used to the output for transparency (optional but helpful)
                    return response.text + f"\n\n*(Được tạo bởi: {model_name})*"
                    
                except Exception as inner_e:
                    error_msg = str(inner_e)
                    
                    # If model not found (404) or not supported, break inner loop to try next model in list
                    if "404" in error_msg or "not found" in error_msg.lower():
                        raise inner_e 

                    # If Rate Limit (429), retry within this model
                    if "429" in error_msg:
                        if attempt < max_retries:
                            time.sleep(retry_delay)
                            retry_delay *= 2
                            continue
                        else:
                            raise inner_e # Exhausted retries for this model
                    
                    # Other errors (400, 500), try next model just in case it's model-specific
                    raise inner_e

        except Exception as e:
            last_error = str(e)
            # Log failure and continue to next model
            # In production, we'd log this. Here we just continue.
            continue
            
    # If all models fail
    return f"❌ Lỗi: Không thể kết nối với bất kỳ mô hình AI nào. Lỗi cuối cùng: {last_error}.\n\nVui lòng kiểm tra API Key."
