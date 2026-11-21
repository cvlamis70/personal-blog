from django.db import migrations
from django.db.models import F


def reset_updated_at(apps, schema_editor):
    """0014 filled updated_at with the time the migration ran, so every comment
    written before editing existed looked "edited". None of them were edited
    (editing didn't exist yet), so their updated_at is their created_at."""
    CommentOnPost = apps.get_model('blog', 'CommentOnPost')
    CommentOnPost.objects.update(updated_at=F('created_at'))


class Migration(migrations.Migration):

    dependencies = [
        ('blog', '0014_commentonpost_updated_at'),
    ]

    operations = [
        migrations.RunPython(reset_updated_at, migrations.RunPython.noop),
    ]
