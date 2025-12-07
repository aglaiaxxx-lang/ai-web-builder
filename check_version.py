import google.generativeai as genai
import os
import sys

print(f"Python executable: {sys.executable}")
try:
    print(f"google-generativeai version: {genai.__version__}")
except AttributeError:
    print("google-generativeai version: <unknown (old)>")

api_key = os.getenv("GEMINI_API_KEY") # Attempt to get from env, but user puts it in sidebar usually.
# Since I can't easily get the user's API key from the CLI without asking, 
# I will just check the version for now. 
# Listing models requires an API key. 
# I will ask the user to input the key in the script if not found, 
# but for automation I'll hardcode a dummy or check if I can just rely on version mainly.

# Wait, if I can't list models without a key, the version check is the most important part.
# If version is < 0.7.0, that's the problem.
