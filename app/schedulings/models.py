from app.database import db

class Type(db.Model):
    __tablename__ = 'types'

    id = db.Column(db.BigInteger, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    value = db.Column(db.Float, nullable=False)
    time = db.Column(db.Time, nullable=False)

class Status(db.Model):
    __tablename__ = 'status'

    id = db.Column(db.BigInteger, primary_key=True)
    name = db.Column(db.String(50), nullable=False)

class Scheduling(db.Model):
    __tablename__ = 'schedulings'

    id = db.Column(db.BigInteger, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    hour = db.Column(db.Time, nullable=False)
    
    client_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    barber_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    type_id = db.Column(db.BigInteger, db.ForeignKey('types.id'))
    status_id = db.Column(db.BigInteger, db.ForeignKey('status.id'))

    client = db.relationship('User', foreign_keys=[client_id])
    barber = db.relationship('User', foreign_keys=[barber_id])
    type = db.relationship('Type')
    status = db.relationship('Status')
