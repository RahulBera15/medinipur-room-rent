import os
import time
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from models import db, Room

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super_secret_key_medinipur'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rooms.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Ensure UPLOAD_FOLDER exists
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static/uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16 MB max

db.init_app(app)

with app.app_context():
    db.create_all()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    query = Room.query
    
    # Filter by price
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    if min_price and min_price.isdigit():
        query = query.filter(Room.price >= int(min_price))
    if max_price and max_price.isdigit():
        query = query.filter(Room.price <= int(max_price))
        
    # Filter by location
    location = request.args.get('location')
    if location:
        query = query.filter(Room.location == location)
        
    # Filter by BHK
    bhk_type = request.args.get('bhk_type')
    if bhk_type:
        query = query.filter(Room.bhk_type == bhk_type)
        
    # Filter by Kitchen
    kitchen = request.args.get('kitchen')
    if kitchen:
        query = query.filter(Room.kitchen == kitchen)
        
    # Filter by Bathroom
    bathroom = request.args.get('bathroom')
    if bathroom:
        query = query.filter(Room.bathroom == bathroom)

    rooms = query.order_by(Room.created_at.desc()).all()
    
    # Get distinct locations for the dropdown
    locations_query = db.session.query(Room.location).distinct().all()
    locations = [loc[0] for loc in locations_query]
    
    owner_rooms = session.get('owner_rooms', [])
    
    return render_template('index.html', rooms=rooms, locations=locations, owner_rooms=owner_rooms)

@app.route('/add', methods=['GET', 'POST'])
def add_room():
    if request.method == 'POST':
        title = request.form.get('title')
        price = request.form.get('price')
        location = request.form.get('location')
        bhk_type = request.form.get('bhk_type')
        kitchen = request.form.get('kitchen')
        bathroom = request.form.get('bathroom')
        furnishing = request.form.get('furnishing')
        tenant_preference = request.form.get('tenant_preference')
        phone_number = request.form.get('phone_number')
        description = request.form.get('description')
        
        if not title or not price or not location or not phone_number:
            flash('Required fields are missing!', 'danger')
            return redirect(request.url)

        # Handle file upload
        files = request.files.getlist('images')
        saved_files = []
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # optionally prefix with timestamp to avoid name collisions
                unique_filename = f"{int(time.time())}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
                saved_files.append(unique_filename)
                
        if not saved_files:
            flash('At least one valid image is required!', 'danger')
            return redirect(request.url)

        images_str = ','.join(saved_files)
        
        new_room = Room(
            title=title,
            price=int(price),
            location=location,
            bhk_type=bhk_type,
            kitchen=kitchen,
            bathroom=bathroom,
            furnishing=furnishing,
            tenant_preference=tenant_preference,
            phone_number=phone_number,
            description=description,
            images=images_str
        )
        db.session.add(new_room)
        db.session.commit()
        
        # Add to session owner listing
        owner_rooms = session.get('owner_rooms', [])
        owner_rooms.append(new_room.id)
        session['owner_rooms'] = owner_rooms
        
        flash('Room posted successfully!', 'success')
        return redirect(url_for('index'))
        
    return render_template('add_room.html')

@app.route('/mark_sold/<int:room_id>', methods=['GET', 'POST'])
def mark_sold(room_id):
    owner_rooms = session.get('owner_rooms', [])
    if room_id not in owner_rooms:
        flash('Not allowed ❌ You are not authorized to edit this listing.', 'danger')
        return redirect(url_for('index'))
        
    room = Room.query.get_or_404(room_id)
    room.is_sold = True
    db.session.commit()
    flash('Room marked as sold/rented successfully.', 'success')
    return redirect(url_for('index'))

@app.route('/delete/<int:room_id>', methods=['GET', 'POST'])
def delete_room(room_id):
    owner_rooms = session.get('owner_rooms', [])
    if room_id not in owner_rooms:
        flash('Not allowed ❌ You are not authorized to delete this listing.', 'danger')
        return redirect(url_for('index'))
        
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    
    if room_id in owner_rooms:
        owner_rooms.remove(room_id)
        session['owner_rooms'] = owner_rooms
        
    flash('Room deleted successfully.', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
