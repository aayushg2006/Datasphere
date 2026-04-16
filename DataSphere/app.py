import os
import pandas as pd
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
from data_processor import process_csv, preprocess_data, get_aggregates, get_statistics, apply_constraint

app = Flask(__name__)

# Configure upload folder and constraints
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max limit
ALLOWED_EXTENSIONS = {'csv'}

# Ensure the upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    # Ensure proper error handling if no file is uploaded
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in the request. Please upload a valid CSV.'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file. Please browse and select a CSV file.'}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        try:
            # Save the file to the uploads folder
            file.save(filepath)
            
            # Process the file using Pandas via data_processor.py
            result = process_csv(filepath)
            
            if result['status'] == 'success':
                return jsonify({
                    'message': 'File processed successfully',
                    'columns': result['columns'],
                    'data': result['data']
                }), 200
            else:
                return jsonify({'error': f"Failed to process CSV data: {result.get('message', 'Unknown error')}"}), 500
                
        except Exception as e:
            return jsonify({'error': f"Failed to save or process file: {str(e)}"}), 500
            
    else:
        return jsonify({'error': 'Invalid file format. Please upload a CSV file.'}), 400

def get_dataframe(filename):
    """Helper function to load a dataframe from uploads."""
    if not filename:
        return None, "Filename is required"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(filename))
    if not os.path.exists(filepath):
        return None, "File not found"
    try:
        return pd.read_csv(filepath), None
    except Exception as e:
        return None, str(e)

@app.route('/api/clean', methods=['POST'])
def api_clean():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid or missing JSON body"}), 400
    
    filename = data.get('filename')
    df, error = get_dataframe(filename)
    if error:
        return jsonify({"error": error}), 400
        
    try:
        df_clean = preprocess_data(df)
        
        # Save the cleaned file
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(filename))
        df_clean.to_csv(filepath, index=False)
        
        # Return new table data
        columns = df_clean.columns.tolist()
        data_preview = df_clean.head(10).to_dict(orient='records')
        
        return jsonify({
            "message": "Data cleaned successfully",
            "original_rows": len(df),
            "cleaned_rows": len(df_clean),
            "columns": columns,
            "data": data_preview
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/aggregate', methods=['POST'])
def api_aggregate():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid or missing JSON body"}), 400
        
    filename = data.get('filename')
    column_name = data.get('column_name')
    
    if not column_name:
        return jsonify({"error": "column_name is required"}), 400
        
    df, error = get_dataframe(filename)
    if error:
        return jsonify({"error": error}), 400
        
    result = get_aggregates(df, column_name)
    if "error" in result:
        return jsonify({"error": result["error"]}), 400
        
    return jsonify({"message": "Aggregates calculated", "data": result})

@app.route('/api/statistics', methods=['POST'])
def api_statistics():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid or missing JSON body"}), 400
        
    filename = data.get('filename')
    column_name = data.get('column_name')
    
    if not column_name:
        return jsonify({"error": "column_name is required"}), 400
        
    df, error = get_dataframe(filename)
    if error:
        return jsonify({"error": error}), 400
        
    result = get_statistics(df, column_name)
    if "error" in result:
        return jsonify({"error": result["error"]}), 400
        
    return jsonify({"message": "Statistics calculated", "data": result})

@app.route('/api/filter', methods=['POST'])
def api_filter():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid or missing JSON body"}), 400
        
    filename = data.get('filename')
    column_name = data.get('column_name')
    condition = data.get('condition')
    value = data.get('value')
    
    if not all([column_name, condition, value is not None]):
        return jsonify({"error": "column_name, condition, and value are required"}), 400
        
    df, error = get_dataframe(filename)
    if error:
        return jsonify({"error": error}), 400
        
    result = apply_constraint(df, column_name, condition, value)
    if result.get("error"):
        return jsonify({"error": result["error"]}), 400
        
    # Return the first 10 rows of the filtered df
    filtered_df = result["data"]
    columns = filtered_df.columns.tolist()
    preview = filtered_df.head(10).to_dict(orient='records')
    return jsonify({
        "message": "Data filtered successfully",
        "filtered_rows": len(filtered_df),
        "columns": columns,
        "data": preview
    })

@app.route('/download/<filename>', methods=['GET'])
def download_file(filename):
    safe_filename = secure_filename(filename)
    return send_from_directory(app.config['UPLOAD_FOLDER'], safe_filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
