import pandas as pd
import re
import os
from tkinter import Tk
from tkinter.filedialog import askopenfilename

# ---------------------------
# RULE-BASED VALIDATORS
# ---------------------------

def is_valid_email(email):
    if pd.isna(email):
        return False
    return re.match(r"[^@]+@[^@]+\.[^@]+", str(email)) is not None


def is_valid_phone(phone):
    digits = re.sub(r"\D", "", str(phone))
    return len(digits) == 10


def normalize_role(title):
    title = str(title).lower()
    if "engineer" in title:
        return "Engineering"
    if "sales" in title:
        return "Sales"
    if "marketing" in title:
        return "Marketing"
    if "hr" in title:
        return "HR"
    return "Other"


# ---------------------------
# DATA QUALITY COPILOT
# ---------------------------

class DataQualityCopilot:
    def __init__(self, df):
        self.df = df
        self.issues = []

    def analyze(self):
        seen_emails = set()

        for idx, row in self.df.iterrows():

            email = row.get("email", "")
            if not is_valid_email(email):
                self.issues.append({
                    "row": idx,
                    "field": "email",
                    "issue": "Invalid email format",
                    "suggested_fix": "Use valid email format",
                    "confidence": 95
                })

            if email in seen_emails:
                self.issues.append({
                    "row": idx,
                    "field": "email",
                    "issue": "Duplicate email",
                    "suggested_fix": "Remove duplicate record",
                    "confidence": 90
                })
            seen_emails.add(email)

            phone = row.get("phone", "")
            if not is_valid_phone(phone):
                self.issues.append({
                    "row": idx,
                    "field": "phone",
                    "issue": "Invalid phone number",
                    "suggested_fix": "Use 10-digit phone number",
                    "confidence": 92
                })

            expected_role = normalize_role(row.get("title", ""))
            if row.get("role_function") != expected_role:
                self.issues.append({
                    "row": idx,
                    "field": "role_function",
                    "issue": "Role not standardized",
                    "suggested_fix": expected_role,
                    "confidence": 85
                })

    def run(self):
        print("\n🤖 Copilot: Analyzing your data...\n")
        self.analyze()
        score = max(0, 100 - len(self.issues) * 5)

        return {
            "total_issues": len(self.issues),
            "quality_score": score,
            "issues": self.issues
        }


# ---------------------------
# FILE LOADER
# ---------------------------

def load_dataset(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".csv":
        return pd.read_csv(file_path)
    elif ext == ".json":
        return pd.read_json(file_path)
    elif ext in [".xlsx", ".xls"]:
        return pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format")


# ---------------------------
# MAIN – AI COPILOT FLOW
# ---------------------------

if __name__ == "__main__":
    print("\n🤖 AI Data Quality Copilot")
    print("Hello! I’m your AI-powered Data Quality Assistant.")
    print("I can analyze CSV, JSON, or Excel files from your computer.")
    print("\n👉 Please upload a dataset to begin.\n")

    Tk().withdraw()  # Hide root window

    file_path = askopenfilename(
        title="Upload Dataset",
        filetypes=[
            ("CSV files", "*.csv"),
            ("JSON files", "*.json"),
            ("Excel files", "*.xlsx *.xls")
        ]
    )

    if not file_path:
        print("🤖 Copilot: No file selected. Please restart and upload a dataset.")
        exit()

    try:
        print("📂 Copilot: File received successfully!")
        df = load_dataset(file_path)

        copilot = DataQualityCopilot(df)
        report = copilot.run()

        print("📊 Copilot: Data Quality Analysis Complete!\n")
        print("✅ Quality Score:", report["quality_score"])
        print("⚠️ Total Issues Found:", report["total_issues"])

        if report["total_issues"] > 0:
            print("\n🔎 Sample Issues:")
            for issue in report["issues"][:5]:
                print(
                    f"- Row {issue['row']} | {issue['field']} | "
                    f"{issue['issue']} → {issue['suggested_fix']}"
                )
        else:
            print("\n🎉 Copilot: Your dataset looks clean!")

    except Exception as e:
        print("🤖 Copilot Error:", str(e))
