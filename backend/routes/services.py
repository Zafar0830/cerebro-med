from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Service, ClinicInfo

router = APIRouter(prefix="/api", tags=["Services & Clinic"])

@router.get("/services")
async def get_services(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Service))
    services = res.scalars().all()
    return services

@router.get("/clinic")
async def get_clinic_info(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(ClinicInfo))
    clinic = res.scalars().first()
    return clinic

