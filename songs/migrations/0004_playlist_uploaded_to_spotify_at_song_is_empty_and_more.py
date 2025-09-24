
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('songs', '0003_playlist_status'),
    ]

    operations = [
        migrations.AddField(
            model_name='playlist',
            name='uploaded_to_spotify_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='song',
            name='is_empty',
            field=models.BooleanField(default=False, help_text='Marked true if created as a placeholder without audio file'),
        ),
        migrations.AddField(
            model_name='song',
            name='uploaded_to_spotify_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='song',
            name='file',
            field=models.FileField(blank=True, null=True, upload_to='songs/'),
        ),
    ]
