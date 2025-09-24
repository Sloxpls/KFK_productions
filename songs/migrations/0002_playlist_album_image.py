from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('songs', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='playlist',
            name='album_image',
            field=models.ImageField(blank=True, null=True, upload_to='playlists/'),
        ),
    ]
