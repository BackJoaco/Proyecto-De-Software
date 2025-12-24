from src.core.repositories import feature_flag_repository

def get_maintenance_status():
    """Get the current maintenance mode status and message."""
    admin_maintenance = feature_flag_repository.get_feature_flag_by_name('admin_maintenance_mode')
    if admin_maintenance:
        return {
            'active': admin_maintenance.enabled,
            'message': admin_maintenance.message
        }
    return {
        'active': False,
        'message': ""
    }
