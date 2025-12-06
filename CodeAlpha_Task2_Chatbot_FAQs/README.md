# Task 2: Advanced FAQ Chatbot

## Overview

This is a professional-grade FAQ chatbot application built with Python Flask backend and HTML/CSS/JavaScript frontend. The application uses natural language processing to match user questions with relevant FAQs, providing instant answers with confidence scores.

## Features

- **Intelligent Question Matching**: NLP-based similarity matching to find relevant FAQs
- **Real-Time Chat Interface**: Interactive chat with message history
- **FAQ Sidebar**: Quick access to all frequently asked questions
- **Confidence Scoring**: Shows how confident the bot is in its answer
- **Chat History**: Persistent storage of all conversations
- **Pre-loaded FAQs**: 8 sample FAQs about CodeAlpha included
- **Responsive Design**: Works on all devices
- **Error Handling**: Comprehensive validation and error messages
- **Fallback Responses**: Graceful handling of unmatched questions

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.7+, Flask 2.3.0 |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Database | SQLite3 |
| NLP | Python difflib for similarity matching |
| Styling | Responsive CSS with Flexbox |

## Project Structure

```
CodeAlpha_Task2_Chatbot_FAQs/
├── app.py                          # Flask backend application
├── requirements.txt                # Python dependencies
├── templates/
│   └── index.html                 # HTML template
├── static/
│   ├── css/
│   │   └── style.css              # Responsive stylesheet
│   └── js/
│       └── script.js              # Frontend logic
├── chatbot.db                     # SQLite database (auto-created)
└── chatbot_app.log                # Application logs
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager
- Internet connection

### Setup Steps

1. **Clone or extract the project**
   ```bash
   cd CodeAlpha_Task2_Chatbot_FAQs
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

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - Open your browser and navigate to `http://localhost:5001`

## Usage

### Ask a Question

1. Type your question in the input field at the bottom
2. Press Enter or click the "Send" button
3. The bot will search for matching FAQs and respond
4. Your question and the bot's response appear in the chat

### Browse FAQs

1. Look at the FAQ sidebar on the right
2. Click any FAQ to ask that question
3. The bot will respond with the answer

### View Confidence Score

- Each bot response shows a confidence score (0-100%)
- Higher scores indicate better matches
- Low scores may mean the question wasn't well matched

### Clear History

Click "🗑️ Clear History" to start a new conversation and clear all history.

## API Endpoints

### POST /api/chat

Process user message and return bot response.

**Request:**
```json
{
  "message": "What is CodeAlpha?",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "success": true,
  "response": "CodeAlpha is an innovative internship program...",
  "matched_faq_id": 1,
  "confidence": 95.5,
  "timestamp": "2025-12-01T10:30:00"
}
```

### GET /api/faqs

Get all available FAQs.

**Response:**
```json
{
  "success": true,
  "faqs": [
    {
      "id": 1,
      "question": "What is CodeAlpha?",
      "answer": "CodeAlpha is an innovative internship program...",
      "category": "General"
    }
  ],
  "count": 8
}
```

### GET /api/history

Get chat history for a user.

**Query Parameters:**
- `user_id`: User identifier

**Response:**
```json
{
  "success": true,
  "history": [
    {
      "id": 1,
      "user_message": "What is CodeAlpha?",
      "bot_response": "CodeAlpha is an innovative...",
      "matched_faq_id": 1,
      "confidence": 95.5,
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
  "message": "Chatbot service is running",
  "timestamp": "2025-12-01T10:30:00"
}
```

## Pre-loaded FAQs

The chatbot comes with 8 sample FAQs:

1. **What is CodeAlpha?** - General information about the program
2. **How do I apply?** - Application process
3. **What are the requirements?** - Internship requirements
4. **How long is the internship?** - Program duration
5. **Is the internship paid?** - Compensation information
6. **What technologies will I learn?** - Technology stack
7. **Can I work remotely?** - Remote work options
8. **What will I learn?** - Learning outcomes

## Error Handling

The application includes comprehensive error handling for:

- **Empty Messages**: Validates that messages are not empty
- **Message Length**: Enforces maximum message length of 1000 characters
- **No Matching FAQ**: Provides fallback response when no FAQ matches
- **Database Errors**: Handles database connection and query errors
- **API Errors**: Manages API failures gracefully

### Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| Message cannot be empty | No message entered | Type a question |
| Message exceeds maximum length | Message too long | Shorten your message |
| Failed to fetch FAQs | Database error | Refresh the page |
| Failed to send message | Server error | Try again |

## NLP Configuration

### Similarity Threshold

The chatbot uses a similarity threshold to determine if a question matches an FAQ:

```python
SIMILARITY_THRESHOLD = 0.3  # 30% match required
```

Adjust this value in `app.py` to change matching sensitivity:
- **Lower value** (0.1-0.3): More lenient matching, more false positives
- **Higher value** (0.5-0.8): Stricter matching, fewer false positives

### Text Preprocessing

Questions are preprocessed before matching:

1. Convert to lowercase
2. Remove extra whitespace
3. Remove punctuation
4. Calculate similarity using SequenceMatcher

## Adding New FAQs

### Via Database

1. Open `chatbot.db` with SQLite browser
2. Insert into `faqs` table:
   ```sql
   INSERT INTO faqs (question, answer, category)
   VALUES ('Your question?', 'Your answer.', 'Category');
   ```

### Via Python Script

Create a script to add FAQs:

```python
import sqlite3

conn = sqlite3.connect('chatbot.db')
cursor = conn.cursor()

cursor.execute('''
    INSERT INTO faqs (question, answer, category)
    VALUES (?, ?, ?)
''', ('Your question?', 'Your answer.', 'Category'))

conn.commit()
conn.close()
```

## Performance Optimization

- **Caching**: FAQ data cached in memory
- **Efficient Matching**: Optimized similarity algorithm
- **Database Indexing**: Indexed queries for fast retrieval
- **Lazy Loading**: JavaScript loads only when needed

## Security Features

- **Input Validation**: All inputs validated before processing
- **XSS Protection**: HTML escaping prevents injection attacks
- **CORS**: Configured for safe cross-origin requests
- **SQL Injection Prevention**: Parameterized queries

## Logging

The application logs all important events to `chatbot_app.log`:

- Chat messages and responses
- FAQ matching results
- Database operations
- Error events

View logs:
```bash
tail -f chatbot_app.log
```

## Troubleshooting

### Port Already in Use

If port 5001 is already in use:

```bash
# Change port in app.py
app.run(debug=True, host='0.0.0.0', port=5002)
```

### Database Errors

If you encounter database errors:

```bash
rm chatbot.db
python app.py  # Database will be recreated with sample FAQs
```

### No Matching FAQs

If the chatbot can't find matching FAQs:

1. Check that FAQs are loaded in the database
2. Rephrase your question
3. Lower the similarity threshold in `app.py`

### Chat History Not Loading

1. Clear browser cache
2. Check browser console for errors
3. Verify database connection

## Testing

### Manual Testing

1. **Test Basic Chat**
   - Ask "What is CodeAlpha?"
   - Verify bot responds with correct answer

2. **Test FAQ Sidebar**
   - Click an FAQ in the sidebar
   - Verify bot responds with that FAQ's answer

3. **Test Confidence Scoring**
   - Ask exact FAQ question
   - Verify high confidence score (>90%)
   - Ask vague question
   - Verify lower confidence score

4. **Test Error Handling**
   - Try sending empty message
   - Try sending very long message
   - Verify error messages appear

### API Testing

Use curl to test endpoints:

```bash
# Test chat
curl -X POST http://localhost:5001/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is CodeAlpha?",
    "user_id": "test_user"
  }'

# Get FAQs
curl http://localhost:5001/api/faqs

# Get history
curl "http://localhost:5001/api/history?user_id=test_user"

# Health check
curl http://localhost:5001/api/health
```

## Deployment

### Production Deployment

1. **Install production server**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5001 app:app
   ```

3. **Use reverse proxy** (nginx/Apache)
   - Configure SSL/TLS
   - Set up load balancing
   - Configure caching

4. **Environment variables**
   - Set `FLASK_ENV=production`
   - Disable debug mode

## Future Enhancements

- **Advanced NLP**: Integrate spaCy or NLTK for better matching
- **Multi-Language Support**: Support for multiple languages
- **Sentiment Analysis**: Detect user sentiment and adjust responses
- **User Feedback**: Rate answer helpfulness
- **Analytics Dashboard**: Track common questions and user satisfaction
- **Integration**: Connect to external knowledge bases
- **Machine Learning**: Train custom ML model for better matching

## Support

For issues or questions:

1. Check the troubleshooting section
2. Review application logs
3. Check browser console for JavaScript errors
4. Verify database is properly initialized
5. Contact CodeAlpha support team

## License

This project is part of the CodeAlpha internship program.

---

**Version**: 1.0.0
**Last Updated**: December 1, 2025
**Created by**: CodeAlpha AI Internship Program
