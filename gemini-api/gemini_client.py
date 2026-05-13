import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError(".env 파일에 GEMINI_API_KEY가 설정되지 않았습니다.")

genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-1.5-flash")


def ask(prompt: str) -> str:
    response = model.generate_content(prompt)
    return response.text


if __name__ == "__main__":
    answer = ask("안녕하세요! 한 문장으로 자기소개 해줘.")
    print(answer)
