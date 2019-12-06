from collections import namedtuple
from functools import partial
from flask_principal import Permission, RoleNeed

EquipmentNeed = namedtuple('equipment', ['method', 'value'])
AllViewNeed = partial(EquipmentNeed, 'view', 'all')
AllCreateNeed = partial(EquipmentNeed, 'create', 'all')
AllModifyNeed = partial(EquipmentNeed, 'modify', 'all')
AllDeleteNeed = partial(EquipmentNeed, 'delete', 'all')
AllRunNeed = partial(EquipmentNeed, 'run', 'all')
AllScheduleNeed = partial(EquipmentNeed, 'schedule', 'all')
AllExportNeed = partial(EquipmentNeed, 'export', 'all')

EquipmentNeed = namedtuple('equipment', ['method', 'value'])
EquipmentViewNeed = partial(EquipmentNeed, 'view')
EquipmentCreateNeed = partial(EquipmentNeed, 'create')
EquipmentModifyNeed = partial(EquipmentNeed, 'modify')
EquipmentDeleteNeed = partial(EquipmentNeed, 'delete')
EquipmentRunNeed = partial(EquipmentNeed, 'run')
EquipmentScheduleNeed = partial(EquipmentNeed, 'schedule')
EquipmentExportNeed = partial(EquipmentNeed, 'export')


class EquipmentPermission(Permission):
    def __init__(self, equipment_id):
        super(EquipmentPermission, self).__init__(
            EquipmentCreateNeed(str(equipment_id)),
            EquipmentRunNeed(str(equipment_id)),
            EquipmentScheduleNeed(str(equipment_id)),
            EquipmentModifyNeed(str(equipment_id)),
            EquipmentDeleteNeed(str(equipment_id)),
            EquipmentExportNeed(str(equipment_id)),
        )


class EquipmentViewPermission(Permission):
    def __init__(self, equipment_id):
        super(EquipmentViewPermission, self).__init__(
            EquipmentViewNeed(str(equipment_id))
        )


class EquipmentSchedulePermission(Permission):
    def __init__(self, equipment_id):
        super(EquipmentSchedulePermission, self).__init__(
            EquipmentScheduleNeed(str(equipment_id))
        )


administrator_permission = Permission(
    RoleNeed('administrator'),
    AllViewNeed(),
    AllCreateNeed(),
    AllModifyNeed(),
    AllDeleteNeed(),
    AllRunNeed(),
    AllScheduleNeed(),
    AllExportNeed()
)
operator_permission = Permission(
    RoleNeed('operator'),
    AllViewNeed(),
    AllRunNeed(),
    AllScheduleNeed(),
    AllExportNeed()
)
all_view_permission = Permission(AllViewNeed())
all_run_permission = Permission(AllRunNeed())
all_schedule_permission = Permission(AllScheduleNeed())
all_create_permission = Permission(AllCreateNeed())
all_modify_permission = Permission(AllModifyNeed())
all_delete_permission = Permission(AllDeleteNeed())
all_export_permission = Permission(AllExportNeed())