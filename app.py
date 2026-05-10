from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bookapp.db'
app.config['SECRET_KEY'] = 'mysecretkey'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    genre = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    recommended = db.Column(db.Boolean, nullable=False)
    user = db.relationship('User', backref='reviews')

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if not user or not bcrypt.check_password_hash(user.password, password):
            return render_template('login.html', error='아이디 또는 비밀번호가 틀렸어요!')

        session['user_id'] = user.id
        return redirect(url_for('home'))

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        password_check = request.form['password_check']

        if not username.isalnum() or not username.isascii():
            return '아이디는 영어와 숫자만 사용할 수 있어요!'

        if len(username) > 10:
            return '아이디는 10자 이하여야 해요!'

        if not password.isdigit() or len(password) != 6:
            return '비밀번호는 숫자 6자리여야 해요!'

        if password != password_check:
            return '비밀번호가 일치하지 않아요!'

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return '이미 존재하는 아이디예요!'

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('index'))

    return render_template('register.html')

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/write', methods=['GET', 'POST'])
def write():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        user_id = session['user_id']
        genre = request.form['genre']
        title = request.form['title']
        author = request.form['author']
        content = request.form['content']
        rating = int(request.form.get('rating', 0))
        recommended = request.form.get('recommended') == 'on'

        if not title:
            return '제목을 입력해주세요!'
    
        if not author:
            return '저자를 입력해주세요!'
    
        if not content:
            return '감상평 내용을 입력해주세요!'
    
        if rating == 0:
            return '별점을 선택해주세요!'
    
        new_content = Review(
            user_id = user_id,
            genre = genre,
            title = title,
            author = author,
            content = content,
            rating = rating,
            recommended = recommended
            )
        db.session.add(new_content)
        db.session.commit()

        return redirect(url_for('home'))
    
    return render_template('write.html')


@app.route('/booklist')
def booklist():
    reviews = Review.query.all()
    return render_template('booklist.html', reviews=reviews)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)