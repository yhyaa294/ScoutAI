# /backend/app/services/ai_service.py
from langchain_google_genai import ChatGoogleGenerativeAI
from backend.app.core.config import settings

# Initialize the Gemini model using the API key from settings
# gemini-1.5-flash is cost-effective and fast for high-volume tasks
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=settings.GOOGLE_API_KEY,
    temperature=0,
    convert_system_message_to_human=True
)

async def generate_extraction(text_content: str, user_instruction: str) -> str:
    """
    Sends text content and instructions to Gemini and returns the raw response string.
    
    Args:
        text_content (str): The scraped text to analyze.
        user_instruction (str): Specific instructions on what to extract.
        
    Returns:
        str: The AI model's response (typically a string representation of the extracted data).
    """
    messages = [
        ("system", "You are a precise data extraction assistant. Extract data exactly as requested."),
        ("human", f"Content:\n{text_content}\n\nInstruction: {user_instruction}")
    ]
    
    # Invoke the model asynchronously
    response = await llm.ainvoke(messages)
    
    return response.content
