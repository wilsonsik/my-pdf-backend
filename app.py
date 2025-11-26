from flask import Flask, request, send_file
from flask_cors import CORS
from pdf2docx import Converter
import os
import uuid

app = Flask(__name__)
# This allows your specific website to talk to this server
CORS(app)

@app.route('/')
def home():
    return "PDF Engine is Running!"

@app.route('/convert-to-word', methods=['POST'])
def convert_pdf():
    pdf_path = None
    docx_path = None

    try:
        if 'file' not in request.files:
            return {"error": "No file uploaded"}, 400

        file = request.files['file']

        # 1. Save the PDF temporarily
        filename = str(uuid.uuid4())
        pdf_path = f"/tmp/{filename}.pdf"
        docx_path = f"/tmp/{filename}.docx"

        file.save(pdf_path)

        # 2. Convert PDF to DOCX using AI
        cv = Converter(pdf_path)
        cv.convert(docx_path, start=0, end=None)
        cv.close()

        # 3. Send result back to user
        return send_file(docx_path, as_attachment=True, download_name='converted.docx')

    except Exception as e:
        return {"error": str(e)}, 500

    finally:
        # 4. Cleanup: Delete files to save space
        if pdf_path and os.path.exists(pdf_path):
            os.remove(pdf_path)
        if docx_path and os.path.exists(docx_path):
            os.remove(docx_path)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)