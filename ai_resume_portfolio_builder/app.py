from flask import Flask, render_template, request, session, make_response
import openai
import os
from dotenv import load_dotenv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO


# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = "supersecretkey"

openai.api_key = os.getenv("OPENAI_API_KEY")

# ================== ATS SCORE FUNCTION ==================
def ats_score(resume_text, role):
    keywords = {
        "software": ["python", "java", "sql", "api", "flask", "git"],
        "data": ["python", "pandas", "numpy", "ml", "sql", "statistics"]
    }

    score = 0
    role = role.lower()

    for key, words in keywords.items():
        if key in role:
            for w in words:
                if w in resume_text.lower():
                    score += 10

    return min(score, 100)

# ================== HOME ==================
@app.route("/")
def index():
    return render_template("index.html")

# ================== RESUME GENERATOR ==================
@app.route("/generate_resume", methods=["POST"])
def generate_resume():
    name = request.form["name"]
    email = request.form["email"]
    education = request.form["education"]
    skills = request.form["skills"]
    projects = request.form["projects"]
    experience = request.form["experience"]
    role = request.form["role"]
    template = request.form["template"]

    prompt = f"""
    Create a professional ATS-friendly resume.

    Name: {name}
    Email: {email}
    Education: {education}
    Skills: {skills}
    Projects: {projects}
    Experience: {experience}
    Job Role: {role}

    Use headings and bullet points.
    """

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )

    resume_text = response.choices[0].message.content

    score = ats_score(resume_text, role)

    session["resume"] = resume_text
    session["template"] = template

    return render_template(
        "resume_view.html",
        resume=resume_text,
        ats=score,
        template=template
    )

# ================== PDF DOWNLOAD ==================
@app.route("/download_pdf")
def download_pdf():
    resume = session.get("resume")

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    text = pdf.beginText(40, 800)
    text.setFont("Helvetica", 10)

    for line in resume.split("\n"):
        text.textLine(line)

    pdf.drawText(text)
    pdf.showPage()
    pdf.save()

    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = "attachment; filename=resume.pdf"
    return response


# ================== COVER LETTER ==================
@app.route("/generate_cover_letter", methods=["POST"])
def generate_cover_letter():
    name = request.form["name"]
    company = request.form["company"]
    role = request.form["role"]
    skills = request.form["skills"]

    prompt = f"""
    Write a professional cover letter.

    Name: {name}
    Company: {company}
    Job Role: {role}
    Skills: {skills}
    """

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )

    letter = response.choices[0].message.content
    return render_template("cover_letter.html", letter=letter)

# ================== PORTFOLIO ==================
@app.route("/generate_portfolio", methods=["POST"])
def generate_portfolio():
    name = request.form["name"]
    about = request.form["about"]
    skills = request.form["skills"]
    projects = request.form["projects"]
    contact = request.form["contact"]

    prompt = f"""
    Create portfolio content with sections:
    About Me, Skills, Projects, Contact.

    Name: {name}
    About: {about}
    Skills: {skills}
    Projects: {projects}
    Contact: {contact}
    """

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )

    portfolio = response.choices[0].message.content
    return render_template("portfolio.html", portfolio=portfolio)

if __name__ == "__main__":
    app.run(debug=True)
