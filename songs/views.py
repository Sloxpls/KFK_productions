from rest_framework import viewsets, permissions, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework import filters

from .models import Song, Playlist, PlaylistSong
from .serializers import SongSerializer, PlaylistSerializer

from django_filters.rest_framework import DjangoFilterBackend

class SongViewSet(viewsets.ModelViewSet):
    queryset = Song.objects.all()
    serializer_class = SongSerializer
    # Accept JSON, form, and multipart for create/update
    parser_classes = (JSONParser, FormParser, MultiPartParser)
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = {
        'spotify_upload_status': ['exact'],
        'title': ['exact', 'icontains'],
        'is_empty': ['exact'],
    }
    search_fields = ['title']

class PlaylistViewSet(viewsets.ModelViewSet):
    queryset = Playlist.objects.all()
    serializer_class = PlaylistSerializer
    # Accept both JSON and multipart (for album_image)
    parser_classes = (JSONParser, FormParser, MultiPartParser)
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = {
        'status': ['exact'],
        'created_at': ['date', 'gte', 'lte'],
        'uploaded_to_spotify_at': ['isnull', 'date', 'gte', 'lte'],
    }
    search_fields = ['title']

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()

        # Update title if provided
        title = request.data.get('title')
        if title is not None:
            instance.title = title

        # Update status if provided
        status_value = request.data.get('status')
        if status_value is not None:
            instance.status = status_value
            # If status moved to uploaded and no date provided, set timestamp
            if instance.status == Playlist.UPLOADED and not instance.uploaded_to_spotify_at:
                from django.utils import timezone
                instance.uploaded_to_spotify_at = timezone.now()

        # Uploaded to Spotify date (explicit)
        if 'uploaded_to_spotify_at' in request.data:
            instance.uploaded_to_spotify_at = request.data.get('uploaded_to_spotify_at') or instance.uploaded_to_spotify_at

        # Album image can come via multipart
        if 'album_image' in request.data:
            instance.album_image = request.data.get('album_image') or instance.album_image

        # Update songs order by list of song IDs (rebuild through table)
        songs = request.data.get('songs', None)
        if songs is not None:
            # Clear and rebuild with order
            PlaylistSong.objects.filter(playlist=instance).delete()
            for order, song_id in enumerate(songs):
                try:
                    PlaylistSong.objects.create(playlist=instance, song_id=int(song_id), order=order)
                except (ValueError, TypeError):
                    continue

        instance.save()
        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)
