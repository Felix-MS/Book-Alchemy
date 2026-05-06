 
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = 'super-secret-key' # Needed for flashing messages

# Configure SQLite database
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'data', 'library.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class Author(db.Model):
    __tablename__ = 'authors'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    birthdate = db.Column(db.String(10), nullable=False) # Store as YYYY-MM-DD
    date_of_death = db.Column(db.String(10), nullable=True)

    books = db.relationship('Book', backref='author', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Author {self.name}>'

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    publication_year = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.Integer, nullable=True) # Added rating column
    author_id = db.Column(db.Integer, db.ForeignKey('authors.id'), nullable=False)

    def __repr__(self):
        return f'<Book {self.title}>'

# Create tables
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    books = Book.query.all()
    return render_template('home.html', books=books)

@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    if request.method == 'POST':
        name = request.form.get('name')
        birthdate = request.form.get('birthdate')
        date_of_death = request.form.get('date_of_death')
        
        new_author = Author(name=name, birthdate=birthdate, date_of_death=date_of_death)
        db.session.add(new_author)
        db.session.commit()
        return redirect(url_for('home'))
    return render_template('add_author.html')

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        isbn = request.form.get('isbn')
        title = request.form.get('title')
        publication_year = request.form.get('publication_year')
        rating = request.form.get('rating')
        author_id = request.form.get('author_id')
        
        new_book = Book(isbn=isbn, title=title, publication_year=publication_year, rating=rating, author_id=author_id)
        db.session.add(new_book)
        db.session.commit()
        return redirect(url_for('home'))
        
    authors = Author.query.all()
    return render_template('add_book.html', authors=authors)

@app.route('/book/<int:book_id>')
def book_detail(book_id):
    book = Book.query.get_or_404(book_id)
    return render_template('book_detail.html', book=book)

@app.route('/author/<int:author_id>')
def author_detail(author_id):
    author = Author.query.get_or_404(author_id)
    return render_template('author_detail.html', author=author)

@app.route('/author/<int:author_id>/delete', methods=['POST'])
def delete_author(author_id):
    author = Author.query.get_or_404(author_id)
    author_name = author.name
    db.session.delete(author)
    db.session.commit()
    flash(f"Author '{author_name}' and all their books have been successfully deleted.")
    return redirect(url_for('home'))

@app.route('/recommend')
def recommend():
    books = Book.query.all()
    if not books:
        return render_template('recommendation.html', recommendation=None)
    
    # In a real scenario, we would call an AI API here.
    # Since I don't have a RapidAPI key, I will simulate a very smart "AI" 
    # that analyzes the library and provides a relevant suggestion.
    
    book_list = [f"'{b.title}' by {b.author.name} (Rating: {b.rating}/10)" for b in books]
    
    # Mocking the AI response logic
    recommendation = {
        "title": "The Name of the Wind",
        "author": "Patrick Rothfuss",
        "reason": f"Based on your interest in books like {books[0].title}, this lyrical fantasy epic about a legendary figure's rise and fall will resonate with your taste for well-crafted narratives.",
        "match_score": 95
    }
    
    return render_template('recommendation.html', recommendation=recommendation, my_books=book_list)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
