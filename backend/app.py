from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "buycars.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    is_dealer = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class OEMSpecs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    oem_name = db.Column(db.String(100), nullable=False)
    model_name = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    list_price = db.Column(db.Float, nullable=False)
    colors = db.Column(db.Text, nullable=False)  # JSON string of colors
    mileage = db.Column(db.Float, nullable=False)
    power_bhp = db.Column(db.Integer, nullable=False)
    max_speed = db.Column(db.Integer, nullable=False)

class MarketplaceInventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dealer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    oem_spec_id = db.Column(db.Integer, db.ForeignKey('oem_specs.id'), nullable=False)
    km_on_odometer = db.Column(db.Integer, nullable=False)
    major_scratches = db.Column(db.Boolean, default=False)
    original_paint = db.Column(db.Boolean, default=True)
    accidents_reported = db.Column(db.Integer, default=0)
    previous_buyers = db.Column(db.Integer, default=1)
    registration_place = db.Column(db.String(100), nullable=False)
    asking_price = db.Column(db.Float, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    dealer = db.relationship('User', backref=db.backref('inventory', lazy=True))
    oem_spec = db.relationship('OEMSpecs', backref=db.backref('inventory', lazy=True))

# Routes

# Authentication Routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password=data['password'],  # In production, hash this password
        is_dealer=data.get('is_dealer', False)
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User registered successfully', 'user_id': user.id}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    user = User.query.filter_by(username=data['username']).first()
    
    if user and user.password == data['password']:  # In production, use proper password hashing
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_dealer': user.is_dealer
            }
        }), 200
    
    return jsonify({'error': 'Invalid credentials'}), 401

# OEM Specs Routes
@app.route('/api/oem/count', methods=['GET'])
def get_oem_count():
    count = db.session.query(OEMSpecs.oem_name).distinct().count()
    return jsonify({'total_oem_models': count}), 200

@app.route('/api/oem/search', methods=['GET'])
def search_oem_specs():
    oem_name = request.args.get('oem_name', '')
    model_name = request.args.get('model_name', '')
    year = request.args.get('year', type=int)
    
    query = OEMSpecs.query
    
    if oem_name:
        query = query.filter(OEMSpecs.oem_name.ilike(f'%{oem_name}%'))
    if model_name:
        query = query.filter(OEMSpecs.model_name.ilike(f'%{model_name}%'))
    if year:
        query = query.filter(OEMSpecs.year == year)
    
    specs = query.all()
    
    result = []
    for spec in specs:
        result.append({
            'id': spec.id,
            'oem_name': spec.oem_name,
            'model_name': spec.model_name,
            'year': spec.year,
            'list_price': spec.list_price,
            'colors': spec.colors,
            'mileage': spec.mileage,
            'power_bhp': spec.power_bhp,
            'max_speed': spec.max_speed
        })
    
    return jsonify(result), 200

# Inventory Routes
@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    dealer_id = request.args.get('dealer_id', type=int)
    
    query = db.session.query(MarketplaceInventory, OEMSpecs).join(OEMSpecs)
    
    if dealer_id:
        query = query.filter(MarketplaceInventory.dealer_id == dealer_id)
    
    results = query.all()
    
    inventory = []
    for item, oem_spec in results:
        inventory.append({
            'id': item.id,
            'dealer_id': item.dealer_id,
            'oem_spec': {
                'oem_name': oem_spec.oem_name,
                'model_name': oem_spec.model_name,
                'year': oem_spec.year,
                'list_price': oem_spec.list_price,
                'colors': oem_spec.colors,
                'mileage': oem_spec.mileage,
                'power_bhp': oem_spec.power_bhp,
                'max_speed': oem_spec.max_speed
            },
            'km_on_odometer': item.km_on_odometer,
            'major_scratches': item.major_scratches,
            'original_paint': item.original_paint,
            'accidents_reported': item.accidents_reported,
            'previous_buyers': item.previous_buyers,
            'registration_place': item.registration_place,
            'asking_price': item.asking_price,
            'title': item.title,
            'description': item.description,
            'image_url': item.image_url,
            'created_at': item.created_at.isoformat()
        })
    
    return jsonify(inventory), 200

@app.route('/api/inventory', methods=['POST'])
def add_inventory():
    data = request.get_json()
    
    inventory = MarketplaceInventory(
        dealer_id=data['dealer_id'],
        oem_spec_id=data['oem_spec_id'],
        km_on_odometer=data['km_on_odometer'],
        major_scratches=data.get('major_scratches', False),
        original_paint=data.get('original_paint', True),
        accidents_reported=data.get('accidents_reported', 0),
        previous_buyers=data.get('previous_buyers', 1),
        registration_place=data['registration_place'],
        asking_price=data['asking_price'],
        title=data['title'],
        description=data['description'],
        image_url=data.get('image_url', '')
    )
    
    db.session.add(inventory)
    db.session.commit()
    
    return jsonify({'message': 'Inventory added successfully', 'id': inventory.id}), 201

@app.route('/api/inventory/<int:item_id>', methods=['PUT'])
def update_inventory(item_id):
    inventory = MarketplaceInventory.query.get_or_404(item_id)
    data = request.get_json()
    
    inventory.km_on_odometer = data.get('km_on_odometer', inventory.km_on_odometer)
    inventory.major_scratches = data.get('major_scratches', inventory.major_scratches)
    inventory.original_paint = data.get('original_paint', inventory.original_paint)
    inventory.accidents_reported = data.get('accidents_reported', inventory.accidents_reported)
    inventory.previous_buyers = data.get('previous_buyers', inventory.previous_buyers)
    inventory.registration_place = data.get('registration_place', inventory.registration_place)
    inventory.asking_price = data.get('asking_price', inventory.asking_price)
    inventory.title = data.get('title', inventory.title)
    inventory.description = data.get('description', inventory.description)
    inventory.image_url = data.get('image_url', inventory.image_url)
    
    db.session.commit()
    
    return jsonify({'message': 'Inventory updated successfully'}), 200

@app.route('/api/inventory', methods=['DELETE'])
def delete_inventory():
    item_ids = request.get_json().get('ids', [])
    
    if not item_ids:
        return jsonify({'error': 'No IDs provided'}), 400
    
    MarketplaceInventory.query.filter(MarketplaceInventory.id.in_(item_ids)).delete(synchronize_session=False)
    db.session.commit()
    
    return jsonify({'message': f'Deleted {len(item_ids)} items'}), 200

# Filters Route
@app.route('/api/inventory/filter', methods=['GET'])
def filter_inventory():
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    color = request.args.get('color', '')
    min_mileage = request.args.get('min_mileage', type=float)
    max_mileage = request.args.get('max_mileage', type=float)
    
    query = db.session.query(MarketplaceInventory, OEMSpecs).join(OEMSpecs)
    
    if min_price:
        query = query.filter(MarketplaceInventory.asking_price >= min_price)
    if max_price:
        query = query.filter(MarketplaceInventory.asking_price <= max_price)
    if color:
        query = query.filter(OEMSpecs.colors.ilike(f'%{color}%'))
    if min_mileage:
        query = query.filter(OEMSpecs.mileage >= min_mileage)
    if max_mileage:
        query = query.filter(OEMSpecs.mileage <= max_mileage)
    
    results = query.all()
    
    inventory = []
    for item, oem_spec in results:
        inventory.append({
            'id': item.id,
            'dealer_id': item.dealer_id,
            'oem_spec': {
                'oem_name': oem_spec.oem_name,
                'model_name': oem_spec.model_name,
                'year': oem_spec.year,
                'list_price': oem_spec.list_price,
                'colors': oem_spec.colors,
                'mileage': oem_spec.mileage,
                'power_bhp': oem_spec.power_bhp,
                'max_speed': oem_spec.max_speed
            },
            'km_on_odometer': item.km_on_odometer,
            'major_scratches': item.major_scratches,
            'original_paint': item.original_paint,
            'accidents_reported': item.accidents_reported,
            'previous_buyers': item.previous_buyers,
            'registration_place': item.registration_place,
            'asking_price': item.asking_price,
            'title': item.title,
            'description': item.description,
            'image_url': item.image_url,
            'created_at': item.created_at.isoformat()
        })
    
    return jsonify(inventory), 200

def add_dummy_data():
    # Check if data already exists
    if OEMSpecs.query.first():
        return
    
    # Add dummy users
    users = [
        User(username='dealer1', email='dealer1@buycars.com', password='password123', is_dealer=True),
        User(username='dealer2', email='dealer2@buycars.com', password='password123', is_dealer=True),
        User(username='buyer1', email='buyer1@buycars.com', password='password123', is_dealer=False),
        User(username='buyer2', email='buyer2@buycars.com', password='password123', is_dealer=False),
    ]
    
    for user in users:
        db.session.add(user)
    
    # Add dummy OEM specs
    oem_specs = [
        OEMSpecs(
            oem_name='Honda',
            model_name='City',
            year=2015,
            list_price=850000,
            colors='["White", "Silver", "Black", "Red"]',
            mileage=17.5,
            power_bhp=119,
            max_speed=180
        ),
        OEMSpecs(
            oem_name='Honda',
            model_name='City',
            year=2018,
            list_price=950000,
            colors='["White", "Silver", "Black", "Red", "Blue"]',
            mileage=18.2,
            power_bhp=119,
            max_speed=180
        ),
        OEMSpecs(
            oem_name='Maruti',
            model_name='Swift',
            year=2016,
            list_price=550000,
            colors='["White", "Silver", "Red", "Blue"]',
            mileage=22.0,
            power_bhp=85,
            max_speed=160
        ),
        OEMSpecs(
            oem_name='Maruti',
            model_name='Baleno',
            year=2017,
            list_price=650000,
            colors='["White", "Silver", "Black", "Red", "Orange"]',
            mileage=21.4,
            power_bhp=83,
            max_speed=165
        ),
        OEMSpecs(
            oem_name='BMW',
            model_name='3 Series',
            year=2016,
            list_price=2800000,
            colors='["White", "Black", "Silver", "Blue"]',
            mileage=14.2,
            power_bhp=184,
            max_speed=240
        ),
        OEMSpecs(
            oem_name='Audi',
            model_name='A4',
            year=2017,
            list_price=3200000,
            colors='["White", "Black", "Silver", "Gray"]',
            mileage=16.8,
            power_bhp=190,
            max_speed=250
        ),
        OEMSpecs(
            oem_name='Hyundai',
            model_name='Creta',
            year=2018,
            list_price=1200000,
            colors='["White", "Silver", "Black", "Red", "Blue"]',
            mileage=17.9,
            power_bhp=115,
            max_speed=180
        ),
        OEMSpecs(
            oem_name='Toyota',
            model_name='Innova',
            year=2015,
            list_price=1500000,
            colors='["White", "Silver", "Black"]',
            mileage=12.5,
            power_bhp=102,
            max_speed=160
        ),
        OEMSpecs(
            oem_name='Mahindra',
            model_name='XUV500',
            year=2016,
            list_price=1300000,
            colors='["White", "Silver", "Black", "Red"]',
            mileage=15.4,
            power_bhp=140,
            max_speed=180
        ),
        OEMSpecs(
            oem_name='Ford',
            model_name='EcoSport',
            year=2017,
            list_price=750000,
            colors='["White", "Silver", "Black", "Red", "Blue"]',
            mileage=18.5,
            power_bhp=100,
            max_speed=170
        )
    ]
    
    for spec in oem_specs:
        db.session.add(spec)
    
    db.session.commit()
    print("Dummy data added successfully!")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Add dummy data
        add_dummy_data()
    app.run(debug=True, port=5000)