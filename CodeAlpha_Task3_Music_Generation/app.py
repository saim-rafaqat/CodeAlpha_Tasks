"""
Task 3: Advanced Music Generation with AI
Flask Backend with MIDI Generation, Comprehensive Error Handling and Validation
"""

import os
import sqlite3
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from functools import wraps
import json
import random
import base64
from io import BytesIO

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

try:
    from music21 import stream, note, chord, tempo, meter, instrument, environment
    MUSIC21_AVAILABLE = True
except ImportError:
    MUSIC21_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("music21 not available. Install with: pip install music21")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('music_app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
DATABASE = 'music.db'
MAX_DURATION = 300  # 5 minutes
MIN_DURATION = 5
MAX_TEMPO = 300
MIN_TEMPO = 40
MAX_COMPLEXITY = 10
MIN_COMPLEXITY = 1

# Music parameters
GENRES = {
    'classical': {
        'name': 'Classical',
        'scales': ['major', 'minor'],
        'note_range': (60, 84),  # C4 to C6
        'default_tempo': 120
    },
    'jazz': {
        'name': 'Jazz',
        'scales': ['major', 'minor', 'blues'],
        'note_range': (48, 84),  # C3 to C6
        'default_tempo': 90
    },
    'electronic': {
        'name': 'Electronic',
        'scales': ['major', 'minor', 'pentatonic'],
        'note_range': (36, 96),  # C2 to C7
        'default_tempo': 128
    },
    'ambient': {
        'name': 'Ambient',
        'scales': ['major', 'minor'],
        'note_range': (48, 72),  # C3 to C5
        'default_tempo': 60
    },
    'folk': {
        'name': 'Folk',
        'scales': ['major', 'minor', 'pentatonic'],
        'note_range': (60, 84),  # C4 to C6
        'default_tempo': 100
    }
}

SCALES = {
    'major': [0, 2, 4, 5, 7, 9, 11],
    'minor': [0, 2, 3, 5, 7, 8, 10],
    'pentatonic': [0, 2, 4, 7, 9],
    'blues': [0, 3, 5, 6, 7, 10]
}

KEYS = {
    'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11
}


class MusicError(Exception):
    """Custom exception for music generation errors"""
    pass


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


def init_db():
    """Initialize SQLite database"""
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
        
        # Create music history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS music_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                genre TEXT NOT NULL,
                tempo INTEGER NOT NULL,
                duration INTEGER NOT NULL,
                key TEXT NOT NULL,
                scale TEXT NOT NULL,
                complexity INTEGER NOT NULL,
                midi_data BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                INDEX idx_user_date (user_id, created_at)
            )
        ''')
        
        conn.commit()
        logger.info("Database initialized successfully")
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
        raise MusicError(f"Database error: {str(e)}")
    finally:
        conn.close()


def validate_parameters(genre: str, tempo: int, duration: int, key: str, 
                       scale: str, complexity: int) -> Tuple[bool, Optional[str]]:
    """
    Validate music generation parameters
    
    Args:
        genre: Music genre
        tempo: Tempo in BPM
        duration: Duration in seconds
        key: Musical key
        scale: Musical scale
        complexity: Complexity level
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Check genre
        if genre not in GENRES:
            return False, f"Genre '{genre}' is not supported"
        
        # Check tempo
        if not isinstance(tempo, int) or tempo < MIN_TEMPO or tempo > MAX_TEMPO:
            return False, f"Tempo must be between {MIN_TEMPO} and {MAX_TEMPO} BPM"
        
        # Check duration
        if not isinstance(duration, int) or duration < MIN_DURATION or duration > MAX_DURATION:
            return False, f"Duration must be between {MIN_DURATION} and {MAX_DURATION} seconds"
        
        # Check key
        if key not in KEYS:
            return False, f"Key '{key}' is not supported"
        
        # Check scale
        if scale not in SCALES:
            return False, f"Scale '{scale}' is not supported"
        
        # Check complexity
        if not isinstance(complexity, int) or complexity < MIN_COMPLEXITY or complexity > MAX_COMPLEXITY:
            return False, f"Complexity must be between {MIN_COMPLEXITY} and {MAX_COMPLEXITY}"
        
        return True, None
    except Exception as e:
        logger.error(f"Validation error: {e}")
        return False, "Validation error occurred"


def generate_melody(genre: str, tempo: int, duration: int, key: str, 
                   scale: str, complexity: int) -> stream.Score:
    """
    Generate a melody using music21
    
    Args:
        genre: Music genre
        tempo: Tempo in BPM
        duration: Duration in seconds
        key: Musical key
        scale: Musical scale
        complexity: Complexity level
        
    Returns:
        music21 Score object
    """
    try:
        if not MUSIC21_AVAILABLE:
            raise MusicError("music21 library is not available")
        
        # Create score
        score = stream.Score()
        part = stream.Part()
        part.append(instrument.Piano())
        
        # Set tempo
        part.append(tempo.MetronomeMarkTempo(number=tempo))
        
        # Set time signature
        part.append(meter.TimeSignature('4/4'))
        
        # Calculate note duration
        beats_per_second = tempo / 60
        total_beats = beats_per_second * duration
        
        # Get scale notes
        scale_notes = SCALES[scale]
        base_key = KEYS[key]
        note_range = GENRES[genre]['note_range']
        
        # Generate notes
        current_beat = 0
        while current_beat < total_beats:
            # Determine note duration (affected by complexity)
            if complexity <= 3:
                note_duration = random.choice([1, 2, 4])
            elif complexity <= 6:
                note_duration = random.choice([0.5, 1, 2, 4])
            else:
                note_duration = random.choice([0.25, 0.5, 1, 2])
            
            # Ensure we don't exceed total duration
            if current_beat + note_duration > total_beats:
                note_duration = total_beats - current_beat
            
            # Generate note pitch
            if random.random() < 0.1:  # 10% rest
                part.append(note.Rest(quarterLength=note_duration))
            else:
                # Select note from scale
                scale_degree = random.randint(0, len(scale_notes) - 1)
                octave = random.randint(note_range[0] // 12, note_range[1] // 12)
                pitch = octave * 12 + base_key + scale_notes[scale_degree]
                
                # Ensure pitch is within range
                pitch = max(note_range[0], min(note_range[1], pitch))
                
                part.append(note.Note(pitch, quarterLength=note_duration))
            
            current_beat += note_duration
        
        score.append(part)
        logger.info(f"Generated melody: {genre}, {tempo}BPM, {duration}s, {scale}")
        return score
    
    except Exception as e:
        logger.error(f"Error generating melody: {e}")
        raise MusicError(f"Failed to generate melody: {str(e)}")


def score_to_midi_bytes(score: stream.Score) -> bytes:
    """
    Convert music21 Score to MIDI bytes
    
    Args:
        score: music21 Score object
        
    Returns:
        MIDI data as bytes
    """
    try:
        midi_file = BytesIO()
        score.write('midi', fp=midi_file)
        midi_file.seek(0)
        return midi_file.getvalue()
    except Exception as e:
        logger.error(f"Error converting score to MIDI: {e}")
        raise MusicError(f"Failed to convert to MIDI: {str(e)}")


def handle_errors(f):
    """Decorator for error handling"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValidationError as e:
            logger.warning(f"Validation error: {e}")
            return jsonify({'success': False, 'error': str(e)}), 400
        except MusicError as e:
            logger.error(f"Music error: {e}")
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


@app.route('/api/generate', methods=['POST'])
@handle_errors
def generate_music():
    """
    Generate music based on parameters
    
    Request JSON:
    {
        "genre": "classical",
        "tempo": 120,
        "duration": 30,
        "key": "C",
        "scale": "major",
        "complexity": 5,
        "user_id": "user123"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("No JSON data provided")
        
        genre = data.get('genre', '').lower()
        tempo = data.get('tempo', 120)
        duration = data.get('duration', 30)
        key = data.get('key', 'C').upper()
        scale = data.get('scale', 'major').lower()
        complexity = data.get('complexity', 5)
        user_id = data.get('user_id', 'anonymous')
        
        # Validate parameters
        is_valid, error_msg = validate_parameters(genre, tempo, duration, key, scale, complexity)
        if not is_valid:
            raise ValidationError(error_msg)
        
        # Generate music
        score = generate_melody(genre, tempo, duration, key, scale, complexity)
        midi_data = score_to_midi_bytes(score)
        
        # Save to database
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            
            cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
            cursor.execute('''
                INSERT INTO music_history 
                (user_id, genre, tempo, duration, key, scale, complexity, midi_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, genre, tempo, duration, key, scale, complexity, midi_data))
            
            conn.commit()
            logger.info(f"Music saved for user {user_id}")
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
        finally:
            conn.close()
        
        # Encode MIDI data to base64 for transmission
        midi_base64 = base64.b64encode(midi_data).decode('utf-8')
        
        return jsonify({
            'success': True,
            'midi_data': midi_base64,
            'genre': genre,
            'tempo': tempo,
            'duration': duration,
            'key': key,
            'scale': scale,
            'complexity': complexity,
            'timestamp': datetime.now().isoformat()
        })
    
    except ValidationError as e:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in generate endpoint: {e}")
        raise MusicError(f"Generation error: {str(e)}")


@app.route('/api/genres', methods=['GET'])
@handle_errors
def get_genres():
    """Get available genres"""
    try:
        genres = {key: value['name'] for key, value in GENRES.items()}
        return jsonify({
            'success': True,
            'genres': genres
        })
    except Exception as e:
        logger.error(f"Error fetching genres: {e}")
        raise MusicError("Failed to fetch genres")


@app.route('/api/scales', methods=['GET'])
@handle_errors
def get_scales():
    """Get available scales"""
    try:
        return jsonify({
            'success': True,
            'scales': list(SCALES.keys())
        })
    except Exception as e:
        logger.error(f"Error fetching scales: {e}")
        raise MusicError("Failed to fetch scales")


@app.route('/api/keys', methods=['GET'])
@handle_errors
def get_keys():
    """Get available keys"""
    try:
        return jsonify({
            'success': True,
            'keys': list(KEYS.keys())
        })
    except Exception as e:
        logger.error(f"Error fetching keys: {e}")
        raise MusicError("Failed to fetch keys")


@app.route('/api/history', methods=['GET'])
@handle_errors
def get_history():
    """Get music generation history"""
    try:
        user_id = request.args.get('user_id', 'anonymous')
        
        if not user_id:
            raise ValidationError("User ID is required")
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, genre, tempo, duration, key, scale, complexity, created_at
            FROM music_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 50
        ''', (user_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'genre': row[1],
                'tempo': row[2],
                'duration': row[3],
                'key': row[4],
                'scale': row[5],
                'complexity': row[6],
                'created_at': row[7]
            })
        
        return jsonify({
            'success': True,
            'history': history,
            'count': len(history)
        })
    
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        raise MusicError("Failed to fetch history")
    except Exception as e:
        logger.error(f"Error fetching history: {e}")
        raise MusicError("Failed to fetch history")


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        return jsonify({
            'success': True,
            'message': 'Music generation service is running',
            'music21_available': MUSIC21_AVAILABLE,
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
        logger.info("Starting Music Generation application")
        app.run(debug=True, host='0.0.0.0', port=5002)
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise
