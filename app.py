from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re

app = Flask(__name__)
app.secret_key = 'abcd2123445'

# ---------------- DATABASE CONFIG ----------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'   # change if needed
app.config['MYSQL_DB'] = 'library_system'

mysql = MySQL(app)

# ---------------- HOME ----------------
@app.route('/')
def home():
    return redirect(url_for('login'))

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            'SELECT * FROM user WHERE email=%s AND password=%s',
            (email, password)
        )
        user = cursor.fetchone()

        if user:
            session['loggedin'] = True
            session['userid'] = user['id']
            session['name'] = user['first_name']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            msg = "Incorrect email/password"

    return render_template('login.html', message=msg)

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM user WHERE email=%s', (email,))
        account = cursor.fetchone()

        if account:
            msg = "User already exists"
        else:
            cursor.execute(
                "INSERT INTO user(first_name,last_name,email,password,role) VALUES(%s,%s,%s,%s,%s)",
                (name, '', email, password, 'user')
            )
            mysql.connection.commit()
            msg = "Registered successfully"

    return render_template('register.html', message=msg)

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if 'loggedin' in session:
        return render_template('dashboard.html')
    return redirect(url_for('login'))

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ---------------- USERS ----------------
@app.route('/users')
def users():
    if 'loggedin' in session:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM user")
        users = cursor.fetchall()
        return render_template('users.html', users=users)
    return redirect(url_for('login'))

@app.route('/delete_user')
def delete_user():
    userid = request.args.get('userid')
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM user WHERE id=%s", (userid,))
    mysql.connection.commit()
    return redirect(url_for('users'))

@app.route('/view_user')
def view_user():
    userid = request.args.get('userid')
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM user WHERE id=%s", (userid,))
    user = cursor.fetchone()
    return render_template('view_user.html', user=user)

# ---------------- BOOKS ----------------
@app.route('/books')
def books():
    if 'loggedin' in session:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM book")
        books = cursor.fetchall()
        return render_template('books.html', books=books)
    return redirect(url_for('login'))

@app.route('/save_book', methods=['POST'])
def save_book():
    name = request.form['name']
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO book(name) VALUES(%s)", (name,))
    mysql.connection.commit()
    return redirect(url_for('books'))

@app.route('/delete_book')
def delete_book():
    bookid = request.args.get('bookid')
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM book WHERE bookid=%s", (bookid,))
    mysql.connection.commit()
    return redirect(url_for('books'))

# ---------------- ISSUE BOOK ----------------
@app.route('/issue_book')
def issue_book():
    if 'loggedin' in session:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("""
            SELECT issued_book.*, book.name AS book_name,
                   user.first_name
            FROM issued_book
            LEFT JOIN book ON book.bookid = issued_book.bookid
            LEFT JOIN user ON user.id = issued_book.userid
        """)
        issue_books = cursor.fetchall()
        return render_template('issue_book.html', issue_books=issue_books)
    return redirect(url_for('login'))

@app.route('/list_issue_book')
def list_issue_book():
    return redirect(url_for('issue_book'))

@app.route('/delete_issue_book')
def delete_issue_book():
    issuebookid = request.args.get('issuebookid')
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM issued_book WHERE issuebookid=%s", (issuebookid,))
    mysql.connection.commit()
    return redirect(url_for('issue_book'))

# ---------------- AUTHOR ----------------
@app.route('/author')
def author():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM author")
    authors = cursor.fetchall()
    return render_template('author.html', authors=authors)

@app.route('/saveAuthor', methods=['POST'])
def saveAuthor():
    name = request.form['name']
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO author(name) VALUES(%s)", (name,))
    mysql.connection.commit()
    return redirect(url_for('author'))

# ---------------- CATEGORY ----------------
@app.route('/category')
def category():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM category")
    categories = cursor.fetchall()
    return render_template('category.html', categories=categories)

# ---------------- PUBLISHER ----------------
@app.route('/publisher')
def publisher():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM publisher")
    publishers = cursor.fetchall()
    return render_template('publisher.html', publishers=publishers)

# ---------------- RACK ----------------
@app.route('/rack')
def rack():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM rack")
    racks = cursor.fetchall()
    return render_template('rack.html', racks=racks)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)