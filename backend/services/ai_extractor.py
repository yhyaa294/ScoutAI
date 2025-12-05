import json
import os
from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv

load_dotenv()

async def extract_data(content_text: str, user_prompt: str) -> Dict[str, Any]:
    """
    Uses LangChain and Google Gemini to extract structured data from text content
    based on the user's prompt.
    """
    
    # Initialize the model
    # Ensure GOOGLE_API_KEY is set in environment variables
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        temperature=0,
        convert_system_message_to_human=True
    )
    
    # Define the system prompt
    system_prompt = "You are a data extraction assistant. Convert the provided unstructured text into structured JSON based on the user's request. Return ONLY valid JSON."
    
    # Create the prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Content:\n{content}\n\nExtraction Request: {request}")
    ])
    
    # Create the parser
    parser = JsonOutputParser()
    
    # Chain the components
    chain = prompt | llm | parser
    
    try:
        # Invoke the chain
        # Truncate content if it's too long (rough protection against token limits)
        # Gemini 1.5 Flash has a large context window (1M tokens), but good practice to limit reasonable chunks
        truncated_content = content_text[:500000] 
        
        result = await chain.ainvoke({
            "content": truncated_content,
            "request": user_prompt
        })
        
        return result
        
    except Exception as e:
        print(f"Error during AI extraction: {e}")
        return {"error": str(e), "status": "extraction_failed"}
