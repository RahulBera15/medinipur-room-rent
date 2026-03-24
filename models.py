from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    bhk_type = db.Column(db.String(50), nullable=False)
    kitchen = db.Column(db.String(10), nullable=False)
    bathroom = db.Column(db.String(20), nullable=False)
    furnishing = db.Column(db.String(50), nullable=False)
    tenant_preference = db.Column(db.String(50), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=True)
    images = db.Column(db.String(500), nullable=False) # store multiple image names comma separated
    is_sold = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_images_list(self):
        if self.images:
            return self.images.split(',')
        return []

    def get_primary_image(self):
        images = self.get_images_list()
        if images:
            return images[0]
        return None
