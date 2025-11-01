from flask import Flask, render_template, request, redirect, url_for, session
from flask import flash
from customer.models import db, Customer
from customer.models import Book
from send_mail import send_mail
from sqlalchemy import or_
import pymysql

# Use PyMySQL as MySQLdb
pymysql.install_as_MySQLdb()

app = Flask(__name__)

# 🔹 Correct MySQL connection string
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://flask_newuser:flask123@localhost/my_flask_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = "your_secret_key"  # important for session

# Initialize SQLAlchemy
db.init_app(app)

# Create tables if not exists

with app.app_context():
    db.create_all()


# ------------------- Routes -------------------

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/sign_up", methods=["GET", "POST"])
def customer_reg():
    if request.method == "POST":
        name = request.form.get("full-name")
        email = request.form.get("email")
        password = request.form.get("password")
        gender = request.form.get("gender")
        mobile = request.form.get("mobile")

        # Save to database
        new_customer = Customer(
            name=name, email=email, password=password, gender=gender, phone=mobile
        )
        db.session.add(new_customer)
        db.session.commit()

        # Send welcome email (best-effort: do not block or fail registration)
        try:
            subject = "Welcome to My Library"
            body = f"Hi {name},\n\nThank you for registering at our library.\n\nRegards,\nLibrary Team"
            success, msg = send_mail(email, subject, body)
            # Optionally, you could log success/msg somewhere; for now we ignore it
        except Exception:
            # Swallow exceptions to avoid breaking the registration flow
            pass

        return redirect(url_for("home"))
    return render_template("customer_reg.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Admin login
        if email == "admin@gmail.com" and password == "123":
            session['user'] = email
            return redirect(url_for('dashboard'))

        # Customer login
        user = Customer.query.filter_by(email=email, password=password).first()
        if user:
            session['user'] = user.email
            return redirect(url_for("home"))
        else:
            error = "Invalid email or password."

    return render_template("login.html", error=error)


@app.route("/all_customers")
def all_customers():
    customers = Customer.query.all()
    return render_template("all_customer.html", customers=customers)


# Delete All Customers (admin only)
@app.route("/delete_all_customers", methods=["POST"])
def delete_all_customers():
    # Only allow admin (session user equals admin email)
    if 'user' not in session or session.get('user') != 'admin@gmail.com':
        return redirect(url_for('login'))

    # Perform a bulk delete inside a transaction
    try:
        # Use a bulk query for efficiency
        Customer.query.delete()
        db.session.commit()
    except Exception:
        db.session.rollback()
    return redirect(url_for("all_customers"))


# New search route to support searching by id, name, email, or phone (from GET form)
@app.route("/search")
def search():
    query = request.args.get('query', '').strip()
    if not query:
        return redirect(url_for('all_customers'))

    # build filters for name/email/phone (case-insensitive) and id when numeric
    filters = [
        Customer.name.ilike(f"%{query}%"),
        Customer.email.ilike(f"%{query}%"),
        Customer.phone.ilike(f"%{query}%")
    ]
    if query.isdigit():
        filters.append(Customer.id == int(query))

    customers = Customer.query.filter(or_(*filters)).all()
    return render_template('all_customer.html', customers=customers)


@app.route("/dashboard")
def dashboard():
    if 'user' in session:
        return f"Welcome {session['user']}! This is your dashboard."
    return redirect(url_for('login'))


# ------------------- Book routes -------------------


@app.route('/books')
def books():
    all_books = Book.query.order_by(Book.title).all()
    return render_template('books.html', books=all_books)


@app.route('/our_collection')
def our_collection():
    # Optional search parameter 'q' used by the our_collection template
    q = request.args.get('q', '').strip()
    if q:
        filters = [
            Book.title.ilike(f"%{q}%"),
            Book.author.ilike(f"%{q}%"),
            Book.isbn.ilike(f"%{q}%")
        ]
        books = Book.query.filter(or_(*filters)).order_by(Book.title).all()
    else:
        books = Book.query.order_by(Book.title).all()
    return render_template('our_collection.html', books=books)


@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        isbn = request.form.get('isbn') or None
        try:
            copies = int(request.form.get('copies') or 1)
        except ValueError:
            copies = 1

        book = Book(title=title, author=author, isbn=isbn, copies=copies, available=copies)
        db.session.add(book)
        db.session.commit()
        return redirect(url_for('books'))
    return render_template('update_book.html', book=None)


@app.route('/update_book/<int:id>', methods=['GET', 'POST'])
def update_book(id):
    book = Book.query.get_or_404(id)
    if request.method == 'POST':
        book.title = request.form.get('title')
        book.author = request.form.get('author')
        isbn = request.form.get('isbn') or None
        if isbn != book.isbn:
            # If ISBN is changed, ensure uniqueness will be handled by DB commit
            book.isbn = isbn
        try:
            copies = int(request.form.get('copies') or book.copies)
        except ValueError:
            copies = book.copies
        # Adjust availability by difference in copies
        diff = copies - book.copies
        book.copies = copies
        book.available = max(0, book.available + diff)
        db.session.commit()
        return redirect(url_for('books'))
    return render_template('update_book.html', book=book)


@app.route('/delete_book/<int:id>', methods=['POST'])
def delete_book(id):
    book = Book.query.get_or_404(id)
    db.session.delete(book)
    db.session.commit()
    return redirect(url_for('books'))


# Buy a book (simple placeholder behavior)
@app.route('/buy_book/<int:id>')
def buy_book(id):
    book = Book.query.get_or_404(id)
    if getattr(book, 'available', 0) and book.available > 0:
        book.available = book.available - 1
        db.session.commit()
    else:
        # Optionally inform user - using flash if templates show messages
        try:
            flash('Book not available to buy', 'warning')
        except Exception:
            pass
    return redirect(url_for('our_collection'))


# Rent a book (simple placeholder behavior)
@app.route('/rent_book/<int:id>')
def rent_book(id):
    book = Book.query.get_or_404(id)
    if getattr(book, 'available', 0) and book.available > 0:
        book.available = book.available - 1
        db.session.commit()
    else:
        try:
            flash('Book not available to rent', 'warning')
        except Exception:
            pass
    return redirect(url_for('our_collection'))


# Delete Customer
@app.route("/delete_customer/<int:id>", methods=["GET", "POST"])
def delete_customer(id):
    customer = Customer.query.get_or_404(id)
    db.session.delete(customer)
    db.session.commit()
    return redirect(url_for("all_customers"))


# Update Customer
@app.route("/update_customer/<int:id>", methods=["GET", "POST"])
def update_customer(id):
    customer = Customer.query.get_or_404(id)
    if request.method == "POST":
        customer.name = request.form.get("full-name")
        customer.email = request.form.get("email")
        customer.password = request.form.get("password")
        customer.gender = request.form.get("gender")
        customer.phone = request.form.get("mobile")
        db.session.commit()
        return redirect(url_for("all_customers"))
    return render_template("update_customer.html", customer=customer)














# ------------------- Run App -------------------
if __name__ == "__main__":
    app.run(debug=True)
