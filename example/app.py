from flask import Flask, render_template, request
import os
from utils.pdf_reader import extract_text_from_pdf
import openai
from dotenv import load_dotenv
from openai import OpenAIError

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    answer = ""
    error = ""
    if request.method == "POST":
        pdf_file = request.files.get("pdf_file")
        question = request.form.get("question")
        if pdf_file and question:
            if not openai.api_key:
                error = "OpenAI API key is not set. Please set the OPENAI_API_KEY environment variable."
            else:
                try:
                    file_path = os.path.join(UPLOAD_FOLDER, pdf_file.filename)
                    pdf_file.save(file_path)
                    pdf_text = extract_text_from_pdf(file_path)
                    if not pdf_text.strip():
                        error = "No text could be extracted from the PDF."
                    else:
                        answer = get_answer_from_pdf(pdf_text, question)
                except OpenAIError as oe:
                    error = f"OpenAI API error: {str(oe)}"
                except Exception as e:
                    error = f"An error occurred: {str(e)}"
    return render_template("index.html", answer=answer, error=error)

def get_answer_from_pdf(pdf_text, question):
    prompt = f"Use the following PDF content to answer the question.\n\nPDF Content:\n{pdf_text}\n\nQuestion: {question}\nAnswer:"
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )
    return response.choices[0].message.content.strip()

if __name__ == "__main__":
    app.run(debug=True)