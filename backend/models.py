from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# User Table
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# OEM Specs Table
class OEMSpecs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    list_price = db.Column(db.Integer, nullable=False)
    colors = db.Column(db.String(200), nullable=False)
    mileage = db.Column(db.Integer, nullable=False)
    power = db.Column(db.Integer, nullable=False)
    max_speed = db.Column(db.Integer, nullable=False)

# Marketplace Inventory Table
class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dealer_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    oem_id = db.Column(db.Integer, db.ForeignKey("oem_specs.id"), nullable=False)
    kms_driven = db.Column(db.Integer, nullable=False)
    scratches = db.Column(db.String(10))
    original_paint = db.Column(db.String(10))
    accidents = db.Column(db.Integer)
    prev_buyers = db.Column(db.Integer)
    reg_place = db.Column(db.String(100))
