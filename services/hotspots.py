# services/hotspots.py

from models import db, PollutionHotspot

def update_hotspot(x, z):
    hotspot = PollutionHotspot.query.filter(
        PollutionHotspot.x.between(x-2, x+2),
        PollutionHotspot.z.between(z-2, z+2)
    ).first()

    if hotspot:
        hotspot.intensity += 1
    else:
        hotspot = PollutionHotspot(x=x, z=z)

    db.session.add(hotspot)
    db.session.commit()
