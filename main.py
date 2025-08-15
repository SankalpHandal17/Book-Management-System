# import sqlite3
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///new-books-collection.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Association table for many-to-many relationship between Book and Genre
book_genre_association = db.Table('book_genre',
                                  db.Column('book_id', db.Integer, db.ForeignKey('book.id')),
                                  db.Column('genre_id', db.Integer, db.ForeignKey('genre.id'))
                                  )


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(250), unique=True, nullable=False)
    author = db.Column(db.String(250), nullable=False)
    rating = db.Column(db.Float(), nullable=False)
    publisher_id = db.Column(db.Integer, db.ForeignKey('publisher.id'))  # Foreign key for Publisher

    publisher = db.relationship('Publisher', back_populates='books')  # Many books to one publisher
    genres = db.relationship('Genre', secondary=book_genre_association,
                             back_populates='books')  # Many-to-many relationship

    def __repr__(self):
        return f'<Book {self.title}>'


class Publisher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(250), nullable=False)

    books = db.relationship('Book', back_populates='publisher')  # One publisher to many books

    def __repr__(self):
        return f'<Publisher {self.name}>'


class Genre(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    books = db.relationship('Book', secondary=book_genre_association,
                            back_populates='genres')  # Many-to-many relationship with Book

    def __repr__(self):
        return f'<Genre {self.name}>'


@app.route('/')
def home():
    # Fetch all books with their publishers and genres
    books = Book.query.all()
    return render_template('index.html', books=books)


@app.route('/add', methods=['POST'])
def add_book():
    title = request.form['title']
    author = request.form['author']
    rating = float(request.form['rating'])
    publisher_name = request.form['publisher']
    genres = request.form['genres'].split(',')  # Split genres by commas

    # Find or create publisher
    publisher = Publisher.query.filter_by(name=publisher_name.strip()).first()
    if not publisher:
        publisher = Publisher(name=publisher_name.strip())
        db.session.add(publisher)
        db.session.commit()

    # Find or create genres
    genre_objects = []
    for genre_name in genres:
        genre_name = genre_name.strip()
        genre = Genre.query.filter_by(name=genre_name).first()
        if not genre:
            genre = Genre(name=genre_name)
            db.session.add(genre)
            db.session.commit()
        genre_objects.append(genre)

    # Create a new book
    new_book = Book(title=title, author=author, rating=rating, publisher=publisher)
    new_book.genres = genre_objects
    db.session.add(new_book)
    db.session.commit()

    return redirect(url_for('home'))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # Create tables
    app.run(debug=True)
