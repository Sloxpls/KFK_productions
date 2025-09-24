
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('songs', '0002_playlist_album_image'),
    ]

    operations = [
        migrations.AddField(
            model_name='playlist',
            name='status',
            field=models.CharField(choices=[('work', 'Work'), ('in_progress', 'In progress'), ('redo_to_upload', 'Redo to upload'), ('uploaded', 'Uploaded'), ('not_for_upload', 'Not for upload')], default='work', max_length=20),
        ),
    ]
