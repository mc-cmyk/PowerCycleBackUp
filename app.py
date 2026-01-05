
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mysqldb import MySQL

# Use Template directory for templates and Template/static for static files
app = Flask(__name__, template_folder='Template', static_folder='Template/static')

app.secret_key = "Mak"

app.config['MYSQL_HOST'] = "localhost"
app.config['MYSQL_USER'] = "root"
app.config['MYSQL_PASSWORD'] = ""
app.config['MYSQL_DB'] = "PowerCycle"
app.config['MYSQL_CURSORCLASS'] = "DictCursor"
mysql = MySQL(app)

@app.route('/') #Item not in the database thus creating an error when becoming a seller
def index():
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT item.ItemName, item.Price, user.FirstName, user.LastName 
        FROM item
        JOIN user ON item.UserID = user.UserID
    """)
    items = cursor.fetchall()
    cursor.close()

    return render_template('index.html', items=items)


@app.route('/Home')
def home():
    return render_template('Home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        cursor = mysql.connection.cursor()
        cursor.execute(
            "SELECT * FROM user WHERE Email=%s AND isCurrent=1",
            (email,)
        )
        user = cursor.fetchone()
        cursor.close()

        if user and user['Password'] == password:
            session['user_id'] = user['UserID']
            session['user_email'] = user['Email']
            session['user_type'] = user['UserType']

            flash('Logged in successfully', 'success')
            return redirect(url_for('home'))

        flash('Incorrect email or password', 'danger')

    return render_template('Log_in.html')


#register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first = request.form.get('first')
        last = request.form.get('last')
        email = request.form.get('email')
        password = request.form.get('password')
        usertype = request.form.get('usertype') or 'Buyer'

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM `user` WHERE Email=%s", (email,))
        existing = cursor.fetchone()
        if existing:
            cursor.close()
            flash('Email already registered', 'warning')
            return redirect(url_for('register'))

        # Store password as plain text per user preference
        cursor.execute(
            "INSERT INTO `user` (FirstName, LastName, Email, Password) VALUES (%s, %s, %s, %s)",
            (first, last, email, password)
        )
        mysql.connection.commit()
        cursor.close()

        flash('Account created — please log in', 'success')
        return redirect(url_for('login'))

    return render_template('Register.html')

#log out
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect(url_for('home'))


@app.route('/become-seller', methods=['GET', 'POST'])
def become_seller():
    if 'user_id' not in session:
        flash('Please log in first', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        cursor = mysql.connection.cursor()
        cursor.execute(
            "UPDATE user SET UserType='Seller' WHERE UserID=%s",
            (session['user_id'],)
        )
        mysql.connection.commit()
        cursor.close()

        # 🔴 THIS LINE IS REQUIRED
        session['user_type'] = 'Seller'

        flash('You are now a seller!', 'success')
        return redirect(url_for('home'))

    return render_template('BecomeSeller.html')



# --------------------------------Seller--------------------------
@app.route('/add-item')
def add_item():
    if session.get('user_type') != 'Seller':
        flash('Seller access only', 'danger')
        return redirect(url_for('home'))

    return render_template('AddItem.html')



if __name__ == '__main__':
    app.run(debug=True)