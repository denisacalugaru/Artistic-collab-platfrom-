
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy 
import datetime 
import uuid 


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://artistic_user:scai@localhost/artistic_collab_db'
db = SQLAlchemy(app)
app.secret_key = 'f4c0b2d6a8e1c3b5d7e9f1a0c2b4d6e8a0c1b3d5e7f9a1c3b5d7e9f1a0c2b4d6' 


#BAZA DE DTAE
class User(db.Model):
   
    __tablename__ = 'users'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4())) 
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='buyer') 

    artworks = db.relationship('Artwork', backref='author')

    def __repr__(this):
        return f'<User {this.username}>'
    
    def set_password(this, password):
        this.password_hash = generate_password_hash(password)

    def check_password(this, password):
        return check_password_hash(this.password_hash, password)

    def is_artist(this):
        return this.role == 'artist'

    def is_buyer(this):
        return this.role == 'buyer'
    
    def is_admin(this):
        return this.role == 'admin'

class Artwork(db.Model):
   
    __tablename__ = 'artworks'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Numeric(10, 2), nullable=False) 
    image_url = db.Column(db.String(255), nullable=True) 
    created_at = db.Column(db.DateTime, default=datetime.datetime.now)

    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)

    def __repr__(self):
        return f'<Artwork {self.title}>'


class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    sender_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.now)

    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_messages')

    def __repr__(self):
        return f'<Message from {self.sender.username} to {self.receiver.username}>'

#apelarea functiilor din fisierele html
@app.context_processor
def utility_processor():
    def get_user_by_id_for_template(user_id):
        return User.query.get(user_id)
    return dict(find_user_by_id=get_user_by_id_for_template)

#incarcarea utilizatorului autentificat
@app.before_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.current_user = None 
    else:
        g.current_user = User.query.get(user_id) 


#functie pagina principala
@app.route('/')
def index():
    recent_artworks = Artwork.query.order_by(Artwork.created_at.desc()).limit(5).all()
    return render_template('index.html', artworks=recent_artworks)

#inregistrare
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        existing_user_by_username = User.query.filter_by(username=username).first()
        existing_user_by_email = User.query.filter_by(email=email).first()

        if existing_user_by_username:
            flash(f'Numele de utilizator "{username}" este deja folosit. Te rog alege altul.', 'danger')
            return render_template('register.html') 
        
        if existing_user_by_email:
            flash(f'Adresa de email "{email}" este deja folosită. Te rog alege alta.', 'danger')
            return render_template('register.html') 
     
        hashed_password = generate_password_hash(password)

        new_user = User(username=username, email=email, password_hash=hashed_password, role=role)

        db.session.add(new_user)
        db.session.commit()

        session['user_id'] = new_user.id
        flash('Contul tău a fost creat cu succes!', 'success')
        
        return redirect(url_for('profile', user_id=new_user.id))

    return render_template('register.html')


#autentificare
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session['user_id'] = user.id 
            flash('Autentificare reușită!', 'success')
            return redirect(url_for('profile', user_id=user.id))
        else:
            flash('Email sau parolă invalidă.', 'danger') 
            return render_template('login.html') 
    return render_template('login.html')


#deconectare
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Ai fost deconectat.', 'info')
    return redirect(url_for('index'))


#profil
@app.route('/profile/<user_id>')
def profile(user_id):
    if g.current_user is None or g.current_user.id != user_id:
        flash('Nu ai acces la acest profil sau nu ești autentificat.', 'danger')
        return redirect(url_for('login'))

    user = User.query.get(user_id) 
    if not user:
        flash('Utilizatorul nu a fost găsit.', 'danger')
        return redirect(url_for('index'))
    
    user_artworks = user.artworks
    return render_template('profile.html', user=user, artworks=user_artworks)

#crearea unei noi creatii
@app.route('/create_artwork', methods=['GET', 'POST'])
def create_artwork():
   
    if g.current_user is None:
        flash('Trebuie să fii autentificat pentru a crea o lucrare.', 'danger')
        return redirect(url_for('login'))

    if not g.current_user.is_artist():
        flash('Doar artiștii pot adăuga creații.', 'danger')
        return redirect(url_for('profile', user_id=g.current_user.id))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        price = float(request.form['price'])
        image_url = request.form['image_url']

        new_artwork = Artwork(
            title=title,
            description=description,
            price=price,
            image_url=image_url,
            user_id=g.current_user.id
        )
        db.session.add(new_artwork) 
        db.session.commit()

        flash('Creația a fost adăugată cu succes!', 'success')
        return redirect(url_for('profile', user_id=g.current_user.id))
    return render_template('create_artwork.html') 

#stergere creatue
@app.route('/delete_artwork/<artwork_id>', methods=['POST'])
def delete_artwork(artwork_id):
    if not g.current_user:
        flash('Trebuie să fii autentificat pentru a șterge o lucrare.', 'danger')
        return redirect(url_for('login'))

    artwork = Artwork.query.get_or_404(artwork_id)

    if artwork.user_id != g.current_user.id:
        flash('Nu ai permisiunea de a șterge această lucrare.', 'danger')
        return redirect(url_for('profile', user_id=g.current_user.id))

    db.session.delete(artwork) 
    db.session.commit()

    flash(f'Creația "{artwork.title}" a fost ștearsă cu succes.', 'success')
    return redirect(url_for('profile', user_id=g.current_user.id))


#afisare creatie
@app.route('/artwork/<artwork_id>')
def artwork_details(artwork_id):
    artwork = Artwork.query.get_or_404(artwork_id)
    artist = User.query.get(artwork.user_id) 
    return render_template('artwork_details.html', artwork=artwork, artist=artist)

#adauga  in cos
@app.route('/add_to_cart/<artwork_id>')
def add_to_cart(artwork_id):
    if not g.current_user:
        flash('Trebuie să fii autentificat pentru a adăuga în coș.', 'danger')
        return redirect(url_for('login'))
    if g.current_user.is_artist():
        flash('Artiștii nu pot folosi coșul de cumpărături.', 'danger')
        return redirect(url_for('artwork_details', artwork_id=artwork_id))

    artwork = Artwork.query.get_or_404(artwork_id)

    if 'cart' not in session:
        session['cart'] = []

    if artwork.id not in session['cart']:
        session['cart'].append(artwork.id)
        flash(f'"{artwork.title}" a fost adăugat în coș!', 'success')
    else:
        flash(f'"{artwork.title}" este deja în coș.', 'info')

    return redirect(url_for('cart'))

#cosul de cumparaturi
@app.route('/cart')
def cart():
    if not g.current_user:
        flash('Trebuie să fii autentificat pentru a vedea coșul.', 'danger')
        return redirect(url_for('login'))

    cart_ids = session.get('cart', [])
    cart_items = Artwork.query.filter(Artwork.id.in_(cart_ids)).all()
    total_price = sum(item.price for item in cart_items)

    return render_template('cart.html', cart_items=cart_items, total_price=total_price)

#sterge din cos
@app.route('/remove_from_cart/<artwork_id>')
def remove_from_cart(artwork_id):
    if 'cart' in session:
        if artwork_id in session['cart']:
            session['cart'].remove(artwork_id)
            session.modified = True 
            flash('Produsul a fost eliminat din coș.', 'info')
    return redirect(url_for('cart'))

#finalizare comanda
@app.route('/checkout')
def checkout():
    if not g.current_user:
        flash('Trebuie să fii autentificat pentru a finaliza comanda.', 'danger')
        return redirect(url_for('login'))
    if g.current_user.is_artist():
        flash('Artiștii nu pot face achiziții pe propria platformă.', 'danger')
        return redirect(url_for('cart'))

    cart_ids = session.get('cart', [])
    if not cart_ids:
        flash('Coșul tău este gol.', 'warning')
        return redirect(url_for('cart'))

    session.pop('cart', None)
    flash('Comanda ta a fost plasată cu succes! Mulțumim pentru achiziție.', 'success')
    return redirect(url_for('index'))


#vizualizare profil artist
@app.route('/artist/<user_id>')
def artist_public_profile(user_id):
    artist = User.query.get_or_404(user_id)
    if not artist.is_artist():
        flash('Acest utilizator nu este un artist public.', 'info')
        return redirect(url_for('index'))

    artworks = artist.artworks
    return render_template('artist_public_profile.html', artist=artist, artworks=artworks)

#cautari pe platforma
@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    results = []
    if query:
        results = Artwork.query.join(User).filter(
            (Artwork.title.ilike(f'%{query}%')) | 
            (Artwork.description.ilike(f'%{query}%')) |
            (User.username.ilike(f'%{query}%'))
        ).all()

    return render_template('search_results.html', query=query, results=results)

#lista  de contacte
@app.route('/messages')
def messages_list():
    if not g.current_user:
        flash('Trebuie să fii autentificat pentru a vedea mesajele.', 'danger')
        return redirect(url_for('login'))

    all_other_users = User.query.filter(User.id != g.current_user.id).all()
    return render_template('messages_list.html', all_other_users=all_other_users)

#conversatia
@app.route('/messages/<receiver_id>', methods=['GET', 'POST'])
def conversation(receiver_id):
    if not g.current_user:
        flash('Trebuie să fii autentificat pentru a trimite mesaje.', 'danger')
        return redirect(url_for('login'))

    #preluarea destinatarului si mesajelor
    receiver = User.query.get_or_404(receiver_id)
    messages = Message.query.filter(
        ((Message.sender_id == g.current_user.id) & (Message.receiver_id == receiver_id)) |
        ((Message.sender_id == receiver_id) & (Message.receiver_id == g.current_user.id))
    ).order_by(Message.timestamp.asc()).all()

    #trimiterea mesajului
    if request.method == 'POST':
        content = request.form['content']
        if content.strip():
            new_message = Message(
                sender_id=g.current_user.id,
                receiver_id=receiver_id,
                content=content.strip()
            )
            db.session.add(new_message)
            db.session.commit()
            flash('Mesajul a fost trimis!', 'success')
        return redirect(url_for('conversation', receiver_id=receiver_id))

    return render_template('conversation.html', receiver=receiver, messages=messages)

#rularea aplicatiei
if __name__ == '__main__':
   
    with app.app_context():
        db.create_all() 
    app.run(debug=True) 