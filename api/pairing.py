# api/pairing.py

from flask import Blueprint, request
from models import db, Pairing, AUV

pairing_api = Blueprint("pairing_api", __name__)

@pairing_api.post("/pair")
def pair():
    user_id = request.json["user_id"]

    auv = AUV.query.first()
    pairing = Pairing(user_id=user_id, auv_id=auv.id)

    db.session.add(pairing)
    db.session.commit()

    return {"msg": "paired", "auv_id": auv.id}
