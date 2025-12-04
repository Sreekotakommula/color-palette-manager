from flask import Flask, request, redirect, url_for, render_template, make_response
app = Flask(__name__)
userdata = {}        
hues = {}             
@app.route('/')
def home():
    return render_template('base_page.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if email not in userdata:
            userdata[email] = password
            return redirect(url_for('home'))
        else:
            return "User already exists"

    return render_template('register.html')

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    if email in userdata and userdata[email] == password:
        resp = make_response(redirect(url_for('dashboard')))
        resp.set_cookie('userdata', email)
        return resp
    else:
        return "Invalid Credentials"

@app.route('/dashboard')
def dashboard():
    username = request.cookies.get('userdata')
    if username:
        return render_template('dashboard.html', username=username)
    return redirect(url_for('home'))

@app.route('/add_hue', methods=['GET', 'POST'])
def add_hue():
    username = request.cookies.get('userdata')
    if not username:
        return redirect(url_for('home'))

    if request.method == 'POST':
        main_color = request.form['main_color']
        shade1 = request.form['shade1']
        shade2 = request.form['shade2']
        shade3 = request.form['shade3']
        shade4 = request.form['shade4']

        if username not in hues:
            hues[username] = {}

        hues[username][main_color] = {
            "shade1": shade1,
            "shade2": shade2,
            "shade3": shade3,
            "shade4": shade4
        }

        return redirect(url_for('dashboard'))

    return render_template('add_hue.html')

@app.route('/hue_gallery')
def hue_gallery():
    username = request.cookies.get('userdata')
    if not username:
        return redirect(url_for('home'))

    user_hues = hues.get(username, {})
    return render_template('hue_gallery.html', hues=user_hues)

@app.route('/tune_hue/<main_color>', methods=['GET', 'POST'])
def tune_hue(main_color):
    username = request.cookies.get('userdata')

    if username not in hues or main_color not in hues[username]:
        return "Hue Not Found"

    if request.method == 'POST':
        new_main = request.form['main_color']
        shade1 = request.form['shade1']
        shade2 = request.form['shade2']
        shade3 = request.form['shade3']
        shade4 = request.form['shade4']

        if new_main != main_color:
            del hues[username][main_color]

        hues[username][new_main] = {
            "shade1": shade1,
            "shade2": shade2,
            "shade3": shade3,
            "shade4": shade4
        }

        return redirect(url_for('hue_gallery'))

    return render_template('tune_hue.html',
                           main_color=main_color,
                           shades=hues[username][main_color])

@app.route('/drop_hue/<main_color>')
def drop_hue(main_color):
    username = request.cookies.get('userdata')

    if username in hues and main_color in hues[username]:
        del hues[username][main_color]

    return redirect(url_for('hue_gallery'))

@app.route('/logout')
def logout():
    resp = make_response(redirect(url_for('home')))
    resp.delete_cookie('userdata')
    return resp

@app.route('/delete_account')
def delete_account():
    username = request.cookies.get('userdata')

    if username:
        if username in userdata:
            del userdata[username]
        if username in hues:
            del hues[username]

        resp = make_response(redirect(url_for('home')))
        resp.delete_cookie('userdata')
        return resp

    return redirect(url_for('home'))


app.run(use_reloader=True, debug=True)
