# 🎯 AI Resume Analyzer & ATS Score Checker

**AI Resume Analyzer & ATS Score Checker** is a full-stack, cloud-deployed web application built with **Python, Flask, pypdf, and the Google Gemini API**. It parses uploaded PDF resumes, evaluates them against target job descriptions using structured JSON schemas, and delivers real-time ATS match scores, matched skills, missing keywords, and actionable optimization tips.

🔗 **Live Demo:** [https://ai-ats-resume-analyzer-y1ez.onrender.com](https://ai-ats-resume-analyzer-y1ez.onrender.com)

---

## ✨ Key Features
* **Automated PDF Text Extraction:** Extracts clean text from multi-page PDF resumes using `pypdf`.
* **AI-Powered ATS Evaluation:** Compares resume content against any Job Description (JD) using Google Gemini (`google-genai` SDK) with strict JSON schema output.
* **Actionable Recruiter Insights:** Displays an overall **ATS Match Score (0–100%)**, **Matched Skills**, **Missing Keywords**, and tailored **Resume Improvement Tips**.
* **Fast Multi-Model Failover:** Automatically switches across active Gemini models (`gemini-3-flash-preview`, `gemini-3.1-pro-preview`) for reliable, low-latency responses.
* **Responsive Dark-Mode Dashboard:** Clean, modern UI built with Bootstrap 5 and asynchronous JavaScript (`Fetch API`).

---

## 🛠️ Tech Stack
* **Backend:** Python 3, Flask, Gunicorn
* **AI & Document Parsing:** Google Gemini API (`google-genai`), `pypdf`
* **Frontend:** HTML5, CSS3, Bootstrap 5, Vanilla JavaScript (Fetch API)
* **Deployment:** Render Cloud

---

## 🚀 Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/yathirai/ai-ats-resume-analyzer.git](https://github.com/yathirai/ai-ats-resume-analyzer.git)
   cd ai-ats-resume-analyzer
