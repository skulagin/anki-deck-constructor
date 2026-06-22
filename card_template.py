"""
Anki card HTML/CSS templates for Romanian vocabulary.
"""

# CSS Styling for the cards
CARD_CSS = """
/* Base styling */
.card {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    font-size: 20px;
    text-align: center;
    color: #2c3e50;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    padding: 20px;
    box-sizing: border-box;
}

/* Main card container */
.card-container {
    background: white;
    border-radius: 20px;
    padding: 30px;
    max-width: 600px;
    margin: 0 auto;
    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
}

/* Romanian word styling */
.word-ro {
    font-size: 2.5em;
    font-weight: bold;
    color: #2c3e50;
    margin-bottom: 15px;
    text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
}

/* English translation */
.word-en {
    font-size: 1.8em;
    color: #16a085;
    margin-bottom: 20px;
    font-weight: 500;
}

/* Audio button area */
.audio-section {
    margin: 20px 0;
}

.audio-btn {
    display: inline-block;
    padding: 10px 30px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 25px;
    font-size: 1em;
    cursor: pointer;
    border: none;
    transition: transform 0.2s, box-shadow 0.2s;
}

.audio-btn:hover {
    transform: scale(1.05);
    box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
}

/* Typing practice section */
.type-section {
    margin: 25px 0;
    padding: 20px;
    background: #f8f9fa;
    border-radius: 15px;
}

.type-section input {
    font-size: 1.3em;
    padding: 12px 20px;
    border: 2px solid #ddd;
    border-radius: 10px;
    width: 80%;
    max-width: 300px;
    text-align: center;
    transition: border-color 0.3s;
}

.type-section input:focus {
    outline: none;
    border-color: #667eea;
}

/* Type answer result */
.typeBad { color: #e74c3c; font-weight: bold; }
.typeGood { color: #27ae60; font-weight: bold; }
.typeMissed { color: #95a5a6; text-decoration: underline; }

/* Grammar section */
.grammar-section {
    margin: 25px 0;
    padding: 20px;
    background: linear-gradient(135deg, #f5f7fa 0%, #e4e8eb 100%);
    border-radius: 15px;
    border-left: 5px solid #667eea;
}

.grammar-section h3 {
    margin: 0 0 10px 0;
    color: #667eea;
    font-size: 0.9em;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.grammar-content {
    font-family: 'Courier New', monospace;
    font-size: 0.95em;
    white-space: pre-line;
    color: #34495e;
    text-align: left;
    line-height: 1.6;
}

/* Examples section */
.examples-section {
    margin: 25px 0;
    text-align: left;
}

.examples-section h3 {
    color: #16a085;
    font-size: 0.9em;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 15px;
    text-align: center;
}

.example-pair {
    margin: 15px 0;
    padding: 15px;
    background: #f8f9fa;
    border-radius: 10px;
    border-left: 4px solid #16a085;
}

.example-ro {
    font-weight: 600;
    color: #2c3e50;
    margin-bottom: 5px;
    font-size: 1.1em;
}

.example-en {
    color: #7f8c8d;
    font-style: italic;
    font-size: 0.95em;
}

/* Image section */
.image-section {
    margin: 20px 0;
}

.image-section img {
    max-width: 200px;
    max-height: 200px;
    border-radius: 15px;
    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    object-fit: cover;
}

/* Notes section */
.notes-section {
    margin-top: 20px;
    padding: 15px;
    background: #fff3cd;
    border-radius: 10px;
    font-size: 0.9em;
    color: #856404;
    text-align: left;
}

.notes-section:empty {
    display: none;
}

/* Divider */
.divider {
    height: 2px;
    background: linear-gradient(90deg, transparent, #667eea, transparent);
    margin: 25px 0;
}

/* Front card specific */
.front-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 300px;
}

/* Hint text */
.hint {
    font-size: 0.8em;
    color: #95a5a6;
    margin-top: 10px;
}

/* Night mode support */
.nightMode .card {
    background: linear-gradient(135deg, #2d3436 0%, #000000 100%);
}

.nightMode .card-container {
    background: #1e272e;
    color: #dfe6e9;
}

.nightMode .word-ro {
    color: #dfe6e9;
}

.nightMode .grammar-section {
    background: linear-gradient(135deg, #2d3436 0%, #1e272e 100%);
}

.nightMode .grammar-content {
    color: #b2bec3;
}

.nightMode .example-pair {
    background: #2d3436;
}

.nightMode .example-ro {
    color: #dfe6e9;
}

.nightMode .type-section {
    background: #2d3436;
}

.nightMode .type-section input {
    background: #1e272e;
    color: #dfe6e9;
    border-color: #636e72;
}
"""

# Front template (Question side)
FRONT_TEMPLATE = """
<div class="card-container">
    <div class="front-content">
        <div class="word-en">{{Word_EN}}</div>

        <div class="divider"></div>

        <div class="type-section">
            <p class="hint">Type the Romanian word:</p>
            {{type:Word_RO}}
        </div>

        <div class="audio-section">
            {{Audio}}
        </div>
    </div>
</div>
"""

# Back template (Answer side)
BACK_TEMPLATE = """
<div class="card-container">
    <div class="word-ro">{{Word_RO}}</div>
    <div class="word-en">{{Word_EN}}</div>

    <div class="audio-section">
        {{Audio}}
    </div>

    <div class="divider"></div>

    <div class="type-section">
        <p class="hint">Your answer:</p>
        {{type:Word_RO}}
    </div>

    {{#Grammar}}
    <div class="grammar-section">
        <h3>Grammar</h3>
        <div class="grammar-content">{{Grammar}}</div>
    </div>
    {{/Grammar}}

    {{#Examples_RO}}
    <div class="examples-section">
        <h3>Examples</h3>
        <div class="example-pair">
            <div class="example-ro">{{Examples_RO}}</div>
            <div class="example-en">{{Examples_EN}}</div>
        </div>
    </div>
    {{/Examples_RO}}

    {{#Image}}
    <div class="image-section">
        {{Image}}
    </div>
    {{/Image}}

    {{#Notes}}
    <div class="notes-section">
        <strong>Note:</strong> {{Notes}}
    </div>
    {{/Notes}}
</div>
"""

# Field definitions for the note type
FIELDS = [
    {"name": "Word_RO"},
    {"name": "Word_EN"},
    {"name": "Grammar"},
    {"name": "Examples_RO"},
    {"name": "Examples_EN"},
    {"name": "Image"},
    {"name": "Audio"},
    {"name": "Notes"},
]
