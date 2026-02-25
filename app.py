from flask import Flask, request, render_template_string
from rag import add_document, ask
import os

app = Flask(__name__)

HTML = """
<h2>Company Knowledge Assistant</h2>
<form method=post enctype=multipart/form-data>
Upload PDF: <input type=file name=file>
<input type=submit value=Upload>
</form>

<form method=post>
Ask question: <input name=question>
<input type=submit value=Ask>
</form>

<p>{{answer}}</p>
"""

@app.route("/", methods=["GET","POST"])
def home():
    answer = ""
    if "file" in request.files:
        f = request.files["file"]
        path = os.path.join("uploads", f.filename)
        f.save(path)
        add_document(path)

    if "question" in request.form:
        answer = ask(request.form["question"])

    return render_template_string(HTML, answer=answer)

app.run(debug=True)