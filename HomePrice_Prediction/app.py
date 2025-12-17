from flask import Flask,render_template,request,redirect,url_for,flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import pickle
import os

app=Flask(__name__)

#Flask app setup
app.config['SECRET_KEY'] = 'your_secret_key'  # Replace with a strong key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# DB and Login manager
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

# Load user
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

#loading the model
with open("models/price_dt_model.pkl","rb")as f:
    dt_model=pickle.load(f)



def predict_price(area=7420,bedrooms=4,bathrooms=2,stories=2,mainroad='yes',guestroom='no',basement='yes',hotwaterheating='no',airconditioning='yes',parking=2,prefarea='yes',furnishingstatus='furnished'):
    lst=[]

    lst+=[area,bedrooms,bathrooms,stories]
    
    if mainroad=='no':
        lst=lst+[0]
    elif mainroad=='yes':
        lst=lst+[1]
    
    if guestroom=='no':
        lst=lst+[0]
    elif guestroom=='yes':
        lst=lst+[1]
    
    if basement=='no':
        lst=lst+[0]
    elif basement=='yes':
        lst=lst+[1]

    if hotwaterheating=='no':
        lst=lst+[0]
    elif hotwaterheating=='yes':
        lst=lst+[1]

    if airconditioning =='no':
        lst=lst+[0]
    elif airconditioning=='yes':
        lst=lst+[1]

    lst+=[parking]

    if prefarea=='no':
        lst=lst+[0]
    elif prefarea=='yes':
        lst=lst+[1]
        
    #Furnishing status encoding
    if furnishingstatus=='furnished':
        lst=lst+[2]
    elif furnishingstatus=='semi-furnished':
        lst=lst+[1]
    elif furnishingstatus=='unfurnished':
        lst=lst+[0]
    else:
        lst+=[0]
    
    print(lst)
    
    result=dt_model.predict([lst])
    return result[0]

@app.route('/')
@login_required
def index():
    return render_template('index.html')

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Check if user exists
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already registered.', 'warning')
            return redirect(url_for('register'))

        # Create new user
        new_user = User(email=email, password=generate_password_hash(password, method='pbkdf2:sha256'))

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


@app.route('/predict',methods=['GET','POST'])
def predict():
    if request.method=='POST':
        area=int(request.form.get('area'))
        bedrooms=int(request.form.get('bedrooms'))
        bathrooms=int(request.form.get('bathrooms'))
        stories=int(request.form.get('stories'))
        
        
        mainroad=request.form.get('mainroad')
        guestroom=request.form.get('guestroom')
        basement=request.form.get('basement')
        hotwaterheating=request.form.get('hotwaterheating')
        airconditioning=request.form.get('airconditioning')
        parking=int(request.form.get('parking'))
        prefarea=request.form.get('prefarea')
        furnishingstatus=request.form.get('furnishingstatus')

    
        print(area,bedrooms,bathrooms,stories,mainroad,guestroom,basement,hotwaterheating,airconditioning,parking,prefarea,furnishingstatus)
        result=predict_price(area,bedrooms,bathrooms,stories,mainroad,guestroom,basement,hotwaterheating,airconditioning,parking,prefarea,furnishingstatus)
        print(result)
        return render_template('predict.html',prediction=result)

    return render_template('predict.html')

if __name__=='__main__':
    with app.app_context():
        if not os.path.exists('users.db'):
            db.create_all()
    app.run(debug=True)

