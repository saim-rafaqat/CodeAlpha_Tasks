"""
Task 1: Advanced Language Translation Tool
Flask Backend with Comprehensive Error Handling and Validation
"""

import os
import sqlite3
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from functools import wraps
import json

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from googletrans import Translator, LANGUAGES
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('translation_app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
DATABASE = 'translations.db'
MAX_TEXT_LENGTH = 5000
MAX_HISTORY_ITEMS = 100
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'ja': 'Japanese',
    'zh-cn': 'Chinese (Simplified)',
    'ar': 'Arabic',
    'hi': 'Hindi',
    'ko': 'Korean'
}

# Initialize translator
translator = Translator()


class TranslationError(Exception):
    """Custom exception for translation errors"""
    pass


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


def init_db():
    """Initialize SQLite database with error handling"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create translation history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS translation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                source_text TEXT NOT NULL,
                translated_text TEXT NOT NULL,
                source_language TEXT NOT NULL,
                target_language TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                INDEX idx_user_date (user_id, created_at)
            )
        ''')
        
        conn.commit()
        logger.info("Database initialized successfully")
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
        raise TranslationError(f"Database error: {str(e)}")
    finally:
        conn.close()


def validate_input(text: str, source_lang: str, target_lang: str) -> Tuple[bool, Optional[str]]:
    """
    Validate user input with comprehensive error checking
    
    Args:
        text: Text to translate
        source_lang: Source language code
        target_lang: Target language code
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Check if text is empty
        if not text or not text.strip():
            return False, "Text cannot be empty"
        
        # Check text length
        if len(text) > MAX_TEXT_LENGTH:
            return False, f"Text exceeds maximum length of {MAX_TEXT_LENGTH} characters"
        
        # Check if languages are supported
        if source_lang not in SUPPORTED_LANGUAGES:
            return False, f"Source language '{source_lang}' is not supported"
        
        if target_lang not in SUPPORTED_LANGUAGES:
            return False, f"Target language '{target_lang}' is not supported"
        
        # Check if source and target are different
        if source_lang == target_lang:
            return False, "Source and target languages must be different"
        
        return True, None
    except Exception as e:
        logger.error(f"Validation error: {e}")
        return False, "Validation error occurred"


def handle_errors(f):
    """Decorator for error handling in API endpoints"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValidationError as e:
            logger.warning(f"Validation error: {e}")
            return jsonify({'success': False, 'error': str(e)}), 400
        except TranslationError as e:
            logger.error(f"Translation error: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return jsonify({'success': False, 'error': 'An unexpected error occurred'}), 500
    return decorated_function


@app.route('/')
def index():
    """Serve the main page"""
    try:
        return render_template('index.html')
    except Exception as e:
        logger.error(f"Error serving index page: {e}")
        return "Error loading page", 500


@app.route('/api/translate', methods=['POST'])
@handle_errors
def translate():
    """
    Translate text from source to target language
    
    Request JSON:
    {
        "text": "Text to translate",
        "source_lang": "en",
        "target_lang": "es",
        "user_id": "user123"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("No JSON data provided")
        
        text = data.get('text', '').strip()
        source_lang = data.get('source_lang', '').lower()
        target_lang = data.get('target_lang', '').lower()
        user_id = data.get('user_id', 'anonymous')
        
        # Validate input
        is_valid, error_msg = validate_input(text, source_lang, target_lang)
        if not is_valid:
            raise ValidationError(error_msg)
        
        # Perform translation
        try:
            translation = translator.translate(text, src_lang=source_lang, dest_lang=target_lang)
            translated_text = translation['text']
        except Exception as e:
            logger.error(f"Translation API error: {e}")
            raise TranslationError(f"Translation failed: {str(e)}")
        
        # Save to database
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            
            # Ensure user exists
            cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
            
            # Insert translation history
            cursor.execute('''
                INSERT INTO translation_history 
                (user_id, source_text, translated_text, source_language, target_language)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, text, translated_text, source_lang, target_lang))
            
            conn.commit()
            logger.info(f"Translation saved for user {user_id}")
        except sqlite3.Error as e:
            logger.error(f"Database error while saving translation: {e}")
            # Don't fail the translation if database save fails
        finally:
            conn.close()
        
        return jsonify({
            'success': True,
            'translated_text': translated_text,
            'source_language': source_lang,
            'target_language': target_lang,
            'timestamp': datetime.now().isoformat()
        })
    
    except ValidationError as e:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in translate endpoint: {e}")
        raise TranslationError(f"Translation error: {str(e)}")


@app.route('/api/languages', methods=['GET'])
@handle_errors
def get_languages():
    """Get list of supported languages"""
    try:
        return jsonify({
            'success': True,
            'languages': SUPPORTED_LANGUAGES
        })
    except Exception as e:
        logger.error(f"Error fetching languages: {e}")
        raise TranslationError("Failed to fetch languages")


@app.route('/api/history', methods=['GET'])
@handle_errors
def get_history():
    """Get translation history for a user"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        if not user_id:
            raise ValidationError("User ID is required")
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, source_text, translated_text, source_language, target_language, created_at
            FROM translation_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, MAX_HISTORY_ITEMS))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'source_text': row[1],
                'translated_text': row[2],
                'source_language': row[3],
                'target_language': row[4],
                'created_at': row[5]
            })
        
        return jsonify({
            'success': True,
            'history': history,
            'count': len(history)
        })
    
    except sqlite3.Error as e:
        logger.error(f"Database error fetching history: {e}")
        raise TranslationError("Failed to fetch history")
    except Exception as e:
        logger.error(f"Error fetching history: {e}")
        raise TranslationError("Failed to fetch history")


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        return jsonify({
            'success': True,
            'message': 'Translation service is running',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({'success': False, 'error': 'Service error'}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    logger.warning(f"404 error: {request.url}")
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"500 error: {error}")
    return jsonify({'success': False, 'error': 'Internal server error'}), 500


if __name__ == '__main__':
    try:
        # Initialize database
        init_db()
        
        # Start Flask app
        logger.info("Starting Translation Tool application")
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise
