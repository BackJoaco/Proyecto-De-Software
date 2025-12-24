from src.core.database import db
from src.core.models.conservation_state import ConservationState

def list_conservation_states():
    return db.session.query(ConservationState).all()

def get_conservation_state_by_id(conState_id: int):
    return db.session.get(ConservationState, conState_id)

def exists(conState_id: int):
    if get_conservation_state_by_id(conState_id):
        return True
    else:
        return False

def create_conservation_state(name, sort_order=0):
    new_state = ConservationState(name=name, sort_order=sort_order)
    db.session.add(new_state)
    db.session.commit()
    return new_state

def delete_conservation_state(state_id):
    state = db.session.query(ConservationState).get(state_id)
    if state:
        db.session.delete(state)
        db.session.commit()
        return True
    return False