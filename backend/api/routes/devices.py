from fastapi import APIRouter, Depends, HTTPException, status

from api.models.device import Device, DeviceToggleResponse, EnergySnapshot
from api.services.device_service import device_service
from core.security import require_api_key

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=list[Device])
async def list_all_devices(_key: str = Depends(require_api_key)):
    return await device_service.list_devices()


@router.get("/{device_id}", response_model=Device)
async def get_single_device(device_id: str, _key: str = Depends(require_api_key)):
    device = await device_service.get_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    return device


@router.post("/{device_id}/toggle", response_model=DeviceToggleResponse)
async def toggle_device_state(device_id: str, _key: str = Depends(require_api_key)):
    device = await device_service.toggle_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    return DeviceToggleResponse(
        id=device.id,
        name=device.name,
        is_on=device.state.is_on,
        message=f"{'Turned on' if device.state.is_on else 'Turned off'} {device.name}",
    )
