from fastapi import APIRouter, Depends

from api.models.device import EnergySnapshot
from api.services.device_service import device_service
from core.security import require_api_key

router = APIRouter(prefix="/energy", tags=["energy"])


@router.get("", response_model=EnergySnapshot)
async def get_energy_snapshot(_key: str = Depends(require_api_key)):
    return await device_service.get_energy_snapshot()
