# Task 3: Advanced Music Generation with AI

## Overview

This is a professional-grade AI music generation application built with Python Flask backend and HTML/CSS/JavaScript frontend. The application uses advanced algorithms to generate unique musical compositions in various genres with customizable parameters.

## Features

- **Multiple Genres**: Classical, Jazz, Electronic, Ambient, Folk
- **Customizable Parameters**: Tempo, duration, key, scale, complexity
- **MIDI Generation**: Generates standard MIDI files for music composition
- **Real-Time Generation**: Fast music composition with progress feedback
- **Generation History**: Track all previously generated compositions
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Error Handling**: Comprehensive validation and error messages
- **Database Storage**: SQLite database for persistent history

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.7+, Flask 2.3.0 |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Database | SQLite3 |
| Music Library | music21 9.1.0 |
| Styling | Responsive CSS with Grid/Flexbox |

## Project Structure

```
CodeAlpha_Task3_Music_Generation/
├── app.py                          # Flask backend application
├── requirements.txt                # Python dependencies
├── templates/
│   └── index.html                 # HTML template
├── static/
│   ├── css/
│   │   └── style.css              # Responsive stylesheet
│   └── js/
│       └── script.js              # Frontend logic
├── music.db                       # SQLite database (auto-created)
└── music_app.log                  # Application logs
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager
- 500MB free disk space (for music21 dependencies)

### Setup Steps

1. **Clone or extract the project**
   ```bash
   cd CodeAlpha_Task3_Music_Generation
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure music21 (first time only)**
   ```bash
   python -c "from music21 import environment; environment.set('musicxmlPath', '/path/to/MuseScore')"
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   - Open your browser and navigate to `http://localhost:5002`

## Usage

### Generate Music

1. **Adjust Parameters**
   - **Genre**: Select from Classical, Jazz, Electronic, Ambient, Folk
   - **Tempo**: Drag slider to set BPM (40-300)
   - **Duration**: Drag slider to set length in seconds (5-300)
   - **Key**: Select musical key (C, D, E, F, G, A, B)
   - **Scale**: Choose scale type (Major, Minor, Pentatonic, Blues)
   - **Complexity**: Adjust complexity level (1-10)

2. **Generate Music**
   - Click "🎼 Generate Music" button
   - Wait for generation to complete
   - Music preview will appear with generation details

3. **Download MIDI**
   - Click "⬇️ Download MIDI" to save the composition
   - File will be saved as `music_[timestamp].mid`

4. **Regenerate**
   - Click "🔄 Regenerate" to create another composition with same parameters

### View History

- Scroll down to see all previously generated compositions
- Click any history item to reload its parameters
- All compositions are saved with timestamps

## API Endpoints

### POST /api/generate

Generate a new musical composition.

**Request:**
```json
{
  "genre": "classical",
  "tempo": 120,
  "duration": 30,
  "key": "C",
  "scale": "major",
  "complexity": 5,
  "user_id": "user123"
}
```

**Response:**
```json
{
  "success": true,
  "midi_data": "base64_encoded_midi_data",
  "genre": "classical",
  "tempo": 120,
  "duration": 30,
  "key": "C",
  "scale": "major",
  "complexity": 5,
  "timestamp": "2025-12-01T10:30:00"
}
```

### GET /api/genres

Get available music genres.

**Response:**
```json
{
  "success": true,
  "genres": {
    "classical": "Classical",
    "jazz": "Jazz",
    "electronic": "Electronic",
    "ambient": "Ambient",
    "folk": "Folk"
  }
}
```

### GET /api/scales

Get available musical scales.

**Response:**
```json
{
  "success": true,
  "scales": ["major", "minor", "pentatonic", "blues"]
}
```

### GET /api/keys

Get available musical keys.

**Response:**
```json
{
  "success": true,
  "keys": ["C", "D", "E", "F", "G", "A", "B"]
}
```

### GET /api/history

Get music generation history for a user.

**Query Parameters:**
- `user_id`: User identifier

**Response:**
```json
{
  "success": true,
  "history": [
    {
      "id": 1,
      "genre": "classical",
      "tempo": 120,
      "duration": 30,
      "key": "C",
      "scale": "major",
      "complexity": 5,
      "created_at": "2025-12-01T10:30:00"
    }
  ],
  "count": 1
}
```

### GET /api/health

Health check endpoint.

**Response:**
```json
{
  "success": true,
  "message": "Music generation service is running",
  "music21_available": true,
  "timestamp": "2025-12-01T10:30:00"
}
```

## Music Generation Parameters

### Genres

| Genre | Characteristics | Default Tempo | Note Range |
|-------|-----------------|---------------|-----------|
| Classical | Structured, elegant | 120 BPM | C4-C6 |
| Jazz | Improvisational, complex | 90 BPM | C3-C6 |
| Electronic | Synthetic, modern | 128 BPM | C2-C7 |
| Ambient | Atmospheric, sparse | 60 BPM | C3-C5 |
| Folk | Traditional, simple | 100 BPM | C4-C6 |

### Scales

| Scale | Notes | Use Case |
|-------|-------|----------|
| Major | 0, 2, 4, 5, 7, 9, 11 | Happy, bright compositions |
| Minor | 0, 2, 3, 5, 7, 8, 10 | Sad, dark compositions |
| Pentatonic | 0, 2, 4, 7, 9 | Asian, folk music |
| Blues | 0, 3, 5, 6, 7, 10 | Blues, jazz, rock |

### Complexity Levels

| Level | Description | Note Duration |
|-------|-------------|---------------|
| 1-3 | Simple | Whole notes, half notes |
| 4-6 | Moderate | Quarter notes, eighth notes |
| 7-10 | Complex | Sixteenth notes, thirty-seconds |

## Error Handling

The application includes comprehensive error handling for:

- **Invalid Parameters**: Validates all input parameters
- **Tempo Out of Range**: Enforces 40-300 BPM limits
- **Duration Out of Range**: Enforces 5-300 second limits
- **Invalid Genre/Scale/Key**: Validates against available options
- **Generation Failures**: Handles music21 errors gracefully
- **Database Errors**: Manages database operations safely
- **File I/O Errors**: Handles MIDI file creation issues

### Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| Tempo must be between 40-300 | Invalid tempo | Adjust tempo slider |
| Duration must be between 5-300 | Invalid duration | Adjust duration slider |
| Genre not supported | Invalid genre | Select from available genres |
| Key not supported | Invalid key | Select from available keys |
| Scale not supported | Invalid scale | Select from available scales |
| Complexity must be 1-10 | Invalid complexity | Adjust complexity slider |
| Failed to generate music | Generation error | Try again with different parameters |

## Configuration

### Customizing Genres

Edit `GENRES` dictionary in `app.py`:

```python
GENRES = {
    'custom': {
        'name': 'Custom Genre',
        'scales': ['major', 'minor'],
        'note_range': (60, 84),
        'default_tempo': 120
    }
}
```

### Customizing Scales

Add new scales to `SCALES` dictionary:

```python
SCALES = {
    'custom': [0, 2, 4, 5, 7, 9, 11],  # Your scale intervals
}
```

### Adjusting Thresholds

Modify generation parameters in `app.py`:

```python
MAX_DURATION = 300      # Maximum duration in seconds
MIN_DURATION = 5        # Minimum duration in seconds
MAX_TEMPO = 300         # Maximum tempo in BPM
MIN_TEMPO = 40          # Minimum tempo in BPM
MAX_COMPLEXITY = 10     # Maximum complexity level
MIN_COMPLEXITY = 1      # Minimum complexity level
```

## Performance Optimization

- **Efficient Algorithms**: Optimized note generation
- **Memory Management**: Efficient MIDI data handling
- **Database Indexing**: Fast history retrieval
- **Lazy Loading**: JavaScript loads only when needed

## Security Features

- **Input Validation**: All parameters validated
- **Type Checking**: Strict type validation
- **Range Checking**: All values within allowed ranges
- **XSS Protection**: HTML escaping
- **CORS**: Configured for safe requests
- **SQL Injection Prevention**: Parameterized queries

## Logging

The application logs all important events to `music_app.log`:

- Generation requests and results
- Parameter validation
- Database operations
- Error events

View logs:
```bash
tail -f music_app.log
```

## Troubleshooting

### Port Already in Use

If port 5002 is already in use:

```bash
# Change port in app.py
app.run(debug=True, host='0.0.0.0', port=5003)
```

### music21 Not Available

If you get "music21 not available" error:

```bash
pip install music21
python -m music21.configure
```

### Database Errors

Reset the database:

```bash
rm music.db
python app.py  # Database will be recreated
```

### MIDI Download Not Working

1. Check browser console for errors
2. Verify file download is allowed
3. Try different browser
4. Check disk space

### Generation Takes Too Long

- Reduce duration parameter
- Lower complexity level
- Use simpler genre
- Check system resources

## Testing

### Manual Testing

1. **Test Basic Generation**
   - Generate Classical music at 120 BPM for 30 seconds
   - Verify MIDI file is created

2. **Test All Genres**
   - Generate music in each genre
   - Verify different characteristics

3. **Test Parameter Ranges**
   - Test minimum values (40 BPM, 5 seconds, complexity 1)
   - Test maximum values (300 BPM, 300 seconds, complexity 10)
   - Verify all generate successfully

4. **Test History**
   - Generate multiple compositions
   - Verify history displays all
   - Click history item to reload parameters

5. **Test Error Handling**
   - Try invalid parameters
   - Verify error messages appear

### API Testing

Use curl to test endpoints:

```bash
# Generate music
curl -X POST http://localhost:5002/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "genre": "classical",
    "tempo": 120,
    "duration": 30,
    "key": "C",
    "scale": "major",
    "complexity": 5,
    "user_id": "test_user"
  }'

# Get genres
curl http://localhost:5002/api/genres

# Get scales
curl http://localhost:5002/api/scales

# Get keys
curl http://localhost:5002/api/keys

# Get history
curl "http://localhost:5002/api/history?user_id=test_user"

# Health check
curl http://localhost:5002/api/health
```

## Deployment

### Production Deployment

1. **Install production server**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5002 app:app
   ```

3. **Use reverse proxy** (nginx/Apache)
   - Configure SSL/TLS
   - Set up load balancing
   - Configure caching

4. **Environment variables**
   - Set `FLASK_ENV=production`
   - Disable debug mode

## Future Enhancements

- **Real-Time Audio Playback**: Play MIDI directly in browser using ToneJS
- **Advanced Music Theory**: Implement chord progressions and harmonic analysis
- **Machine Learning**: Train custom models for better composition
- **Audio Export**: Export to WAV/MP3 format
- **Collaboration**: Share and remix compositions
- **Visualization**: Show musical notation and waveforms
- **Streaming**: Real-time generation streaming
- **Custom Instruments**: Support for different instrument sounds

## Support

For issues or questions:

1. Check the troubleshooting section
2. Review application logs
3. Check browser console for JavaScript errors
4. Verify music21 is properly installed
5. Contact CodeAlpha support team

## License

This project is part of the CodeAlpha internship program.

---

**Version**: 1.0.0
**Last Updated**: December 1, 2025
**Created by**: CodeAlpha AI Internship Program
