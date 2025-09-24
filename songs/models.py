from django.db import models

# Create your models here.
from django.db import models

class Song(models.Model):
    NOT_UPLOADED = 'not_uploaded'
    PENDING = 'pending'
    UPLOADED = 'uploaded'
    FAILED = 'failed'

    UPLOAD_STATUS_CHOICES = [
        (NOT_UPLOADED, 'Not uploaded to Spotify'),
        (PENDING, 'Pending upload'),
        (UPLOADED, 'Uploaded to Spotify'),
        (FAILED, 'Upload failed'),
    ]

    title = models.CharField(max_length=255)
    # Allow creating a dummy song without a file (placeholder)
    file = models.FileField(upload_to='songs/', blank=True, null=True)  # stores the file and the path
    is_empty = models.BooleanField(default=False, help_text='Marked true if created as a placeholder without audio file')
    lyrics = models.TextField(blank=True, null=True, help_text='Optional lyrics text to drive video generation')
    video_file = models.FileField(upload_to='videos/', blank=True, null=True)
    video_prompt = models.TextField(blank=True, null=True)
    spotify_upload_status = models.CharField(
        max_length=20,
        choices=UPLOAD_STATUS_CHOICES,
        default=NOT_UPLOADED
    )
    spotify_uri = models.CharField(max_length=255, blank=True)  # optional: Spotify URI/URL when uploaded
    # Record creation time of the song record
    uploaded_at = models.DateTimeField(auto_now_add=True)
    # When the track actually gets uploaded to Spotify (optional)
    uploaded_to_spotify_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.title


class Playlist(models.Model):
    # Playlist status similar to Song, as requested
    WORK = 'work'
    IN_PROGRESS = 'in_progress'
    REDO_TO_UPLOAD = 'redo_to_upload'
    UPLOADED = 'uploaded'
    NOT_FOR_UPLOAD = 'not_for_upload'

    STATUS_CHOICES = [
        (WORK, 'Work'),
        (IN_PROGRESS, 'In progress'),
        (REDO_TO_UPLOAD, 'Redo to upload'),
        (UPLOADED, 'Uploaded'),
        (NOT_FOR_UPLOAD, 'Not for upload'),
    ]

    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    # optional album/cover image for the playlist
    album_image = models.ImageField(upload_to='playlists/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=WORK)
    # When the playlist is uploaded to Spotify (optional)
    uploaded_to_spotify_at = models.DateTimeField(blank=True, null=True)
    # songs through PlaylistSong allows ordering and extra metadata
    songs = models.ManyToManyField('Song', through='PlaylistSong', related_name='playlists', blank=True)

    def __str__(self):
        return self.title

class PlaylistSong(models.Model):
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)  # lower = earlier in playlist
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']
