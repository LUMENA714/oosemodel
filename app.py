from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret123'

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT, price TEXT)')

    conn.execute("INSERT OR IGNORE INTO users VALUES (1,'admin','admin','seller')")
    conn.execute("INSERT OR IGNORE INTO users VALUES (2,'buyer','buyer','buyer')")

    conn.execute("INSERT OR IGNORE INTO items VALUES (1,'Phone','5000')")
    conn.execute("INSERT OR IGNORE INTO items VALUES (2,'Laptop','20000')")
    conn.execute("INSERT OR IGNORE INTO items VALUES (3,'Watch','1000')")

    conn.commit()
    conn.close()

@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE username=? AND password=?',
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session['user'] = username
            session['role'] = user['role']
            return redirect('/dashboard')
        else:
            return "Invalid Login"

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')

    conn = get_db()
    items = conn.execute('SELECT * FROM items').fetchall()
    conn.close()

    return render_template('dashboard.html', items=items, role=session['role'])

@app.route('/add_item', methods=['POST'])
def add_item():
    if 'user' not in session or session['role'] != 'seller':
        return redirect('/dashboard')

    name = request.form['name']
    price = request.form['price']

    conn = get_db()
    conn.execute('INSERT INTO items (name, price) VALUES (?,?)', (name, price))
    conn.commit()
    conn.close()

    return redirect('/dashboard')

@app.route('/select/<int:item_id>')
def select(item_id):
    session['item_id'] = item_id
    return redirect('/payment')

@app.route('/payment', methods=['GET','POST'])
def payment():
    if 'item_id' not in session:
        return redirect('/dashboard')

    conn = get_db()
    item = conn.execute('SELECT * FROM items WHERE id=?', (session['item_id'],)).fetchone()
    conn.close()

    if request.method == 'POST':
        return redirect('/confirmation')

    return render_template('payment.html', item=item)

@app.route('/confirmation')
def confirmation():
    return render_template('confirmation.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# 🔥 IMPORTANT for Render
init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)