import pandas as pd
import json
from dotenv import load_dotenv
from openai import OpenAI
from tkinter import Tk
from tkinter.filedialog import askopenfilename

# ---------------------------
# Load API Key
# ---------------------------
load_dotenv()
client = OpenAI(api_key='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')  # Make sure OPENAI_API_KEY is in your .env file

# ---------------------------
# LLM Functions
# ---------------------------

def llm_analyze_record(record, record_type="record"):
    system_prompt = """
You are an enterprise-grade Data Quality Auditor.
You MUST respond ONLY with valid JSON.
Do NOT add explanations or markdown.
"""

    user_prompt = f"""
Analyze the following {record_type} for:
- Missing values
- Invalid email/phone formats
- Inconsistent naming
- Possible duplicates
- Data standardization issues

Return a JSON ARRAY.
Each object must have:
field, issue, suggested_fix, confidence (0 to 1)

Record:
{json.dumps(record)}
"""
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0
        )
        content = response.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        return [{
            "field": "N/A",
            "issue": f"LLM Error: {str(e)}",
            "suggested_fix": None,
            "confidence": 0
        }]

def llm_calculate_quality_score(issues, total_records):
    prompt = f"Total records: {total_records}\nIssues found: {len(issues)}\nReturn a SINGLE integer quality score (0–100)."
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )
        return int(response.choices[0].message.content.strip())
    except:
        return max(0, 100 - len(issues) * 3)

# ---------------------------
# Copilot Class
# ---------------------------

class LLMCopilot:
    def __init__(self, df):
        self.df = df
        self.issues = []

    def analyze_dataframe(self):
        for idx, row in self.df.iterrows():
            record = row.to_dict()
            record_issues = llm_analyze_record(record)

            for issue in record_issues:
                issue["record_index"] = int(idx)
                self.issues.append(issue)

    def run(self):
        self.analyze_dataframe()
        score = llm_calculate_quality_score(self.issues, len(self.df))
        return {
            "total_issues": len(self.issues),
            "quality_score": score,
            "issues": self.issues
        }

# ---------------------------
# Terminal Chatbot
# ---------------------------

def chatbot(report):
    print("\n🤖 LLM Data Quality Copilot")
    print("Ask about: total issues | quality score | top issues | exit\n")

    while True:
        q = input("You: ").lower().strip()
        if q in ["exit", "quit"]:
            print("Bot: Goodbye 👋")
            break
        elif "total" in q:
            print(f"Bot: Found {report['total_issues']} issues.")
        elif "score" in q:
            print(f"Bot: Quality score is {report['quality_score']} / 100.")
        elif "issues" in q:
            for i, issue in enumerate(report["issues"][:5], 1):
                print(
                    f"{i}. Field: {issue['field']} | "
                    f"Issue: {issue['issue']} | "
                    f"Fix: {issue['suggested_fix']} | "
                    f"Confidence: {issue['confidence']}"
                )
        else:
            print("Bot: Try asking about total issues, quality score, or top issues.")

# ---------------------------
# Main
# ---------------------------

if __name__ == "__main__":
    # Open file dialog to select CSV
    Tk().withdraw()  # Hide root window
    file_path = askopenfilename(title="Select CSV file", filetypes=[("CSV Files", "*.csv")])
    if not file_path:
        print("No file selected. Exiting.")
        exit()

    df = pd.read_csv(file_path)
    copilot = LLMCopilot(df)
    report = copilot.run()

    print("\n📊 LLM COPILOT REPORT")
    print("--------------------")
    print("Total Issues:", report["total_issues"])
    print("Quality Score:", report["quality_score"])

    chatbot(report)