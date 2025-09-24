from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('songs', '0004_playlist_uploaded_to_spotify_at_song_is_empty_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='song',
            name='lyrics',
            field=models.TextField(blank=True, help_text='Optional lyrics text to drive video generation', null=True),
        ),
        migrations.AddField(
            model_name='song',
            name='video_file',
            field=models.FileField(blank=True, null=True, upload_to='videos/'),
        ),
        migrations.AddField(
            model_name='song',
            name='video_prompt',
            field=models.TextField(blank=True, null=True),
        ),
    ]
