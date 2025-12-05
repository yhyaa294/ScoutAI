# /backend/app/routers/scrape.py
from fastapi import APIRouter, HTTPException
from backend.app.schemas import ScrapeRequest, ScrapeResponse
from backend.app.services.scraper import fetch_page_content, ScraperError
from backend.app.services.ai_service import generate_extraction
import json

router = APIRouter()

@router.post("/scrape", response_model=ScrapeResponse)
async def scrape_endpoint(request: ScrapeRequest):
    """
    Scrapes a URL and uses AI to extract structured data based on instructions.
    """
    try:
        # Step A: Scrape the content
        # Convert HttpUrl to string for the scraper
        url_str = str(request.url)
        scraped_text = await fetch_page_content(url_str)
        
        # Step B & C: Generate AI extraction
        # Note: We pass the raw instruction directly. The prompt engineering 
        # happens inside ai_service.generate_extraction or can be refined here.
        
        # Truncate text if it's extremely long to avoid hitting limits (Gemini 1.5 Flash is generous though)
        # A safe limit might be 100k chars for now, but Gemini Flash handles 1M tokens.
        # Let's just pass it all for now.
        
        ai_response_text = await generate_extraction(scraped_text, request.instruction)
        
        # Attempt to parse the AI response as JSON
        # The AI might return markdown code blocks like ```json ... ```, we need to clean that.
        cleaned_json_str = ai_response_text.replace("```json", "").replace("```", "").strip()
        
        try:
            parsed_data = json.loads(cleaned_json_str)
            return ScrapeResponse(status="success", data=parsed_data)
        except json.JSONDecodeError:
            # If valid JSON wasn't returned, return the raw text but mark as partial success/warning
            return ScrapeResponse(
                status="warning", 
                raw_ai_response=cleaned_json_str,
                error="AI response was not valid JSON. Raw response returned."
            )

    except ScraperError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Log the actual error in a real app
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
