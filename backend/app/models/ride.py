from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Ride(Base):
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, index=True)

    # Passenger who created ride
    passenger_id = Column(Integer, ForeignKey("users.id"))

    # Driver who accepts ride (nullable until accepted)
    driver_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    pickup_location = Column(String, nullable=False)
    drop_location = Column(String, nullable=False)

    # requested → accepted → ongoing → completed → cancelled
    status = Column(String, default="requested")

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships (optional but professional)
    passenger = relationship("User", foreign_keys=[passenger_id])
    driver = relationship("User", foreign_keys=[driver_id])