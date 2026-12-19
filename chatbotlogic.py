from dotenv import load_dotenv
import os
import cohere
import time


COHERE_API_KEY =  "IMPORT YOUR OWN API KEY"

if not COHERE_API_KEY:
    raise ValueError("COHERE_API_KEY environment variable not set")
co = cohere.Client(COHERE_API_KEY)

def get_bot_response(user_input, max_retries=3):
    """Get a response from Cohere for the ADHD Assistant."""
    system_prompt = (
        "You are a helpful ADHD assistant. Provide concise advice, "
        "reminders, and support for users with ADHD. Keep responses brief and actionable."
    )
    
    full_prompt = f"{system_prompt}\nUser: {user_input}\nAssistant:"

    for attempt in range(max_retries):
        try:
            response = co.generate(
                model="command",  
                prompt=full_prompt,
                min_tokens=100,  
                temperature=0.7, 
            )
            
            return response.generations[0].text.strip()

        except cohere.CohereAPIError as e:
            if e.status_code == 429:  
                wait_time = 2 ** attempt  
                print(f"[Retry {attempt + 1}] Rate limit hit (429). Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                continue
            else:
                return f"Sorry, a Cohere API error occurred. (Error: {e.message})"

        except Exception as e:
            print(f"Unexpected error: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                return f"Sorry, something went wrong. (Error: {type(e).__name__})"

    return "Sorry, I couldn't process your request after several retries. Please try again later."
