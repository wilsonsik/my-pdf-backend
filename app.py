from flask import Flask, request, send_file
from flask_cors import CORS
from pdf2docx import Converter
from pdfminer.high_level import extract_text_to_fp
from pdfminer.layout import LAParams
from pdfminer.high_level import extract_text
import pdfplumber
import pandas as pd
import os
import uuid
import io

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return "PDF Engine (Word, Excel, HTML, Text) is Running!"

# 1. PDF TO WORD
@app.route('/convert-to-word', methods=['POST'])
def convert_word():
    pdf_path = None
    docx_path = None
    try:
        if 'file' not in request.files: return {"error": "No file"}, 400
        file = request.files['file']
        filename = str(uuid.uuid4())
        pdf_path = f"/tmp/{filename}.pdf"
        docx_path = f"/tmp/{filename}.docx"
        file.save(pdf_path)

        cv = Converter(pdf_path)
        cv.convert(docx_path, start=0, end=None)
        cv.close()

        return send_file(docx_path, as_attachment=True, download_name='converted.docx')
    except Exception as e:
        return {"error": str(e)}, 500
    finally:
        if pdf_path and os.path.exists(pdf_path): os.remove(pdf_path)
        if docx_path and os.path.exists(docx_path): os.remove(docx_path)

# 2. PDF TO EXCEL
@app.route('/convert-to-excel', methods=['POST'])
def convert_excel():
    pdf_path = None
    xlsx_path = None
    try:
        if 'file' not in request.files: return {"error": "No file"}, 400
        file = request.files['file']
        filename = str(uuid.uuid4())
        pdf_path = f"/tmp/{filename}.pdf"
        xlsx_path = f"/tmp/{filename}.xlsx"
        file.save(pdf_path)

        all_tables = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    df = pd.DataFrame(table)
                    all_tables.append(df)

        if not all_tables: return {"error": "No tables found"}, 400

        final_df = pd.concat(all_tables, ignore_index=True)
        final_df.to_excel(xlsx_path, index=False, header=False)

        return send_file(xlsx_path, as_attachment=True, download_name='converted.xlsx')
    except Exception as e:
        return {"error": str(e)}, 500
    finally:
        if pdf_path and os.path.exists(pdf_path): os.remove(pdf_path)
        if xlsx_path and os.path.exists(xlsx_path): os.remove(xlsx_path)

# 3. PDF TO HTML (New!)
@app.route('/convert-to-html', methods=['POST'])
def convert_html():
    try:
        if 'file' not in request.files: return {"error": "No file"}, 400
        file = request.files['file']
        
        output_string = io.BytesIO()
        # Extract HTML with layout analysis
        extract_text_to_fp(file.stream, output_string, laparams=LAParams(), output_type='html', codec=None)
        
        output_string.seek(0)
        return send_file(output_string, as_attachment=True, download_name='converted.html', mimetype='text/html')
    except Exception as e:
        return {"error": str(e)}, 500

# 4. PDF TO TEXT (New!)
@app.route('/convert-to-text', methods=['POST'])
def convert_text():
    try:
        if 'file' not in request.files: return {"error": "No file"}, 400
        file = request.files['file']
        
        # Extract raw text
        text = extract_text(file.stream)
        
        mem_file = io.BytesIO()
        mem_file.write(text.encode('utf-8'))
        mem_file.seek(0)
        
        return send_file(mem_file, as_attachment=True, download_name='converted.txt', mimetype='text/plain')
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)