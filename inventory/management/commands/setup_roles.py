from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the Admin and Staff groups with their permissions"

    def handle(self, *args, **options):
        admin_group, _ = Group.objects.get_or_create(name="Admin")
        staff_group, _ = Group.objects.get_or_create(name="Staff")

        all_perms = Permission.objects.filter(content_type__app_label="inventory")
        admin_group.permissions.set(all_perms)

        staff_codenames = [
            "view_category",
            "view_supplier",
            "view_product",
            "add_product",
            "change_product",
            "view_stocktransaction",
            "add_stocktransaction",
        ]
        staff_group.permissions.set(all_perms.filter(codename__in=staff_codenames))

        self.stdout.write(self.style.SUCCESS("Roles created: Admin, Staff"))