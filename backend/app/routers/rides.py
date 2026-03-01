from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.ride import Ride
from app.models.user import User
from app.schemas.ride import RideCreate, RideResponse
from app.dependencies import get_current_user, driver_required

router = APIRouter(prefix="/rides", tags=["Rides"])


# =========================
# ✅ Book a Ride (Passenger Only)
# =========================
@router.post("/", response_model=RideResponse)
def book_ride(
    ride: RideCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Prevent drivers from booking rides (optional rule)
    if current_user.is_driver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Drivers cannot book rides"
        )

    new_ride = Ride(
        passenger_id=current_user.id,
        pickup_location=ride.pickup_location,
        drop_location=ride.drop_location,
        status="requested"
    )

    db.add(new_ride)
    db.commit()
    db.refresh(new_ride)

    return new_ride


# =========================
# ✅ List All Rides (Authenticated Users)
# =========================
@router.get("/", response_model=list[RideResponse])
def list_rides(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Ride).all()


# =========================
# ✅ Accept Ride (Driver Only)
# =========================
@router.post("/accept/{ride_id}", response_model=RideResponse)
def accept_ride(
    ride_id: int,
    db: Session = Depends(get_db),
    current_driver: User = Depends(driver_required)
):

    ride = db.query(Ride).filter(Ride.id == ride_id).first()

    if not ride:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ride not found"
        )

    if ride.status != "requested":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ride already accepted or completed"
        )

    ride.driver_id = current_driver.id
    ride.status = "accepted"

    db.commit()
    db.refresh(ride)

    return ride

# =========================
# ✅ Complete Ride (Driver Only)
# =========================
@router.post("/complete/{ride_id}", response_model=RideResponse)
def complete_ride(
    ride_id: int,
    db: Session = Depends(get_db),
    current_driver: User = Depends(driver_required)
):

    ride = db.query(Ride).filter(Ride.id == ride_id).first()

    if not ride:
        raise HTTPException(
            status_code=404,
            detail="Ride not found"
        )

    # Make sure this driver owns the ride
    if ride.driver_id != current_driver.id:
        raise HTTPException(
            status_code=403,
            detail="You are not assigned to this ride"
        )

    if ride.status != "accepted":
        raise HTTPException(
            status_code=400,
            detail="Ride cannot be completed"
        )

    ride.status = "completed"

    db.commit()
    db.refresh(ride)

    return ride


# =========================
# ❌ Cancel Ride (Passenger Only)
# =========================
@router.post("/cancel/{ride_id}", response_model=RideResponse)
def cancel_ride(
    ride_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    ride = db.query(Ride).filter(Ride.id == ride_id).first()

    if not ride:
        raise HTTPException(
            status_code=404,
            detail="Ride not found"
        )

    # Only passenger who created ride can cancel
    if ride.passenger_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to cancel this ride"
        )

    # Only allow cancel if ride is still requested
    if ride.status != "requested":
        raise HTTPException(
            status_code=400,
            detail="Ride cannot be cancelled"
        )

    ride.status = "cancelled"

    db.commit()
    db.refresh(ride)

    return ride

# =========================
# 📋 My Rides (Passenger or Driver)
# =========================
@router.get("/my", response_model=list[RideResponse])
def my_rides(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.is_driver:
        # Show rides assigned to this driver
        rides = db.query(Ride).filter(
            Ride.driver_id == current_user.id
        ).all()
    else:
        # Show rides booked by this passenger
        rides = db.query(Ride).filter(
            Ride.passenger_id == current_user.id
        ).all()

    return rides