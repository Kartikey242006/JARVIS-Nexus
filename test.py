import os
import asyncio
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

async def diagnose_api_key():
    print(f"🔑 Key Detected: ...{os.getenv('GEMINI_API_KEY')[-5:] if os.getenv('GEMINI_API_KEY') else 'MISSING'}")
    
    # Testing models without the deprecated transport argument
    models_to_test = ["gemini-3.1-flash-lite", "gemini-3.5-flash", "gemma-4-31b-it"]
    
    for model_name in models_to_test:
        print(f"\n📡 Requesting payload from: {model_name}...")
        try:
            # Removed transport parameter to comply with the updated SDK
            llm = ChatGoogleGenerativeAI(model=model_name)
            response = await llm.ainvoke("Say the word SUCCESS")
            
            # Safe parsing regardless of whether content returns a string or a list
            raw_content = response.content
            if isinstance(raw_content, list):
                print(f"✅ {model_name} responded successfully (Returned list payload)!")
                print(f"📄 Raw Data: {raw_content}")
            else:
                print(f"✅ {model_name} responded successfully! String Output: {str(raw_content).strip()}")
                
        except Exception as e:
            print(f"❌ {model_name} connection failed block.")
            print(f"📄 Server Error Message: {e}")

if __name__ == "__main__":
    asyncio.run(diagnose_api_key())