import os
import json
import asyncio
import requests
from pydantic import BaseModel, Field
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, LLMConfig, BrowserConfig, CacheMode
from crawl4ai import LLMExtractionStrategy
from typing import Dict

class OpenAIModelFee(BaseModel):
    hotel_name: str = Field(..., description="Name of the Property")
    total_price: str = Field(..., description="Total Price of the Property")
    tax: str = Field(..., description="Tax of the Property")
    

async def extract_structured_data_using_llm(
    provider: str, api_token: str = None, extra_headers: Dict[str, str] = None, model: str = None, extra_args: dict = None
):
    print(f"\n--- Extracting Structured Data with {provider} ---")

    if api_token is None and provider != "ollama/mistral":
        print(f"API token is required for {provider}. Skipping this example.")
        return

    browser_config = BrowserConfig(headless=False)

    # Use provided extra_args or set defaults
    if extra_args is None:
        extra_args = {"temperature": 0, "top_p": 0.9, "max_tokens": 2000}
    if extra_headers:
        extra_args["extra_headers"] = extra_headers
    

    llm_config = LLMConfig(provider=provider, api_token=api_token)

    crawler_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        word_count_threshold=1,
        page_timeout=80000,
        extraction_strategy=LLMExtractionStrategy(
            llm_config=llm_config,
            schema=OpenAIModelFee.model_json_schema(),
            extraction_type="schema",
            instruction="""From the crawled content, extract all mentioned model names along with their fees for input and output tokens. 
            Do not miss any models in the entire content.""",
            extra_args=extra_args,
        ),
    )

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url="https://www.makemytrip.com/hotels/hotel-listing/?checkin=09162025&city=CTXVH&checkout=09172025&roomStayQualifier=2e0e&locusId=CTXVH&country=IN&locusType=city&searchText=Kannur&regionNearByExp=3&rsc=1e2e0e", config=crawler_config
        )
        # Print extracted content or detailed error
        if hasattr(result, 'extracted_content') and result.extracted_content:
            print("extracted_content:")
            print(result.extracted_content)
        else:
            print("[ERROR] No extracted content. Full result:")
            print(result)

if __name__ == "__main__":
    # # Azure OpenAI integration (DISABLED)
    # endpoint = "https://hackathon-openui-test.openai.azure.com/"
    # deployment = "gpt-4o"
    # model_name = "gpt-4o"
    # api_version = "2024-12-01-preview"
    # api_key = ""  # Removed hardcoded key for security
    api_key = os.getenv("AZURE_API_KEY")  # Set your Azure API key in your environment
    # # Test Azure OpenAI integration with a simple prompt
    # chat_url = f"{endpoint}openai/deployments/{deployment}/chat/completions?api-version={api_version}"
    # headers = {
    #     "Content-Type": "application/json",
    #     "Authorization": f"Bearer {api_key}"
    # }
    # payload = {
    #     "messages": [
    #         {"role": "user", "content": "What is the capital of France?"}
    #     ],
    #     "max_tokens": 50,
    #     "temperature": 0.7,
    #     "top_p": 1,
    #     "model": deployment
    # }
    # print("\n--- Testing Azure OpenAI Integration ---")
    # try:
    #     resp = requests.post(chat_url, headers=headers, json=payload)
    #     resp_json = resp.json()
    #     # Print only the answer content if available
    #     if (
    #         isinstance(resp_json, dict)
    #         and "choices" in resp_json
    #         and len(resp_json["choices"]) > 0
    #         and "message" in resp_json["choices"][0]
    #         and "content" in resp_json["choices"][0]["message"]
    #     ):
    #         print("Azure OpenAI answer:", resp_json["choices"][0]["message"]["content"])
    #     else:
    #         print("Azure OpenAI test response:", resp_json)
    # except Exception as e:
    #     print("[ERROR] Azure OpenAI test failed:", e)
    # # Prepare extra_args for crawl4ai Azure integration
    # azure_extra_args = {
    #     "api_base": endpoint,
    #     "api_version": api_version,
    #     "deployment": deployment,
    #     "temperature": 0,
    #     "top_p": 0.9,
    #     "max_tokens": 2000
    # }
    # asyncio.run(
    #     extract_structured_data_using_llm(
    #         provider="azure-openai",
    #         api_token=api_key,
    #         extra_headers=None,
    #         model=model_name,
    #         extra_args=azure_extra_args
    #     )
    # )

    # Run with Ollama and mistral (ENABLED)
    asyncio.run(
        extract_structured_data_using_llm(
            provider="ollama/mistral"
        )
    )
