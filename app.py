from flask import Flask, render_template, request, jsonify, session
from src.core.ai_matcher import AIMatcher
from config import init_upload_folder, allowed_file, secure_filename
import os
import json

app = Flask(__name__)
app.secret_key = 'employee_hunter_secret_key_2024'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

matcher = AIMatcher()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_cv():
    if request.method == 'POST':
        if 'cv_file' not in request.files:
            return "No file uploaded", 400
        
        file = request.files['cv_file']
        candidate_name = request.form.get('name', 'Unknown Candidate')
        
        if file.filename == '':
            return "No file selected", 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            try:
                result = matcher.process_and_store_cv(file_path, candidate_name)
                
                if 'error' in result:
                    return f"Error: {result['error']}", 500
                
                return f"""
                <div style="text-align: center; padding: 50px;">
                    <h2 style="color: green;">✅ CV Uploaded Successfully!</h2>
                    <p><strong>Candidate:</strong> {candidate_name}</p>
                    <p><strong>Skills Found:</strong> {', '.join(result['skills']) if result['skills'] else 'Skills detected from CV'}</p>
                    <p><strong>Text Processed:</strong> {result['text_length']} characters</p>
                    <a href="/upload" style="color: #667eea; margin-right: 20px;">Upload Another CV</a>
                    <a href="/" style="color: #667eea;">Back to Home</a>
                </div>
                """
            except Exception as e:
                return f"Error processing CV: {str(e)}", 500
        
        return "Invalid file type", 400
    
    return render_template('upload.html')

@app.route('/search', methods=['GET', 'POST'])
def search_cvs():
    if request.method == 'POST':
        job_description = request.form.get('job_description', '').strip()
        if not job_description:
            return "Please enter job description", 400
        try:
            results = matcher.find_matching_cvs(job_description)
            # Store only matched CV ids and scores in session
            result_ids = results.get('ids', [[]])[0] if results.get('ids') else []
            distances = results.get('distances', [[]])[0] if results.get('distances') else []
            session['last_results'] = {
                'result_ids': result_ids,
                'distances': distances,
                'query': job_description
            }
            return render_template('results.html', results=results, query=job_description)
        except Exception as e:
            return f"Error searching CVs: {str(e)}", 500
    return render_template('index.html')

@app.route('/candidate_profile')
def candidate_profile():
    try:
        candidate_index = request.args.get('index', type=int)
        if candidate_index is None:
            return "Candidate index not provided", 400
        last = session.get('last_results', {})
        result_ids = last.get('result_ids', [])
        distances = last.get('distances', [])
        print(f"[DEBUG] candidate_index={candidate_index}, session_keys={list(last.keys()) if isinstance(last, dict) else last}")
        print(f"[DEBUG] result_ids={result_ids}, distances={distances}")
        if not result_ids:
            return "No candidate result ids in session. Please run a search first.", 400
        if candidate_index < 0 or candidate_index >= len(result_ids):
            return "Invalid candidate index", 400
        # Get the CV id for this candidate and fetch its metadata directly from DB
        cv_id = result_ids[candidate_index]
        print(f"[DEBUG] resolving cv_id: {cv_id}")
        cv_data = matcher.db.get_cv_by_id(cv_id)
        print(f"[DEBUG] cv_data received keys: {list(cv_data.keys()) if isinstance(cv_data, dict) else type(cv_data)}")
        if not cv_data or not cv_data.get('metadatas') or not cv_data['metadatas'][0]:
            return "Candidate data not found in database", 400
        # Chromadb returns a flat list of metadata dicts for get(ids=[...])
        metadata = cv_data['metadatas'][0]
        candidate_details = {
            'name': metadata.get('candidate_name', 'Unknown Candidate'),
            'email': metadata.get('email', 'Email in CV'),
            'phone': metadata.get('phone', 'Phone in CV'),
            'address': metadata.get('address', 'Address in CV'),
            'location': metadata.get('location', 'Location in CV'),
            'current_role': metadata.get('current_role', 'Professional Role'),
            'experience': metadata.get('experience', 'Experience in CV'),
            'current_company': metadata.get('current_company', 'Company in CV'),
            'education': metadata.get('education', 'Education details in CV'),
            'summary': metadata.get('summary', 'Professional with technical expertise'),
            'programming_languages': metadata.get('programming_languages', ''),
            'frameworks': metadata.get('frameworks', ''),
            'databases': metadata.get('databases', ''),
            'cloud_platforms': metadata.get('cloud_platforms', '')
        }
        skills = metadata.get('skills', '').split(', ') if metadata.get('skills') else []
        raw_text = metadata.get('raw_text', 'CV content preview not available')
        match_score = 85
        if distances and candidate_index < len(distances):
            try:
                match_score = int(distances[candidate_index])
            except Exception:
                pass
        return render_template(
            'candidate_profile.html',
            candidate_details=candidate_details,
            skills=skills,
            raw_text=raw_text,
            match_score=match_score
        )
    except Exception as e:
        return f"Error loading profile: {str(e)}", 500

@app.route('/api/analyze_cv', methods=['POST'])
def api_analyze_cv():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            result = matcher.process_and_store_cv(file_path, "API Candidate")
            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400

# Debug routes for database management
@app.route('/debug/database')
def debug_database():
    """Debug route to see database contents"""
    try:
        all_cvs = matcher.db.get_all_cvs()
        cv_count = matcher.db.get_cv_count()
        
        debug_info = {
            'total_cvs': cv_count,
            'cv_ids': all_cvs.get('ids', []),
            'candidate_names': [meta.get('candidate_name', 'Unknown') for meta in all_cvs.get('metadatas', [])],
            'skills_list': [meta.get('skills', 'No skills') for meta in all_cvs.get('metadatas', [])]
        }
        
        return jsonify(debug_info)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/debug/clear_database')
def clear_database():
    """Clear all data from database"""
    try:
        success = matcher.db.clear_database()
        return jsonify({'success': success, 'message': 'Database cleared'})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/debug/cv_count')
def cv_count():
    """Get total CV count"""
    try:
        count = matcher.db.get_cv_count()
        return jsonify({'total_cvs': count})
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    init_upload_folder()
    app.run(debug=True, host='0.0.0.0', port=5000)