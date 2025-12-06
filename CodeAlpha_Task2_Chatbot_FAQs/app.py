"""
Task 2: Advanced FAQ Chatbot
Flask Backend with NLP, Comprehensive Error Handling and Validation
"""

import os
import sqlite3
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from functools import wraps
import json
from difflib import SequenceMatcher
import re

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chatbot_app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
DATABASE = 'chatbot.db'
SIMILARITY_THRESHOLD = 0.5
MAX_MESSAGE_LENGTH = 1000
MAX_HISTORY_ITEMS = 50

# Sample FAQs
SAMPLE_FAQS = [
    {
        'question': 'What is CodeAlpha?',
        'answer': 'CodeAlpha is an innovative internship program focused on artificial intelligence, machine learning, and advanced software development. We provide hands-on experience with cutting-edge technologies.',
        'category': 'General'
    },
    {
        'question': 'How do I apply for the internship?',
        'answer': 'You can apply through our website by submitting your resume, portfolio, and a cover letter. Visit our careers page and fill out the application form. We review applications on a rolling basis.',
        'category': 'Application'
    },
    {
        'question': 'What are the requirements for the internship?',
        'answer': 'Requirements include: Basic programming knowledge, strong problem-solving skills, enthusiasm for AI/ML, and ability to work in a team. A degree in Computer Science or related field is preferred but not required.',
        'category': 'Requirements'
    },
    {
        'question': 'How long is the internship program?',
        'answer': 'The CodeAlpha internship is typically 3-6 months long, depending on the program you choose. We offer both summer and year-round internships.',
        'category': 'Duration'
    },
    {
        'question': 'Is the internship paid?',
        'answer': 'Yes, we offer competitive compensation for our interns. The exact amount depends on your experience level and the program duration. We also provide benefits like mentorship and networking opportunities.',
        'category': 'Compensation'
    },
    {
        'question': 'What technologies will I learn?',
        'answer': 'You will work with Python, TensorFlow, PyTorch, React, Node.js, and various AI/ML frameworks. We also cover cloud platforms like AWS and GCP.',
        'category': 'Technologies'
    },
    {
        'question': 'Can I work remotely?',
        'answer': 'Yes, we offer both remote and on-site internship options. You can choose based on your preference, though some positions may require on-site work.',
        'category': 'Work'
    },
    {
        'question': 'What will I learn during the internship?',
        'answer': 'You will gain practical experience in AI/ML development, software engineering best practices, project management, and collaboration. You will also work on real-world projects and contribute to our products.',
        'category': 'Learning'
    }
]


class ChatbotError(Exception):
    """Custom exception for chatbot errors"""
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
        
        # Create FAQs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS faqs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_category (category)
            )
        ''')
        
        # Create chat history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                matched_faq_id INTEGER,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (matched_faq_id) REFERENCES faqs(id),
                INDEX idx_user_date (user_id, created_at)
            )
        ''')
        
        # Insert sample FAQs if table is empty
        cursor.execute('SELECT COUNT(*) FROM faqs')
        if cursor.fetchone()[0] == 0:
            for faq in SAMPLE_FAQS:
                cursor.execute('''
                    INSERT INTO faqs (question, answer, category)
                    VALUES (?, ?, ?)
                ''', (faq['question'], faq['answer'], faq['category']))
            logger.info(f"Inserted {len(SAMPLE_FAQS)} sample FAQs")
        
        conn.commit()
        logger.info("Database initialized successfully")
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
        raise ChatbotError(f"Database error: {str(e)}")
    finally:
        conn.close()


def preprocess_text(text: str) -> str:
    """
    Preprocess text for better matching
    
    Args:
        text: Raw text to preprocess
        
    Returns:
        Preprocessed text
    """
    try:
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text)
        return text
    except Exception as e:
        logger.error(f"Text preprocessing error: {e}")
        return text


def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two texts
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score (0-1)
    """
    try:
        text1 = preprocess_text(text1)
        text2 = preprocess_text(text2)
        
        matcher = SequenceMatcher(None, text1, text2)
        return matcher.ratio()
    except Exception as e:
        logger.error(f"Similarity calculation error: {e}")
        return 0.0


def find_best_matching_faq(user_message: str) -> Tuple[Optional[Dict], float]:
    """
    Find the best matching FAQ for user message
    
    Args:
        user_message: User's question
        
    Returns:
        Tuple of (faq_dict, confidence_score)
    """
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, question, answer, category FROM faqs')
        faqs = cursor.fetchall()
        conn.close()
        
        best_match = None
        best_score = 0
        
        for faq in faqs:
            faq_id, question, answer, category = faq
            similarity = calculate_similarity(user_message, question)
            
            if similarity > best_score:
                best_score = similarity
                best_match = {
                    'id': faq_id,
                    'question': question,
                    'answer': answer,
                    'category': category
                }
        
        # Only return match if above threshold
        if best_score >= SIMILARITY_THRESHOLD:
            return best_match, best_score
        else:
            return None, best_score
    except sqlite3.Error as e:
        logger.error(f"Database error finding FAQ: {e}")
        raise ChatbotError(f"Database error: {str(e)}")
    except Exception as e:
        logger.error(f"Error finding matching FAQ: {e}")
        raise ChatbotError(f"Error finding FAQ: {str(e)}")


def validate_message(message: str) -> Tuple[bool, Optional[str]]:
    """
    Validate user message
    
    Args:
        message: User message to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Check if message is empty
        if not message or not message.strip():
            return False, "Message cannot be empty"
        
        # Check message length
        if len(message) > MAX_MESSAGE_LENGTH:
            return False, f"Message exceeds maximum length of {MAX_MESSAGE_LENGTH} characters"
        
        return True, None
    except Exception as e:
        logger.error(f"Message validation error: {e}")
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
        except ChatbotError as e:
            logger.error(f"Chatbot error: {e}")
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


@app.route('/api/chat', methods=['POST'])
@handle_errors
def chat():
    """
    Process user message and return bot response
    
    Request JSON:
    {
        "message": "User question",
        "user_id": "user123"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("No JSON data provided")
        
        message = data.get('message', '').strip()
        user_id = data.get('user_id', 'anonymous')
        
        # Validate message
        is_valid, error_msg = validate_message(message)
        if not is_valid:
            raise ValidationError(error_msg)
        
        # Find matching FAQ
        matched_faq, confidence = find_best_matching_faq(message)
        
        if matched_faq:
            bot_response = matched_faq['answer']
            matched_faq_id = matched_faq['id']
        else:
            bot_response = "I'm sorry, I couldn't find an answer to your question. Please try rephrasing or contact our support team."
            matched_faq_id = None
        
        # Save to database
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            
            # Ensure user exists
            cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
            
            # Insert chat history
            cursor.execute('''
                INSERT INTO chat_history 
                (user_id, user_message, bot_response, matched_faq_id, confidence)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, message, bot_response, matched_faq_id, confidence))
            
            conn.commit()
            logger.info(f"Chat saved for user {user_id}")
        except sqlite3.Error as e:
            logger.error(f"Database error while saving chat: {e}")
            # Don't fail the chat if database save fails
        finally:
            conn.close()
        
        return jsonify({
            'success': True,
            'response': bot_response,
            'matched_faq_id': matched_faq_id,
            'confidence': round(confidence * 100, 2),
            'timestamp': datetime.now().isoformat()
        })
    
    except ValidationError as e:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in chat endpoint: {e}")
        raise ChatbotError(f"Chat error: {str(e)}")


@app.route('/api/faqs', methods=['GET'])
@handle_errors
def get_faqs():
    """Get all FAQs"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, question, answer, category FROM faqs ORDER BY category, question')
        rows = cursor.fetchall()
        conn.close()
        
        faqs = []
        for row in rows:
            faqs.append({
                'id': row[0],
                'question': row[1],
                'answer': row[2],
                'category': row[3]
            })
        
        return jsonify({
            'success': True,
            'faqs': faqs,
            'count': len(faqs)
        })
    
    except sqlite3.Error as e:
        logger.error(f"Database error fetching FAQs: {e}")
        raise ChatbotError("Failed to fetch FAQs")
    except Exception as e:
        logger.error(f"Error fetching FAQs: {e}")
        raise ChatbotError("Failed to fetch FAQs")


@app.route('/api/history', methods=['GET'])
@handle_errors
def get_history():
    """Get chat history for a user"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        if not user_id:
            raise ValidationError("User ID is required")
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, user_message, bot_response, matched_faq_id, confidence, created_at
            FROM chat_history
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
                'user_message': row[1],
                'bot_response': row[2],
                'matched_faq_id': row[3],
                'confidence': row[4],
                'created_at': row[5]
            })
        
        return jsonify({
            'success': True,
            'history': history,
            'count': len(history)
        })
    
    except sqlite3.Error as e:
        logger.error(f"Database error fetching history: {e}")
        raise ChatbotError("Failed to fetch history")
    except Exception as e:
        logger.error(f"Error fetching history: {e}")
        raise ChatbotError("Failed to fetch history")


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        return jsonify({
            'success': True,
            'message': 'Chatbot service is running',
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
        logger.info("Starting Chatbot application")
        app.run(debug=True, host='0.0.0.0', port=5001)
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise
